"""Does a deeper model absorb the stat-mech gate?  Gate gain (gated - ungated) per model class as a function of TRAINING length, regime-signal synthetic markets."""
import _boot, argparse, os
import numpy as np, pandas as pd
import mmlab.lab as L
ap = argparse.ArgumentParser(); ap.add_argument("--sizes", default="2000,4000,8000,16000,32000"); ap.add_argument("--seeds", type=int, default=2); ap.add_argument("--beta", type=float, default=1.0); ap.add_argument("--seq-epochs", type=int, default=6); ap.add_argument("--out", default="runs/capacity"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); L.SEQ_EPOCHS = a.seq_epochs; rows = []
for sd in range(a.seeds):
    PB = [L.prepare_dataset(L.gen_flow_lob(20000, seed=900 + sd * 10 + j, beta=a.beta, regime_mode="switching", name=f"T{sd}{j}"), use_flow=False) for j in range(3)]
    for n in [int(x) for x in a.sizes.split(",")]:
        PA = [L.prepare_dataset(L.gen_flow_lob(n, seed=100 + sd * 10 + j, beta=a.beta, regime_mode="switching", name=f"A{sd}{j}"), use_flow=False) for j in range(2)]
        sysm = L.fit_system(PA, verbose=False, with_rl=False); res = pd.DataFrame(L.evaluate_system(sysm, PB, "B", "cap", (1.0,), placebo=False))
        for m, g in res[res.policy.isin(["thr", "gated"])].groupby("model"):
            t, q = g[g.policy == "thr"], g[g.policy == "gated"]; rows.append(dict(seed=sd, n_train=n // 2, model=m, gate_gain_net=q["neutral_bps_step"].mean() - t["neutral_bps_step"].mean(), gate_gain_gross=q["gross_bps_step"].mean() - t["gross_bps_step"].mean(),
                                                                          thr_net=t["neutral_bps_step"].mean(), gated_net=q["neutral_bps_step"].mean(), ic=t["ic"].mean()))
        print("done n =", n, flush=True)
R = pd.DataFrame(rows); R.to_csv(f"{a.out}/capacity_raw.csv", index=False); S = R.groupby(["model", "n_train"])[["gate_gain_net", "gate_gain_gross", "thr_net", "gated_net", "ic"]].mean().round(4); S.to_csv(f"{a.out}/capacity_summary.csv"); print(S.to_string())
