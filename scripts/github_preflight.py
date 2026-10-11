"""Run FIRST: verifies GH_TOKEN/GH_REPO can deploy (create repo, push code + workflows, write branches). Exit 1 on any failure, with the exact fix."""
import _boot, os, sys, json
from mmlab.lab import resolve_credential
from mmlab.github_check import preflight, render, normalize_repo
repo = normalize_repo(os.environ.get("GH_REPO") or resolve_credential("GH_REPO")[0]); tok = os.environ.get("GH_TOKEN") or resolve_credential("GH_TOKEN")[0]
R = preflight(repo, tok); txt, ok = render(R); print(txt); json.dump(dict(ok=ok, repo=repo, checks=R), open("github_preflight.json", "w"), indent=2)
print("\\nGITHUB PREFLIGHT:", "ALL CHECKS PASSED" if ok else "FAILED -- fix the lines marked FAIL above, then re-run"); sys.exit(0 if ok else 1)
