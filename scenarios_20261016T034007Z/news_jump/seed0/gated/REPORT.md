# news_jump [gated] seed0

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
  "scenario": "news_jump",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |             0 |          0.1181 |             2.9252 |         nan |            0 |         nan |
| 2/3           | 40-80     |       0.5035 |   0.4059 |           2.6732 |        3.8703 |         0.4701 |         0 |   0.0334 |           0.6319 |             0 |          0.1794 |             2.7576 |         nan |            0 |         nan |
| 3/3           | 80-120    |       0.3226 |   0.4559 |           2.0894 |        2.9878 |         0.3486 |         0 |   0.035  |           0.3611 |             0 |          0.0553 |             2.9464 |         nan |            0 |         nan |
| shock         | 60-70     |       0.9027 |   0.4416 |           4.3919 |        5.3642 |         0.7869 |         0 |   0.1071 |           0.8402 |             0 |          0.5961 |             2.1457 |         nan |            0 |         nan |
| outside_shock | 0-120     |       0.32   |   0.4613 |           1.9338 |        2.8519 |         0.3544 |         0 |   0.0434 |           0.3915 |             0 |          0.0697 |             2.9446 |         nan |            0 |         nan |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.2091 |   0.4363 |           2.2206 |        3.0622 |         0.4239 |           0.3321 |             0 |
| ETH/USD  |       0.4089 |   0.4728 |           1.9879 |        2.8339 |         0.39   |           0.4179 |             0 |
| SPY      |       0.5171 |   0.4462 |           2.3263 |        3.3368 |         0.3763 |           0.4717 |             0 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
