"""Per-run report: every run (live OR replay/scenario) saves orders, microstructure time series, window-segment tables, rolling diversification tables and plots, and a REPORT.md."""
import os, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .diversification import rolling_diversification, window_segments
from .viz import plot_session

def plot_diversification(div, ts, out_png, title="", shock=None, grid_seconds=5):
    t = div["cycle"].values * grid_seconds / 60.0; fig, ax = plt.subplots(4, 1, figsize=(11, 11), sharex=True)
    ax[0].plot(t, div["avg_pair_corr"], label="avg pairwise correlation"); ax[0].plot(t, div["top_eig_share"], label="market-mode share of variance (top eigenvalue)"); ax[0].set_ylim(-0.1, 1.05); ax[0].legend(fontsize=8); ax[0].set_ylabel("return co-movement")
    ax[1].plot(t, div["eff_bets_returns"], label="effective independent bets in RETURNS (1..N)"); ax[1].plot(t, div["eff_n_pos"], label="effective number of POSITIONS held (1/HHI)"); ax[1].legend(fontsize=8); ax[1].set_ylabel("effective bets")
    wc = [c for c in div.columns if c.startswith("w_")]
    ax[2].stackplot(t, *[div[c].abs().fillna(0).values for c in wc], labels=[c[2:] for c in wc], alpha=0.8); ax[2].legend(fontsize=7, ncol=3, loc="upper left"); ax[2].set_ylabel("gross exposure / equity")
    ax[3].plot(t, div["div_ratio"], color="tab:purple", label="diversification ratio (>=1; 1 = no benefit)"); ax[3].axhline(1, color="gray", lw=0.6); ax[3].legend(fontsize=8); ax[3].set_ylabel("DR"); ax[3].set_xlabel("minutes into window")
    if shock:
        for a in ax: a.axvspan(shock[0] * grid_seconds / 60.0, shock[1] * grid_seconds / 60.0, color="gold", alpha=0.25, lw=0)
    ax[0].set_title(f"{title}  - diversification through the window (gold = injected shock)", fontsize=9); plt.tight_layout(); fig.savefig(out_png, dpi=110); plt.close(fig)

def plot_corr_heatmaps(ts, out_png, grid_seconds=5, window=120):
    P = ts.pivot(index="cycle", columns="symbol", values="mid").sort_index(); R = np.log(P).diff(); cmax = len(P); pts = [("start", window + 5), ("middle", cmax // 2), ("end", cmax - 1)]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.8)); syms = list(P.columns)
    for a, (nm, t) in zip(ax, pts):
        C = R.iloc[max(1, t - window + 1): t + 1].corr().fillna(0).values; im = a.imshow(C, vmin=-1, vmax=1, cmap="RdBu_r"); a.set_xticks(range(len(syms))); a.set_xticklabels(syms, rotation=45, fontsize=7); a.set_yticks(range(len(syms))); a.set_yticklabels(syms, fontsize=7)
        a.set_title(f"corr, {nm} (min {P.index[min(t, cmax-1)]*grid_seconds/60:.0f})", fontsize=8)
        for i in range(len(syms)):
            for j in range(len(syms)): a.text(j, i, f"{C[i,j]:.2f}", ha="center", va="center", fontsize=7)
    plt.tight_layout(); fig.savefig(out_png, dpi=110); plt.close(fig)

def write_run_report(out, ts, orders, summary, shock=None, grid_seconds=5, notional=2000.0, plots=True, title=""):
    os.makedirs(out, exist_ok=True); files = []
    if len(ts) and ts["symbol"].nunique() >= 2:
        div = rolling_diversification(ts, notional, window=min(120, max(20, int(ts["cycle"].max() // 4))), step=6)
    else: div = pd.DataFrame()
    seg = window_segments(ts, div, n_seg=3, shock=shock, grid_seconds=grid_seconds) if len(ts) else pd.DataFrame()
    if len(div): div.round(5).to_csv(os.path.join(out, "diversification.csv"), index=False)
    if len(seg): seg.to_csv(os.path.join(out, "window_segments.csv"), index=False)
    if len(ts):                                                     # per-symbol microstructure table (full window)
        ps = ts[ts["warmed"] == 1].groupby("symbol").agg(spread_bps=("spread_bps", "mean"), qi_abs=("qi1", lambda x: x.abs().mean()), kinetic_energy=("ke_mid", "mean"), temperature=("temperature", "mean"),
                                                         hawkes_ratio=("hawkes_ratio", "mean"), turbulent_frac=("p_calm", lambda x: float((x < 0.5).mean())), time_in_mkt=("position", lambda x: float((x != 0).mean()))).round(4)
        ps.to_csv(os.path.join(out, "per_symbol_microstructure.csv"))
    if plots and len(ts):
        files += [os.path.basename(p) for p in plot_session(ts, orders, out, title=title, shock=shock, grid_seconds=grid_seconds)]
        if len(div): plot_diversification(div, ts, os.path.join(out, "diversification.png"), title, shock, grid_seconds); files.append("diversification.png")
        if ts["symbol"].nunique() >= 2: plot_corr_heatmaps(ts, os.path.join(out, "corr_heatmaps.png"), grid_seconds); files.append("corr_heatmaps.png")
    md = [f"# {title or 'run'}", "", "```json", json.dumps({k: v for k, v in summary.items() if k in ("mode", "scenario", "variant", "symbols", "cycles", "n_orders", "ret_bps", "max_dd_bps", "equity_start", "equity_end", "bundle_trained_on_real", "bundle_deploy_ok", "fills")}, indent=2, default=str), "```", ""]
    if len(seg): md += ["## Microstructure and diversification by window segment", "", seg.to_markdown(index=False), ""]
    if os.path.exists(os.path.join(out, "per_symbol_microstructure.csv")): md += ["## Per-symbol microstructure (after warm-up)", "", pd.read_csv(os.path.join(out, "per_symbol_microstructure.csv")).to_markdown(index=False), ""]
    for nm, ttl in (("pnl_by_symbol.csv", "PnL by symbol (marked at last mid)"), ("fills.csv", "Fills (transactions)")):
        p = os.path.join(out, nm)
        if os.path.exists(p) and os.path.getsize(p) > 5: md += [f"## {ttl}", "", pd.read_csv(p).head(60).round(5).to_markdown(index=False), ""]
    for f in files: md.append(f"![{f}]({f})")
    open(os.path.join(out, "REPORT.md"), "w").write("\n".join(md) + "\n"); return files
