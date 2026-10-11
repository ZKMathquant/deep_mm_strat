# Findings (preliminary; read the caveats)

Evidence base: Kaggle full runs (mm3, mm4), 12 one-hour real L2 sessions (Coinbase/Kraken/Binance BTC, ETH), and demo-scale runs of the new modules (`docs/results/`). Synthetic results are from my own generators; training and test markets come from the same generator families.

## Corrections to earlier statements
* **Lead-lag:** my earlier claim that Binance leads Coinbase/Kraken "at the 5-second horizon" (lag-1 correlation ~0.4) was **wrong**: it was a polling/sampling artifact. With exchange-timestamped trades and the Hayashi-Yoshida estimator the lead is **sub-second**: Binance -> Coinbase ~0.10 s (BTC) / 0.18 s (ETH); Binance -> Kraken 0.18-0.28 s; Coinbase -> Kraken 0.13-0.48 s (peak HY correlation 0.52-0.70 vs 0.21-0.49 at lag 0; bootstrap share of positive lags 0.91-1.0). This is below our 5-s grid and REST latency, so **it is not exploitable by this stack**. Exchange clock offsets were not measured for these sessions (the collector now stores clock probes).
* **Real-LOB experiments** were skipped in mm3 (threshold bug) and evaluated in mm4: no tradable edge (gross ~0), no gate/stat-mech benefit; RL collapsed to buy-and-hold.

## What the new modules show (all demo-scale; n=160 synthetic markets: 30 train / 130 held-out; one seed)
| contrast (mean over 130 held-out markets, bps/step) | mean diff [95% CI] | worst-decile diff [95% CI] |
|---|---|---|
| FQI-RL vs threshold rule (ridge+stat-mech) | +0.093 [+0.065, +0.122] | +0.145 [+0.074, +0.211] |
| deep seq (CNN-LSTM) vs ridge, ungated | +0.065 [+0.035, +0.092] | +0.024 [-0.075, +0.124] |
| stat-mech GATE vs no gate, deep seq | **-0.094** [-0.159, -0.034] | **+0.264** [+0.182, +0.355] |
| stat-mech GATE vs no gate, ridge | -0.045 [-0.106, +0.009] | +0.288 [+0.222, +0.349] |
| META-Hedge (all experts) vs static validated pick | -0.003 [-0.031, +0.025] | **+0.195** [+0.110, +0.291] |
| META-Hedge (gated pool) vs static validated pick | -0.101 [-0.168, -0.040] | +0.300 [+0.218, +0.394] |

Reading: (1) the fixed RL leg now works in synthetic markets (best single expert in 32/130 markets); (2) **the stat-mech gate does not raise average profit - it lowers it - but it cuts the worst-decile loss by ~5x (e.g. deep seq -0.321 -> -0.057 bps/step): a tail-risk controller, not an alpha source** (consistent with Theorem 1: its mean effect is selection minus lost trading, its tail effect is avoided cost in turbulent states); (3) the meta-controller matches the validated pick's mean while improving the worst decile (+0.195 bps/step); the lazy-leader variant has the best mean (0.136 vs 0.113) but the difference is not significant; (4) on null markets every expert loses (mean -0.03 to -0.14) - the fraction of null markets where the RL expert shows positive PnL is 39%, i.e. false positives are common without certification, which is why deployment requires a positive cross-validated lower bound.

## Theory-to-data (docs/results/theory)
Measured BTC 60-s volatility 1.5-1.8 bps, spreads 0.001-0.012 bps. Zero fees: IC 0.05 certifiable in ~2-3 days, IC 0.02 in 14-26 days of 5-s data (we have ~12 hours). Fees >= 1 bp/side: round trip > 1 sigma of the 60-s move, no IC <= 0.2 profitable at any threshold <= 3.5 sigma.

## Capacity study (exploratory, 2 seeds x 3 test markets)
Gross gate gain at 20k training steps: ridge 0.000, GBM -0.020, deep seq -0.061 bps/step; net gate gain remains +0.05 to +0.08 (cost avoidance). Consistent with Proposition 4 but too noisy to claim.

## Not done yet
Calibration of Lemma-1 predictions against realised gross PnL; thousands-scale suite (script supports `--n 3000`); meta-controller and RL on real sessions; execution of the Binance Vision downloaders against the real servers (only mock-zip tested); live Alpaca paper results; peer check of the proofs.
