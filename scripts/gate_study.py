"""Gate study: stat-mech regime gate vs spread-only / confidence / ensemble / random abstention at matched coverage, net vs gross decomposition."""
import _boot, argparse, os
import pandas as pd
import mmlab.lab as L
from mmlab.selective import coverage_study, plot_curves
from mmlab.bundle import load_real_datasets
ap = argparse.ArgumentParser(); ap.add_argument("--out", default="runs/gate_study"); ap.add_argument("--n-steps", type=int, default=20000); ap.add_argument("--beta", type=float, default=1.0)
ap.add_argument("--sessions-dir", default="data/sessions"); ap.add_argument("--fast", action="store_true"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); n = 5000 if a.fast else a.n_steps
studies = {"S2_regime_signal": [L.gen_flow_lob(n, seed=s, beta=a.beta, regime_mode="switching", name=f"S2_s{s}") for s in (11, 12, 13, 14)],
           "S1_global_signal": [L.gen_flow_lob(n, seed=s + 50, beta=a.beta, regime_mode="none", name=f"S1_s{s}") for s in (11, 12, 13, 14)],
           "S3_null": [L.gen_flow_lob(n, seed=s + 90, beta=0.0, regime_mode="switching", name=f"S3_s{s}") for s in (11, 12, 13, 14)]}
real = load_real_datasets(a.sessions_dir, min_steps=500)
if len(real) >= 4: studies["REAL_L2_sessions"] = real
for nm, ds in studies.items():
    h = len(ds) // 2; curves, tests, raw = coverage_study(ds[:h], ds[h:], n_boot=300 if a.fast else 800)
    curves.to_csv(f"{a.out}/{nm}_curves.csv", index=False); tests.to_csv(f"{a.out}/{nm}_tests.csv", index=False); plot_curves(curves, f"{a.out}/{nm}.png", nm)
    print(f"\n=== {nm} ({len(ds)} datasets; train {h}, test {len(ds)-h}) ===")
    print(curves[curves.target_cov.isin([0.3, 1.0])].pivot_table(index="gate", columns="target_cov", values=["net", "gross"]).round(4).to_string())
    t = tests[(tests.coverage == 0.3)]; print(t[["contrast", "pnl", "diff_bps", "lo", "hi", "p_holm"]].to_string(index=False))
