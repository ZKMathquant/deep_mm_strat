"""Plots of how market microstructure evolves through a trading window (one figure per symbol + an equity figure)."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def _shade(ax, t, pc):
    turb = (np.nan_to_num(pc, nan=1.0) < 0.5)
    if turb.any():
        ax.fill_between(t, 0, 1, where=turb, transform=ax.get_xaxis_transform(), color="tab:red", alpha=0.10, lw=0)

def plot_session(ts, orders, outdir, title="", shock=None, grid_seconds=5):
    """ts: timeseries.csv DataFrame; orders: orders.csv DataFrame; shock: (start_step, end_step) in cycles or None."""
    os.makedirs(outdir, exist_ok=True); paths = []
    for sym, g in ts.groupby("symbol"):
        g = g.sort_values("cycle"); t = g["cycle"].values * grid_seconds / 60.0
        fig, ax = plt.subplots(7, 1, figsize=(11, 13), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1, 1, 1, 1, 1, 1]))
        ax[0].plot(t, g["mid"], lw=1, color="k"); ax[0].set_ylabel("mid")
        if len(orders):
            o = orders[orders["symbol"] == sym]
            for _, r in o.iterrows(): ax[0].axvline(r["cycle"] * grid_seconds / 60.0, color="tab:green" if r["side"] == "buy" else "tab:red", alpha=0.35, lw=0.8)
        ax[1].plot(t, g["spread_bps"], color="tab:orange", lw=1); ax[1].set_ylabel("spread (bps)")
        ax[2].plot(t, g["qi1"], lw=0.8, label="queue imbalance L1"); ax[2].plot(t, g["qi_active"], lw=0.8, label="active-depth imb."); ax[2].legend(fontsize=7, ncol=2); ax[2].set_ylabel("imbalance")
        ax[3].plot(t, g["ke_mid"], lw=1, label="kinetic energy (log)"); ax[3].plot(t, g["temperature"], lw=1, label="temperature (log var)"); ax[3].legend(fontsize=7, ncol=2); ax[3].set_ylabel("stat-mech")
        ax[4].plot(t, g["entropy"], lw=1, label="depth entropy"); ax[4].plot(t, g["vacuum"], lw=1, label="liquidity vacuum"); ax[4].legend(fontsize=7, ncol=2); ax[4].set_ylabel("book shape")
        ax[5].plot(t, g["hawkes_ratio"], lw=1, color="tab:purple", label="Hawkes intensity ratio (log)"); ax2 = ax[5].twinx(); ax2.plot(t, g["p_calm"], lw=1, color="tab:blue", label="P(calm)"); ax2.set_ylim(-0.05, 1.05); ax[5].legend(loc="upper left", fontsize=7); ax2.legend(loc="upper right", fontsize=7)
        ax[6].step(t, g["position"], lw=1, color="tab:green", where="post", label="position"); ax3 = ax[6].twinx(); ax3.plot(t, g["score_bps"], lw=0.7, color="gray", alpha=0.7); ax[6].set_ylabel("position"); ax[6].set_xlabel("minutes into window")
        for a in ax: _shade(a, t, g["p_calm"].values)
        if shock:
            for a in ax: a.axvspan(shock[0] * grid_seconds / 60.0, shock[1] * grid_seconds / 60.0, color="gold", alpha=0.25, lw=0)
        ax[0].set_title(f"{title} | {sym}   (red band = model says turbulent, gold = injected shock, green/red lines = buys/sells)", fontsize=9)
        plt.tight_layout(); p = os.path.join(outdir, f"micro_{sym.replace('/', '')}.png"); fig.savefig(p, dpi=110); plt.close(fig); paths.append(p)
    if "equity" in ts.columns:
        e = ts.drop_duplicates("cycle").sort_values("cycle"); fig, ax = plt.subplots(figsize=(11, 3)); ax.plot(e["cycle"] * grid_seconds / 60.0, 1e4 * (e["equity"] / e["equity"].iloc[0] - 1), color="k")
        if shock: ax.axvspan(shock[0] * grid_seconds / 60.0, shock[1] * grid_seconds / 60.0, color="gold", alpha=0.25)
        ax.axhline(0, color="gray", lw=0.5); ax.set_ylabel("equity change (bps)"); ax.set_xlabel("minutes into window"); ax.set_title(f"{title} | marked-to-mid equity"); plt.tight_layout()
        p = os.path.join(outdir, "equity.png"); fig.savefig(p, dpi=110); plt.close(fig); paths.append(p)
    return paths

def plot_suite(summary, out_png):
    piv = summary.pivot_table(index="scenario", columns="variant", values="ret_bps", aggfunc="mean")
    ax = piv.plot.bar(figsize=(11, 4)); ax.axhline(0, color="k", lw=0.6); ax.set_ylabel("session return (bps of equity)"); ax.set_title("Shock-scenario suite: return by policy variant (replay, costs paid)")
    plt.xticks(rotation=30, ha="right"); plt.tight_layout(); plt.savefig(out_png, dpi=110); plt.close()
