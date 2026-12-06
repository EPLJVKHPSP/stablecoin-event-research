# crvUSD: below-peg events and the signals before them

Every figure comes from Ethereum archive reads in [data/crvusd.json](../data/crvusd.json). Price is the USDC received for selling 10,000 crvUSD in the crvUSD/USDC PegKeeper pool, read about every hour. Signals are read about every six hours. Each window opens about a week before the shock.

## Events

Trade rule, fixed in advance: buy at the first hourly reading at or below 0.99, sell at the first later reading at or above 0.9975, both in the same pool, with the purchase financed at Aave's rate for the stablecoin spent. The headline trade spends 1,000,000 USDT. The size search finds the budget with the highest profit and the largest budget that still breaks even.

| Event | Low | Low at (UTC) | High | Hours at or below 0.99 | Entry → exit (UTC) | 1,000,000 USDT | Best budget, USDT pool | Best budget, USDC pool |
|:---|---:|:---|---:|---:|:---|---:|---:|---:|
| 2023-08 Vyper exploit | 0.9959 | 2023-08-02T00:41 | 1.0002 | 0 | no entry | | | |
| 2024-06 UwU Lend liquidations | 0.9953 | 2024-06-10T16:59 | 1.1375 | 0 | no entry | | | |
| 2025-06 Resupply exploit | 0.9997 | 2025-06-26T07:05 | 1.0001 | 0 | no entry | | | |
| 2026-02 pressure | 0.9814 | 2026-02-06T00:32 | 0.9998 | 11 | 2026-01-31T18:44 → 2026-02-02T14:59 | +10,927.24 | 1,738,719 → +12,598.09 (up to 3,451,025) | 1,553,333 → +9,277.92 (up to 3,101,754) |
| 2026-10 USDC-pool dip | 0.9960 | 2026-10-29T21:35 | 0.9994 | 0 | no entry | | | |

## 2026-02 pressure: best entry time in hindsight

Every hourly entry before the rule's exit, sold at that exit. The best hour is an upper bound that no rule could be sure to hit.

| Pool | Budget | Rule entry profit | Best hour (UTC) | Best-hour profit |
|:---|---:|---:|:---|---:|
| USDC | 300,000 | +3,748.21 | 2026-01-31T18:44 | +3,748.21 |
| USDC | 500,000 | +5,545.74 | 2026-01-31T18:44 | +5,545.74 |
| USDC | 1,000,000 | +8,322.31 | 2026-01-31T18:44 | +8,322.31 |
| USDT | 300,000 | +5,023.74 | 2026-01-31T18:44 | +5,023.74 |
| USDT | 500,000 | +7,343.62 | 2026-01-31T18:44 | +7,343.62 |
| USDT | 1,000,000 | +10,927.24 | 2026-01-31T18:44 | +10,927.24 |

## Spot checks

Short windows read every few minutes in both main PegKeeper pools, to test claims the hourly readings cannot settle.

| Claim | Window (UTC) | Readings | Lowest, USDC pool | Lowest, USDT pool |
|:---|:---|---:|:---|:---|
| Pharos case study: crvUSD fell to roughly $0.968, a ~3.2% deviation | 2025-06-25T18:00 → 2025-06-27T06:00 | 430 | 0.9994 at 2025-06-26T08:24 | 0.9989 at 2025-06-26T08:24 |
| CoinMarketCap all-time low of $0.9547 on 5 Dec 2025 (read 6 Dec 2026) | 2025-12-04T00:00 → 2025-12-06T12:00 | 696 | 0.9998 at 2025-12-05T16:33 | 0.9993 at 2025-12-04T19:27 |
| Hourly readings show a dip in the crvUSD/USDC pool on 29 Oct 2026 | 2026-10-29T20:30 → 2026-10-29T22:30 | 40 | 0.9852 at 2026-10-29T21:09 | 0.9996 at 2026-10-29T22:09 |

## Now: 2026-12-06T15:09 UTC, block 26,571,960

PegKeeper crvUSD: 0. USDC pool crvUSD share: 89%. USDT pool crvUSD share: 88%. Borrow rate: 9.6%.

