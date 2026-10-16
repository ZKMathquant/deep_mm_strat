# alpha_decay [bh] seed0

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
  "equity_end": 100031.09570561866,
  "ret_bps": 3.10957056186556,
  "max_dd_bps": 5.927714956602722,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "alpha_decay",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |         0.06 |      1.4734 |
| 2/3           | 40-80     |       0.3916 |   0.4059 |           2.2253 |        3.0119 |         0.4    |         0 |   0.0334 |           0.4181 |        1      |          0.0452 |             2.97   |           3 |         0.06 |      1.6093 |
| 3/3           | 80-120    |       0.3269 |   0.4559 |           2.049  |        2.9495 |         0.3659 |         0 |   0.035  |           0.3611 |        1      |          0.058  |             2.9465 |           3 |         0.06 |      1.5714 |
| shock         | 60-60     |       0.481  |   0.2479 |           2.5921 |        3.0747 |         0.4806 |         0 |   0.2952 |           0.6667 |        1      |        nan      |           nan      |         nan |       nan    |    nan      |
| outside_shock | 0-120     |       0.333  |   0.4598 |           1.9775 |        2.7602 |         0.3731 |         0 |   0.0486 |           0.3577 |        0.9569 |          0.0697 |             2.9492 |           3 |         0.06 |      1.5584 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1879 |   0.4363 |           2.0635 |        2.7621 |         0.4    |           0.2703 |             1 |
| ETH/USD  |       0.3654 |   0.4728 |           1.8197 |        2.5115 |         0.3833 |           0.3408 |             1 |
| SPY      |       0.4693 |   0.4462 |           2.1405 |        3.0211 |         0.3516 |           0.3866 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3936.18 | 0.3936 | -64.2164 |         0 |  57574.5   | -64.2164 |             -163.144  |
| ETH/USD  |       2 |           4076.87 | 0.4077 |  76.4607 |         0 |   2608.3   |  76.4607 |              187.548  |
| SPY      |       2 |           4019.25 | 0.4019 |  18.8515 |         0 |    498.252 |  18.8515 |               46.9029 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1936.18 | 57573.8   | 0.19362 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    2076.87 |  2608.22  | 0.20769 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    2019.25 |   498.246 | 0.20193 | filled   |    1441 |      nan       |

