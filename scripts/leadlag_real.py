"""Lead-lag between venues from EXCHANGE-timestamped trades (Hayashi-Yoshida). Reads recorded sessions (pkl / pkl.gz), pairs concurrent sessions per asset."""
import _boot, argparse, gzip, os, pickle, glob
import numpy as np, pandas as pd
from mmlab import leadlag as LL
ap = argparse.ArgumentParser(); ap.add_argument("--dirs", nargs="+", default=["data/sessions"]); ap.add_argument("--out", default="runs/leadlag"); ap.add_argument("--max-lag", type=float, default=8.0); ap.add_argument("--lag-step", type=float, default=0.25); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
files = [f for d in a.dirs for f in glob.glob(os.path.join(d, "**", "lob_*.pkl*"), recursive=True) if os.path.isfile(f) and not f.endswith(".json")]; recs = []
for f in files:
    b = os.path.basename(f).replace(".gz", "")[:-4].split("_"); v, sym, ep = b[1], b[2], int(b[3]); asset = "BTC" if sym.startswith(("BTC", "XBT")) else "ETH"
    snaps, trades = pickle.load((gzip.open if f.endswith(".gz") else open)(f, "rb")); tr = pd.DataFrame(trades)
    if len(tr) > 200: recs.append(dict(venue=v, asset=asset, epoch=ep, t=tr["ts"].values, p=tr["price"].values, n=len(tr), dur=float(tr["ts"].max() - tr["ts"].min())))
recs.sort(key=lambda r: (r["asset"], r["epoch"])); rows = []; lags = np.arange(-a.max_lag, a.max_lag + 1e-9, a.lag_step)
for asset in ("BTC", "ETH"):
    rs = [r for r in recs if r["asset"] == asset]; used = set()
    for i, r0 in enumerate(rs):
        if i in used: continue
        grp = [j for j, r in enumerate(rs) if abs(r["epoch"] - r0["epoch"]) < 900 and j not in used]; used |= set(grp); G = {rs[j]["venue"]: rs[j] for j in grp}
        for x in G:
            for y in G:
                if x < y:
                    try: res = LL.peak_with_ci(LL.scan(G[x]["t"], G[x]["p"], G[y]["t"], G[y]["p"], lags), n_boot=300)
                    except Exception as e: print("skip", asset, x, y, e); continue
                    rows.append(dict(asset=asset, group_epoch=r0["epoch"], x=x, y=y, **res)); print(f"{asset} {x}->{y} (tau>0: {y} lags {x}) peak {res['peak_lag']:+.2f}s [{res['lag_lo']:+.2f},{res['lag_hi']:+.2f}] corr {res['peak_corr']:.3f} (lag0 {res['corr0']:.3f}) asym {res['asym']:+.3f} n={res['n_x']}/{res['n_y']}")
R = pd.DataFrame(rows).round(4); R.to_csv(f"{a.out}/leadlag.csv", index=False)
if len(R): print("\nPOOLED by pair:\n", R.groupby(["asset", "x", "y"])[["peak_lag", "peak_corr", "corr0", "asym", "frac_boot_positive"]].mean().round(3).to_string())
