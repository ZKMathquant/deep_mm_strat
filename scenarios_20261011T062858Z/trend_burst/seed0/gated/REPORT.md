# trend_burst [gated] seed0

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
  "scenario": "trend_burst",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.3906 |   0.4081 |           2.2377 |        3.0149 |         0.4023 |         0 |   0.0215 |           0.4181 |             0 |          0.045  |             2.9694 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3229 |   0.4422 |           2.0719 |        2.9678 |         0.3669 |         0 |   0.0495 |           0.3611 |             0 |          0.0559 |             2.9462 |         nan |            0 |         nan |
| shock         | 60-90     |       0.38   |   0.3985 |           2.2784 |        3.1234 |         0.3566 |         0 |  -0.0013 |           0.3426 |             0 |          0.0286 |             2.9834 |         nan |            0 |         nan |
| outside_shock | 0-120     |       0.3152 |   0.475  |           1.8923 |        2.6419 |         0.3802 |         0 |   0.0667 |           0.363  |             0 |          0.084  |             2.936  |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1864 |   0.4356 |           2.0625 |        2.7649 |         0.3986 |           0.2703 |             0 |
| ETH/USD  |       0.3646 |   0.4501 |           1.825  |        2.5158 |         0.382  |           0.3408 |             0 |
| SPY      |       0.4663 |   0.4575 |           2.1732 |        3.0362 |         0.3577 |           0.3866 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
