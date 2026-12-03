# How to tell what could break

Start with [Pharos’s failure scenarios](https://pharos.watch/learn/scenarios/). For each asset, identify what the holder owns, who owes the payment and what can prevent an exit. Save the date and the source version. A later correction to a risk profile cannot be used to predict an earlier trade.

## stUSDS · Loan repayment and withdrawal capacity

This is an application of the Pharos framework to the [stUSDS profile](https://pharos.watch/stablecoin/stusds-sky/). Its accounting value changes over time. [Pharos DEWS](https://pharos.watch/docs/dews/#edge-cases) excludes NAV tokens, so the monitoring process needs direct vault observations.

| Question | Measurable input | Decision it changes |
|---|---|---|
| Can the position exit today? | Each block, divide a large holder’s withdrawal limit by the target shares’ accounting value. Track changes in idle USDS and utilization. | A ratio below one starts a watch. Check the actual account before attempting redemption. |
| Could credit losses consume the discount? | Track SKY collateral value against outstanding loans, the largest loan’s share of debt, liquidations, auctions and changes to the accounting value per share. | Stop using the old valuation if the vault records a loss. Skip if the stressed shortfall exceeds the price concession. |
| What would replenish liquidity? | Record signed repayment amounts and conditions separately from negotiations. Compare expected net cash with competing withdrawals and the position’s size. | Model a purchase only while the source of funds is credible and the discounted quote survives. Unknown competing withdrawals require a downside scenario. |
| Can the trader fund and unwind the position? | Query Curve in both directions at size. Check Aave reserve cash, borrow caps, collateral eligibility, liquidation threshold and variable interest. | Reject an unavailable loan. Price the fallback sale when vault access fails. Count a failed exit as exposure. |
| Has the base asset also weakened? | Check USDS against USDC at size and the availability of Sky’s conversion route. | Translate both legs into the investor’s currency before reporting dollar returns. |

A signed deal can improve the odds of repayment without restoring cash immediately. Competing withdrawals could absorb a repayment. Our [sample](results.md) shows an observed withdrawal limit near zero one block later. A repayment announcement alone cannot establish exit capacity.

## Other hypotheses to test separately

**Polymarket pUSD.** [Pharos](https://pharos.watch/stablecoin/pusd-polymarket/#how-it-breaks) and [Polymarket](https://docs.polymarket.com/concepts/pusd#unwrapping-pusd-usdce) identify bridged Polygon USDC.e as the unwrap output. Measure the pUSD purchase cost in native USDC, simulate unwrapping, then quote the USDC.e sale back into native USDC. A profitable round trip requires accessible unwrapping and sufficient downstream liquidity. A pUSD discount can simply reflect the value of USDC.e. Reject the trade if either conversion fails.

**Scarce lending liquidity.** A major depositor’s withdrawal can raise utilization and the rate borrowers pay. The [Spark account of liquidity withdrawals](https://x.com/sparkfinance/status/2124895736122724362) motivates a separate test on [Morpho’s Base cbBTC/USDC market](https://app.morpho.org/base/variable/0x9103c3b4e834476c9a62ea009ba2c884ee42e94e6e314a26f04d312434191836/usdc-cbbtc). Simulate supplying USDC, recalculate the rate after adding cash and measure interest earned before funds can actually leave. Compare with passive lending over the same interval. A short-lived annualized rate spike can yield little income.

## Free starting data

- [Pharos public dependency graph](https://api.pharos.watch/api/dependency-graph/v1) helps identify common exposures. [Modeled dependency scenarios](https://api.pharos.watch/api/dependency-scenarios/v1) describe hypothetical propagation. Neither provides executable quotes.
- The [rolling depeg export](https://pharos.watch/datasets/depeg-history/latest.csv) can seed an event list. It changes over time and lacks complete coverage. Keep future troughs and recovery dates out of decision features. Review [API access terms](https://pharos.watch/api/) for commercial or live use.
- Ethereum archive reads supply the quotes and vault data in this repository. Public endpoints have limits. The offline replay has no external data dependency.
