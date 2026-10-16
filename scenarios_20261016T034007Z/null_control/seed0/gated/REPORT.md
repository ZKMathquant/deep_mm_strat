# null_control [gated] seed0

```json
{
  "variant": "gated",
  "symbols": [
    "BTC/USD",
    "ETH/USD",
    "SPY"
  ],
  "cycles": 1440,
  "n_orders": 0,
  "equity_start": 100000.0,
  "equity_end": 100000.0,
  "ret_bps": 0.0,
  "max_dd_bps": 0.0,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "null_control",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2791 |   0.5174 |           1.4957 |        2.0416 |         0.3959 |         0 |   0.078  |           0.2943 |             0 |          0.1133 |             2.9285 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.3957 |   0.4059 |           2.2199 |        2.9926 |         0.4133 |         0 |   0.0334 |           0.4181 |             0 |          0.0482 |             2.9676 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3299 |   0.4559 |           2.0481 |        2.9482 |         0.365  |         0 |   0.035  |           0.3611 |             0 |          0.0586 |             2.946  |         nan |            0 |         nan |
| shock         | 60-60     |       0.4862 |   0.2479 |           2.5928 |        3.0688 |         0.4924 |         0 |   0.2952 |           0.6667 |             0 |        nan      |           nan      |         nan |          nan |         nan |
| outside_shock | 0-120     |       0.3349 |   0.4598 |           1.924  |        2.687  |         0.3913 |         0 |   0.0486 |           0.3577 |             0 |          0.0698 |             2.9491 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1829 |   0.4363 |           2.0333 |        2.7051 |         0.4124 |           0.2703 |             0 |
| ETH/USD  |       0.3837 |   0.4728 |           1.7501 |        2.4179 |         0.3929 |           0.3408 |             0 |
| SPY      |       0.4619 |   0.4462 |           2.1208 |        2.9575 |         0.3805 |           0.3866 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