| PegKeeper pool | Per crvUSD selling 10,000 | Per crvUSD selling 1,000,000 |
|:---|---:|---:|
| USDC | 0.9947 | 0.8504 |
| USDT | 0.9954 | 0.6059 |
| pyUSD | 0.9947 | 0.9931 |
| frxUSD | 0.9948 | 0.8224 |

## Signals before each event

Readings at fixed lead times before the rule's entry, or before the window's lowest price when the rule never entered. PegKeepers defend a below-peg price only by withdrawing crvUSD they deposited earlier, so an empty PegKeeper has nothing left to defend with.

| Event | Hours before | UTC | PegKeeper crvUSD | USDC pool crvUSD share | Borrow rate | Total debt (crvUSD) | BTC | ETH |
|:---|---:|:---|---:|---:|---:|---:|---:|---:|
| 2023-08 Vyper exploit | 168 | 2023-07-26T00:32 | 9,198,140 | 52% | 2.8% | 84,839,605 | 29,220 | 1,858 |
| 2023-08 Vyper exploit | 72 | 2023-07-30T01:14 | 19,211,713 | 53% | 0.6% | 78,186,094 | 29,375 | 1,880 |
| 2023-08 Vyper exploit | 24 | 2023-08-01T01:33 | 11,349,159 | 64% | 1.5% | 66,177,058 | 29,267 | 1,861 |
| 2023-08 Vyper exploit | 0 | 2023-08-02T01:42 | 0 | 76% | 9.6% | 73,654,663 | 29,830 | 1,874 |
| 2024-06 UwU Lend liquidations | 168 | 2024-06-03T18:06 | 0 | 64% | 15.0% | 123,502,604 | 69,244 | 3,777 |
| 2024-06 UwU Lend liquidations | 72 | 2024-06-07T18:35 | 0 | 63% | 16.2% | 122,468,047 | 69,136 | 3,663 |
| 2024-06 UwU Lend liquidations | 24 | 2024-06-09T18:52 | 0 | 70% | 17.5% | 126,326,262 | 69,696 | 3,702 |
| 2024-06 UwU Lend liquidations | 0 | 2024-06-10T19:00 | 0 | 76% | 18.9% | 124,435,841 | 69,861 | 3,688 |
| 2025-06 Resupply exploit | 168 | 2025-06-19T06:01 | 10,592,901 | 45% | 7.4% | 120,080,537 | 104,989 | 2,526 |
| 2025-06 Resupply exploit | 72 | 2025-06-23T06:41 | 26,607,311 | 41% | 3.6% | 114,046,778 | 101,810 | 2,245 |
| 2025-06 Resupply exploit | 24 | 2025-06-25T06:56 | 26,607,311 | 43% | 3.7% | 115,868,686 | 106,065 | 2,445 |
| 2025-06 Resupply exploit | 0 | 2025-06-26T07:05 | 1,835,838 | 60% | 10.9% | 112,967,526 | 107,913 | 2,489 |
| 2026-02 pressure | 168 | 2026-01-24T18:04 | 33,750,000 | 69% | 3.3% | 85,762,125 | 89,187 | 2,959 |
| 2026-02 pressure | 72 | 2026-01-28T18:27 | 33,750,000 | 67% | 3.1% | 84,733,674 | 89,670 | 3,015 |
| 2026-02 pressure | 24 | 2026-01-30T18:38 | 0 | 79% | 13.7% | 75,425,189 | 82,096 | 2,677 |
| 2026-02 pressure | 0 | 2026-01-31T18:44 | 0 | 94% | 28.6% | 67,935,242 | 77,834 | 2,373 |
| 2026-10 USDC-pool dip | 168 | 2026-10-22T18:03 | 33,750,000 | 77% | 3.3% | 68,931,239 | 80,926 | 2,377 |
| 2026-10 USDC-pool dip | 72 | 2026-10-26T18:21 | 17,902,976 | 78% | 3.5% | 69,755,341 | 80,043 | 2,324 |
| 2026-10 USDC-pool dip | 24 | 2026-10-28T18:28 | 15,367,613 | 76% | 3.6% | 69,690,830 | 80,760 | 2,340 |
| 2026-10 USDC-pool dip | 0 | 2026-10-29T18:34 | 9,547,576 | 73% | 3.7% | 69,771,971 | 80,974 | 2,342 |

