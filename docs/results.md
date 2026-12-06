# stUSDS: buying 500,000 USDS of shares

Each row is an alternative entry in one episode: 500,000 USDS borrowed on Aave buys stUSDS on Curve, and the shares are redeemed from the vault at the common exit, 30 November 2026 at 20:09:59 UTC. Figures in USDS. Only the stress table adds extra costs.

Profit splits into the discount captured at the entry NAV, NAV growth while holding, and interest. The last two columns come from an on-chain search over Curve quotes: the budget with the highest profit, and the largest budget that still breaks even.

| Entry UTC | Shares | Discount to NAV | Discount captured | NAV growth | Interest | Profit | Return | Best budget → profit | Largest profitable budget |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11-18T11:58:59 | 461,262 | 0.219% | +1,098.90 | +6,062.69 | 946.36 | +6,215.23 | 1.243% | 1,453,722 → +13,347.28 | 1,758,021 |
| 2026-11-23T13:59:59 | 471,120 | 2.694% | +13,842.11 | +4,159.07 | 558.79 | +17,442.39 | 3.488% | 1,755,903 → +24,646.36 | 2,184,477 |
| 2026-11-29T17:59:59 | 457,554 | 0.493% | +2,475.40 | +608.94 | 84.02 | +3,000.32 | 0.600% | 639,601 → +3,053.12 | 1,190,586 |
| 2026-11-30T14:26:59 | 457,497 | 0.574% | +2,888.86 | +133.08 | 18.36 | +3,003.59 | 0.601% | 504,574 → +3,003.65 | 1,184,996 |
| 2026-11-30T14:29:59 | 457,031 | 0.473% | +2,378.49 | +131.78 | 18.19 | +2,492.08 | 0.498% | 486,433 → +2,492.61 | 1,146,974 |
| 2026-11-30T14:34:59 | 456,808 | 0.425% | +2,134.98 | +129.78 | 17.93 | +2,246.83 | 0.449% | 475,532 → +2,248.53 | 1,124,410 |
| 2026-11-30T14:39:59 | 455,974 | 0.243% | +1,220.17 | +127.61 | 17.66 | +1,330.12 | 0.266% | 420,522 → +1,347.82 | 998,209 |
| 2026-11-30T14:44:59 | 455,500 | 0.140% | +701.18 | +125.55 | 17.39 | +809.34 | 0.162% | 368,815 → +857.00 | 871,644 |
| 2026-11-30T14:59:59 | 455,289 | 0.095% | +474.76 | +119.70 | 16.59 | +577.87 | 0.116% | 336,651 → +651.63 | 791,957 |
| 2026-11-30T15:59:59 | 455,478 | 0.141% | +705.53 | +96.57 | 13.38 | +788.72 | 0.158% | 361,139 → +842.60 | 864,096 |
| 2026-11-30T17:52:59 | 454,775 | -0.005% | -23.99 | +52.84 | 7.33 | +21.53 | 0.004% | 223,654 → +237.95 | 513,270 |
| 2026-11-30T17:53:23 | 454,150 | -0.142% | -710.37 | +52.62 | 7.31 | -665.06 | -0.133% | 38,190 → +5.15 | 78,043 |
| 2026-11-30T20:05:23 | 453,997 | -0.166% | -828.26 | +1.77 | 0.25 | -826.74 | -0.165% | none | none |

## Best entry time in hindsight

Every hour from 18 November to the exit, at three budgets. The best hour is an upper bound that no rule could be sure to hit. Hourly readings fall between the snapshots above, so the first hour after the announcement is about 20 minutes later than the 14:29:59 snapshot.

| Budget | Best hour (UTC) | Profit | Discount | Best hour after the announcement | Profit |
|---:|:---|---:|---:|:---|---:|
| 300,000 | 2026-11-22T15:17 | +17,715.55 | 4.83% | 2026-11-30T15:49 | +832.50 |
| 500,000 | 2026-11-22T15:17 | +20,237.46 | 3.13% | 2026-11-30T15:49 | +792.03 |
| 1,000,000 | 2026-11-22T15:17 | +24,537.12 | 1.63% | 2026-11-30T15:49 | -1,010.37 |

## Best hour of each day at 500,000 USDS

| Day | Best hour (UTC) | Profit | Discount |
|:---|:---|---:|---:|
| 2026-11-18 | 15:59 | +6,612.99 | 0.30% |
| 2026-11-19 | 18:03 | +12,371.01 | 1.46% |
| 2026-11-20 | 09:05 | +14,483.42 | 1.89% |
| 2026-11-21 | 18:13 | +19,315.24 | 2.89% |
| 2026-11-22 | 15:17 | +20,237.46 | 3.13% |
| 2026-11-23 | 11:20 | +19,970.81 | 3.16% |
| 2026-11-24 | 12:24 | +14,606.46 | 2.25% |
| 2026-11-25 | 16:29 | +12,626.42 | 1.98% |
| 2026-11-26 | 04:31 | +7,720.60 | 1.08% |
| 2026-11-27 | 06:37 | +4,105.00 | 0.48% |
| 2026-11-28 | 01:41 | +3,566.55 | 0.44% |
| 2026-11-29 | 05:44 | +3,491.69 | 0.54% |
| 2026-11-30 | 08:48 | +3,625.28 | 0.67% |

## Fixed budgets at 14:29:59 UTC

