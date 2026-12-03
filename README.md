# Stablecoin event research

**When withdrawals stop, what evidence justifies buying from someone who needs cash now?**

A seller facing a closed redemption route may accept a discount. A buyer can earn that discount by waiting for cash to return. The same price move can also reflect a genuine credit loss. The research question is whether public evidence about repayment helps distinguish those cases early enough to earn a return at a useful size.

## Case study · Buying 50,000 stUSDS during a withdrawal squeeze

One minute after Sky announced a signed deal to repay a major loan, **50,000 stUSDS shares** cost **53,876.94 USDS** on Curve. Redeeming those shares later that day would have returned **54,975.46 USDS**. After Aave interest, the modeled gain was **1,096.56 USDS**. Waiting another 30 minutes to buy cut the gain to **267.88 USDS**.

The position stays fixed at 50,000 stUSDS so we can isolate the effect of timing. This illustrative size carries no claim of optimality. USDS is the currency used to finance the purchase and measure the result.

> This historical replay covers one November 2026 incident on Ethereum. It assumes access to vault liquidity after repayment. The next investment decision is whether to fund a paper-trading pilot. No live orders or realized returns are involved.

## What the investor would have seen

stUSDS is a share in a vault that funds loans against staked SKY. Holders bear first losses and can withdraw only while the vault has spare USDS. Its benchmark is the vault’s net asset value (NAV) in USDS per share. The ordinary Sky savings token sUSDS and the base currency USDS have different risks. [Pharos risk profile](https://pharos.watch/stablecoin/stusds-sky/) · [Sky vault dashboard](https://info.skyeco.com/stusds)

| Public observation, UTC | Decision under study | Economic reason |
|---|---|---|
| 18 Nov · A large holder could withdraw zero. The quote for 50,000 stUSDS sat 0.62% below NAV. | Start monitoring borrower concentration, collateral coverage and redemption capacity. | An unavailable exit can persist, and a loss can lower NAV. |
| 23 Nov · A [public search for buyers](https://x.com/RuneKek/status/2124860307998732354) coincided with an 11.90% discount at that size. | Record an early, riskier alternative. | No signed commitment yet. The holder bears the risk of a failed deal. |
| 30 Nov, 14:28:58 · [Sky announced](https://x.com/SkyEcosystem/status/2127409556276044073) a signed agreement. The [foundation](https://insights.skyeco.com/insights/sky-frontier-foundation-announces-sky-token-sale-to-galaxy-digital) earmarked about $69M to repay a borrower representing roughly 47% of pool utilization. | Model borrowing USDS on Aave against existing collateral and buying stUSDS on Curve while the discount remained. | The agreement identified a source of cash. Settlement could still fail or other holders could withdraw first. |
| 30 Nov, 20:09:59 · After [repayment](https://x.com/SkyEcosystem/status/2127506779772727365), the observed holder could withdraw 881,703 USDS. | Model redeeming the shares directly, then repaying Aave. | The vault converts shares at its accounting rate if enough cash remains. |

This is a **long stUSDS position financed in USDS**. Borrowing stUSDS and selling it for USDC would express the opposite view and requires a lender of stUSDS. The replay does not assume stUSDS borrowing is available.

## Where the money came from

At [block 26,528,700](https://eth.blockscout.com/block/26528700), 61 seconds after the announcement, Curve quoted just over **50,000 stUSDS** for **53,876.94 USDS**. The vault valued those shares at 54,961.04 USDS, but the observed withdrawal limit was zero. At [block 26,530,394](https://eth.blockscout.com/block/26530394), 5 hours and 40 minutes later, redemption would have returned 54,975.46 USDS if the trader secured the cash.

| Profit attribution | USDS |
|---|---:|
| Discount captured at the entry NAV | +1,084.10 |
| Increase in the vault’s accounting value during the hold | +14.42 |
| Aave variable interest | −1.96 |
| **Modeled P&L before other costs** | **+1,096.56** |

Figures use unrounded inputs. The 2.04% result measures return on trade principal. A borrower also has to post collateral. Gas, transaction ordering, collateral costs and the trade’s own effect on later market conditions remain outside this estimate.

## How quickly did the economics change?

![Modeled vault P&L for 50,000 stUSDS by delay, from one minute after the announcement through the first large repayment](docs/latency.svg)

For 50,000 stUSDS, moving entry from minute one to minute 31 reduced modeled profit by **76%**. Waiting until one block after the first large repayment produced **+4 USDS** before gas. The discount briefly widened again between minutes 31 and 91. Timing estimates depend on the sampled blocks.

**The strongest challenge to the thesis** is that buying two minutes before the post would have earned 1,368 USDS on the same share count. Buying on 23 November would have earned 6,876 USDS while bearing about a week of uncertainty. The news rule gave up upside in this episode. Its value depends on whether it avoids enough failed recoveries elsewhere.

[Full results and block links](docs/results.md) · [Data provenance and formulas](docs/method.md)

## How much capital could this absorb?

In a separate test we let the share count vary with the USDS budget. Increasing principal from 250,000 to 500,000 USDS added only **218 USDS** of modeled vault profit. That is roughly **8.7 basis points** on the extra capital. Ten basis points of incremental costs would erase that marginal gain. The largest profitable quote and the best use of capital can differ.

At a 500,000 USDS budget, switching the exit from vault redemption to Curve resale changes the modeled gain of 2,492 USDS to a loss of 5,716 USDS.

Suppose extra costs equal 20 basis points of principal plus 50 USDS. On the 50,000 stUSDS position, full redemption earns **939 USDS**, while a 10% cut to proceeds loses **4,559 USDS**. In that two-outcome scenario, full payment must occur more than **82.9%** of the time to break even. This is a hurdle derived from assumed losses. One event cannot estimate that probability.

At one such successful 50,000 stUSDS trade every two years, the illustrative average contribution is only **469 USDS per year** before losses, idle capital and research overhead. A dedicated operation needs more independent opportunities or a cheaper way to share infrastructure.

## What to test next

Use [Pharos failure scenarios](https://pharos.watch/learn/scenarios/) to define what could impair each asset and what would restore withdrawals. Compare a price alert with a rule that also demands evidence of repayment. Count missed trades and permanent losses. Group correlated tokens by incident. Keep future outcomes out of every signal.

- [Monitoring rules](docs/monitoring.md) cover stUSDS, Polymarket pUSD and the separate opportunity to supply liquidity when borrowing rates rise.
- [Research protocol](docs/protocol.md) defines the benchmarks, evaluation windows, execution constraints and criteria for rejecting the thesis.

## Reproduce the study

Run from the repository root with Python 3.10 or newer. The offline commands use only the standard library. No wallet or API key is necessary.

```sh
python3 -m research.report
python3 -m research.report --route curve
python3 -m research.report --entry 26528850
python3 -m research.report --haircut-bps 1000 --friction-bps 20 --fixed-cost 50
python3 -m research.report --build
python3 -m unittest discover -s tests -v
```

The optional [archive verifier](research/chain.py) uses curl and read-only Ethereum RPC calls. This repository contains historical research and a proposed evaluation design. No orders were placed. No live signal or track record exists.
