"""Brokers: ReplayBroker (offline; proper cash/position accounting; touch + fee paid on every fill) and AlpacaBroker (PAPER ONLY)."""
import os, time, math
import numpy as np, pandas as pd
from .lab import resolve_credential

class BrokerBase:
    exhausted = False
    def poll_fills(self): return []
    def get_clock_open(self, symbol): return True
    def get_equity(self): raise NotImplementedError
    def get_snapshots(self, symbols): raise NotImplementedError
    def submit(self, symbol, side, notional): raise NotImplementedError
    def positions(self): raise NotImplementedError
    def flatten(self): raise NotImplementedError

class ReplayBroker(BrokerBase):
    """Feeds snapshot streams one grid step per call. Orders fill at the NEXT snapshot's touch (buy@ask, sell@bid; latency_steps=1, matching the
    research backtester) and pay fee_bps. Equity is marked at mid."""
    def __init__(self, streams, start_cash=100_000.0, fee_bps=0.0, latency_steps=1):
        self.streams = {s: d.reset_index(drop=True) for s, d in streams.items()}; self.n = min(len(d) for d in self.streams.values())
        self.i = -1; self.cash = float(start_cash); self.qty = {s: 0.0 for s in self.streams}; self.fee = fee_bps * 1e-4; self.lat = latency_steps
        self.pending = []; self.fills = []; self.row = {}; self.exhausted = False; self._oid = 0; self._polled = 0
    def _fill(self, s, side, notional, row, oid=None):
        px = row["ask"] if side == "buy" else row["bid"]; q = notional / px * (1 if side == "buy" else -1)
        self.qty[s] += q; self.cash -= q * px + notional * self.fee
        self.fills.append(dict(step=self.i, order_id=oid, symbol=s, side=side, qty=abs(q), notional=notional, px=px, fee=notional * self.fee, status="filled"))
    def poll_fills(self):
        new = self.fills[self._polled:]; self._polled = len(self.fills); return new
    def get_snapshots(self, symbols):
        self.i += 1
        if self.i >= self.n: self.exhausted = True; return {}
        self.row = {s: self.streams[s].iloc[self.i] for s in symbols if s in self.streams}
        due = [o for o in self.pending if o["due"] <= self.i]; self.pending = [o for o in self.pending if o["due"] > self.i]
        for o in due: self._fill(o["s"], o["side"], o["notional"], self.row[o["s"]], o.get("id"))
        return {s: dict(bid=float(r["bid"]), ask=float(r["ask"]), bq=float(r["bq"]), aq=float(r["aq"]), ts=float(self.i)) for s, r in self.row.items()}
    def submit(self, symbol, side, notional):
        self._oid += 1; oid = f"replay-{self._oid}"; self.pending.append(dict(id=oid, s=symbol, side=side, notional=notional, due=self.i + self.lat))
        return dict(id=oid, symbol=symbol, side=side, notional=notional, status="queued")
    def get_equity(self):
        return self.cash + sum(q * (self.row[s]["bid"] + self.row[s]["ask"]) / 2 for s, q in self.qty.items() if s in self.row)
    def positions(self): return {s: q * (self.row[s]["bid"] + self.row[s]["ask"]) / 2 for s, q in self.qty.items() if abs(q) > 1e-12 and s in self.row}
    def flatten(self):
        self.pending = []
        for s, q in list(self.qty.items()):
            if abs(q) > 1e-12 and s in self.row:
                r = self.row[s]; self._fill(s, "sell" if q > 0 else "buy", abs(q) * (r["bid"] if q > 0 else r["ask"]), r, f"flatten-{s}")

