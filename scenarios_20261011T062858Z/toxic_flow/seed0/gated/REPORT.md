# toxic_flow [gated] seed0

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
  "scenario": "toxic_flow",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.3907 |   0.4059 |           2.2996 |        3.0375 |         0.4072 |         0 |   0.0334 |           0.4181 |             0 |          0.043  |             2.9725 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3293 |   0.4559 |           2.0969 |        3.0178 |         0.3446 |         0 |   0.035  |           0.3611 |             0 |          0.0541 |             2.9471 |         nan |            0 |         nan |
| shock         | 60-80     |       0.3889 |   0.4072 |           2.5243 |        3.3964 |         0.4002 |         0 |  -0.0186 |           0.3804 |             0 |          0.0222 |             2.9897 |         nan |            0 |         nan |
| outside_shock | 0-120     |       0.3225 |   0.4702 |           1.9165 |        2.6655 |         0.3621 |         0 |   0.0623 |           0.3534 |             0 |          0.0776 |             2.9416 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1884 |   0.4363 |           2.0761 |        2.7658 |         0.3951 |           0.2703 |             0 |
| ETH/USD  |       0.3703 |   0.4728 |           1.8839 |        2.5721 |         0.3681 |           0.3408 |             0 |
| SPY      |       0.4655 |   0.4462 |           2.1915 |        3.055  |         0.357  |           0.3866 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
