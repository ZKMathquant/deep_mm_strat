"""Thousands of synthetic markets: per-family robustness of every expert + meta-controller regret. --n 3000 is the paper-scale run (hours on CPU); --n 200 is a demo."""
import _boot, argparse, os
import mmlab.lab as L
from mmlab.robust_suite import run_suite, summarize
ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=200); ap.add_argument("--n-train", type=int, default=30); ap.add_argument("--seed", type=int, default=0); ap.add_argument("--seq-epochs", type=int, default=None); ap.add_argument("--out", default="runs/robust_suite"); a = ap.parse_args()
if a.seq_epochs is not None: L.SEQ_EPOCHS = a.seq_epochs
os.makedirs(a.out, exist_ok=True); R, sysm = run_suite(a.n, a.n_train, a.seed); R.to_csv(f"{a.out}/per_dataset.csv", index=False); S = summarize(R); S.to_csv(f"{a.out}/summary.csv", index=False)
import pandas as pd; pd.set_option("display.width", 220); print(S[S.family == "ALL"].sort_values("mean_bps", ascending=False).head(25).to_string(index=False)); print("saved ->", a.out)
