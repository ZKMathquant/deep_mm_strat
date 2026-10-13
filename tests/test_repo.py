import os, sys, json, math, tempfile, time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
os.environ["MM_NET"] = "0"; os.environ["MM_FAST"] = "1"
import numpy as np, pandas as pd
import mmlab.lab as L
from mmlab.brokers import ReplayBroker
from mmlab.scenarios import make_scenario, SCENARIOS
from mmlab.bundle import train_deploy_bundle, synthetic_training_set
from mmlab.trader import LiveModel, run_session
from mmlab.viz import plot_session

def test_parsers_and_sides():
    assert L.parse_coinbase_trades([{"time": "2026-10-03T12:00:00Z", "trade_id": 1, "price": "1", "size": "1", "side": "buy"}])[0]["side"] == -1   # maker buy => aggressor sold
    assert L.parse_binance_aggtrades([{"p": "1", "q": "1", "T": 1, "m": True}])[0]["side"] == -1
    assert L.parse_kraken_trades({"result": {"X": [["1", "1", 1.5, "b", "m", "", 1]], "last": "9"}})[0][0]["side"] == 1

def test_features_are_causal():
    d = L.gen_flow_lob(3000, seed=1, beta=0.5); fp = L.fit_feature_params(d.iloc[:1500].reset_index(drop=True), L.HORIZON); X1 = L.build_features(d, fp, use_flow=True)
    d2 = d.copy(); d2.loc[len(d) - 1, ["mid", "bid1", "ask1", "bq1", "aq1"]] *= 1.7; X2 = L.build_features(d2, fp, use_flow=True)
    assert np.allclose(X1.iloc[:-1].fillna(0).values, X2.iloc[:-1].fillna(0).values)

def test_replay_broker_pays_spread_and_fees():
    n = 50; st = {"X": pd.DataFrame(dict(bid=[99.99] * n, ask=[100.01] * n, bq=[1.0] * n, aq=[1.0] * n))}; b = ReplayBroker(st, start_cash=10_000, fee_bps=2.0, latency_steps=1)
    b.get_snapshots(["X"]); b.submit("X", "buy", 1000.0); b.get_snapshots(["X"]); b.flatten(); loss = 10_000 - b.get_equity()
    expected = 1000 * (0.02 / 100.01) + 2 * 1000 * 2e-4          # round-trip spread (ask->bid) + two fees
    assert abs(loss - expected) < 0.02, (loss, expected)

def test_all_scenarios_valid():
    for nm in SCENARIOS:
        st, tr = make_scenario(nm, n_steps=400, seed=1, symbols=("BTC/USD",)); s = st["BTC/USD"]
        assert (s["ask"] > s["bid"]).all() and (s["bq"] > 0).all() and tr["shock_end"] >= tr["shock_start"]

def test_session_end_to_end_and_plots():
    b, _, _ = train_deploy_bundle(synthetic_training_set(6000, (31, 32))); m = LiveModel(b, "gated")
    st, tr = make_scenario("flash_crash", n_steps=500, seed=2, symbols=("BTC/USD", "SPY")); d = tempfile.mkdtemp()
    od, cd, ts, s = run_session(ReplayBroker(st, fee_bps=1.0), m, ["BTC/USD", "SPY"], minutes=1e6, sleep=False, out_dir=d, fee_bps={"crypto": 1.0, "equity": 1.0}, require_edge_over_cost=False, log_every=10**9)
    assert s["cycles"] >= 400 and {"p_calm", "hawkes_ratio", "ke_mid", "temperature"} <= set(ts.columns)
    paths = plot_session(ts, od, d, title="t", shock=(tr["shock_start"], tr["shock_end"])); assert all(os.path.getsize(p) > 5000 for p in paths) and len(paths) == 3

