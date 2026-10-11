"""One-time: create/push this repo (incl. .github/workflows) to GitHub and copy your Alpaca/Discord secrets into GitHub Actions secrets. Writes github_status.json; exits 1 on failure.
Token: classic PAT with `repo` + `workflow` scopes, OR a fine-grained PAT on an EMPTY repo you created with Contents, Workflows and Secrets = read/write."""
import _boot, argparse, json, os, sys, traceback
from mmlab.lab import resolve_credential
from mmlab.publish import ensure_repo, push_code_tree, set_actions_secrets, configure_actions
from mmlab.github_check import normalize_repo
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default=os.environ.get("GH_REPO") or resolve_credential("GH_REPO")[0]); ap.add_argument("--public", action="store_true"); ap.add_argument("--no-secrets", action="store_true"); a = ap.parse_args()
repo = normalize_repo(a.repo); tok = os.environ.get("GH_TOKEN") or resolve_credential("GH_TOKEN")[0]; st = dict(repo=repo, url=f"https://github.com/{repo}", steps={}, ok=False)
def save(): json.dump(st, open("github_status.json", "w"), indent=2)
if not (repo and tok): st["steps"]["inputs"] = "GH_REPO / GH_TOKEN missing"; save(); sys.exit("need GH_REPO and GH_TOKEN")
try:
    st["steps"]["repo"] = ensure_repo(repo, tok, private=not a.public); print("repo:", st["steps"]["repo"])
    st["steps"]["code"] = push_code_tree(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), repo, tok); print("code:", st["steps"]["code"])
    if st["steps"]["code"] == "pushed_without_workflows": print("WARNING: .github/ was NOT pushed (token lacks the workflow permission) -> GitHub Actions will not exist until you add it and re-run")
    st["steps"]["settings"] = configure_actions(repo, tok); print("repo settings (HTTP codes; 200/204 ok, 403 = set Settings > Actions > General > Workflow permissions = Read and write by hand):", st["steps"]["settings"])
    if not a.no_secrets:
        names = ["ALPACA_API_KEY", "ALPACA_SECRET_KEY", "DISCORD_WEBHOOK_URL", "DISCORD_WEBHOOK_ORDERS", "DISCORD_WEBHOOK_PNL", "DISCORD_WEBHOOK_ALERTS"]
        st["steps"]["actions_secrets_set"] = set_actions_secrets(repo, tok, {n: (os.environ.get(n) or resolve_credential(n)[0]) for n in names}); print("actions secrets set:", st["steps"]["actions_secrets_set"])
    st["ok"] = st["steps"]["code"] in ("pushed", "no changes", "pushed_without_workflows"); save(); sys.exit(0 if st["ok"] else 1)
except SystemExit: raise
except Exception as e:
    st["steps"]["error"] = f"{type(e).__name__}: {str(e)[-400:]}".replace(tok, "***"); save(); print("BOOTSTRAP FAILED:", st["steps"]["error"]); sys.exit(1)
