"""Push a runs folder to the `runs` branch of GH_REPO using GH_TOKEN (env / Kaggle / Colab secrets). Rebuilds ledger.csv + INDEX.md over the whole branch."""
import _boot, argparse, os, sys
from mmlab.lab import resolve_credential
import json
from mmlab.publish import push_dir_to_branch, remote_url
from mmlab.github_check import normalize_repo
ap = argparse.ArgumentParser(); ap.add_argument("--src", default="runs"); ap.add_argument("--branch", default="runs"); ap.add_argument("--dest", default="."); ap.add_argument("--repo", default=os.environ.get("GH_REPO") or resolve_credential("GH_REPO")[0]); ap.add_argument("--message", default="runs from Kaggle/Colab")
a = ap.parse_args(); a.repo = normalize_repo(a.repo); tok = os.environ.get("GH_TOKEN") or resolve_credential("GH_TOKEN")[0]
if not (a.repo and tok): sys.exit("need GH_REPO (owner/name) and GH_TOKEN (fine-grained PAT, Contents: read+write on that repo) -> not publishing")
r = push_dir_to_branch(a.src, a.branch, remote_url(a.repo, tok), dest=a.dest, message=a.message, ledger=(a.branch == "runs"), token=tok); print("publish:", r); print(f"runs branch: https://github.com/{a.repo}/tree/{a.branch}")
json.dump(dict(repo=a.repo, branch=a.branch, result=r), open("github_runs_status.json", "w"))