def test_diversification_detects_correlation_spike_and_report_files():
    from mmlab.diversification import rolling_diversification
    from mmlab.report import write_run_report
    st, tr = make_scenario("flash_crash", n_steps=900, seed=3, symbols=("BTC/USD", "ETH/USD", "SPY"))
    rows = []
    for s, d in st.items():
        mid = (d["bid"] + d["ask"]) / 2
        for k in range(len(d)): rows.append(dict(cycle=k + 1, symbol=s, mid=mid.iloc[k], spread_bps=1.0, warmed=1, score_bps=0.0, p_calm=0.9, position=1.0, equity=1e5, qi1=0.0, qi_active=0.0,
                                               micro_edge_bps=0.0, ofi=0.0, ret_fast=0.0, ke_mid=1.0, p_mid=0.0, temperature=1.0, entropy=0.0, vacuum=0.0, hawkes_ratio=0.0))
    ts = pd.DataFrame(rows); div = rolling_diversification(ts, 2000.0, window=100, step=5)
    inside = div[(div.cycle > tr["shock_start"] + 40) & (div.cycle < tr["shock_end"])]; outside = div[div.cycle < tr["shock_start"] - 20]
    assert inside["avg_pair_corr"].mean() > outside["avg_pair_corr"].mean() + 0.2 and inside["eff_bets_returns"].mean() < outside["eff_bets_returns"].mean()
    d = tempfile.mkdtemp(); files = write_run_report(d, ts, pd.DataFrame(), dict(mode="scenario", variant="bh", ret_bps=0.0), shock=(tr["shock_start"], tr["shock_end"]), title="t")
    assert {"diversification.png", "corr_heatmaps.png"} <= set(files) and os.path.exists(os.path.join(d, "REPORT.md")) and os.path.exists(os.path.join(d, "window_segments.csv"))

# ---------------- notifications / publishing / secrets ----------------
import threading, subprocess, base64, http.server

class _Hook(http.server.BaseHTTPRequestHandler):
    log = []; fail_once = {"n": 0}
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))); ct = self.headers.get("Content-Type", "")
        if _Hook.fail_once["n"] > 0: _Hook.fail_once["n"] -= 1; self.send_response(429); self.end_headers(); self.wfile.write(b'{"retry_after": 0.05}'); return
        _Hook.log.append((self.path, ct, body)); self.send_response(204); self.end_headers()
    def log_message(self, *a): pass

def _server():
    srv = http.server.HTTPServer(("127.0.0.1", 0), _Hook); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv, f"http://127.0.0.1:{srv.server_port}"

def test_discord_batching_ratelimit_and_files():
    from mmlab.notify import Notifier
    srv, base = _server(); _Hook.log.clear(); _Hook.fail_once["n"] = 1
    n = Notifier(dict(default=base + "/default", orders=base + "/orders"))
    for i in range(40): n.queue(f"ORDER {i} " + "x" * 80)
    n.flush("orders"); assert n.sent >= 2 and n.failed == 0 and all(p == "/orders" for p, _, _ in _Hook.log)       # batched into <=1800-char messages; 429 retried
    png = os.path.join(tempfile.mkdtemp(), "equity.png"); open(png, "wb").write(b"\x89PNG" + b"0" * 100)
    n.final(dict(tag="t", variant="gated", equity_start=1e5, equity_end=100050.0, ret_bps=5.0, n_orders=3, n_fills=3, fees=0.1, avg_slippage_bps=0.4, max_dd_bps=1.0), "BTC/USD  1  2000  3.2", files=[png])
    p, ct, body = _Hook.log[-1]; assert p == "/default" and ct.startswith("multipart/form-data") and b"equity.png" in body and b"Trading window finished" in body
    assert Notifier.from_env(resolver=lambda n: "") is None
    dead = Notifier(dict(default="http://127.0.0.1:9/none"), max_retries=1); dead.alert("x"); assert dead.failed == 1       # never raises when Discord is down
    srv.shutdown()

