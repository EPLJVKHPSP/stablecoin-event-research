# Reproducing the Ethereum observations

The [snapshot file](../data/snapshots.json) records Ethereum mainnet state after each numbered block. Each hash and UTC timestamp comes from `eth_getBlockByNumber`. Integer fields use decimal strings to preserve precision. USDS and stUSDS have 18 decimals. The debt index uses 27. The USD value of USDS is outside the model.

## What the verifier reads

| Field | Historical call | Interpretation |
|---|---|---|
| `shares` | [Curve USDS/stUSDS](https://etherscan.io/address/0x2C7C98A3b1582D83c43987202aEFf638312478aE#readContract) · `get_dy(0,1,size × 10^18)` | Each size starts with untouched pool state. Fees and size impact enter through the pool quote. |
| `nav` | [stUSDS](https://etherscan.io/address/0x99cd4ec3f88a45940936f469e4bb72a2a701eeb9#readProxyContract) · `convertToAssets(10^18)` | Accounting value of one share in USDS. |
| `max_withdraw` | Same vault · `maxWithdraw(Curve pool address)` | The pool's own limit: the smaller of its share value and the vault's spare cash. After repayment its balance binds, so this is not the vault's capacity. Kept as a cross-check. |
| `vault` | Same vault · `totalSupply()`, `convertToAssets(10^27)` (chi), `balanceOf(pool)`; [Vat](https://etherscan.io/address/0x35d1b3f3d7966a1dfe207aa4514c12a259a0492b#readContract) `ilks(LSEV2-SKY-A)` (Art, rate); [Jug](https://etherscan.io/address/0x19c0976f590d67707e62397c87829d896dc0f1f1#readContract) `ilks` (duty, rho); [Clipper](https://etherscan.io/address/0x836f56750517b1528b5078cba4ac4b94fbe4a399#readContract) `Due()` | Inputs to the vault's spare cash, the limit `maxWithdraw` applies to every holder. Another trader has no reservation. |
| `debt_index` | [Aave V3 Ethereum Core](https://etherscan.io/address/0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2#readProxyContract) · `getReserveNormalizedVariableDebt(USDS)` | Growth of existing variable debt in [USDS](https://etherscan.io/token/0xdc035d45d973e3ec169d2276ddab16f1e407384f). A new borrow can move the rate. |
| `resale_at_exit` | Curve · `get_dy(1,0,entry shares)` at 26,530,394 | Reverse quote for each size at entry 26,528,700 only. The model rejects unsupported pairs. |

**Trade size.** The headline example spends 500,000 USDS, one of the six fixed budgets. Alongside it, the results show the most profitable purchase, found on-chain for every entry before the exit. Curve quotes are concave in size, so vault-exit profit rises to one peak and then falls. A ternary search over whole-USDS budgets finds the peak (`sizing.best`) and a bisection above it finds the last budget that still breaks even (`sizing.breakeven`). The search uses exact integers: shares × exit NAV against principal grown by the Aave index ratio, and it fails a budget whose proceeds exceed the vault's spare cash at the exit. The dataset stores the quotes at the best budget and 1,000 USDS either side, and at the break-even budget and one USDS above it. The tests recheck the peak and the sign change from those stored quotes, and `python3 -m research.chain --sizes` re-runs the whole search against the archive. Sizes are searched for the common exit only; the model refuses them with any other exit.

**Timing in hindsight.** [data/stusds_hourly.json](../data/stusds_hourly.json) reads, every 300 blocks (about an hour) from the first snapshot to the exit, the Curve quotes for 300,000, 500,000 and 1,000,000 USDS, the NAV and the Aave index. Each hour is a possible entry, redeemed at the common exit. The best hour is an upper bound: it uses the exit, which was only known afterwards. Collect with `python3 -m research.chain --hourly`; recheck every 24th row with `--verify-hourly`.

The earlier fixed example of 50,000 stUSDS remains in the data as `target`: the smallest USDS input, in 0.01 increments, that buys 50,000 shares, bracketed one cent below. Use `--size target`. The six fixed USDS budgets are a separate capacity check, available as `--size 10000` and so on.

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

Vault spare cash follows the vault's `maxWithdraw` before its holder-balance cap, with the Jug rate accrued to the block timestamp using the contract's rounding. The tests check that `min(pool share value, spare cash)` reproduces the stored `max_withdraw` at every block.

```text
spare cash = max(0, totalSupply × chi − (Art × rate_now + Due)) / 10^27
rate_now   = rpow(duty, timestamp − rho) × rate / 10^27
```

Vault P&L splits exactly into the discount captured at the entry NAV, `S × (V₀ − Q/S)`; NAV accrual during the hold, `S × (V₁ − V₀)`; the exit spread (zero for redemption, the Curve quote minus `S × V₁` for resale); the haircut; interest; and costs. `--entry` prints this split for any replay.

The model requires the vault's spare cash to cover the full pre-haircut proceeds. Failed capacity checks raise an error. Haircuts are hypothetical reductions in payout after this check. They do not simulate a queue or a prolonged freeze. Curve resale uses historical state that excludes the hypothetical purchase. Changing the pool’s earlier inventory could change subsequent trades in either direction. Neither route models priority fees, front-running, failed transactions, liquidation or a dollar depeg of USDS.

For a full-payment gain G and alternative loss of magnitude L, break-even probability is L / (G + L). The [sensitivity table](results.md) varies L while keeping funding duration constant. A complete loss still leaves the debt payable.

## crvUSD

[data/crvusd.json](../data/crvusd.json) holds five event windows. Each window has a 10,000 crvUSD sale quote in the crvUSD/USDC and crvUSD/USDT PegKeeper pools every 300 blocks, and every sixth reading adds signals: total debt and, per mint market, collateral, debt, borrow rate (`amm.rate()`) and oracle price; PegKeeper debt (crvUSD they can withdraw to defend a below-peg price); and both pools' balances. Markets and PegKeepers are discovered from the [ControllerFactory](https://etherscan.io/address/0xC9332fdCB1C491Dcc683bAe86Fe3cb70360738BC#readContract) at each block, so markets added later appear from then on.

The trade rule is fixed in advance: buy at the first hourly reading at or below 0.99 in the USDC pool, sell at the first later reading at or above 0.9975. The purchase is made in the USDC or USDT pool, funded at Aave's rate for that stablecoin, and sold back in the same pool. The size search is the same as for stUSDS, over whole-stablecoin budgets. The timing scan quotes 300,000, 500,000 and 1,000,000 at every hourly reading before the rule's exit. The README headline spends 1,000,000 USDT.

Spot checks read both pools every 15 to 25 blocks over short windows, to test lows claimed by Pharos and CoinMarketCap. The current snapshot reads all four PegKeeper pools at 10,000 and 1,000,000 crvUSD. Collect from scratch with `python3 -m research.crvusd --collect`, redo everything but the hourly windows with `--extend`, and recheck a sample of each part against the archive with `--verify`.

## Pharos

[data/pharos.json](../data/pharos.json) is collected by `python3 -m research.pharos --collect`. It keeps the stUSDS, crvUSD and scrvUSD rows from every dated [daily score file](https://pharos.watch/datasets/scores-latest/2026-12-05.json) Pharos published from September 2026, the summary of its rolling depeg export, and verbatim sentences from the stUSDS and crvUSD profiles and the crvUSD case study, each with its URL. The retrieval time is stored. Dated files should not change, and `--verify` rechecks them. Pages change, so their excerpts are snapshots. No keyed endpoint was used. [docs/pharos.md](pharos.md) sets each Pharos claim next to the chain.

## Yield Basis WETH pool

[data/yb_weth.json](../data/yb_weth.json) reads, every 300 blocks from 20 September 2026, market 10 of the [Yield Basis factory](https://etherscan.io/address/0x370a449FeBb9411c95bf897021377fe0B7D100c0#readContract): yb-WETH `pricePerShare`, supply and staked balance; the Curve WETH/crvUSD pool's `price_oracle`, `get_virtual_price`, `lp_price`, LP supply and balances; and the Yield Basis AMM's `get_debt` and `collateral_amount`. Collect with `python3 -m research.yb --collect`; recheck every 48th reading with `--verify`.

The figures separate:

```text
fees only, plain LP        = virtual price ratio − 1                (Curve's virtual price grows only with fees)
fees only, yb-WETH         = the same × average leverage            (leverage = LP value / (LP value − debt))
hold                       = s + (1 − s) × ETH ratio − 1            (s = crvUSD share of the pool at the start)
impermanent loss           = (1 + LP in dollars) / (1 + fees) / (1 + hold) − 1
yb-WETH in WETH            = pricePerShare ratio − 1                (what DeFiLlama annualizes)
annualized                 = (1 + return)^(365 / days) − 1          (DeFiLlama's compounding, for every column)
```

The volatility entry uses ETH's price from the pool's `price_oracle`:

```text
volatility, 24 hours       = √(mean of squared hourly log returns over the last 24 readings × 8,760)
entry                      = first reading at or above 50% after at least 24 readings below it
exit                       = 72 readings later; no new entry while one is held
APR while invested         = (1 + compounded entry returns)^(365 / days invested) − 1
```

[data/defillama_yb_weth.json](../data/defillama_yb_weth.json) keeps DeFiLlama's daily series for the staked and unstaked pools, read on 6 December 2026 (`python3 -m research.yb --collect-llama`). Its [adapter](https://github.com/DefiLlama/yield-server/blob/master/src/adaptors/yield-basis/index.js) computes the unstaked APR from `pricePerShare` seven days apart and shows falling weeks as zero. Its date is the day a reading ends, so the comparison uses the last hourly reading of each day. On 29 October and 4 December DeFiLlama read before the evening bursts, so its figures for those days are lower.
