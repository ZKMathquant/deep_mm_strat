"""Market-shock scenario generator. Every scenario returns {symbol: DataFrame(bid, ask, bq, aq)} on the 5-second grid plus a `truth` dict (shock window).
Base dynamics = Hawkes-flow LOB with a calm/turbulent regime chain (mmlab.lab.gen_flow_lob); the shock is an overlay with a KNOWN start/end so
plots and metrics can be read against it."""
import numpy as np, pandas as pd
from .lab import gen_flow_lob

LEVELS = {"BTC/USD": (60_000.0, 0.5), "ETH/USD": (2_500.0, 0.05), "SPY": (500.0, 0.01)}
SCENARIOS = {
    "calm_control":      "no shock: regime-switching base with a modest planted signal",
    "null_control":      "no predictability at all (negative control): any profit is a false positive",
    "alpha_decay":       "signal present, then vanishes at the midpoint",
    "flash_crash":       "-4% in 2 minutes, spread x9, depth -90%, partial 70% rebound",
    "liquidity_drought": "20 minutes of depth -90%, spread x6, volatility x3",
    "vol_regime_shift":  "volatility x4 and spread x2 from the midpoint onward",
    "news_jump":         "+1.5% jump in one step, then decaying volatility / spread",
    "trend_burst":       "30 minutes of persistent drift with one-sided book",
    "spoof_layering":    "fake one-sided depth bursts that do NOT move price (adversarial for queue-imbalance signals)",
    "toxic_flow":        "20 minutes in which queue imbalance genuinely predicts the next step (informed flow)",
}

def _rebuild(d, ret, spread, bq, aq):
    mid0 = float(d["mid"].iloc[0]); ret = ret.copy(); ret[0] = 0.0; mid = mid0 * np.exp(np.cumsum(ret))
    spread = np.maximum(spread, 1e-9); return pd.DataFrame(dict(bid=mid - spread / 2, ask=mid + spread / 2, bq=np.maximum(bq, 1e-6), aq=np.maximum(aq, 1e-6)))

def _overlay(name, d, t0, rng):
    n = len(d); mid = d["mid"].values; ret = np.r_[0.0, np.diff(np.log(mid))]; spread = d["spread"].values.copy(); bq = d["bq1"].values.copy(); aq = d["aq1"].values.copy(); end = t0
    qi = np.tanh((bq - aq) / (bq + aq + 1e-9) * 2.0)
    if name == "flash_crash":
        end = min(n, t0 + 144); ret[t0:t0 + 24] += -0.04 / 24; ret[t0 + 24:end] += 0.028 / max(end - t0 - 24, 1)
        k = np.arange(end - t0); bump = np.sin(np.pi * k / max(end - t0, 1)) ** 2; spread[t0:end] *= (1 + 8 * bump); bq[t0:end] *= (1 - 0.9 * bump); aq[t0:end] *= (1 - 0.6 * bump)
        bq[t0:t0 + 24] *= 0.3
    elif name == "liquidity_drought":
        end = min(n, t0 + 240); ret[t0:end] *= 3; spread[t0:end] *= 6; bq[t0:end] *= 0.1; aq[t0:end] *= 0.1
    elif name == "vol_regime_shift":
        end = n; ret[t0:] *= 4; spread[t0:] *= 2
    elif name == "news_jump":
        end = min(n, t0 + 120); ret[t0] += 0.015; k = np.arange(end - t0 - 1); dec = np.exp(-k / 40.0); ret[t0 + 1:end] *= (1 + 3 * dec); spread[t0 + 1:end] *= (1 + 3 * dec)
    elif name == "trend_burst":
        end = min(n, t0 + 360); ret[t0:end] += 0.5e-4; bq[t0:end] *= 1.4; aq[t0:end] *= 0.8
    elif name == "spoof_layering":
        end = n
        for j, s0 in enumerate(range(t0, n - 24, 120)):
            if j % 2 == 0: bq[s0:s0 + 24] *= 6
            else: aq[s0:s0 + 24] *= 6
    elif name == "toxic_flow":
        end = min(n, t0 + 240); lagged = np.r_[0.0, qi[:-1]]; ret[t0:end] += 2e-4 * np.tanh(2 * lagged[t0:end])
    return ret, spread, bq, aq, end

def make_scenario(name, n_steps=1440, seed=0, symbols=("BTC/USD", "ETH/USD", "SPY"), shock_frac=0.5):
    if name not in SCENARIOS: raise KeyError(f"unknown scenario {name!r}; choose from {list(SCENARIOS)}")
    rng = np.random.default_rng(seed); streams, t0 = {}, int(n_steps * shock_frac); end = t0
    common = rng.standard_normal(n_steps) * 1.4e-4            # shared market factor (bps-scale), so assets are correlated in calm periods too
    for j, s in enumerate(symbols):
        mid0, tick = LEVELS.get(s, (100.0, 0.01)); beta = 0.0 if name == "null_control" else 0.9
        d = gen_flow_lob(n_steps, seed=seed * 100 + j + 1, beta=beta, regime_mode="switching", mid0=mid0, tick=tick,
                         break_at=(n_steps // 2 if name == "alpha_decay" else None), break_beta=(0.0 if name == "alpha_decay" else None), name=f"{name}_{s}")
        ret, spread, bq, aq, end = _overlay(name, d, t0, rng) if name in ("flash_crash", "liquidity_drought", "vol_regime_shift", "news_jump", "trend_burst", "spoof_layering", "toxic_flow") \
            else (np.r_[0.0, np.diff(np.log(d["mid"].values))], d["spread"].values, d["bq1"].values, d["aq1"].values, t0)
        load = np.full(n_steps, [0.8, 0.65, 0.5, 0.4][j % 4])
        if name in ("flash_crash", "liquidity_drought", "news_jump", "vol_regime_shift"): load[t0:end] = 1.6          # correlations jump toward 1 under stress
        streams[s] = _rebuild(d, ret + load * common, spread, bq, aq)
    return streams, dict(name=name, description=SCENARIOS[name], shock_start=t0, shock_end=end, n_steps=n_steps, seed=seed)

def real_streams(path, venue="coinbase", max_steps=None):
    """Load recorded real L2 sessions (*.pkl, *.pkl.gz written by scripts/collect_lob.py) into replayable streams keyed like Alpaca symbols."""
    import os, gzip, pickle
    from .lab import snapshots_to_grid, GRID_SECONDS
    out = {}; files = []
    for root, _, fs in os.walk(path):
        for f in fs:
            if f.startswith("lob_") and (f.endswith(".pkl") or f.endswith(".pkl.gz")): files.append(os.path.join(root, f))
    for p in sorted(files):
        v, sym = os.path.basename(p).split("_")[1:3]
        if venue and v != venue: continue
        op = gzip.open if p.endswith(".gz") else open
        snaps, trades = pickle.load(op(p, "rb")); d = snapshots_to_grid(snaps, trades, GRID_SECONDS, f"{v}_{sym}")
        key = {"BTC-USD": "BTC/USD", "ETH-USD": "ETH/USD", "XBTUSD": "BTC/USD", "ETHUSD": "ETH/USD", "BTCUSDT": "BTC/USD", "ETHUSDT": "ETH/USD"}.get(sym, sym)
        out[key] = pd.DataFrame(dict(bid=d["bid1"], ask=d["ask1"], bq=d["bq1"], aq=d["aq1"])).iloc[:max_steps] if max_steps else pd.DataFrame(dict(bid=d["bid1"], ask=d["ask1"], bq=d["bq1"], aq=d["aq1"]))
    return out
