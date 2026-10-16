# replay_kraken [bh]

```json
{
  "variant": "bh",
  "symbols": [
    "ETH/USD",
    "BTC/USD"
  ],
  "cycles": 721,
  "n_orders": 2,
  "equity_start": 100000.0,
  "equity_end": 100001.3285267517,
  "ret_bps": 0.13285267516982557,
  "max_dd_bps": 0.6936418674784364,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "mode": "replay",
  "scenario": null,
  "bundle_trained_on_real": true,
  "bundle_deploy_ok": false
}
```

## Microstructure and diversification by window segment

| segment   | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:----------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3       | 0-20      |       0.0245 |   0.6605 |           0.0881 |       -1.7605 |         0.01   |         0 |   0.0258 |           0.3151 |        0.7395 |          0.2264 |             1.9293 |           2 |         0.04 |      1.2772 |
| 2/3       | 20-40     |       0.0247 |   0.6078 |           0.1201 |       -1.8982 |         0.1008 |         0 |   0.3149 |           0.0768 |        1      |          0.4976 |             1.721  |           2 |         0.04 |      1.1461 |
| 3/3       | 40-60     |       0.0245 |   0.6628 |           0.1126 |       -1.1664 |         0.0942 |         0 |  -0.0258 |           0.0667 |        1      |          0.6565 |             1.5247 |           2 |         0.04 |      1.1045 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0118 |   0.5752 |           0.1141 |       -1.8479 |         0.0428 |           0.1096 |             1 |
| ETH/USD  |       0.0374 |   0.7284 |           0.1113 |       -1.3415 |         0.1009 |           0.0502 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |    cash |   net_qty |   last_mid |     pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|--------:|----------:|-----------:|--------:|----------------------:|
| BTC/USD  |       2 |           4000.26 | 0.4    | -0.1408 |         0 |   84870.1  | -0.1408 |               -0.3519 |
| ETH/USD  |       2 |           4001.87 | 0.4002 |  1.4693 |         0 |    2687.74 |  1.4693 |                3.6715 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |       px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|---------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | ETH/USD  | buy    | 0.74482 |    2000    |  2685.23 | 0.2     | filled   |      66 |        0.01862 |
|     65 | replay-2        | BTC/USD  | buy    | 0.02357 |    2000    | 84859    | 0.2     | filled   |      66 |        0.00589 |
|    721 | flatten-ETH/USD | ETH/USD  | sell   | 0.74482 |    2001.87 |  2687.74 | 0.20019 | filled   |     722 |      nan       |
|    721 | flatten-BTC/USD | BTC/USD  | sell   | 0.02357 |    2000.26 | 84870    | 0.20003 | filled   |     722 |      nan       |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
