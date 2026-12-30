# The smallest failure of successive refinement

[Prediction](fiftyeight/lead.md) · [Line arrangements and purchases](fiftyeight/first.py) · [Census](../artifacts/campaign58/first.json) · [Independent controls](../test_composition58_first.py) · [Inverse prices](campaign58_measure.md)

**Six points suffice and five never do** for a simple dual of rank three. The first example is a triangle with one additional point on each side. The [forecast](fiftyeight/lead.md) got the size right and the incidence wrong. A single three-point line works perfectly. Even more telling, straightening the three extra points into a fourth line removes the obstruction while retaining every single-date price.

## What the observer can buy

Preserve the [LVII experiment](campaign57_flatmenus.md). A helper set spans the primal matroid, must contain every vulnerable site, and survives the loss of any one such site. Sites cost one each. The sender knows the entire request. The installer learns enough to commit a specified number of purchases, then the whole request for completion. There is no charge for the final revelation. We minimize the number of distinguishable histories needed at each date to match the fully informed purchase price on **every** request. If one decision must be refined later, past purchases persist and histories with different parents remain distinct. The earliest possible completion is $n-3$, so the dates are $0,\ldots,n-3$. Histories are measured as alphabet sizes. Binary transmission with errors has its own cost.

Equivalently the points represent the dual matroid. An optimal history must let us omit as many independent points as possible subject to their closure containing no vulnerable point. By the inverse theorem, it suffices to test each flat as the entire exempt set. In rank three this means that, somewhere in the menu, each individual point remains unbought, each line has at least two unbought points, and the plane has an unbought noncollinear triple. The witnesses can be different. The singleton tests matter when every line through a point is long.

## A triangular obstruction with a short proof

Use $a=(0,0),b=(1,0),d=(1,1)$ and $c=(2,0),e=(2,2),f=(1,2)$. The only long lines are $abc,ade,bdf$. The two-point lines are the sides of the triangle $cef$ and three disjoint spokes $cd,be,af$. A two-letter history below is a pair of purchased points in the indicated order.

| Required dates | First | Second | Third |
|---|---|---|---|
| All, minimizing earlier dates first | a, b | ad, be | adc, adf, bea, bec |
| Keep the first date cheap, minimize the third | a, b | ab, ad, bc | abe, adf, bcd |

Read the tables from the leaves. Every prefix of a successful leaf is still acceptable for that request. One history already fails at the first positive date by exempting just the first purchase. Both first and second dates admit two histories. At date three each unbought triple covers at most one spoke, hence at least three histories are necessary.

Suppose three suffice. Each omitted triple must cover one spoke. It can cover at most one side of $cef$ at the same time, so it must also cover exactly one side. Assign the side to its endpoint on the spoke. Each vertex receives one of its two incident sides. This orients the triangle as a directed cycle, with two possible orientations. The corresponding purchased triples are
\[
  \{abe,adf,bcd\}\quad\text{or}\quad\{abf,acd,bde\}.
\]
Within either family each pair meets in only one point. No two triples can share their first **two** purchases. A fourth history is compulsory if the second date used two. Conversely the first row supplies it. The price of a single extra early history is therefore exactly one saved later history.

Add the line $cef$ by using the realization in the [census](../artifacts/campaign58/first.json). The three spoke obligations remain, while the three side obligations become one. Now $acd,bce,bef$ with prefixes $ac,be$ suffice. This geometric change removes the cost of the common parent. Neither the ranks nor the three individual alphabet sizes $(2,2,3)$ explain the difference.

## Exhaustiveness and controls

For each size enumerate sets of proper subsets of size at least three with intersections at most one. Every labelled simple rank-three geometry gives one such collection of maximal long lines. The remaining pairs become two-point lines. Remove the entire permutation orbit of each representative. Each retained pattern is realized by explicit rational affine points. Direct three-by-three determinants check all triples including the ones required to be noncollinear. The result therefore applies over the reals. No general assumption about representability is needed.

| Points | Labelled geometries | Up to relabelling | Types with a strict premium |
|---:|---:|---:|---:|
| 3 | 1 | 1 | 0 |
| 4 | 5 | 2 | 0 |
| 5 | 31 | 4 | 0 |
| 6 | 352 | 9 | 1 |

The strict type has 120 labellings. Its only strict pair of dates is $(2,3)$. For every type and date pair the archive gives the earliest and later menus, then permits one more early entry. Each prefix is represented by its purchased set. At a single date take the first still uncovered flat, try every prefix serving it and recurse on the uncovered remainder. To refine a particular menu restrict later purchases to supersets of some parent. If several parents fit, choose one. Any duplicate leaf set can be assigned entirely to one of them because the subset constraint is the only order condition. A parent then left without a child could be removed from a minimum parent menu. For a test with an extra early offer, unused offers are harmless. For all dates recursively minimize the next size and break ties by the best remaining sequence. No minimum can benefit by a duplicate set under this contract. The tests independently try actual feasible omission sets, and check the triangular lower bound without the cover recurrence.

This proof gives a practical reverse test for [shared decisions](campaign57_observations.md). A small covering number can hide a constraint on intersections **between optimal completions**. Check their largest common prefix. When physical access is ordered that intersection is only an upper bound. The [clock experiment](campaign58_walk.md) tests the stronger ordered condition.
