# null_control [micro] seed0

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
  "equity_end": 99866.09312916882,
  "ret_bps": -13.39068708311797,
  "max_dd_bps": 14.244327807171794,
  "fills": "ReplayBroker: touch + fee_bps paid on every fill",
  "scenario": "null_control",
  "mode": "scenario"
}
```

## Microstructure and diversification by window segment

| segment       | minutes   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   entropy |   vacuum |   turbulent_frac |   time_in_mkt |   avg_pair_corr |   eff_bets_returns |   eff_n_pos |   gross_frac |   div_ratio |
|:--------------|:----------|-------------:|---------:|-----------------:|--------------:|---------------:|----------:|---------:|-----------------:|--------------:|----------------:|-------------------:|------------:|-------------:|------------:|
| 1/3           | 0-40      |       0.2791 |   0.5174 |           1.4957 |        2.0416 |         0.3959 |         0 |   0.078  |           0.2943 |        0.3264 |          0.1133 |             2.9285 |      1.4231 |       0.0247 |      1.2263 |
| 2/3           | 40-80     |       0.3957 |   0.4059 |           2.2199 |        2.9926 |         0.4133 |         0 |   0.0334 |           0.4181 |        0.2951 |          0.0482 |             2.9676 |      1.3269 |       0.0173 |      1.3623 |
| 3/3           | 80-120    |       0.3299 |   0.4559 |           2.0481 |        2.9482 |         0.365  |         0 |   0.035  |           0.3611 |        0.2618 |          0.0586 |             2.946  |      1.3778 |       0.0155 |      1.4507 |
| shock         | 60-60     |       0.4862 |   0.2479 |           2.5928 |        3.0688 |         0.4924 |         0 |   0.2952 |           0.6667 |        0      |        nan      |           nan      |    nan      |     nan      |    nan      |
| outside_shock | 0-120     |       0.3349 |   0.4598 |           1.924  |        2.687  |         0.3913 |         0 |   0.0486 |           0.3577 |        0.2946 |          0.0698 |             2.9491 |      1.3758 |       0.0186 |      1.3272 |

## Per-symbol microstructure (after warm-up)

| symbol   |   spread_bps |   qi_abs |   kinetic_energy |   temperature |   hawkes_ratio |   turbulent_frac |   time_in_mkt |
|:---------|-------------:|---------:|-----------------:|--------------:|---------------:|-----------------:|--------------:|
| BTC/USD  |       0.1829 |   0.4363 |           2.0333 |        2.7051 |         0.4124 |           0.2703 |        0.3219 |
| ETH/USD  |       0.3837 |   0.4728 |           1.7501 |        2.4179 |         0.3929 |           0.3408 |        0.2515 |
| SPY      |       0.4619 |   0.4462 |           2.1208 |        2.9575 |         0.3805 |           0.3866 |        0.3496 |

## PnL by symbol (marked at last mid)

| symbol   |   fills |   traded_notional |    fees |     cash |   net_qty |   last_mid |      pnl |   pnl_bps_of_notional |
|:---------|--------:|------------------:|--------:|---------:|----------:|-----------:|---------:|----------------------:|
| BTC/USD  |     122 |            243964 | 24.3964 | -60.6953 |        -0 |  59276.4   | -60.6953 |               -2.4879 |
| ETH/USD  |      87 |            172005 | 17.2005 | -22.5147 |        -0 |   2474.29  | -22.5147 |               -1.309  |
| SPY      |     133 |            264024 | 26.4024 | -50.6969 |         0 |    505.118 | -50.6969 |               -1.9202 |

## Fills (transactions)

|   step | order_id   | symbol   | side   |     qty |   notional |        px |   fee | status   |   cycle |   slippage_bps |
|-------:|:-----------|:---------|:-------|--------:|-----------:|----------:|------:|:---------|--------:|---------------:|
|     65 | replay-1   | ETH/USD  | buy    | 0.79926 |       2000 |  2502.31  |   0.2 | filled   |      66 |       -2.8332  |
|     73 | replay-2   | ETH/USD  | sell   | 0.7993  |       2000 |  2502.19  |   0.2 | filled   |      74 |        0.66219 |
|     85 | replay-3   | ETH/USD  | buy    | 0.79877 |       2000 |  2503.86  |   0.2 | filled   |      86 |        1.47294 |
|     91 | replay-4   | ETH/USD  | sell   | 0.79822 |       2000 |  2505.59  |   0.2 | filled   |      92 |       -2.0323  |
|     97 | replay-5   | ETH/USD  | buy    | 0.79809 |       2000 |  2505.99  |   0.2 | filled   |      98 |       -0.83246 |
|    103 | replay-6   | ETH/USD  | sell   | 0.79825 |       2000 |  2505.48  |   0.2 | filled   |     104 |        0.678   |
|    110 | replay-7   | ETH/USD  | buy    | 0.79873 |       2000 |  2503.98  |   0.2 | filled   |     111 |       -0.62921 |
|    119 | replay-8   | BTC/USD  | buy    | 0.03336 |       2000 | 59956.1   |   0.2 | filled   |     120 |        0.88714 |
|    119 | replay-9   | ETH/USD  | sell   | 0.79778 |       2000 |  2506.94  |   0.2 | filled   |     120 |       -0.46128 |
|    120 | replay-10  | SPY      | buy    | 3.99577 |       2000 |   500.53  |   0.2 | filled   |     121 |        0.45128 |
|    125 | replay-11  | ETH/USD  | buy    | 0.79762 |       2000 |  2507.45  |   0.2 | filled   |     126 |       -0.00182 |
|    126 | replay-12  | SPY      | sell   | 3.99792 |       2000 |   500.26  |   0.2 | filled   |     127 |        3.99465 |
|    127 | replay-13  | BTC/USD  | sell   | 0.03339 |       2000 | 59898.3   |   0.2 | filled   |     128 |       14.1438  |
|    132 | replay-14  | ETH/USD  | sell   | 0.79782 |       2000 |  2506.83  |   0.2 | filled   |     133 |        0.17244 |
|    134 | replay-15  | BTC/USD  | buy    | 0.03339 |       2000 | 59897     |   0.2 | filled   |     135 |        3.49436 |
|    138 | replay-16  | ETH/USD  | buy    | 0.7976  |       2000 |  2507.53  |   0.2 | filled   |     139 |       -0.45616 |
|    142 | replay-17  | SPY      | buy    | 3.99448 |       2000 |   500.691 |   0.2 | filled   |     143 |        3.85891 |
|    143 | replay-18  | BTC/USD  | sell   | 0.03341 |       2000 | 59860.4   |   0.2 | filled   |     144 |       -1.3071  |
|    146 | replay-19  | ETH/USD  | sell   | 0.79724 |       2000 |  2508.64  |   0.2 | filled   |     147 |        3.12616 |
|    148 | replay-20  | SPY      | sell   | 3.99573 |       2000 |   500.534 |   0.2 | filled   |     149 |        1.46197 |
|    149 | replay-21  | BTC/USD  | buy    | 0.03345 |       2000 | 59795.7   |   0.2 | filled   |     150 |        1.5446  |
|    152 | replay-22  | ETH/USD  | buy    | 0.79763 |       2000 |  2507.44  |   0.2 | filled   |     153 |       -3.6657  |
|    155 | replay-23  | BTC/USD  | sell   | 0.03341 |       2000 | 59855.5   |   0.2 | filled   |     156 |        5.13073 |
|    161 | replay-24  | BTC/USD  | buy    | 0.03346 |       2000 | 59772.4   |   0.2 | filled   |     162 |       -4.89164 |
|    165 | replay-25  | ETH/USD  | sell   | 0.79762 |       2000 |  2507.46  |   0.2 | filled   |     166 |       -1.45103 |
|    170 | replay-26  | BTC/USD  | sell   | 0.03343 |       2000 | 59827.6   |   0.2 | filled   |     171 |        3.86269 |
|    171 | replay-27  | ETH/USD  | buy    | 0.7982  |       2000 |  2505.65  |   0.2 | filled   |     172 |       -2.05272 |
|    177 | replay-28  | BTC/USD  | buy    | 0.0334  |       2000 | 59878.7   |   0.2 | filled   |     178 |        7.50863 |
|    177 | replay-29  | ETH/USD  | sell   | 0.79743 |       2000 |  2508.05  |   0.2 | filled   |     178 |       -2.03383 |
|    183 | replay-30  | ETH/USD  | buy    | 0.79765 |       2000 |  2507.36  |   0.2 | filled   |     184 |       -0.48157 |
|    185 | replay-31  | SPY      | buy    | 3.9883  |       2000 |   501.467 |   0.2 | filled   |     186 |       -9.99886 |
|    186 | replay-32  | BTC/USD  | sell   | 0.03337 |       2000 | 59929.2   |   0.2 | filled   |     187 |       -8.90702 |
|    191 | replay-33  | SPY      | sell   | 3.98085 |       2000 |   502.405 |   0.2 | filled   |     192 |        0.11905 |
|    193 | replay-34  | BTC/USD  | buy    | 0.03338 |       2000 | 59916     |   0.2 | filled   |     194 |        0.65294 |
|    199 | replay-35  | BTC/USD  | sell   | 0.03337 |       2000 | 59926.4   |   0.2 | filled   |     200 |        1.17924 |
|    202 | replay-36  | ETH/USD  | sell   | 0.79877 |       2000 |  2503.84  |   0.2 | filled   |     203 |        4.55443 |
|    208 | replay-37  | ETH/USD  | buy    | 0.79934 |       2000 |  2502.06  |   0.2 | filled   |     209 |       -1.52821 |
|    209 | replay-38  | BTC/USD  | buy    | 0.03337 |       2000 | 59931.7   |   0.2 | filled   |     210 |        4.96602 |
|    214 | replay-39  | ETH/USD  | sell   | 0.79883 |       2000 |  2503.67  |   0.2 | filled   |     215 |        2.77405 |
|    215 | replay-40  | BTC/USD  | sell   | 0.03336 |       2000 | 59945.4   |   0.2 | filled   |     216 |       -1.25964 |
|    220 | replay-41  | ETH/USD  | buy    | 0.79769 |       2000 |  2507.23  |   0.2 | filled   |     221 |       -0.76868 |
|    225 | replay-42  | BTC/USD  | buy    | 0.03336 |       2000 | 59956.8   |   0.2 | filled   |     226 |        0.14718 |
|    229 | replay-43  | ETH/USD  | sell   | 0.79868 |       2000 |  2504.12  |   0.2 | filled   |     230 |        5.4058  |
|    232 | replay-44  | BTC/USD  | sell   | 0.03335 |       2000 | 59967.3   |   0.2 | filled   |     233 |       -1.72439 |
|    235 | replay-45  | ETH/USD  | buy    | 0.79843 |       2000 |  2504.91  |   0.2 | filled   |     236 |       -1.3747  |
|    238 | replay-46  | BTC/USD  | buy    | 0.03338 |       2000 | 59921.2   |   0.2 | filled   |     239 |       -3.6869  |
|    244 | replay-47  | BTC/USD  | sell   | 0.03337 |       2000 | 59932.2   |   0.2 | filled   |     245 |       -3.64084 |
|    245 | replay-48  | ETH/USD  | sell   | 0.79876 |       2000 |  2503.89  |   0.2 | filled   |     246 |        1.0165  |
|    251 | replay-49  | ETH/USD  | buy    | 0.79874 |       2000 |  2503.95  |   0.2 | filled   |     252 |        1.36247 |
|    251 | replay-50  | SPY      | buy    | 3.97789 |       2000 |   502.779 |   0.2 | filled   |     252 |       -4.20176 |
|    257 | replay-51  | SPY      | sell   | 3.97654 |       2000 |   502.95  |   0.2 | filled   |     258 |        4.35734 |
|    259 | replay-52  | BTC/USD  | buy    | 0.03336 |       2000 | 59953.2   |   0.2 | filled   |     260 |        3.3786  |
|    265 | replay-53  | BTC/USD  | sell   | 0.03335 |       2000 | 59971.8   |   0.2 | filled   |     266 |       -0.4431  |
|    265 | replay-54  | ETH/USD  | sell   | 0.79867 |       2000 |  2504.18  |   0.2 | filled   |     266 |        0.29955 |
|    271 | replay-55  | BTC/USD  | buy    | 0.03333 |       2000 | 60008.1   |   0.2 | filled   |     272 |       -1.4581  |
|    271 | replay-56  | ETH/USD  | buy    | 0.79914 |       2000 |  2502.7   |   0.2 | filled   |     272 |        1.14739 |
|    275 | replay-57  | SPY      | buy    | 3.95788 |       2000 |   505.321 |   0.2 | filled   |     276 |        9.49094 |
|    277 | replay-58  | BTC/USD  | sell   | 0.03334 |       2000 | 59979.7   |   0.2 | filled   |     278 |       -0.20797 |
|    281 | replay-59  | SPY      | sell   | 3.94747 |       2000 |   506.653 |   0.2 | filled   |     282 |       -0.72445 |
|    284 | replay-60  | BTC/USD  | buy    | 0.03335 |       2000 | 59968.4   |   0.2 | filled   |     285 |       -2.70477 |

![micro_BTCUSD.png](micro_BTCUSD.png)
![micro_ETHUSD.png](micro_ETHUSD.png)
![micro_SPY.png](micro_SPY.png)
![equity.png](equity.png)
![diversification.png](diversification.png)
![corr_heatmaps.png](corr_heatmaps.png)
