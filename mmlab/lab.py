"""mmlab.lab -- research engine (generated from the research notebook; notebook and repo share one source of truth).
Schema, causal stat-mech/microstructure features, regime model, synthetic generators, real-data loaders, backtester, models, RL policy, reports."""
import os, sys, time, math, json, warnings, base64, io, zipfile, textwrap, subprocess, itertools, pickle
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from collections import defaultdict, deque
import numpy as np
import pandas as pd
from scipy import optimize, signal as sps, stats
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 40)

def _ensure(pkg, pip_name=None):
    try:
        __import__(pkg)
    except ImportError:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pip_name or pkg])
        except Exception:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", pip_name or pkg])

for _p, _n in (("requests", None), ("matplotlib", None)):
    _ensure(_p, _n)
import requests
import matplotlib
if 'ipykernel' not in sys.modules: matplotlib.use('Agg')
import matplotlib.pyplot as plt
try:
    from IPython.display import display
except Exception:
    display = print

try:
    import torch, torch.nn as nn
    TORCH = True
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
except Exception:
    TORCH, DEVICE = False, "cpu"

ON_KAGGLE = os.path.exists("/kaggle/working")
ON_COLAB = "google.colab" in sys.modules
WORKDIR = os.environ.get("MM_WORKDIR") or ("/kaggle/working" if ON_KAGGLE else ("/content" if ON_COLAB else os.path.abspath("./lab_outputs")))
os.makedirs(WORKDIR, exist_ok=True)
CACHE = os.path.join(WORKDIR, "cache"); os.makedirs(CACHE, exist_ok=True)
print(f"python {sys.version.split()[0]} | torch={TORCH} ({DEVICE}) | kaggle={ON_KAGGLE} colab={ON_COLAB} | workdir={WORKDIR}")


# ============================ GLOBAL CONFIG ============================
SEED = 7
rng_global = np.random.default_rng(SEED)

# FAST_MODE=True shrinks every data volume / epoch count: use it to smoke-test the whole notebook
# in ~2-4 minutes. Set False for the paper-grade run.
FAST_MODE = bool(int(os.environ.get("MM_FAST", "0")))      # env MM_FAST=1 overrides
ALLOW_NETWORK = bool(int(os.environ.get("MM_NET", "1")))   # False -> skip every real-data download/collection (synthetic-only run)

# ---- common clock: every dataset is resampled onto one fixed grid of GRID_SECONDS ----
GRID_SECONDS = 5
HORIZON = 12                  # prediction horizon in grid steps  (12 x 5s = 60s)
LATENCY_STEPS = 1             # decision at t is executed at t+LATENCY_STEPS (no same-bar fills)
EMBARGO = 2 * HORIZON         # purge gap between train and test blocks
TRAIN_FRAC = 0.5              # "train on half, test on the other half"
VAL_FRAC_OF_TRAIN = 0.3       # tail of the TRAIN half used for threshold / policy selection (never test)

# ---- cost model (applied in the backtester; stress-tested 1x / 1.5x / 2x / 3x) ----
FEE_BPS_PER_SIDE = 1.0        # taker fee + exchange/regulatory, per side, in bps
COST_STRESS = [1.0, 1.5, 2.0, 3.0]   # multiplies half-spread + fee
IMPACT_COEF = 0.0             # extra sqrt-impact term; kept 0 for 1-lot paper sizes (documented)

# ---- feature windows (grid steps) ----
W_FAST, W_MID, W_SLOW = 6, 36, 180
HAWKES_BIN = 1                # counts are per grid step

# ---- model / policy ----
RIDGE_ALPHA = 10.0
GATE_TAU_GRID = [0.0, 0.5, 0.6, 0.7, 0.8]   # P(calm) thresholds tried on the validation tail
THETA_GRID = [0.0, 0.5, 1.0, 1.5, 2.0]      # |score| / sigma_score entry thresholds tried on validation
RL_SWEEPS = 6 if FAST_MODE else 25
RL_LAMBDA = 0.5               # variance penalty on per-step PnL inside the RL reward
SEQ_WINDOW = 24               # window length for the deep sequence model
SEQ_EPOCHS = 2 if FAST_MODE else (30 if DEVICE == "cuda" else 12)
SEQ_HIDDEN = 64 if DEVICE == "cuda" else 32           # T4: wider CNN-LSTM
SEQ_BATCH = 1024 if DEVICE == "cuda" else 256

# ---- planted signal strength for the positive controls (bps of return per 1 sd of latent pressure, per step; noise sd ~1.6 bps) ----
PLANTED_BETA = 1.0
BETA_SWEEP = [0.0, 0.3, 0.6, 1.0] if FAST_MODE else [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.4]

# ---- data volumes ----
N_SYNTH_STEPS = 6_000 if FAST_MODE else 40_000       # grid steps per synthetic dataset (40k x 5s ~ 55h)
SYNTH_SEEDS = [11, 12] if FAST_MODE else [11, 12, 13, 14]
CRYPTO_COLLECT_MINUTES = 0.5 if FAST_MODE else 60     # live L2 collection (all venue/symbol pairs run CONCURRENTLY, so wall-clock = this value)
MIN_STEPS_REAL_LOB = 150 if FAST_MODE else 500        # real LOB sessions shorter than this many 5s steps are dropped (and the audit says so)
CRYPTO_COLLECT_HZ = 2.0       # Binance polls/sec per symbol (Kraken is capped at 0.5/sec to respect its public rate limit)
CRYPTO_SYMBOLS = {"coinbase": ["BTC-USD", "ETH-USD"], "kraken": ["XBTUSD", "ETHUSD"], "binance": ["BTCUSDT", "ETHUSDT"]}   # unreachable venues are logged + skipped (Binance geo-blocks some US IPs)
KLINE_SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT"]
KLINE_DAYS = 2 if FAST_MODE else 14
YF_SYMBOLS = ["AAPL", "MSFT", "NVDA", "AMZN", "SPY", "QQQ"]   # yfinance 1m bars (last 7 days only)
LOBSTER_DIR = os.path.join(WORKDIR, "lobster")        # drop LOBSTER sample *_orderbook_*.csv / *_message_*.csv here

# ---- paper trading ----
HF_SESSION_MINUTES = 60
RUN_MOCK_SESSION = True          # plumbing test of the live loop (a few simulated minutes, no network)
PUSH_TO_KAGGLE = False           # True -> build the kernel notebook AND push (starts a Kaggle run) via the Kaggle API
KAGGLE_SLUG = "mm-statmech-paper-trader"
RUN_LIVE_ALPACA = False          # True -> run the bounded session HERE against Alpaca PAPER (needs ALPACA_API_KEY / ALPACA_SECRET_KEY)
ALPACA_UNIVERSE = ["BTC/USD", "ETH/USD", "SOL/USD", "AAPL", "MSFT", "NVDA", "AMZN", "SPY", "QQQ"]

# ---- credentials: env var -> Colab secrets -> Kaggle secrets (checked independently per key). Paper trading ONLY. ----
def _from_secrets(name):
    try:
        from google.colab import userdata
        v = userdata.get(name)
        if v: return v, "Colab secrets"
    except Exception: pass
    try:
        from kaggle_secrets import UserSecretsClient
        v = UserSecretsClient().get_secret(name)
        if v: return v, "Kaggle secrets"
    except Exception: pass
    return "", None
def resolve_credential(name):
    v = os.environ.get(name, "")
    return (v, "environment variable") if v else _from_secrets(name)