Discount measures the quoted purchase price below the vault's value per share at entry. Return uses principal as denominator. Curve P&L sells the shares back on Curve at the exit.

| Principal | Discount | Shares | Vault proceeds | Interest | Vault P&L | Return | Curve P&L |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 2.644% | 9,344.38 | 10,274.23 | 0.36 | +273.87 | 2.739% | +252.32 |
| 25,000 | 2.371% | 23,295.73 | 25,613.87 | 0.91 | +612.96 | 2.452% | +557.57 |
| 50,000 | 2.018% | 46,423.83 | 51,043.43 | 1.82 | +1,041.61 | 2.083% | +925.42 |
| 100,000 | 1.545% | 92,401.52 | 101,596.32 | 3.64 | +1,592.68 | 1.593% | +1,335.50 |
| 250,000 | 0.879% | 229,451.02 | 252,283.51 | 9.10 | +2,274.41 | 0.910% | +1,342.09 |
| 500,000 | 0.473% | 457,031.45 | 502,510.28 | 18.19 | +2,492.08 | 0.498% | -5,716.29 |

## Downside on 500,000 USDS at 14:29:59 UTC

Assume 20 bps of extra friction on principal and 50 USDS of fixed costs. Apply the haircut to vault proceeds. Hold time and debt cost stay fixed. Each hurdle pairs its loss with the zero-haircut gain.

| Proceeds haircut | P&L | Break-even probability of full payment |
|---:|---:|---:|
| 0% | +1,442.08 | n/a |
| 2% | -8,608.12 | 85.65% |
| 5% | -23,683.43 | 94.26% |
| 10% | -48,808.95 | 97.13% |
| 25% | -124,185.49 | 98.85% |
| 100% | -501,068.19 | 99.71% |

## Raw observations

Vault spare cash is the limit `maxWithdraw` applies to every holder: share value less outstanding loan debt and auction debt. The model's vault exit must fit inside it. The Curve pool's own limit is also capped by the shares it holds, so after repayment it shows the pool's balance rather than the vault's cash. Pool stUSDS is what Curve could sell. Each link opens the Ethereum block.

| Block | UTC | USDS per share | Vault spare cash (USDS) | Curve pool's limit (USDS) | Pool stUSDS | Discount at 500,000 USDS |
|---:|:---|---:|---:|---:|---:|---:|
| [26441798](https://eth.blockscout.com/block/26441798) | 2026-11-18T11:58:59 | 1.086365 | 0.0000 | 0.0000 | 1,659,283 | 0.219% |
| [26478290](https://eth.blockscout.com/block/26478290) | 2026-11-23T13:59:59 | 1.090681 | 0.0056 | 0.0056 | 2,029,859 | 2.694% |
| [26522569](https://eth.blockscout.com/block/26522569) | 2026-11-29T17:59:59 | 1.098178 | 0.0000 | 0.0000 | 1,195,785 | 0.493% |
| [26528685](https://eth.blockscout.com/block/26528685) | 2026-11-30T14:26:59 | 1.099218 | 0.0000 | 0.0000 | 1,206,048 | 0.574% |
| [26528700](https://eth.blockscout.com/block/26528700) | 2026-11-30T14:29:59 | 1.099221 | 0.0000 | 0.0000 | 1,192,134 | 0.473% |
| [26528725](https://eth.blockscout.com/block/26528725) | 2026-11-30T14:34:59 | 1.099225 | 0.0000 | 0.0000 | 1,184,108 | 0.425% |
| [26528750](https://eth.blockscout.com/block/26528750) | 2026-11-30T14:39:59 | 1.099229 | 0.0000 | 0.0000 | 1,140,829 | 0.243% |
| [26528775](https://eth.blockscout.com/block/26528775) | 2026-11-30T14:44:59 | 1.099234 | 0.0000 | 0.0000 | 1,099,162 | 0.140% |
| [26528850](https://eth.blockscout.com/block/26528850) | 2026-11-30T14:59:59 | 1.099246 | 0.0000 | 0.0000 | 1,073,842 | 0.095% |
| [26529148](https://eth.blockscout.com/block/26529148) | 2026-11-30T15:59:59 | 1.099297 | 0.0000 | 0.0000 | 1,100,032 | 0.141% |
| [26529713](https://eth.blockscout.com/block/26529713) | 2026-11-30T17:52:59 | 1.099393 | 0.0000 | 0.0000 | 993,459 | -0.005% |
| [26529715](https://eth.blockscout.com/block/26529715) | 2026-11-30T17:53:23 | 1.099393 | 0.0000 | 0.0000 | 828,535 | -0.142% |
| [26530371](https://eth.blockscout.com/block/26530371) | 2026-11-30T20:05:23 | 1.099505 | 36,823,283.5898 | 881,699.7833 | 801,906 | -0.166% |
| [26530394](https://eth.blockscout.com/block/26530394) | 2026-11-30T20:09:59 | 1.099509 | 26,384,048.2703 | 881,702.9121 | 801,906 | -0.166% |
| [26531000](https://eth.blockscout.com/block/26531000) | 2026-11-30T22:11:11 | 1.099612 | 21,965,170.5559 | 861,684.5002 | 783,626 | -0.172% |
| [26535122](https://eth.blockscout.com/block/26535122) | 2026-12-01T11:59:59 | 1.100315 | 66,558,587.7776 | 820,529.1424 | 745,722 | -0.196% |
