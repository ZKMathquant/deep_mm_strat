# vol_regime_shift [bh] seed0

```json
{
  "variant": "bh",
  "symbols": [
    "BTC/USD",
    "ETH/USD",
    "SPY"
  ],
  "cycles": 1440,
  "n_orders": 3,
  "equity_start": 100000.0,
  "equity_end": 99893.85997213745,
  "ret_bps": -10.614002786255572,
  "max_dd_bps": 17.17494693307817,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "vol_regime_shift",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |         0.06 |      1.4734 |
| 2/3           | 40-80     |       0.5868 |   0.4059 |           3.4725 |        4.1276 |         0.6263 |         0 |   0.0334 |           0.5347 |        1      |          0.0339 |             2.964  |           3 |         0.06 |      1.6276 |
| 3/3           | 80-120    |       0.6623 |   0.4559 |           4.6194 |        5.7159 |         0.3877 |         0 |   0.035  |           0.3611 |        1      |          0.0277 |             2.9547 |           3 |         0.06 |      1.6025 |
| shock         | 60-120    |       0.7015 |   0.4396 |           4.7    |        5.6663 |         0.5378 |         0 |   0.017  |           0.4452 |        1      |          0.0198 |             2.9608 |           3 |         0.06 |      1.6348 |
| outside_shock | 0-60      |       0.3179 |   0.4798 |           1.7942 |        2.4092 |         0.3738 |         0 |   0.0806 |           0.3482 |        0.9135 |          0.0964 |             2.9372 |           3 |         0.06 |      1.5063 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.3176 |   0.4363 |           3.4246 |        4.1189 |         0.501  |           0.3176 |             1 |
| ETH/USD  |       0.562  |   0.4728 |           3.0947 |        3.8342 |         0.4402 |           0.3823 |             1 |
| SPY      |       0.6983 |   0.4462 |           3.4996 |        4.4042 |         0.4534 |           0.4201 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |      cash |   net_qty |   last_mid |       pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|----------:|----------:|-----------:|----------:|----------------------:|
| BTC/USD  |       2 |           3897.62 | 0.3898 | -102.773  |         0 |  56428.6   | -102.773  |             -263.683  |
| ETH/USD  |       2 |           3960.52 | 0.3961 |  -39.8789 |         0 |   2462.25  |  -39.8789 |             -100.691  |
| SPY      |       2 |           4036.92 | 0.4037 |   36.5124 |         0 |    502.615 |   36.5124 |               90.4462 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1897.62 | 56427.1   | 0.18976 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    1960.52 |  2462.1   | 0.19605 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    2036.92 |   502.605 | 0.20369 | filled   |    1441 |      nan       |

