"""Publish run folders to a GitHub branch from anywhere (Kaggle, Colab, laptop) and bootstrap the repo + Actions secrets. Tokens are never printed."""
import base64, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import requests

def _git(args, cwd, token=None, check=True):
    r = subprocess.run(["git", "-c", "user.name=mm-statmech-bot", "-c", "user.email=bot@users.noreply.github.com"] + args, cwd=cwd, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    if token: out = out.replace(token, "***")
    if check and r.returncode != 0: raise RuntimeError(f"git {' '.join(args[:2])} failed: {out[-500:]}")
    return out

def remote_url(repo, token=None): return f"https://x-access-token:{token}@github.com/{repo}.git" if token else f"https://github.com/{repo}.git"

def push_dir_to_branch(src, branch, url, dest=".", message="update", ledger=True, retries=4, token=None):
    """Copy `src` into branch:dest (orphan branch created if absent), optionally rebuild ledger.csv/INDEX.md over the whole branch, commit, push; on a push race re-sync and retry."""
    ledger_script = Path(__file__).resolve().parent.parent / "scripts" / "update_ledger.py"; last = ""
    for attempt in range(retries):
        tmp = tempfile.mkdtemp(); _git(["init", "-q"], tmp); _git(["remote", "add", "origin", url], tmp, token)
        exists = bool(_git(["ls-remote", "--heads", "origin", branch], tmp, token, check=False).strip()) and "refs/heads" in _git(["ls-remote", "--heads", "origin", branch], tmp, token, check=False)
        if exists: _git(["fetch", "-q", "--depth", "1", "origin", branch], tmp, token); _git(["checkout", "-q", "-B", branch, "FETCH_HEAD"], tmp, token)
        else: _git(["checkout", "-q", "--orphan", branch], tmp, token)
        target = os.path.join(tmp, dest); os.makedirs(target, exist_ok=True); shutil.copytree(src, target, dirs_exist_ok=True)
        if ledger and ledger_script.exists(): subprocess.run([sys.executable, str(ledger_script), tmp], capture_output=True)
        _git(["add", "-A"], tmp, token)
        if not _git(["status", "--porcelain"], tmp, token).strip(): shutil.rmtree(tmp, ignore_errors=True); return "no changes"
        _git(["commit", "-q", "-m", message], tmp, token)
        try:
            _git(["push", "-q", "origin", f"HEAD:refs/heads/{branch}"], tmp, token); shutil.rmtree(tmp, ignore_errors=True); return "pushed"
        except RuntimeError as e:
            last = str(e); shutil.rmtree(tmp, ignore_errors=True)
            if any(k in last.lower() for k in ("without `workflow` scope", "workflow` scope", "permission to", "authentication failed", "denied", "403", "protected branch", "repository not found")): break      # not a race: retrying cannot help
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"push failed: {last}")

def encrypt_secret(public_key_b64, value):
    """GitHub Actions secret encryption: libsodium sealed box against the repo's public key."""
    from nacl import public
    return base64.b64encode(public.SealedBox(public.PublicKey(base64.b64decode(public_key_b64))).encrypt(value.encode())).decode()

def set_actions_secrets(repo, token, secrets, api="https://api.github.com"):
    H = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    k = requests.get(f"{api}/repos/{repo}/actions/secrets/public-key", headers=H, timeout=20); k.raise_for_status(); k = k.json(); done = []
    for name, val in secrets.items():
        if not val: continue
        r = requests.put(f"{api}/repos/{repo}/actions/secrets/{name}", headers=H, json=dict(encrypted_value=encrypt_secret(k["key"], val), key_id=k["key_id"]), timeout=20)
        if r.status_code in (201, 204): done.append(name)
        else: print(f"[github] secret {name}: HTTP {r.status_code}")
    return done

def ensure_repo(repo, token, private=True, api="https://api.github.com"):
    H = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    if requests.get(f"{api}/repos/{repo}", headers=H, timeout=20).status_code == 200: return "exists"
    r = requests.post(f"{api}/user/repos", headers=H, json=dict(name=repo.split("/")[1], private=private, description="mm-statmech-lab"), timeout=20)
    if r.status_code in (201,): return "created"
    raise RuntimeError(f"cannot create repo (HTTP {r.status_code}); create an empty repo {repo} in the GitHub UI and re-run")

