"""Free historical data from Binance Vision (static, unauthenticated): spot 1-second klines (taker-buy volume), spot aggTrades (exchange-timestamped, aggressor side),
USD-M futures bookTicker (tick-level best bid/ask + sizes -> real historical L1). Files are streamed/chunked and cached; a missing day is logged and skipped."""
import io, os, zipfile
import numpy as np, pandas as pd, requests
from . import lab as L

BASE = "https://data.binance.vision/data"
def vision_url(market, kind, symbol, date, interval=None):
    seg = "spot" if market == "spot" else "futures/um"; stem = f"{symbol}-{interval}-{date}" if kind == "klines" else f"{symbol}-{kind}-{date}"
    return f"{BASE}/{seg}/daily/{kind}/{symbol}/" + (f"{interval}/" if kind == "klines" else "") + stem + ".zip"

def _fetch(url, cache_dir):
    os.makedirs(cache_dir, exist_ok=True); p = os.path.join(cache_dir, os.path.basename(url))
    if os.path.exists(p) and os.path.getsize(p) > 100: return p
    r = requests.get(url, timeout=120, stream=True); r.raise_for_status()
    with open(p + ".part", "wb") as f:
        for ch in r.iter_content(1 << 20): f.write(ch)
    os.replace(p + ".part", p); return p

def _ts_seconds(x):
    x = np.asarray(x, float); return np.where(x > 1e14, x / 1e6, np.where(x > 1e11, x / 1e3, x))      # us / ms / s (spot switched to microseconds in 2025)

def read_zip_csv(path, names, chunksize=None):
    z = zipfile.ZipFile(path); f = z.open(z.namelist()[0]); head = f.readline().decode().strip().split(","); f.close(); skip = 0 if head[0].replace(".", "").isdigit() else 1
    return pd.read_csv(z.open(z.namelist()[0]), header=None, names=names, skiprows=skip, chunksize=chunksize)

def klines_1s(path):
    names = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_vol", "n_trades", "taker_buy_base", "taker_buy_quote", "ignore"]; d = read_zip_csv(path, names)
    d["ts"] = _ts_seconds(d["open_time"]); return d

def aggtrades(path):
    d = read_zip_csv(path, ["agg_id", "price", "qty", "first_id", "last_id", "t", "buyer_maker", "best_match"]); d["buyer_maker"] = d["buyer_maker"].astype(str).str.lower().isin(["true", "1"])
    return pd.DataFrame(dict(ts=_ts_seconds(d["t"]), price=d["price"].astype(float), qty=d["qty"].astype(float), side=np.where(d["buyer_maker"], -1, 1)))

def bookticker_grid(path, grid_seconds=5, chunksize=2_000_000, name="bt"):
    names = ["update_id", "bid", "bq", "ask", "aq", "t_tx", "t_ev"]; parts = []; t0 = None
    for ch in read_zip_csv(path, names, chunksize=chunksize):
        ts = _ts_seconds(ch["t_tx"]); t0 = ts[0] if t0 is None else t0; ch = ch.assign(bin=((ts - t0) // grid_seconds).astype(int), n=1); parts.append(ch.groupby("bin").agg(bid=("bid", "last"), bq=("bq", "last"), ask=("ask", "last"), aq=("aq", "last"), n=("n", "sum")))
    g = pd.concat(parts); g = g.groupby(level=0).agg(bid=("bid", "last"), bq=("bq", "last"), ask=("ask", "last"), aq=("aq", "last"), n=("n", "sum")).reindex(range(int(g.index.max()) + 1))
    stale = g["bid"].isna().astype(int).values; g[["bid", "bq", "ask", "aq"]] = g[["bid", "bq", "ask", "aq"]].ffill(); g["n"] = g["n"].fillna(0)
    df = pd.DataFrame(dict(bid1=g["bid"].values, ask1=g["ask"].values, bq1=g["bq"].values, aq1=g["aq"].values)); df["mid"] = (df["bid1"] + df["ask1"]) / 2; df["ts"] = t0 + np.arange(len(df)) * grid_seconds
    df["stale"] = stale; df["n_buy"] = g["n"].values; df["n_sell"] = 0.0                                    # quote-update count lives in n_buy (activity proxy for the Hawkes leg)
    ds = L.finalize_dataset(df.dropna(subset=["bid1", "ask1"]).reset_index(drop=True), name, "real_lob", "lob", generator="binance_vision_bookTicker"); ds.attrs["fee_class"] = "crypto"; return ds

def klines_to_bars_dataset(d, name, grid_seconds=5, half_spread_bps=0.5):
    d = d.sort_values("ts").reset_index(drop=True); g = (d["ts"].values // grid_seconds).astype(int); agg = d.groupby(g).agg(close=("close", "last"), high=("high", "max"), low=("low", "min"), volume=("volume", "sum"), taker_buy_base=("taker_buy_base", "sum"))
    out = pd.DataFrame(dict(ts=agg.index.values * grid_seconds, open=agg["close"].values, high=agg["high"].values, low=agg["low"].values, close=agg["close"].values, volume=agg["volume"].values, taker_buy_base=agg["taker_buy_base"].values))
    ds = L.bars_to_dataset(out, name, half_spread_bps=half_spread_bps, grid_seconds=grid_seconds, fee_class="crypto", generator="binance_vision_klines1s"); return ds

def fetch(symbol, dates, kind="bookTicker", cache_dir="data/historical", grid_seconds=5, log=print):
    out = []
    for dt in dates:
        try:
            if kind == "bookTicker": out.append(bookticker_grid(_fetch(vision_url("um", "bookTicker", symbol, dt), cache_dir), grid_seconds, name=f"H_lob_{symbol}_{dt}"))
            elif kind == "klines1s": out.append(klines_to_bars_dataset(klines_1s(_fetch(vision_url("spot", "klines", symbol, dt, "1s"), cache_dir)), f"H_bars_{symbol}_{dt}", grid_seconds))
            log(f"[hist] {kind} {symbol} {dt}: ok {len(out[-1])} steps")
        except Exception as e: log(f"[hist] {kind} {symbol} {dt}: SKIPPED ({type(e).__name__}: {str(e)[:80]})")
    return out