def test_session_sends_orders_fills_and_pnl_to_discord():
    from mmlab.notify import Notifier
    srv, base = _server(); _Hook.log.clear(); _Hook.fail_once["n"] = 0; n = Notifier(dict(default=base + "/d"))
    b, _, _ = train_deploy_bundle(synthetic_training_set(6000, (31, 32))); m = LiveModel(b, "micro")           # micro variant trades often -> exercises fills
    st, tr = make_scenario("trend_burst", n_steps=500, seed=4, symbols=("BTC/USD", "ETH/USD")); d = tempfile.mkdtemp()
    od, cd, ts, s = run_session(ReplayBroker(st, fee_bps=1.0), m, ["BTC/USD", "ETH/USD"], minutes=1e6, sleep=False, out_dir=d, fee_bps={"crypto": 1.0, "equity": 1.0}, require_edge_over_cost=False, log_every=10**9, notifier=n, notify_every_min=5.0, warmup_steps=20)
    text = b"".join(x[2] for x in _Hook.log).decode("utf-8", "ignore")
    assert s["n_orders"] > 0 and s["n_fills"] > 0 and "ORDER" in text and "FILLED" in text and "PnL update" in text
    fl = pd.read_csv(os.path.join(d, "fills.csv")); assert {"order_id", "px", "qty", "slippage_bps"} <= set(fl.columns) and os.path.exists(os.path.join(d, "pnl_by_symbol.csv"))
    srv.shutdown()

def test_publish_to_branch_and_ledger_with_local_remote():
    from mmlab.publish import push_dir_to_branch
    bare = tempfile.mkdtemp(); subprocess.run(["git", "init", "-q", "--bare", bare], check=True); url = "file://" + bare
    for i in (1, 2):
        src = tempfile.mkdtemp(); os.makedirs(f"{src}/run{i}"); json.dump(dict(mode="live", variant="gated", ret_bps=float(i), n_orders=i, symbols=["BTC/USD"]), open(f"{src}/run{i}/summary.json", "w")); open(f"{src}/run{i}/REPORT.md", "w").write("# r")
        assert push_dir_to_branch(src, "runs", url, message=f"r{i}") == "pushed"
    files = subprocess.run(["git", "--git-dir", bare, "ls-tree", "-r", "--name-only", "runs"], capture_output=True, text=True).stdout.split()
    assert {"run1/summary.json", "run2/summary.json", "ledger.csv", "INDEX.md"} <= set(files)       # second push appended, ledger covers BOTH runs
    led = subprocess.run(["git", "--git-dir", bare, "show", "runs:ledger.csv"], capture_output=True, text=True).stdout; assert "run1" in led and "run2" in led

def test_actions_secret_encryption_roundtrip():
    from nacl import public
    from mmlab.publish import encrypt_secret
    sk = public.PrivateKey.generate(); enc = encrypt_secret(base64.b64encode(bytes(sk.public_key)).decode(), "paper-secret-123")
    assert public.SealedBox(sk).decrypt(base64.b64decode(enc)).decode() == "paper-secret-123"

def test_kaggle_secrets_resolution_order(monkeypatch):
    import types
    mod = types.ModuleType("kaggle_secrets")
    class C:
        def get_secret(self, n): return {"ALPACA_API_KEY": "from-kaggle"}.get(n, "") or (_ for _ in ()).throw(Exception("no secret"))
    mod.UserSecretsClient = C; monkeypatch.setitem(sys.modules, "kaggle_secrets", mod); monkeypatch.delenv("ALPACA_API_KEY", raising=False)
    assert L.resolve_credential("ALPACA_API_KEY") == ("from-kaggle", "Kaggle secrets")
    monkeypatch.setenv("ALPACA_API_KEY", "from-env"); assert L.resolve_credential("ALPACA_API_KEY")[0] == "from-env"
    assert L.resolve_credential("NOT_SET_ANYWHERE")[0] == ""


