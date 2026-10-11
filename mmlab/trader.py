"""Bounded paper-trading session with full microstructure recording. Works against ReplayBroker (offline) or AlpacaBroker (paper)."""
import os, json, time, math
from collections import deque
import numpy as np, pandas as pd
from .lab import build_features, finalize_dataset, PortableRegime
from .brokers import ReplayBroker, AlpacaBroker

class LiveModel:
    """Portable inference from bundle.json. variant: 'gated' (ridge + regime gate) | 'thr' (ridge, no gate) | 'micro' (queue-imbalance rule) | 'bh' (buy & hold)."""
    def __init__(self, b, variant="gated"):
        self.b, self.variant = b, variant; r = b["ridge"]; self.cols = r["cols"]; self.coef = np.array(r["coef"]); self.icpt = float(r["intercept"])
        self.mu = pd.Series(b["norm"]["mu"]); self.sd = pd.Series(b["norm"]["sd"]); self.fp = b["fp"]; self.regime = PortableRegime(b["regime"])
        pol = b["policy"]; self.sigma = pol["sigma"]; self.min_hold = max(1, b["config"]["horizon"] // 2)
        self.theta = (pol["gated"] if variant == "gated" else pol["thr"])["theta"]; self.tau = pol["gated"]["tau"] if variant == "gated" else 0.0
    def evaluate(self, df):
        X = build_features(df, self.fp); Z = ((X - self.mu) / self.sd).clip(-6, 6)
        s = float(np.nan_to_num(Z[self.cols].fillna(0.0).values[-1]) @ self.coef + self.icpt); pc = float(np.nan_to_num(self.regime.p_calm(Z)[-1], nan=0.0))
        return s, pc, {k: float(v) for k, v in X.iloc[-1].items()}
    def raw_target(self, score, pc, feats):
        if self.variant == "bh": return 1.0
        if self.variant == "micro": return float(np.sign(feats["qi1"])) if abs(feats["qi1"]) > 0.5 else 0.0
        return float(np.sign(score)) if (abs(score) > self.theta * self.sigma and pc >= self.tau) else 0.0

def run_session(broker, model, symbols, minutes=60.0, cycle_seconds=None, notional_per_symbol=2_000.0, allow_short_equity=False, fee_bps=None,
                require_edge_over_cost=True, cost_mult=1.0, warmup_steps=None, max_gross_frac=0.9, max_daily_loss=0.03, flatten_at_end=True,
                log_every=60, out_dir=None, sleep=True, max_cycles=None, allow_short_crypto=False, tag="session", notifier=None, notify_every_min=15.0, notify_orders=True):
    cfg = model.b["config"]; gs = cycle_seconds or cfg["grid_seconds"]; warm = warmup_steps or (cfg["w_slow"] // 3 + 5); fee_bps = fee_bps or {"crypto": 25.0, "equity": 0.0}
    buf = {s: deque(maxlen=cfg["w_slow"] * 2) for s in symbols}; cur = {s: 0.0 for s in symbols}; since = {s: 10**9 for s in symbols}
    orders, cycles, ts_rows, fills_log, pending = [], [], [], [], {}; last_hb = 0.0; last_mid = {}; t_end = time.monotonic() + minutes * 60; eq0 = broker.get_equity(); halted = False; k = 0; clock = time.monotonic()
    if notifier: notifier.start(dict(run=tag, variant=model.variant, symbols=", ".join(symbols), window=f"{minutes:.0f} min @ {gs}s" if minutes < 1e5 else "replay", start_equity=f"{eq0:,.2f}", edge_filter=require_edge_over_cost))
    print(f"[{tag}] start | {symbols} | variant={model.variant} | {minutes} min @ {gs}s | warmup {warm} steps (~{warm*gs/60:.1f} min) | edge-filter={require_edge_over_cost}")
    while time.monotonic() < t_end and not halted and (max_cycles is None or k < max_cycles):
        k += 1; snaps = broker.get_snapshots(symbols)
        if getattr(broker, "exhausted", False): print(f"[{tag}] replay stream exhausted after {k-1} cycles"); break
        for s in symbols:
            x = snaps.get(s) or (buf[s][-1] if buf[s] else None)
            if x is not None: buf[s].append(dict(x))
        eq = broker.get_equity()
        if (eq0 - eq) / eq0 > max_daily_loss:
            print(f"[{tag}] KILL SWITCH drawdown {(eq0-eq)/eq0:.2%} -> flatten + halt"); broker.flatten(); halted = True
            if notifier: notifier.alert(f"[{tag}] KILL SWITCH: drawdown {(eq0-eq)/eq0:.2%} > {max_daily_loss:.0%} -> flattened and halted", "error")
            break
        n_o = 0; gross = sum(abs(v) for v in cur.values()) * notional_per_symbol
        for s in symbols:
            if len(buf[s]) < 3: continue
            d = pd.DataFrame(list(buf[s])); d = pd.DataFrame(dict(mid=(d["bid"] + d["ask"]) / 2, bid1=d["bid"], ask1=d["ask"], bq1=d["bq"], aq1=d["aq"]))
            df = finalize_dataset(d, s, "live", "lob"); score, pc, feats = model.evaluate(df); klass = "crypto" if "/" in s else "equity"
            spread_bps = float(df["spread_bps"].iloc[-1]); cost_bps = spread_bps + 2 * fee_bps[klass]; warmed = len(buf[s]) >= warm
            raw = model.raw_target(score, pc, feats) if warmed else 0.0
            if require_edge_over_cost and model.variant in ("gated", "thr") and abs(score) < cost_mult * cost_bps: raw = 0.0
            if raw < 0 and ((klass == "crypto" and not allow_short_crypto) or (klass == "equity" and not allow_short_equity)): raw = 0.0
            last_mid[s] = float(df["mid"].iloc[-1]); since[s] += 1; tgt = cur[s]
            if warmed and raw != cur[s] and since[s] >= model.min_hold and broker.get_clock_open(s): tgt = raw
            if tgt != cur[s] and not (abs(tgt) > abs(cur[s]) and gross + notional_per_symbol > max_gross_frac * eq):
                delta = (tgt - cur[s]) * notional_per_symbol
                try:
                    o = broker.submit(s, "buy" if delta > 0 else "sell", abs(delta)); o.update(cycle=k, score_bps=score, p_calm=pc, spread_bps=spread_bps, target=tgt)
                    orders.append(o); cur[s] = tgt; since[s] = 0; n_o += 1; gross = sum(abs(v) for v in cur.values()) * notional_per_symbol
                    pending[o["id"]] = dict(mid=float(df["mid"].iloc[-1]), cycle=k)
                    if notifier and notify_orders: notifier.queue(f"{k:5d} ORDER  {o['side'].upper():4s} {s:8s} ${abs(delta):>8,.0f} | score {score:+.2f}bps P(calm) {pc:.2f} spread {spread_bps:.2f}bps")
                except Exception as e: print(f"[{tag}] order {s}: {type(e).__name__}: {e}")
            ts_rows.append(dict(cycle=k, symbol=s, mid=float(df["mid"].iloc[-1]), spread_bps=spread_bps, warmed=int(warmed), score_bps=score, p_calm=pc, position=cur[s], equity=eq,
                                **{f: feats.get(f, np.nan) for f in ("qi1", "qi_active", "micro_edge_bps", "ofi", "ret_fast", "ke_mid", "p_mid", "temperature", "entropy", "vacuum", "hawkes_ratio")}))
        for f in broker.poll_fills():
            meta = pending.pop(f.get("order_id"), None); f = dict(f); f["cycle"] = k
            if meta and f.get("px") and meta["mid"]: f["slippage_bps"] = (1 if f["side"] == "buy" else -1) * (f["px"] - meta["mid"]) / meta["mid"] * 1e4
            fills_log.append(f)
            if notifier and notify_orders:
                notifier.queue(f"{k:5d} {'FILLED' if f['status'] == 'filled' else f['status'].upper():6s} {f['side'].upper():4s} {f['symbol']:8s} qty {f['qty']:.6g} @ {f['px']:,.4f}" + (f" | slippage {f['slippage_bps']:+.2f}bps" if "slippage_bps" in f else ""))
        if notifier: notifier.flush("orders")
        cycles.append(dict(cycle=k, equity=eq, n_orders=n_o))
        el = k * gs / 60.0
        if notifier and el - last_hb >= notify_every_min:
            last_hb = el; notifier.heartbeat(dict(elapsed_min=el, equity=eq, ret_bps=1e4 * (eq / eq0 - 1), n_orders=len(orders), n_fills=sum(1 for x in fills_log if x["status"] == "filled"), positions={s: v * notional_per_symbol for s, v in cur.items() if v}))
        if k % log_every == 0: print(f"[{tag}] {k:5d} eq={eq:,.2f} ({eq/eq0-1:+.3%}) pos={ {s: v for s, v in cur.items() if v} } orders={len(orders)}")
        if sleep: clock += gs; time.sleep(max(0.0, clock - time.monotonic()))
    if flatten_at_end and not halted: broker.flatten()
    if not isinstance(broker, ReplayBroker): time.sleep(3)
    for f in broker.poll_fills():
        f = dict(f); f["cycle"] = k; fills_log.append(f)
    eqf = broker.get_equity(); od, cd, ts = pd.DataFrame(orders), pd.DataFrame(cycles), pd.DataFrame(ts_rows)
    fl = pd.DataFrame(fills_log); pnl_sym = pd.DataFrame()
    if len(fl):
        fl["sgn"] = np.where(fl["side"] == "buy", 1.0, -1.0); fl = fl[fl["status"] == "filled"].copy() if (fl["status"] == "filled").any() else fl
        g = fl.groupby("symbol").apply(lambda x: pd.Series(dict(fills=len(x), traded_notional=x["notional"].sum(), fees=x["fee"].sum(), cash=-(x["sgn"] * x["notional"]).sum() - x["fee"].sum(), net_qty=(x["sgn"] * x["qty"]).sum())))
        g["last_mid"] = [last_mid.get(s, np.nan) for s in g.index]; g["pnl"] = g["cash"] + g["net_qty"] * g["last_mid"]; g["pnl_bps_of_notional"] = 1e4 * g["pnl"] / g["traded_notional"].replace(0, np.nan); pnl_sym = g.round(4)
    avg_slip = float(fl["slippage_bps"].mean()) if len(fl) and "slippage_bps" in fl and fl["slippage_bps"].notna().any() else None
    summ = dict(tag=tag, variant=model.variant, symbols=symbols, cycles=len(cd), n_orders=len(orders), equity_start=eq0, equity_end=eqf, ret_bps=1e4 * (eqf / eq0 - 1), halted=halted,
                max_dd_bps=float(1e4 * (cd["equity"].cummax() - cd["equity"]).max() / eq0) if len(cd) else 0.0,
                fills="ReplayBroker: touch + fee_bps paid on every fill" if isinstance(broker, ReplayBroker) else "Alpaca paper fills",
                n_fills=int((fl["status"] == "filled").sum()) if len(fl) else 0, fees=float(fl["fee"].sum()) if len(fl) else 0.0, avg_slippage_bps=avg_slip)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True); od.to_csv(os.path.join(out_dir, "orders.csv"), index=False); ts.to_csv(os.path.join(out_dir, "timeseries.csv"), index=False)
        cd.to_csv(os.path.join(out_dir, "equity.csv"), index=False)
        pd.DataFrame(fills_log).to_csv(os.path.join(out_dir, "fills.csv"), index=False)
        if len(pnl_sym): pnl_sym.to_csv(os.path.join(out_dir, "pnl_by_symbol.csv"))
        json.dump(summ, open(os.path.join(out_dir, "summary.json"), "w"), indent=2, default=str)
    print(f"[{tag}] done | cycles={summ['cycles']} orders={summ['n_orders']} | equity {eq0:,.2f} -> {eqf:,.2f} ({summ['ret_bps']:+.2f} bps)")
    summ["_pnl_table"] = pnl_sym[["fills", "traded_notional", "pnl"]].round(2).to_string() if len(pnl_sym) else ""
    return od, cd, ts, summ