def push_code_tree(tree_dir, repo, token, branch="main", url=None, message="deploy mm-statmech-lab"):
    """Whole repo -> branch. Returns 'pushed' or 'pushed_without_workflows' (token lacks the workflow permission: code lands, .github/ is withheld and the caller must warn)."""
    tmp = tempfile.mkdtemp(); dst = os.path.join(tmp, "tree")
    shutil.copytree(tree_dir, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", "runs", "dist_notebooks", "lab_outputs", "bundle.json", ".pytest_cache", "*.pyc", "incoming", ".env"))
    u = url or remote_url(repo, token)
    try: return push_dir_to_branch(dst, branch, u, message=message, ledger=False, token=token)
    except RuntimeError as e:
        if "workflow" not in str(e).lower(): raise
        shutil.rmtree(os.path.join(dst, ".github"), ignore_errors=True)
        r = push_dir_to_branch(dst, branch, u, message=message + " (without .github: token lacks workflow permission)", ledger=False, token=token); return "pushed_without_workflows" if r in ("pushed", "no changes") else r

def configure_actions(repo, token, api="https://api.github.com"):
    """Best effort: enable Actions and give GITHUB_TOKEN read+write so the workflows can push to the runs/data branches. Needs Administration/Actions write on the token."""
    H = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}; out = {}
    for nm, url, body in (("enable_actions", f"{api}/repos/{repo}/actions/permissions", {"enabled": True, "allowed_actions": "all"}),
                          ("workflow_write_permission", f"{api}/repos/{repo}/actions/permissions/workflow", {"default_workflow_permissions": "write", "can_approve_pull_request_reviews": False})):
        try: out[nm] = requests.put(url, headers=H, json=body, timeout=20).status_code
        except Exception as e: out[nm] = type(e).__name__
    return out


def prune_runs_branch(url, branch="runs", keep=30, token=None, dry_run=False):
    """Keep only the newest `keep` push batches (by first-add commit time) of top-level run folders, rebuild ledger/INDEX, and force-push ONE squashed orphan commit so old blobs become unreachable."""
    ledger_script = Path(__file__).resolve().parent.parent / "scripts" / "update_ledger.py"; tmp = tempfile.mkdtemp(); _git(["init", "-q"], tmp); _git(["remote", "add", "origin", url], tmp, token)
    _git(["fetch", "-q", "origin", branch], tmp, token); _git(["checkout", "-q", "-B", branch, "FETCH_HEAD"], tmp, token)
    log = _git(["log", "--diff-filter=A", "--name-only", "--format=@%ct"], tmp, token); first = {}; ts = None
    for ln in log.splitlines():
        if ln.startswith("@"): ts = int(ln[1:])
        elif ln.strip() and "/" in ln:
            top = ln.split("/")[0]; first[top] = min(first.get(top, ts), ts)
    batches = sorted(set(first.values()), reverse=True); keep_batches = set(batches[:keep]); drop = sorted(d for d, t in first.items() if t not in keep_batches and os.path.isdir(os.path.join(tmp, d)))
    if dry_run or not drop: shutil.rmtree(tmp, ignore_errors=True); return dict(removed=drop, kept_batches=len(keep_batches), pushed=False)
    for d in drop: shutil.rmtree(os.path.join(tmp, d), ignore_errors=True)
    if ledger_script.exists(): subprocess.run([sys.executable, str(ledger_script), tmp], capture_output=True)
    _git(["checkout", "-q", "--orphan", "squashed"], tmp, token); _git(["add", "-A"], tmp, token); _git(["commit", "-q", "-m", f"prune: keep newest {keep} batches, removed {len(drop)} run folders"], tmp, token)
    _git(["push", "-q", "--force", "origin", f"squashed:refs/heads/{branch}"], tmp, token); shutil.rmtree(tmp, ignore_errors=True); return dict(removed=drop, kept_batches=len(keep_batches), pushed=True)
