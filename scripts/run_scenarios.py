"""Run the shock-scenario suite: every scenario x policy variant through ReplayBroker (spread + fees paid). Saves per-run plots and a suite summary."""
import _boot, argparse, json, os, datetime as dt
import pandas as pd
from mmlab.trader import LiveModel, run_session
from mmlab.brokers import ReplayBroker
from mmlab.scenarios import make_scenario, SCENARIOS
from mmlab.viz import plot_suite
from mmlab.report import write_run_report
ap = argparse.ArgumentParser(); ap.add_argument("--scenarios", default="all"); ap.add_argument("--variants", default="gated,thr,micro,bh"); ap.add_argument("--bundle", default="bundle.json")
ap.add_argument("--fee-bps", type=float, default=1.0); ap.add_argument("--n-steps", type=int, default=1440); ap.add_argument("--seeds", default="0"); ap.add_argument("--fast", action="store_true")
ap.add_argument("--plot-variants", default="gated,micro"); ap.add_argument("--out", default=None); a = ap.parse_args()
names = list(SCENARIOS) if a.scenarios == "all" else a.scenarios.split(","); variants = a.variants.split(","); bundle = json.load(open(a.bundle))
syms = ("BTC/USD",) if a.fast else ("BTC/USD", "ETH/USD", "SPY"); n = 600 if a.fast else a.n_steps
out = a.out or f"runs/scenarios_{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"; os.makedirs(out, exist_ok=True); rows = []
for sc in names:
    for seed in [int(x) for x in a.seeds.split(",")]:
        streams, truth = make_scenario(sc, n_steps=n, seed=seed, symbols=syms)
        for v in variants:
            d = f"{out}/{sc}/seed{seed}/{v}"; model = LiveModel(bundle, v)
            od, cd, ts, s = run_session(ReplayBroker(streams, fee_bps=a.fee_bps), model, list(syms), minutes=10**6, sleep=False, out_dir=d, fee_bps={"crypto": a.fee_bps, "equity": a.fee_bps}, tag=f"{sc}/{v}", log_every=10**9)
            s.update(scenario=sc, variant=v, seed=seed, shock_start=truth["shock_start"], shock_end=truth["shock_end"]); rows.append(s)
            s.update(mode="scenario", notional_per_symbol=2000.0); json.dump(s, open(f"{d}/summary.json", "w"), indent=2, default=str)
            write_run_report(d, ts, od, s, shock=(truth["shock_start"], truth["shock_end"]), grid_seconds=bundle["config"]["grid_seconds"], plots=(v in a.plot_variants.split(",")), title=f"{sc} [{v}] seed{seed}")
S = pd.DataFrame(rows)[["scenario", "variant", "seed", "ret_bps", "n_orders", "max_dd_bps", "cycles", "shock_start", "shock_end"]]; S.to_csv(f"{out}/suite_summary.csv", index=False)
piv = S.pivot_table(index="scenario", columns="variant", values="ret_bps", aggfunc="mean").round(2); open(f"{out}/suite_summary.md", "w").write("# Shock-scenario suite (replay; bps of equity per session, mean over seeds)\n\n" + piv.to_markdown() + "\n")
plot_suite(S, f"{out}/suite.png"); print(piv.to_string()); print("saved ->", out)
