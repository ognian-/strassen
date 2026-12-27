# How much does exact payment cost on word 538?

[Prediction](fiftyfive/inventory_plan.md) · [LIV repairs](campaign54_stock.md) · [Prices and signed witnesses](fiftyfive/_returns538.json) · [Search verifier](fiftyfive/_pricecut.cpp) · [Original-language replay](fiftyfive/pricecut.py) · [Certificate](../artifacts/campaign55/pricecut.json)

Word 538 admits a **67-join** exact repair at peak 31, down from 206. Every exact repair needs **at least 31 joins**, even with the peak relaxed. The older minimum of 24 for nominal terminal stock remains sharp. The price intervals below count the compulsory opening, all later joins and no fixed calls. Every successful history has equally many payments.

| Allowed changes | Lower bound | Achieved |
|---|---:|---:|
| Delete instructions from the 225-join witness, preserving their order | 206 | 206 |
| Delete from its 206-join subsequence | 206 | 206 |
| Delete and reorder the 206-join subsequence | 118 | 157 |
| Keep the 24-join nominal schedule and insert closed walks | 44 | 102 |
| Use any signed sums within the 129 auxiliary terms of the 206-join subsequence | 63 | 67 |
| Choose any legal repair | 31 | 67 |

“Reorder” allows dates to be reassigned by the greedy execution, keeping the signed pair and the choice of opening or payment. These bounds compare endpoints. They do not require a legal path of successive edits between them.

## The unrestricted lower bound

Charge each opening of pair \(e\) by \(1+z_e\) and its payment by \(1-z_e\). A balanced history costs exactly its length in auxiliary instructions independent of \(z\). The [price list](fiftyfive/_returns538.json) sets 485 entries to −1, 412 to +1 and all others to zero. Thus every edge has nonnegative integer cost. I obtained the prices by optimizing the least charge through the first five fixed calls over the forward graph of [LIII](campaign53_stock.md), then reducing the number of nonzero prices. The verification uses the displayed integers alone. In particular a price of 42 at the fifth call is measured in reweighted units, so it need not count 42 physical instructions.

The cut is the interval from completion of fixed call seven to execution of call eight, counting calls from one. Use the same signed term catalogue and complete legal branch enumeration as in LIII. At the left boundary start with the unique first opening and search forward, always advancing through enabled fixed calls until seven. At the right boundary start with the nominal terminal and no debt and reverse both fixed and auxiliary operations until just before call eight.

* A reversed payment joins its two unprotected signed outputs, recreates the debt and verifies that greedy execution was stalled at the predecessor.
* A reversed opening splits an indebted live midpoint, removes a debt and checks the signed columns, protected and fixed inputs, absence of operand debts, and the missing-input rule at the predecessor. No initial exception is possible here.
* Undo a fixed instruction by the inverse signed operation if present and column-legal. The reverse search can include states with no valid earlier prefix.

Bucket by total cost, including the zero edges in each bucket. Keep the cheapest arrival at each complete state consisting of the fixed progress, live terms and debt multiset. The pair ledger need not be stored for this lower bound, since the search minimizes additive charges over a superset. All counts here are over exact states, with equality checked after hashing.

The forward cost is at least **53**, attained by just two cut states. The reverse cost is at least **7**, attained by 43 cut states. A total of at most 60 therefore forces equality and zero additional cost between the two boundaries. A zero-cost change during that interval could invalidate a state comparison. The checker explicitly verifies that both forward minima **enable call eight immediately**. Thus equality requires an identical state at the two boundaries. The sets are disjoint. Total cost on a complete exact repair is even, giving at least 62 instructions or 31 joins.

## Prices for deleting and reordering

For deletion process the old instruction list from left to right. Keep the current physical state, the signed pair ledger and the minimum number of instructions used. At each step either skip it or try the actual operation after all mandatory advances. A positive residual greater than the number of remaining payments of its pair cannot be cleared. Use the corresponding negative test with openings as well. At a fixed index these data determine every future test, so taking the cheapest arrival is exact. Requiring the old date or letting the executable prefix determine it gives 206 joins in all four calculations on the two witnesses. Reordering the available instructions changes the price. The 157-join trace uses a submultiset of the 206-join trace, retaining exact signs.

