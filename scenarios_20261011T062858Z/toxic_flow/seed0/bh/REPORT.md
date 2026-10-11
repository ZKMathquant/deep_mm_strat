# toxic_flow [bh] seed0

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
  "equity_end": 99972.52429402196,
  "ret_bps": -2.747570597804172,
  "max_dd_bps": 9.236256186019455,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "toxic_flow",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |         0.06 |      1.4734 |
| 2/3           | 40-80     |       0.3907 |   0.4059 |           2.2996 |        3.0375 |         0.4072 |         0 |   0.0334 |           0.4181 |        1      |          0.043  |             2.9725 |           3 |         0.06 |      1.6144 |
| 3/3           | 80-120    |       0.3293 |   0.4559 |           2.0969 |        3.0178 |         0.3446 |         0 |   0.035  |           0.3611 |        1      |          0.0541 |             2.9471 |           3 |         0.06 |      1.5822 |
| shock         | 60-80     |       0.3889 |   0.4072 |           2.5243 |        3.3964 |         0.4002 |         0 |  -0.0186 |           0.3804 |        1      |          0.0222 |             2.9897 |           3 |         0.06 |      1.673  |
| outside_shock | 0-120     |       0.3225 |   0.4702 |           1.9165 |        2.6655 |         0.3621 |         0 |   0.0623 |           0.3534 |        0.9482 |          0.0776 |             2.9416 |           3 |         0.06 |      1.5401 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1884 |   0.4363 |           2.0761 |        2.7658 |         0.3951 |           0.2703 |             1 |
| ETH/USD  |       0.3703 |   0.4728 |           1.8839 |        2.5721 |         0.3681 |           0.3408 |             1 |
| SPY      |       0.4655 |   0.4462 |           2.1915 |        3.055  |         0.357  |           0.3866 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3923.33 | 0.3923 | -77.0632 |         0 |  57192.5   | -77.0632 |             -196.423  |
| ETH/USD  |       2 |           3998.33 | 0.3998 |  -2.0678 |         0 |   2509.67  |  -2.0678 |               -5.1716 |
| SPY      |       2 |           4052.06 | 0.4052 |  51.6552 |         0 |    506.346 |  51.6552 |              127.479  |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1923.33 | 57191.7   | 0.19233 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    1998.33 |  2509.59  | 0.19983 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    2052.06 |   506.342 | 0.20521 | filled   |    1441 |      nan       |

