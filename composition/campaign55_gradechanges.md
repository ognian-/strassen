# LV · A finite description of the next rotation window

[Prospective transfer](fiftyfive/billing_plan.md) · [Outcomes and tariffs](../artifacts/campaign55/gradebook.json) · [Exact support decisions and dual prices](../artifacts/campaign55/gradechanges.json)

**At a pointwise loss limit of 0.90 there are thirteen different window messages.** Four adaptive membership tests suffice to identify one. Seven fixed tests are necessary. Under strict coverage alone all thirteen merge. On the chronological replay even changing to a different uniform support after every arrival fails at 6,000. At 0.91 there are five supports surviving the entire extension and an online policy can attain the clairvoyant price at every stop in any order.

## Population and prices

Retain the fifteen orders, two degrees, both stopping horizons and all 512 starting positions per degree and window of [LIV](campaign54_windows.md). Keep the original normalization. For areas $A_i$, a rotation assigns loss $(\max A-A_i)/\max(1,\max A-\min A)$ to order $i$. The menu of paid actions consists of all nonempty subsets of orders, equally weighted inside the chosen subset. A different experiment permits arbitrary probability weights. Adding or removing one order costs one unit.

Replayed all 57,344 historical masks. [The independent check](fiftyfive/_grades.py) verifies both rational distributions and the tight lower bound at each of six earlier prices. The first loss of a $4/5$ guarantee over arbitrary mixtures remains 5,136. Strict coverage of the historical five first fails at 5,232. Testing only the worst ties delays the $4/5$ diagnosis to 5,264.

The [new book](fiftyfive/gradebook.py) has sixteen paired windows with starts from 5,744 through 6,224 by 32. Each uses a fresh interval of polynomial arguments, carrying the **same fixed orders and service tariffs** from the window 512 arguments earlier. Only the Boolean prime labels change. The 37,408 column entries give 3,322 positives, checked with SymPy on values below $2^{64}$. The 512 cyclic readouts share data. Independence of those readouts is unnecessary. For a second tariff replace all fees by the historical median for that degree and returned label. Degree four uses 6 and 1,861,571. Degree five uses 21 and 108,941,717. In each pair the first charge applies to a negative. These are service contracts, with no claim about the runtime of the underlying arithmetic on a new argument. In particular the first tariff carries historical fees even if the answer changes.

## Which guarantees survive?

At any cap below one an admissible support must meet each of the nine historical non-worst sets. This leaves 3,105 subsets of the original 32,767. The [integer evaluator](fiftyfive/gradeprices.cpp) scores all of them against every rotation, using two subset-sum tables and exact cross multiplication. Mask $u$ represents the orders at the set bit positions, numbered from zero.

| Population | Best uniform maximum | All attaining masks | Best arbitrary mixture |
|---|---:|---|---:|
| Historical | 15,376,687 / 17,255,889 | 29486, 31278 | .854008128 |
| Historical and new, fixed prices | 8,647,004 / 9,586,605 | 29502 | .881132466 |
| Historical and new, conditional prices | 15,376,687 / 17,255,889 | 29486, 31278 | .854008128 |

For unrestricted weights the fresh samples alone have optima .874643438 and .496483532. The [certificate generator](fiftyfive/gradechanges.py) uses a numerical proposal followed by a rational feasibility check for every rotation. A distribution on adverse rotations attains the quoted price against its best pure order. The first experiment prices additions and deletions. The continuous results set information benchmarks without implying that arbitrary coefficients can be installed freely.

Start with historical winner 29486. At 0.90 and 0.91 its first violation is exactly $41/45$ at rotation 214 of degree five in the 5,808 window. Under the tighter limit the first and third arrivals together leave only 29039. Changing three bits to that support suffices until 6,000, when even this choice fails. Just two arrivals suffice to make the price infinite in another order, namely 5,744 and 6,224. Each is feasible alone on the old population.

At 0.91 the five permanent masks are 29054, 29055, 29502, 29503, 29566. A change to 29502 adds just order four. Waiting until the first violation and then making this change attains the optimum at every prefix of every ordering. Until then the initial support costs zero. Afterwards any rescue costs at least one.

