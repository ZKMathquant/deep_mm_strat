# calm_control [gated] seed0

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
  "scenario": "calm_control",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.3917 |   0.4059 |           2.2265 |        3.0117 |         0.4001 |         0 |   0.0334 |           0.4181 |             0 |          0.0447 |             2.9696 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3285 |   0.4559 |           2.0894 |        2.972  |         0.3606 |         0 |   0.035  |           0.3611 |             0 |          0.0553 |             2.9464 |         nan |            0 |         nan |
| shock         | 60-60     |       0.481  |   0.2479 |           2.5921 |        3.0747 |         0.4806 |         0 |   0.2952 |           0.6667 |             0 |        nan      |           nan      |         nan |          nan |         nan |
| outside_shock | 0-120     |       0.3336 |   0.4598 |           1.9915 |        2.7679 |         0.3714 |         0 |   0.0486 |           0.3577 |             0 |          0.0686 |             2.9491 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1881 |   0.4363 |           2.0637 |        2.7626 |         0.3986 |           0.2703 |             0 |
| ETH/USD  |       0.3672 |   0.4728 |           1.8329 |        2.5216 |         0.3758 |           0.3408 |             0 |
| SPY      |       0.469  |   0.4462 |           2.1706 |        3.0338 |         0.3552 |           0.3866 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
