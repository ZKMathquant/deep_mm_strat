"""Keep the `runs` branch small: keep only the newest K push batches of run folders and force-push one squashed commit. Run by hand or from the historical workflow (best effort)."""
import _boot, argparse, os
from mmlab.lab import resolve_credential
from mmlab.publish import prune_runs_branch, remote_url
from mmlab.github_check import normalize_repo
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default=os.environ.get("GH_REPO") or os.environ.get("GITHUB_REPOSITORY") or resolve_credential("GH_REPO")[0]); ap.add_argument("--branch", default="runs"); ap.add_argument("--keep", type=int, default=30); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or resolve_credential("GH_TOKEN")[0]; repo = normalize_repo(a.repo)
print(prune_runs_branch(remote_url(repo, tok), a.branch, a.keep, tok, a.dry_run))
