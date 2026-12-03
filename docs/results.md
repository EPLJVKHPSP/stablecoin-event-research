# Buying 50,000 stUSDS

Hold 50,000 stUSDS constant. Each entry requires a different amount of USDS. The model gives no credit for sub-cent residual shares.

Each row describes an alternative decision in one episode. Figures in USDS. The common exit is 30 November 2026 at 20:09:59 UTC. All modeled trades include the historical USDS borrowing index. Only the stress table includes incremental costs.

| Entry UTC | Cost (USDS) | Discount to NAV | Interest | Vault P&L | Curve P&L |
|:---|---:|---:|---:|---:|---:|
| 2026-11-18T11:58:59 | 53,979.49 | 0.624% | 102.17 | +893.80 | +767.65 |
| 2026-11-23T13:59:59 | 48,045.45 | 11.898% | 53.69 | +6,876.31 | +6,750.16 |
| 2026-11-29T17:59:59 | 53,773.97 | 2.067% | 9.04 | +1,192.45 | +1,066.30 |
| 2026-11-30T14:26:59 | 53,605.32 | 2.466% | 1.97 | +1,368.17 | +1,242.02 |
| 2026-11-30T14:29:59 | 53,876.94 | 1.972% | 1.96 | +1,096.56 | +970.41 |
| 2026-11-30T14:34:59 | 54,000.69 | 1.748% | 1.94 | +972.83 | +846.68 |
| 2026-11-30T14:39:59 | 54,423.43 | 0.979% | 1.92 | +550.11 | +423.96 |
| 2026-11-30T14:44:59 | 54,626.97 | 0.609% | 1.90 | +346.59 | +220.44 |
| 2026-11-30T14:59:59 | 54,705.76 | 0.467% | 1.82 | +267.88 | +141.73 |
| 2026-11-30T15:59:59 | 54,628.74 | 0.612% | 1.46 | +345.26 | +219.11 |
| 2026-11-30T17:52:59 | 54,856.31 | 0.206% | 0.80 | +118.34 | -7.81 |
| 2026-11-30T17:53:23 | 54,970.44 | -0.001% | 0.80 | +4.22 | -121.94 |
| 2026-11-30T20:05:23 | 54,986.92 | -0.021% | 0.03 | -11.49 | -137.64 |

## Capacity check with different USDS budgets

Entry at 14:29:59 UTC. Discount measures the quoted purchase price below the vault's accounting value per share at entry. Return uses principal as denominator.

| Principal | Discount | Shares | Vault proceeds | Interest | Vault P&L | Return | Curve P&L |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 2.644% | 9,344.38 | 10,274.23 | 0.36 | +273.87 | 2.739% | +252.32 |
| 25,000 | 2.371% | 23,295.73 | 25,613.87 | 0.91 | +612.96 | 2.452% | +557.57 |
| 50,000 | 2.018% | 46,423.83 | 51,043.43 | 1.82 | +1,041.61 | 2.083% | +925.42 |
| 100,000 | 1.545% | 92,401.52 | 101,596.32 | 3.64 | +1,592.68 | 1.593% | +1,335.50 |
| 250,000 | 0.879% | 229,451.02 | 252,283.51 | 9.10 | +2,274.41 | 0.910% | +1,342.09 |
| 500,000 | 0.473% | 457,031.45 | 502,510.28 | 18.19 | +2,492.08 | 0.498% | -5,716.29 |

## Vault P&L by USDS budget and delay

Delay starts at Sky’s public post. All blocks below precede the common exit. A later quote can improve. The snapshots do not identify the last profitable block.

