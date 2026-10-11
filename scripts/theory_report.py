"""Break-even IC and data-length tables from MEASURED spreads/volatility of the recorded real sessions (Theorem 2/3), + decomposition example, + figure."""
import _boot, argparse, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import mmlab.lab as L
from mmlab import theory as T
from mmlab.bundle import load_real_datasets
ap = argparse.ArgumentParser(); ap.add_argument("--dirs", nargs="+", default=["data/sessions"]); ap.add_argument("--out", default="runs/theory"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
real = [d for dd in a.dirs for d in load_real_datasets(dd, min_steps=500)]; H = L.HORIZON; rows = []
for d in real:
    m = d["mid"].values; yH = 1e4 * np.log(m[H:] / m[:-H]); rows.append(dict(session=d.attrs["name"], sigma_H_bps=float(np.std(yH)), spread_bps=float(d["spread_bps"].mean()), venue=d.attrs["name"].split("_")[2], asset="BTC" if ("BTC" in d.attrs["name"] or "XBT" in d.attrs["name"]) else "ETH"))
M = pd.DataFrame(rows); A = M.groupby(["asset", "venue"])[["sigma_H_bps", "spread_bps"]].mean().round(4); print("MEASURED (60 s horizon):\n", A.to_string()); A.to_csv(f"{a.out}/measured.csv")
out = []
for (asset, venue), r in A.iterrows():
    for fee in (0.0, 1.0, 5.0, 25.0):
        c_rt = r["spread_bps"] + 2 * fee                                               # round trip: pay the spread once + fee both ways
        row = dict(asset=asset, venue=venue, fee_bps_side=fee, c_over_sigma=round(c_rt / r["sigma_H_bps"], 3))
        for th in (0.0, 1.0, 2.0): row[f"IC*(theta={th})"] = round(T.breakeven_ic(c_rt, r["sigma_H_bps"], th), 3)
        for rho in (0.02, 0.05, 0.10, 0.20):
            Tst, th = T.steps_needed(rho, r["sigma_H_bps"], c_rt, H); row[f"days@IC={rho}"] = round(Tst * L.GRID_SECONDS / 86400, 1) if np.isfinite(Tst) else np.inf
        out.append(row)
B = pd.DataFrame(out); B.to_csv(f"{a.out}/breakeven_and_days.csv", index=False); pd.set_option("display.width", 250); print("\nBREAK-EVEN IC and DAYS OF DATA to certify net profit (5% one-sided, 80% power; 5 s grid, 60 s hold):\n", B.to_string(index=False))
d0 = T.decomposition(beta=[0.5, 0.0], c=[0.8, 2.0], w=[0.5, 0.5], g=[1.0, 0.0], theta=0.5); d1 = T.decomposition(beta=[0.0, 0.0], c=[0.8, 2.0], w=[0.5, 0.5], g=[1.0, 0.0], theta=0.5)
print("\nDECOMPOSITION example (calm: beta .5, cost .8; turbulent: beta 0, cost 2.0; perfect gate, theta .5):", {k: round(v, 4) for k, v in d0.items()}); print("same with beta=0 (null):", {k: round(v, 4) for k, v in d1.items()})
fig, ax = plt.subplots(1, 2, figsize=(12, 3.8)); r = A.loc[("BTC",)].iloc[0] if ("BTC" in A.index.get_level_values(0)) else A.iloc[0]
for fee in (0, 1, 5):
    rhos = np.linspace(0.01, 0.3, 60); ax[0].plot(rhos, [min(T.steps_needed(x, r["sigma_H_bps"], r["spread_bps"] + 2 * fee, H)[0] * L.GRID_SECONDS / 86400, 1e4) for x in rhos], label=f"fee {fee} bps/side")
ax[0].set_yscale("log"); ax[0].set_xlabel("IC of the signal"); ax[0].set_ylabel("days of data to certify profit"); ax[0].legend(); ax[0].set_title("Detectability frontier (BTC, measured spread/vol)", fontsize=9)
for fee in (0, 1, 5): ax[1].plot(np.linspace(0, 3, 61), [T.breakeven_ic(r["spread_bps"] + 2 * fee, r["sigma_H_bps"], t) for t in np.linspace(0, 3, 61)], label=f"fee {fee}")
ax[1].set_ylim(0, 1.5); ax[1].axhline(1, color="k", lw=.5); ax[1].set_xlabel("threshold theta"); ax[1].set_ylabel("break-even IC"); ax[1].legend(); ax[1].set_title("Break-even IC (>1 = infeasible)", fontsize=9); plt.tight_layout(); plt.savefig(f"{a.out}/frontier.png", dpi=110)
