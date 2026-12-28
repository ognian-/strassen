# One three-menu installation at fifteen steps

[Prediction before testing a common message](fiftysix/dualreader_plan.md) · [Earlier three-menu failure](campaign56_trianglebank.md) · [Controller](fiftysix/jointreader.py) · [Native replay](fiftysix/_jointreader.c) · [Results and complete panels](../artifacts/campaign56/jointreader.json) · [Witness checks](../test_composition56_jointreader.py)

**Three early messages suffice for both marked and free walks at fifteen steps, with exactly the same installed menus.** Each selects at most 48 of the 96 inner sites. Two messages are impossible by [LV](campaign55_motionsummary.md#why-one-bit-cannot-suffice). At nine steps the separate minima were four and four, at twelve three and four, at fifteen three and three. The free experiment thus gives a direct warning against extrapolating a finite three-menu obstruction to all greater lengths. [Three eventually fail again](campaign56_sectorgap.md), and even raising the cap to a fixed fraction strictly below $(3+1/(2+2\log 2))/6$ cannot save them asymptotically.

## How larger faces returned a common installation

The first failed cyclic count table for the [original marked triple](campaign56_trianglebank.md#the-first-hidden-face) has three bounded faces. Its singleton demand is site 130. The other two obligations are alternatives among 126–129 and among 135–137. Both are as essential as the singleton. The earlier menus cover them separately. The new second panel meets all three.

In the search, replace a list of mandatory sites by a list of required intersections. Within each count table, consider the [bounded faces](campaign55_motionsummary.md#an-exact-test-for-any-size) of the occupied graph. For every maximal inadequate collection of punctured faces, insist that the selected menu meet at least one of the remaining faces. A single candidate panel must make all these intersections for that table. Obligations implied by a stronger table can be removed while searching. The search explored one-site replacements under the original cap, raising the weight of repeatedly failed requests. Combining marked singleton demands and cyclic face obligations returned the panels in the archive. Failure to find a panel by these moves would not have certified an obstruction.

The proof of success only uses those panels. Generate each of the 756,756 walks, group by directed counts, and compute the joint signed ray word per panel. A successful marked panel separates all distinct spatial words of that group. A successful cyclic panel separates distinct spatial necklaces after cyclic cancellation and normalization. A full table may be assigned only when each collision is between equal targets. The two separate first-success rules give the following frequencies in menu order.

| Target | First | Second | Third | Unserved |
| --- | ---: | ---: | ---: | ---: |
| Marked | 498,414 | 106,947 | 151,395 | 0 |
| Free | 502,308 | 104,130 | 150,318 | 0 |

## Choose the index before the mode

The stronger [prospective test](fiftysix/dualreader_plan.md) also succeeds. For each count class test both observations on each menu. Select the first index that succeeds at both. In this experiment the target mode, marked or free, can be requested **after** the early count message and site selection. The observation is then taken in that mode. There is no assumption that a free receipt can reconstruct a marked start.

| Steps | Public menus | Joint assignment counts | Marked assignment counts on these menus |
| ---: | --- | --- | --- |
| 9 | LV free | 1,046 · 491 · 118 · 25 | 1,048 · 489 · 120 · 23 |
| 12 | LV free | 15,007 · 5,990 · 5,391 · 8,262 | 15,189 · 5,998 · 5,225 · 8,238 |
| 15 | New shared | 498,414 · 106,947 · 151,395 | 498,414 · 106,947 · 151,395 |

Consequently the exact **joint** prices at these three sizes are **four, four and three messages**. The first two lower bounds come from the old cyclic obstructions. The last comes from connected forced pairs. Even the index picked by the marked rule alone works at fifteen steps. Indeed the jointly selected index can never precede the first marked index on any count table. Equality of their positive-weight frequency vectors therefore forces equality on every table. The first-menu discrepancies at nine and twelve steps disprove that implication from marked success alone in general. So does the original fifteen-step marked triple on the same input population.

Reproduction uses a C99 compiler. The native checker first [replays both observations separately](campaign56_trianglebank.md#replays), then returns to the same complete count classes and compares both modes at each candidate index before advancing. The choice is a function of counts alone. As before a reported copy erasure costs duplicated sites. A whole-cell loss instead invokes the [separate spectral obligations](campaign56_lagcell.md).

The next finite test is $n=6$. Preserve the distinction between meeting every compulsory singleton demand, covering each target separately on the same bank, and obtaining the same early index. A cyclic failure with all larger face obligations satisfied would refute the planar coverage criterion itself. An installation with three messages at some $n\ge20$ would contradict a different part of the proof, the simultaneous sector contacts under physical triangle insertions.
