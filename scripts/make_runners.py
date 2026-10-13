"""Generates the launcher notebooks into dist_notebooks/ (git-ignored, excluded from the repo zip):
  mm_kaggle_runner_slim.ipynb  (~25 KB; Kaggle's notebook size limit is ~1 MB) -> needs the repo attached as a Kaggle DATASET (upload mm-statmech-lab.zip)
  mm_colab_runner.ipynb        (~1.7 MB; embeds the whole repo as base64)       -> Colab has no such limit; also reads the repo from /content or Drive if you upload the zip
Each: reads secrets (env / Kaggle Secrets / Colab Secrets), fetches the repo, optionally deploys it to GitHub (+ Actions secrets), trains the bundle, runs live-paper and/or historical sessions with Discord
notifications, pushes every run to the GitHub `runs` branch, and optionally runs the T4/GPU research suite."""
import os, io, zipfile, base64, sys, nbformat as nbf
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def embedded_repo_b64():
    buf = io.BytesIO(); skip = ("runs", "examples", "dist_notebooks", "lab_outputs", "__pycache__", ".pytest_cache", ".git")
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d, ds, fs in os.walk(ROOT):
            ds[:] = [x for x in ds if x not in skip]
            for f in fs:
                if f.endswith(".pyc") or f == "bundle.json": continue
                p = os.path.join(d, f); z.write(p, os.path.join("mm-statmech-lab", os.path.relpath(p, ROOT)))
    return base64.b64encode(buf.getvalue()).decode()

HEAD_KAGGLE = """# mm-statmech-lab -- Kaggle runner (slim: the repo comes from a Kaggle Dataset)
**Before you press Run**
1. **Add the repo as a Dataset (once):** kaggle.com -> Datasets -> New Dataset -> upload `mm-statmech-lab.zip` (Kaggle unpacks it) -> Create. In this notebook: right panel **Add Input -> Your Datasets -> select it**. (Any layout works: the runner searches `/kaggle/input` for the folder or the zip.)
2. Right panel -> **Add-ons -> Secrets**: add the secrets in `docs/SECRETS.md` and **tick the checkbox next to each to attach it to THIS notebook**.
3. Right panel -> **Internet: On**. Accelerator: **GPU T4** is only used by the optional research cell (`MM_RESEARCH=1`); the trader itself is CPU.
4. Choose `MODE` below, then **Save Version -> Save & Run All (Commit)** for an unattended run (outputs stay in `/kaggle/working`).
With `BOOTSTRAP_GITHUB=True` (default) it creates the GitHub repo if missing, pushes the whole repo incl. `.github/workflows`, copies your Alpaca/Discord secrets into GitHub Actions secrets and pushes every run to the `runs` branch. It never prints secret values."""
HEAD_COLAB = """# mm-statmech-lab -- Colab runner (the whole repo is embedded in this notebook)
**Before you press Run**
1. **Secrets:** left sidebar -> key icon -> add the secrets in `docs/SECRETS.md` and switch on **Notebook access** for each. (Names must match exactly.)
2. Optional GPU: Runtime -> Change runtime type -> **T4 GPU** (only used by the research cell, `MM_RESEARCH=1`; the trader is CPU).
3. **Keep the tab open** for the whole live session (free Colab disconnects idle/background tabs; sessions are capped at ~12 h). `/content` is wiped when the runtime ends: everything important is pushed to GitHub / Discord; set `SAVE_TO_DRIVE=True` to also copy runs to Google Drive.
4. Run all cells. With `BOOTSTRAP_GITHUB=True` (default) it creates the GitHub repo if missing, pushes the whole repo incl. workflows, copies your Alpaca/Discord secrets into GitHub Actions secrets and pushes every run to the `runs` branch. It never prints secret values."""

