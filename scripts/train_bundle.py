"""Train bundle.json from recorded real sessions if enough exist, else from synthetic S2 (flagged trained_on_real_data=false)."""
import _boot, argparse, json, os
from mmlab.bundle import train_deploy_bundle, load_real_datasets, synthetic_training_set
ap = argparse.ArgumentParser(); ap.add_argument("--sessions-dir", default="data/sessions"); ap.add_argument("--out", default="bundle.json"); ap.add_argument("--min-sessions", type=int, default=4)
ap.add_argument("--force-synthetic", action="store_true"); a = ap.parse_args()
real = [] if a.force_synthetic else load_real_datasets(a.sessions_dir)
use_real = len(real) >= a.min_sessions; ds = real if use_real else synthetic_training_set()
b, _, _ = train_deploy_bundle(ds, real=use_real); json.dump(b, open(a.out, "w"))
print(f"bundle -> {a.out} | trained on {len(ds)} {'REAL' if use_real else 'SYNTHETIC (plumbing only)'} datasets | gated val_net={b['policy']['gated']['val_net']:+.4f} bps/step | deploy_ok={b['policy']['deploy_ok']}")
if not use_real: print("WARNING: no/insufficient real sessions -> this bundle exercises the machinery only; it is not evidence about markets.")
