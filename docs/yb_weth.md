# Yield Basis WETH pool: the advertised APR, with and without impermanent loss

Yield Basis market 10 turns WETH into [yb-WETH](https://etherscan.io/address/0x2b9c9f3bdceb5d8e36a4704f08a78fca53343cea). The [Yield Basis AMM](https://etherscan.io/address/0x5f8d24f33cc5a1d5d1bf012261e6a2214c92233c) holds LP tokens of the [Curve WETH/crvUSD pool](https://etherscan.io/address/0x656341ef90b622c6634e0573772ffb7f3669b9f3) and borrows crvUSD against them, about two times leveraged, so that the position moves one-for-one with ETH. That is how it claims to remove impermanent loss. Holders who do not stake keep the trading fees; holders who stake earn YB instead.

The APR comes from [DeFiLlama's yields API](https://defillama.com/yields/pool/944c101a-ea3b-5f0a-a2d3-e7580f99c69b), not from Pharos: the growth in WETH per yb-WETH share over seven days, compounded to a year ([adapter](https://github.com/DefiLlama/yield-server/blob/master/src/adaptors/yield-basis/index.js)). Weeks when the share value fell are shown as zero.

Readings every 300 blocks in [data/yb_weth.json](../data/yb_weth.json); DeFiLlama's daily series in [data/defillama_yb_weth.json](../data/defillama_yb_weth.json). Every annual figure below uses DeFiLlama's compounding so the columns compare.

## What each figure includes

| Figure | Includes | Leaves out |
|:---|:---|:---|
| Fee APR, plain Curve LP | Trading fees (Curve's virtual price) | Impermanent loss, price moves |
| Fee APR, yb-WETH | The same fees at the AMM's leverage | Interest on the crvUSD debt, rebalancing losses, admin fees |
| Plain LP against holding | Fees and impermanent loss, against keeping the LP's starting crvUSD and WETH | |
| yb-WETH in WETH (the advertised APR) | Fees, rebalancing losses, interest, admin fees | The ETH price |
| yb-WETH in dollars | Everything, including ETH's own fall | |

## Whole period: 2026-09-20 to 2026-12-06 (77 days)

| Figure | Period return | Annualized |
|:---|---:|---:|
| Fee APR, plain Curve LP (no IL) | +4.6% | +23.4% |
| Fee APR, yb-WETH at 1.99x (no IL, no interest) | +9.1% | +50.6% |
| Impermanent loss of a plain LP | -4.8% | |
| Plain LP against holding, with IL | -0.4% | -2.0% |
| yb-WETH in WETH (advertised basis) | +6.2% | +33.1% |
| ETH price | -46.0% | |
| Plain LP in dollars | -23.2% | |
| yb-WETH in dollars | -42.6% | |

## Week by week

| Week from (UTC) | ETH | Fee APR, LP | Fee APR, yb-WETH | IL, LP | LP against holding | yb-WETH in WETH, APR | yb-WETH in dollars |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 2026-09-20 | +1.6% | +9.6% | +20.0% | +0.0% | +9.7% | -1.5% | +1.6% |
| 2026-09-27 | -1.4% | +9.8% | +20.5% | -0.0% | +9.7% | +2.3% | -1.3% |
| 2026-10-04 | -5.9% | +3.6% | +7.3% | -0.1% | +0.7% | -9.8% | -6.1% |
| 2026-10-11 | -3.8% | +15.1% | +32.4% | -0.0% | +14.0% | +4.5% | -3.8% |
| 2026-10-18 | -2.5% | +8.8% | +18.2% | -0.0% | +7.8% | -3.8% | -2.6% |
| 2026-10-25 | -3.2% | +118.3% | +366.6% | -0.0% | +116.2% | +729.0% | +0.8% |
| 2026-11-01 | -1.3% | +2.9% | +5.9% | -0.0% | +2.6% | -8.8% | -1.4% |
| 2026-11-08 | -17.9% | +20.3% | +44.0% | -0.6% | -11.3% | +13.3% | -17.7% |
| 2026-11-15 | -9.9% | +10.5% | +21.9% | -0.3% | -5.8% | +12.5% | -9.7% |
| 2026-11-22 | -0.6% | -0.2% | -0.3% | +0.0% | -0.1% | -16.2% | -0.9% |
| 2026-11-29 | -15.5% | +120.8% | +376.7% | -0.4% | +78.0% | +226.5% | -13.5% |

## The hours that made the APR

The 6 largest hourly gains in WETH per share, out of 1,856 hours. Each one is a sharp ETH move. The yb-WETH gain is often more than twice the Curve fee figure; the rest comes from the Yield Basis AMM's own rebalancing trades, not from Curve's fees.

| Hour from (UTC) | yb-WETH in WETH | Curve fees (virtual price) | ETH in the hour |
|:---|---:|---:|---:|
| 2026-10-29T19:49 | +1.3% | +0.7% | +7.7% |
| 2026-10-29T20:50 | +2.2% | +0.6% | -4.3% |
| 2026-10-29T21:50 | +0.4% | +0.0% | -3.7% |
| 2026-12-04T22:31 | +1.1% | +0.6% | -9.9% |
| 2026-12-04T23:31 | +0.4% | +0.1% | +4.1% |
| 2026-12-05T12:32 | +0.4% | +0.2% | -4.9% |

Together these 6 hours added +5.9%; the whole period added +6.2%.

## Recent ETH volatility and what came next

Observations, not a tested rule: two bursts in 77 days cannot establish one. Each hourly reading with a week of history before and after is placed by its trailing 24-hour ETH volatility (annualized), then the yb-WETH return in WETH that followed is averaged. Overlapping windows count the same burst many times.

| Trailing ETH volatility | Readings | Next 24 hours | Next 7 days |
|:---|---:|---:|---:|
| Quarter 1: 0% to 18% | 380 | +0.00% | +0.85% |
| Quarter 2: 19% to 40% | 380 | +0.00% | +0.53% |
| Quarter 3: 40% to 58% | 380 | +0.05% | +0.14% |
| Quarter 4: 58% to 197% | 381 | +0.20% | +0.48% |

Trailing volatility at the start of each of the 6 best hours, against a median of 40%:

| Hour from (UTC) | Trailing 24 hours | Trailing 72 hours |
|:---|---:|---:|
| 2026-10-29T19:49 | 66% | 48% |
| 2026-10-29T20:50 | 156% | 95% |
| 2026-10-29T21:50 | 177% | 107% |
| 2026-12-04T22:31 | 76% | 96% |
| 2026-12-04T23:31 | 214% | 149% |
| 2026-12-05T12:32 | 238% | 164% |

## Entering when volatility wakes up

Entry: the first hour ETH's trailing 24-hour volatility reaches 50% after at least 24 hours below it. Exit: 72 hours later. Returns are in WETH, the advertised basis; a burst is caught when one of the best hours above starts inside the hold.

| Entry (UTC) | Volatility at entry | Exit (UTC) | yb-WETH in WETH | yb-WETH in dollars | Burst caught |
|:---|---:|:---|---:|---:|:---|
| 2026-09-23T15:33 | 52% | 2026-09-26T16:03 | -0.0% | +1.8% |  |
| 2026-10-07T05:04 | 65% | 2026-10-10T05:19 | -0.1% | -3.1% |  |
| 2026-10-13T02:31 | 50% | 2026-10-16T02:47 | +0.0% | +0.9% |  |
| 2026-10-18T18:59 | 50% | 2026-10-21T19:13 | +0.0% | +6.5% |  |
| 2026-10-24T16:27 | 57% | 2026-10-27T16:39 | -0.1% | +2.1% |  |
| 2026-10-28T19:43 | 51% | 2026-10-31T20:00 | +4.1% | -0.4% | yes, 24 hours later |
| 2026-11-04T15:18 | 77% | 2026-11-07T15:33 | -0.2% | -6.6% |  |
| 2026-11-08T22:38 | 64% | 2026-11-11T22:52 | +0.3% | -3.5% |  |
| 2026-11-13T03:57 | 64% | 2026-11-16T04:09 | +0.4% | -5.8% |  |
| 2026-11-18T15:19 | 52% | 2026-11-21T15:33 | -0.1% | -4.5% |  |
| 2026-11-23T14:41 | 99% | 2026-11-26T14:53 | -0.2% | -6.1% |  |
| 2026-11-29T22:07 | 51% | 2026-12-02T22:23 | +0.1% | +0.8% |  |
| 2026-12-03T06:24 | 86% | 2026-12-06T06:35 | +2.3% | -10.2% | yes, 40 hours later |

Together: +6.6% in WETH, invested 50% of the time, +82.1% a year while invested. Held throughout: +6.2%, +33.1% a year. In dollars the entries returned -25.8%.

The trigger and hold were picked with these two bursts in view. Nearby settings follow; at 80% and above, the October entry comes after the first burst hour, so those rows have no warning for it.

| Trigger | Hold | Entries | Bursts caught | yb-WETH in WETH | Time invested | APR while invested |
|---:|---:|---:|---:|---:|---:|---:|
| 40% | 3 days | 9 | 2 | +6.4% | 35% | +131.0% |
| 40% | 7 days | 6 | 2 | +6.8% | 50% | +87.2% |
| 50% | 3 days | 13 | 2 | +6.6% | 50% | +82.1% |
| 50% | 7 days | 8 | 2 | +6.9% | 68% | +59.3% |
| 60% | 3 days | 12 | 2 | +6.4% | 47% | +88.3% |
| 60% | 7 days | 8 | 2 | +6.3% | 68% | +53.0% |
| 80% | 3 days | 7 | 2 | +5.2% | 27% | +142.8% |
| 80% | 7 days | 5 | 2 | +4.9% | 41% | +74.6% |
| 100% | 3 days | 4 | 2 | +5.1% | 16% | +351.3% |
| 100% | 7 days | 4 | 2 | +5.0% | 31% | +109.0% |

## Buying when the APR printed 100% or more

The advertised figure looks back a week. A buyer who saw it could only earn what came next. DeFiLlama's date is the day its reading ends; the chain figure is the last hourly reading of that day.

| Day (UTC) | DeFiLlama APR | Rebuilt from the chain | Next 7 days in WETH | as APR | Next 7 days in dollars | Next 30 days in WETH | as APR | Next 30 days in dollars |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-10-29 | 0% | +648% | -0.1% | -2.9% | -2.0% | +0.1% | +1.1% | -27.6% |
| 2026-10-30 | 731% | +731% | -0.2% | -9.6% | +0.1% | +0.0% | +0.2% | -26.0% |
| 2026-10-31 | 734% | +734% | -0.2% | -8.6% | -1.0% | +0.0% | +0.2% | -26.1% |
| 2026-11-01 | 745% | +745% | -0.4% | -16.8% | -5.0% | +0.0% | +0.2% | -26.7% |
| 2026-11-02 | 759% | +759% | -0.3% | -12.8% | -5.4% | +0.1% | +0.6% | -26.5% |
| 2026-11-03 | 817% | +816% | -0.2% | -11.3% | -10.3% | -0.2% | -2.6% | -29.4% |
| 2026-11-04 | 715% | +714% | -0.0% | -2.4% | -15.2% | +2.0% | +26.5% | -41.3% |
| 2026-12-04 | 23% | +100% | n/a | n/a | n/a | n/a | n/a | n/a |
| 2026-12-05 | 275% | +270% | n/a | n/a | n/a | n/a | n/a | n/a |
