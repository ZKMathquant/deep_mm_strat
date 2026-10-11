# mm-statmech-lab

Stat-mech / econophysics regime gating for limit-order-book (LOB) signals — with a research engine, a **live Alpaca-paper trader**, an **offline replay + market-shock simulator**, and GitHub Actions that run both on a schedule and **save every run** (orders, microstructure time series, window-segment tables, diversification tables, plots, REPORT.md).

> Research code. **Paper trading only** (the Alpaca broker refuses to start on a non-paper endpoint). Not investment advice.

## The two workflows you asked for (+ two supporting ones)

| workflow | what it runs | keys needed | when |
|---|---|---|---|
| **`live-paper`** | Alpaca **PAPER** session, bounded (default 55 min), then flatten. Equities job at weekday market open (cron 13:35 + 14:35 UTC covers EDT/EST; exits without trading if the market is closed; capped to time-to-close − 5 min). Crypto job every 6 h, 24/7 — the one that runs when US equities are closed. | `ALPACA_API_KEY`, `ALPACA_SECRET_KEY` (paper keys) | schedule + manual dispatch |
| **`historical`** | Replay of **recorded real L2 sessions** (Coinbase/Kraken/Binance) × policy variants, the **shock-scenario suite** (flash crash, liquidity drought, news jump, vol-regime shift, trend burst, spoofing, toxic flow, alpha decay, calm + null controls), and weekly the **gate study** | none | nightly + Monday + dispatch |
| `collect-lob` | Records ~50 min of real L2 books + aggressor trades per run → `data` branch. This is how the real dataset grows (one 60-min Kaggle run is not enough for statistics). | none | every 6 h |
| `ci` | tests + a 2-scenario smoke run | none | push / PR |

### What every run saves (live **and** historical — identical layout)
`runs/<run>/` → `orders.csv`, `timeseries.csv` (per-cycle mid, spread, queue imbalance, OFI, kinetic energy, temperature, entropy, liquidity vacuum, Hawkes ratio, P(calm), score, position, equity), `equity.csv`, `summary.json`, **`window_segments.csv`** (microstructure + diversification by thirds of the window, and *shock / outside-shock* when a shock is injected), `per_symbol_microstructure.csv`, **`diversification.csv`** (rolling avg pairwise correlation, market-mode share, effective independent bets, effective number of positions, gross/net exposure, HHI, diversification ratio), plots (`micro_<symbol>.png` 7-panel evolution of the book through the window, `diversification.png`, `corr_heatmaps.png` start/middle/end, `equity.png`) and a `REPORT.md` embedding all of it.

Where to look: branch **`runs`** (browsable; `INDEX.md` + `ledger.csv` list *all* runs of both kinds and are rebuilt on every push), the run's **Actions artifact** (90 days), and the **job summary** page.

## Run it from Kaggle (and deploy the whole repo to GitHub from there)
Upload **`dist_notebooks/mm_kaggle_runner_slim.ipynb`** (Kaggle; ~25 KB, repo attached as a Dataset) or **`mm_colab_runner.ipynb`** (Colab; repo embedded), attach your secrets (`docs/SECRETS.md`), Internet on, then Save & Run All. It: reads Kaggle Secrets -> **creates/pushes the full repo incl. `.github/workflows` to GitHub and copies your secrets into GitHub Actions secrets** -> trains the bundle -> runs live-paper and/or historical sessions with **Discord notifications** (orders, fills, PnL heartbeats, end-of-window summary + plots) -> **pushes every run to the `runs` branch**. After that GitHub Actions also runs on its own schedule. Regenerate the notebook after editing the repo: `python scripts/make_runners.py`.

## Setup (GitHub-only path)
1. Push this repo to GitHub (public repos get unlimited Actions minutes; **private repos get 2,000 free min/month ≈ 35 hour-long runs** — lower the cron frequency).
2. Settings → Secrets and variables → Actions → add `ALPACA_API_KEY`, `ALPACA_SECRET_KEY` (**paper** keys). Nothing else is required; never commit keys.
3. Settings → Actions → General → Workflow permissions → *Read and write* (the workflows push to the `runs` and `data` branches).
4. Run **collect-lob** once manually, then let it accumulate; run **historical** manually to see the first reports.
5. Scheduled workflows on public repos are disabled after 60 days without repo activity; cron can start 5–30 min late (UTC only).

## Local use
```bash
pip install -r requirements.txt -r requirements-dev.txt
MM_NET=0 pytest -q tests
python scripts/train_bundle.py --out bundle.json          # real sessions if >=4 else synthetic (flagged trained_on_real_data=false)
python scripts/run_scenarios.py --scenarios flash_crash,spoof_layering --variants gated,micro,bh --out runs/demo
python scripts/run_session.py --mode replay --venue coinbase --variant gated --out runs/replay_demo
python scripts/gate_study.py --out runs/gate_study            # slow: use --fast to smoke-test
ALPACA_API_KEY=... ALPACA_SECRET_KEY=... python scripts/run_session.py --mode live --universe crypto --minutes 30
```

## Research modules (new)
`mmlab/theory.py` (closed forms: gate-gain decomposition, break-even IC, data-length/MDE) · `mmlab/rl_fqi.py` (fixed RL leg: linear fitted-Q, deployed only if its cross-validated lower bound is positive) · `mmlab/meta.py` (cost-aware blocked-Hedge / fixed-share / lazy-leader controller over ridge/GBM/deep/RL/gate-masked experts + cash) · `mmlab/robust_suite.py` (thousands of randomised synthetic markets with 7 shock types, alpha decay, nulls) · `mmlab/leadlag.py` (Hayashi-Yoshida lead-lag from exchange-timestamped trades) · `mmlab/data_historical.py` (Binance Vision: 1-second klines, aggTrades, futures bookTicker). Scripts: `robust_suite.py`, `capacity_study.py`, `leadlag_real.py`, `theory_report.py`, `fetch_historical.py`; workflow `research.yml`. Theory: `docs/THEORY.md`; results: `docs/FINDINGS.md`, `docs/results/`; paper plan: `docs/PAPER_OUTLINE.md`.

## Honest status
* Tested here: unit/integration tests (parsers incl. Coinbase maker-side convention, feature causality, replay accounting, all scenarios, end-to-end session + plots, diversification + report), the replay/scenario/gate-study scripts on real recorded sessions. **Not tested here:** the GitHub workflows themselves (YAML parses; never executed), Alpaca live trading, Alpaca equities quotes outside market hours.
* A bundle trained on synthetic data (`trained_on_real_data=false`) only exercises the machinery. `deploy_ok=true` is a *validation-block* flag, not evidence.
* "Live" here means real-time data with Alpaca **paper** (simulated) fills: orders are matched at the NBBO, with no market impact, queue position or latency slippage, and free paper accounts only get IEX quotes. The live-account crypto fee tier is 25 bps taker; Alpaca's paper docs do not say whether that fee is simulated, so the edge filter assumes it by default (`crypto_fee_bps`, set 0 to test) and often places no crypto orders. `no_edge_filter=true` forces activity for a plumbing run.
* Scenario correlations are built-in (shared factor, loading ↑ under stress): the diversification collapse in `examples/shock_run_flash_crash` is a *property of the simulator*, there to show the tooling, not a market finding.
* See `docs/FINDINGS.md` for what the experiments show so far, and `docs/ROADMAP.md` for what would make this publishable.
