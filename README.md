# Stablecoin pressure points

What happened to three tokens under stress, replayed from Ethereum archive data:

- **stUSDS** (Sky's vault share, priced at its net asset value) traded below that value while withdrawals were frozen in November.
- **crvUSD** (Curve's stablecoin) is checked across five stress events from 2023 to 2026. It fell below $0.99 in only one of them, February 2026.
- **yb-WETH** (the Yield Basis WETH pool) showed a 700%+ APR during the autumn ETH sell-off.

Each case uses real on-chain quotes at the time. It shows what a buyer would have made, how much they could have bought, and what came before the move. No orders were placed.

## Results

| Case | Trade | Profit | Time in trade | Return | APR |
|---|---|---:|---:|---:|---:|
| stUSDS | 500,000 USDS, bought 61 s after the deal was announced | +2,492.08 USDS | 5.7 hours | +0.50% | ~770% |
| stUSDS, best hour in hindsight | 500,000 USDS on 22 Nov, before any deal | +20,237.46 USDS | 8.2 days | +4.05% | ~180% |
| crvUSD, Feb 2026 | 1,000,000 USDT, bought at the first price below 0.99 | +10,927.24 USDT | 44 hours | +1.09% | ~216% |
| crvUSD, USDC pool instead | 1,000,000 USDC, same rule | +8,322.31 USDC | 44 hours | +0.83% | ~165% |
| yb-WETH, as advertised | DeFiLlama's APR, 30 Oct to 4 Nov | | 7-day window | | 731% to 817% |
| yb-WETH, entered on rising volatility | 13 entries of 3 days, when ETH volatility crossed 50% | | 39 days in total | +6.6% in WETH, −25.8% in dollars | 82% in WETH while invested |
| yb-WETH, bought on the advertised spike | Held 30 days after a 700%+ day | | 30 days | −0.2% to +2.0% in WETH, −26% to −41% in dollars | −3% to 27% in WETH |
| yb-WETH, held throughout | 20 Sep to 6 Dec | | 77 days | +6.2% in WETH, −42.6% in dollars | 33% in WETH |

**How to read the APR column.** For stUSDS and crvUSD it is the return scaled to a year by the hours in the trade: it shows how fast the money worked while it was invested. It is not what the money would earn over a year, because each case had one tradeable moment. Spread over a whole year, the 500,000 USDS earned 0.5% and the 1,000,000 USDT about 1.1%. For yb-WETH the APR is compounded the way DeFiLlama does it, so it can be compared with the advertised figure.

What the three cases have in common:

- **The way out decided the trade.** stUSDS paid because the vault reopened withdrawals at full value. crvUSD cannot be redeemed, so the price recovered only when borrowers bought crvUSD back to repay their loans.
- **Size was the limit, not the discount.** The most profitable trades were 0.5 to 1.7 million and returned 0.5% to 0.7% before costs. Larger trades moved the price against themselves and lost money.
- **Headline figures misled.** A 10,000 crvUSD quote looked fine while a 1,000,000 sale lost 15% to 40%. CoinMarketCap reported a crvUSD low that no main pool reached. The 700% APR described a week that was already over.
- **The warning signs showed pressure, not timing.** The vault's spare cash at zero and Curve's price-support reserves (PegKeepers) running empty came before the trades. They also appeared when nothing followed.

## Pressure points

Where each token could stop paying out, and what showed it on-chain:

| Pressure point | stUSDS | crvUSD |
|---|---|---|
| Exit or price support | Vault's spare cash compared with the position | PegKeeper inventory: crvUSD they can pull out of pools to lift the price |
| Market depth | Curve quotes at size, buying and selling | Sale price at 10,000 and at 1,000,000 in each pool, and each pool's crvUSD share |
| Credit and collateral | SKY collateral, the largest borrower, cuts to the share value | BTC and ETH prices, total debt, borrow rate |
| Source of repayment | Signed repayments against competing withdrawals | Borrowers repaying debt, which needs crvUSD and lifts the price |
| Funding | Aave borrowing limits and rate | Aave borrowing limits and rate |

## Example 1: stUSDS, November 2026

stUSDS is a share in a Sky vault that lends USDS against staked SKY. Holders take the first loss and can withdraw only while the vault has spare USDS. A share's value is the vault's net asset value (NAV) in USDS. [Pharos profile](https://pharos.watch/stablecoin/stusds-sky/) · [Sky dashboard](https://info.skyeco.com/stusds)

### What the signals showed

| Time (UTC) | Signal | What a buyer could do |
|---|---|---|
| 7 Nov | *Pharos:* the last dated daily file before the freeze grades stUSDS 69 (B-). Its early-warning score (DEWS) does not cover NAV tokens. | Nothing to act on. |
| 18 Nov | The vault has no spare cash. A small purchase quotes 0.62% below NAV on Curve. | Watch borrower concentration, collateral and capacity. |
| 23 Nov | A [public search for buyers](https://x.com/RuneKek/status/2124860307998732354). 500,000 USDS buys 2.69% below NAV. | Record as an early, riskier entry. Nothing is signed yet. |
| 30 Nov, 14:28:58 | [Sky announces](https://x.com/SkyEcosystem/status/2127409556276044073) a signed deal. The [foundation](https://insights.skyeco.com/insights/sky-frontier-foundation-announces-sky-token-sale-to-galaxy-digital) earmarks about $69M to repay a borrower behind roughly 47% of the pool's utilization. | Buy on Curve with USDS borrowed on Aave. Settlement could still fail, or other holders could withdraw first. |
| 30 Nov, 20:09:59 | After [repayment](https://x.com/SkyEcosystem/status/2127506779772727365), the vault has 26.4M USDS of spare cash. It had none one block after the first repayment, and falls to 22.0M by 22:11. | Redeem at NAV and repay Aave. |
| 5 Dec | *Pharos:* the next dated file, grade 63 (C+). Read on 6 Dec, the profile carries a note on the 30 Nov repayment: $17.4M available, 5.55M USDS still owed. | Arrives after the trade has closed. |

### Result: 500,000 USDS

![Hourly profit on 500,000 USDS and the discount to NAV, 18 November to 30 November, with the best hour and the rule's entry marked](docs/charts/stusds_timeline.svg)

At [block 26,528,700](https://eth.blockscout.com/block/26528700), 61 seconds after the announcement, 500,000 USDS borrowed on Aave bought 457,031 stUSDS on Curve, 0.47% below NAV. Redeeming them at [block 26,530,394](https://eth.blockscout.com/block/26530394), 5.7 hours later, made **+2,492.08 USDS**: 0.50% on the money, about 770% APR for the hours it was in the trade.

| Source of profit | USDS |
|---|---:|
| Discount to NAV at entry | +2,378.49 |
| NAV growth while holding | +131.78 |
| Aave interest | −18.19 |
| **Modeled profit** | **+2,492.08** |

500,000 is close to the most profitable size at that moment. An on-chain search over Curve quotes puts the peak at 486,433 USDS (+2,492.61), and any budget up to 1,146,974 still made money. Above that, the purchase moves the Curve price past what the vault pays: 1,000,000 USDS bought after the announcement lost money at every hour.

| Same 500,000 USDS | Entry (UTC) | Profit | APR |
|---|---|---:|---:|
| Buy on the signed deal | 30 Nov, 14:29:59 | **+2,492.08** | ~770% |
| Best hour after the announcement, in hindsight | 30 Nov, 15:49 | +792.03 | ~320% |
| Best hour of the whole episode, in hindsight | 22 Nov, 15:17 | +20,237.46 | ~180% |

![Profit by budget at the rule's entry: peak at 486,433 USDS, profitable up to 1,146,974](docs/charts/stusds_size.svg)

The model leaves out gas, transaction ordering, collateral costs and the trade's own effect on later prices.

### Speed

![Profit on 500,000 USDS by delay after the announcement, from one minute to one block after the first large repayment](docs/charts/stusds_delay.svg)

Thirty minutes later, the same purchase made +577.87. One block after the first large repayment it lost 665.06. Once withdrawals reopened, no size made money.

### Buying earlier

The best hour came on 22 November, a week before anything was signed, at a 3.13% discount: +20,237 on 500,000 USDS, about eight times the result of buying on the deal. The best hour of every day from 19 to 25 November made more than +12,000. On 18 November the discount was only 0.22%; most of that day's profit came from NAV growth while the vault was frozen, which is a carry trade rather than a discount. In this incident, waiting for news cost money, and buying early carried the risk that the deal never came. [Hourly tables](docs/results.md#best-entry-time-in-hindsight)

### Downside

With extra costs of 20 basis points plus 50 USDS, the trade bought on the deal earns +1,442.08 if the vault pays in full. A 2% cut to proceeds turns that into −8,608.12, so full payment would need to happen about 86% of the time to break even. At a 10% cut the hurdle is 97%. These are break-even rates for assumed losses, not estimates of how likely a loss was. [All tables](docs/results.md)

## Example 2: crvUSD, 2023 to 2026

crvUSD is Curve's stablecoin, minted against crypto collateral. Holders cannot redeem it; they exit by selling in pools. PegKeepers support the price: they deposit crvUSD into pools when it trades above $1 and withdraw it when it trades below. Borrow rates also rise when crvUSD is cheap, pushing borrowers to buy crvUSD and repay. [Pharos profile](https://pharos.watch/stablecoin/crvusd-curve/)

### Events

Price is the USDC received for 10,000 crvUSD in the crvUSD/USDC PegKeeper pool, read about every hour. The trade rule was fixed before looking at results: buy at the first reading at or below 0.99, and sell at the first later reading at or above 0.9975, in the same pool, with the stablecoin borrowed on Aave.

| Event | Low | Hours at or below 0.99 | 1,000,000 USDT | Best size, USDT pool | Largest profitable |
|---|---:|---:|---:|---|---:|
| Aug 2023, Vyper exploit | 0.9959 | 0 | no entry | | |
| Jun 2024, UwU Lend liquidations | 0.9953 (high 1.1375) | 0 | no entry | | |
| Jun 2025, Resupply exploit | 0.9997 | 0 | no entry | | |
| **Feb 2026** | **0.9814** | **11** | **+10,927.24** | 1,738,719 → +12,598.09 | 3,451,025 |
| Oct 2026 | 0.9960 | 0 | no entry | | |

Only one of five stress events was a tradeable discount at size.

![Hourly crvUSD sale price in each of the five stress windows against the 0.99 buy level](docs/charts/crvusd_events.svg)

### Result: 1,000,000 USDT

At 18:44 UTC on 31 January 2026, 1,000,000 USDT borrowed on Aave bought crvUSD in the crvUSD/USDT pool. Selling it back at 14:59 on 2 February, 44 hours later, made **+10,927.24 USDT**: 1.09% on the money, about 216% APR for the time it was in the trade.

| Same 1,000,000 | Entry (UTC) | Profit | APR |
|---|---|---:|---:|
| Rule: first reading at or below 0.99, USDT pool | 31 Jan, 18:44 | **+10,927.24** | ~216% |
| Best hour in hindsight, USDT pool | 31 Jan, 18:44 | +10,927.24 | ~216% |
| Rule, USDC pool instead | 31 Jan, 18:44 | +8,322.31 | ~165% |

Here the rule's entry was also the best hour: the price kept recovering after the first reading below 0.99. The USDT pool paid more than the USDC pool for the same trade.

### Where the low was not

Spot checks every few minutes, to catch short wicks the hourly reading misses:

- **29 Oct 2026:** the crvUSD/USDC pool fell to 0.9852 at 21:09 UTC for under an hour, while the crvUSD/USDT pool stayed at 0.9996 or above. That was one lopsided pool, not a crvUSD depeg. *Pharos:* the daily files rate crvUSD's DEWS CALM (15) on 28 and 30 October, and its depeg export has no crvUSD event.
- **5 Dec 2025:** CoinMarketCap lists an all-time low of $0.9547. The two main pools never went below 0.9993 between 4 and 6 December. Aggregated prices can show lows that no buyer could trade at size.
- **26 Jun 2025:** Pharos's case study gives a low near $0.968. The two main pools never went below 0.9989 between 25 June 18:00 and 27 June 06:00 UTC; the drop Pharos records happened outside the main PegKeeper pools.

[Pharos against the chain](docs/pharos.md) has the full cross-check.

### What came before February 2026

![February 2026: crvUSD price in both pools, PegKeeper inventory, USDC pool crvUSD share and borrow rate on a shared time axis, with the rule's trade shaded](docs/charts/crvusd_february.svg)

| UTC | PegKeeper crvUSD | USDC pool crvUSD share | Borrow rate | Price |
|---|---:|---:|---:|---:|
| 28 Jan, 18:27 | 33,750,000 | 67% | 3.1% | 0.9995 |
| 29 Jan, 12:32 | 33,750,000 | 75% | 3.1% | 0.9990 |
| 29 Jan, 18:33 | 14,472,600 | 80% | 3.3% | 0.9985 |
| 30 Jan, 06:35 | **0** | 83% | **14.9%** | 0.9978 |
| 31 Jan, 18:44 | 0 | **94%** | **28.6%** | **0.9824** (rule buys) |
| 2 Feb, 12:59 | 0 | 85% | 18.5% | 0.9972 |

*Pharos:* its dated daily files start in September 2026, so nothing it published can be checked against this sequence.

The sequence: BTC fell 8% and ETH 11% over the preceding days. Sellers filled the pool with crvUSD. The PegKeepers spent their 33.75M crvUSD defending the price and ran out about 36 hours before the drop. Borrow rates jumped from 3% to 15%, then to 29% at the low, and borrowers repaying debt pulled the price back.

### Testing the signals

Each candidate trigger was read every six hours across all five windows. A firing counts as followed when a 1% drop comes within 72 hours.

| Trigger | Fired | Followed by a 1% drop | Events where it fired |
|---|---:|---:|---|
| PegKeepers empty | 126 of 284 | 25 | 2023, 2024, Feb 2026, Oct 2026 |
| USDC pool at least 75% crvUSD | 99 | 26 | 2023, 2024, Feb 2026, Oct 2026 |
| Borrow rate at least 10% | 113 | 25 | 2024, 2025, Feb 2026 |
| PegKeepers empty and pool at least 75% crvUSD | 68 | 23 | 2023, 2024, Feb 2026, Oct 2026 |

Every followed firing comes from the one February episode, and the triggers also fired in years when nothing happened. They mark pressure, not a coming drop: a reason to look closely, not a reason to trade. [All crvUSD tables](docs/crvusd.md)

**Now:** both conditions hold. At 15:09 UTC on 6 December 2026 ([block 26,571,960](https://eth.blockscout.com/block/26571960)) the PegKeepers are empty and a 10,000 crvUSD sale returns about $0.995 in every PegKeeper pool. A 1M sale returns 0.85 in the USDC pool, 0.61 in USDT and 0.82 in frxUSD; only the pyUSD pool holds near 0.99. *Pharos* rates crvUSD's DEWS WATCH (19) on 5 December.

![Sale price for 10,000 and 1,000,000 crvUSD in each PegKeeper pool on 6 December 2026](docs/charts/crvusd_depth.svg)

## Example 3: Yield Basis WETH pool, autumn 2026

Yield Basis turns WETH into yb-WETH. Behind it, the Yield Basis AMM holds LP tokens of a Curve WETH/crvUSD pool and borrows crvUSD against them at about 2× leverage, so the position tracks ETH one-for-one instead of suffering a plain LP's impermanent loss (IL). Holders who don't stake keep the trading fees. [Contracts and method](docs/yb_weth.md#yield-basis-weth-pool-the-advertised-apr-with-and-without-impermanent-loss)

This case does not come from Pharos, which tracks stablecoins. It comes from yield data: [DeFiLlama's yields API](https://defillama.com/yields/pool/944c101a-ea3b-5f0a-a2d3-e7580f99c69b) printed **731% to 817%** for the unstaked pool from 30 October to 4 November, and 275% on 5 December. Its APR is the growth in WETH per share over seven days, compounded to a year. Rebuilt from the chain, it matches DeFiLlama to within one percentage point on every spike day.

### Where the APR came from

![DeFiLlama APR by day, WETH per yb-WETH share, and yb-WETH and ETH in dollars, 20 September to 6 December, with the two bursts shaded](docs/charts/yb_timeline.svg)

Almost all of it was earned in a few hours. On 29 October between 19:49 and 22:50 UTC, ETH rose 7.7% and then fell about 8%, and yb-WETH gained 3.9% in WETH. This was the same evening the crvUSD/USDC pool dipped to 0.985 in Example 2. On 4 December, ETH fell 10% in an hour and yb-WETH gained 1.5% within two hours. The six best hours of 1,856 added +5.9%; the whole 77 days added +6.2%. A 4% week compounded 52 times is the 700% APR.

### With and without IL, 20 September to 6 December

| Figure | 77 days | Annualized |
|---|---:|---:|
| Fees only, plain Curve LP (no IL) | +4.6% | +23.4% |
| Fees only, at yb-WETH's 2× leverage (no IL, no interest) | +9.1% | +50.6% |
| Impermanent loss of a plain LP | −4.8% | |
| Plain LP against holding its coins (fees and IL) | −0.4% | −2.0% |
| **yb-WETH in WETH** (the advertised basis: fees, rebalancing, interest) | **+6.2%** | **+33.1%** |
| ETH price | −46.0% | |
| yb-WETH in dollars | −42.6% | |

![yb-WETH returns with and without impermanent loss, 20 September to 6 December](docs/charts/yb_il.svg)

For a plain LP, IL ate all the fees. yb-WETH avoided IL and kept most of its leveraged fees, but it is still a WETH position: in dollars it fell almost as far as ETH.

### Entering before the burst

![ETH's trailing 24-hour volatility with the 50% trigger and each 3-day entry shaded, above WETH per yb-WETH share](docs/charts/yb_signal.svg)

Both bursts came after ETH's volatility woke up from a calm stretch. Before 29 October, ETH's trailing 24-hour volatility sat near 2%, rose to 51% the evening before and to 80% twelve hours before. Before 4 December it went from 33% to 143% a day earlier.

The test: buy yb-WETH the first hour ETH's trailing 24-hour volatility reaches 50% after at least a day below it, and sell 3 days later.

| Entered | Volatility | Next 3 days, WETH | Next 3 days, dollars | |
|---|---:|---:|---:|---|
| 28 Oct, 19:43 | 51% | **+4.1%** | −0.4% | burst 24 hours later |
| 3 Dec, 06:24 | 86% | **+2.3%** | −10.2% | burst 40 hours later |
| 11 other entries | 50% to 99% | −0.2% to +0.4% | −6.6% to +6.5% | false alarms |

| | Return in WETH | Time invested | APR in WETH |
|---|---:|---:|---:|
| Enter on rising volatility, 13 times | +6.6% | 50% | 82% while invested |
| Held throughout | +6.2% | 100% | 33% |
| Bought after a 700%+ APR day, held 30 days | −0.2% to +2.0% | | −3% to 27% |

The signal caught both bursts with a day or more of warning. The 11 false alarms cost almost nothing in WETH, because outside a burst the share value barely moves. It earned the whole period's yield while invested half the time. Every setting tried from 40% to 100%, held 3 or 7 days, caught both bursts. Above 80%, though, the October entry came after the burst had started.

This is in-sample: the trigger was chosen with these two bursts in view, and two bursts are too few to prove a rule. In dollars, every entry still carried ETH's price risk (−25.8% across the 13 entries); a short ETH hedge would remove that at a cost not measured here. [All entries and settings](docs/yb_weth.md#entering-when-volatility-wakes-up)

### Why not buy on the advertised APR

![Return over the next 30 days in WETH and in dollars for each day DeFiLlama showed 100% APR or more](docs/charts/yb_spikes.svg)

DeFiLlama's APR looks back seven days, so it printed 700%+ only after the burst. A buyer on any of those days earned close to nothing in WETH over the next month and lost a quarter or more in dollars as ETH fell.

Other signs that lined up with the bursts and the losing weeks:

| Stage | Flag | Where to read it |
|---|---|---|
| Enter or add | ETH volatility rising from calm; liquidation clusters; crvUSD pool stress (crvUSD/USDC dipped the same evening as the 29 Oct burst) | Hourly ETH price, crvUSD gauges from Example 2 |
| Enter only if | Leverage near 2×, Curve's virtual price still rising, no open fee-bypass route | Yield Basis AMM, Curve pool, Yield Basis disclosures |
| Hold, watch | Weeks of falling WETH per share (5 of the 11 weeks, worst from 22 Nov), crvUSD borrow cost, outflows | `pricePerShare`, AMM debt, supply |
| Exit | Leverage drifting from 2×, a crvUSD depeg, the hedge's funding cost above the pool's yield | Same readings, plus funding rates |

Testing them would need the hedge's funding history, Yield Basis's entry and exit costs, and the older Yield Basis markets (WBTC, cbBTC, tBTC) for more bursts. [Volatility tables](docs/yb_weth.md#recent-eth-volatility-and-what-came-next)

**The point of this case:** the advertised APR arrived a week after the yield was earned, while ETH's volatility rising out of calm came a day before it. Check what produced an APR (fees in a few hours of volatility, not a steady rate) and what it is measured in (WETH, not dollars). [All tables](docs/yb_weth.md)

## Data

Prices, the vault's spare cash, PegKeeper inventory and borrow rates come from Ethereum archive reads. The yb-WETH APR comes from DeFiLlama's free yields API and was rebuilt from the chain before use. Pharos ([pharos.watch](https://pharos.watch)) gave stablecoin grades and notes; [docs/pharos.md](docs/pharos.md) sets them against the chain. Every response is stored with the time it was read.

## Reproduce

Run from the repository root with Python 3.10 or newer. The offline commands use only the standard library and need no wallet or API key.

```sh
python3 -m research.report                       # stUSDS: 500,000 USDS one minute after the announcement
python3 -m research.report --size best           # the most profitable budget at that moment
python3 -m research.report --size breakeven      # the largest profitable budget
python3 -m research.report --entry 26528850      # a later entry
python3 -m research.report --haircut-bps 1000 --friction-bps 20 --fixed-cost 50
python3 -m research.yb --report                  # yb-WETH: APR with and without IL
python3 -m research.report --build               # rebuild every page in docs/
python3 -m unittest discover -s tests -v
```

The charts in `docs/charts/` are the only part that needs a package beyond the standard library:

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements-charts.txt
.venv/bin/python -m research.charts              # redraw every chart
```

The archive checks use read-only Ethereum RPC calls:

```sh
python3 -m research.chain --all          # stUSDS snapshots
python3 -m research.chain --sizes        # stUSDS size search
python3 -m research.chain --verify-hourly
python3 -m research.crvusd --verify      # crvUSD readings, trades, spot checks, today's snapshot
python3 -m research.yb --verify          # yb-WETH readings
python3 -m research.pharos --verify      # Pharos's dated daily files
```

Set `ETH_RPC_URL` to use another archive provider. Collection commands (`research.chain --hourly`, `--collect` in each module, `research.crvusd --extend`, `research.yb --collect-llama`) rebuild the data files from the archive and the public APIs.

## License

[MIT](LICENSE)
