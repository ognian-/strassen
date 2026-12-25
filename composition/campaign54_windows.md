# LIV · The first failure of a pointwise guarantee

The optimal lottery under the training constraint loses at most **0.611388387** on any sixteen-rotation group and **0.8** on any single rotation. The first growing sample where no lottery obeys the latter bound ends with the window starting at **5,136**. Retaining only which orders tie for worst delays the diagnosis by four windows to **5,264**. Even exact agreement about the worst ties can miss an impending decision.

## Population and prices

Retain the fifteen orderings of the [LII calculation](fiftytwo/policies.py). Each of the original five constant selections contributes three orders, reading by argument with either orientation of the constant list or by constant first. The five selections in order are the old frozen list, single, pair, union and spectral. At each of 56 disjoint length-32 windows per degree, compare all 512 cyclic starting positions. Repeat the historical partitions by first argument on degrees four and five.

The [physical price book](../artifacts/campaign54/pricebook.json) contains ordered selections, literal prices and the fixed membership outcomes. Two direct checks agree. The upper endpoint plus one in the root loop crosses signed 32-bit range at argument 5,405. We widened the [native counters and bounds](fiftyfour/windows.cpp) before claiming later measurements. The task concerns scoring fixed finite orders. We do not optimize the underlying arithmetic tests.

For an order with elapsed prefix costs $c_j$ and hits $v_j$ the returned area is

$$
\sum_j v_j\max(0,H-\max(3H/4,c_j)).
$$

Use $H=9{,}000{,}000$ and $200{,}000{,}000$ respectively. [The evaluator](fiftyfour/_window.py) doubles each order, locates each of the two cutoffs and uses prefix sums of hits and completion times times hits. A fee before the first tick shifts all $c_j$. Each rotation's loss relative to its fifteen areas is $(\max A-A_i)/\max(1,\max A-\min A)$. Average losses over successive groups of sixteen within a window. All comparisons use the same normalized prices and no future-dependent choice of weights.

[Baskets](fiftyfour/baskets.py) reproduces the full LIII lottery archive on the first 80 windows and keeps all 57,344 masks in [window and rotation order](../artifacts/campaign54/baskets.json). Bit $i$ denotes loss one for order $i$. An all-equal area row has mask zero. The first pooled five are uniform on $(0,6,8,13,14)$ and use all prior windows in their earlier support fit. The trained ten use the exact [LIII weights](../artifacts/campaign53/lottery.json) on the first training partition only.

| First arguments | Five, group / single | Ten, group / single | Constrained fit, group / single |
|---|---:|---:|---:|
| 3952–4304 training | .771896 / .972066 | .602283 / .852566 | .611388 / .800000 |
| 4336–4560 | .734847 / .909951 | .762825 / .915791 | .759825 / .916979 |
| 4592–5200 | .848410 / .963360 | .766394 / .946921 | .718498 / .932438 |
| 5232–5712 fresh | .790773 / 1 | .836356 / .935107 | .862334 / .956582 |

The [two prospective comparisons](fiftyfour/prospective.md) split. The five do fail strict coverage on degree five at 5,232 on rotations 483 and 484. Exactly the orders $\{2,5\}$, then $\{5\}$ avoid the worst loss there. But the five beat the trained ten on the worst **group**, reversing the forecast. This also happens on the first held series. The new constrained fit loses to the old ten on both maxima of the fresh series. The cap was a training requirement.

## Exact prices of all intermediate guarantees

Let $A$ have one grouped loss row per sixteen rotations and $B$ one row per single rotation. The variables are a distribution $p$ on the fifteen orders and upper bounds $g,h$ on $Ap,Bp$. Each nonnegative price $t$ minimizes $g+th$. At the requested cap $h=4/5$ a primal optimizer, in order, is approximately

$$
(0,.061973,.159957,0,0,.043418,.084705,.093901,.034410,0,0,
.210155,.059352,.074588,.177539).
$$

The [exact certificate](../artifacts/campaign54/margin.json) gives all seventeen numerators and their common denominator, then sixteen dual weights in the same encoding. The support happens to equal the historical ten. There are nine positively priced group constraints, the single $(5,4240,112)$, and the five unused coordinates. To check a certificate write $\alpha,\beta,\gamma$ for row types 0,1,2. Check nonnegativity and

$$
{\bf1}^{T}\alpha=1,\quad {\bf1}^{T}\beta=t,\quad
A^T\alpha+B^T\beta-\gamma=\theta{\bf1}.
$$

Thus every feasible mixture costs at least $\theta$ in the weighted problem and $g\ge\theta-4t/5$ at the cap. Here $t=0.2186918785\ldots$ and the primal has equality. The constrained point is the segment between vertices 3 and 4 numbered from zero, with 0.0352414783 of vertex 3. The value 0.6113883868181461 costs about .009106 above the free grouped minimum. Positive $\gamma$ is a slack on a missing order. It does not contribute to the two sums of row prices. At the purely individual endpoint exchange the normalizations for 0 and 1.

