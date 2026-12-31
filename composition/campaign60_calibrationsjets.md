# LX · Two chances to demand a change

[Forecast](sixty/calibrations.md#specifying-the-second-named-change) · [Earlier prices and physical model](campaign59_addressjets.md) · [Computation](sixty/calibrationsjets.py) · [Masks and laws](../artifacts/campaign60/calibrationsjets.json) · [Checks](../test_composition60_calibrationsjets.py)

**On the direct family four changes buy every address once and no address twice.** Even on the families where advance selection saves some names, hiding a single name until the first budget costs feasibility. On whole banks of correspondences the effect reverses. Naming the failures before picking a backup is worth up to **75** retained words even with the best jointly designed backup as comparator.

## Withdraw twice, then change budgets

Start at the same 74 direct, 68 single-supplier and 18 best-in-both prefixes and four budgets. Before fitting primary declarations choose a subset $M$ of the prefix. After zero, one or two permanent withdrawals, a first budget arrives. The other party may name **one surviving** member of $M$ whose primary bit must flip. Change at most $c$ surviving positions including this one, keeping every survivor and its physical role. Roles outside the prefix may be repurchased subject to that budget's actual admissible lists, including later output erasure and integer inverse. Keep the withdrawals fixed and let each new budget differ from its predecessor. At every such date the designation is optional afresh and measured against the last reply. This version prices the hostile promise first. The ordinary-first comparison for a single occasion remains in [the earlier ledger](campaign59_addressjets.md#the-same-intervention-after-two-physical-withdrawals).

There is an exact full-cap rule for any such finite lists with at least two budgets, nonempty after each permitted withdrawal. Call a position mobile if for every withdrawal leaving it present **every** budget admits both bit values there.

* A mobile subset can be promised indefinitely from **any** installation at full cap. When a name is disclosed choose the opposite bit there and fill all other positions by the witnessing list.
* An immobile name already fails twice. Take the budget that forces bit $b$ at this name. If it comes first and the name is demanded, the original must have been $1-b$. If another budget comes first and this one second, demanding the same name twice requires original bit $b$.

Thus even a separate initial design for every singleton can fail. The obstruction is the parity of the number of earlier demands. It transfers directly to the whole-bank problem when a retained role has only one admissible location. Losing the divided role there is impossible to cover by changing any number of ordinary assignments.

At smaller caps compute all sets of feasible primary bit masks. For each withdrawal let $G_h$ be the set of feasible responses under budget $h$. For a candidate response set $V$, its predecessor contains the bit vectors having a response within the cap and, for each allowed name, some such response flipping it. With $V_h=G_h$ initially, replace
\[
 V_h\ \longleftarrow\ V_h\cap\bigcap_{j\ne h}\operatorname{pre}(V_j)
\]
simultaneously. The intersection of all predecessors gives the permitted starting masks, intersected across all withdrawals. One update prices two occasions. The eventual fixed point prices unbounded continuation by ordinary safety induction. In **every** tested case and at each cap the two-occasion and eventual starting masks agree exactly.

Each entry below is the maximum advance subset size, with counts in parentheses when needed. A dash means even the ordinary promise fails.

| Family | Cap | One occasion | Two or indefinitely |
|---|---:|---|---|
| Direct | 1 | 0 | – (32), 0 (42) |
| Direct | 2, 3 or 4 | cap | 0 |
| Single | 1 | 0 (48), 1 (20) | 0 |
| Single | 2 | 1 (8), 2 (46), 3 (14) | 0 (56), 1 (12) |
| Single | 3 | 2 (8), 3 (60) | 0 (20), 1 (34), 2 (14) |
| Best in both | 1 | 0 (2), 1 (16) | 0 |
| Best in both | 2 | 1 (2), 2 (16) | 0 (10), 1 (8) |

For example on $(2,28,30)$ the middle position works indefinitely with cap two from primary indices $0,1,3,5,7$ in local low-bit-first indexing. Raising the cap to three accepts all eight. If the subset of a given cardinality is first disclosed **after** fitting, intersect all corresponding masks. Already the singleton intersection vanishes for two occasions on every prefix. At one occasion either all names together are safe, in exactly the cases in the full-size column of the earlier experiment, or even the hidden singleton fails.

## Naming an actual node

Retain the [two-market game](campaign59_addressjets.md#two-dates-in-the-same-catalogue), including both signals, all four activation charges and both initial markets. At each switch intersect the protected names with the already purchased prefix. The adversary can demand any one of these positions change. If there are none a single change is optional. No switch keeps the tree, and a switch frees the unpurchased suffix. Carry all possible triples of intercepts at zero, one and two paid changes, take maxima over demands and market paths and minimize over legal decisions. Replace each intercept by its suffix maximum before pruning dominated triples. This preserves the bill at every nonnegative fee. The ledger contains each remaining upper envelope and its multiplicity. A missing slope is $-1$.

* On dates $(1,3)$ exactly the empty set and the first position work in all 416 cases.
* On either $(2,4)$ or $(3,4)$ the fourth position alone works in all 416. The first alone works on 384. **Both together never work**. The first can therefore be a poor intervention even though it can be switched on its own a date earlier. All full hostile tests still fail. The reason is in the actual histories. A choice of the earlier tree constrains which later edits remain available.

On walk 25, activation 11 and signal no, naming the first position at $(1,3)$ gives one direction the bill $\max(10+\tau,2\tau)$ and the reverse
\[
  \min\{10+2\tau,\ \max(12+\tau,2\tau)\}.
\]
The blank-menu law here is $\min(1,2\tau)$. Requiring the actual position can remove a constant ceiling altogether. The [single hostile root](campaign59_addressjets.md#two-dates-in-the-same-catalogue) and the late-four five-edit control refer to different dates.

## How late should the backup be bought?

Use the [seven indivisible ordinary roles and the common divided role](campaign59_addressjets.md#two-marked-assignments-and-a-disjoint-backup). After a first permutation an adversary forbids exactly $k$ of its seven ordinary correspondences. The price is the smaller number of retained words at the two installations. The best backup can be bought before or after seeing this subset.

| $k$ | Keep the 390 first | Optimize both, subset disclosed | First score among best pairs | Backup locked before subset |
|---:|---:|---:|---:|---:|
|0|390|390|390|390|
|1|279|279|390|204|
|2|272|276|277|204|
|3|217|226|275|204|
|4|165|204|218|204|
|5|115|204|218|204|
|6|72|204|218|204|
|7|36|204|218|204|

Sort the 5,040 permutations by score and, for each first permutation, intersect the bit sets of still eligible backups for each subset. Read the best score, minimize over subsets, then maximize over first permutations with first score as tiebreaker. A first score below the best jointly attained at seven can improve no column. With any positive $k$ and a locked backup every position might be named. Hence every correspondence of the first must differ even for one failure. Conversely the old disjoint pair always attains 204. The first redesign is already necessary at two failures and the value of waiting disappears at four. A separate bank having no common physical labels remains at zero.

**Return test.** On the mobile physical prefixes try a request specifying two survivors at once. The single-name test should be replaced by projection onto actual two-bit words. In the reverse direction, let the bank adversary revoke two *successive* subsets relative to the most recent permutation. The first observed gap already shows where the freedom to repurchase a whole backup matters. Test whether a common set of three high-scoring permutations can realize the same recurrence as the adaptive bank.