# ============================ SHARED CORE (schema, causal features, regime model, policies) ============================
# Kept as ONE source string so the exact same code is (a) exec'd here for research and (b) written verbatim into the
# deployable paper_trader.py -- the research and the live trader cannot drift apart.
CORE_SRC = r'''
# ============================ UNIFIED SCHEMA + SYNTHETIC GENERATORS ============================
# Every dataset -> DataFrame on a fixed GRID_SECONDS clock with (at least) these columns:
#   mid, bid1, ask1, bq1, aq1                     (L1, required)
#   bq2..bq5, aq2..aq5                            (depth, optional -> NaN if the source has none)
#   buy_vol, sell_vol, n_buy, n_sell              (aggressor flow, optional -> NaN)
# df.attrs: name, family in {real_lob, real_bars, synthetic}, kind in {lob, bars}, generator, truth
N_LEVELS = 5
L1_COLS = ["mid", "bid1", "ask1", "bq1", "aq1"]
DEPTH_COLS = [f"{s}{k}" for k in range(2, N_LEVELS + 1) for s in ("bq", "aq")]
FLOW_COLS = ["buy_vol", "sell_vol", "n_buy", "n_sell"]

def finalize_dataset(df, name, family, kind, generator="", truth=None, tick=None):
    df = df.copy().reset_index(drop=True)
    for c in DEPTH_COLS + FLOW_COLS:
        if c not in df.columns:
            df[c] = np.nan
    df["spread"] = df["ask1"] - df["bid1"]
    df["spread_bps"] = 1e4 * df["spread"] / df["mid"]
    df.attrs.update(dict(name=name, family=family, kind=kind, generator=generator,
                         truth=truth or {}, tick=tick))
    return df


# ============================ CAUSAL FEATURES: microstructure + stat-mech/econophysics ============================
BASE_FEATS = ["qi1", "qi_active", "micro_edge_bps", "ofi", "ret_fast", "ret_mid"]
SM_FEATS = ["ke_mid", "p_mid", "temperature", "entropy", "vacuum", "spread_rel", "hawkes_ratio"]
FLOW_FEATS = ["flow_imb", "hawkes_flow_ratio"]
ALL_SNAPSHOT_FEATS = BASE_FEATS + SM_FEATS

def _roll(x, w, fn="mean", minp=None):
    return getattr(pd.Series(x).rolling(w, min_periods=minp or max(2, w // 3)), fn)().values

def _safe_div(a, b, eps=1e-12):
    return a / np.where(np.abs(b) < eps, np.nan, b)

# ---------- discrete-time Hawkes (exponential kernel) on per-step activity counts ----------
def _hawkes_x(counts, beta):
    """x_t = sum_{k>=1} exp(-beta*(k-1)) * N_{t-k}  via a one-pole filter; causal (uses counts up to t-1)."""
    ed = math.exp(-beta)
    y = sps.lfilter([1.0], [1.0, -ed], np.asarray(counts, float))      # y_t = N_t + ed*y_{t-1}
    return np.r_[0.0, y[:-1]]

def fit_hawkes_grid(counts):
    """Poisson QMLE for lambda_t = mu + alpha * x_t(beta). Returns dict(mu, alpha, beta, branching, ll_gain)."""
    c = np.nan_to_num(np.asarray(counts, float), nan=0.0); c = np.maximum(c, 0)
    if len(c) < 200 or c.sum() == 0: return dict(mu=float(c.mean() or 1.0), alpha=0.0, beta=1.0, branching=0.0, ll_gain=0.0)
    def nll(p):
        mu, al, be = np.exp(p); x = _hawkes_x(c, be); lam = mu + al * x + 1e-9
        return float(np.sum(lam - c * np.log(lam)))
    m0 = max(c.mean(), 1e-3); best = None
    for b0 in (0.1, 0.5, 1.5):
        r = optimize.minimize(nll, np.log([m0 * 0.6, m0 * 0.2, b0]), method="L-BFGS-B", bounds=[(-8, 8), (-10, 3), (-5, 3)])
        if best is None or r.fun < best.fun: best = r
    mu, al, be = np.exp(best.x); pois0 = float(np.sum(m0 - c * np.log(m0)))
    return dict(mu=float(mu), alpha=float(al), beta=float(be), branching=float(al / (math.exp(be) - 1 + 1e-12)), ll_gain=float(pois0 - best.fun))

def activity_series(df, use_flow=False):
    """Per-step 'event count' for the Hawkes leg. use_flow=True and trade counts exist -> true trade counts.
    Otherwise a SNAPSHOT-ONLY proxy (quote activity): |price move| in ticks-equivalent + any L1 size change."""
    if use_flow and df["n_buy"].notna().any():
        return (df["n_buy"].fillna(0) + df["n_sell"].fillna(0)).values.astype(float)
    mid = df["mid"].values; r = np.abs(np.diff(mid, prepend=mid[0]))
    scale = np.nanmedian(r[r > 0]) if np.any(r > 0) else 1.0
    a = np.minimum(r / (scale + 1e-12), 20.0)
    if df["bq1"].notna().any():
        chg = (np.abs(np.diff(df["bq1"].values, prepend=df["bq1"].values[0])) + np.abs(np.diff(df["aq1"].values, prepend=df["aq1"].values[0])))
        a = a + (chg > 0).astype(float)
    return a

def fit_feature_params(df_train, H):
    """Everything that must be ESTIMATED lives here and is fit on the TRAIN block only."""
    fp = {}
    fp["hawkes"] = fit_hawkes_grid(activity_series(df_train))
    fp["hawkes_flow"] = fit_hawkes_grid(activity_series(df_train, use_flow=True)) if df_train["n_buy"].notna().any() else None
    # active depth: which book level's imbalance co-moves with future returns (weights from TRAIN only)
    w = np.ones(N_LEVELS)
    if df_train["bq2"].notna().any():
        mid = df_train["mid"].values; fr = np.r_[mid[H:] / mid[:-H] - 1, [np.nan] * H]
        ws = []
        for k in range(1, N_LEVELS + 1):
            q = _safe_div(df_train[f"bq{k}"].values - df_train[f"aq{k}"].values, df_train[f"bq{k}"].values + df_train[f"aq{k}"].values)
            m = np.isfinite(q) & np.isfinite(fr)
            ws.append(np.corrcoef(q[m], fr[m])[0, 1] if m.sum() > 100 else 0.0)
        w = np.nan_to_num(np.array(ws)); w = w if np.abs(w).sum() > 1e-9 else np.ones(N_LEVELS)
    fp["active_w"] = w.tolist()
    return fp

def build_features(df, fp, use_flow=False):
    """Fully causal feature frame (row t uses information up to and including grid step t)."""
    n = len(df); mid = df["mid"].values.astype(float)
    r1 = np.r_[0.0, np.diff(np.log(mid))] * 1e4                          # step return, bps
    X = pd.DataFrame(index=df.index)
    bq1, aq1 = df["bq1"].values, df["aq1"].values; has_book = np.isfinite(bq1).any()
    X["qi1"] = np.nan_to_num(_safe_div(bq1 - aq1, bq1 + aq1)) if has_book else 0.0
    # active-depth imbalance (weights fit on train)
    if df["bq2"].notna().any():
        w = np.array(fp["active_w"]); num = np.zeros(n); den = np.sum(np.abs(w)) + 1e-12
        for k in range(1, N_LEVELS + 1):
            qk = np.nan_to_num(_safe_div(df[f"bq{k}"].values - df[f"aq{k}"].values, df[f"bq{k}"].values + df[f"aq{k}"].values))
            num += w[k - 1] * qk
        X["qi_active"] = num / den
    else:
        X["qi_active"] = X["qi1"]
    if has_book:
        micro = (df["ask1"].values * bq1 + df["bid1"].values * aq1) / (bq1 + aq1)
        X["micro_edge_bps"] = np.nan_to_num(1e4 * (micro - mid) / mid)
        # Cont-Kukanov-Stoikov level-1 order-flow imbalance
        bp, ap = df["bid1"].values, df["ask1"].values
        dbp = np.diff(bp, prepend=bp[0]); dap = np.diff(ap, prepend=ap[0])
        bq_prev = np.r_[bq1[0], bq1[:-1]]; aq_prev = np.r_[aq1[0], aq1[:-1]]
        e = (np.where(dbp >= 0, bq1, 0) - np.where(dbp <= 0, bq_prev, 0) - np.where(dap <= 0, aq1, 0) + np.where(dap >= 0, aq_prev, 0))
        depth_ref = _roll(0.5 * (bq1 + aq1), W_SLOW, "mean") + 1e-9
        X["ofi"] = np.nan_to_num(_roll(e / depth_ref, W_FAST, "sum"))
        mass = np.nan_to_num(0.5 * (bq1 + aq1) / depth_ref, nan=1.0)
    else:
        X["micro_edge_bps"] = 0.0; X["ofi"] = 0.0; mass = np.ones(n)
    X["ret_fast"] = _roll(r1, W_FAST, "sum"); X["ret_mid"] = _roll(r1, W_MID, "sum")
    # ---- stat-mech: particle analogy. velocity=step return, mass=displayed depth relative to its slow mean ----
    ke = 0.5 * mass * r1 ** 2; p = mass * r1
    X["ke_mid"] = np.log1p(_roll(ke, W_MID, "mean")); X["p_mid"] = _roll(p, W_MID, "sum")
    X["temperature"] = np.log(_roll(r1 ** 2, W_SLOW, "mean") + 1e-6)
    if df["bq2"].notna().any():
        prof = np.stack([df[f"{s}{k}"].values for k in range(1, N_LEVELS + 1) for s in ("bq", "aq")], 1)
        pp = prof / (prof.sum(1, keepdims=True) + 1e-12); X["entropy"] = np.nan_to_num(-(pp * np.log(pp + 1e-12)).sum(1))
        depth_tot = prof.sum(1)
    elif has_book:
        X["entropy"] = 0.0; depth_tot = bq1 + aq1
    else:
        X["entropy"] = 0.0; depth_tot = np.ones(n)
    X["vacuum"] = -np.nan_to_num(np.log(pd.Series(depth_tot + 1e-9).rolling(W_FAST, min_periods=2).mean().values) -
                                  np.log(pd.Series(depth_tot + 1e-9).rolling(W_SLOW, min_periods=10).mean().values))
    spr = df["spread_bps"].values; X["spread_rel"] = np.nan_to_num(_safe_div(spr, _roll(spr, W_SLOW, "median")), nan=1.0)
    h = fp["hawkes"]; act = activity_series(df)
    lam = h["mu"] + h["alpha"] * _hawkes_x(act, h["beta"]); base = h["mu"] / max(1 - h["branching"], 0.05)
    X["hawkes_ratio"] = np.log(np.maximum(lam, 1e-6) / (base + 1e-9))
    if use_flow:
        bv, sv = df["buy_vol"].values, df["sell_vol"].values
        X["flow_imb"] = np.nan_to_num(_roll(bv - sv, W_FAST, "sum") / (_roll(bv + sv, W_FAST, "sum") + 1e-9))
        hf = fp.get("hawkes_flow")
        if hf is not None:
            act_f = activity_series(df, use_flow=True); lam_f = hf["mu"] + hf["alpha"] * _hawkes_x(act_f, hf["beta"])
            X["hawkes_flow_ratio"] = np.log(np.maximum(lam_f, 1e-6) / (hf["mu"] / max(1 - hf["branching"], 0.05) + 1e-9))
        else:
            X["hawkes_flow_ratio"] = 0.0
    X = X.replace([np.inf, -np.inf], np.nan)
    return X

def make_labels(df, H, L):
    """y_t = realised log-return (bps) from the EXECUTION step t+L to t+L+H -- exactly what a decision at t can capture."""
    lm = np.log(df["mid"].values.astype(float)); n = len(lm); y = np.full(n, np.nan)
    if n > L + H: y[: n - L - H] = (lm[L + H:] - lm[L: n - H]) * 1e4
    return y

# ---------- regime model (stat-mech state): GMM on thermodynamic variables, fit on TRAIN only ----------
REGIME_COLS = ["ke_mid", "temperature", "spread_rel", "hawkes_ratio"]
class RegimeModel:
    def __init__(self, k=2, seed=SEED): self.k, self.seed = k, seed
    def fit(self, X):
        Z = X[REGIME_COLS].dropna(); self.mu, self.sd = Z.mean(), Z.std() + 1e-9
        self.gmm = GaussianMixture(self.k, covariance_type="full", n_init=3, random_state=self.seed, reg_covar=1e-4).fit(((Z - self.mu) / self.sd).values)
        self.calm = int(np.argmin(self.gmm.means_[:, 0]))     # calm = lowest kinetic energy component
        return self
    def p_calm(self, X):
        Z = ((X[REGIME_COLS] - self.mu) / self.sd); ok = Z.notna().all(1).values; out = np.full(len(X), np.nan)
        if ok.any(): out[ok] = self.gmm.predict_proba(Z.values[ok])[:, self.calm]
        return out
    def to_json(self):
        return dict(cols=REGIME_COLS, mu=self.mu.tolist(), sd=self.sd.tolist(), weights=self.gmm.weights_.tolist(), means=self.gmm.means_.tolist(),
                    covs=self.gmm.covariances_.tolist(), calm=self.calm)


class PortableRegime:
    """Inference-only regime model rebuilt from RegimeModel.to_json() -- pure numpy/scipy, no sklearn needed at deploy time."""
    def __init__(self, js):
        self.cols = js["cols"]; self.mu = np.array(js["mu"]); self.sd = np.array(js["sd"]); self.w = np.array(js["weights"])
        self.means = np.array(js["means"]); self.covs = np.array(js["covs"]); self.calm = int(js["calm"])
    def p_calm(self, X):
        Z = (X[self.cols].values.astype(float) - self.mu) / self.sd; ok = np.isfinite(Z).all(1); out = np.full(len(X), np.nan)
        if ok.any():
            lp = np.stack([np.log(self.w[k] + 1e-300) + np.atleast_1d(stats.multivariate_normal(self.means[k], self.covs[k], allow_singular=True).logpdf(Z[ok])) for k in range(len(self.w))], 1)
            lp -= lp.max(1, keepdims=True); p = np.exp(lp); p /= p.sum(1, keepdims=True); out[ok] = p[:, self.calm]
        return out

def apply_min_hold(raw, min_hold):
    """raw in {-1,0,1}; once the position changes it is held at least min_hold steps (turnover throttle)."""
    pos = np.zeros(len(raw)); cur = 0.0; since = 10**9
    for t in range(len(raw)):
        if raw[t] != cur and since >= min_hold:
            cur = raw[t]; since = 0
        else:
            since += 1
        pos[t] = cur
    return pos


# ---------- policies ----------
def thr_policy(score, sigma, theta, gate=None, tau=0.0, min_hold=HORIZON // 2):
    raw = np.where(np.abs(score) > theta * sigma, np.sign(score), 0.0)
    if gate is not None: raw = np.where(np.nan_to_num(gate, nan=0.0) >= tau, raw, 0.0)
    return apply_min_hold(np.nan_to_num(raw), min_hold)

class QPolicy:
    """Tabular Q-learning over (score bucket x calm bucket x spread bucket x current position) -> target position in {-1,0,+1}.
    Offline: swept over the policy block with an explicit cost + variance-penalised reward (price-taker; no impact on the tape)."""
    ACTIONS = np.array([-1.0, 0.0, 1.0])
    def __init__(self, n_sbin=9, gamma=0.9, lr=0.15, sweeps=RL_SWEEPS, lam=RL_LAMBDA, seed=SEED):
        self.nb, self.gamma, self.lr, self.sweeps, self.lam, self.seed = n_sbin, gamma, lr, sweeps, lam, seed
        self.Q = np.zeros((n_sbin, 3, 3, 3, 3))
    def fit_edges(self, score_ref):
        qs = np.quantile(score_ref[np.isfinite(score_ref)], np.linspace(0, 1, self.nb + 1)[1:-1]); self.edges = np.unique(qs); return self
    def state(self, score, pcalm, spr_rel):
        sb = np.clip(np.searchsorted(self.edges, np.nan_to_num(score)), 0, self.nb - 1)
        cb = np.digitize(np.nan_to_num(pcalm, nan=0.0), [0.33, 0.66]); spb = np.digitize(np.nan_to_num(spr_rel, nan=1.0), [0.9, 1.5]); return sb, cb, spb
    def train(self, series):
        """series: list of dict(score, pcalm, spr_rel, r_next (return earned by a position taken at t, latency-aligned), cost_rate)"""
        r = np.random.default_rng(self.seed); self.Q[:] = 0.0
        for sweep in range(self.sweeps):
            eps = max(0.05, 0.3 * (1 - sweep / max(self.sweeps, 1)))
            for s in series:
                sb, cb, spb = self.state(s["score"], s["pcalm"], s["spr_rel"]); rn, cr = s["r_next"], s["cost_rate"]; pos = 1; n = len(sb)
                for t in range(n - 1):
                    if r.random() < eps: a = int(r.integers(0, 3))
                    else: a = int(np.argmax(self.Q[sb[t], cb[t], spb[t], pos]))
                    newp = a; ret = self.ACTIONS[a] * rn[t]
                    reward = 1e4 * (ret - abs(self.ACTIONS[a] - self.ACTIONS[pos]) * cr[t]) - self.lam * (1e4 * ret) ** 2 * 1e-2
                    nxt = self.Q[sb[t + 1], cb[t + 1], spb[t + 1], newp].max()
                    self.Q[sb[t], cb[t], spb[t], pos, a] += self.lr * (reward + self.gamma * nxt - self.Q[sb[t], cb[t], spb[t], pos, a]); pos = newp
        return self
    def act(self, score, pcalm, spr_rel):
        sb, cb, spb = self.state(score, pcalm, spr_rel); pos = 1; out = np.zeros(len(sb))
        for t in range(len(sb)):
            a = int(np.argmax(self.Q[sb[t], cb[t], spb[t], pos])); out[t] = self.ACTIONS[a]; pos = a
        return out
    def to_json(self): return dict(Q=self.Q.tolist(), edges=self.edges.tolist(), nb=self.nb)


'''
exec(CORE_SRC)
print("core loaded:", [n for n in ("build_features", "RegimeModel", "PortableRegime", "QPolicy", "thr_policy") if n in globals()])


