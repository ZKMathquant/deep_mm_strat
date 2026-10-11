# liquidity_drought [bh] seed0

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
  "equity_end": 99982.89509208949,
  "ret_bps": -1.7104907910514555,
  "max_dd_bps": 8.839224069144985,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "liquidity_drought",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |         0.06 |      1.4734 |
| 2/3           | 40-80     |       1.3682 |   0.4059 |           2.6048 |        3.8703 |         0.5732 |         0 |   0.6015 |           0.4861 |        1      |          0.0369 |             2.9662 |           3 |         0.06 |      1.623  |
| 3/3           | 80-120    |       0.3284 |   0.4559 |           2.4247 |        3.4861 |         0.2771 |         0 |  -0.2447 |           0.5479 |        1      |          0.054  |             2.9461 |           3 |         0.06 |      1.5751 |
| shock         | 60-80     |       2.3357 |   0.4072 |           3.1323 |        5.055  |         0.7307 |         0 |   1.1127 |           0.5159 |        1      |          0.0102 |             2.9772 |           3 |         0.06 |      1.6902 |
| outside_shock | 0-120     |       0.3221 |   0.4702 |           2.0489 |        2.8626 |         0.335  |         0 |  -0.0498 |           0.4283 |        0.9482 |          0.0775 |             2.9412 |           3 |         0.06 |      1.5369 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.3903 |   0.4363 |           2.3184 |        3.2589 |         0.4433 |           0.3859 |             1 |
| ETH/USD  |       0.639  |   0.4728 |           2.0625 |        2.9538 |         0.3774 |           0.3968 |             1 |
| SPY      |       1.0167 |   0.4462 |           2.4332 |        3.5418 |         0.4025 |           0.4818 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3923.58 | 0.3924 | -76.8135 |         0 |   57199.9  | -76.8135 |             -195.774  |
| ETH/USD  |       2 |           4045.89 | 0.4046 |  45.4832 |         0 |    2569.39 |  45.4832 |              112.418  |
| SPY      |       2 |           4014.63 | 0.4015 |  14.2253 |         0 |     497.11 |  14.2253 |               35.4338 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1923.58 | 57199.2   | 0.19236 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    2045.89 |  2569.32  | 0.20459 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    2014.63 |   497.105 | 0.20146 | filled   |    1441 |      nan       |

