# flash_crash [gated] seed0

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
  "scenario": "flash_crash",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.9396 |   0.4036 |           2.3676 |        3.3602 |         0.4319 |         0 |   0.1039 |           0.7056 |             0 |          0.2247 |             2.7264 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3326 |   0.4559 |           2.1059 |        3.0025 |         0.3508 |         0 |   0.0245 |           0.3625 |             0 |          0.0584 |             2.9439 |         nan |            0 |         nan |
| shock         | 60-72     |       2.2499 |   0.4329 |           2.8179 |        4.1854 |         0.5827 |         0 |   0.529  |           0.9632 |             0 |          0.5669 |             2.2084 |         nan |            0 |         nan |
| outside_shock | 0-120     |       0.3237 |   0.4618 |           1.9576 |        2.749  |         0.3559 |         0 |   0.0172 |           0.3973 |             0 |          0.0823 |             2.9395 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.3082 |   0.4335 |           2.1031 |        2.8802 |         0.41   |           0.3699 |             0 |
| ETH/USD  |       0.5386 |   0.4865 |           1.9236 |        2.6765 |         0.3798 |           0.4266 |             0 |
| SPY      |       0.7553 |   0.4328 |           2.2054 |        3.1579 |         0.3628 |           0.5036 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
