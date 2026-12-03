# Can public repayment evidence improve a price signal?

**Proposed study.** The stUSDS example informed the design and belongs to the development set. The thresholds below are proposals to freeze before collecting a new evaluation sample. The repository implements a historical quote replay only.

## Sampling and decision time

Build a dated universe of redeemable lending vaults, including discontinued assets. Archive the protocol rules and available routes as they existed at each observation. Keep unrelated mechanisms such as bridged wrappers in separate cohorts.

For each block, store the block hash, event publication time, first local receipt time and first block on which the decision could execute. Record quoted position size, NAV, withdrawal capacity, expected loan repayment and source. Add the bid for a forced sale and the actual borrowing constraints. Missing data triggers a recorded abstention. Preserve idle periods to measure false alerts.

Open an episode when the target cannot fully redeem and trades at least 1% below NAV for five consecutive minutes. Close it after 24 continuous hours of restored capacity and a discount below 0.25%, or classify it as unresolved after 30 days. Merge overlapping episodes with the same borrower or funding shock. Report both the episode count and independent shock count.

## Competing rules

| Rule | First eligible entry during the episode |
|---|---|
| Price baseline | The discount first meets the episode rule. |
| Public news | A named counterparty publicly commits to funding repayment. |
| Repayment and capacity | The commitment specifies enough net proceeds to cover the target after a predefined competing-withdrawal stress, with no known impairment exceeding the discount. |
| On-chain confirmation | The vault records the repayment and has enough available cash. |
| No position | Leave capital in the same cash benchmark throughout. |

Require a fresh positive spread after estimated costs for every purchase. Allow one entry per policy per incident. Use the same capital ceiling, collateral constraints and forced-sale logic. Run the first eligible block after a 60-second processing delay, then repeat at 5, 15 and 30 minutes. Quote each size independently. For each asset freeze the target share count using pre-event NAV and a common risk budget.

**Exit rule.** Attempt full redemption at the first feasible block after entry, allowing one block for submission. At 24 hours, try a full secondary sale. If neither route works, report trapped capital and ongoing debt. Use zero proceeds as a conservative stress and separately track later recoveries. A write-down immediately invalidates the old NAV. Reprice against realizable value and attempt the first available exit. Record every rejection, partial execution and gas charge.

## What to measure

The primary comparison pairs each incident’s net profit under the repayment rule with its profit under the price rule. Include zero incremental profit for abstentions relative to idle cash. Charge gas, interest, failed orders, collateral opportunity cost and time out of the cash benchmark. Record cash tied up and worst liquidation value during the hold. Report P&L per incident, P&L per capital-day, profitable capacity, worst loss and the fraction of alerts that permit a complete exit.

Use chronological evaluation with entire shocks kept together. Remove overlapping outcome windows across splits. Compare results with and without the best incident. Resample independent shock clusters for uncertainty intervals once enough exist. With only a few shocks, publish individual outcomes and sensitivity ranges. More blocks around the same loan add price detail without increasing the independent sample count.

If sufficient independent data accumulate, estimate competing probabilities of full redemption and impairment by 24 hours, leaving unresolved exposure as a third state. Start with a regularized model using discount and capacity. Add concentration and repayment coverage one at a time. Compare held-out probability calibration and Brier score with a constant historical base rate. Use scenario payoffs to translate those probabilities into expected net P&L. A better forecast matters only if it improves the executable decisions.

## Capital decision

Reject deployment if incremental profit disappears at realistic delays, relies on a single shock, or fails to cover the cost of monitoring and unused capital. Require a prospective paper log with dated decisions and independent review of every failed exit. If the historical sample stays too small, keep the result inconclusive.

For budgeting, multiply independent opportunities per year by expected after-cost profit per opportunity, then subtract annual infrastructure expenses and the cost of reserved capital. Stress shared failures jointly. The break-even probability in the [worked example](results.md) is a sensitivity calculation, never an empirical probability estimate.