For the insertion comparison the old residual has absolute weight 40. An inserted join with a payment cancels at most two units, so at least 20 additional joins are necessary. The new construction adds 9, 37, 26 and 6 joins at fixed dates 5, 6, 8 and 10 respectively. The signed state, debt and position before and after each block agree. Only the block at date eight needs to use all three axes in this construction. [The earlier obstruction](campaign54_stock.md#how-many-axes-must-one-insertion-use) proves at least one such block is necessary on this base.

## Just three new pairs suffice, and all three are needed within that menu

Let \(P\) be the 161 unordered signed pairs of the 206-join trace. Their operands and midpoints use 129 distinct signed terms. There are 310 legal sums within these terms before stock and scheduling tests. The 67-join witness uses only three pairs outside \(P\).

| Additional pair | Midpoint | Lower bound with this pair removed and the other two available |
|---|---:|---:|
| 771641, 2867513 | 2873145 | 116 |
| 775993, 2867513 | 2868793 | 86 |
| 2867513, 2872889 | 2867385 | 71 |

These are lower bounds with unlimited reuse. Every proper subfamily of the displayed extension therefore fails at 67. Other choices among the 310 legal sums may perform differently.

### Checking the lower bounds in the five smaller alphabets

Use the whole forward state graph under the given list of auxiliary pairs, then discard states unable to reach the terminal. The fixed calls and first opening are unchanged. A second price list gives an opening cost \(2-z_e\) and a payment cost \(2+z_e\). These may be negative. A balanced path with \(j\) joins has cost \(4j\). The checker propagates integer distance improvements until the edge inequalities hold, starting from the source, then from the goal in reverse. Each finite value is a path cost. Termination and the inequalities certify shortest distances, including in the presence of zero cycles. A reachable negative cycle on the retained graph would prevent this certificate.

Drop any edge whose best source-to-goal cost through it exceeds the budget. A stronger condition is that a matching opposite use of its signed pair occurs earlier or later on *the same path*. For each signed use \(f\), propagate from the heads of its occurrences with initial distances equal to the best costs through those edges. This gives shortest prefix costs via \(f\). The dual calculation from tails gives suffix costs via \(f\). On each opposite edge \(e\), require at least one of the two bounds through \(e\) and \(f\) to fit. This test permits repeated use of the same hypothetical partner. Hence no realizable exact return is removed. Recompute the distances after pruning. Each of the following budgets eventually disconnects the goal.

| Allowed pairs | Budget | Excluded joins through |
|---|---:|---:|
| \(P\) | 468 | 117 |
| All 310 | 248 | 62 |
| \(P\) plus the last two | 460 | 115 |
| \(P\) plus the first and last | 340 | 85 |
| \(P\) plus the first two | 280 | 70 |

On the 310-pair graph the first distance is exactly 248. There are 1,611 edges on cheapest routes. Only 1,219 survive the opposite-use test, and no complete route remains. This is a concrete gain from combining the whole-pair obligation with the price. The remaining gap within this vocabulary is four joins.

### Finding physical schedules

The positive search used flows on those finite graphs, with flow conservation, signed label balance and, for the deletion and reordering control, the old multiplicities as extra bounds. I varied the costs of travelling far from the nominal route. A balanced flow can include cycles disconnected from the start. Reversible paths to them, travelled out and back, pay for the missing connections while keeping the ledger zero. For the insertion search keep the old path and add circulations accessible by reversible steps. The saved results are executable schedules. Their verification replays the signed inventory, rehydrates the original operations and checks the Plan 29 selector. No lower bound depends on the optimizer or the quality of the connectors it found.

The three additional pairs give an instance of a simultaneous obligation on an actual operating menu. In the reverse direction, one can take the opposite-use test to an RDIC repair with a required compensating patch, retaining the state in which the patch must be feasible. A useful falsifier is a pair whose two members can each occur on a cheap accepting path but can never occur together. On the stock side the next test is to require compatible partners for *two* unsatisfied pairs around the same cut, including their joint travel cost.
