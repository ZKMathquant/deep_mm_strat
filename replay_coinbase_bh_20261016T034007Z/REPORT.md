# replay_coinbase [bh]

```json
{
  "variant": "bh",
  "symbols": [
    "BTC/USD",
    "ETH/USD"
  ],
  "cycles": 721,
  "n_orders": 2,
  "equity_start": 100000.0,
  "equity_end": 100001.5991061773,
  "ret_bps": 0.15991061772968607,
  "max_dd_bps": 0.6981031255767448,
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
| 1/3       | 0-20      |       0.039  |   0.5496 |           0.0657 |       -1.5566 |         0.1856 |         0 |   0.2943 |           0.3088 |        0.7395 |          0.5398 |             1.6721 |           2 |         0.04 |      1.1458 |
| 2/3       | 20-40     |       0.0671 |   0.6021 |           0.12   |       -1.4754 |         0.2787 |         0 |   0.3551 |           0.3133 |        1      |          0.4313 |             1.7596 |           2 |         0.04 |      1.1915 |
| 3/3       | 40-60     |       0.0574 |   0.5922 |           0.2003 |       -0.9617 |         0.2925 |         0 |   0.3538 |           0.3562 |        1      |          0.4024 |             1.807  |           2 |         0.04 |      1.1946 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0044 |   0.6284 |           0.0888 |       -1.5571 |         0.1422 |           0.1126 |             1 |
| ETH/USD  |       0.108  |   0.5515 |           0.1804 |       -1.0637 |         0.3714 |           0.4231 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |   cash |   net_qty |   last_mid |    pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|-------:|----------:|-----------:|-------:|----------------------:|
| BTC/USD  |       2 |           4000.47 | 0.4    | 0.0702 |         0 |   84874.3  | 0.0702 |                0.1754 |
| ETH/USD  |       2 |           4001.93 | 0.4002 | 1.5289 |         0 |    2687.81 | 1.5289 |                3.8205 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |       px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|---------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.02357 |    2000    | 84854.4  | 0.2     | filled   |      66 |        0.00059 |
|     65 | replay-2        | ETH/USD  | buy    | 0.74484 |    2000    |  2685.15 | 0.2     | filled   |      66 |        0.2607  |
|    721 | flatten-BTC/USD | BTC/USD  | sell   | 0.02357 |    2000.47 | 84874.3  | 0.20005 | filled   |     722 |      nan       |
|    721 | flatten-ETH/USD | ETH/USD  | sell   | 0.74484 |    2001.93 |  2687.74 | 0.20019 | filled   |     722 |      nan       |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
