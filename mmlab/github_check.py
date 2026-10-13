"""GitHub deploy preflight: finds out in seconds (not after a 55-minute run) whether the token can create/push the repo, push workflow files, and write branches."""
import json, os, re, shutil, subprocess, tempfile
import requests
from . import publish as P

def normalize_repo(s):
    s = (s or "").strip(); s = re.sub(r"^(https?://(www\.)?github\.com/|git@github\.com:)", "", s); s = re.sub(r"\.git$", "", s).strip("/"); return s

def _branch_exists(url, branch, token=None):
    tmp = tempfile.mkdtemp(); P._git(["init", "-q"], tmp); P._git(["remote", "add", "origin", url], tmp, token); out = P._git(["ls-remote", "--heads", "origin", branch], tmp, token, check=False); shutil.rmtree(tmp, ignore_errors=True); return "refs/heads/" in out

def _delete_branch(url, branch, token=None, repo=None, api="https://api.github.com"):
    """Delete the throwaway branch; verify it is gone; fall back to the REST API. Returns True if gone."""
    tmp = tempfile.mkdtemp(); P._git(["init", "-q"], tmp); P._git(["remote", "add", "origin", url], tmp, token); P._git(["push", "-q", "origin", "--delete", branch], tmp, token, check=False); shutil.rmtree(tmp, ignore_errors=True)
    if not _branch_exists(url, branch, token) : return True
    if repo and token:
        try: requests.delete(f"{api}/repos/{repo}/git/refs/heads/{branch}", headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}, timeout=20)
        except Exception: pass
    return not _branch_exists(url, branch, token)

def preflight(repo, token, api="https://api.github.com", write_test=True, url=None):
    """Returns list of dict(check, ok, detail, fix). Critical = every check with ok False."""
    R = []; add = lambda c, ok, d, fix="": R.append(dict(check=c, ok=bool(ok), detail=d, fix=fix))
    repo = normalize_repo(repo)
    if not token: add("GH_TOKEN present", False, "secret missing or not attached to this notebook", "Kaggle: Add-ons -> Secrets -> add GH_TOKEN and TICK its checkbox (Colab: key icon -> Notebook access on)"); return R
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo): add("GH_REPO format", False, f"got {repo!r}", "use owner/name, e.g. yourname/mm-statmech-lab"); return R
    add("GH_TOKEN / GH_REPO present", True, f"repo = {repo}")
    H = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}; login = None; classic = False
    try:
        r = requests.get(f"{api}/user", headers=H, timeout=20)
        if r.status_code == 200:
            login = r.json().get("login"); sc = r.headers.get("X-OAuth-Scopes"); classic = sc is not None; scopes = [x.strip() for x in (sc or "").split(",") if x.strip()]
            add("token valid", True, f"authenticated as {login}; type = {'classic PAT' if classic else 'fine-grained / app token'}")
            if classic:
                add("classic scope: repo", "repo" in scopes, f"scopes = {scopes}", "regenerate the classic token with the `repo` scope")
                add("classic scope: workflow", "workflow" in scopes, "needed to push .github/workflows/*", "regenerate the classic token with the `workflow` scope too")
        else: add("token valid", False, f"GET /user -> HTTP {r.status_code}", "token expired/revoked/typo: create a new one (see docs/SECRETS.md)"); return R
    except Exception as e: add("api.github.com reachable", False, f"{type(e).__name__}", "Kaggle: turn Internet ON in the notebook settings"); return R
    exists = None
    try:
        r = requests.get(f"{api}/repos/{repo}", headers=H, timeout=20)
        if r.status_code == 200:
            push = bool(r.json().get("permissions", {}).get("push", True)); exists = True; add("repo exists + push permission", push, f"{repo}: push={push}", "grant the token write access (fine-grained: select this repo, Contents = Read and write)")
        elif repo.split("/")[0].lower() == (login or "").lower() and classic:
            exists = False; add("repo will be created", True, f"{repo} not found; the classic token can create it")
        else: add("repo exists + token can see it", False, f"GET /repos/{repo} -> HTTP {r.status_code}", f"create an EMPTY repo named {repo} in the GitHub UI, and (fine-grained token) add it under 'Repository access'")
    except Exception as e: add("repo lookup", False, type(e).__name__)
    if write_test and exists:
        u = url or P.remote_url(repo, token); tmp = tempfile.mkdtemp(); os.makedirs(f"{tmp}/.github/workflows"); open(f"{tmp}/ping.txt", "w").write("preflight\n"); open(f"{tmp}/.github/workflows/preflight.yml", "w").write("name: preflight\non: workflow_dispatch\njobs: {}\n")
        try: P.push_dir_to_branch(tmp, "mm-preflight", u, message="preflight", ledger=False, retries=1, token=token); gone = _delete_branch(u, "mm-preflight", token, repo, api); add("write test (branch + workflow file)", True, "pushed a throwaway branch incl. .github/workflows file" + ("; branch deleted again" if gone else "; WARNING: could not delete branch mm-preflight -> delete it by hand (git push origin --delete mm-preflight)"))
        except RuntimeError as e:
            m = str(e); wf = "workflow" in m.lower()
            add("write test (branch + workflow file)", False, m[-200:], "token lacks the `workflow` permission (classic: add scope `workflow`; fine-grained: Workflows = Read and write)" if wf else "token cannot write contents (fine-grained: Contents = Read and write; classic: scope `repo`)")
        shutil.rmtree(tmp, ignore_errors=True)
    return R

def render(R):
    lines = [f"{'PASS' if r['ok'] else 'FAIL'}  {r['check']}: {r['detail']}" + ("" if r["ok"] else f"\n      -> FIX: {r['fix']}") for r in R]; return "\n".join(lines), all(r["ok"] for r in R)
