# An installed subset can carry the erased bit

[Forecast](sixtyone/issued.md) · [Early and late emergencies](campaign60_rewriting.md) · [Stock enumeration](sixtyone/issued_stock.py) · [All 84 boundaries](../artifacts/campaign61/issued_stock.json) · [Invoice versus decoder](campaign61_issued_peak.md)

Keep the [integral restoration requirement](campaign60_upgrade.md) on the 70 counts with 72 original readings and the six specified possible supplements. At day one a report identifies a group of possible first losses. The buyer **actually installs** a subset $P$ of the recommended list. At a stop now, complete the recommendation. If a day-two message comes instead, first require every installed item in the eventual list. In either case survive any one additional loss among the old or added readings. The report deadline precedes that loss. Both lost addresses are known to the final integer decoder. Count every original first address once.

The day-one *optimal* bit is forced up to exchange. Use 63 for the full list and $m=62,59$ for FIRST, ADVANCED. Take $m$ whenever legal. Thus the groups have sizes $(37,35)$ and $(32,40)$ and bills 397,392 respectively. Let $(r,s)$ be the two early subset sizes for these groups. An editable buyer at day two sees only two current bits. Their labels specify whole lists. A clerk checks inclusion of $P$ and installs any difference. Reading $P$ to choose a different list requires the separate model below.

| Installed sizes | Editable bill | Old bits changed at that bill | Immutable bit and one new bit | Retained old bit and two new bits | Cancellations to recover unconstrained editable bill |
|---|---|---|---|---|---|
| 0 each | 371, 366 | 4, 4 | 376, 371 | 349, 351 | 0, 0 |
| 1 or 2 each | 371, 366 | 4, 4 | 376, 371 | 349, 351 | 0, 0 |
| 3 each | 371, 366 | 4, 4 | 376, 371 | 354, 353 | 0, 0 |
| 4 each | 373, 369 | 9, 7 | 376, 371 | 365, 361 | 8, 7 |
| 5 each | 382, 376 | 0, 0 | 382, 376 | 382, 376 | 16, 14 |
| 6, 5 | 397, 392 | 0, 0 | 397, 392 | 397, 392 | 30, 29 |

Pairs in the body give FIRST then ADVANCED. Bills count the total on hand. Subtract $37r+35s$ or $32r+40s$ for **new** purchases. A cancellation costs one discarded unit, counted separately from the replacements needed to reach the original unconstrained four-list optimum. The cancellation column optimizes anew. The two retained-bit columns also price independent best choices. The archive includes a three-letter suffix and every asymmetric $(r,s)$.

My forecast of four retained items was wrong on **both** installations. Even asymmetrically the largest possible total advance at the independent two-bit minimum is **216**. At the sharp three-item boundary use stocks $(19,50)$ or $(14,42)$, giving 155 or 150 more acquisitions. At four, nine or seven corrections are now necessary, despite paying more. At five the value of correction vanishes entirely. The full early investment control retains the old lists. [LX](campaign60_rewriting.md) allowed the buyer to ignore unnecessary items and asked only how many new ones were needed.

Reading the old inventory at day two has a different effect. If the two subsets differ, this inspection recovers the first bit. If identical, it conveys no information. For instance one installed item per address, of types given by the single-bit masks $(1,16)$ or $(2,8)$, lets an inspector decode the 349,351 plans with two new bits. With no stock, those plans require an explicitly remembered first bit. The same test applies to a legible old invoice. In the equal-size rows from one through five the optimal four-letter retained constructions use distinct subsets. For arbitrary sizes the generator checks whether distinct stocks are available at that price.

## Why the enumeration closes

Fix the late books $A_0,A_1$ of nonempty used lists on each group. They must cover those addresses individually by the **actual** second-loss test. Each $P_i$ may be any subset of the old recommendation intersected with every list of $A_i$. Those intersections give both exact size bounds. To charge the late bill, sum the cardinality of a cheapest usable list at each address. Dropping unused lists can only enlarge the intersection. Every legal list has size four, five or six, so subtract from six the indicator of coverage by a proper list and the indicator of coverage by a four-item list. This computes the sum by two set unions.

For editable bits require $|A_0\cup A_1|\le4$, necessarily with 63 present. Enumerate the other three distinct candidates, allowing any nonempty subbooks. Allocate the union to two first-bit branches of capacity two allowing duplicates. For an address charge one edit exactly when every cheapest usable label in its book lies on the opposite branch. This is necessary and sufficient address by address. For retained bits cap the book sizes separately at the suffix alphabet. For cancellation, enumerate optimal independent late books and all early subsets. On each address minimize $|P_i\setminus M|$ over all cheapest feasible late labels $M$. Summing before optimizing the subset preserves the original one-bit constraint. No inference from mere pairwise compatibility enters these arguments.

## When two kinds of advice save one letter separately

[Announcement code](sixtyone/issued_signals.py) · [Lists and prices](../artifacts/campaign61/issued_signals.json) · [Return to the 148 games](campaign61_issued_release.md)

Transfer the **timing** of the [stock and timing announcements](campaign60_seatcode.md) to a warning about the failed address. Here compare alternative emergency stops with $P$ empty. Give the second buyer a publicly announced group and a suffix under the first bit. Spend the least possible number of purchases with full address knowledge at the late date. To make the test nontrivial, the first buyer must stay near the one-bit optimum. Use the actual forced masks below. Each address on the two rows per installation has a **unique** cheapest legal list.

| Installation | Addresses in order | Masks in order |
|---|---|---|
| FIRST, served by 62 | 5, 10, 16, 26, 27, 42 | 62, 46, 54, 27, 51, 23 |
| FIRST, other | 1, 9, 14, 19, 21, 37 | 51, 53, 63, 61, 31, 23 |
| ADVANCED, served by 59 | 3, 4, 5, 15, 28, 31 | 46, 57, 27, 30, 59, 58 |
| ADVANCED, other | 2, 10, 12, 14, 19, 69 | 46, 62, 39, 63, 29, 30 |

Each announcement isolates one of the two second-row addresses whose mask repeats in the first row. The remaining eleven are one group. Off the twelve addresses use identical announcements for both kinds, grouping the least-index optimal masks five at a time. Erasing the exceptional marker merges all twelve.

| First bill at the full-information late minimum | FIRST | ADVANCED |
|---|---:|---:|
| Five suffixes, either specified kind | 398 | 393 |
| Five, both kinds possible until the suffix | 404 | 432 |
| Five, exception marker erased | 404 | 432 |
| Six, even erased | 397 | 392 |

At a one-unit early premium, transfer a first-row address to the full-list branch. At five letters its mask must coincide with the **other** repeated mask still present in the large group on the second row. The required transfer thus differs between the two announcements. The suffix assignment itself can be completely redesigned for each hint. The obstruction is earlier. To exclude a clever replacement of the bit, enumerate every second early list besides the compulsory 63, including 63 again. Try each supported subset of these twelve addresses for that list. Outside this core take the cheaper supported option since five labels are always enough there. Counting distinct forced masks in each remaining group proves the entries. At the one-unit premium the hidden kind therefore costs exactly **six** for either physical installation. This construction selects public groups prospectively by their repeated labels. It does not assert such announcements arise unassisted. The [damaged-hint test](campaign61_issued_release.md) transfers the same merging operation back to the original stock columns.