def test_bootstrap_pushes_whole_tree_with_workflows_and_excludes_junk(monkeypatch):
    from mmlab import publish
    bare = tempfile.mkdtemp(); subprocess.run(["git", "init", "-q", "--bare", bare], check=True)
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    os.makedirs(os.path.join(root, "runs", "x"), exist_ok=True); open(os.path.join(root, "bundle.json"), "w").write("{}")      # must NOT be deployed
    try:
        assert publish.push_code_tree(root, "o/r", None, url="file://" + bare) == "pushed"
        files = set(subprocess.run(["git", "--git-dir", bare, "ls-tree", "-r", "--name-only", "main"], capture_output=True, text=True).stdout.split())
    finally:
        os.remove(os.path.join(root, "bundle.json")); import shutil; shutil.rmtree(os.path.join(root, "runs"), ignore_errors=True)
    assert {".github/workflows/live-paper.yml", ".github/workflows/historical.yml", ".github/workflows/collect-lob.yml", ".github/workflows/ci.yml", ".github/actions/push-branch/action.yml",
            "mmlab/lab.py", "scripts/run_session.py", "README.md", "docs/SECRETS.md"} <= files
    assert "bundle.json" not in files and not any(f.startswith("runs/") for f in files)

def test_github_api_calls_are_shaped_correctly(monkeypatch):
    from mmlab import publish; calls = []
    class R:
        def __init__(s, c, j=None): s.status_code, s._j = c, j or {}
        def json(s): return s._j
        def raise_for_status(s): pass
    monkeypatch.setattr(publish.requests, "get", lambda u, **k: (calls.append(("GET", u)) or (R(404) if u.endswith("/repos/o/r") else R(200, {"key": base64.b64encode(b"k" * 32).decode(), "key_id": "1"}))))
    monkeypatch.setattr(publish.requests, "post", lambda u, **k: (calls.append(("POST", u, k["json"]["private"])) or R(201)))
    monkeypatch.setattr(publish.requests, "put", lambda u, **k: (calls.append(("PUT", u)) or R(204)))
    assert publish.ensure_repo("o/r", "tok", private=True) == "created" and ("POST", "https://api.github.com/user/repos", True) in calls
    assert publish.configure_actions("o/r", "tok") == {"enable_actions": 204, "workflow_write_permission": 204}
    assert publish.set_actions_secrets("o/r", "tok", {"ALPACA_API_KEY": "a", "EMPTY": ""}) == ["ALPACA_API_KEY"]

# ---------------- theory / RL fix / lead-lag / historical loaders ----------------
def test_theory_closed_forms_match_monte_carlo():
    from mmlab import theory as T
    beta, c, w, g, th = [0.6, 0.0], [0.02, 0.10], [0.7, 0.3], [0.9, 0.2], 0.8
    gm, cm = T.simulate(beta, c, w, g, th, n=3_000_000, seed=1)
    assert abs(gm - T.gross_per_step(beta, w, g, th)) < 2e-3 and abs(cm - T.cost_per_step(c, w, g, th)) < 2e-3
    d = T.decomposition(beta, c, w, g, th); assert abs(d["total_closed_form"] - d["total_direct"]) < 1e-9            # Theorem 1 is an exact identity
    d0 = T.decomposition([0.0, 0.0], c, w, g, th); assert abs(d0["selection"]) < 1e-12 and d0["cost_avoidance"] > 0        # null: all gain is cost avoidance
    assert T.breakeven_ic(1.0, 3.0, 1.0) > 0 and np.isinf(T.trades_needed(0.01, 3.0, 5.0, 1.0)) and T.steps_needed(0.1, 3.0, 0.3, 12)[0] < np.inf

def test_hayashi_yoshida_recovers_known_lead():
    from mmlab import leadlag as LL
    r = np.random.default_rng(0); T = 3600.0; t = np.sort(r.uniform(0, T, 20000)); lp = np.cumsum(r.normal(0, 1e-4, len(t)))
    f = lambda s: np.interp(s, t, lp); tx = np.sort(r.uniform(0, T, 9000)); ty = np.sort(r.uniform(0, T, 7000))
    px = 100 * np.exp(f(tx)); py = 100 * np.exp(f(ty - 1.5))                      # Y reproduces X 1.5 s later -> X leads, tau* = +1.5
    S = LL.scan(tx, px, ty, py, np.arange(-4, 4.01, 0.25)); res = LL.peak_with_ci(S, n_boot=100)
    assert abs(res["peak_lag"] - 1.5) <= 0.5 and res["lag_lo"] > 0 and res["peak_corr"] > res["corr0"]