| UTC | Delay (s) | 10,000 | 25,000 | 50,000 | 100,000 | 250,000 | 500,000 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 14:29:59 | 61 | +274 | +613 | +1,042 | +1,593 | +2,274 | +2,492 |
| 14:34:59 | 361 | +239 | +539 | +922 | +1,422 | +2,053 | +2,247 |
| 14:39:59 | 661 | +128 | +293 | +516 | +827 | +1,244 | +1,330 |
| 14:44:59 | 961 | +78 | +181 | +324 | +529 | +809 | +809 |
| 14:59:59 | 1,861 | +59 | +139 | +250 | +411 | +627 | +578 |
| 15:59:59 | 5,461 | +78 | +181 | +322 | +526 | +800 | +789 |
| 17:52:59 | 12,241 | +26 | +61 | +110 | +179 | +236 | +22 |
| 17:53:23 | 12,265 | +2 | +5 | +5 | -7 | -126 | -665 |

## Downside on 50,000 stUSDS at 14:29:59 UTC

Assume 20 bps of extra friction on principal and 50 USDS of fixed costs. Apply the haircut to vault proceeds. Hold time and debt cost stay fixed. Each hurdle pairs its loss with the zero-haircut gain.

| Proceeds haircut | P&L | Break-even probability of full payment |
|---:|---:|---:|
| 0% | +938.80 | n/a |
| 2% | -160.70 | 14.62% |
| 5% | -1,809.97 | 65.85% |
| 10% | -4,558.74 | 82.92% |
| 25% | -12,805.06 | 93.17% |
| 100% | -54,036.65 | 98.29% |

## Raw observations

The pool’s withdrawal limit is a capacity proxy for an existing holder. A zero value rules out the modeled vault exit at that snapshot. Each link opens the Ethereum block.

| Block | UTC | USDS per share | Holder limit (USDS) | Discount for 50,000 stUSDS |
|---:|:---|---:|---:|---:|
| [26441798](https://eth.blockscout.com/block/26441798) | 2026-11-18T11:58:59 | 1.086365 | 0.0000 | 0.624% |
| [26478290](https://eth.blockscout.com/block/26478290) | 2026-11-23T13:59:59 | 1.090681 | 0.0056 | 11.898% |
| [26522569](https://eth.blockscout.com/block/26522569) | 2026-11-29T17:59:59 | 1.098178 | 0.0000 | 2.067% |
| [26528685](https://eth.blockscout.com/block/26528685) | 2026-11-30T14:26:59 | 1.099218 | 0.0000 | 2.466% |
| [26528700](https://eth.blockscout.com/block/26528700) | 2026-11-30T14:29:59 | 1.099221 | 0.0000 | 1.972% |
| [26528725](https://eth.blockscout.com/block/26528725) | 2026-11-30T14:34:59 | 1.099225 | 0.0000 | 1.748% |
| [26528750](https://eth.blockscout.com/block/26528750) | 2026-11-30T14:39:59 | 1.099229 | 0.0000 | 0.979% |
| [26528775](https://eth.blockscout.com/block/26528775) | 2026-11-30T14:44:59 | 1.099234 | 0.0000 | 0.609% |
| [26528850](https://eth.blockscout.com/block/26528850) | 2026-11-30T14:59:59 | 1.099246 | 0.0000 | 0.467% |
| [26529148](https://eth.blockscout.com/block/26529148) | 2026-11-30T15:59:59 | 1.099297 | 0.0000 | 0.612% |
| [26529713](https://eth.blockscout.com/block/26529713) | 2026-11-30T17:52:59 | 1.099393 | 0.0000 | 0.206% |
| [26529715](https://eth.blockscout.com/block/26529715) | 2026-11-30T17:53:23 | 1.099393 | 0.0000 | -0.001% |
| [26530371](https://eth.blockscout.com/block/26530371) | 2026-11-30T20:05:23 | 1.099505 | 881,699.7833 | -0.021% |
| [26530394](https://eth.blockscout.com/block/26530394) | 2026-11-30T20:09:59 | 1.099509 | 881,702.9121 | -0.021% |
| [26531000](https://eth.blockscout.com/block/26531000) | 2026-11-30T22:11:11 | 1.099612 | 861,684.5002 | -0.022% |
| [26535122](https://eth.blockscout.com/block/26535122) | 2026-12-01T11:59:59 | 1.100315 | 820,529.1424 | -0.033% |