class AlpacaBroker(BrokerBase):
    def __init__(self, key, secret):
        from alpaca.trading.client import TradingClient
        from alpaca.data.historical.stock import StockHistoricalDataClient
        from alpaca.data.historical.crypto import CryptoHistoricalDataClient
        self._open = {}; self.tc = TradingClient(key, secret, paper=True); self.sd = StockHistoricalDataClient(key, secret); self.cd = CryptoHistoricalDataClient(key, secret)
        base = str(getattr(self.tc, "_base_url", "")).lower()
        if "paper" not in base: raise RuntimeError(f"Refusing to start: trading endpoint {base!r} is not a paper endpoint.")
    def market_open(self): return bool(self.tc.get_clock().is_open)
    def minutes_to_close(self):
        c = self.tc.get_clock(); return (c.next_close - c.timestamp).total_seconds() / 60.0 if c.is_open else 0.0
    def get_equity(self): return float(self.tc.get_account().equity)
    def get_clock_open(self, symbol): return True if "/" in symbol else self.market_open()
    def get_snapshots(self, symbols):
        from alpaca.data.requests import StockLatestQuoteRequest, CryptoLatestOrderbookRequest, CryptoLatestQuoteRequest
        out = {}; eq = [s for s in symbols if "/" not in s]; cr = [s for s in symbols if "/" in s]
        if eq:
            try:
                for s, v in self.sd.get_stock_latest_quote(StockLatestQuoteRequest(symbol_or_symbols=eq)).items():
                    if v.bid_price and v.ask_price and v.ask_price > v.bid_price: out[s] = dict(bid=float(v.bid_price), ask=float(v.ask_price), bq=float(v.bid_size), aq=float(v.ask_size), ts=time.time())
            except Exception as e: print(f"[equity quotes] {type(e).__name__}: {e}")
        if cr:
            try:
                for s, bk in self.cd.get_crypto_latest_orderbook(CryptoLatestOrderbookRequest(symbol_or_symbols=cr)).items():
                    if bk.bids and bk.asks: out[s] = dict(bid=float(bk.bids[0].price), ask=float(bk.asks[0].price), bq=float(bk.bids[0].size), aq=float(bk.asks[0].size), ts=time.time())
            except Exception as e:
                print(f"[crypto orderbook] {type(e).__name__}: {e} -> quotes")
                try:
                    for s, v in self.cd.get_crypto_latest_quote(CryptoLatestQuoteRequest(symbol_or_symbols=cr)).items():
                        out[s] = dict(bid=float(v.bid_price), ask=float(v.ask_price), bq=float(v.bid_size), aq=float(v.ask_size), ts=time.time())
                except Exception as e2: print(f"[crypto quotes] {type(e2).__name__}: {e2}")
        return out
    def submit(self, symbol, side, notional):
        from alpaca.trading.requests import MarketOrderRequest
        from alpaca.trading.enums import OrderSide, TimeInForce
        o = self.tc.submit_order(order_data=MarketOrderRequest(symbol=symbol, notional=round(abs(notional), 2), side=OrderSide.BUY if side == "buy" else OrderSide.SELL,
                                                               time_in_force=TimeInForce.GTC if "/" in symbol else TimeInForce.DAY))
        self._open[str(o.id)] = dict(symbol=symbol, side=side); return dict(id=str(o.id), symbol=symbol, side=side, notional=notional, status=str(o.status))
    def poll_fills(self):
        out = []
        for oid in list(self._open)[:20]:
            try: o = self.tc.get_order_by_id(oid)
            except Exception: continue
            st = str(o.status).lower(); side = "buy" if "buy" in str(o.side).lower() else "sell"
            if "filled" in st and "partial" not in st:
                q = float(o.filled_qty or 0); px = float(o.filled_avg_price or 0); out.append(dict(order_id=oid, symbol=o.symbol, side=side, qty=q, px=px, notional=q * px, fee=0.0, status="filled")); self._open.pop(oid, None)
            elif any(x in st for x in ("canceled", "rejected", "expired")):
                out.append(dict(order_id=oid, symbol=o.symbol, side=side, qty=0.0, px=0.0, notional=0.0, fee=0.0, status=st)); self._open.pop(oid, None)
        return out
    def positions(self): return {p.symbol: float(p.market_value) for p in self.tc.get_all_positions()}
    def flatten(self):
        try:
            res = self.tc.close_all_positions(cancel_orders=True)
            for r in (res or []):
                body = getattr(r, "body", None); oid = getattr(body, "id", None) or getattr(r, "order_id", None)
                if oid: self._open[str(oid)] = dict(symbol=getattr(r, "symbol", ""), side="close")
        except Exception as e: print(f"[flatten] {type(e).__name__}: {e} -- CHECK POSITIONS MANUALLY")

def alpaca_from_env():
    key, _ = resolve_credential("ALPACA_API_KEY"); sec, _ = resolve_credential("ALPACA_SECRET_KEY")
    return AlpacaBroker(key, sec) if (key and sec) else None