[Exact continuation](fiftyfour/_risks.py) stores a starting basis of 16 tight inequalities together with $\sum p=1$ and records every changed position and incoming inequality. Scaling each rational row to integers retains the multiplier for unscaling. If $R$ is the resulting square matrix with normalization last, $R^{-1}e_{17}$ gives the point, and the negative of the last two objective-coordinate rows of $R^{-1}$ gives the dual affine in $t$. Verify all inequalities, then increase $t$ until the first multiplier would become negative. Drop that row and move along the negative corresponding inverse column to the first newly tight constraint. Compare all ratios exactly. Ties use least original index and we check that no basis repeats. The terminal cone accepts every greater $t$. Between two adjacent solutions their common supporting line lower-bounds the entire segment and mixing them attains it. Thus the archived row names and pivots suffice to recover every exact weight without relying on rounded coordinates.

* Training has 53 vertices on 52 segments, from $(g,h)=(.602283,.852566)$ to $(.676026,.713418)$. The individual endpoint is the lowest feasible cap.
* The [retrospective curve](../artifacts/campaign54/retrofit.json) has 38 recorded bases at 28 distinct starting prices including zero. Repeated prices reflect collinear points. It runs from $(.715966,.896080)$ to $(.783627,.854008)$. Even refitting all orders on everything cannot restore the 4/5 guarantee. A numerical solver only proposes the initial basis for this second pass. Identical constraints share a representative, while their occurrences remain available for scoring.

## Where the threshold is first lost

[Firstcap](fiftyfour/firstcap.py) compares the actual loss rows against replacing each row by its zero-one worst mask. The latter is a relaxation. Prefix feasibility is monotone. For each of the two adjacent windows bracketing the crossing, a rational distribution and a matching distribution on adverse rotations have equal values. This certifies the boundary independently of the floating search for candidate positions.

| Inputs | Last feasible start and minimum worst loss | First infeasible start and minimum | Fresh block alone |
|---|---:|---:|---:|
| Actual losses | 5104, .795842722 | 5136, .806285963 | .817908252 |
| Only worst masks | 5232, .8 | 5264, 5/6 | .75 |

The [dual rows and all primal ties](../artifacts/campaign54/firstcap.json) distinguish this threshold from the first failure of a **fixed** distribution. A strict loss below one requires a positive weight on a non-worst order at each rotation. The stronger cap requires a specified **amount** and depends on the price away from the worst tie too.

## A nine-constraint explanation and a change of orders

Discard redundant constraints by inclusion. In the complete sample, a support has strict coverage precisely when it meets each set below. All the named witnesses are of degree five. Each row gives the complement of the worst mask.

| Non-worst order set | Start, rotation |
|---|---|
| 14 | 4336, 0 |
| 5 | 5232, 484 |
| 12, 13 | 4432, 496 |
| 8, 11 | 5264, 464 |
| 6, 9 | 4432, 178 |
| 0, 1, 2, 4 | 5200, 145 |
| 3, 4, 7, 10, 13 | 5200, 34 |
| 0, 4, 7, 10, 12 | 4368, 85 |
| 0, 1, 3, 7, 10, 12 | 5232, 9 |

The first six are disjoint. They force six orders and at least $5/6$ in the mask game. A six-set must take one from each, so the last three force the pair $(0,13)$ or $(4,12)$. Thus **all eight minimum supports** choose one such pair, one of $6,9$, one of $8,11$ and both $5,14$. Uniform mixing on any one of them attains $5/6$ on masks.

Buy or remove an order for one each. Inspect both degrees of a new window before repairing, keeping its incurred loss. Start with the pooled five. For a history-preserving repair keep exactly five if possible, otherwise raise the width as little as necessary. Minimize changed members at that width, then choose lexicographically. Reprice the next execution with one first-tick fee per changed member. The deployment bill counts changes once and the shifted area measures the consequence of that same delay. Do not add them in the same units. The foresight comparison prepays the single change at the first new window.

| Rule | Admissions plus removals | Loss-one rotations | Rotations whose returned area changes due to first-tick fees |
|---|---:|---:|---:|
| Initial constant | 0 | 2 | 0 |
| Preserve all windows, smallest width first | 9 | 8 | 1,766 |
| Repair only the current window | 4 | 26 | 1,688 |
| Foresight with width six from the start | 1 | 0 | 1,021 |

There are 28 historical five-sets. After 5,232, the sole remaining five is $(4,5,9,12,14)$, requiring eight changes. At 5,264 it needs a sixth order. Adding 5 to the initial set right away would have sufficed at one change. The foresight bound is exact by the failure of every five. Its worst realized individual loss including the fee is .995378. The current-only policy loses historical coverage at the very first repair.

[All arrival orders](../artifacts/campaign54/repurchases.json) can be checked without traversing $16!$ paths. The other fourteen windows add no condition to the historical antichain, even alone. Thus only the relative order of 5,232 and 5,264 matters to the history-preserving policy. The reverse order costs one change and two strikes from the frozen five, compared with nine and eight in chronological order. Each case represents $16!/2$ permutations. The archive checks both orders from each of the 28 historical supports. These reductions preserve strike and change counts. They need not preserve which execution pays a delayed setup fee.

This gives a direct link between coverage, support pricing and update order. The two dates are the only new information needed to maintain strictly positive coverage on these data. The earlier threshold at 5,136 shows why reducing the graded decision to the same nine masks would discard useful information.