## The minimum description

Fix a grade and let $H$ be the set of old admissible supports. To each new paired window $w$ associate $F_w\subseteq H$ containing the supports passing all 1,024 tests. The sender knows the window. The receiver can be at **any** start in $H$, keeping all earlier obligations. Equal sets admit the same cheapest repair for every such history. If $F_w$ and $F_v$ differ, start at a member of their symmetric difference. On one input it must be retained for zero cost. On the other it must change or fail. Thus the distinct sets are exactly the minimum messages, even if only one optimal decision is requested.

This statement uses the set of windows under consideration, without charging for the sender already having seen them. Compare direct encoding with a restricted interrogation. One question selects an old admissible support and reports whether it still works. For adaptive tests, recursively split the remaining messages and take the minimum over tests of one plus the larger child depth. For fixed tests choose two unresolved messages and branch on every support distinguishing them. Stop if a block size exceeds two to the power of remaining questions. Both searches are exhaustive. The [archive](../artifacts/campaign55/gradechanges.json) stores response vectors and witnessing trees. A split is oriented to place the numerically smaller of the two complementary class masks first.

| Limit | Old admissible | Messages | Direct bits | Adaptive tests | Fixed tests | First violation by 29486 |
|---:|---:|---:|---:|---:|---:|---:|
| .90 | 26 | 13 | 4 | 4 | 7 | 5808 |
| .91 | 175 | 15 | 4 | 4 | 6 | 5808 |
| .92 | 385 | 15 | 4 | 4 | 7 | 6160 |
| .95 | 1,311 | 16 | 4 | 5 | 7 | None |
| .98 | 2,785 | 9 | 4 | 4 | 5 | None |
| .99 | 2,961 | 9 | 4 | 4 | 5 | None |

All 175 old choices at .91 still achieve strict coverage on every fresh input. Thus counting only strict successes collapses all the distinctions needed to protect the grade. At .95 the possible membership observations separate all sixteen messages, yet even an adaptive receiver pays more than four bits. This is the same pricing issue as choosing an arbitrary selector or a physical clade in [internal naming](campaign55_tiechoice.md).

## The premium at an unknown stop

Let $S$ be the surviving intersection. Set $d(S)$ to the smallest distance from the initial mask to any member, where distance counts changed bits. Clairvoyance can pay exactly this amount by one purchase. The triangle inequality proves the converse. Let $V(S,p)$ be the smallest worst additional bill less the final clairvoyant charge when the current support is $p$. Allow stopping immediately. For every strict nonempty intersection $T=S\cap F_w$ use

$$
V(S,p)=\max\left(-d(S),\ \max_T\min_{q\in T}\bigl[\operatorname{dist}(p,q)+V(T,q)\bigr]\right).
$$

A window already seen cannot shrink the intersection again. If a legal reply exists at unchanged $S$, a move made before the next shrink can be postponed and combined with the next purchase. Skipping those transitions therefore loses no strategy. This proves an exact finite recursion, retaining old costs through every interruption. A first empty intersection is a failure, reported separately from the premium through feasible stops.

The 35 states at .90 give an optimal worst premium of two. At .91 the 154 states give zero. In contrast, the rule taking the numerically smallest nearest support can spend nine or eight total changes, respectively, in adverse orders. On chronological .91 it goes first to 29487 then to 29503, wasting one purchase. At both prices [all first-tick delays](../artifacts/campaign55/gradechanges.json) of zero through fifteen ticks leave every eligibility decision unchanged on the corresponding menu. The bill for the changed bits was assessed once, and the delay separately against the area. A future delay changing eligibility would require an action-dependent table.

[Tests](../test_composition55_gradechanges.py) read the areas independently, enumerate the short fixed-question obstruction, and check rational adverse prices. For the next transfer disclose the new grade after choosing the message. Two windows that agree at one price need not admit the same reply at another. The active support's limiting rotation supplies a falsifier for a proposed joint description.
