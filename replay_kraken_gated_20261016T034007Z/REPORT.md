# replay_kraken [gated]

```json
{
  "variant": "gated",
  "symbols": [
    "ETH/USD",
    "BTC/USD"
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
| 1/3       | 0-20      |       0.0245 |   0.6605 |           0.0881 |       -1.7605 |         0.01   |         0 |   0.0258 |           0.3151 |             0 |          0.2264 |             1.9293 |         nan |            0 |         nan |
| 2/3       | 20-40     |       0.0247 |   0.6078 |           0.1201 |       -1.8982 |         0.1008 |         0 |   0.3149 |           0.0768 |             0 |          0.4976 |             1.721  |         nan |            0 |         nan |
| 3/3       | 40-60     |       0.0245 |   0.6628 |           0.1126 |       -1.1664 |         0.0942 |         0 |  -0.0258 |           0.0667 |             0 |          0.6565 |             1.5247 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0118 |   0.5752 |           0.1141 |       -1.8479 |         0.0428 |           0.1096 |             0 |
| ETH/USD  |       0.0374 |   0.7284 |           0.1113 |       -1.3415 |         0.1009 |           0.0502 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
