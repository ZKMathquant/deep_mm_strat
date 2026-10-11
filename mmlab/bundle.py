"""Train the portable (snapshot-only, L1) deploy bundle: pooled feature params + normaliser + ridge + regime mixture + validation-selected gate."""
from datetime import datetime, timezone
import numpy as np, pandas as pd
from .lab import *   # noqa: F401,F403  (research engine)
from . import lab as L

def l1_only(df):
    d = df.copy()
    for c in L.DEPTH_COLS + L.FLOW_COLS: d[c] = np.nan
    d.attrs = dict(df.attrs); return d

def train_deploy_bundle(lob_datasets, real=False):
    ds = [l1_only(d) for d in lob_datasets if d.attrs.get("kind") == "lob"]
    if not ds: raise RuntimeError("no LOB-kind datasets to train a deploy bundle")
    H = L.HORIZON; cuts = [L.split_blocks(len(d), H, L.LATENCY_STEPS)["policy"][1] for d in ds]
    fps = [L.fit_feature_params(d.iloc[:c].reset_index(drop=True), H) for d, c in zip(ds, cuts)]
    keys = fps[0]["hawkes"].keys(); fp = dict(hawkes={k: float(np.mean([f["hawkes"][k] for f in fps])) for k in keys}, hawkes_flow=None, active_w=[1.0] * L.N_LEVELS)
    Xtr = pd.concat([L.build_features(d, fp).iloc[:c] for d, c in zip(ds, cuts)]); mu, sd = Xtr.mean(), Xtr.std().replace(0, 1.0) + 1e-9
    PA = [L.prepare_dataset(d, use_flow=False, fp=fp, norm=(mu, sd)) for d in ds]
    sysm = L.fit_system(PA, with_rl=False); mn = "M2_ridge_base+statmech"; m = sysm["models"][mn]; pol = sysm["policies"][mn]
    return dict(version=1, created=datetime.now(timezone.utc).isoformat(), trained_on=[d.attrs["name"] for d in ds], trained_on_real_data=bool(real),
                config=dict(grid_seconds=L.GRID_SECONDS, horizon=L.HORIZON, latency=L.LATENCY_STEPS, w_fast=L.W_FAST, w_mid=L.W_MID, w_slow=L.W_SLOW, seed=L.SEED, universe=L.ALPACA_UNIVERSE),
                fp=fp, norm=dict(mu=mu.to_dict(), sd=sd.to_dict()), ridge=m.to_json(), regime=sysm["regime"].to_json(),
                policy=dict(sigma=pol["sigma"], thr=pol["thr"], gated=pol["gated"], deploy_ok=bool(pol["gated"]["val_net"] > 0))), sysm, PA

def synthetic_training_set(n_steps=12000, seeds=(31, 32)):
    return [L.gen_flow_lob(n_steps, seed=s, beta=0.9, regime_mode="switching", name=f"S2_flow_regime_s{s}") for s in seeds]

def load_real_datasets(path, min_steps=300, venues=None):
    """Recorded real L2 sessions (data/sessions/**/lob_<venue>_<symbol>_<epoch>.pkl[.gz]) -> LOB datasets on the 5 s grid."""
    import os, gzip, pickle
    out = []
    for root, _, fs in os.walk(path):
        for f in sorted(fs):
            if not (f.startswith("lob_") and (f.endswith(".pkl") or f.endswith(".pkl.gz"))): continue
            v, sym = f.split("_")[1:3]
            if venues and v not in venues: continue
            op = gzip.open if f.endswith(".gz") else open; snaps, trades = pickle.load(op(os.path.join(root, f), "rb"))
            try: d = L.snapshots_to_grid(snaps, trades, L.GRID_SECONDS, f"R_lob_{v}_{sym}_{f.split('_')[3].split('.')[0]}", generator=v)
            except Exception as e: print(f"skip {f}: {e}"); continue
            if len(d) >= min_steps: d.attrs["fee_class"] = "crypto"; out.append(d)
    return out
