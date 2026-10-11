# trend_burst [bh] seed0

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
  "equity_end": 100093.36063307877,
  "ret_bps": 9.336063307876508,
  "max_dd_bps": 5.856185820019164,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "trend_burst",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |       0.06   |      1.4734 |
| 2/3           | 40-80     |       0.3906 |   0.4081 |           2.2377 |        3.0149 |         0.4023 |         0 |   0.0215 |           0.4181 |        1      |          0.045  |             2.9694 |           3 |       0.06   |      1.6096 |
| 3/3           | 80-120    |       0.3229 |   0.4422 |           2.0719 |        2.9678 |         0.3669 |         0 |   0.0495 |           0.3611 |        1      |          0.0559 |             2.9462 |           3 |       0.0599 |      1.5766 |
| shock         | 60-90     |       0.38   |   0.3985 |           2.2784 |        3.1234 |         0.3566 |         0 |  -0.0013 |           0.3426 |        1      |          0.0286 |             2.9834 |           3 |       0.06   |      1.6408 |
| outside_shock | 0-120     |       0.3152 |   0.475  |           1.8923 |        2.6419 |         0.3802 |         0 |   0.0667 |           0.363  |        0.9424 |          0.084  |             2.936  |           3 |       0.06   |      1.5303 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1864 |   0.4356 |           2.0625 |        2.7649 |         0.3986 |           0.2703 |             1 |
| ETH/USD  |       0.3646 |   0.4501 |           1.825  |        2.5158 |         0.382  |           0.3408 |             1 |
| SPY      |       0.4663 |   0.4575 |           2.1732 |        3.0362 |         0.3577 |           0.3866 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3966.97 | 0.3967 | -33.4265 |         0 |  58490.2   | -33.4265 |              -84.2619 |
| ETH/USD  |       2 |           4075.07 | 0.4075 |  74.663  |         0 |   2606.04  |  74.663  |              183.219  |
| SPY      |       2 |           4052.53 | 0.4053 |  52.1241 |         0 |    506.462 |  52.1241 |              128.621  |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1966.97 | 58489.4   | 0.1967  | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    2075.07 |  2605.97  | 0.20751 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    2052.53 |   506.457 | 0.20525 | filled   |    1441 |      nan       |

