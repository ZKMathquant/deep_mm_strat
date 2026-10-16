# spoof_layering [gated] seed0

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
  "scenario": "spoof_layering",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.3917 |   0.4343 |           2.2568 |        3.0117 |         0.4001 |         0 |   0.0705 |           0.4181 |             0 |          0.0447 |             2.9696 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3285 |   0.5039 |           2.0505 |        2.972  |         0.3606 |         0 |   0.19   |           0.3611 |             0 |          0.0553 |             2.9464 |         nan |            0 |         nan |
| shock         | 60-120    |       0.3493 |   0.4905 |           2.1804 |        3.0967 |         0.3691 |         0 |   0.1449 |           0.3675 |             0 |          0.0454 |             2.9589 |         nan |            0 |         nan |
| outside_shock | 0-60      |       0.3179 |   0.4798 |           1.7942 |        2.4092 |         0.3738 |         0 |   0.0806 |           0.3482 |             0 |          0.0964 |             2.9372 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1881 |   0.4696 |           2.038  |        2.7626 |         0.3986 |           0.2703 |             0 |
| ETH/USD  |       0.3672 |   0.4935 |           1.8552 |        2.5216 |         0.3758 |           0.3408 |             0 |
| SPY      |       0.469  |   0.4721 |           2.165  |        3.0338 |         0.3552 |           0.3866 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
