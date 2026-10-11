# spoof_layering [bh] seed0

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
  "equity_end": 99984.64878994809,
  "ret_bps": -1.5351210051917086,
  "max_dd_bps": 7.999431787867797,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "spoof_layering",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |         0.06 |      1.4734 |
| 2/3           | 40-80     |       0.3917 |   0.4343 |           2.2568 |        3.0117 |         0.4001 |         0 |   0.0705 |           0.4181 |        1      |          0.0447 |             2.9696 |           3 |         0.06 |      1.61   |
| 3/3           | 80-120    |       0.3285 |   0.5039 |           2.0505 |        2.972  |         0.3606 |         0 |   0.19   |           0.3611 |        1      |          0.0553 |             2.9464 |           3 |         0.06 |      1.5772 |
| shock         | 60-120    |       0.3493 |   0.4905 |           2.1804 |        3.0967 |         0.3691 |         0 |   0.1449 |           0.3675 |        1      |          0.0454 |             2.9589 |           3 |         0.06 |      1.6062 |
| outside_shock | 0-60      |       0.3179 |   0.4798 |           1.7942 |        2.4092 |         0.3738 |         0 |   0.0806 |           0.3482 |        0.9135 |          0.0964 |             2.9372 |           3 |         0.06 |      1.5063 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1881 |   0.4696 |           2.038  |        2.7626 |         0.3986 |           0.2703 |             1 |
| ETH/USD  |       0.3672 |   0.4935 |           1.8552 |        2.5216 |         0.3758 |           0.3408 |             1 |
| SPY      |       0.469  |   0.4721 |           2.165  |        3.0338 |         0.3552 |           0.3866 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3931.88 | 0.3932 | -68.5121 |         0 |  57446.8   | -68.5121 |             -174.248  |
| ETH/USD  |       2 |           4038.05 | 0.4038 |  37.6485 |         0 |   2559.55  |  37.6485 |               93.2343 |
| SPY      |       2 |           4015.91 | 0.4016 |  15.5124 |         0 |    497.428 |  15.5124 |               38.6274 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1931.88 | 57446     | 0.19319 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    2038.05 |  2559.48  | 0.20381 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    2015.91 |   497.422 | 0.20159 | filled   |    1441 |      nan       |

