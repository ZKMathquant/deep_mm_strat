# replay_binance [bh]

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
  "equity_end": 100001.20404844593,
  "ret_bps": 0.1204048445924144,
  "max_dd_bps": 0.7197788868143107,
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
| 1/3       | 0-20      |       0.0192 |   0.4814 |           0.0774 |       -1.8274 |         0.0298 |         0 |   0.0041 |           0.2941 |        0.7395 |          0.544  |             1.7096 |           2 |         0.04 |      1.1353 |
| 2/3       | 20-40     |       0.0192 |   0.5883 |           0.1102 |       -1.973  |         0.0796 |         0 |   0.1797 |           0.0747 |        1      |          0.4646 |             1.7665 |           2 |         0.04 |      1.1618 |
| 3/3       | 40-60     |       0.0192 |   0.5692 |           0.1012 |       -1.3132 |         0.0804 |         0 |   0.0714 |           0.0208 |        1      |          0.7025 |             1.496  |           2 |         0.04 |      1.0813 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0012 |   0.5826 |           0.0854 |       -1.9288 |         0.0759 |           0.0548 |             1 |
| ETH/USD  |       0.0373 |   0.5066 |           0.1162 |       -1.4537 |         0.0636 |           0.0548 |             1 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |    cash |   net_qty |   last_mid |     pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|--------:|----------:|-----------:|--------:|----------------------:|
| BTC/USD  |       2 |           4000.19 | 0.4    | -0.2129 |         0 |   84881    | -0.2129 |               -0.5323 |
| ETH/USD  |       2 |           4001.82 | 0.4002 |  1.417  |         0 |    2687.97 |  1.417  |                3.5408 |

## Fills (transactions)

|   step | order_id        | symbol   | side   |     qty |   notional |       px |     fee | status   |   cycle |   slippage_bps |
|-------:|:----------------|:---------|:-------|--------:|-----------:|---------:|--------:|:---------|--------:|---------------:|
|     65 | replay-1        | BTC/USD  | buy    | 0.02356 |    2000    | 84873.1  | 0.2     | filled   |      66 |        0.00059 |
|     65 | replay-2        | ETH/USD  | buy    | 0.74473 |    2000    |  2685.53 | 0.2     | filled   |      66 |        0.01862 |
|    721 | flatten-BTC/USD | BTC/USD  | sell   | 0.02356 |    2000.19 | 84881    | 0.20002 | filled   |     722 |      nan       |
|    721 | flatten-ETH/USD | ETH/USD  | sell   | 0.74473 |    2001.82 |  2687.97 | 0.20018 | filled   |     722 |      nan       |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
