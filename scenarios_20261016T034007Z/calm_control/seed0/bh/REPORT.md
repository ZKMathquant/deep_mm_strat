# calm_control [bh] seed0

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
  "scenario": "calm_control",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |         0.06 |      1.4734 |
| 2/3           | 40-80     |       0.3917 |   0.4059 |           2.2265 |        3.0117 |         0.4001 |         0 |   0.0334 |           0.4181 |        1      |          0.0447 |             2.9696 |           3 |         0.06 |      1.61   |
| 3/3           | 80-120    |       0.3285 |   0.4559 |           2.0894 |        2.972  |         0.3606 |         0 |   0.035  |           0.3611 |        1      |          0.0553 |             2.9464 |           3 |         0.06 |      1.5772 |
| shock         | 60-60     |       0.481  |   0.2479 |           2.5921 |        3.0747 |         0.4806 |         0 |   0.2952 |           0.6667 |        1      |        nan      |           nan      |         nan |       nan    |    nan      |
| outside_shock | 0-120     |       0.3336 |   0.4598 |           1.9915 |        2.7679 |         0.3714 |         0 |   0.0486 |           0.3577 |        0.9569 |          0.0686 |             2.9491 |           3 |         0.06 |      1.5608 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1881 |   0.4363 |           2.0637 |        2.7626 |         0.3986 |           0.2703 |             1 |
| ETH/USD  |       0.3672 |   0.4728 |           1.8329 |        2.5216 |         0.3758 |           0.3408 |             1 |
| SPY      |       0.469  |   0.4462 |           2.1706 |        3.0338 |         0.3552 |           0.3866 |             1 |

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