def test_fqi_policy_flat_on_noise_and_trades_on_signal():
    from mmlab.rl_fqi import FQIPolicy
    r = np.random.default_rng(0); n = 6000; sc = r.standard_normal(n); mk = lambda rn: dict(score=sc, pcalm=np.ones(n), spr_rel=np.ones(n), r_next=rn, cost_rate=np.full(n, 0.5e-4))
    noise = FQIPolicy().fit([mk(1e-4 * r.standard_normal(n))]); pos = noise.act(sc, np.ones(n), np.ones(n)); assert np.mean(pos != 0) < 0.25            # no edge -> mostly flat, NOT buy-and-hold
    sig = FQIPolicy().fit([mk(1e-4 * (1.5 * np.r_[sc[:-1], 0] + r.standard_normal(n)))]); p2 = sig.act(sc, np.ones(n), np.ones(n)); assert np.corrcoef(p2[:-1], sc[:-1])[0, 1] > 0.3
    sig.deployed = False; assert np.all(sig.act(sc, np.ones(n), np.ones(n)) == 0)

def test_validation_selection_goes_flat_without_edge():
    ds = [L.gen_flow_lob(5000, seed=s, beta=0.0, regime_mode="switching", name=f"n{s}") for s in (1, 2, 3, 4)]
    PA = [L.prepare_dataset(d) for d in ds[:2]]; sysm = L.fit_system(PA, verbose=False, with_rl=True); pol = sysm["policies"]["M2_ridge_base+statmech"]
    assert pol["thr"]["val_net"] <= 0.02 and pol["gated"]["val_net"] <= 0.02                                   # the lower-confidence-bound score must not certify pure noise

def test_binance_vision_parsers_with_mock_zips(tmp_path):
    import zipfile
    from mmlab import data_historical as H
    def zipcsv(name, text):
        p = tmp_path / (name + ".zip")
        with zipfile.ZipFile(p, "w") as z: z.writestr(name + ".csv", text)
        return str(p)
    n = 400; bt = "\n".join(f"{i},{100+0.01*(i%5):.2f},{1+i%3},{100.02+0.01*(i%5):.2f},{2+i%4},{1_700_000_000_000+i*500},{1_700_000_000_000+i*500+3}" for i in range(n))
    ds = H.bookticker_grid(zipcsv("bt", "update_id,best_bid_price,best_bid_qty,best_ask_price,best_ask_qty,transaction_time,event_time\n" + bt), 5, chunksize=150, name="x")
    assert len(ds) >= 35 and (ds["ask1"] > ds["bid1"]).all() and ds.attrs["kind"] == "lob"
    kl = "\n".join(f"{1_700_000_000_000_000+i*1_000_000},100,101,99,{100+0.001*i},5,0,500,10,3,300,0" for i in range(120))                    # microsecond timestamps (2025+ spot format)
    b = H.klines_to_bars_dataset(H.klines_1s(zipcsv("kl", kl)), "k", 5); assert len(b) == 24 and b.attrs["kind"] == "bars"
    at = "\n".join(f"{i},100.0,0.1,{i},{i},{1_700_000_000_000+i*100},{'true' if i%2 else 'false'},true" for i in range(50)); tr = H.aggtrades(zipcsv("at", at)); assert set(tr["side"]) == {-1, 1}
    assert H.vision_url("um", "bookTicker", "BTCUSDT", "2025-01-02").endswith("futures/um/daily/bookTicker/BTCUSDT/BTCUSDT-bookTicker-2025-01-02.zip")


