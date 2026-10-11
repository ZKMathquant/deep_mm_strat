# null_control [bh] seed0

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
  "equity_end": 99964.43230142388,
  "ret_bps": -3.5567698576122186,
  "max_dd_bps": 7.989680950265028,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "null_control",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2791 |   0.5174 |           1.4957 |        2.0416 |         0.3959 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1133 |             2.9285 |           3 |         0.06 |      1.474  |
| 2/3           | 40-80     |       0.3957 |   0.4059 |           2.2199 |        2.9926 |         0.4133 |         0 |   0.0334 |           0.4181 |        1      |          0.0482 |             2.9676 |           3 |         0.06 |      1.6061 |
| 3/3           | 80-120    |       0.3299 |   0.4559 |           2.0481 |        2.9482 |         0.365  |         0 |   0.035  |           0.3611 |        1      |          0.0586 |             2.946  |           3 |         0.06 |      1.571  |
| shock         | 60-60     |       0.4862 |   0.2479 |           2.5928 |        3.0688 |         0.4924 |         0 |   0.2952 |           0.6667 |        1      |        nan      |           nan      |         nan |       nan    |    nan      |
| outside_shock | 0-120     |       0.3349 |   0.4598 |           1.924  |        2.687  |         0.3913 |         0 |   0.0486 |           0.3577 |        0.9569 |          0.0698 |             2.9491 |           3 |         0.06 |      1.5573 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1829 |   0.4363 |           2.0333 |        2.7051 |         0.4124 |           0.2703 |             1 |
| ETH/USD  |       0.3837 |   0.4728 |           1.7501 |        2.4179 |         0.3929 |           0.3408 |             1 |
| SPY      |       0.4619 |   0.4462 |           2.1208 |        2.9575 |         0.3805 |           0.3866 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3969.22 | 0.3969 | -31.1773 |         0 |  59276.4   | -31.1773 |              -78.5476 |
| ETH/USD  |       2 |           3977.54 | 0.3978 | -22.8547 |         0 |   2474.29  | -22.8547 |              -57.4593 |
| SPY      |       2 |           4018.87 | 0.4019 |  18.4643 |         0 |    505.118 |  18.4643 |               45.944  |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03322 |    2000    | 60202.2   | 0.2     | filled   |      66 |        1.28935 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79926 |    2000    |  2502.31  | 0.2     | filled   |      66 |       -2.8332  |
|     65 | replay-3        | SPY      | buy    | 3.99686 |    2000    |   500.393 | 0.2     | filled   |      66 |        1.31843 |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03322 |    1969.22 | 59275.7   | 0.19692 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79926 |    1977.54 |  2474.21  | 0.19775 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 3.99686 |    2018.87 |   505.113 | 0.20189 | filled   |    1441 |      nan       |

