# LXIII · When a signed payment is compulsory

[Forecast](campaign63_choicesforecast.md) · [LXII signed stock](campaign62_choicesstock.md) · [Eighth payment and two withdrawals](sixtythree/choicescalendar.py) · [Masks and charges](../artifacts/campaign63/choicescalendar.json) · [Two shifts](sixtythree/choicesretime.py) · [Every overlapping pair](../artifacts/campaign63/choicesretime.json)

These tests use three different contracts on the 538 tape. The two entrances to the fifth fixed call ask for an optimal prefix. The appointment problem asks for a full signed balanced word. The rights at 42–45 use reversible excursions and charge separate demonstrations.

## A single operand certifies the cutoff

At the existing caps eight and fourteen, take the [two individual optimal graphs](../artifacts/campaign62/choicesshare.json) for debts 137714 and 132356. For each graph start with vertex one and advance every allowed action at each date, keeping the entire set of reached vertices. No optimal path has finished by date eight. All possible eighth actions on the first graph reduce to the payment $(1,773915,773907,2871097)$. On the second there are thirteen, but every one restores **772635**. The first does not. This one-bit test is enough without synchronizing any state pairs. The old seven-action word is checked against both sets of edges in sequence and every reached node has an optimal completion. Thus the delay is exactly seven. This also supplies a check on the [horizon-dependent dispatch bound](campaign63_choicesroute.md), where the corresponding charge test separates early schedules but leaves a second optimizer.

## Moving two appointments

Keep the [130 old signed occurrences](fiftysix/_paid538.json), the compulsory opening and any subsequence after it. Permit up to **two** retained old actions to move across arbitrarily many fixed calls, maintaining nondecreasing assigned dates. Keep disjoint adjacent swaps of disjoint actions on one assigned date and unrestricted interspersed insertions on the two exterior labels. Retain the full verification of stock, loans, payments, greedy advancement of all sixteen calls, and terminal balances. **The minimum is still 65 joins.**

As in [LXI](campaign61_choicesrepair.md#why-this-search-is-small), the disjoint lower bound leaves 335 contacts. Both exterior labels must appear, hence old length at most 124 under the target of 128 actions. Each of 63 labels with two occurrences has opposite signs and a single keep bit. The label with four occurrences has four bits and its own balance table. This leaves 67 Boolean variables.

For each of the two changed occurrences $i<j$ form intervals of dates $1,\ldots,16$ separated by the fixed calls touching its terms. Each interval fixes all relative dates seen by those terms. Clamp each original date to the desired interval, giving $x,y$. When $x\le y$ these choices force the fewest deletions. Indeed shifting earlier forces deletion of earlier unshifted occurrences with strictly later dates, and shifting later has the dual effect. A clamped date left unchanged needs no second appointment. If $x>y$ and the first lower bound exceeds the second upper bound, that pair is impossible. Otherwise:

* If $x$ fits the second interval, use $x,x$. The second cannot have been clamped earlier, since that would make its upper bound $y<x$. Thus the first must move to the right, and $x$ is its lower bound. Every admissible pair moves both at least that far.
* Otherwise use $y,y$. Now $y$ is the upper bound of the second, and the original order and feasibility force $x$ to be at most the original first date. Every admissible pair moves both at least as far left.

This includes dragging an otherwise unchanged appointment just enough to make room. Delete every unshifted occurrence inverted by these new dates. Any further permitted swaps involve disjoint terms, so they do not affect any single term history.

For each untouched term build the [LXI table](campaign61_choicesrepair.md) at the new appointments. The cache key is the count of earlier touching fixed calls at each occurrence, with the old order retained between them. The forced deletions ensure correctness on the retained subsequence. Exempt every term on the two exterior labels. Propagate all 335 candidate pairs together, splitting off exactly those exempt from a table when it would force an assignment. A conflict excludes only nonexempt pairs. Try both settings of each remaining free bit. This is equivalent to running the same Boolean tests for each pair independently.

| Filter | Result |
|---|---:|
| Appointment representatives including no move | 16,438 |
| Recursive visits under the five-million guard | 94,568 |
| Complete record occurrences, including repeats | 33,022 |
| Distinct pair and retention records | 8,057 |
| Different exterior pairs represented | 114 |
| States of the final replay | 71,764 |
| Successful words through 128 actions | 0 |

For this last replay, [release all appointment checks](sixtytwo/choicesredate.py) and let the actual greedy clock impose the dates. Even swaps across previously distinct dates are permitted. With the signed checker otherwise unchanged, every new record fails. The former one-change family had 5,259 records. The original feasible word still attains 65. These exclusions apply even to other assignments producing one of the tested records. Arbitrary new overlapping histories remain open.

## Two physical prefix withdrawals

Buy fixed demonstrations at date 42, then face two withdrawals on dates $t,t+1$ for $42\le t\le44$. The protected early rights remain valid. A withdrawal forbids the corresponding **late** prefix and all its continuations. The second loss chooses among surviving physical prefixes. Earlier purchases can still cover their original requests. At a service date the full 64 requests must be met by these early rights and some surviving offers at that date, with singleton fallback. Charge each reserved right once, then the required late demonstrations. We minimize the worst price across both possible service dates and losses, so no policy may pick a different early set according to the loss or service date. A buyer serving two separate batches and charging the sum of their late purchases would have a different objective.

| First withdrawal date | No reservation | 62 | 65 | 61 | 62,65 | 62,61 | 65,61 | All three |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 42 | 58 | 58 | 57 | 10 | 58 | 8 | **7** | 8 |
| 43 | 62 | 58 | 57 | 9 | 58 | 8 | **7** | 8 |
| 44 | 62 | 58 | 57 | 10 | 58 | 8 | **7** | 8 |

The rights are the [LXI labels](../artifacts/campaign61/choicesexpiry.json). Buying a singleton early never improves a price since its same fallback remains available. The sole best one-right choice is **61**. The second protected right 65 buys back the original price seven on every date. Their two masks leave five requests, payable as singletons. The no-loss price at 42 already gives the lower bound. Buying all three also commits to a dominated offer. The maximum in each column is over physical withdrawals, with the original first-date price 58 on removing 61 at 43 retained as a separate test.

For verification rebuild all [LXII shortest predecessors](sixtytwo/choicesdates.py). A trunk prefix still permits every departure from that date on. For a departed prefix keep its date of departure and all subsequent vertices. The exact parent of each child is then obtained by truncation. These are the lists in archive order, with parent positions counted from zero.

| $t$ | First offers | Following offers | Their parent positions |
|---:|---|---|---|
|42|62,65,61|64,63,62,61|1,1,0,2|
|43|64,63,62,61|57,57,60,59,58|0,1,2,2,3|
|44|57,57,60,59,58|56,56,57,57,58|2,3,0,1,4|

For each pair of withdrawals remove the first vertex and its children, then one surviving child. To price each date enumerate subsets of distinct surviving masks. Add the number of early rights, the size of the selected subset and the cardinality of the complement of the joint union. Taking a maximum before minimizing over early purchases retains the original information order.

Now forget the parent endpoints and retain only the necessary containment of each child mask in its parent's mask. Respectively 2, 16 and 64 abstract attachments remain. The no-reservation bills can range over 58–64, 61–62 and 62–64 at the three starts. With only 61 held, at start 43 the range is **9–10**. The two-right optimum however is unchanged across every attachment. In the reverse direction, one can therefore certify the price-seven reservation using the coarse masks alone while those same data cannot certify the one-right charge. This gives another concrete test of the [conditional value of retaining a label](campaign63_choicescal.md).
