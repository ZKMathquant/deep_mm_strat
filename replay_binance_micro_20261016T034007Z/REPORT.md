# replay_binance [micro]

```json
{
  "variant": "micro",
  "symbols": [
    "BTC/USD",
    "ETH/USD"
  ],
  "cycles": 721,
  "n_orders": 72,
  "equity_start": 100000.0,
  "equity_end": 99991.32194719001,
  "ret_bps": -0.8678052809996117,
  "max_dd_bps": 0.8535880938317859,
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
| 1/3       | 0-20      |       0.0192 |   0.4814 |           0.0774 |       -1.8274 |         0.0298 |         0 |   0.0041 |           0.2941 |        0.0462 |          0.544  |             1.7096 |      1      |       0.002  |    nan      |
| 2/3       | 20-40     |       0.0192 |   0.5883 |           0.1102 |       -1.973  |         0.0796 |         0 |   0.1797 |           0.0747 |        0.2261 |          0.4646 |             1.7665 |      1.3846 |       0.009  |      1.1259 |
| 3/3       | 40-60     |       0.0192 |   0.5692 |           0.1012 |       -1.3132 |         0.0804 |         0 |   0.0714 |           0.0208 |        0.4583 |          0.7025 |             1.496  |      1.4231 |       0.0185 |      1.0781 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.0012 |   0.5826 |           0.0854 |       -1.9288 |         0.0759 |           0.0548 |        0.2831 |
| ETH/USD  |       0.0373 |   0.5066 |           0.1162 |       -1.4537 |         0.0636 |           0.0548 |        0.2511 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |   fees |    cash |   net_qty |   last_mid |     pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|-------:|--------:|----------:|-----------:|--------:|----------------------:|
| BTC/USD  |      28 |           56003.2 | 5.6003 | -2.3766 |        -0 |   84881    | -2.3766 |               -0.4244 |
| ETH/USD  |      46 |           92002.9 | 9.2003 | -6.3015 |        -0 |    2687.97 | -6.3015 |               -0.6849 |

## Fills (transactions)

|   step | order_id   | symbol   | side   |     qty |   notional |       px |   fee | status   |   cycle |   slippage_bps |
|-------:|:-----------|:---------|:-------|--------:|-----------:|---------:|------:|:---------|--------:|---------------:|
|     69 | replay-1   | ETH/USD  | buy    | 0.7449  |       2000 |  2684.91 |   0.2 | filled   |      70 |        0.01862 |
|     75 | replay-2   | ETH/USD  | sell   | 0.74491 |       2000 |  2684.9  |   0.2 | filled   |      76 |        0.01862 |
|    101 | replay-3   | ETH/USD  | buy    | 0.74517 |       2000 |  2683.94 |   0.2 | filled   |     102 |        0.01863 |
|    107 | replay-4   | ETH/USD  | sell   | 0.74531 |       2000 |  2683.44 |   0.2 | filled   |     108 |        0.0559  |
|    225 | replay-5   | ETH/USD  | buy    | 0.7457  |       2000 |  2682.06 |   0.2 | filled   |     226 |        0.27964 |
|    231 | replay-6   | ETH/USD  | sell   | 0.7457  |       2000 |  2682.05 |   0.2 | filled   |     232 |        0.01864 |
|    237 | replay-7   | ETH/USD  | buy    | 0.7457  |       2000 |  2682.06 |   0.2 | filled   |     238 |        0.01864 |
|    243 | replay-8   | ETH/USD  | sell   | 0.7457  |       2000 |  2682.06 |   0.2 | filled   |     244 |        0.01864 |
|    294 | replay-9   | BTC/USD  | buy    | 0.02358 |       2000 | 84804.4  |   0.2 | filled   |     295 |        0.00059 |
|    300 | replay-10  | BTC/USD  | sell   | 0.02359 |       2000 | 84786    |   0.2 | filled   |     301 |        0.00059 |
|    307 | replay-11  | ETH/USD  | buy    | 0.74567 |       2000 |  2682.14 |   0.2 | filled   |     308 |        1.0627  |
|    313 | replay-12  | ETH/USD  | sell   | 0.74568 |       2000 |  2682.13 |   0.2 | filled   |     314 |        0.01864 |
|    328 | replay-13  | BTC/USD  | buy    | 0.02359 |       2000 | 84787    |   0.2 | filled   |     329 |        0.00059 |
|    332 | replay-14  | ETH/USD  | buy    | 0.74536 |       2000 |  2683.26 |   0.2 | filled   |     333 |        0.01863 |
|    334 | replay-15  | BTC/USD  | sell   | 0.02359 |       2000 | 84787    |   0.2 | filled   |     335 |        0.00059 |
|    338 | replay-16  | ETH/USD  | sell   | 0.74536 |       2000 |  2683.25 |   0.2 | filled   |     339 |        0.01863 |
|    365 | replay-17  | BTC/USD  | buy    | 0.02359 |       2000 | 84796    |   0.2 | filled   |     366 |        0.3367  |
|    372 | replay-18  | BTC/USD  | sell   | 0.02359 |       2000 | 84796    |   0.2 | filled   |     373 |        0.00059 |
|    393 | replay-19  | BTC/USD  | buy    | 0.02359 |       2000 | 84796    |   0.2 | filled   |     394 |        0.00059 |
|    399 | replay-20  | BTC/USD  | sell   | 0.02358 |       2000 | 84800    |   0.2 | filled   |     400 |        0.00059 |
|    428 | replay-21  | BTC/USD  | buy    | 0.0236  |       2000 | 84738    |   0.2 | filled   |     429 |        2.94347 |
|    432 | replay-22  | ETH/USD  | buy    | 0.74568 |       2000 |  2682.12 |   0.2 | filled   |     433 |        0.01864 |
|    438 | replay-23  | ETH/USD  | sell   | 0.74554 |       2000 |  2682.63 |   0.2 | filled   |     439 |        0.01864 |
|    447 | replay-24  | ETH/USD  | buy    | 0.74553 |       2000 |  2682.65 |   0.2 | filled   |     448 |        0.01864 |
|    453 | replay-25  | BTC/USD  | sell   | 0.0236  |       2000 | 84762    |   0.2 | filled   |     454 |        0.00059 |
|    453 | replay-26  | ETH/USD  | sell   | 0.74558 |       2000 |  2682.47 |   0.2 | filled   |     454 |        0.01864 |
|    459 | replay-27  | BTC/USD  | buy    | 0.02359 |       2000 | 84767.1  |   0.2 | filled   |     460 |        0.59992 |
|    459 | replay-28  | ETH/USD  | buy    | 0.74558 |       2000 |  2682.48 |   0.2 | filled   |     460 |        0.01864 |
|    467 | replay-29  | ETH/USD  | sell   | 0.74543 |       2000 |  2683    |   0.2 | filled   |     468 |        0.01864 |
|    480 | replay-30  | ETH/USD  | buy    | 0.7454  |       2000 |  2683.14 |   0.2 | filled   |     481 |        0.01863 |
|    486 | replay-31  | ETH/USD  | sell   | 0.7454  |       2000 |  2683.13 |   0.2 | filled   |     487 |        0.01863 |
|    492 | replay-32  | ETH/USD  | buy    | 0.74531 |       2000 |  2683.46 |   0.2 | filled   |     493 |        1.21127 |
|    510 | replay-33  | BTC/USD  | sell   | 0.02358 |       2000 | 84802.7  |   0.2 | filled   |     511 |        0.00059 |
|    510 | replay-34  | ETH/USD  | sell   | 0.74523 |       2000 |  2683.74 |   0.2 | filled   |     511 |        0.01863 |
|    516 | replay-35  | BTC/USD  | buy    | 0.02358 |       2000 | 84805.3  |   0.2 | filled   |     517 |        0.15153 |
|    520 | replay-36  | ETH/USD  | buy    | 0.74482 |       2000 |  2685.2  |   0.2 | filled   |     521 |        0.7635  |
|    525 | replay-37  | BTC/USD  | sell   | 0.02357 |       2000 | 84849.4  |   0.2 | filled   |     526 |        0.00059 |
|    526 | replay-38  | ETH/USD  | sell   | 0.74476 |       2000 |  2685.42 |   0.2 | filled   |     527 |        0.01862 |
|    546 | replay-39  | ETH/USD  | buy    | 0.74488 |       2000 |  2685.01 |   0.2 | filled   |     547 |        0.01862 |
|    560 | replay-40  | ETH/USD  | sell   | 0.74475 |       2000 |  2685.45 |   0.2 | filled   |     561 |        0.01862 |
|    563 | replay-41  | BTC/USD  | buy    | 0.02357 |       2000 | 84842.5  |   0.2 | filled   |     564 |        0.00059 |
|    566 | replay-42  | ETH/USD  | buy    | 0.74475 |       2000 |  2685.47 |   0.2 | filled   |     567 |        0.01862 |
|    569 | replay-43  | BTC/USD  | sell   | 0.02357 |       2000 | 84842.5  |   0.2 | filled   |     570 |        0.00059 |
|    572 | replay-44  | ETH/USD  | sell   | 0.74475 |       2000 |  2685.46 |   0.2 | filled   |     573 |        0.01862 |
|    585 | replay-45  | BTC/USD  | buy    | 0.02357 |       2000 | 84842.5  |   0.2 | filled   |     586 |        0.00059 |
|    585 | replay-46  | ETH/USD  | buy    | 0.74472 |       2000 |  2685.58 |   0.2 | filled   |     586 |        0.01862 |
|    591 | replay-47  | ETH/USD  | sell   | 0.74462 |       2000 |  2685.95 |   0.2 | filled   |     592 |        0.01862 |
|    601 | replay-48  | ETH/USD  | buy    | 0.74446 |       2000 |  2686.5  |   0.2 | filled   |     602 |        0.98651 |
|    608 | replay-49  | ETH/USD  | sell   | 0.74434 |       2000 |  2686.96 |   0.2 | filled   |     609 |        0.01861 |
|    614 | replay-50  | ETH/USD  | buy    | 0.74432 |       2000 |  2687    |   0.2 | filled   |     615 |        0.01861 |
|    620 | replay-51  | ETH/USD  | sell   | 0.74408 |       2000 |  2687.9  |   0.2 | filled   |     621 |        0.0186  |
|    628 | replay-52  | BTC/USD  | sell   | 0.02356 |       2000 | 84890    |   0.2 | filled   |     629 |        0.99236 |
|    632 | replay-53  | ETH/USD  | buy    | 0.74401 |       2000 |  2688.14 |   0.2 | filled   |     633 |        0.0186  |
|    638 | replay-54  | ETH/USD  | sell   | 0.74397 |       2000 |  2688.27 |   0.2 | filled   |     639 |        0.0186  |
|    645 | replay-55  | BTC/USD  | buy    | 0.02356 |       2000 | 84881    |   0.2 | filled   |     646 |        1.43339 |
|    645 | replay-56  | ETH/USD  | buy    | 0.74377 |       2000 |  2688.99 |   0.2 | filled   |     646 |        0.9856  |
|    651 | replay-57  | BTC/USD  | sell   | 0.02356 |       2000 | 84881    |   0.2 | filled   |     652 |        0.00059 |
|    651 | replay-58  | ETH/USD  | sell   | 0.74388 |       2000 |  2688.59 |   0.2 | filled   |     652 |        0.72523 |
|    660 | replay-59  | ETH/USD  | buy    | 0.74427 |       2000 |  2687.18 |   0.2 | filled   |     661 |        0.01861 |
|    666 | replay-60  | ETH/USD  | sell   | 0.74422 |       2000 |  2687.38 |   0.2 | filled   |     667 |        0.01861 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
