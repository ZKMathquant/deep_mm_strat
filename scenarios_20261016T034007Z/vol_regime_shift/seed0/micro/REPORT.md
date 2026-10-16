# vol_regime_shift [micro] seed0

```json
{
  "variant": "micro",
  "symbols": [
    "BTC/USD",
    "ETH/USD",
    "SPY"
  ],
  "cycles": 1440,
  "n_orders": 339,
  "equity_start": 100000.0,
  "equity_end": 99804.23305199709,
  "ret_bps": -19.576694800291783,
  "max_dd_bps": 25.807438075768008,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "vol_regime_shift",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2806 |   0.5174 |           1.6521 |        2.258  |         0.3535 |         0 |   0.078  |           0.2943 |        0.3264 |          0.1181 |             2.9252 |      1.4231 |       0.0247 |      1.2263 |
| 2/3           | 40-80     |       0.5868 |   0.4059 |           3.4725 |        4.1276 |         0.6263 |         0 |   0.0334 |           0.5347 |        0.2951 |          0.0339 |             2.964  |      1.3269 |       0.0172 |      1.3736 |
| 3/3           | 80-120    |       0.6623 |   0.4559 |           4.6194 |        5.7159 |         0.3877 |         0 |   0.035  |           0.3611 |        0.2618 |          0.0277 |             2.9547 |      1.3778 |       0.0155 |      1.467  |
| shock         | 60-120    |       0.7015 |   0.4396 |           4.7    |        5.6663 |         0.5378 |         0 |   0.017  |           0.4452 |        0.2654 |          0.0198 |             2.9608 |      1.3333 |       0.0154 |      1.4612 |
| outside_shock | 0-60      |       0.3179 |   0.4798 |           1.7942 |        2.4092 |         0.3738 |         0 |   0.0806 |           0.3482 |        0.3236 |          0.0964 |             2.9372 |      1.4125 |       0.0226 |      1.2576 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.3176 |   0.4363 |           3.4246 |        4.1189 |         0.501  |           0.3176 |        0.3219 |
| ETH/USD  |       0.562  |   0.4728 |           3.0947 |        3.8342 |         0.4402 |           0.3823 |        0.2515 |
| SPY      |       0.6983 |   0.4462 |           3.4996 |        4.4042 |         0.4534 |           0.4201 |        0.3496 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |    fees |      cash |   net_qty |   last_mid |       pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|--------:|----------:|----------:|-----------:|----------:|----------------------:|
| BTC/USD  |     122 |            243853 | 24.3853 | -171.233  |         0 |  56428.6   | -171.233  |               -7.022  |
| ETH/USD  |      87 |            172034 | 17.2034 |   16.9828 |         0 |   2462.25  |   16.9828 |                0.9872 |
| SPY      |     133 |            264015 | 26.4015 |  -41.5172 |         0 |    502.615 |  -41.5172 |               -1.5725 |

## Fills (transactions)

|   step | order_id   | symbol   | side   |     qty |   notional |        px |   fee | status   |   cycle |   slippage_bps |
|-------:|:-----------|:---------|:-------|--------:|-----------:|----------:|------:|:---------|--------:|---------------:|
|     65 | replay-1   | ETH/USD  | buy    | 0.79628 |       2000 |  2511.69  |   0.2 | filled   |      66 |       -2.12682 |
|     73 | replay-2   | ETH/USD  | sell   | 0.79581 |       2000 |  2513.15  |   0.2 | filled   |      74 |       -0.13455 |
|     85 | replay-3   | ETH/USD  | buy    | 0.79466 |       2000 |  2516.81  |   0.2 | filled   |      86 |        2.06486 |
|     91 | replay-4   | ETH/USD  | sell   | 0.79378 |       2000 |  2519.6   |   0.2 | filled   |      92 |       -2.92317 |
|     97 | replay-5   | ETH/USD  | buy    | 0.7933  |       2000 |  2521.11  |   0.2 | filled   |      98 |       -0.13588 |
|    103 | replay-6   | ETH/USD  | sell   | 0.79317 |       2000 |  2521.51  |   0.2 | filled   |     104 |        0.08457 |
|    110 | replay-7   | ETH/USD  | buy    | 0.79332 |       2000 |  2521.04  |   0.2 | filled   |     111 |       -0.03326 |
|    119 | replay-8   | BTC/USD  | buy    | 0.03389 |       2000 | 59010.3   |   0.2 | filled   |     120 |        0.88045 |
|    119 | replay-9   | ETH/USD  | sell   | 0.79192 |       2000 |  2525.51  |   0.2 | filled   |     120 |       -1.15926 |
|    120 | replay-10  | SPY      | buy    | 4.07384 |       2000 |   490.938 |   0.2 | filled   |     121 |        0.65318 |
|    125 | replay-11  | ETH/USD  | buy    | 0.79134 |       2000 |  2527.34  |   0.2 | filled   |     126 |        0.98284 |
|    126 | replay-12  | SPY      | sell   | 4.07535 |       2000 |   490.755 |   0.2 | filled   |     127 |        3.54336 |
|    127 | replay-13  | BTC/USD  | sell   | 0.03393 |       2000 | 58953.4   |   0.2 | filled   |     128 |       14.1209  |
|    132 | replay-14  | ETH/USD  | sell   | 0.79102 |       2000 |  2528.39  |   0.2 | filled   |     133 |       -0.82114 |
|    134 | replay-15  | BTC/USD  | buy    | 0.03393 |       2000 | 58952.3   |   0.2 | filled   |     135 |        3.50816 |
|    138 | replay-16  | ETH/USD  | buy    | 0.79032 |       2000 |  2530.62  |   0.2 | filled   |     139 |        0.71502 |
|    142 | replay-17  | SPY      | buy    | 4.07167 |       2000 |   491.198 |   0.2 | filled   |     143 |        4.03043 |
|    143 | replay-18  | BTC/USD  | sell   | 0.03395 |       2000 | 58916     |   0.2 | filled   |     144 |       -1.27869 |
|    146 | replay-19  | ETH/USD  | sell   | 0.78923 |       2000 |  2534.11  |   0.2 | filled   |     147 |        1.92769 |
|    148 | replay-20  | SPY      | sell   | 4.07238 |       2000 |   491.113 |   0.2 | filled   |     149 |        0.96997 |
|    149 | replay-21  | BTC/USD  | buy    | 0.03398 |       2000 | 58852.4   |   0.2 | filled   |     150 |        1.54996 |
|    152 | replay-22  | ETH/USD  | buy    | 0.78901 |       2000 |  2534.83  |   0.2 | filled   |     153 |       -2.35202 |
|    155 | replay-23  | BTC/USD  | sell   | 0.03395 |       2000 | 58911.3   |   0.2 | filled   |     156 |        5.10142 |
|    161 | replay-24  | BTC/USD  | buy    | 0.034   |       2000 | 58829.6   |   0.2 | filled   |     162 |       -4.87972 |
|    165 | replay-25  | ETH/USD  | sell   | 0.7876  |       2000 |  2539.35  |   0.2 | filled   |     166 |       -2.71311 |
|    170 | replay-26  | BTC/USD  | sell   | 0.03397 |       2000 | 58883.9   |   0.2 | filled   |     171 |        3.85881 |
|    171 | replay-27  | ETH/USD  | buy    | 0.78743 |       2000 |  2539.92  |   0.2 | filled   |     172 |       -0.3506  |
|    177 | replay-28  | BTC/USD  | buy    | 0.03394 |       2000 | 58934.4   |   0.2 | filled   |     178 |        7.52551 |
|    177 | replay-29  | ETH/USD  | sell   | 0.78584 |       2000 |  2545.05  |   0.2 | filled   |     178 |       -3.88647 |
|    183 | replay-30  | ETH/USD  | buy    | 0.78523 |       2000 |  2547.03  |   0.2 | filled   |     184 |        1.19256 |
|    185 | replay-31  | SPY      | buy    | 4.06452 |       2000 |   492.063 |   0.2 | filled   |     186 |       -9.9938  |
|    186 | replay-32  | BTC/USD  | sell   | 0.03391 |       2000 | 58984     |   0.2 | filled   |     187 |       -8.931   |
|    191 | replay-33  | SPY      | sell   | 4.05693 |       2000 |   492.984 |   0.2 | filled   |     192 |        0.10383 |
|    193 | replay-34  | BTC/USD  | buy    | 0.03389 |       2000 | 59006.9   |   0.2 | filled   |     194 |        1.59653 |
|    199 | replay-35  | BTC/USD  | sell   | 0.03387 |       2000 | 59042.1   |   0.2 | filled   |     200 |        0.52919 |
|    202 | replay-36  | ETH/USD  | sell   | 0.78372 |       2000 |  2551.94  |   0.2 | filled   |     203 |        2.92963 |
|    208 | replay-37  | ETH/USD  | buy    | 0.78353 |       2000 |  2552.53  |   0.2 | filled   |     209 |       -0.03759 |
|    209 | replay-38  | BTC/USD  | buy    | 0.03385 |       2000 | 59080.8   |   0.2 | filled   |     210 |        5.43889 |
|    214 | replay-39  | ETH/USD  | sell   | 0.78234 |       2000 |  2556.43  |   0.2 | filled   |     215 |        1.44934 |
|    215 | replay-40  | BTC/USD  | sell   | 0.03384 |       2000 | 59096.1   |   0.2 | filled   |     216 |       -1.057   |
|    220 | replay-41  | ETH/USD  | buy    | 0.78056 |       2000 |  2562.25  |   0.2 | filled   |     221 |        0.71055 |
|    225 | replay-42  | BTC/USD  | buy    | 0.03384 |       2000 | 59098.7   |   0.2 | filled   |     226 |        0.1272  |
|    229 | replay-43  | ETH/USD  | sell   | 0.78045 |       2000 |  2562.62  |   0.2 | filled   |     230 |        3.93826 |
|    232 | replay-44  | BTC/USD  | sell   | 0.03384 |       2000 | 59105.1   |   0.2 | filled   |     233 |       -1.64523 |
|    235 | replay-45  | ETH/USD  | buy    | 0.77949 |       2000 |  2565.77  |   0.2 | filled   |     236 |        0.19158 |
|    238 | replay-46  | BTC/USD  | buy    | 0.03386 |       2000 | 59060.4   |   0.2 | filled   |     239 |       -3.52077 |
|    244 | replay-47  | BTC/USD  | sell   | 0.03386 |       2000 | 59067.7   |   0.2 | filled   |     245 |       -3.58059 |
|    245 | replay-48  | ETH/USD  | sell   | 0.77853 |       2000 |  2568.93  |   0.2 | filled   |     246 |       -0.66779 |
|    251 | replay-49  | ETH/USD  | buy    | 0.77781 |       2000 |  2571.31  |   0.2 | filled   |     252 |        2.78466 |
|    251 | replay-50  | SPY      | buy    | 4.05392 |       2000 |   493.35  |   0.2 | filled   |     252 |       -4.18026 |
|    257 | replay-51  | SPY      | sell   | 4.05256 |       2000 |   493.515 |   0.2 | filled   |     258 |        4.44279 |
|    259 | replay-52  | BTC/USD  | buy    | 0.03385 |       2000 | 59076.6   |   0.2 | filled   |     260 |        3.38974 |
|    265 | replay-53  | BTC/USD  | sell   | 0.03385 |       2000 | 59086.6   |   0.2 | filled   |     266 |        0.07083 |
|    265 | replay-54  | ETH/USD  | sell   | 0.77615 |       2000 |  2576.82  |   0.2 | filled   |     266 |       -1.28087 |
|    271 | replay-55  | BTC/USD  | buy    | 0.03384 |       2000 | 59103.4   |   0.2 | filled   |     272 |       -1.75195 |
|    271 | replay-56  | ETH/USD  | buy    | 0.77586 |       2000 |  2577.77  |   0.2 | filled   |     272 |        2.59676 |
|    275 | replay-57  | SPY      | buy    | 4.03349 |       2000 |   495.848 |   0.2 | filled   |     276 |        9.47071 |
|    277 | replay-58  | BTC/USD  | sell   | 0.03386 |       2000 | 59070.3   |   0.2 | filled   |     278 |       -0.09707 |
|    281 | replay-59  | SPY      | sell   | 4.02289 |       2000 |   497.155 |   0.2 | filled   |     282 |       -0.84387 |
|    284 | replay-60  | BTC/USD  | buy    | 0.03387 |       2000 | 59057.6   |   0.2 | filled   |     285 |       -2.90722 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
