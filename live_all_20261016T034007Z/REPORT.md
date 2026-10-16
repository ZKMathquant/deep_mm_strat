# live_all [gated]

```json
{
  "variant": "gated",
  "symbols": [
    "BTC/USD",
    "ETH/USD",
    "SOL/USD"
  ],
  "cycles": 7200,
  "n_orders": 0,
  "equity_start": 104020.27,
  "equity_end": 104020.2,
  "ret_bps": -0.006729457634468972,
  "max_dd_bps": 0.00672945763426541,
  "fills": "Alpaca paper fills",
  "mode": "live",
  "scenario": null,
  "bundle_trained_on_real": true,
  "bundle_deploy_ok": false
}
```

## Microstructure and diversification by window segment

| segment   | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:----------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3       | 0-200     |       4.6766 |   0.052  |           0.8821 |        0.9309 |         0.2509 |         0 |   0.095  |           0.809  |             0 |          0.4066 |             2.5454 |         nan |            0 |         nan |
| 2/3       | 200-400   |       4.6998 |   0.0603 |           0.8252 |        0.8493 |         0.2627 |         0 |   0.0162 |           0.8281 |             0 |          0.3705 |             2.5834 |         nan |            0 |         nan |
| 3/3       | 400-600   |       4.7135 |   0.0556 |           1.0591 |        1.24   |         0.2875 |         0 |   0.0783 |           0.7892 |             0 |          0.3951 |             2.5248 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       2.7222 |   0.017  |           0.5348 |        0.2678 |         0.3641 |           0.8224 |             0 |
| ETH/USD  |       2.7053 |   0.0298 |           0.7921 |        0.8755 |         0.3601 |           0.7827 |             0 |
| SOL/USD  |       8.6599 |   0.1212 |           1.4366 |        1.8778 |         0.0773 |           0.8171 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SOLUSD.png](micro_SOLUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
