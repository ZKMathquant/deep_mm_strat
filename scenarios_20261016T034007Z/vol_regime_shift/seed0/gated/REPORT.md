# vol_regime_shift [gated] seed0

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
  "scenario": "vol_regime_shift",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.5868 |   0.4059 |           3.4725 |        4.1276 |         0.6263 |         0 |   0.0334 |           0.5347 |             0 |          0.0339 |             2.964  |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.6623 |   0.4559 |           4.6194 |        5.7159 |         0.3877 |         0 |   0.035  |           0.3611 |             0 |          0.0277 |             2.9547 |         nan |            0 |         nan |
| shock         | 60-120    |       0.7015 |   0.4396 |           4.7    |        5.6663 |         0.5378 |         0 |   0.017  |           0.4452 |             0 |          0.0198 |             2.9608 |         nan |            0 |         nan |
| outside_shock | 0-60      |       0.3179 |   0.4798 |           1.7942 |        2.4092 |         0.3738 |         0 |   0.0806 |           0.3482 |             0 |          0.0964 |             2.9372 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.3176 |   0.4363 |           3.4246 |        4.1189 |         0.501  |           0.3176 |             0 |
| ETH/USD  |       0.562  |   0.4728 |           3.0947 |        3.8342 |         0.4402 |           0.3823 |             0 |
| SPY      |       0.6983 |   0.4462 |           3.4996 |        4.4042 |         0.4534 |           0.4201 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
