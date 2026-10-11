# replay_coinbase [micro]

```json
{
  "variant": "micro",
  "symbols": [
    "BTC/USD",
    "ETH/USD"
  ],
  "cycles": 721,
  "n_orders": 138,
  "equity_start": 100000.0,
  "equity_end": 99977.05201030558,
  "ret_bps": -2.29479896944218,
  "max_dd_bps": 2.334394405526109,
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
| 1/3       | 0-20      |       0.039  |   0.5496 |           0.0657 |       -1.5566 |         0.1856 |         0 |   0.2943 |           0.3088 |        0.1828 |          0.5398 |             1.6721 |      1.25   |       0.01   |      1.2328 |
| 2/3       | 20-40     |       0.0671 |   0.6021 |           0.12   |       -1.4754 |         0.2787 |         0 |   0.3551 |           0.3133 |        0.3963 |          0.4313 |             1.7596 |      1.25   |       0.0175 |      1.1471 |
| 3/3       | 40-60     |       0.0574 |   0.5922 |           0.2003 |       -0.9617 |         0.2925 |         0 |   0.3538 |           0.3562 |        0.4792 |          0.4024 |             1.807  |      1.4286 |       0.02   |      1.2034 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0044 |   0.6284 |           0.0888 |       -1.5571 |         0.1422 |           0.1126 |        0.414  |
| ETH/USD  |       0.108  |   0.5515 |           0.1804 |       -1.0637 |         0.3714 |           0.4231 |        0.3592 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |    fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|--------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |      65 |            128002 | 12.8002 | -11.0551 |        -0 |   84874.3  | -11.0551 |               -0.8637 |
| ETH/USD  |      74 |            148003 | 14.8003 | -11.8929 |         0 |    2687.81 | -11.8929 |               -0.8036 |

## Fills (transactions)

|   step | order_id   | symbol   | side   |     qty |   notional |       px |   fee | status   |   cycle |   slippage_bps |
|-------:|:-----------|:---------|:-------|--------:|-----------:|---------:|------:|:---------|--------:|---------------:|
|     69 | replay-1   | BTC/USD  | buy    | 0.02357 |       2000 | 84845.6  |   0.2 | filled   |      70 |        0.35419 |
|     75 | replay-2   | BTC/USD  | sell   | 0.02357 |       2000 | 84842.6  |   0.2 | filled   |      76 |        0.35417 |
|     75 | replay-3   | ETH/USD  | buy    | 0.74502 |       2000 |  2684.5  |   0.2 | filled   |      76 |       -0.70772 |
|     81 | replay-4   | BTC/USD  | buy    | 0.02357 |       2000 | 84838.6  |   0.2 | filled   |      82 |        0.00059 |
|     82 | replay-5   | ETH/USD  | sell   | 0.74502 |       2000 |  2684.5  |   0.2 | filled   |      83 |        0.09313 |
|     89 | replay-6   | BTC/USD  | sell   | 0.02357 |       2000 | 84838.6  |   0.2 | filled   |      90 |        0.00059 |
|    103 | replay-7   | ETH/USD  | buy    | 0.74523 |       2000 |  2683.74 |   0.2 | filled   |     104 |       -0.01863 |
|    109 | replay-8   | ETH/USD  | sell   | 0.74548 |       2000 |  2682.82 |   0.2 | filled   |     110 |        1.32306 |
|    127 | replay-9   | ETH/USD  | buy    | 0.74548 |       2000 |  2682.83 |   0.2 | filled   |     128 |       -0.01864 |
|    133 | replay-10  | ETH/USD  | sell   | 0.74547 |       2000 |  2682.86 |   0.2 | filled   |     134 |       -0       |
|    142 | replay-11  | BTC/USD  | buy    | 0.02358 |       2000 | 84831.5  |   0.2 | filled   |     143 |        0.00059 |
|    148 | replay-12  | BTC/USD  | sell   | 0.02358 |       2000 | 84829.8  |   0.2 | filled   |     149 |        0.00059 |
|    150 | replay-13  | ETH/USD  | buy    | 0.74546 |       2000 |  2682.9  |   0.2 | filled   |     151 |        0.31683 |
|    156 | replay-14  | ETH/USD  | sell   | 0.74544 |       2000 |  2682.99 |   0.2 | filled   |     157 |        0.01864 |
|    166 | replay-15  | BTC/USD  | buy    | 0.02358 |       2000 | 84831.1  |   0.2 | filled   |     167 |        0.00059 |
|    172 | replay-16  | BTC/USD  | sell   | 0.02358 |       2000 | 84831.1  |   0.2 | filled   |     173 |        0.00059 |
|    174 | replay-17  | ETH/USD  | buy    | 0.74545 |       2000 |  2682.94 |   0.2 | filled   |     175 |        0.57776 |
|    180 | replay-18  | ETH/USD  | sell   | 0.74549 |       2000 |  2682.81 |   0.2 | filled   |     181 |        0.46591 |
|    209 | replay-19  | BTC/USD  | buy    | 0.02357 |       2000 | 84837.9  |   0.2 | filled   |     210 |        0.00059 |
|    210 | replay-20  | ETH/USD  | buy    | 0.74554 |       2000 |  2682.61 |   0.2 | filled   |     211 |        0.01864 |
|    215 | replay-21  | BTC/USD  | sell   | 0.02358 |       2000 | 84809.1  |   0.2 | filled   |     216 |        0.00059 |
|    216 | replay-22  | ETH/USD  | sell   | 0.74585 |       2000 |  2681.49 |   0.2 | filled   |     217 |        0.01865 |
|    224 | replay-23  | BTC/USD  | buy    | 0.02358 |       2000 | 84812.4  |   0.2 | filled   |     225 |        0.38734 |
|    224 | replay-24  | ETH/USD  | buy    | 0.74578 |       2000 |  2681.74 |   0.2 | filled   |     225 |        1.69695 |
|    230 | replay-25  | ETH/USD  | sell   | 0.74577 |       2000 |  2681.78 |   0.2 | filled   |     231 |        0.72708 |
|    236 | replay-26  | BTC/USD  | sell   | 0.02358 |       2000 | 84819    |   0.2 | filled   |     237 |        0.00059 |
|    243 | replay-27  | BTC/USD  | buy    | 0.02358 |       2000 | 84812.9  |   0.2 | filled   |     244 |        0.05365 |
|    244 | replay-28  | ETH/USD  | buy    | 0.7458  |       2000 |  2681.69 |   0.2 | filled   |     245 |        0.68991 |
|    250 | replay-29  | BTC/USD  | sell   | 0.02358 |       2000 | 84814.4  |   0.2 | filled   |     251 |        0.00059 |
|    250 | replay-30  | ETH/USD  | sell   | 0.7458  |       2000 |  2681.68 |   0.2 | filled   |     251 |        0.01864 |
|    257 | replay-31  | ETH/USD  | buy    | 0.74582 |       2000 |  2681.61 |   0.2 | filled   |     258 |       -0.27967 |
|    263 | replay-32  | ETH/USD  | sell   | 0.74585 |       2000 |  2681.5  |   0.2 | filled   |     264 |        0.01865 |
|    268 | replay-33  | BTC/USD  | buy    | 0.02359 |       2000 | 84792.9  |   0.2 | filled   |     269 |       -0.19872 |
|    276 | replay-34  | BTC/USD  | sell   | 0.02359 |       2000 | 84796.3  |   0.2 | filled   |     277 |        0.00059 |
|    284 | replay-35  | BTC/USD  | buy    | 0.02359 |       2000 | 84789.1  |   0.2 | filled   |     285 |        0.00059 |
|    290 | replay-36  | BTC/USD  | sell   | 0.02359 |       2000 | 84792.7  |   0.2 | filled   |     291 |        0.00059 |
|    291 | replay-37  | ETH/USD  | buy    | 0.74592 |       2000 |  2681.27 |   0.2 | filled   |     292 |        0.01865 |
|    296 | replay-38  | BTC/USD  | buy    | 0.02359 |       2000 | 84788.5  |   0.2 | filled   |     297 |       -0.65512 |
|    297 | replay-39  | ETH/USD  | sell   | 0.74592 |       2000 |  2681.27 |   0.2 | filled   |     298 |        0.01865 |
|    302 | replay-40  | BTC/USD  | sell   | 0.02359 |       2000 | 84771.4  |   0.2 | filled   |     303 |        0.00059 |
|    303 | replay-41  | ETH/USD  | buy    | 0.74593 |       2000 |  2681.2  |   0.2 | filled   |     304 |        0.46623 |
|    309 | replay-42  | ETH/USD  | sell   | 0.74573 |       2000 |  2681.93 |   0.2 | filled   |     310 |        0.01864 |
|    315 | replay-43  | ETH/USD  | buy    | 0.74578 |       2000 |  2681.75 |   0.2 | filled   |     316 |        0.01864 |
|    322 | replay-44  | ETH/USD  | sell   | 0.7456  |       2000 |  2682.39 |   0.2 | filled   |     323 |        0.01864 |
|    324 | replay-45  | BTC/USD  | buy    | 0.02359 |       2000 | 84776.8  |   0.2 | filled   |     325 |        0.00059 |
|    330 | replay-46  | BTC/USD  | sell   | 0.02359 |       2000 | 84776.8  |   0.2 | filled   |     331 |        0.19286 |
|    332 | replay-47  | ETH/USD  | buy    | 0.74538 |       2000 |  2683.18 |   0.2 | filled   |     333 |        0.37271 |
|    338 | replay-48  | ETH/USD  | sell   | 0.74555 |       2000 |  2682.59 |   0.2 | filled   |     339 |        1.1741  |
|    344 | replay-49  | ETH/USD  | buy    | 0.74549 |       2000 |  2682.8  |   0.2 | filled   |     345 |       -0.50318 |
|    351 | replay-50  | BTC/USD  | buy    | 0.02359 |       2000 | 84774.7  |   0.2 | filled   |     352 |        0.00059 |
|    351 | replay-51  | ETH/USD  | sell   | 0.74549 |       2000 |  2682.8  |   0.2 | filled   |     352 |        0.03727 |
|    357 | replay-52  | BTC/USD  | sell   | 0.02359 |       2000 | 84774.7  |   0.2 | filled   |     358 |        0.00059 |
|    362 | replay-53  | ETH/USD  | buy    | 0.74557 |       2000 |  2682.52 |   0.2 | filled   |     363 |        0.1864  |
|    363 | replay-54  | BTC/USD  | buy    | 0.02359 |       2000 | 84771.1  |   0.2 | filled   |     364 |        0.00059 |
|    368 | replay-55  | ETH/USD  | sell   | 0.74535 |       2000 |  2683.31 |   0.2 | filled   |     369 |        0.01863 |
|    370 | replay-56  | BTC/USD  | sell   | 0.02359 |       2000 | 84794.1  |   0.2 | filled   |     371 |       -0.35617 |
|    377 | replay-57  | ETH/USD  | buy    | 0.74539 |       2000 |  2683.15 |   0.2 | filled   |     378 |       -0.13044 |
|    381 | replay-58  | BTC/USD  | buy    | 0.02359 |       2000 | 84788.6  |   0.2 | filled   |     382 |        0.00059 |
|    385 | replay-59  | ETH/USD  | sell   | 0.74546 |       2000 |  2682.91 |   0.2 | filled   |     386 |        0.83857 |
|    391 | replay-60  | ETH/USD  | buy    | 0.7454  |       2000 |  2683.14 |   0.2 | filled   |     392 |        0.6709  |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
