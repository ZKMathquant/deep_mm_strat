# replay_kraken [micro]

```json
{
  "variant": "micro",
  "symbols": [
    "ETH/USD",
    "BTC/USD"
  ],
  "cycles": 721,
  "n_orders": 107,
  "equity_start": 100000.0,
  "equity_end": 99979.44861863083,
  "ret_bps": -2.055138136916046,
  "max_dd_bps": 2.0891004548277126,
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
| 1/3       | 0-20      |       0.0245 |   0.6605 |           0.0881 |       -1.7605 |         0.01   |         0 |   0.0258 |           0.3151 |        0.1366 |          0.2264 |             1.9293 |      1.1667 |       0.007  |      1.1276 |
| 2/3       | 20-40     |       0.0247 |   0.6078 |           0.1201 |       -1.8982 |         0.1008 |         0 |   0.3149 |           0.0768 |        0.278  |          0.4976 |             1.721  |      1.1053 |       0.0105 |      1.1723 |
| 3/3       | 40-60     |       0.0245 |   0.6628 |           0.1126 |       -1.1664 |         0.0942 |         0 |  -0.0258 |           0.0667 |        0.5229 |          0.6565 |             1.5247 |      1.2424 |       0.0205 |      1.049  |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0118 |   0.5752 |           0.1141 |       -1.8479 |         0.0428 |           0.1096 |        0.3607 |
| ETH/USD  |       0.0374 |   0.7284 |           0.1113 |       -1.3415 |         0.1009 |           0.0502 |        0.3242 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |    fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|--------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |      59 |            116001 | 11.6001 | -12.7644 |         0 |   84870.1  | -12.7644 |               -1.1004 |
| ETH/USD  |      50 |            100002 | 10.0002 |  -7.7869 |         0 |    2687.74 |  -7.7869 |               -0.7787 |

## Fills (transactions)

|   step | order_id   | symbol   | side   |     qty |   notional |       px |   fee | status   |   cycle |   slippage_bps |
|-------:|:-----------|:---------|:-------|--------:|-----------:|---------:|------:|:---------|--------:|---------------:|
|     65 | replay-1   | BTC/USD  | buy    | 0.02357 |       2000 | 84859    |   0.2 | filled   |      66 |        0.00589 |
|     71 | replay-2   | BTC/USD  | sell   | 0.02357 |       2000 | 84849.9  |   0.2 | filled   |      72 |        0.00589 |
|    102 | replay-3   | ETH/USD  | buy    | 0.74521 |       2000 |  2683.82 |   0.2 | filled   |     103 |        1.69563 |
|    103 | replay-4   | BTC/USD  | buy    | 0.02357 |       2000 | 84847.5  |   0.2 | filled   |     104 |        0.00589 |
|    108 | replay-5   | ETH/USD  | sell   | 0.74538 |       2000 |  2683.19 |   0.2 | filled   |     109 |        0.09317 |
|    109 | replay-6   | BTC/USD  | sell   | 0.02357 |       2000 | 84840.1  |   0.2 | filled   |     110 |        0.00589 |
|    134 | replay-7   | BTC/USD  | buy    | 0.02358 |       2000 | 84833.2  |   0.2 | filled   |     135 |        0.00589 |
|    141 | replay-8   | BTC/USD  | sell   | 0.02358 |       2000 | 84833.1  |   0.2 | filled   |     142 |        0.00589 |
|    148 | replay-9   | BTC/USD  | buy    | 0.02358 |       2000 | 84833.2  |   0.2 | filled   |     149 |        0.00589 |
|    155 | replay-10  | BTC/USD  | sell   | 0.02358 |       2000 | 84833.1  |   0.2 | filled   |     156 |        0.00589 |
|    175 | replay-11  | BTC/USD  | buy    | 0.02358 |       2000 | 84833.4  |   0.2 | filled   |     176 |        0.00589 |
|    181 | replay-12  | BTC/USD  | sell   | 0.02358 |       2000 | 84833.5  |   0.2 | filled   |     182 |        0.00589 |
|    200 | replay-13  | BTC/USD  | buy    | 0.02358 |       2000 | 84833.6  |   0.2 | filled   |     201 |        0.00589 |
|    206 | replay-14  | BTC/USD  | sell   | 0.02358 |       2000 | 84833.5  |   0.2 | filled   |     207 |        0.00589 |
|    212 | replay-15  | BTC/USD  | buy    | 0.02358 |       2000 | 84833.8  |   0.2 | filled   |     213 |        0.00589 |
|    218 | replay-16  | BTC/USD  | sell   | 0.02358 |       2000 | 84816.4  |   0.2 | filled   |     219 |        0.0059  |
|    226 | replay-17  | BTC/USD  | buy    | 0.02358 |       2000 | 84814.1  |   0.2 | filled   |     227 |        0.0059  |
|    227 | replay-18  | ETH/USD  | buy    | 0.74575 |       2000 |  2681.85 |   0.2 | filled   |     228 |        0.01864 |
|    232 | replay-19  | BTC/USD  | sell   | 0.02358 |       2000 | 84814    |   0.2 | filled   |     233 |        0.0059  |
|    233 | replay-20  | ETH/USD  | sell   | 0.74576 |       2000 |  2681.84 |   0.2 | filled   |     234 |        0.01864 |
|    238 | replay-21  | BTC/USD  | buy    | 0.02358 |       2000 | 84814.1  |   0.2 | filled   |     239 |        0.0059  |
|    244 | replay-22  | BTC/USD  | sell   | 0.02358 |       2000 | 84808.5  |   0.2 | filled   |     245 |        0.0059  |
|    250 | replay-23  | BTC/USD  | buy    | 0.02358 |       2000 | 84808.6  |   0.2 | filled   |     251 |        0.0059  |
|    256 | replay-24  | BTC/USD  | sell   | 0.02358 |       2000 | 84808.5  |   0.2 | filled   |     257 |        0.0059  |
|    268 | replay-25  | ETH/USD  | buy    | 0.74587 |       2000 |  2681.43 |   0.2 | filled   |     269 |        0.05594 |
|    274 | replay-26  | ETH/USD  | sell   | 0.74588 |       2000 |  2681.39 |   0.2 | filled   |     275 |        0.01865 |
|    290 | replay-27  | ETH/USD  | buy    | 0.74588 |       2000 |  2681.39 |   0.2 | filled   |     291 |        0.01865 |
|    294 | replay-28  | BTC/USD  | buy    | 0.02358 |       2000 | 84800.1  |   0.2 | filled   |     295 |        0.0059  |
|    297 | replay-29  | ETH/USD  | sell   | 0.74592 |       2000 |  2681.27 |   0.2 | filled   |     298 |        0.50347 |
|    300 | replay-30  | BTC/USD  | sell   | 0.02359 |       2000 | 84771.2  |   0.2 | filled   |     301 |        0.0059  |
|    304 | replay-31  | ETH/USD  | buy    | 0.74585 |       2000 |  2681.51 |   0.2 | filled   |     305 |        1.62248 |
|    306 | replay-32  | BTC/USD  | buy    | 0.02359 |       2000 | 84771.5  |   0.2 | filled   |     307 |        0.0059  |
|    312 | replay-33  | ETH/USD  | sell   | 0.74579 |       2000 |  2681.72 |   0.2 | filled   |     313 |        0.01864 |
|    312 | replay-34  | BTC/USD  | sell   | 0.02359 |       2000 | 84771.4  |   0.2 | filled   |     313 |        0.0059  |
|    318 | replay-35  | ETH/USD  | buy    | 0.74565 |       2000 |  2682.23 |   0.2 | filled   |     319 |        0.39148 |
|    324 | replay-36  | ETH/USD  | sell   | 0.74568 |       2000 |  2682.1  |   0.2 | filled   |     325 |       -0.61523 |
|    328 | replay-37  | BTC/USD  | buy    | 0.02359 |       2000 | 84779.6  |   0.2 | filled   |     329 |        0.12385 |
|    334 | replay-38  | ETH/USD  | buy    | 0.74544 |       2000 |  2682.99 |   0.2 | filled   |     335 |        0.01864 |
|    334 | replay-39  | BTC/USD  | sell   | 0.02359 |       2000 | 84778.4  |   0.2 | filled   |     335 |        0.0059  |
|    340 | replay-40  | ETH/USD  | sell   | 0.74548 |       2000 |  2682.85 |   0.2 | filled   |     341 |        0.01864 |
|    353 | replay-41  | ETH/USD  | buy    | 0.74544 |       2000 |  2682.97 |   0.2 | filled   |     354 |        0.76414 |
|    359 | replay-42  | ETH/USD  | sell   | 0.74561 |       2000 |  2682.36 |   0.2 | filled   |     360 |        0.42871 |
|    365 | replay-43  | ETH/USD  | buy    | 0.74526 |       2000 |  2683.62 |   0.2 | filled   |     366 |        4.26845 |
|    366 | replay-44  | BTC/USD  | buy    | 0.02359 |       2000 | 84791.2  |   0.2 | filled   |     367 |        0.0059  |
|    371 | replay-45  | ETH/USD  | sell   | 0.74536 |       2000 |  2683.28 |   0.2 | filled   |     372 |        0.1677  |
|    374 | replay-46  | BTC/USD  | sell   | 0.02359 |       2000 | 84791.1  |   0.2 | filled   |     375 |        0.0059  |
|    395 | replay-47  | BTC/USD  | buy    | 0.02359 |       2000 | 84791.9  |   0.2 | filled   |     396 |        0.0059  |
|    401 | replay-48  | BTC/USD  | sell   | 0.02359 |       2000 | 84769.5  |   0.2 | filled   |     402 |        2.63587 |
|    407 | replay-49  | BTC/USD  | buy    | 0.02359 |       2000 | 84765.4  |   0.2 | filled   |     408 |        0.0059  |
|    422 | replay-50  | BTC/USD  | sell   | 0.02359 |       2000 | 84765.7  |   0.2 | filled   |     423 |        0.0059  |
|    438 | replay-51  | ETH/USD  | buy    | 0.74561 |       2000 |  2682.35 |   0.2 | filled   |     439 |       -0.13048 |
|    444 | replay-52  | ETH/USD  | sell   | 0.74561 |       2000 |  2682.38 |   0.2 | filled   |     445 |        0.01864 |
|    450 | replay-53  | ETH/USD  | buy    | 0.74555 |       2000 |  2682.58 |   0.2 | filled   |     451 |        0.54055 |
|    456 | replay-54  | ETH/USD  | sell   | 0.74563 |       2000 |  2682.31 |   0.2 | filled   |     457 |        0.01864 |
|    462 | replay-55  | ETH/USD  | buy    | 0.74562 |       2000 |  2682.32 |   0.2 | filled   |     463 |        0.01864 |
|    467 | replay-56  | BTC/USD  | buy    | 0.02359 |       2000 | 84767.1  |   0.2 | filled   |     468 |        0.0059  |
|    471 | replay-57  | ETH/USD  | sell   | 0.74546 |       2000 |  2682.91 |   0.2 | filled   |     472 |        0.01864 |
|    479 | replay-58  | BTC/USD  | sell   | 0.02359 |       2000 | 84769.4  |   0.2 | filled   |     480 |       -0.14746 |
|    483 | replay-59  | ETH/USD  | buy    | 0.74544 |       2000 |  2682.98 |   0.2 | filled   |     484 |        0.01864 |
|    493 | replay-60  | BTC/USD  | buy    | 0.02359 |       2000 | 84779.7  |   0.2 | filled   |     494 |        0.0059  |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
