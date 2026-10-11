"""Thousands of synthetic markets (random regime/volatility/spread/depth/Hawkes/signal parameters + injected shocks + alpha decay + nulls) to test robustness of every expert and of the meta-controller.
Pool-train on a random subset, evaluate on all held-out datasets: per-family profitability, worst-decile (CVaR), false-positive rates on nulls, meta-vs-best-expert regret."""
import numpy as np, pandas as pd
from . import lab as L
from .scenarios import _overlay, _rebuild
from .meta import run_meta, neutral_pay

SHOCKS = ["none", "flash_crash", "liquidity_drought", "vol_regime_shift", "news_jump", "trend_burst", "spoof_layering", "toxic_flow"]
MARKETS = [(100.0, 0.01), (500.0, 0.01), (60000.0, 0.5), (2500.0, 0.05)]

def sample_params(rng):
    fam = rng.choice(["null", "global", "regime", "decay"], p=[0.2, 0.25, 0.35, 0.2]); mid0, tick = MARKETS[rng.integers(len(MARKETS))]
    return dict(family=fam, beta=0.0 if fam == "null" else float(rng.choice([0.2, 0.4, 0.7, 1.0, 1.4])), regime_mode="none" if fam == "global" else "switching", n=int(rng.integers(3500, 7000)),
                stay=float(rng.uniform(0.97, 0.999)), turb_vol=float(rng.uniform(2, 8)), turb_spread=float(rng.uniform(1.2, 4.0)), turb_depth=float(rng.uniform(0.3, 0.8)), base_vol_bps=float(rng.uniform(0.8, 3.0)),
                mu=float(rng.uniform(2, 5)), qi_noise=float(rng.uniform(0.3, 1.2)), mid0=mid0, tick=tick, shock=str(rng.choice(SHOCKS, p=[0.4] + [0.6 / 7] * 7)), decay=(fam == "decay"))

def make_dataset(p, seed, name):
    d = L.gen_flow_lob(p["n"], seed=seed, beta=p["beta"], regime_mode=p["regime_mode"], mid0=p["mid0"], tick=p["tick"], mu=p["mu"], qi_noise=p["qi_noise"], base_vol_bps=p["base_vol_bps"], turb_vol=p["turb_vol"],
                       turb_spread=p["turb_spread"], turb_depth=p["turb_depth"], stay=p["stay"], break_at=(p["n"] // 2 if p["decay"] else None), break_beta=(0.0 if p["decay"] else None), name=name)
    if p["shock"] != "none":
        t0 = int(p["n"] * np.random.default_rng(seed).uniform(0.55, 0.85)); ret, spr, bq, aq, _ = _overlay(p["shock"], d, t0, np.random.default_rng(seed)); r1 = _rebuild(d, ret, spr, bq, aq)
        d2 = pd.DataFrame(dict(mid=(r1["bid"] + r1["ask"]) / 2, bid1=r1["bid"], ask1=r1["ask"], bq1=r1["bq"], aq1=r1["aq"])); d = L.finalize_dataset(d2, name, "synthetic", "lob", generator="suite", truth=dict(p))
    return d

def run_suite(n=200, n_train=30, seed=0, B=120, log=print):
    rng = np.random.default_rng(seed); params = [sample_params(rng) for _ in range(n)]; ds = [make_dataset(p, seed * 100003 + i, f"U{i:05d}") for i, p in enumerate(params)]
    PA = [L.prepare_dataset(d, use_flow=False) for d in ds[:n_train]]; sysm = L.fit_system(PA, verbose=False, with_rl=True); rows = []; log(f"trained on {n_train}; evaluating {n - n_train} held-out markets | impl={sysm['impl']}")
    for k, (d, p) in enumerate(zip(ds[n_train:], params[n_train:])):
        P = L.prepare_dataset(d, use_flow=False); E = L.experts_for(sysm, P); r, cr, _ = L.block_arrays(P); names = list(E); pay = {k_: neutral_pay(E[k_], r, cr) for k_ in names}
        tot = {k_: 1e4 * float(pay[k_].mean()) for k_ in names}; best = max(tot, key=tot.get); row = dict(dataset=d.attrs["name"], family=p["family"], shock=p["shock"], beta=p["beta"], n_test=len(r), best_expert=best, best_hindsight=tot[best], cash=0.0)
        for kk, v in tot.items(): row["x:" + kk] = v
        gated = [k_ for k_ in names if k_.endswith("|gated") or k_ == "cash"]
        for tag, kw in (("hedge", dict()), ("fixedshare", dict(alpha=0.05)), ("lazy", dict(lazy_margin=0.5)), ("sampled", dict(sample=True))):
            for pool_tag, pool in (("all", names), ("gatedpool", gated)):
                m = run_meta({k_: E[k_] for k_ in pool}, r, cr, B=B, **kw); row[f"meta:{tag}:{pool_tag}"] = 1e4 * float(m["pay"].mean())
        row["uniform_all"] = 1e4 * float(neutral_pay(np.mean([E[k_] for k_ in names], 0), r, cr).mean()); sel = max(names, key=lambda z: sysm["policies"][z.split("|")[0]].get("thr", {}).get("val_net", -9) if "|" in z else -99); row["static_validated"] = tot.get(sel, 0.0)
        rows.append(row)
        if (k + 1) % 25 == 0: log(f"  {k+1}/{n-n_train} done")
    return pd.DataFrame(rows), sysm

def summarize(R):
    ex = [c for c in R.columns if c.startswith("x:")]; mt = [c for c in R.columns if c.startswith("meta:")] + ["uniform_all", "static_validated"]; cols = ex + mt + ["best_hindsight", "cash"]; out = []
    for fam, g in list(R.groupby("family")) + [("ALL", R)]:
        for c in cols:
            v = g[c].values; out.append(dict(family=fam, strategy=c, n=len(v), mean_bps=v.mean(), median=np.median(v), frac_profitable=(v > 1e-9).mean(), worst_decile_mean=np.sort(v)[: max(1, len(v) // 10)].mean(), frac_loss_gt_0p05=(v < -0.05).mean()))
    return pd.DataFrame(out).round(4)