# ---------------- GitHub preflight / fallback (the "repo stays empty" failure modes) ----------------
def _bare_repo(reject_workflows=False):
    bare = tempfile.mkdtemp(); subprocess.run(["git", "init", "-q", "--bare", bare], check=True)
    if reject_workflows:
        hook = os.path.join(bare, "hooks", "pre-receive"); open(hook, "w").write("#!/bin/sh\nwhile read old new ref; do\n  if git ls-tree -r --name-only $new | grep -q '^.github/workflows/'; then\n    echo \"refusing to allow a Personal Access Token to create or update workflow .github/workflows/x.yml without workflow scope\" >&2; exit 1; fi\ndone\nexit 0\n"); os.chmod(hook, 0o755)
    return bare

def test_repo_name_normalisation():
    from mmlab.github_check import normalize_repo
    assert normalize_repo("https://github.com/me/mm-statmech-lab.git") == "me/mm-statmech-lab" and normalize_repo(" me/mm-statmech-lab/ ") == "me/mm-statmech-lab" and normalize_repo("git@github.com:me/x.git") == "me/x"

def test_push_code_tree_falls_back_when_token_lacks_workflow_scope():
    from mmlab import publish
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    bare = _bare_repo(reject_workflows=True); r = publish.push_code_tree(root, "o/r", None, url="file://" + bare)
    files = set(subprocess.run(["git", "--git-dir", bare, "ls-tree", "-r", "--name-only", "main"], capture_output=True, text=True).stdout.split())
    assert r == "pushed_without_workflows" and "mmlab/lab.py" in files and not any(f.startswith(".github/") for f in files)         # code lands even without the workflow permission

def test_preflight_reports_missing_workflow_permission_and_cleans_up(monkeypatch):
    from mmlab import github_check as G
    class Resp:
        def __init__(s, c, j=None, h=None): s.status_code, s._j, s.headers = c, j or {}, h or {}
        def json(s): return s._j
    def get(u, **k): return Resp(200, {"login": "me"}, {"X-OAuth-Scopes": "repo"}) if u.endswith("/user") else Resp(200, {"permissions": {"push": True}})
    monkeypatch.setattr(G.requests, "get", get)
    bad = _bare_repo(reject_workflows=True); R = G.preflight("me/r", "tok", url="file://" + bad); d = {r["check"]: r for r in R}
    assert d["classic scope: workflow"]["ok"] is False and d["write test (branch + workflow file)"]["ok"] is False and "workflow" in d["write test (branch + workflow file)"]["fix"]
    good = _bare_repo(); R2 = G.preflight("me/r", "tok", url="file://" + good); assert all(r["ok"] for r in R2 if r["check"].startswith("write")) 
    assert "mm-preflight" not in subprocess.run(["git", "--git-dir", good, "branch", "--list"], capture_output=True, text=True).stdout          # throwaway branch deleted
    assert G.preflight("me/r", "")[0]["ok"] is False and G.preflight("not a repo!", "tok")[0]["ok"] is False


def test_prune_runs_branch_squashes_and_keeps_newest(tmp_path):
    from mmlab.publish import push_dir_to_branch, prune_runs_branch
    bare = _bare_repo(); url = "file://" + bare
    for i in range(1, 5):
        src = tempfile.mkdtemp(); os.makedirs(f"{src}/run{i}"); json.dump(dict(mode="live", variant="gated", ret_bps=float(i), n_orders=i, symbols=["BTC/USD"]), open(f"{src}/run{i}/summary.json", "w")); push_dir_to_branch(src, "runs", url, message=f"b{i}"); time.sleep(1.1)
    res = prune_runs_branch(url, "runs", keep=2); files = set(subprocess.run(["git", "--git-dir", bare, "ls-tree", "-r", "--name-only", "runs"], capture_output=True, text=True).stdout.split())
    assert res["pushed"] and res["removed"] == ["run1", "run2"] and "run3/summary.json" in files and "run4/summary.json" in files and "run1/summary.json" not in files
    assert subprocess.run(["git", "--git-dir", bare, "rev-list", "--count", "runs"], capture_output=True, text=True).stdout.strip() == "1"          # history squashed
