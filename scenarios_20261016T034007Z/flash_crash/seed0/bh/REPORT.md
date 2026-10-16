# flash_crash [bh] seed0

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
  "equity_end": 99909.709574345,
  "ret_bps": -9.029042565499301,
  "max_dd_bps": 28.442289377337143,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "flash_crash",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.8703 |          0.1181 |             2.9252 |           3 |       0.06   |      1.4734 |
| 2/3           | 40-80     |       0.9396 |   0.4036 |           2.3676 |        3.3602 |         0.4319 |         0 |   0.1039 |           0.7056 |        1      |          0.2247 |             2.7264 |           3 |       0.06   |      1.4467 |
| 3/3           | 80-120    |       0.3326 |   0.4559 |           2.1059 |        3.0025 |         0.3508 |         0 |   0.0245 |           0.3625 |        1      |          0.0584 |             2.9439 |           3 |       0.06   |      1.5746 |
| shock         | 60-72     |       2.2499 |   0.4329 |           2.8179 |        4.1854 |         0.5827 |         0 |   0.529  |           0.9632 |        1      |          0.5669 |             2.2084 |           3 |       0.0601 |      1.1918 |
| outside_shock | 0-120     |       0.3237 |   0.4618 |           1.9576 |        2.749  |         0.3559 |         0 |   0.0172 |           0.3973 |        0.952  |          0.0823 |             2.9395 |           3 |       0.06   |      1.5382 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.3082 |   0.4335 |           2.1031 |        2.8802 |         0.41   |           0.3699 |             1 |
| ETH/USD  |       0.5386 |   0.4865 |           1.9236 |        2.6765 |         0.3798 |           0.4266 |             1 |
| SPY      |       0.7553 |   0.4328 |           2.2054 |        3.1579 |         0.3628 |           0.5036 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |       2 |           3907.88 | 0.3908 | -92.5153 |         0 |  56733     | -92.5153 |             -236.741  |
| ETH/USD  |       2 |           4012.54 | 0.4013 |  12.1357 |         0 |   2527.51  |  12.1357 |               30.2443 |
| SPY      |       2 |           3990.49 | 0.399  |  -9.9108 |         0 |    491.154 |  -9.9108 |              -24.836  |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |        px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|----------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.03363 |    2000    | 59471.6   | 0.2     | filled   |      66 |       -0.16345 |
|     65 | replay-2        | ETH/USD  | buy    | 0.79628 |    2000    |  2511.69  | 0.2     | filled   |      66 |       -2.12682 |
|     65 | replay-3        | SPY      | buy    | 4.05272 |    2000    |   493.496 | 0.2     | filled   |      66 |       -0.8904  |
|   1440 | flatten-BTC/USD | BTC/USD  | sell   | 0.03363 |    1907.88 | 56732.2   | 0.19079 | filled   |    1441 |      nan       |
|   1440 | flatten-ETH/USD | ETH/USD  | sell   | 0.79628 |    2012.54 |  2527.43  | 0.20125 | filled   |    1441 |      nan       |
|   1440 | flatten-SPY     | SPY      | sell   | 4.05272 |    1990.49 |   491.149 | 0.19905 | filled   |    1441 |      nan       |

