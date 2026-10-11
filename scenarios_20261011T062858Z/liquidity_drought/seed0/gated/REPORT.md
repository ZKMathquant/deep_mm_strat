# liquidity_drought [gated] seed0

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
  "scenario": "liquidity_drought",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       1.3682 |   0.4059 |           2.6048 |        3.8703 |         0.5732 |         0 |   0.6015 |           0.4861 |             0 |          0.0369 |             2.9662 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3284 |   0.4559 |           2.4247 |        3.4861 |         0.2771 |         0 |  -0.2447 |           0.5479 |             0 |          0.054  |             2.9461 |         nan |            0 |         nan |
| shock         | 60-80     |       2.3357 |   0.4072 |           3.1323 |        5.055  |         0.7307 |         0 |   1.1127 |           0.5159 |             0 |          0.0102 |             2.9772 |         nan |            0 |         nan |
| outside_shock | 0-120     |       0.3221 |   0.4702 |           2.0489 |        2.8626 |         0.335  |         0 |  -0.0498 |           0.4283 |             0 |          0.0775 |             2.9412 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.3903 |   0.4363 |           2.3184 |        3.2589 |         0.4433 |           0.3859 |             0 |
| ETH/USD  |       0.639  |   0.4728 |           2.0625 |        2.9538 |         0.3774 |           0.3968 |             0 |
| SPY      |       1.0167 |   0.4462 |           2.4332 |        3.5418 |         0.4025 |           0.4818 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
