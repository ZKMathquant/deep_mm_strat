# news_jump [bh] seed0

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
  "equity_end": 100089.54789625645,
  "ret_bps": 8.954789625645887,
  "max_dd_bps": 7.313490557494515,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "news_jump",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |       0.06   |      1.4734 |
| 2/3           | 40-80     |       0.5035 |   0.4059 |           2.6732 |        3.8703 |         0.4701 |         0 |   0.0334 |           0.6319 |        1      |          0.1794 |             2.7576 |           3 |       0.06   |      1.4967 |
| 3/3           | 80-120    |       0.3226 |   0.4559 |           2.0894 |        2.9878 |         0.3486 |         0 |   0.035  |           0.3611 |        1      |          0.0553 |             2.9464 |           3 |       0.0599 |      1.5772 |
| shock         | 60-70     |       0.9027 |   0.4416 |           4.3919 |        5.3642 |         0.7869 |         0 |   0.1071 |           0.8402 |        1      |          0.5961 |             2.1457 |           3 |       0.0599 |      1.1728 |
| outside_shock | 0-120     |       0.32   |   0.4613 |           1.9338 |        2.8519 |         0.3544 |         0 |   0.0434 |           0.3915 |        0.9529 |          0.0697 |             2.9446 |           3 |       0.06   |      1.5543 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.2091 |   0.4363 |           2.2206 |        3.0622 |         0.4239 |           0.3321 |             1 |
| ETH/USD  |       0.4089 |   0.4728 |           1.9879 |        2.8339 |         0.39   |           0.4179 |             1 |
| SPY      |       0.5171 |   0.4462 |           2.3263 |        3.3368 |         0.3763 |           0.4717 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3955.9  | 0.3956 | -44.4973 |         0 |  58161     | -44.4973 |              -112.483 |
| ETH/USD  |       2 |           4081.85 | 0.4082 |  81.4465 |        -0 |   2614.56  |  81.4465 |               199.533 |
| SPY      |       2 |           4053    | 0.4053 |  52.5986 |         0 |    506.579 |  52.5986 |               129.777 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1955.9  | 58160.2   | 0.19559 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    2081.85 |  2614.49  | 0.20819 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    2053    |   506.574 | 0.2053  | filled   |    1441 |      nan       |

