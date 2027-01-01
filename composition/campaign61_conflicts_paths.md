# LXI · Which signed histories share a physical decision?

[Deletion prices](campaign61_conflicts.md) · [Release and seating checks](sixtyone/conflicts_paths.py) · [Actual orders](../artifacts/campaign61/conflicts_paths.json) · [Insertion check](sixtyone/conflicts_retire.py) · [Insertion archive](../artifacts/campaign61/conflicts_retire.json) · [Ordering marks](campaign61_conflicts_flags.md)

An apparent conflict of three sign requests disappears on every one of the eight original paths when the whole order can be chosen. Adding just one client who asks **which label has arrived** can produce an essential five-way conflict. This distinction between signs and trajectories also changes how much of a seating policy must be announced.

## A sign along one order

Use the [eight LVII reversal tables](campaign57_turnarchive.md#the-six-outside-decisions). Each concerns one previously chosen predictor and triple. An order releases the six remaining centres one by one. At date $j$ the bit is one if the resulting cumulant has the opposite sign from the original one. Keep all 720 orders as different actions. One client prescribes one bit at one time. Ignore dates whose sign is already forced when comparing conflicting answers on the remaining dates.

* The line predictor on 3,10 original varies only at date two. Its square predictor varies on one through four. On 3,10 Euler only the square's date one varies. On 3,11 shuffled square the dates are two through four. The other four tables have no varying dates. For **each table separately** every bit pattern on its varying dates occurs, so the forecast of a surviving triple fails.
* Sharing the same order between the two 3,10 original predictors gives exactly two minimal failures. A line reversal at two requires a square reversal at two. With a square reversal at three it also requires one at four. Impose the opposite bit at the consequent in each rule. The other prescriptions remain free outside these two clauses. The two predictors use different selected cells on the same release labels.
* Ask additionally whether one named centre has arrived by one date, from one to five. Across the 30 separate extensions of the original square table the counts of minimal failures using that new reading are 39, 9, 7 and 3 at sizes two through five. Examples include the first three bits $101$ with centre 6 absent through date two, and all four bits $0110$ with centre 7 absent at date one. For the latter, orders
  $176459,617459,514679,517469,716459$
  violate respectively only the first, second, third, fourth and fifth clients. Exhausting the 720 orders finds none serving all five. At unit price each of these examples costs one deletion. The other predictors produce only pairs or triples under this intervention.

The archive groups orders by answer word, tests every partial prescription and saves a private witness per essential request. The highest alternating subset coefficient stays zero on 3,11 shuffle. Tying the first two labels of its release list into a single step changes the five-variable coefficient to $-2$. This coefficient uses inclusion and exclusion over subsets. The [ordering jets](campaign61_conflicts_flags.md) instead weight each physical permutation.

## One additional order at a time

For the square predictor of 3,10 original choose in turn

$$
517469,\quad167549,\quad154769,\quad176459,\quad157469 .
$$

Request reversal on dates one through four. Each of the first four orders fails just its respective date. The last order serves all. With only the first three installed there is an essential triple. Among the 717 possible single additions, four cure the triple and replace it by an essential quadruple, fourteen cure both, and the rest leave the old triple. This is precisely the old distinction between admitting [stock 12 or stock 8](campaign61_conflicts.md#the-lag-and-shelf-tests) with slot 10 held out. The same count of resolved old failures cannot predict the next decision.

## Seating and the first retirement

Keep [the first ABABA stock](campaign60_walkcellsseats.md) and its three initial decisions $0,8,64$. In that order the refusals on masks $256,264,136,48,56,88$ are $3,4,56$ in binary-set notation. This is the same partition as on the six lag clients, so **every** deletion price agrees under that identification. On the full 2,048 requests the three respective prices are 752, 64 and 640. Each is computed from all 256 compressed masks with multiplicity eight.

For the eleven maximal requests of [the retirement game](campaign60_observations_dates.md) one initial decision can cover six. Now require one common trajectory through first retirement. Here $b$ bounds the number of callback groups after the permitted disclosure at each tight response. The table counts nonempty subrosters that can use a common trajectory, allowing the best trajectory per subroster.

| $b$ | Feasible subrosters | Largest served together | Deletions on all eleven |
|---:|---:|---:|---:|
| 1 | 11 | 1 | 10 |
| 2 | 32 | 4 | 7 |
| 3 or more | 42 | 5 | 6 |

For a stored trajectory discard requests outside its initial seat. At each tight callback form the projected union reports. If a group cannot share a reply, split it in every proper way and minimize the sum of the two prices. Otherwise it costs one. Take the largest price over the callbacks, since responses may vary between them. The no-attack terminal adds no further failure for this family. Finally take the minimum over the stored trajectories. This produces exactly as many feasible rosters at each price as the earlier exhaustive LX counts, hence misses none. For instance the path $64,192,392,272,32$ serves request subset 54 with two and 310 with three. This equality concerns these eleven requests and this timing. It gives no general preservation theorem for an arbitrary list of optimal trajectories.

## A sharp ten-way conflict on sixty names

Keep the two [LX nested installations](campaign60_observations_dates.md#a-last-decision-in-two-histories-with-the-same-price-target) and their first six moves. Change the next two retirements to fixed seats 40 and 50 and insert the same outsider $i$ twice. Lose seat 51 and select letter $j$ at threshold one. Write $X_i$ for the clauses hit by $i$ outside the issue union. There are 1,080 choices with $X_i$ nonempty among 1,188 letters.

Both insertions meet their targets. The smallest partial has two original names and every outsider meets it, giving three at the first insertion. The repeated outsider still has only two hits on an originally empty clause at the second. After excluding all three seats the other 57 names still cover the whole issue union, with each occupied letter repeated at least twice. Thus the exact final success rule is

$$
X_j\not\subseteq X_i.
$$

A letter with empty outside incidence never succeeds. For any menu, history $i$ refuses precisely the available letters with outside incidence contained in $X_i$. In a minimal failure no two histories can have comparable supports, since the one refusing fewer letters would be redundant. Conversely for any antichain, admit as final letters precisely its members. Each history now refuses only itself. Thus the **maximum size of a minimal inconsistent family over selectable menus equals the width** of this inclusion order. More strongly, with a fixed set of available answer supports and arbitrary histories, any minimal failure has a private answer per history. These answers form an antichain by the same argument. The maximum over submenus of the allowed answers is again their width.

Both charts give 57 outside supports. The archived ten-chain decomposition bounds the width from above. Representatives
$216,378,828,864,1151,917,935,1007,1097,1133$
attain ten. With the full stock there is instead a greatest support, represented by 1080. Its 102 histories fail even alone, and one action serves all other histories simultaneously. The whole deletion price is 102. Restrict only the final move by its number of adjacent swaps from the issued physical order at seat 51. The comparison retains every earlier outsider history.

| Swap cap | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Available outside supports | 12 | 14 | 40 | 44 | 45 | 48 | 51 | 55 | 55 | 57 |
| Width | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 9 | 9 | 10 |
| Full roster deletion price | 555 | 153 | 153 | 102 | 102 | 102 | 102 | 102 | 102 | 102 |

For the old triangle $180,809,845$, as many as 802 final outsider letters rescue all three. Cheapest is 1116 at one swap. Its own history refuses the first two old letters as well as itself, so 845 and 1116 already form a failing pair on the enlarged palette. Only four additions both cure the old failure and make the new four histories essential. These are 863, 881, 917 and 935. Cheapest is 881 at five final swaps. Its actual insertion choices at seats 40 and 50 cost four and five swaps with raw orders 18 and 19 and arrival data $(30,53,1)$. The final choice 881 uses order 18. The archive checks all sixteen history and action combinations in each chart by direct threshold counts as well as the inclusion criterion.

On the antichain palette one bit selecting two distinct responses removes the obstruction, whatever its size above one. With $e$ announced erasures of installed positions one needs and suffices to have $e+2$ positions when at least that many distinct antichain letters are available. Fewer leave at most one answer, and any two distinct survivors work. With a greatest support and the complete roster even unbounded messages cannot remove the 102 inherently impossible histories. This is a return test for [the paid Jones menus](campaign61_conflicts.md#paying-for-a-menu-then-losing-one-state) where multiple failures can instead persist after a second action is admitted.
