# replay_coinbase [gated]

```json
{
  "variant": "gated",
  "symbols": [
    "BTC/USD",
    "ETH/USD"
  ],
  "cycles": 721,
  "n_orders": 0,
  "equity_start": 100000.0,
  "equity_end": 100000.0,
  "ret_bps": 0.0,
  "max_dd_bps": 0.0,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "mode": "replay",
  "scenario": null,
  "bundle_trained_on_real": true,
  "bundle_deploy_ok": false
}
```

## Microstructure and diversification by window segment

| segment   | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:----------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3       | 0-20      |       0.039  |   0.5496 |           0.0657 |       -1.5566 |         0.1856 |         0 |   0.2943 |           0.3088 |             0 |          0.5398 |             1.6721 |         nan |            0 |         nan |
| 2/3       | 20-40     |       0.0671 |   0.6021 |           0.12   |       -1.4754 |         0.2787 |         0 |   0.3551 |           0.3133 |             0 |          0.4313 |             1.7596 |         nan |            0 |         nan |
| 3/3       | 40-60     |       0.0574 |   0.5922 |           0.2003 |       -0.9617 |         0.2925 |         0 |   0.3538 |           0.3562 |             0 |          0.4024 |             1.807  |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0044 |   0.6284 |           0.0888 |       -1.5571 |         0.1422 |           0.1126 |             0 |
| ETH/USD  |       0.108  |   0.5515 |           0.1804 |       -1.0637 |         0.3714 |           0.4231 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
