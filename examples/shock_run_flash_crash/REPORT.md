# flash_crash [gated] seed0

```json
{
  "variant": "gated",
  "symbols": [
    "BTC/USD",
    "ETH/USD",
    "SPY"
  ],
  "cycles": 1000,
  "n_orders": 2,
  "equity_start": 100000.0,
  "equity_end": 100000.09149465601,
  "ret_bps": 0.009149465600710727,
  "max_dd_bps": 0.053020804103289264,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "flash_crash",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-28      |       0.2578 |   0.4953 |           1.5509 |        2.1537 |         0.4858 |         0 |   0.0802 |           0.4733 |        0      |          0.1396 |             2.9181 |         nan |       0      |         nan |
| 2/3           | 28-56     |       0.9417 |   0.4695 |           2.2941 |        3.2009 |         0.6939 |         0 |   0.2071 |           0.7335 |        0      |          0.3645 |             2.4268 |         nan |       0      |         nan |
| 3/3           | 56-83     |       0.4221 |   0.4248 |           2.5193 |        3.3673 |         0.4649 |         0 |  -0.0658 |           0.7928 |        0.006  |          0.1026 |             2.9394 |           1 |       0.0004 |         nan |
| shock         | 42-54     |       1.6911 |   0.4568 |           2.5895 |        3.9715 |         0.8263 |         0 |   0.4401 |           0.931  |        0      |          0.7108 |             1.807  |         nan |       0      |         nan |
| outside_shock | 0-83      |       0.3461 |   0.4642 |           2.0487 |        2.7697 |         0.5013 |         0 |   0.0117 |           0.6221 |        0.0023 |          0.1118 |             2.9249 |           1 |       0.0002 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.2094 |   0.4417 |           2.0884 |        2.9082 |         0.5807 |           0.6335 |        0.0064 |
| ETH/USD  |       0.7916 |   0.4423 |           1.8046 |        2.5773 |         0.5396 |           0.4466 |        0      |
| SPY      |       0.6989 |   0.4615 |           2.5966 |        3.3967 |         0.5878 |           0.8707 |        0      |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
