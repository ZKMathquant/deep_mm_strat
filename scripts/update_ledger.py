"""Stdlib-only: scan a runs tree, append every run (live + replay + scenario) to ledger.csv and rewrite INDEX.md. Safe to re-run."""
import csv, json, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else "."
rows = []
for d, _, fs in os.walk(root):
    if "summary.json" in fs and ".git" not in d:
        try: s = json.load(open(os.path.join(d, "summary.json")))
        except Exception: continue
        rel = os.path.relpath(d, root)
        rows.append(dict(run=rel, mode=s.get("mode", ""), scenario=s.get("scenario") or "", variant=s.get("variant", ""), symbols=",".join(s.get("symbols", [])) if isinstance(s.get("symbols"), list) else s.get("symbols", ""),
                         cycles=s.get("cycles", ""), n_orders=s.get("n_orders", ""), ret_bps=s.get("ret_bps", ""), max_dd_bps=s.get("max_dd_bps", ""), bundle_trained_on_real=s.get("bundle_trained_on_real", ""), git_sha=s.get("git_sha", ""),
                         has_report=os.path.exists(os.path.join(d, "REPORT.md"))))
rows.sort(key=lambda r: r["run"], reverse=True)
if rows:
    with open(os.path.join(root, "ledger.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
L = ["# All runs (live paper + replay + scenarios)", "", f"{len(rows)} runs. Open a run's REPORT.md for plots, window-segment tables and diversification.", "", "| run | mode | scenario | variant | return (bps) | orders | report |", "|---|---|---|---|---|---|---|"]
for r in rows[:500]:
    try: rb = f"{float(r['ret_bps']):+.2f}"
    except Exception: rb = str(r["ret_bps"])
    L.append(f"| `{r['run']}` | {r['mode']} | {r['scenario']} | {r['variant']} | {rb} | {r['n_orders']} | " + (f"[REPORT]({r['run']}/REPORT.md)" if r["has_report"] else "") + " |")
open(os.path.join(root, "INDEX.md"), "w").write("\n".join(L) + "\n"); print(f"ledger: {len(rows)} runs")
