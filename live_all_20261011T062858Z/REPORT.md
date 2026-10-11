# live_all [gated]

```json
{
  "variant": "gated",
  "symbols": [
    "BTC/USD",
    "ETH/USD",
    "SOL/USD"
  ],
  "cycles": 660,
  "n_orders": 0,
  "equity_start": 104046.4,
  "equity_end": 104046.4,
  "ret_bps": 0.0,
  "max_dd_bps": 0.0,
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
| 1/3       | 0-18      |       4.1816 |   0.0633 |           0.0962 |       -2.5184 |        -0.4133 |         0 |   0.0171 |           0.5902 |             0 |          0.0036 |             2.9916 |         nan |            0 |         nan |
| 2/3       | 18-37     |       4.3943 |   0.0742 |           0.3161 |       -0.504  |        -0.3814 |         0 |  -0.0238 |           0.7697 |             0 |          0.0969 |             2.9418 |         nan |            0 |         nan |
| 3/3       | 37-55     |       5.3387 |   0.0276 |           0.2416 |       -0.8204 |        -0.3646 |         0 |   0.0736 |           0.9182 |             0 |          0.2342 |             2.6873 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       2.7462 |   0.0032 |           0.113  |       -1.8712 |        -0.2474 |           0.693  |             0 |
| ETH/USD  |       3.1016 |   0.0052 |           0.1849 |       -1.3454 |        -0.4497 |           0.7282 |             0 |
| SOL/USD  |       8.2725 |   0.146  |           0.4071 |       -0.2048 |        -0.4429 |           0.8087 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SOLUSD.png](micro_SOLUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
