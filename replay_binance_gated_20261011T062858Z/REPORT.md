# replay_binance [gated]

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
| 1/3       | 0-20      |       0.0192 |   0.4814 |           0.0774 |       -1.8274 |         0.0298 |         0 |   0.0041 |           0.2941 |             0 |          0.544  |             1.7096 |         nan |            0 |         nan |
| 2/3       | 20-40     |       0.0192 |   0.5883 |           0.1102 |       -1.973  |         0.0796 |         0 |   0.1797 |           0.0747 |             0 |          0.4646 |             1.7665 |         nan |            0 |         nan |
| 3/3       | 40-60     |       0.0192 |   0.5692 |           0.1012 |       -1.3132 |         0.0804 |         0 |   0.0714 |           0.0208 |             0 |          0.7025 |             1.496  |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0012 |   0.5826 |           0.0854 |       -1.9288 |         0.0759 |           0.0548 |             0 |
| ETH/USD  |       0.0373 |   0.5066 |           0.1162 |       -1.4537 |         0.0636 |           0.0548 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
