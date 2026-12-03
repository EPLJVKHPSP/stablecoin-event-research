# Reproducing the Ethereum observations

The [snapshot file](../data/snapshots.json) records Ethereum mainnet state after each numbered block. Each hash and UTC timestamp comes from `eth_getBlockByNumber`. Integer fields use decimal strings to preserve precision. USDS and stUSDS have 18 decimals. The debt index uses 27. The USD value of USDS is outside the model.

## What the verifier reads

| Field | Historical call | Interpretation |
|---|---|---|
| `shares` | [Curve USDS/stUSDS](https://etherscan.io/address/0x2C7C98A3b1582D83c43987202aEFf638312478aE#readContract) · `get_dy(0,1,size × 10^18)` | Each size starts with untouched pool state. Fees and size impact enter through the pool quote. |
| `nav` | [stUSDS](https://etherscan.io/address/0x99cd4ec3f88a45940936f469e4bb72a2a701eeb9#readProxyContract) · `convertToAssets(10^18)` | Accounting value of one share in USDS. |
| `max_withdraw` | Same vault · `maxWithdraw(Curve pool address)` | Capacity available to a real share holder. Its own balance can cap the result. Another trader has no reservation. |
| `debt_index` | [Aave V3 Ethereum Core](https://etherscan.io/address/0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2#readProxyContract) · `getReserveNormalizedVariableDebt(USDS)` | Growth of existing variable debt in [USDS](https://etherscan.io/token/0xdc035d45d973e3ec169d2276ddab16f1e407384f). A new borrow can move the rate. |
| `resale_at_exit` | Curve · `get_dy(1,0,entry shares)` at 26,530,394 | Reverse quote for each size at entry 26,528,700 only. The model rejects unsupported pairs. |

For the main example, the target is 50,000 stUSDS. The collector searched for the smallest USDS input in 0.01 increments that met the target. It interpolated between two observed input sizes, then refined the estimate with adjacent Curve quotes. The verifier checks both sides of this threshold at every block. The `target` object records USDS cents, the raw shares at that cost and the raw shares one cent below. The model spends the full cost and assigns zero value to any excess shares. The exit block also records `target.sale`, the Curve quote for exactly 50,000 stUSDS. The six fixed USDS budgets are a separate capacity analysis, available through `--budget`.

The collection used Multicall3 to group historical reads. The verifier repeats each view directly via JSON-RPC batches. Headers came from PublicNode and archive state from dRPC and Blast. Providers can rate-limit requests or change history coverage. To check the entry and exit, run `python3 -m research.chain`. For all 16 records run the following command using a batch-capable archive provider if needed.

```sh
ETH_RPC_URL="https://your-archive-provider.example" python3 -m research.chain --all
```

The public default can also run with `python3 -m research.chain --all`. Keep private provider URLs out of commits. This check compares hashes, timestamps and raw values without rewriting the dataset.

## Time and selection

The [announcement](https://x.com/SkyEcosystem/status/2127409556276044073) ID encodes 2026-11-30 14:28:58.231 UTC. The delay uses publication time, which is earlier than an actual system may receive it. The calculation in milliseconds is `(post_id >> 22) + 1288834974657`. A later foundation article gives the terms. There is no archived feed receipt proving when a trader could have read every detail. The first post is a research anchor.

[First large repayment](https://etherscan.io/tx/0xda2958012a37a246d19d4d127dbbd930408d7c57168f6ac982dae8d70d7649f9) occurred in block 26,529,714. The [later repayment](https://etherscan.io/tx/0x438869d493203bad3cef356d7e34fb1fd93e6a0975ac6090797a59ae11a53bf7) occurred in 26,530,370. The common exit samples the state about five minutes later. We chose these blocks retrospectively. The exit uses knowledge of settlement, so the exercise estimates conditional payoffs. A prospective policy would require an observable withdrawal trigger and a deadline.

## Accounting

Let Q denote principal in USDS, S the shares held for sale, V the USDS value per share and I the debt index. Subscripts 0 and 1 denote entry and exit.

```text
quoted discount = 1 − Q / (S × V₀)
interest        = Q × (I₁ / I₀ − 1)
vault proceeds  = S × V₁
Curve proceeds  = reverse quote for S
modeled P&L     = proceeds × (1 − haircut_bps / 10,000)
                  − Q − interest − fixed_cost − Q × friction_bps / 10,000
```

Quoting a discount against NAV and dividing profit by principal use different denominators. A 1.97% discount can produce a 2.04% trade return after accrual and interest. Interest on existing debt approximates the cost of borrowing. Use `--cash` to remove it. Set a separate charge for the cost of idle capital.

The model requires observed withdrawal capacity to cover the full pre-haircut proceeds. Failed capacity checks raise an error. Haircuts are hypothetical reductions in payout after this check. They do not simulate a queue or a prolonged freeze. Curve resale uses historical state that excludes the hypothetical purchase. Changing the pool’s earlier inventory could change subsequent trades in either direction. Neither route models priority fees, front-running, failed transactions, liquidation or a dollar depeg of USDS.

For a full-payment gain G and alternative loss of magnitude L, break-even probability is L / (G + L). The [sensitivity table](results.md) varies L while keeping funding duration constant. A complete loss still leaves the debt payable.
