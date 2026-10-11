# Secrets: what to add where

**Colab:** left sidebar -> key icon -> add each secret by exactly these names and switch on *Notebook access*. **Kaggle:** see below.

All secrets live in **Kaggle Secrets** (Notebook -> Add-ons -> Secrets -> Add secret, then **tick the checkbox to attach each to the notebook**). The runner notebook copies the ones GitHub needs into **GitHub Actions secrets** for you (`BOOTSTRAP_GITHUB=True`). Never paste a secret into a cell; the runner only prints found/missing.

| Kaggle secret name | Needed for | Required? | How to get it |
|---|---|---|---|
| `ALPACA_API_KEY` | live paper trading (Kaggle run and the GitHub `live-paper` workflow) | for live | alpaca.markets -> switch to the **Paper** account -> API keys |
| `ALPACA_SECRET_KEY` | same | for live | same (shown once) |
| `DISCORD_WEBHOOK_URL` | default channel for all notifications | for Discord | Discord channel -> Edit Channel -> Integrations -> Webhooks -> New Webhook -> Copy URL |
| `DISCORD_WEBHOOK_ORDERS` | orders + fills channel (optional; falls back to the default URL) | optional | a webhook on your #orders channel |
| `DISCORD_WEBHOOK_PNL` | PnL heartbeats + end-of-window summary + plots (optional) | optional | webhook on #pnl |
| `DISCORD_WEBHOOK_ALERTS` | kill switch, crashes, skipped sessions (optional) | optional | webhook on #alerts |
| `GH_TOKEN` | create/push the repo (code + workflows), push runs, set Actions secrets | for GitHub | see below |
| `GH_REPO` | target repo, `owner/name` (not sensitive, but the runner reads it from here) | for GitHub | e.g. `yourname/mm-statmech-lab` |

Webhook URLs are secrets: anyone holding one can post to your channel.

## GH_TOKEN
* **Easiest:** a *classic* personal access token with scopes **`repo`** and **`workflow`** (workflow is required to push `.github/workflows/*`). Lets the runner create the repo if it does not exist.
* **Tighter:** create an **empty repo yourself** in the GitHub UI, then a *fine-grained* token restricted to that repo with **Contents: Read and write**, **Workflows: Read and write**, **Secrets: Read and write**, **Administration/Actions: Read and write** (the last only to flip "Workflow permissions" automatically; if missing, set Settings -> Actions -> General -> Workflow permissions -> *Read and write* by hand). Fine-grained tokens cannot create user repos via the API.
* The GitHub Actions workflows themselves use the built-in `GITHUB_TOKEN`; `GH_TOKEN` is never stored in GitHub.

## GitHub Actions secrets (set automatically by `bootstrap_github.py`; set by hand if you skip it)
`ALPACA_API_KEY`, `ALPACA_SECRET_KEY`, `DISCORD_WEBHOOK_URL`, `DISCORD_WEBHOOK_ORDERS`, `DISCORD_WEBHOOK_PNL`, `DISCORD_WEBHOOK_ALERTS` (only the ones you actually have).

## Not needed
`KAGGLE_USERNAME` / `KAGGLE_KEY` -- only if you want GitHub Actions to push kernels to Kaggle, which this setup does not do.

## If the GitHub repo stays empty
The notebooks now run `scripts/github_preflight.py` first and STOP in the first minute with the exact fix. The usual causes, in order:
1. `GH_TOKEN` / `GH_REPO` not attached to the notebook (Kaggle: Add-ons -> Secrets -> tick the checkbox; Colab: Notebook access) -> "secret missing".
2. Classic token without the **`workflow`** scope (or fine-grained without **Workflows: Read and write**): GitHub rejects the whole push because it contains `.github/workflows/*`. The deploy now falls back to pushing the code without `.github/` and warns loudly.
3. Fine-grained token that cannot see the repo (create an EMPTY repo first and add it under Repository access) or lacks **Contents: Read and write**.
4. `GH_REPO` given as a URL (now normalised) or Internet switched off.
The last cell prints a GITHUB STATUS banner (`github_status.json`, `github_runs_status.json`).