# ============================ SYNTHETIC GENERATORS (ground truth known) ============================
GROUND_TRUTH = {}   # name -> dict(regime=array, beta_path=array)
def _depth_profile(D, qi, c=0.8, hump=(1.0, 1.4, 1.7, 1.5, 1.2)):
    """Build 5-level bid/ask sizes from a depth scale D (n,) and queue-imbalance qi in (-1,1)."""
    n = len(D); w = np.array(hump)[None, :]
    bq = D[:, None] * w * (1 + c * qi[:, None])
    aq = D[:, None] * w * (1 - c * qi[:, None])
    return np.maximum(bq, 1.0), np.maximum(aq, 1.0)

def gen_flow_lob(n=40_000, seed=11, beta=0.02, regime_mode="none", name=None, mid0=100.0, tick=0.01,
                 mu=3.0, alpha=0.35, beta_decay=0.6, rho=0.97, qi_noise=0.6, break_at=None, break_beta=None,
                 base_vol_bps=1.6, turb_vol=4.0, turb_spread=2.5, turb_depth=0.5, stay=0.995):
    """Hawkes-flow LOB on the grid. Latent pressure s_t is driven by a 2-type self-exciting buy/sell
    market-order process (discrete exponential-kernel Hawkes); the book displays it noisily through
    queue imbalance; future mid returns load on s_t with coefficient `beta` (bps per unit s, per step).
      regime_mode: 'none'      -> single regime
                   'switching' -> calm/turbulent Markov chain; beta is ZERO in the turbulent regime
      beta=0                   -> NEGATIVE CONTROL (no predictability by construction)
      break_at / break_beta    -> alpha decay: after step `break_at` beta becomes `break_beta` (S4 uses 0: the signal vanishes; a sign flip would NOT be a clean
                                  failure test because past-return momentum is invariant to it)
    Returns df with ground truth stored in attrs (beta path, regime path)."""
    r = np.random.default_rng(seed)
    # regime chain
    if regime_mode == "switching":
        reg = np.zeros(n, dtype=int)
        for t in range(1, n):
            reg[t] = reg[t - 1] if r.random() < stay else 1 - reg[t - 1]
    else:
        reg = np.zeros(n, dtype=int)
    vol_mult = np.where(reg == 1, turb_vol, 1.0)
    spr_mult = np.where(reg == 1, turb_spread, 1.0)
    depth_mult = np.where(reg == 1, turb_depth, 1.0)
    beta_path = np.where(reg == 1, 0.0, beta) if regime_mode == "switching" else np.full(n, beta)
    if break_at is not None:
        beta_path = beta_path.copy(); beta_path[break_at:] = break_beta
    # 2-type Hawkes counts (buy/sell) with cross-excitation, discretised exponential kernel
    nb = np.zeros(n); ns = np.zeros(n); xb = xs = 0.0; s = np.zeros(n); sig = 0.0
    a_self, a_cross = alpha * 0.7, alpha * 0.3
    ed = math.exp(-beta_decay)
    for t in range(1, n):
        xb = ed * (xb + nb[t - 1]); xs = ed * (xs + ns[t - 1])
        lam_b = mu * (1 + 0.3 * math.tanh(sig)) + a_self * xb + a_cross * xs
        lam_s = mu * (1 - 0.3 * math.tanh(sig)) + a_self * xs + a_cross * xb
        lam_b = max(lam_b, 0.05) * (1.0 + 0.5 * reg[t]); lam_s = max(lam_s, 0.05) * (1.0 + 0.5 * reg[t])
        nb[t] = r.poisson(min(lam_b, 60)); ns[t] = r.poisson(min(lam_s, 60))
        flow = (nb[t] - ns[t]) / math.sqrt(nb[t] + ns[t] + 1.0)
        sig = rho * sig + (1 - rho) * 3.0 * flow          # persistent pressure
        s[t] = sig
    sz = (s - np.mean(s)) / (np.std(s) + 1e-9)
    # returns: r_t = beta * s_{t-1} (bps) + noise
    eps = r.standard_normal(n)
    ret = (beta_path * np.roll(sz, 1) + base_vol_bps * vol_mult * eps) * 1e-4
    ret[0] = 0.0
    mid = mid0 * np.exp(np.cumsum(ret))
    mid = np.round(mid / (tick / 2)) * (tick / 2)                    # half-tick grid for mids
    # book
    spread_ticks = np.maximum(1, np.round((1.0 + 0.5 * r.random(n)) * spr_mult)).astype(int)
    spread = spread_ticks * tick
    qi = np.tanh(0.9 * sz + qi_noise * r.standard_normal(n))
    D = 400 * depth_mult * np.exp(0.25 * r.standard_normal(n))
    bq, aq = _depth_profile(D, qi)
    bid1 = mid - spread / 2; ask1 = mid + spread / 2
    df = pd.DataFrame(dict(mid=mid, bid1=bid1, ask1=ask1, buy_vol=nb * 100.0, sell_vol=ns * 100.0, n_buy=nb, n_sell=ns))
    for k in range(N_LEVELS):
        df[f"bq{k+1}"] = bq[:, k]; df[f"aq{k+1}"] = aq[:, k]
    nm = name or f"synth_flow_{regime_mode}_b{beta}_s{seed}"
    out_df = finalize_dataset(df, nm, "synthetic", "lob", generator="flow_hawkes",
                              truth=dict(beta=beta, beta_path_mean=float(np.mean(beta_path)), break_at=break_at, seed=seed), tick=tick)
    GROUND_TRUTH[nm] = dict(regime=reg, beta_path=beta_path)       # big arrays live OUTSIDE df.attrs (pandas deep-copies attrs on every slice)
    return out_df

def gen_zi_lob(n_steps=20_000, events_per_step=10, seed=21, mid0_ticks=10_000, name=None, tick=0.01,
               lam_limit=1.0, lam_market=0.5, lam_cancel=0.02, price_range=6, init_depth=8):
    """Zero-intelligence (Santa-Fe-style) event-driven limit order book. Limit orders arrive uniformly within
    `price_range` ticks on their own side of the opposite best; market orders hit the best queue; every
    resting unit cancels at rate lam_cancel. Aggregate volume per tick (no per-order FIFO needed since only
    displayed size matters here). The grid snapshot is taken every `events_per_step` events.
    Predictability (if any) is EMERGENT from queue dynamics -- not planted."""
    r = np.random.default_rng(seed)
    SZ = 4 * mid0_ticks; vol = np.zeros(SZ, dtype=np.int64)
    best_bid = mid0_ticks - 1; best_ask = mid0_ticks + 1
    for k in range(init_depth):
        vol[best_bid - k * 1] = 3 + (k % 5); vol[best_ask + k * 1] = 3 + (k % 5)
    n_ev = n_steps * events_per_step
    u = r.random(n_ev); side_u = r.random(n_ev); off_u = r.integers(0, price_range, n_ev); cu = r.random(n_ev)
    rates = np.array([lam_limit, lam_market, 0.0]); tot_fixed = lam_limit + lam_market
    snaps = np.zeros((n_steps, 2 + 2 * N_LEVELS)); flows = np.zeros((n_steps, 4)); si = 0
    nbuy = nsell = vbuy = vsell = 0
    for e in range(n_ev):
        n_resting = vol[best_bid - 30:best_ask + 31].sum()
        lam_c = lam_cancel * n_resting
        p_limit = lam_limit / (tot_fixed + lam_c); p_mkt = lam_market / (tot_fixed + lam_c)
        x = u[e]; is_buy = side_u[e] < 0.5
        if x < p_limit:                                   # limit order
            if is_buy: vol[best_ask - 1 - off_u[e]] += 1
            else:      vol[best_bid + 1 + off_u[e]] += 1
        elif x < p_limit + p_mkt:                         # market order
            if is_buy:
                vol[best_ask] -= 1; nbuy += 1; vbuy += 1
            else:
                vol[best_bid] -= 1; nsell += 1; vsell += 1
        else:                                             # cancellation: pick a resting unit uniformly (approx: near touch)
            lo, hi = best_bid - 30, best_ask + 31
            seg = vol[lo:hi]; tot = seg.sum()
            if tot > 0:
                k = int(cu[e] * tot); cs = np.cumsum(seg); j = int(np.searchsorted(cs, k, side="right"))
                vol[lo + min(j, len(seg) - 1)] -= 1
        # repair best prices (bounded scans; if a side is emptied, re-seed one unit near the touch)
        if vol[best_ask] <= 0:
            j = best_ask
            while j < best_ask + 80 and vol[j] <= 0: j += 1
            if vol[j] > 0: best_ask = j
            else: best_ask = best_bid + 2; vol[best_ask] = 3
        if vol[best_bid] <= 0:
            j = best_bid
            while j > best_bid - 80 and vol[j] <= 0: j -= 1
            if vol[j] > 0: best_bid = j
            else: best_bid = best_ask - 2; vol[best_bid] = 3
        if best_bid >= best_ask:                           # crossed after cancels/seeding -> push the ask out
            best_ask = best_bid + 1
            if vol[best_ask] <= 0: vol[best_ask] = 2
        if (e + 1) % events_per_step == 0 and si < n_steps:
            bq = [vol[best_bid - k] for k in range(N_LEVELS)]; aq = [vol[best_ask + k] for k in range(N_LEVELS)]
            snaps[si, 0] = best_bid; snaps[si, 1] = best_ask; snaps[si, 2:2 + N_LEVELS] = bq; snaps[si, 2 + N_LEVELS:] = aq
            flows[si] = (vbuy, vsell, nbuy, nsell); nbuy = nsell = vbuy = vsell = 0; si += 1
    bid1 = snaps[:, 0] * tick; ask1 = snaps[:, 1] * tick; mid = (bid1 + ask1) / 2
    df = pd.DataFrame(dict(mid=mid, bid1=bid1, ask1=ask1, buy_vol=flows[:, 0], sell_vol=flows[:, 1], n_buy=flows[:, 2], n_sell=flows[:, 3]))
    for k in range(N_LEVELS):
        df[f"bq{k+1}"] = np.maximum(snaps[:, 2 + k], 0.0); df[f"aq{k+1}"] = np.maximum(snaps[:, 2 + N_LEVELS + k], 0.0)
    df = df[(df["bq1"] > 0) & (df["aq1"] > 0)].reset_index(drop=True)
    return finalize_dataset(df, name or f"synth_zi_s{seed}", "synthetic", "lob", generator="zero_intelligence",
                            truth=dict(seed=seed), tick=tick)

