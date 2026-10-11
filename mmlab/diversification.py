"""Cross-asset diversification through a trading window: how correlated are the assets, how many independent bets does the book really hold, and how concentrated is the
risk/exposure -- rolling, so the effect of a stress window (correlations -> 1, effective bets -> 1) is visible.  Everything is computed from a run's timeseries.csv."""
import numpy as np, pandas as pd

def _eff_rank(C):
    w = np.clip(np.linalg.eigvalsh(C), 1e-12, None); p = w / w.sum(); return float(np.exp(-(p * np.log(p)).sum())), float(w.max() / w.sum())

def rolling_diversification(ts, notional, window=120, step=6):
    """Returns DataFrame indexed by cycle with: avg_pair_corr, top_eig_share (market-mode share of variance), eff_bets_returns (exp-entropy of correlation eigenvalues, 1..N),
    n_open, gross_frac, net_frac, hhi_pos, eff_n_pos (1/HHI of |position| shares), div_ratio (sum |w|sigma / portfolio sigma, NaN with <2 positions)."""
    P = ts.pivot(index="cycle", columns="symbol", values="mid").sort_index(); Pos = ts.pivot(index="cycle", columns="symbol", values="position").reindex(P.index).fillna(0.0)
    eq = ts.drop_duplicates("cycle").set_index("cycle")["equity"].reindex(P.index).ffill(); R = np.log(P).diff(); syms = list(P.columns); N = len(syms); rows = []
    for t in range(window, len(P), step):
        r = R.iloc[t - window + 1: t + 1].dropna(); idx = P.index[t]
        if len(r) < window // 2 or N < 2: continue
        C = r.corr().fillna(0.0).values.copy(); np.fill_diagonal(C, 1.0); er, top = _eff_rank(C); pair = (C.sum() - N) / (N * (N - 1))
        w = Pos.iloc[t].values * notional; gross = np.abs(w).sum(); sig = r.std().values; cov = r.cov().values
        pos_share = np.abs(w) / gross if gross > 0 else np.zeros(N); hhi = float((pos_share ** 2).sum()) if gross > 0 else np.nan
        dr = np.nan
        if (np.abs(w) > 0).sum() >= 2:
            wn = w / gross; pv = float(wn @ cov @ wn)
            if pv > 1e-18: dr = float((np.abs(wn) * sig).sum() / np.sqrt(pv))
        rows.append(dict(cycle=idx, avg_pair_corr=pair, top_eig_share=top, eff_bets_returns=er, n_open=int((np.abs(w) > 0).sum()), gross_frac=gross / eq.iloc[t],
                         net_frac=w.sum() / eq.iloc[t], hhi_pos=hhi, eff_n_pos=(1 / hhi) if hhi and hhi > 0 else np.nan, div_ratio=dr, **{f"w_{s}": w[i] / eq.iloc[t] for i, s in enumerate(syms)}))
    return pd.DataFrame(rows)

def window_segments(ts, div, n_seg=3, shock=None, grid_seconds=5):
    """Microstructure + diversification summary per segment of the window (thirds by default; plus 'shock' / 'outside shock' when a shock is known)."""
    cmax = int(ts["cycle"].max()); edges = np.linspace(0, cmax + 1, n_seg + 1); segs = [(f"{i+1}/{n_seg}", edges[i], edges[i + 1]) for i in range(n_seg)]
    if shock: segs += [("shock", shock[0], shock[1] + 1), ("outside_shock", None, None)]
    rows = []
    for name, a, b in segs:
        if name == "outside_shock": m = ~((ts["cycle"] >= shock[0]) & (ts["cycle"] <= shock[1])); md = ~((div["cycle"] >= shock[0]) & (div["cycle"] <= shock[1])) if len(div) else None
        else: m = (ts["cycle"] >= a) & (ts["cycle"] < b); md = ((div["cycle"] >= a) & (div["cycle"] < b)) if len(div) else None
        g = ts[m]; 
        if not len(g): continue
        d = div[md] if (len(div) and md is not None) else pd.DataFrame()
        rows.append(dict(segment=name, minutes=f"{g['cycle'].min()*grid_seconds/60:.0f}-{g['cycle'].max()*grid_seconds/60:.0f}", spread_bps=g["spread_bps"].mean(), qi_abs=g["qi1"].abs().mean(), kinetic_energy=g["ke_mid"].mean(), temperature=g["temperature"].mean(),
                         hawkes_ratio=g["hawkes_ratio"].mean(), entropy=g["entropy"].mean(), vacuum=g["vacuum"].mean(), turbulent_frac=float((g["p_calm"] < 0.5).mean()), time_in_mkt=float((g["position"] != 0).mean()),
                         avg_pair_corr=d["avg_pair_corr"].mean() if len(d) else np.nan, eff_bets_returns=d["eff_bets_returns"].mean() if len(d) else np.nan, eff_n_pos=d["eff_n_pos"].mean() if len(d) else np.nan,
                         gross_frac=d["gross_frac"].mean() if len(d) else np.nan, div_ratio=d["div_ratio"].mean() if len(d) else np.nan))
    return pd.DataFrame(rows).round(4)
