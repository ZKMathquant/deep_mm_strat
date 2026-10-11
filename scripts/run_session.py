"""One bounded session: live Alpaca PAPER, replay of recorded real L2 sessions, or an injected-shock scenario. Always writes orders/timeseries/summary + microstructure plots."""
import _boot, argparse, json, os, sys, datetime as dt
import pandas as pd
from mmlab.trader import LiveModel, run_session
from mmlab.brokers import ReplayBroker, alpaca_from_env
from mmlab.scenarios import make_scenario, real_streams, SCENARIOS
from mmlab.report import write_run_report
from mmlab.notify import Notifier
from mmlab.lab import resolve_credential
EQ = ["AAPL", "MSFT", "NVDA", "AMZN", "SPY", "QQQ"]; CR = ["BTC/USD", "ETH/USD", "SOL/USD"]
ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["live", "replay", "scenario"], required=True); ap.add_argument("--scenario", default="flash_crash", choices=list(SCENARIOS))
ap.add_argument("--sessions-dir", default="data/sessions"); ap.add_argument("--venue", default="coinbase"); ap.add_argument("--universe", choices=["equities", "crypto", "all"], default="equities")
ap.add_argument("--symbols", default=""); ap.add_argument("--minutes", type=float, default=60); ap.add_argument("--variant", choices=["gated", "thr", "micro", "bh"], default="gated")
ap.add_argument("--bundle", default="bundle.json"); ap.add_argument("--fee-bps", type=float, default=None); ap.add_argument("--no-edge-filter", action="store_true"); ap.add_argument("--require-open", action="store_true")
ap.add_argument("--notional", type=float, default=2000.0); ap.add_argument("--allow-short-equity", action="store_true"); ap.add_argument("--n-steps", type=int, default=1440); ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--crypto-fee-bps", type=float, default=25.0, help="per-side fee ASSUMED by the edge-over-cost filter in live mode (Alpaca live-account taker tier is 25 bps; whether the PAPER account charges it is not documented -> 0 is a legitimate setting for paper runs)")
ap.add_argument("--notify", action="store_true", help="Discord notifications (orders, fills, PnL heartbeats, final summary + plots)"); ap.add_argument("--notify-every", type=float, default=15.0, help="minutes between PnL heartbeats")
ap.add_argument("--out", default=None); a = ap.parse_args()
notifier = Notifier.from_env(resolver=lambda n: resolve_credential(n)[0]) if a.notify else None
if a.notify and notifier is None: print("NOTE: --notify given but no DISCORD_WEBHOOK_* secret found -> notifications disabled")
stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ"); name = {"live": f"live_{a.universe}", "replay": f"replay_{a.venue}", "scenario": f"scenario_{a.scenario}"}[a.mode]
out = a.out or f"runs/{name}_{a.variant}_{stamp}"; os.makedirs(out, exist_ok=True)
if not os.path.exists(a.bundle): sys.exit(f"{a.bundle} not found -> run scripts/train_bundle.py first")
bundle = json.load(open(a.bundle)); model = LiveModel(bundle, a.variant); shock = None; kw = dict(require_edge_over_cost=not a.no_edge_filter, allow_short_equity=a.allow_short_equity, notional_per_symbol=a.notional)
if a.mode == "live":
    broker = alpaca_from_env()
    if broker is None: sys.exit("ALPACA_API_KEY / ALPACA_SECRET_KEY not set -> refusing to fall back to a fake broker in live mode")
    symbols = [s for s in a.symbols.split(",") if s] or {"equities": EQ, "crypto": CR, "all": EQ + CR}[a.universe]; minutes = a.minutes
    if any("/" not in s for s in symbols) and a.require_open:
        if not broker.market_open():
            crypto_only = [s for s in symbols if "/" in s]
            if not crypto_only:
                json.dump(dict(skipped="US equity market closed", at=stamp), open(f"{out}/skipped.json", "w")); print("market closed and no crypto in universe -> skipped (exit 0)")
                if notifier: notifier.alert(f"[{name}] skipped: US equity market closed at start ({stamp})", "info")
                sys.exit(0)
            print(f"US equity market closed -> equities dropped, trading crypto only: {crypto_only}"); symbols = crypto_only
            if notifier: notifier.alert(f"[{name}] US equity market closed: equities dropped, crypto only ({', '.join(crypto_only)})", "info")
        else:
            minutes = max(5.0, min(minutes, broker.minutes_to_close() - 5)); print(f"minutes capped to {minutes:.0f} (time to close)")
    kw.update(sleep=True)
else:
    if a.mode == "scenario": streams, truth = make_scenario(a.scenario, n_steps=a.n_steps, seed=a.seed); shock = (truth["shock_start"], truth["shock_end"])
    else:
        streams = real_streams(a.sessions_dir, venue=a.venue)
        if not streams: sys.exit(f"no recorded sessions for venue {a.venue!r} under {a.sessions_dir}")
    symbols = [s for s in a.symbols.split(",") if s] or list(streams); streams = {s: streams[s] for s in symbols if s in streams}; symbols = list(streams)
    fee = a.fee_bps if a.fee_bps is not None else 1.0; broker = ReplayBroker(streams, fee_bps=fee); minutes = 10**6; kw.update(sleep=False, fee_bps={"crypto": fee, "equity": fee})
if a.mode == "live": kw["fee_bps"] = {"crypto": a.fee_bps if a.fee_bps is not None else a.crypto_fee_bps, "equity": a.fee_bps if a.fee_bps is not None else 0.0}
try:
    od, cd, ts, summ = run_session(broker, model, symbols, minutes=minutes, out_dir=out, tag=name, notifier=notifier, notify_every_min=a.notify_every, **kw)
except Exception as e:
    import traceback
    if notifier: notifier.alert(f"[{name}] CRASHED: {type(e).__name__}: {e}\n```{traceback.format_exc()[-1200:]}```", "error")
    raise
summ.update(notional_per_symbol=a.notional, mode=a.mode, scenario=a.scenario if a.mode == "scenario" else None, bundle_trained_on_real=bundle.get("trained_on_real_data"), bundle_deploy_ok=bundle["policy"]["deploy_ok"], git_sha=os.environ.get("GITHUB_SHA", ""), shock=shock)
json.dump({k: v for k, v in summ.items() if not k.startswith("_")}, open(f"{out}/summary.json", "w"), indent=2, default=str)
write_run_report(out, ts, od, summ, shock=shock, grid_seconds=bundle["config"]["grid_seconds"], notional=a.notional, title=f"{name} [{a.variant}]")
if notifier:
    pics = [f"{out}/equity.png", f"{out}/diversification.png"] + sorted(p for p in (f"{out}/{f}" for f in os.listdir(out)) if os.path.basename(p).startswith("micro_"))[:2]
    notifier.final(dict(summ, tag=name), table_text=summ.get("_pnl_table", ""), files=pics)
print("saved ->", out)
