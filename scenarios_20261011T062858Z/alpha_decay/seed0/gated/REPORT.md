# alpha_decay [gated] seed0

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
  "scenario": "alpha_decay",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.3916 |   0.4059 |           2.2253 |        3.0119 |         0.4    |         0 |   0.0334 |           0.4181 |             0 |          0.0452 |             2.97   |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3269 |   0.4559 |           2.049  |        2.9495 |         0.3659 |         0 |   0.035  |           0.3611 |             0 |          0.058  |             2.9465 |         nan |            0 |         nan |
| shock         | 60-60     |       0.481  |   0.2479 |           2.5921 |        3.0747 |         0.4806 |         0 |   0.2952 |           0.6667 |             0 |        nan      |           nan      |         nan |          nan |         nan |
| outside_shock | 0-120     |       0.333  |   0.4598 |           1.9775 |        2.7602 |         0.3731 |         0 |   0.0486 |           0.3577 |             0 |          0.0697 |             2.9492 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1879 |   0.4363 |           2.0635 |        2.7621 |         0.4    |           0.2703 |             0 |
| ETH/USD  |       0.3654 |   0.4728 |           1.8197 |        2.5115 |         0.3833 |           0.3408 |             0 |
| SPY      |       0.4693 |   0.4462 |           2.1405 |        3.0211 |         0.3516 |           0.3866 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