def build(variant):
    cells = [md(HEAD_COLAB if variant == "colab" else HEAD_KAGGLE),
     code("REPO_ZIP_B64 = " + (repr(embedded_repo_b64()) + "   # the whole repo, zipped + base64 (collapse this cell)" if variant == "colab" else '""   # slim notebook: the repo is read from the attached Kaggle Dataset')),
     code('''import os, sys, subprocess, json, shutil, glob, time, zipfile
ON_KAGGLE = os.path.exists("/kaggle/working"); ON_COLAB = "google.colab" in sys.modules or os.path.exists("/content/sample_data")
SECRET_NAMES = ["ALPACA_API_KEY", "ALPACA_SECRET_KEY", "DISCORD_WEBHOOK_URL", "DISCORD_WEBHOOK_ORDERS", "DISCORD_WEBHOOK_PNL", "DISCORD_WEBHOOK_ALERTS", "GH_TOKEN", "GH_REPO"]
def load_secret(name):
    if os.environ.get(name): return os.environ[name], "environment"
    try:
        from kaggle_secrets import UserSecretsClient
        v = UserSecretsClient().get_secret(name)
        if v: return v, "Kaggle secrets"
    except Exception: pass
    try:
        from google.colab import userdata
        v = userdata.get(name)
        if v: return v, "Colab secrets"
    except Exception: pass
    return "", None
STATUS = {}
for n in SECRET_NAMES:
    v, src = load_secret(n)
    if v: os.environ[n] = v
    STATUS[n] = f"found ({src})" if v else "missing"
for n, s in STATUS.items(): print(f"{n:24s} {s}")
print("\\nplatform:", "Kaggle" if ON_KAGGLE else "Colab" if ON_COLAB else "other", "| Alpaca keys ok:", STATUS["ALPACA_API_KEY"] != "missing" and STATUS["ALPACA_SECRET_KEY"] != "missing", "| Discord ok:", any(STATUS[k] != "missing" for k in ("DISCORD_WEBHOOK_URL", "DISCORD_WEBHOOK_ORDERS", "DISCORD_WEBHOOK_PNL")), "| can push to GitHub:", STATUS["GH_TOKEN"] != "missing" and STATUS["GH_REPO"] != "missing")'''),
     code('''# ----------------------------- CONFIG -----------------------------
MODE = os.environ.get("MM_MODE", "both")          # "live" (Alpaca PAPER, bounded) | "historical" (replay + shock scenarios, no keys) | "both" | "collect" (record real L2 books for MINUTES -> pushed to the `data` branch)
UNIVERSE = "all"                                  # live: "equities" | "crypto" | "all"   (equities are dropped automatically when the US market is closed)
MINUTES = float(os.environ.get("MM_MINUTES", "55"))
VARIANT = "gated"                                 # gated | thr | micro | bh
NO_EDGE_FILTER = False                            # True = trade even when predicted edge < assumed costs (plumbing/activity run)
CRYPTO_FEE_BPS = 25.0                             # per-side fee ASSUMED by the edge filter (live-account taker tier; paper fee treatment undocumented -> try 0)
NOTIFY = True                                     # Discord: orders, fills, PnL heartbeats, final summary + plots
PUSH_RUNS = True                                  # push every run to the GitHub `runs` branch (needs GH_TOKEN + GH_REPO)
BOOTSTRAP_GITHUB = bool(int(os.environ.get("MM_BOOTSTRAP", "1")))   # create/push the WHOLE repo (code + Actions workflows), copy secrets into GitHub Actions secrets; idempotent
RUN_RESEARCH = bool(int(os.environ.get("MM_RESEARCH", "0")))        # optional GPU cell: lead-lag, break-even tables, robustness suite (thousands of synthetic markets), capacity study, gate study
STRICT_GITHUB = bool(int(os.environ.get("MM_STRICT_GITHUB", "1")))   # True: STOP in the first minute if the GitHub deploy cannot work (instead of discovering it after the long run)
SAVE_TO_DRIVE = False                             # Colab only: also copy runs to Google Drive (/MyDrive/mm_runs)
FAST = bool(int(os.environ.get("MM_FAST", "0")))  # smoke-test sizes
print(dict(MODE=MODE, UNIVERSE=UNIVERSE, MINUTES=MINUTES, VARIANT=VARIANT, NOTIFY=NOTIFY, PUSH_RUNS=PUSH_RUNS, BOOTSTRAP_GITHUB=BOOTSTRAP_GITHUB, RUN_RESEARCH=RUN_RESEARCH, FAST=FAST))'''),
     code('''# ----------------------------- fetch the repo -----------------------------
WORK = os.environ.get("MM_WORK") or ("/kaggle/working" if ON_KAGGLE else "/content" if ON_COLAB else os.path.abspath("./mm_work")); os.makedirs(WORK, exist_ok=True); DEST = f"{WORK}/mm-statmech-lab"
def _unpack_zip(z):
    names = zipfile.ZipFile(z).namelist(); hit = [n for n in names if n.endswith("mmlab/lab.py")]
    if not hit: return False
    tmp = f"{WORK}/_unz"; shutil.rmtree(tmp, ignore_errors=True); zipfile.ZipFile(z).extractall(tmp); root = os.path.join(tmp, hit[0][: -len("mmlab/lab.py")]).rstrip("/")
    shutil.rmtree(DEST, ignore_errors=True); shutil.copytree(root, DEST); shutil.rmtree(tmp, ignore_errors=True); return True
def find_repo():
    for p in [os.environ.get("MM_LOCAL_REPO", ""), DEST]:
        if p and os.path.exists(os.path.join(p, "mmlab", "lab.py")): return p, "existing folder"
    inp = os.environ.get("MM_INPUT_ROOT", "/kaggle/input")                      # Kaggle Dataset (auto-unzipped folder, or the zip itself), any nesting depth
    if os.path.isdir(inp):
        for d, ds, fs in os.walk(inp):
            if d.count(os.sep) - inp.count(os.sep) > 6: ds[:] = []; continue
            if os.path.exists(os.path.join(d, "mmlab", "lab.py")): shutil.rmtree(DEST, ignore_errors=True); shutil.copytree(d, DEST); return DEST, f"copied from attached dataset ({d})"
            for f in fs:
                if f.endswith(".zip") and _unpack_zip(os.path.join(d, f)): return DEST, f"unzipped from attached dataset ({os.path.join(d, f)})"
    for pat in ("/content/*.zip", "/content/drive/MyDrive/*.zip", "/content/drive/MyDrive/**/mm-statmech-lab*.zip"):    # Colab: zip uploaded to the session / Drive
        for z in glob.glob(pat, recursive=True):
            if _unpack_zip(z): return DEST, f"unzipped {z}"
    if REPO_ZIP_B64:
        import base64, io
        z = f"{WORK}/_embedded.zip"; open(z, "wb").write(base64.b64decode(REPO_ZIP_B64))
        if _unpack_zip(z): os.remove(z); return DEST, "unzipped the repo embedded in this notebook"
    repo, tok = os.environ.get("GH_REPO", ""), os.environ.get("GH_TOKEN", "")
    if repo:
        url = f"https://x-access-token:{tok}@github.com/{repo}.git" if tok else f"https://github.com/{repo}.git"
        r = subprocess.run(["git", "clone", "-q", "--depth", "1", url, DEST], capture_output=True, text=True)
        if r.returncode == 0: return DEST, f"cloned {repo}"
        raise RuntimeError("git clone failed: " + (r.stderr or "").replace(tok, "***")[-300:])
    raise RuntimeError("repo not found: attach the mm-statmech-lab Dataset (Kaggle: Add Input), or upload the zip to /content (Colab), or set secret GH_REPO (+GH_TOKEN if private)")
REPO, how = find_repo(); os.chdir(REPO); print("repo at", REPO, "|", how)
if how.startswith("cloned"): subprocess.run(["git", "remote", "set-url", "origin", f"https://github.com/{os.environ['GH_REPO']}.git"], cwd=REPO)      # strip the token from .git/config
need = ["alpaca-py", "tabulate"] + (["pynacl"] if BOOTSTRAP_GITHUB else [])
subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + need, check=False)
def run(cmd, env_extra=None):
    """Stream a subprocess to the notebook output (secrets are in the environment, never on the command line)."""
    env = dict(os.environ, **(env_extra or {})); p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env, cwd=REPO)
    for line in p.stdout: print(line, end="")
    return p.wait()'''),
     code('''# ----------------------------- GitHub PREFLIGHT (seconds, before anything long) -----------------------------
if BOOTSTRAP_GITHUB or (PUSH_RUNS and (os.environ.get("GH_TOKEN") or os.environ.get("GH_REPO"))):      # strict only when you actually asked for GitHub
    rc_pf = run([sys.executable, "scripts/github_preflight.py"])
    if rc_pf != 0 and STRICT_GITHUB: raise RuntimeError("GitHub preflight FAILED (see the FAIL lines above). Fix them and re-run, or set MM_BOOTSTRAP=0 / STRICT_GITHUB=False to run without GitHub.")
else: print("GitHub deploy/push disabled -> preflight skipped")'''),
     code('''if BOOTSTRAP_GITHUB and os.environ.get("GH_TOKEN") and os.environ.get("GH_REPO"):
    print("bootstrap rc =", run([sys.executable, "scripts/bootstrap_github.py"]))
elif not BOOTSTRAP_GITHUB: print("BOOTSTRAP_GITHUB=False -> skipped")
else: print("GH_TOKEN / GH_REPO missing -> the repo was NOT deployed to GitHub (add both secrets and re-run)")'''),
     code('''have_real = len(glob.glob("data/sessions/**/lob_*", recursive=True)) >= 4
print("recorded real sessions available:", have_real)
print("train bundle rc =", run([sys.executable, "scripts/train_bundle.py", "--out", "bundle.json"]))'''),
     code('''os.makedirs("runs", exist_ok=True); stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()); notify = ["--notify"] if NOTIFY else []; rc = {}
if MODE == "collect":
    rc["collect"] = run([sys.executable, "scripts/collect_lob.py", "--minutes", str(MINUTES if MINUTES != 55.0 else 120.0), "--out", "out_sessions"], dict(MM_NET="1"))
    if os.environ.get("GH_TOKEN") and os.environ.get("GH_REPO") and os.path.isdir("out_sessions"):
        rc["push_sessions"] = run([sys.executable, "scripts/publish_runs.py", "--src", "out_sessions", "--branch", "data", "--dest", "sessions", "--message", f"L2 sessions from notebook {stamp}"])
if MODE in ("live", "both"):
    flags = ["--mode", "live", "--universe", UNIVERSE, "--require-open", "--minutes", str(MINUTES), "--variant", VARIANT, "--crypto-fee-bps", str(CRYPTO_FEE_BPS)] + (["--no-edge-filter"] if NO_EDGE_FILTER else [])
    rc["live"] = run([sys.executable, "scripts/run_session.py"] + flags + notify + ["--out", f"runs/live_{UNIVERSE}_{stamp}"], dict(MM_NET="1"))
if MODE in ("historical", "both"):
    venues = ["coinbase"] if FAST else ["coinbase", "kraken", "binance"]; variants = ["gated"] if FAST else ["gated", "micro", "bh"]
    for v in venues:
        for p in variants: rc[f"replay_{v}_{p}"] = run([sys.executable, "scripts/run_session.py", "--mode", "replay", "--venue", v, "--variant", p, "--fee-bps", "1.0"] + notify + ["--out", f"runs/replay_{v}_{p}_{stamp}"], dict(MM_NET="0"))
    scen = ["--scenarios", "flash_crash,null_control", "--fast"] if FAST else ["--scenarios", "all"]
    rc["scenarios"] = run([sys.executable, "scripts/run_scenarios.py"] + scen + ["--out", f"runs/scenarios_{stamp}"], dict(MM_NET="0"))
print("\\nexit codes:", rc)'''),
     code('''if ON_KAGGLE:
    shutil.rmtree("/kaggle/working/runs_out", ignore_errors=True); shutil.copytree("runs", "/kaggle/working/runs_out", dirs_exist_ok=True); print("runs copied to /kaggle/working/runs_out (visible in the notebook Output tab)")
if ON_COLAB and SAVE_TO_DRIVE:
    from google.colab import drive; drive.mount("/content/drive"); shutil.copytree("runs", "/content/drive/MyDrive/mm_runs", dirs_exist_ok=True); print("runs copied to Google Drive /MyDrive/mm_runs")
if PUSH_RUNS and os.environ.get("GH_TOKEN") and os.environ.get("GH_REPO"): print("publish rc =", run([sys.executable, "scripts/publish_runs.py", "--src", "runs", "--message", f"runs from {'Kaggle' if ON_KAGGLE else 'Colab' if ON_COLAB else 'notebook'} {stamp}"]))
else: print("PUSH_RUNS off or GH_TOKEN/GH_REPO missing -> not pushed to GitHub")
for f in sorted(glob.glob("runs/**/REPORT.md", recursive=True))[:3]: print("\\n=====", f); print(open(f).read()[:1800])'''),
     code('''if RUN_RESEARCH:
    import torch; print("torch", torch.__version__, "| cuda:", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
    R0 = f"runs/research_{stamp}"; E = dict(MM_NET="0"); py = sys.executable
    print("lead-lag rc =", run([py, "scripts/leadlag_real.py", "--dirs", "data/sessions", "--out", f"{R0}/leadlag", "--max-lag", "1.5", "--lag-step", "0.05"], E))
    print("theory rc =", run([py, "scripts/theory_report.py", "--dirs", "data/sessions", "--out", f"{R0}/theory"], E))
    print("robust suite rc =", run([py, "scripts/robust_suite.py", "--n", "40" if FAST else "1500", "--n-train", "15" if FAST else "100", "--seq-epochs", "2" if FAST else "12", "--out", f"{R0}/robust"], E))
    print("capacity rc =", run([py, "scripts/capacity_study.py", "--sizes", "2000,4000" if FAST else "2000,6000,16000,40000", "--seeds", "1" if FAST else "3", "--seq-epochs", "2" if FAST else "12", "--out", f"{R0}/capacity"], E))
    print("gate study rc =", run([py, "scripts/gate_study.py", "--out", f"{R0}/gate_study"] + (["--fast"] if FAST else []), E))
    if PUSH_RUNS and os.environ.get("GH_TOKEN") and os.environ.get("GH_REPO"): print("publish research rc =", run([sys.executable, "scripts/publish_runs.py", "--src", "runs", "--message", f"research from notebook {stamp}"]))
else: print("RUN_RESEARCH=False -> skipped (set env MM_RESEARCH=1 or edit RUN_RESEARCH; the T4/GPU is used only here, by the CNN-LSTM)")'''),
     code('''print("=" * 78); print("GITHUB STATUS"); print("=" * 78)
for f in ("github_status.json", "github_runs_status.json"):
    p = os.path.join(REPO, f)
    print(f, "->", open(p).read() if os.path.exists(p) else "NOT WRITTEN (that step did not run)")
st = os.path.join(REPO, "github_status.json")
ok = os.path.exists(st) and json.load(open(st)).get("ok")
print("\\nRESULT:", "repo deployed -> https://github.com/" + os.environ.get("GH_REPO", "?") if ok else "REPO WAS NOT DEPLOYED TO GITHUB -- read the preflight/bootstrap output above")''')]
    nb = nbf.v4.new_notebook(); nb.cells = cells; nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}
    if variant == "colab": nb.metadata["colab"] = {"provenance": [], "gpuType": "T4"}
    return nb

if __name__ == "__main__":
    out = os.path.join(ROOT, "dist_notebooks"); os.makedirs(out, exist_ok=True)
    for variant, name in (("kaggle", "mm_kaggle_runner_slim.ipynb"), ("colab", "mm_colab_runner.ipynb")):
        nbf.write(build(variant), os.path.join(out, name)); print(f"wrote dist_notebooks/{name}: {os.path.getsize(os.path.join(out, name)) / 1024:.0f} KB")
