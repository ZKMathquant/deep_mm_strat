"""Lead-lag between venues from EXCHANGE-timestamped trades with the Hayashi-Yoshida (asynchronous) covariance contrast (Hoffmann-Rosenbaum-Yoshida 2013 style).
Convention: lag tau > 0  <=>  venue Y lags venue X by tau seconds (X leads). Peak lag + block-bootstrap CI. Clock offsets between exchanges (typically < 0.1 s with NTP) are NOT corrected
for past sessions; collect_lob now stores a clock probe so future sessions can be corrected."""
import numpy as np, pandas as pd

def increments(t, p):
    df = pd.DataFrame({"t": np.asarray(t, float), "p": np.log(np.asarray(p, float))}).sort_values("t").groupby("t", sort=True).last(); tt, lp = df.index.values, df["p"].values
    return (tt[:-1], tt[1:], np.diff(lp)) if len(tt) > 2 else (np.array([]), np.array([]), np.array([]))

def _contrib(X, Y, lag):
    xs, xe, dx = X; ys, ye, dy = Y; yl_s, yl_e = ys - lag, ye - lag; cum = np.r_[0.0, np.cumsum(dy)]
    lo = np.searchsorted(yl_e, xs, side="right"); hi = np.maximum(np.searchsorted(yl_s, xe, side="left"), lo); return dx * (cum[hi] - cum[lo])

def scan(tx, px, ty, py, lags, block=60.0):
    X, Y = increments(tx, px), increments(ty, py)
    if len(X[2]) < 50 or len(Y[2]) < 50: raise ValueError("too few trades")
    t0 = min(X[0][0], Y[0][0]); nb = int((max(X[1][-1], Y[1][-1]) - t0) // block) + 1; bx = ((X[0] - t0) // block).astype(int); by = ((Y[0] - t0) // block).astype(int)
    vx = np.bincount(bx, X[2] ** 2, minlength=nb); vy = np.bincount(by, Y[2] ** 2, minlength=nb); C = np.zeros((nb, len(lags)))
    for j, l in enumerate(lags): C[:, j] = np.bincount(bx, _contrib(X, Y, l), minlength=nb)
    return dict(lags=np.asarray(lags), C=C, vx=vx, vy=vy, n_x=len(X[2]), n_y=len(Y[2]))

def corr_curve(S, idx=None):
    idx = np.arange(len(S["vx"])) if idx is None else idx; den = np.sqrt(S["vx"][idx].sum() * S["vy"][idx].sum()) + 1e-300; return S["C"][idx].sum(0) / den

def peak_with_ci(S, n_boot=400, seed=0):
    c = corr_curve(S); j = int(np.argmax(c)); r = np.random.default_rng(seed); nb = len(S["vx"]); peaks = []
    for _ in range(n_boot): peaks.append(S["lags"][int(np.argmax(corr_curve(S, r.integers(0, nb, nb))))])
    peaks = np.array(peaks); asym = float(c[S["lags"] > 0].max() - c[S["lags"] < 0].max())
    return dict(peak_lag=float(S["lags"][j]), peak_corr=float(c[j]), lag_lo=float(np.percentile(peaks, 2.5)), lag_hi=float(np.percentile(peaks, 97.5)), corr0=float(c[np.argmin(np.abs(S["lags"]))]),
                asym=asym, frac_boot_positive=float((peaks > 0).mean()), n_x=S["n_x"], n_y=S["n_y"])