## Candidate watch triggers

A firing counts as followed when the price reaches 0.99 or lower within 72 hours. Readings inside one event are not independent, so the followed count mostly reflects a single episode.

| Trigger | Readings | Fired | Followed by a 1% drop | Drops with no firing | Events where it fired |
|:---|---:|---:|---:|---:|:---|
| PegKeepers empty | 284 | 126 | 25 | 6 | 2023-08 Vyper exploit, 2024-06 UwU Lend liquidations, 2026-02 pressure, 2026-10 USDC-pool dip |
| USDC pool at least 75% crvUSD | 284 | 99 | 26 | 5 | 2023-08 Vyper exploit, 2024-06 UwU Lend liquidations, 2026-02 pressure, 2026-10 USDC-pool dip |
| Debt-weighted borrow rate at least 10% | 284 | 113 | 25 | 6 | 2024-06 UwU Lend liquidations, 2025-06 Resupply exploit, 2026-02 pressure |
| PegKeepers empty and pool at least 75% crvUSD | 284 | 68 | 23 | 8 | 2023-08 Vyper exploit, 2024-06 UwU Lend liquidations, 2026-02 pressure, 2026-10 USDC-pool dip |

## February 2026, reading by reading

| UTC | PegKeeper crvUSD | USDC pool crvUSD share | Borrow rate | Price |
|:---|---:|---:|---:|---:|
| 2026-01-27T18:21 | 33,750,000 | 71% | 3.1% | 0.9993 |
| 2026-01-28T00:22 | 33,750,000 | 64% | 3.1% | 0.9996 |
| 2026-01-28T06:24 | 33,750,000 | 66% | 3.1% | 0.9995 |
| 2026-01-28T12:26 | 33,750,000 | 67% | 3.0% | 0.9995 |
| 2026-01-28T18:27 | 33,750,000 | 67% | 3.1% | 0.9995 |
| 2026-01-29T00:28 | 33,750,000 | 72% | 3.1% | 0.9992 |
| 2026-01-29T06:30 | 33,750,000 | 74% | 3.1% | 0.9991 |
| 2026-01-29T12:32 | 33,750,000 | 75% | 3.1% | 0.9990 |
| 2026-01-29T18:33 | 14,472,600 | 80% | 3.3% | 0.9985 |
| 2026-01-30T00:34 | 8,643,270 | 80% | 3.5% | 0.9985 |
| 2026-01-30T06:35 | 0 | 83% | 14.9% | 0.9978 |
| 2026-01-30T12:37 | 0 | 81% | 13.9% | 0.9982 |
| 2026-01-30T18:38 | 0 | 79% | 13.7% | 0.9986 |
| 2026-01-31T00:40 | 0 | 75% | 12.9% | 0.9990 |
| 2026-01-31T06:41 | 0 | 75% | 12.9% | 0.9990 |
| 2026-01-31T12:42 | 0 | 74% | 12.8% | 0.9991 |
| 2026-01-31T18:44 | 0 | 94% | 28.6% | 0.9824 |
| 2026-02-01T00:47 | 0 | 87% | 22.5% | 0.9961 |
| 2026-02-01T06:49 | 0 | 87% | 20.4% | 0.9961 |
| 2026-02-01T12:51 | 0 | 87% | 19.3% | 0.9965 |
| 2026-02-01T18:53 | 0 | 89% | 28.9% | 0.9945 |
| 2026-02-02T00:55 | 0 | 89% | 24.2% | 0.9949 |
| 2026-02-02T06:57 | 0 | 92% | 41.7% | 0.9900 |
| 2026-02-02T12:59 | 0 | 85% | 18.5% | 0.9972 |
| 2026-02-02T19:00 | 0 | 83% | 14.9% | 0.9979 |
