# What Pharos showed, next to the chain

Pharos data in [data/pharos.json](../data/pharos.json), read 2026-12-06T15:04 UTC. Dated daily files never change; page extracts are verbatim snapshots and can differ from the live pages. Dated files exist for 24 days from 2026-09-16 to 2026-12-05; none between 2026-11-07 and 2026-12-05.

## Daily scores

Safety score and grade, DEWS stress score and band (Pharos's depeg early-warning system), and liquidity score. DEWS does not cover NAV tokens such as stUSDS.

| Date | stUSDS safety | stUSDS liquidity | crvUSD safety | crvUSD DEWS | crvUSD liquidity | Method |
|:---|---:|---:|---:|---:|---:|:---|
| 2026-09-16 | 71 B | 35 | 72 B | 17 WATCH | 74 | safety-score v9.49 |
| 2026-09-20 | 71 B | 36 | 72 B | 15 CALM | 68 | safety-score v9.5 |
| 2026-09-22 | 72 B | 36 | 73 B | 13 CALM | 74 | safety-score v9.8 |
| 2026-09-25 | 72 B | 36 | 72 B | 7 CALM | 74 | safety-score v9.92 |
| 2026-09-27 | 72 B | 36 | 73 B | 9 CALM | 68 | safety-score v9.92 |
| 2026-09-30 | 72 B | 36 | 72 B | 13 CALM | 74 | safety-score v9.94 |
| 2026-10-03 | 72 B | 47 | 44 D | 11 CALM | 74 | safety-score v10.0 |
| 2026-10-05 | 63 C+ | 46 | 44 D | 16 WATCH | 76 | safety-score v10.07 |
| 2026-10-07 | 63 C+ | 45 | 44 D | 18 WATCH | 75 | safety-score v10.09 |
| 2026-10-09 | 62 C+ | 46 | 44 D | 20 WATCH | 73 | safety-score v10.12 |
| 2026-10-10 | 62 C+ | 46 | 44 D | 17 WATCH | 72 | safety-score v10.14 |
| 2026-10-12 | 62 C+ | 46 | 44 D | 14 CALM | 73 | safety-score v10.17 |
| 2026-10-14 | 62 C+ | 46 | 44 D | 14 CALM | 72 | safety-score v10.17 |
| 2026-10-17 | 62 C+ | 49 | 44 D | 17 WATCH | 73 | safety-score v10.21 |
| 2026-10-19 | 62 C+ | 49 | 44 D | 13 CALM | 71 | safety-score v10.22 |
| 2026-10-22 | 63 C+ | 49 | 44 D | 15 CALM | 74 | safety-score v10.27 |
| 2026-10-24 | 65 B- | 49 | 69 B- | 14 CALM | 72 | safety-score v10.33 |
| 2026-10-27 | 65 B- | 49 | 69 B- | 20 WATCH | 74 | safety-score v10.34 |
| 2026-10-28 | 65 B- | 49 | 70 B | 15 CALM | 71 | safety-score v10.36 |
| 2026-10-30 | 65 B- | 49 | 70 B | 15 CALM | 77 | safety-score v10.37 |
| 2026-11-01 | 69 B- | 47 | 64 C+ | 15 CALM | 69 | safety-score v10.41 |
| 2026-11-03 | 69 B- | 46 | 64 C+ | 18 WATCH | 69 | safety-score v10.42 |
| 2026-11-07 | 69 B- | 47 | 64 C+ | 17 WATCH | 67 | safety-score v10.43 |
| 2026-12-05 | 63 C+ | 71 | 65 B- | 19 WATCH | 79 | safety-score v10.60 |

## Notes and watchpoints, verbatim

**[stUSDS profile](https://pharos.watch/stablecoin/stusds-sky/)**

> Loan repayment restores some stUSDS withdrawal capacity
> On November 30, Rune Christensen reported repaying 69 million USDS through a Galaxy-led SKY sale, with 5.55 million USDS still owed. Sky’s dashboard showed 83.77% utilization and $17.4 million available for withdrawals that day. Holders can redeem only while the pool has unused USDS.
> stUSDS depositors supply USDS to borrowers who pledge SKY, the protocol’s own governance token. In return, depositors earn the stUSDS Rate and take the first loss if the collateral falls short. The value of that collateral can fall just when the protocol is under stress. Withdrawals draw on the pool’s unused USDS. A borrower repayment can free funds immediately, as holders saw on November 30, but other holders can draw down that liquidity before a withdrawal clears. Pharos measures this limit from the contract. The C+ overall grade reflects the additional risk holders take relative to senior sUSDS. Sky governance controls whether liquidation auctions can run. Auctions were disabled during the November liquidity squeeze. If an auction raises too little to cover the debt, the shortfall reduces the USDS each stUSDS share can redeem.
> Auction shortfall is socialized directly to stUSDS holders through cut(), which lowers chi and therefore redeemable USDS per share. Governance can zero the branch line to halt new Lockstake borrowing and can stop the Clipper; the reviewed implementation assumes Maker emergency shutdown cannot be triggered and requires any system shutdown to be orchestrated by governance. At the reviewed block the Clipper was fully stopped, branch debt remained positive, and no auction debt was active.

**[crvUSD profile](https://pharos.watch/stablecoin/crvusd-curve/)**

> At block 26,521,651 the five PegKeeper pairs held 1.19M USDC, 1.59M USDT, 4.88M PYUSD, 1.23M frxUSD and 0.175M GHO, reported separately rather than summed as dollars. Independent get_dy quotes against each pool's unchanged state totalled 11.36M crvUSD of input to receive 99% of each pair's counter-asset reserve. This sums crvUSD inputs only, not a simulated sale or the resulting peg.
> Only PegKeeper contracts redeem; holders exit through markets.
> Peg Stability Reserve (PegKeeper) contracts deposit or withdraw pre-minted crvUSD into Curve pools paired with USDC, USDT, PYUSD, frxUSD, and GHO to restore the peg; borrow rate adjusts dynamically, rising when crvUSD trades below $1 to incentivize repayments

**[crvUSD case study](https://pharos.watch/learn/case-studies/crvusd-exploit-trilogy/)**

> Three exploit-driven stress events across two years each pushed crvUSD off peg by single-digit percentages, and each time it recovered within hours.
> A freshly deployed Resupply market using a crvUSD-denominated CurveLend vault share (cvcrvUSD) as collateral was hit by an ERC-4626 empty-vault donation attack roughly 90 minutes after launch. A rounding-to-zero bug in the exchange-rate calculation bypassed the solvency check, letting the attacker borrow the market's full ~$10M reUSD limit against 1 wei of collateral for about $9.5M net. The downstream sell pressure pushed crvUSD to roughly $0.968, a ~3.2% deviation, before recovery; Resupply paused the market within about an hour.
> PegKeeper inventory and reach: a sharp one-sided dislocation can temporarily exhaust the reserves' ability to act, as in the 2024 upward depeg.
> Founder and whale loan concentration: outsized CRV-backed positions on LlamaLend and external lenders remain the most likely re-trigger for crvUSD stress.
> Downstream dependencies: protocols that borrow crvUSD or use its spot price as an oracle (UwU Lend, Resupply) extend the risk surface beyond Curve's own contracts.

## Cross-checks

| Claim | Source | Chain | Verdict |
|:---|:---|:---|:---|
| Resupply exploit pushed crvUSD to about $0.968 (June 2025) | Pharos case study | Lowest 10,000 crvUSD sale every five minutes, 25–27 June: 0.9994 (USDC pool), 0.9989 (USDT pool) | Not seen in the main PegKeeper pools; the low was elsewhere |
| All-time low $0.9547 on 5 Dec 2025 | CoinMarketCap | Lowest every five minutes, 4–6 Dec: 0.9998 (USDC), 0.9993 (USDT) | Not tradeable at size in the main pools |
| No crvUSD or stUSDS depeg events between 2026-09-07 and 2026-12-05 | Pharos depeg export (43 events) | crvUSD/USDC pool at 0.9852 at 21:09 UTC on 29 Oct 2026, while the USDT pool stayed near peg | Agrees for crvUSD as a whole; the dip was one pool |
| stUSDS: $17.4 million available for withdrawals on 30 Nov | Pharos note citing Sky's dashboard | Vault spare cash 26.4M at 20:09, 22.0M at 22:11, 66.6M at 11:59 on 1 Dec | Consistent with a reading later on 30 Nov; the note gives no time |
| PegKeeper pairs held 1.19M USDC and 1.59M USDT at block 26,521,651 (29 Nov) | Pharos crvUSD profile | On 2026-12-06: 0.88M USDC and 0.61M USDT in the same pools | Same order of size: thin stablecoin depth behind crvUSD |
| stUSDS grade 69 (B-) on 7 Nov, 63 (C+) on 5 Dec, no DEWS | Pharos daily files | Vault spare cash was under 1 USDS at every snapshot from 18 Nov until repayment on 30 Nov | Grades did not flag the freeze; no file was published during it |