def build_synthetic_suite(n=None, seeds=None):
    """Positive controls, negative controls, regime-gating scenario, structural break, emergent ZI book."""
    n = n or N_SYNTH_STEPS; seeds = seeds or SYNTH_SEEDS; out = []; B = PLANTED_BETA
    for sd in seeds:
        out.append(gen_flow_lob(n, seed=sd, beta=B, regime_mode="none",      name=f"S1_flow_signal_s{sd}"))
        out.append(gen_flow_lob(n, seed=sd + 100, beta=B, regime_mode="switching", name=f"S2_flow_regime_s{sd}"))
        out.append(gen_flow_lob(n, seed=sd + 200, beta=0.0, regime_mode="switching", name=f"S3_null_s{sd}"))
        out.append(gen_flow_lob(n, seed=sd + 300, beta=B, regime_mode="none", break_at=n // 2, break_beta=0.0,
                                name=f"S4_break_s{sd}"))
        out.append(gen_zi_lob(max(n // 2, 4000), seed=sd + 400, name=f"S5_zi_s{sd}"))
    return out


# ============================ REAL-DATA LOADERS (free sources) ============================
# Tier A  real L2 LOB, live-collected by REST polling: Binance (data-api.binance.vision mirror) and Kraken
# Tier B  real L2 LOB, historical: LOBSTER sample files (free from lobsterdata.com, drop them in LOBSTER_DIR)
# Tier C  real bars: Binance 1m klines (with taker-buy volume = true signed flow) and yfinance 1m (last 7 days)
# Every loader is wrapped so a blocked/offline source is SKIPPED with a logged reason -- never silently faked.
DATA_LOG = []
def _log(src, status, detail=""):
    DATA_LOG.append(dict(source=src, status=status, detail=str(detail)[:200])); print(f"[data] {src}: {status} {detail}"[:240])

HTTP = requests.Session(); HTTP.headers.update({"User-Agent": "microstructure-lab/1.0"})
def _get_json(url, params=None, timeout=10, retries=2):
    last = None
    for _ in range(retries + 1):
        try:
            r = HTTP.get(url, params=params, timeout=timeout)
            if r.status_code == 200: return r.json()
            last = f"HTTP {r.status_code}"
            if r.status_code in (418, 429, 451, 403): break
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(0.4)
    raise RuntimeError(last)

# ---------- pure parsers (unit-tested offline on mock payloads) ----------
def _levels_to_row(bids, asks, ts):
    row = dict(ts=ts)
    for k in range(N_LEVELS):
        row[f"bp{k+1}"] = float(bids[k][0]) if k < len(bids) else np.nan
        row[f"bq{k+1}"] = float(bids[k][1]) if k < len(bids) else np.nan
        row[f"ap{k+1}"] = float(asks[k][0]) if k < len(asks) else np.nan
        row[f"aq{k+1}"] = float(asks[k][1]) if k < len(asks) else np.nan
    return row

def parse_binance_depth(js, ts):
    return _levels_to_row(js["bids"], js["asks"], ts)

def parse_binance_aggtrades(js):
    # fields: p price, q qty, T ms time, m isBuyerMaker (True => taker SOLD)
    return [dict(ts=x["T"] / 1000.0, price=float(x["p"]), qty=float(x["q"]), side=(-1 if x["m"] else 1)) for x in js]

def parse_kraken_depth(js, ts):
    res = next(v for k, v in js["result"].items() if k != "last")
    return _levels_to_row(res["bids"], res["asks"], ts)

def parse_kraken_trades(js):
    key = next(k for k in js["result"] if k != "last")
    return [dict(ts=float(x[2]), price=float(x[0]), qty=float(x[1]), side=(1 if x[3] == "b" else -1)) for x in js["result"][key]], js["result"].get("last")

def parse_coinbase_book(js, ts):
    return _levels_to_row(js["bids"], js["asks"], ts)

def parse_coinbase_trades(js):
    """Coinbase `side` is the MAKER order side (per Coinbase Exchange docs): maker=buy -> taker sold -> aggressor -1."""
    out = []
    for x in js:
        t = pd.Timestamp(x["time"]); t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
        out.append(dict(ts=t.timestamp(), price=float(x["price"]), qty=float(x["size"]), side=(-1 if x["side"] == "buy" else 1), tid=int(x["trade_id"])))
    return out

def parse_binance_klines(js):
    cols = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_vol", "n_trades", "taker_buy_base", "taker_buy_quote", "ignore"]
    d = pd.DataFrame(js, columns=cols)
    for c in ["open", "high", "low", "close", "volume", "taker_buy_base", "n_trades"]: d[c] = d[c].astype(float)
    d["ts"] = d["open_time"].astype("int64") / 1000.0
    return d

# ---------- snapshots + trades -> fixed grid ----------
def snapshots_to_grid(snaps, trades, grid_seconds, name, family="real_lob", generator=""):
    s = pd.DataFrame(snaps).sort_values("ts").reset_index(drop=True)
    s = s.dropna(subset=["bp1", "ap1", "bq1", "aq1"])
    if len(s) < 50: raise ValueError(f"too few snapshots ({len(s)})")
    t0 = math.floor(s["ts"].iloc[0] / grid_seconds) * grid_seconds
    s["bin"] = ((s["ts"] - t0) // grid_seconds).astype(int)
    last = s.groupby("bin").last()
    nb = int(last.index.max()) + 1
    g = last.reindex(range(nb)).ffill()
    df = pd.DataFrame(dict(bid1=g["bp1"].values, ask1=g["ap1"].values))
    df["mid"] = (df["bid1"] + df["ask1"]) / 2
    for k in range(1, N_LEVELS + 1):
        df[f"bq{k}"] = g[f"bq{k}"].values; df[f"aq{k}"] = g[f"aq{k}"].values
    df["ts"] = t0 + np.arange(nb) * grid_seconds
    df["stale"] = (~pd.Series(range(nb)).isin(last.index)).astype(int).values
    if trades is not None and len(trades):
        tr = pd.DataFrame(trades); tr["bin"] = ((tr["ts"] - t0) // grid_seconds).astype(int)
        tr = tr[(tr["bin"] >= 0) & (tr["bin"] < nb)]
        buy = tr[tr["side"] > 0].groupby("bin")["qty"].agg(["sum", "count"]).reindex(range(nb)).fillna(0)
        sell = tr[tr["side"] < 0].groupby("bin")["qty"].agg(["sum", "count"]).reindex(range(nb)).fillna(0)
        df["buy_vol"], df["n_buy"], df["sell_vol"], df["n_sell"] = buy["sum"].values, buy["count"].values, sell["sum"].values, sell["count"].values
    tick = float(np.nanmin(np.abs(np.diff(np.unique(np.r_[df["bid1"].values, df["ask1"].values])))) or 0)
    return finalize_dataset(df, name, family, "lob", generator=generator, truth={}, tick=tick)

# ---------- live collectors (Tier A) ----------
def collect_binance(symbol, minutes, hz, grid_seconds=GRID_SECONDS):
    base = "https://data-api.binance.vision/api/v3"
    snaps, trades = [], []; end = time.time() + minutes * 60; last_tr = int(time.time() * 1000); period = 1.0 / hz
    next_tr = time.time()
    while time.time() < end:
        t_loop = time.time()
        js = _get_json(f"{base}/depth", {"symbol": symbol, "limit": 10})
        snaps.append(parse_binance_depth(js, time.time()))
        if t_loop >= next_tr:
            try:
                tj = _get_json(f"{base}/aggTrades", {"symbol": symbol, "startTime": last_tr, "limit": 1000})
                tl = parse_binance_aggtrades(tj); trades.extend(tl)
                if tl: last_tr = int(max(x["ts"] for x in tl) * 1000) + 1
            except Exception: pass
            next_tr = t_loop + grid_seconds
        time.sleep(max(0.0, period - (time.time() - t_loop)))
    return snaps, trades

def collect_kraken(pair, minutes, hz, grid_seconds=GRID_SECONDS):
    base = "https://api.kraken.com/0/public"
    snaps, trades = [], []; end = time.time() + minutes * 60; period = 1.0 / min(hz, 0.5); since = None; next_tr = time.time()
    while time.time() < end:
        t_loop = time.time()
        js = _get_json(f"{base}/Depth", {"pair": pair, "count": 10})
        if js.get("error"): raise RuntimeError(str(js["error"]))
        snaps.append(parse_kraken_depth(js, time.time()))
        if t_loop >= next_tr:
            try:
                tj = _get_json(f"{base}/Trades", {"pair": pair, **({"since": since} if since else {})})
                tl, since = parse_kraken_trades(tj); trades.extend(tl)
            except Exception: pass
            next_tr = t_loop + grid_seconds
        time.sleep(max(0.0, period - (time.time() - t_loop)))
    return snaps, trades

def _collect_one(venue, sym):
    fn = {"binance": collect_binance, "kraken": collect_kraken, "coinbase": collect_coinbase}[venue]
    snaps, trades = fn(sym, CRYPTO_COLLECT_MINUTES, CRYPTO_COLLECT_HZ)
    path = os.path.join(CACHE, f"lob_{venue}_{sym}_{int(time.time())}.pkl"); pickle.dump((snaps, trades), open(path, "wb")); return snaps, trades

def collect_coinbase(product, minutes, hz, grid_seconds=GRID_SECONDS):
    base = "https://api.exchange.coinbase.com"
    snaps, trades = [], []; end = time.time() + minutes * 60; period = 1.0 / min(hz, 2.0); seen = set(); next_tr = time.time()
    while time.time() < end:
        t_loop = time.time()
        js = _get_json(f"{base}/products/{product}/book", {"level": 2})
        snaps.append(parse_coinbase_book(js, time.time()))
        if t_loop >= next_tr:
            try:
                for x in parse_coinbase_trades(_get_json(f"{base}/products/{product}/trades", {"limit": 100})):
                    if x["tid"] not in seen: seen.add(x["tid"]); trades.append(x)
            except Exception: pass
            next_tr = t_loop + grid_seconds
        time.sleep(max(0.0, period - (time.time() - t_loop)))
    return snaps, trades

def load_real_lob_collected():
    """Loads every cached session (each is its OWN dataset -- never stitched across gaps) and collects one new session per venue/symbol
    concurrently. Re-running the notebook therefore accumulates more real sessions."""
    from concurrent.futures import ThreadPoolExecutor
    out = []; tasks = [(v, s) for v, syms in CRYPTO_SYMBOLS.items() for s in syms]
    if not ALLOW_NETWORK and not any(f.startswith("lob_") for f in os.listdir(CACHE)):
        _log("crypto_lob_collect", "skipped", "ALLOW_NETWORK=False and no cached sessions"); return out
    sessions = []
    for f in sorted(os.listdir(CACHE)):
        if f.startswith("lob_") and f.endswith(".pkl"):
            parts = f[:-4].split("_")
            try: sessions.append((parts[1], parts[2], f, pickle.load(open(os.path.join(CACHE, f), "rb"))))
            except Exception as e: _log(f"lob-cache:{f}", "FAILED", e)
    if ALLOW_NETWORK and CRYPTO_COLLECT_MINUTES > 0:
        print(f"[data] collecting {len(tasks)} live L2 streams concurrently for {CRYPTO_COLLECT_MINUTES} min ...")
        with ThreadPoolExecutor(max_workers=len(tasks)) as ex:
            futs = {ex.submit(_collect_one, v, s): (v, s) for v, s in tasks}
            for fu, (v, s) in futs.items():
                try:
                    snaps, trades = fu.result(); sessions.append((v, s, f"live_{int(time.time())}", (snaps, trades)))
                except Exception as e: _log(f"lob:{v}:{s}", "FAILED", e)
    for v, s, tag, (snaps, trades) in sessions:
        try:
            ds = snapshots_to_grid(snaps, trades, GRID_SECONDS, f"R_lob_{v}_{s}_{tag[-10:].replace('.pkl','')}", generator=v)
            if len(ds) < MIN_STEPS_REAL_LOB: _log(f"lob:{v}:{s}:{tag}", "DROPPED", f"only {len(ds)} grid steps < MIN_STEPS_REAL_LOB={MIN_STEPS_REAL_LOB}"); continue
            ds.attrs["fee_class"] = "crypto"; out.append(ds); _log(f"lob:{v}:{s}:{tag}", "ok", f"{len(ds)} grid steps")
        except Exception as e: _log(f"lob:{v}:{s}:{tag}", "FAILED", e)
    return out

# ---------- LOBSTER sample files (Tier B; manual download) ----------
def load_lobster_pair(ob_path, msg_path, grid_seconds=GRID_SECONDS, name=None):
    """LOBSTER orderbook cols: askP1,askS1,bidP1,bidS1,askP2,... (prices x10000). Message cols: time,type,id,size,price,direction.
    Type 4 = visible execution of a resting order; direction -1 = resting SELL hit => buyer-initiated trade."""
    ob = pd.read_csv(ob_path, header=None); msg = pd.read_csv(msg_path, header=None, names=["t", "type", "oid", "size", "price", "dir"])
    L = ob.shape[1] // 4; n = min(len(ob), len(msg)); ob = ob.iloc[:n]; msg = msg.iloc[:n]
    snaps = []
    cols = {}
    for k in range(min(L, N_LEVELS)):
        cols[f"ap{k+1}"] = ob[4 * k] / 1e4; cols[f"aq{k+1}"] = ob[4 * k + 1].astype(float)
        cols[f"bp{k+1}"] = ob[4 * k + 2] / 1e4; cols[f"bq{k+1}"] = ob[4 * k + 3].astype(float)
    sn = pd.DataFrame(cols); sn["ts"] = msg["t"].values
    sn = sn[(sn["ap1"] < 1e5) & (sn["bp1"] > 0)]                       # drop LOBSTER dummy levels
    ex = msg[msg["type"] == 4]
    trades = pd.DataFrame(dict(ts=ex["t"].values, price=ex["price"].values / 1e4, qty=ex["size"].astype(float).values, side=np.where(ex["dir"].values < 0, 1, -1)))
    return snapshots_to_grid(sn.to_dict("records"), trades.to_dict("records"), grid_seconds, name or os.path.basename(ob_path).split("_orderbook")[0], generator="lobster")

def load_lobster_dir(path=LOBSTER_DIR):
    out = []
    if not os.path.isdir(path): _log("lobster", "skipped", f"no folder {path} (download free samples from lobsterdata.com)"); return out
    for f in sorted(os.listdir(path)):
        if "_orderbook_" in f and f.endswith(".csv"):
            mf = f.replace("_orderbook_", "_message_")
            try:
                ds = load_lobster_pair(os.path.join(path, f), os.path.join(path, mf)); ds.attrs["fee_class"] = "equity"
                out.append(ds); _log(f"lobster:{ds.attrs['name']}", "ok", f"{len(ds)} grid steps")
            except Exception as e: _log(f"lobster:{f}", "FAILED", e)
    return out

# ---------- bars (Tier C) ----------
def bars_to_dataset(d, name, half_spread_bps, grid_seconds=60, fee_class="equity", generator="bars"):
    """OHLCV -> schema. L1 sizes are NaN (no book). Aggressor flow: taker-buy volume if present else
    the close-location-value (CLV) split of volume (a standard order-imbalance proxy)."""
    d = d.sort_values("ts").reset_index(drop=True).copy()
    mid = d["close"].astype(float).values; hs = half_spread_bps * 1e-4
    df = pd.DataFrame(dict(mid=mid, bid1=mid * (1 - hs), ask1=mid * (1 + hs)))
    if "taker_buy_base" in d.columns:
        bv = d["taker_buy_base"].values; sv = d["volume"].values - bv
    else:
        rng_ = (d["high"] - d["low"]).replace(0, np.nan)
        clv = (((d["close"] - d["low"]) - (d["high"] - d["close"])) / rng_).fillna(0).values
        bv = d["volume"].values * (1 + clv) / 2; sv = d["volume"].values * (1 - clv) / 2
    df["buy_vol"], df["sell_vol"] = bv, sv
    df["bq1"] = np.nan; df["aq1"] = np.nan
    df["ts"] = d["ts"].values
    ds = finalize_dataset(df, name, "real_bars", "bars", generator=generator, truth={}, tick=None)
    ds.attrs.update(fee_class=fee_class, grid_seconds=grid_seconds, horizon=5)
    return ds

def load_binance_klines(symbols=None, days=KLINE_DAYS):
    out = []
    if not ALLOW_NETWORK: _log("binance_klines", "skipped", "ALLOW_NETWORK=False"); return out
    for sym in (symbols or KLINE_SYMBOLS):
        cache = os.path.join(CACHE, f"kl_{sym}_{days}.pkl")
        try:
            if os.path.exists(cache): d = pickle.load(open(cache, "rb"))
            else:
                start = int((time.time() - days * 86400) * 1000); parts = []
                while True:
                    js = _get_json("https://data-api.binance.vision/api/v3/klines", {"symbol": sym, "interval": "1m", "limit": 1000, "startTime": start})
                    if not js: break
                    parts.append(parse_binance_klines(js)); start = int(js[-1][0]) + 60_000
                    if len(js) < 1000 or start > time.time() * 1000: break
                d = pd.concat(parts, ignore_index=True).drop_duplicates("open_time"); pickle.dump(d, open(cache, "wb"))
            ds = bars_to_dataset(d, f"R_bars_binance_{sym}", half_spread_bps=0.5, fee_class="crypto", generator="binance_klines")
            out.append(ds); _log(f"klines:{sym}", "ok", f"{len(ds)} bars")
        except Exception as e: _log(f"klines:{sym}", "FAILED", e)
    return out

def _epoch_seconds(idx):
    idx = pd.DatetimeIndex(idx)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    return (idx - pd.Timestamp("1970-01-01", tz="UTC")).total_seconds().values

def load_yfinance_bars(symbols=None):
    out = []
    if not ALLOW_NETWORK: _log("yfinance", "skipped", "ALLOW_NETWORK=False"); return out
    try:
        _ensure("yfinance"); import yfinance as yf
        syms = symbols or YF_SYMBOLS; raw = yf.download(syms, period="7d", interval="1m", group_by="ticker", progress=False, auto_adjust=False, threads=False)
        for s in syms:
            try:
                x = raw[s] if isinstance(raw.columns, pd.MultiIndex) else raw
                x = x.dropna(subset=["Close"])
                d = pd.DataFrame(dict(ts=_epoch_seconds(x.index), open=x["Open"].values, high=x["High"].values, low=x["Low"].values, close=x["Close"].values, volume=x["Volume"].values))
                ds = bars_to_dataset(d, f"R_bars_yf_{s}", half_spread_bps=1.0, fee_class="equity", generator="yfinance")
                if len(ds) > 300: out.append(ds); _log(f"yf:{s}", "ok", f"{len(ds)} bars")
                else: _log(f"yf:{s}", "DROPPED", f"{len(ds)} bars")
            except Exception as e: _log(f"yf:{s}", "FAILED", e)
    except Exception as e: _log("yfinance", "FAILED", e)
    return out


# ============================ BACKTESTER + STATISTICS ============================
FEE_BPS_BY_CLASS = {"synthetic": FEE_BPS_PER_SIDE, "equity": 0.5, "crypto": 5.0}   # ASSUMPTIONS per side -- verify against your venue's fee schedule

def steps_per_year(fee_class, grid_seconds):
    return (365 * 86400 if fee_class == "crypto" else 252 * 6.5 * 3600) / grid_seconds

def backtest(df, target, fee_bps, stress=1.0, latency=LATENCY_STEPS, lo=0, hi=None):
    """target[t] = desired position (-1/0/+1) decided at step t with information up to t.
    Held position during step s is target[s-1-latency] (decision -> execution lag). A change of position pays
    (half the quoted spread at the execution step + fee) * stress per unit traded. Returns per-step net/gross series
    restricted to rows [lo, hi) and the position path."""
    n = len(df); hi = n if hi is None else hi
    mid = df["mid"].values.astype(float); r = np.r_[0.0, mid[1:] / mid[:-1] - 1.0]
    pos = np.zeros(n); k = 1 + latency; pos[k:] = np.asarray(target, float)[: n - k]
    spr = np.nan_to_num(df["spread_bps"].values, nan=0.0)
    dpos = np.abs(np.diff(pos, prepend=0.0)); cr = (np.r_[spr[0], spr[:-1]] / 2.0 + fee_bps) * stress * 1e-4
    gross = pos * r; cost = dpos * cr; net = gross - cost
    sl = slice(lo, hi)
    # drift-neutral series: demean the test-block returns so a policy cannot "earn" sample drift just by leaning one way.
    # (diagnostic + basis of all hypothesis tests; raw `net` is reported too)
    r_sl = r[sl]; neutral_gross = pos[sl] * (r_sl - r_sl.mean()); neutral = neutral_gross - cost[sl]
    return dict(net=net[sl], gross=gross[sl], cost=cost[sl], pos=pos[sl], dpos=dpos[sl], r=r_sl, cr=cr[sl], neutral=neutral, neutral_gross=neutral_gross)

def episode_stats(bt):
    """Round-trip level stats: P(correct transaction) (Briola et al.-style: share of executed trades that end net-positive)."""
    pos, net_gross, cr, dpos = bt["pos"], bt["gross"], bt["cr"], bt["dpos"]
    if np.all(pos == 0): return dict(n_trades=0, p_correct=np.nan, avg_trade_bps=np.nan)
    chg = np.flatnonzero(np.r_[True, pos[1:] != pos[:-1]]); ends = np.r_[chg[1:], len(pos)]
    pnl = []
    for a, b in zip(chg, ends):
        if pos[a] == 0: continue
        entry_cost = abs(pos[a] - (pos[a - 1] if a > 0 else 0.0)) * cr[a]
        exit_cost = abs((pos[b] if b < len(pos) else 0.0) - pos[b - 1]) * cr[min(b, len(cr) - 1)]
        pnl.append(net_gross[a:b].sum() - entry_cost - exit_cost)
    pnl = np.array(pnl)
    return dict(n_trades=int(len(pnl)), p_correct=float((pnl > 0).mean()) if len(pnl) else np.nan, avg_trade_bps=float(1e4 * pnl.mean()) if len(pnl) else np.nan)

def block_indices(n, block, rng):
    nb = int(math.ceil(n / block)); starts = rng.integers(0, max(n - block, 1), nb)
    return (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]

def block_bootstrap_mean(x, block=None, n_boot=400, seed=SEED):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 30: return np.nan, np.nan, np.nan, np.nan
    block = block or max(2 * HORIZON, 20); r = np.random.default_rng(seed)
    means = np.array([x[block_indices(len(x), block, r)].mean() for _ in range(n_boot)])
    p = 2 * min((means <= 0).mean(), (means >= 0).mean())
    return float(x.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)), float(max(p, 1.0 / n_boot))

def metrics_from_bt(bt, fee_class, grid_seconds, score=None, y=None):
    net, gross = bt["net"], bt["gross"]; sd = net.std()
    m = dict(net_bps_step=1e4 * net.mean(), gross_bps_step=1e4 * gross.mean(), cost_bps_step=1e4 * bt["cost"].mean(),
             sharpe_ann=(net.mean() / sd * math.sqrt(steps_per_year(fee_class, grid_seconds))) if sd > 0 else 0.0,
             turnover_per_step=float(bt["dpos"].mean()), time_in_mkt=float((bt["pos"] != 0).mean()),
             max_dd=float(np.max(np.maximum.accumulate(np.cumsum(net)) - np.cumsum(net))) if len(net) else 0.0,
             profit_factor=float(net[net > 0].sum() / max(-net[net < 0].sum(), 1e-12)) if (net < 0).any() else np.nan)
    m.update(episode_stats(bt)); m["neutral_bps_step"] = 1e4 * bt["neutral"].mean()
    mean, lo, hi, p = block_bootstrap_mean(net)
    m.update(net_ci_lo=1e4 * lo, net_ci_hi=1e4 * hi, p_boot=p)
    if score is not None and y is not None:
        ok = np.isfinite(score) & np.isfinite(y)
        m["ic"] = float(stats.spearmanr(score[ok], y[ok])[0]) if ok.sum() > 50 else np.nan
    return m

def paired_diff_test(a_list, b_list, block=None, n_boot=2000, seed=SEED):
    """Paired block-bootstrap on per-step net PnL differences (a - b), pooled across datasets (each resampled within its own series)."""
    r = np.random.default_rng(seed); block = block or max(2 * HORIZON, 20)
    diffs = [np.asarray(a) - np.asarray(b) for a, b in zip(a_list, b_list) if len(a) == len(b) and len(a) > 50]
    if not diffs: return dict(diff_bps=np.nan, lo=np.nan, hi=np.nan, p=np.nan, n_series=0)
    obs = np.mean(np.concatenate(diffs)); boots = np.empty(n_boot)
    for i in range(n_boot):
        boots[i] = np.mean(np.concatenate([d[block_indices(len(d), min(block, len(d)), r)] for d in diffs]))
    p = 2 * min((boots <= 0).mean(), (boots >= 0).mean())
    return dict(diff_bps=1e4 * obs, lo=1e4 * np.percentile(boots, 2.5), hi=1e4 * np.percentile(boots, 97.5), p=float(max(p, 1.0 / n_boot)), n_series=len(diffs))

def holm(pvals):
    """Holm-Bonferroni step-down adjusted p-values."""
    p = np.asarray(pvals, float); order = np.argsort(p); adj = np.empty_like(p); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(p) - rank) * p[i]); adj[i] = min(run, 1.0)
    return adj


# ============================ SCORE MODELS, POLICIES, PIPELINE ============================
class RidgeScore:
    name = "ridge"
    def __init__(self, cols, alpha=RIDGE_ALPHA): self.cols, self.alpha = cols, alpha
    def fit(self, Z, y):
        self.m = Ridge(alpha=self.alpha).fit(Z[self.cols].values, y); return self
    def predict(self, Z): return self.m.predict(Z[self.cols].fillna(0.0).values)
    def to_json(self): return dict(kind="ridge", cols=self.cols, coef=self.m.coef_.tolist(), intercept=float(self.m.intercept_))

class HGBScore:
    name = "hgb"
    def __init__(self, cols): self.cols = cols
    def fit(self, Z, y):
        self.m = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=120, min_samples_leaf=200, l2_regularization=5.0, random_state=SEED).fit(Z[self.cols].values, y); return self
    def predict(self, Z): return self.m.predict(Z[self.cols].fillna(0.0).values)

class SeqScore:
    """Deep sequence model on a window of standardised features. torch CNN->LSTM when available (GPU on Kaggle/Colab);
    otherwise a lag-stacked MLP (sklearn) so the notebook never breaks. `impl` records which one actually ran."""
    name = "seq"
    LAGS = (0, 2, 5, 11, 23)
    def __init__(self, cols, window=SEQ_WINDOW, epochs=SEQ_EPOCHS): self.cols, self.window, self.epochs = cols, window, epochs
    def _windows(self, A):
        n, f = A.shape; W = self.window; pad = np.vstack([np.zeros((W - 1, f), dtype=np.float32), A.astype(np.float32)])
        idx = np.arange(n)[:, None] + np.arange(W)[None, :]; return pad[idx]            # (n, W, f)
    def fit(self, Z, y, group_starts=None):
        A = np.nan_to_num(Z[self.cols].values.astype(np.float32)); y = np.asarray(y, np.float32); self.ysd = float(np.nanstd(y) + 1e-9)
        ok = np.isfinite(y); Xw = self._windows(A)[ok]; yt = np.clip(y[ok] / self.ysd, -5, 5)
        cut = int(len(yt) * 0.85)
        if TORCH:
            try:
                torch.manual_seed(SEED); f = len(self.cols); H = SEQ_HIDDEN
                if DEVICE == 'cuda': torch.cuda.manual_seed_all(SEED)
                class Net(nn.Module):
                    def __init__(s):
                        super().__init__(); s.c = nn.Sequential(nn.Conv1d(f, H, 3, padding=1), nn.ReLU(), nn.Conv1d(H, H, 3, padding=1), nn.ReLU())
                        s.l = nn.LSTM(H, H, batch_first=True); s.o = nn.Linear(H, 1)
                    def forward(s, x):
                        h = s.c(x.transpose(1, 2)).transpose(1, 2); o, _ = s.l(h); return s.o(o[:, -1]).squeeze(-1)
                self.net = Net().to(DEVICE); opt = torch.optim.Adam(self.net.parameters(), lr=2e-3, weight_decay=1e-4)
                Xt = torch.tensor(Xw[:cut], device=DEVICE); Yt = torch.tensor(yt[:cut], device=DEVICE)
                Xv = torch.tensor(Xw[cut:], device=DEVICE); Yv = torch.tensor(yt[cut:], device=DEVICE); best, bad, state = 1e9, 0, None
                for ep in range(self.epochs):
                    self.net.train(); perm = torch.randperm(len(Xt), device=DEVICE)
                    for i in range(0, len(perm), SEQ_BATCH):
                        b = perm[i:i + SEQ_BATCH]; opt.zero_grad(); loss = nn.functional.mse_loss(self.net(Xt[b]), Yt[b]); loss.backward(); opt.step()
                    self.net.eval()
                    with torch.no_grad(): vl = float(np.mean([float(nn.functional.mse_loss(self.net(Xv[j:j + 4096]), Yv[j:j + 4096])) for j in range(0, len(Xv), 4096)])) if len(Xv) else 0.0
                    if vl < best - 1e-5: best, bad, state = vl, 0, {k: v.clone() for k, v in self.net.state_dict().items()}
                    else:
                        bad += 1
                        if bad >= 3: break
                if state: self.net.load_state_dict(state)
                self.impl = f"torch CNN-LSTM h={H} ({DEVICE})"; return self
            except Exception as e:
                print(f"[seq] torch path failed ({type(e).__name__}: {e}) -> sklearn MLP fallback")
        from sklearn.neural_network import MLPRegressor
        self.mlp = MLPRegressor(hidden_layer_sizes=(64, 32), alpha=1e-2, learning_rate_init=2e-3, max_iter=max(30, self.epochs * 8), random_state=SEED, early_stopping=True, validation_fraction=0.15, n_iter_no_change=4)
        self.mlp.fit(self._stack(Xw), yt); self.impl = "sklearn lag-stacked MLP (torch unavailable)"; return self
    def _stack(self, Xw): return np.concatenate([Xw[:, -1 - l, :] for l in self.LAGS], axis=1)
    def predict(self, Z):
        A = np.nan_to_num(Z[self.cols].values.astype(np.float32)); Xw = self._windows(A)
        if hasattr(self, "net"):
            self.net.eval(); out = []
            with torch.no_grad():
                for i in range(0, len(Xw), 2048): out.append(self.net(torch.tensor(Xw[i:i + 2048], device=DEVICE)).cpu().numpy())
            return np.concatenate(out) * self.ysd
        return self.mlp.predict(self._stack(Xw)) * self.ysd

class MicropriceScore:
    name = "microprice"
    def fit(self, Z, y): return self
    def predict(self, Z): return np.nan_to_num(Z["micro_edge_bps"].values)

# ---------- per-dataset preparation (features, labels, blocks, standardisation) ----------
def split_blocks(n, H, L, train_frac=TRAIN_FRAC, val_frac=VAL_FRAC_OF_TRAIN):
    """fit [0,a) | embargo | policy [a+E,b) || embargo || test [b+E, n). Nothing from a later block ever feeds an earlier decision."""
    E = EMBARGO; b = int(n * train_frac); a = int(b * (1 - val_frac)) - E // 2
    return dict(fit=(0, a), policy=(a + E, b), test=(b + E, n), E=E)

def prepare_dataset(df, use_flow=True, fp=None, norm=None):
    H = df.attrs.get("horizon", HORIZON); L = LATENCY_STEPS; gs = df.attrs.get("grid_seconds", GRID_SECONDS)
    blocks = split_blocks(len(df), H, L)
    if fp is None: fp = fit_feature_params(df.iloc[: blocks["policy"][1]].reset_index(drop=True), H)   # only the TRAIN half
    X = build_features(df, fp, use_flow=use_flow); y = make_labels(df, H, L)
    if norm is None:
        ref = X.iloc[: blocks["policy"][1]]; mu, sd = ref.mean(), ref.std().replace(0, 1.0) + 1e-9    # normalisation from past-only data
    else: mu, sd = norm
    Z = ((X - mu) / sd).clip(-6, 6)
    spr_rel = X["spread_rel"].values.copy()
    fee_class = df.attrs.get("fee_class", "synthetic")
    return dict(df=df, X=X, Z=Z, y=y, fp=fp, blocks=blocks, H=H, L=L, gs=gs, mu=mu, sd=sd, fee=FEE_BPS_BY_CLASS.get(fee_class, FEE_BPS_PER_SIDE), fee_class=fee_class,
                name=df.attrs["name"])

def _rows(P, which, cols, mask=None):
    lo, hi = P["blocks"][which]; Z = P["Z"].iloc[lo:hi]; y = P["y"][lo:hi]
    ok = np.isfinite(y) & Z[cols].notna().all(1).values
    if mask is not None: ok = ok & mask[lo:hi]
    return Z[ok], y[ok]


# ============================ EXPERIMENT PIPELINE: fit on the TRAIN half, evaluate OOS ============================
RL_MODELS = ["M1_ridge_base", "M2_ridge_base+statmech"]
class CalmRidge(RidgeScore):
    """Same ridge as M2 but FIT ONLY on rows the stat-mech regime model labels calm (P(calm) >= 0.5): the mapping is learned
    where the signal lives, rather than being diluted by turbulent rows. Gate then applies at inference."""
    name = "ridge_calm"; calm_only = True
def model_specs():
    cb, cbs = BASE_FEATS, BASE_FEATS + SM_FEATS
    return {"M0_microprice": MicropriceScore(), "M1_ridge_base": RidgeScore(cb), "M2_ridge_base+statmech": RidgeScore(cbs),
            "M2c_ridge_statmech_calmtrained": CalmRidge(cbs), "M3_hgb_base+statmech": HGBScore(cbs), "M4_seq_base+statmech": SeqScore(cbs),
            "M5_ridge_base+statmech+flow": RidgeScore(cbs + FLOW_FEATS)}

def _block(P, which): lo, hi = P["blocks"][which]; return lo, hi, P["df"].iloc[lo:hi].reset_index(drop=True)

def _policy_net(P, tgt_block, which, stress=1.0):
    lo, hi, d = _block(P, which); bt = backtest(d, tgt_block, P["fee"], stress); return bt

def fit_system(PA, verbose=True, with_rl=True):
    """Everything learnable is fit on the fit / policy blocks of the TRAIN half of the A datasets (pooled)."""
    t0 = time.time(); sysm = dict(PA_names=[p["name"] for p in PA], impl={})
    # 1. regime model (stat-mech state), pooled GMM on train-half standardised features
    rm = RegimeModel().fit(pd.concat([p["Z"].iloc[: p["blocks"]["policy"][1]] for p in PA])); sysm["regime"] = rm
    pc_all = [rm.p_calm(p["Z"]) for p in PA]
    # 2. score models on pooled FIT blocks
    models = model_specs(); sysm["models"] = {}
    for mname, m in models.items():
        if any(c not in PA[0]["Z"].columns for c in getattr(m, "cols", [])): continue     # e.g. flow model when datasets carry no trade flow
        parts = [_rows(p, "fit", getattr(m, "cols", ["micro_edge_bps"]), mask=(np.nan_to_num(pc_all[i]) >= 0.5) if getattr(m, "calm_only", False) else None) for i, p in enumerate(PA)]
        Zf = pd.concat([a for a, _ in parts]); yf = np.concatenate([b for _, b in parts])
        if len(yf) < 200: continue
        m.fit(Zf, yf); sysm["models"][mname] = m
        if hasattr(m, "impl"): sysm["impl"][mname] = m.impl
    # 3. out-of-sample scores on the POLICY block (model never saw these rows)
    sysm["scores"] = {mn: [m.predict(p["Z"]) for p in PA] for mn, m in sysm["models"].items()}
    sysm["pcalm"] = pc_all; sysm["policies"] = {}
    for mn in sysm["models"]:
        sc = sysm["scores"][mn]
        blk = np.concatenate([s[slice(*p["blocks"]["policy"])] for s, p in zip(sc, PA)]); sigma = float(np.nanstd(blk)) + 1e-9
        pol = dict(sigma=sigma)
        def pooled_val(make_tgt, K=5):
            """Conservative validation score: mean of K contiguous fold means MINUS one standard error (lower confidence bound); 0 for 'never trade'."""
            folds = []
            for i, p in enumerate(PA):
                net = _policy_net(p, make_tgt(i, p), "policy")["net"]; folds.append([c.mean() for c in np.array_split(net, K)])
            fm = 1e4 * np.mean(np.array(folds), axis=0); return float(fm.mean() - fm.std(ddof=1) / np.sqrt(K))
        # thr (ungated)
        best = None
        for th in THETA_GRID + [1e6]:
            v = pooled_val(lambda i, p: thr_policy(sc[i][slice(*p["blocks"]["policy"])], sigma, th))
            if best is None or v > best[0]: best = (v, th)
        pol["thr"] = dict(theta=best[1], val_net=best[0])
        # gated
        best = None
        for th in THETA_GRID + [1e6]:
            for tau in GATE_TAU_GRID[1:]:
                v = pooled_val(lambda i, p: thr_policy(sc[i][slice(*p["blocks"]["policy"])], sigma, th, gate=pc_all[i][slice(*p["blocks"]["policy"])], tau=tau))
                if best is None or v > best[0]: best = (v, th, tau)
        pol["gated"] = dict(theta=best[1], tau=best[2], val_net=best[0])
        # RL (fixed): linear fitted-Q on the FIT block, deployed only if its validation lower bound is positive
        if with_rl and mn in RL_MODELS:
            from mmlab.rl_fqi import FQIPolicy
            fq = FQIPolicy(); series = []
            for i, p in enumerate(PA):
                lo, hi, d = _block(p, "fit"); L = p["L"]; mid = d["mid"].values; r = np.r_[0.0, mid[1:] / mid[:-1] - 1.0]
                rn = np.r_[r[1 + L:], np.zeros(1 + L)]; rn = rn - np.nanmean(rn[: len(rn) - 1 - L]); spr = np.nan_to_num(d["spread_bps"].values); cr = (np.r_[spr[L:], np.full(L, spr[-1])] / 2.0 + p["fee"]) * 1e-4
                series.append(dict(score=sc[i][lo:hi], pcalm=pc_all[i][lo:hi], spr_rel=p["X"]["spread_rel"].values[lo:hi], r_next=rn, cost_rate=cr))
            fq.fit(series)
            v = pooled_val(lambda i, p: fq.act(sc[i][slice(*p["blocks"]["policy"])], pc_all[i][slice(*p["blocks"]["policy"])], p["X"]["spread_rel"].values[slice(*p["blocks"]["policy"])]))
            fq.deployed = bool(v > 0); pol["rl"] = dict(q=fq, val_net=v)
        sysm["policies"][mn] = pol
    if verbose: print(f"  fit_system: {len(PA)} train datasets, {len(sysm['models'])} models, {time.time()-t0:.1f}s | impl={sysm['impl']}")
    return sysm

def targets_for(sysm, P, i_sys, mname, policy):
    """Target position path over the FULL dataset for a (model, policy); caller slices the test block."""
    sc = sysm["models"][mname].predict(P["Z"]); pol = sysm["policies"][mname]; pc = sysm["regime"].p_calm(P["Z"]); lo, hi = P["blocks"]["test"]
    if policy == "thr": return sc, pc, thr_policy(sc[lo:hi], pol["sigma"], pol["thr"]["theta"])
    if policy == "gated": return sc, pc, thr_policy(sc[lo:hi], pol["sigma"], pol["gated"]["theta"], gate=pc[lo:hi], tau=pol["gated"]["tau"])
    if policy == "rl": return sc, pc, pol["rl"]["q"].act(sc[lo:hi], pc[lo:hi], P["X"]["spread_rel"].values[lo:hi])
    raise KeyError(policy)

def evaluate_system(sysm, Ps, role, scenario, stresses=(1.0,), placebo=True, keep_series=None):
    rows = []; keep = {} if keep_series is None else keep_series
    for i, P in enumerate(Ps):
        lo, hi, d = _block(P, "test"); y = P["y"][lo:hi]
        for mname in sysm["models"]:
            pol = sysm["policies"][mname]
            for policy in ("thr", "gated") + (("rl",) if "rl" in pol else ()):
                sc, pc, tgt = targets_for(sysm, P, i, mname, policy)
                for stress in stresses:
                    bt = backtest(d, tgt, P["fee"], stress)
                    m = metrics_from_bt(bt, P["fee_class"], P["gs"], score=sc[lo:hi], y=y)
                    m.update(scenario=scenario, role=role, dataset=P["name"], model=mname, policy=policy, stress=stress,
                             val_net_bps=pol[policy]["val_net"], deploy_ok=bool(pol[policy]["val_net"] > 0), theta=pol.get(policy, {}).get("theta", np.nan), tau=pol.get(policy, {}).get("tau", np.nan))
                    rows.append(m)
                    if stress == 1.0: keep[(scenario, role, P["name"], mname, policy)] = bt["neutral"]; keep[(scenario, role, P["name"], mname, policy + "|gross")] = bt["neutral_gross"]
        # control for H1: abstain at RANDOM (block-wise) with the same abstention rate as the regime gate -> separates "the gate picks good states"
        # from "abstaining saves costs". Same score model, same threshold, same costs.
        if "M2_ridge_base+statmech" in sysm["models"]:
            mname = "M2_ridge_base+statmech"; pol = sysm["policies"][mname]; sc = sysm["models"][mname].predict(P["Z"]); pc = sysm["regime"].p_calm(P["Z"])
            frac = float(np.mean(np.nan_to_num(pc[lo:hi]) >= pol["gated"]["tau"])); r_ = np.random.default_rng(SEED + 17 + i); blk = 60; nbk = int(math.ceil((hi - lo) / blk))
            mask = np.repeat(r_.random(nbk) < frac, blk)[: hi - lo].astype(float)
            tgt = thr_policy(sc[lo:hi], pol["sigma"], pol["gated"]["theta"], gate=mask, tau=0.5); bt = backtest(d, tgt, P["fee"], 1.0)
            m = metrics_from_bt(bt, P["fee_class"], P["gs"], score=sc[lo:hi], y=y)
            m.update(scenario=scenario, role=role, dataset=P["name"], model=mname, policy="rgate_ctrl", stress=1.0, val_net_bps=np.nan, deploy_ok=False, theta=pol["gated"]["theta"], tau=np.nan); rows.append(m)
            keep[(scenario, role, P["name"], mname, "rgate_ctrl")] = bt["neutral"]; keep[(scenario, role, P["name"], mname, "rgate_ctrl|gross")] = bt["neutral_gross"]
        # benchmark: always-long (buy & hold) -- shows how much of any "profit" is just sample drift
        bt = backtest(d, np.ones(hi - lo), P["fee"], 1.0); m = metrics_from_bt(bt, P["fee_class"], P["gs"])
        m.update(scenario=scenario, role=role, dataset=P["name"], model="B0_buy_and_hold", policy="bh", stress=1.0, val_net_bps=np.nan, deploy_ok=False, theta=np.nan, tau=np.nan); rows.append(m)
        # placebos for the headline model (ridge base+statmech, gated)
        if placebo and "M2_ridge_base+statmech" in sysm["models"]:
            mname = "M2_ridge_base+statmech"; pol = sysm["policies"][mname]; sc = sysm["models"][mname].predict(P["Z"]); pc = sysm["regime"].p_calm(P["Z"]); r_ = np.random.default_rng(SEED + i)
            sct = sc[lo:hi].copy(); blk = 100; nbk = len(sct) // blk
            shuf = np.concatenate([sct[j * blk:(j + 1) * blk] for j in r_.permutation(nbk)] + [sct[nbk * blk:]])
            for tag, s2 in (("placebo_shuffled", shuf), ("placebo_delayed", np.r_[np.zeros(10 * P["H"]), sct[: len(sct) - 10 * P["H"]]]), ("placebo_signflip", -sct)):
                tgt = thr_policy(s2, pol["sigma"], pol["gated"]["theta"], gate=pc[lo:hi], tau=pol["gated"]["tau"]); bt = backtest(d, tgt, P["fee"], 1.0)
                m = metrics_from_bt(bt, P["fee_class"], P["gs"], score=s2, y=y); m.update(scenario=scenario, role=role, dataset=P["name"], model=mname, policy=tag, stress=1.0, val_net_bps=np.nan, deploy_ok=False, theta=np.nan, tau=np.nan); rows.append(m)
    return rows

def split_AB(datasets, seed=SEED):
    """Random half/half split of the datasets of a family (stratified by name order so both halves get every asset class when possible)."""
    r = np.random.default_rng(seed); idx = r.permutation(len(datasets)); h = max(1, len(datasets) // 2)
    A = [datasets[i] for i in sorted(idx[:h])]; B = [datasets[i] for i in sorted(idx[h:])]; return A, B

def run_experiment(scenario, A, B, stresses=(1.0,), verbose=True, keep_series=None, with_rl=True):
    """Train on the first half (in time) of the A datasets; evaluate on (i) the later half of A  [OOS in time] and
    (ii) the later half of B [OOS in time AND in asset/seed]."""
    PA = [prepare_dataset(d) for d in A]; PB = [prepare_dataset(d) for d in B] if B else []
    if verbose: print(f"[{scenario}] A={[p['name'] for p in PA]}  B={[p['name'] for p in PB]}")
    sysm = fit_system(PA, verbose, with_rl)
    rows = evaluate_system(sysm, PA, "A_oos_time", scenario, stresses, keep_series=keep_series)
    if PB: rows += evaluate_system(sysm, PB, "B_oos_asset", scenario, stresses, keep_series=keep_series)
    return sysm, pd.DataFrame(rows), PA, PB


# ============================ REPORTING: tables, hypothesis tests, claim checker, plots ============================
HEAD_COLS = ["net_bps_step", "neutral_bps_step", "ic", "sharpe_ann", "n_trades", "p_correct", "time_in_mkt", "turnover_per_step"]

def headline_table(res, role=None, stress=1.0):
    r = res[(res["stress"] == stress) & (~res["policy"].str.startswith("placebo"))]
    if role: r = r[r["role"] == role]
    g = r.groupby(["scenario", "model", "policy"])[HEAD_COLS].mean()
    g["frac_datasets_net>0"] = r.assign(pos=(r["net_bps_step"] > 0).astype(float)).groupby(["scenario", "model", "policy"])["pos"].mean()
    return g.round(3)

def cost_stress_table(res, models=("M1_ridge_base", "M2_ridge_base+statmech"), policies=("thr", "gated", "rl")):
    r = res[res["model"].isin(models) & res["policy"].isin(policies)]
    return r.pivot_table(index=["scenario", "model", "policy"], columns="stress", values="neutral_bps_step", aggfunc="mean").round(3)

def placebo_table(res):
    r = res[res["policy"].str.startswith("placebo") | ((res["model"] == "M2_ridge_base+statmech") & (res["policy"] == "gated") & (res["stress"] == 1.0))]
    return r.groupby(["scenario", "policy"])[["neutral_bps_step", "ic", "n_trades"]].mean().round(3)

def hypothesis_tests(res, series, roles=("A_oos_time", "B_oos_asset")):
    """Paired block-bootstrap tests on per-step DRIFT-NEUTRAL net PnL differences, per scenario/family and role; Holm-adjusted within the whole battery.
       H1 regime gate:   M2 gated  - M2 thr          (does stat-mech gating help, holding the score model fixed?)
       H2 stat-mech:     M2 thr    - M1 thr          (do stat-mech features add value beyond OFI/microprice baselines, same policy?)
       H3 RL overlay:    M2 rl     - M2 thr          (does the learned policy beat the fixed threshold rule?)
       *_GROSS variants: same contrasts BEFORE costs. If H1b is significant net but not gross, the gate is mostly selecting cheap-to-trade states
                         (turbulent states have wide spreads), not more reliable signals -- say so in the paper.
       H1b gate vs chance: M2 gated - M2 random-abstention at the SAME abstention rate (is it the gate's state selection, or just fewer trades?)
       H4 vs baseline:   M2 gated  - M0 thr          (does the full stack beat the transparent microprice baseline?)"""
    M0, M1, M2 = "M0_microprice", "M1_ridge_base", "M2_ridge_base+statmech"
    pairs = {"H1_gate": ((M2, "gated"), (M2, "thr")), "H1b_gate_vs_random_abstention": ((M2, "gated"), (M2, "rgate_ctrl")),
             "H1_gate_GROSS": ((M2, "gated|gross"), (M2, "thr|gross")), "H1b_vs_random_GROSS": ((M2, "gated|gross"), (M2, "rgate_ctrl|gross")), "H2_statmech": ((M2, "thr"), (M1, "thr")), "H3_rl": ((M2, "rl"), (M2, "thr")), "H4_vs_microprice": ((M2, "gated"), (M0, "thr"))}
    rows = []
    for scen in sorted(res["scenario"].unique()):
        for role in roles:
            names = sorted(res[(res["scenario"] == scen) & (res["role"] == role)]["dataset"].unique())
            for h, ((ma, pa), (mb, pb)) in pairs.items():
                A = [series.get((scen, role, n, ma, pa)) for n in names]; B = [series.get((scen, role, n, mb, pb)) for n in names]
                ok = [(a, b) for a, b in zip(A, B) if a is not None and b is not None]
                if not ok: continue
                t = paired_diff_test([a for a, _ in ok], [b for _, b in ok]); t.update(scenario=scen, role=role, hypothesis=h,
                                   arm_a_bps=1e4 * float(np.mean(np.concatenate([a for a, _ in ok]))), arm_b_bps=1e4 * float(np.mean(np.concatenate([b for _, b in ok])))); rows.append(t)
    out = pd.DataFrame(rows)
    if len(out): out["p_holm"] = holm(out["p"].fillna(1.0).values)
    return out[["scenario", "role", "hypothesis", "arm_a_bps", "arm_b_bps", "diff_bps", "lo", "hi", "p", "p_holm", "n_series"]].round(4) if len(out) else out

def claim_checker(tests, alpha=0.05):
    """Plain statements that are TRUE by construction. Tiers: Holm-significant / nominal-only / no reliable difference.
    GUARD: an 'improvement' is only called alpha if the better arm is itself net-positive after costs; if both arms lose money the
    difference is reported as 'loses less (cost avoidance)'. All PnL is drift-neutral, net of costs, bps per grid step."""
    lines = []
    for _, r in tests.iterrows():
        if not np.isfinite(r["diff_bps"]): continue
        ci = f"95% CI [{r['lo']:+.3f}, {r['hi']:+.3f}]"; excl = (r["lo"] > 0 or r["hi"] < 0); better = r["diff_bps"] > 0
        arms = f"arm A {r['arm_a_bps']:+.3f} vs arm B {r['arm_b_bps']:+.3f}"
        best_arm = r["arm_a_bps"] if better else r["arm_b_bps"]
        word = ("improves" if best_arm > 0 else "loses less than") if better else ("worsens" if r["arm_a_bps"] <= 0 or True else "")
        if better and best_arm <= 0: word = "loses less than (BOTH arms net-negative: cost avoidance, NOT alpha)"
        if excl and r["p_holm"] < alpha:   verdict = f"{word} the comparison arm by {r['diff_bps']:+.3f} bps/step ({ci}, Holm p={r['p_holm']:.3f}; {arms})"
        elif excl or r["p"] < alpha:       verdict = f"nominal only ({r['diff_bps']:+.3f} bps/step, {ci}, raw p={r['p']:.3f}, Holm p={r['p_holm']:.3f}; {arms}) -> do not claim"
        else:                              verdict = f"no reliable difference ({r['diff_bps']:+.3f} bps/step, {ci}, Holm p={r['p_holm']:.3f}; {arms})"
        if r["p"] <= 0.0011: verdict += " [raw p at bootstrap resolution floor]"
        lines.append(f"[{r['scenario']} | {r['role']}] {r['hypothesis']}: {verdict}")
    return lines

def quotable_claims(tests, alpha=0.05):
    """Holm-significant findings with the CI excluding 0, split by direction:
       'supports'    -> arm A beats arm B AND arm A is itself net-positive (a genuine, quotable positive finding; GROSS rows need arm A > 0 before costs)
       'contradicts' -> arm B beats arm A (a significant NEGATIVE result about the claimed benefit -- equally reportable)
       Rows where the better arm is itself net-negative are cost avoidance and are excluded from both."""
    t = tests[(tests["p_holm"] < alpha) & ((tests["lo"] > 0) | (tests["hi"] < 0))].copy()
    better_arm = np.where(t["diff_bps"] > 0, t["arm_a_bps"], t["arm_b_bps"]); t = t[better_arm > 0]
    t["direction"] = np.where(t["diff_bps"] > 0, "supports", "contradicts"); return t

def beta_sweep(betas, n_steps, seeds=(41, 42, 43, 44), regime_mode="switching"):
    """Detection power: planted calm-regime signal strength vs the size / significance of the gate's advantage over RANDOM abstention (H1b)."""
    rows = []
    for b in betas:
        ds = [gen_flow_lob(n_steps, seed=s, beta=b, regime_mode=regime_mode, name=f"SW_b{b}_s{s}") for s in seeds]; A, B = ds[:len(ds) // 2], ds[len(ds) // 2:]
        keep = {}; sysm, res, PA, PB = run_experiment(f"SW{b}", A, B, keep_series=keep, verbose=False, with_rl=False)
        names = [p["name"] for p in PB]; M2 = "M2_ridge_base+statmech"
        a = [keep[(f"SW{b}", "B_oos_asset", n, M2, "gated")] for n in names]; c = [keep[(f"SW{b}", "B_oos_asset", n, M2, "rgate_ctrl")] for n in names]; u = [keep[(f"SW{b}", "B_oos_asset", n, M2, "thr")] for n in names]
        ag = [keep[(f"SW{b}", "B_oos_asset", n, M2, "gated|gross")] for n in names]; cg = [keep[(f"SW{b}", "B_oos_asset", n, M2, "rgate_ctrl|gross")] for n in names]
        t1 = paired_diff_test(a, c, n_boot=600); t0 = paired_diff_test(a, u, n_boot=600); t1g = paired_diff_test(ag, cg, n_boot=600); g = res[(res["role"] == "B_oos_asset") & (res["model"] == M2) & (res["stress"] == 1.0)]
        rows.append(dict(beta=b, gated_net=g[g["policy"] == "gated"]["neutral_bps_step"].mean(), thr_net=g[g["policy"] == "thr"]["neutral_bps_step"].mean(),
                         H1b_diff=t1["diff_bps"], H1b_lo=t1["lo"], H1b_hi=t1["hi"], H1b_GROSS_diff=t1g["diff_bps"], H1b_GROSS_lo=t1g["lo"], H1b_GROSS_hi=t1g["hi"], H1_diff=t0["diff_bps"], H1_lo=t0["lo"], H1_hi=t0["hi"], ic=g["ic"].mean()))
    return pd.DataFrame(rows).round(4)

def regime_ic_table(sysm, Ps, mname="M2_ridge_base+statmech"):
    rows = []
    for P in Ps:
        lo, hi = P["blocks"]["test"]; sc = sysm["models"][mname].predict(P["Z"])[lo:hi]; pc = sysm["regime"].p_calm(P["Z"])[lo:hi]; y = P["y"][lo:hi]
        for tag, mk in (("calm (P>=.5)", pc >= 0.5), ("turbulent (P<.5)", pc < 0.5)):
            ok = mk & np.isfinite(sc) & np.isfinite(y)
            rows.append(dict(dataset=P["name"], regime=tag, n=int(ok.sum()), ic=float(stats.spearmanr(sc[ok], y[ok])[0]) if ok.sum() > 60 else np.nan,
                             realized_vol_bps=float(np.nanstd(np.diff(np.log(P["df"]["mid"].values[lo:hi]))[mk[1:]]) * 1e4) if mk.sum() > 5 else np.nan))
    return pd.DataFrame(rows).round(3)

def hawkes_table(datasets):
    rows = []
    for d in datasets:
        a = activity_series(d, use_flow=True); h = fit_hawkes_grid(a[: len(a) // 2]); rows.append(dict(dataset=d.attrs["name"], mu=h["mu"], alpha=h["alpha"], beta=h["beta"], branching_ratio=h["branching"], loglik_gain_vs_poisson=h["ll_gain"]))
    return pd.DataFrame(rows).round(4)

def plot_equity(series, keys, title, bps=True):
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for k in keys:
        if k in series: ax.plot(np.cumsum(series[k]) * 1e4, lw=1, label=f"{k[3]}|{k[4]}")
    ax.axhline(0, color="k", lw=.5); ax.set_title(title); ax.set_xlabel("test-block grid step"); ax.set_ylabel("cumulative net PnL (bps)"); ax.legend(fontsize=7, ncol=2); plt.tight_layout(); plt.show()

def plot_bars(res, scenario, role="B_oos_asset"):
    r = res[(res["scenario"] == scenario) & (res["role"] == role) & (res["stress"] == 1.0) & (~res["policy"].str.startswith("placebo"))]
    p = r.pivot_table(index="model", columns="policy", values="net_bps_step", aggfunc="mean")
    ax = p.plot.bar(figsize=(9, 3.4)); ax.axhline(0, color="k", lw=.6); ax.set_ylabel("net bps / step"); ax.set_title(f"{scenario} - {role}: net PnL after costs"); plt.xticks(rotation=25, ha="right", fontsize=7); plt.tight_layout(); plt.show()


def experts_for(sysm, P):
    """Target position paths (test block) of every (model, policy) expert + cash, for one prepared dataset."""
    out = {}
    for mn in sysm["models"]:
        pol = sysm["policies"][mn]
        for policy in ("thr", "gated") + (("rl",) if "rl" in pol else ()):
            _, _, tgt = targets_for(sysm, P, 0, mn, policy); out[f"{mn}|{policy}"] = tgt
    lo, hi = P["blocks"]["test"]; out["cash"] = np.zeros(hi - lo); return out

def block_arrays(P):
    """(r, cr) of the test block, with the backtester's own cost accounting."""
    lo, hi = P["blocks"]["test"]; d = P["df"].iloc[lo:hi].reset_index(drop=True); bt = backtest(d, np.zeros(hi - lo), P["fee"], 1.0); return bt["r"], bt["cr"], d
