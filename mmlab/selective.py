"""Gate study: is the stat-mech regime gate better than trivial / model-based abstention rules at matched coverage, and is its gain SIGNAL selection or merely COST avoidance?
   net gain  =  gross (selection) gain  -  cost change.   All PnL is drift-neutral bps per grid step; coverage = fraction of steps the gate lets the policy trade."""
import numpy as np, pandas as pd
from . import lab as L

def coverage_study(A, B, coverages=(0.1, 0.2, 0.3, 0.5, 0.7, 1.0), n_boot=600, seed=7):
    PA = [L.prepare_dataset(d) for d in A]; PB = [L.prepare_dataset(d) for d in B]; sysm = L.fit_system(PA, verbose=False, with_rl=False)
    mn = "M2_ridge_base+statmech"; m = sysm["models"][mn]; pol = sysm["policies"][mn]; theta = pol["thr"]["theta"] if pol["thr"]["theta"] < 1e5 else 1.0; sigma = pol["sigma"]; rm = sysm["regime"]; m3 = sysm["models"].get("M3_hgb_base+statmech")
    rows, series = [], {}; r = np.random.default_rng(seed)
    for P in PB:
        lo_p, hi_p = P["blocks"]["policy"]; lo, hi = P["blocks"]["test"]; d = P["df"].iloc[lo:hi].reset_index(drop=True); sc = m.predict(P["Z"]); pc = rm.p_calm(P["Z"]); spr = P["X"]["spread_rel"].values
        gates = {"statmech_calm": np.nan_to_num(pc, nan=-1e9), "spread_only": -np.nan_to_num(spr, nan=1e9), "confidence": np.abs(sc) / sigma}
        if m3 is not None: gates["ensemble_agreement"] = -np.abs(sc - m3.predict(P["Z"])) / sigma
        for g, v in gates.items():
            v = v + 1e-9 * r.standard_normal(len(v)); ref = v[lo_p:hi_p]; ref = ref[np.isfinite(ref) & (ref > -1e8)]
            for c in coverages:
                thr = np.quantile(ref, 1 - c) if c < 1 else -np.inf; mask = (v[lo:hi] >= thr).astype(float)
                tgt = L.thr_policy(sc[lo:hi], sigma, theta, gate=mask, tau=0.5); bt = L.backtest(d, tgt, P["fee"], 1.0)
                rows.append(dict(dataset=P["name"], gate=g, target_cov=c, coverage=float(mask.mean()), net=1e4 * bt["neutral"].mean(), gross=1e4 * bt["neutral_gross"].mean(), n_trades=L.episode_stats(bt)["n_trades"]))
                series[(P["name"], g, c)] = (bt["neutral"], bt["neutral_gross"])
        for c in coverages:                                              # random abstention at the same coverage
            blk = 60; nb = int(np.ceil((hi - lo) / blk)); mask = np.repeat(r.random(nb) < c, blk)[: hi - lo].astype(float)
            tgt = L.thr_policy(sc[lo:hi], sigma, theta, gate=mask, tau=0.5); bt = L.backtest(d, tgt, P["fee"], 1.0)
            rows.append(dict(dataset=P["name"], gate="random", target_cov=c, coverage=float(mask.mean()), net=1e4 * bt["neutral"].mean(), gross=1e4 * bt["neutral_gross"].mean(), n_trades=L.episode_stats(bt)["n_trades"]))
            series[(P["name"], "random", c)] = (bt["neutral"], bt["neutral_gross"])
    R = pd.DataFrame(rows); R["cost"] = R["gross"] - R["net"]
    curves = R.groupby(["gate", "target_cov"])[["coverage", "net", "gross", "cost", "n_trades"]].mean().round(4).reset_index()
    tests = []
    names = [p["name"] for p in PB]
    for c in coverages:
        if c == 1.0: continue
        for other in ("spread_only", "random", "confidence", "ensemble_agreement"):
            if other == "ensemble_agreement" and m3 is None: continue
            for kind, ix in (("net", 0), ("gross", 1)):
                t = L.paired_diff_test([series[(n, "statmech_calm", c)][ix] for n in names], [series[(n, other, c)][ix] for n in names], n_boot=n_boot)
                tests.append(dict(coverage=c, contrast=f"statmech - {other}", pnl=kind, diff_bps=t["diff_bps"], lo=t["lo"], hi=t["hi"], p=t["p"]))
    T = pd.DataFrame(tests)
    if len(T): T["p_holm"] = L.holm(T["p"].fillna(1.0).values)
    return curves, T.round(4), R

def plot_curves(curves, out_png, title=""):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 3.8))
    for g, d in curves.groupby("gate"):
        d = d.sort_values("coverage"); ax[0].plot(d["coverage"], d["net"], marker="o", label=g); ax[1].plot(d["coverage"], d["gross"], marker="o", label=g); ax[2].plot(d["coverage"], d["cost"], marker="o", label=g)
    for a, t in zip(ax, ("NET PnL (bps/step)", "GROSS PnL = signal selection", "COST paid = cost avoidance")): a.axhline(0, color="k", lw=0.5); a.set_xlabel("coverage (fraction of steps traded)"); a.set_title(t, fontsize=9)
    ax[0].legend(fontsize=7); fig.suptitle(title, fontsize=10); plt.tight_layout(); plt.savefig(out_png, dpi=110); plt.close()
