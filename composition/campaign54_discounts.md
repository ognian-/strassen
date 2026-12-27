# Campaign LIV · When a weighted comparison is a physical price

[LIV scope](campaign54_plan.md) · [Products and permitted writes](campaign54_writes.md) · [Two weights](../artifacts/campaign54/splitmixtures.json) · [Single-list prices](../artifacts/campaign54/splitratio.json) · [Primal and dual witnesses](../artifacts/campaign54/splitduals.json) · [Necessary multiplicities](../artifacts/campaign54/splitmultiples.json)

**Averaging over alternative final splits gives the exact threshold for batches of lists that must all use the same split.** The optimum at three equal corners needs 51,768 lists. A single list has a strictly lower threshold. The distinction comes from the order of the common decision and aggregation of costs. All operations here are ordinary local additions and whole common additions as in the [write experiment](campaign54_writes.md). Batches contain independently specified lists and are allowed different local paths. They share the starting intact frame, common word and final edited split. Neither tensor powers nor a new conversion law are assumed.

Charge one per local scalar write and $\lambda$ per scalar changed by a common move. The threshold is the least price above which every instance in the indicated family admits an optimal solution without common moves. Equality at the threshold also suffices.

| Missing corners | One list | Uniform bound for all batch sizes | Smallest batch attaining it |
| --- | ---: | ---: | ---: |
| 00 | $9/23$ | $5/11$ | 2 |
| 01 or 02 | $5/21$ | $5/21$ | 1 |
| 03 | $3/11$ | $3/11$ | 1 |
| 000 | $11/14$ | $147062/163417$ | 51,768 |
| 001 or 002 | $5/9$ | $223/377$ | 30 |
| 003 | $3/5$ | $143/235$ | 18 |
| 012 | $13/31$ | $13/31$ | 1 |

The last column is stronger than an upper bound. In each row **exactly the positive multiples** of the displayed size attain the all-batch threshold. At the undiscounted price $\lambda=1$ allowing whole common moves cannot improve any free split in these families, even with repeated obligations.

## One-step test for all path lengths

For a fixed frame $x$ and local basis tuple $p$, let $V(x,p)$ be the minimum over common splits $b$ of $\sum_s D_{x,s}(p_s,b_s)$. The label distances $D$ already allow arbitrarily many local operations and count all writes. An intact addition $a$ takes $x$ to $y$ and leaves the label indices $p_s$ unchanged. Its toll by label is $C_s(p_s)$. The total is positive.

Local moves already satisfy the triangle inequalities for $V$. If
$$
 V(x,p)-V(y,p)\le\lambda\sum_s C_s(p_s)
$$
on every directed intact edge, summing proves the bound for any path to a split, where $V=0$. Conversely a failure gives a better route by taking just that common move and finishing locally. The same proof applies to a batch with the minimum over $b$ **outside** the sum over lists.

Fix one candidate split $z$ after the move. For each competing starting split $b$, put
$$
 G_s(i,b)=D_{x,s}(i,b_s)-D_{y,s}(i,z_s)-\lambda C_s(i).
$$
A violating single list must have $\sum_s G_s(p_s,b)>0$ for every $b$. The [exact search](fiftyfour/splitratio.cpp) assigns labels in succession. Prune when for some $b$ even the sum of the remaining individual maxima fails to make the value positive. On a violating leaf raise the trial price to the achieved gain divided by the common bill, and repeat that comparison. Earlier exclusions remain valid as prices rise. All tests are by integer cross products and the finite set of possible ratios guarantees termination. The [witness check](fiftyfour/splitratio.py) independently recomputes both local optima on the final lists. For $000$, the attained comparison is 69 against 47 with 28 common writes.

## Why the second weight matters

To rule out a violation, one may give a distribution $w$ on the competing initial splits and prove
$$
 \sum_s \max_i\sum_b w_b G_s(i,b)\le0. \tag{1}
$$
This suffices since a minimum is bounded by an average. At price one and $000$, comparing against the very same split $b=z$ fails in 1,008 of the 4,704 frame, move and exit tests. It can miss by eight writes. Permit just one other split $b$ per obligation. Weight it by a common $t$, and $z$ by $1-t$. The exact allowed set is
$$
                       \boxed{3/10\le t\le 7/22}.
$$
For each proposed $b$ the left side of (1) is convex and piecewise linear in $t$. At a failing endpoint the maximizing label rows give an affine inequality cutting off that endpoint. Intersect these cuts until both endpoints pass or the interval disappears. Take the union over alternatives and intersect across obligations, retaining singletons. The [checker](fiftyfour/splitmixtures.py) supplies an alternative and its interval for every difficult comparison at $t=3/10$. The other corner types through three pairs already pass with $b=z$.

This gives a second use for the weighting idea behind the [sharp edit curve](campaign53_tradeoff.md). There the second reading forced positions of edits. Here it removes a spurious incentive to move a common basis. Conversely the rows active at the best weighted price force a large arithmetic denominator.

## A finite integral interpretation

For each edge and $z$, (1) is a linear feasibility problem. Introduce one upper variable per label dominating every averaged row, with the sum of those variables at most zero. A feasible comparison proves the upper bound simultaneously for every batch by summation. The [calculation](fiftyfour/splitduals.py) uses a numerical solver to propose weights. Only the rational certificates enter the inequalities. For easy obligations that need no stored weighting, maximize separately per label at each single initial split and take the smallest resulting sum. The [independent verifier](fiftyfour/splitmultiples.py) checks every row again.

Conversely, normalized counts $q_{s,i}$ on the basis choices within each label supply a lower certificate if
$$
 \min_b \sum_{s,i}q_{s,i}
   \bigl(D_{x,s}(i,b_s)-D_{y,s}(i,z_s)\bigr)
   \ \ge\ \lambda\sum_{s,i}q_{s,i} C_s(i).
$$
Only the marginals are needed. Multiply by a common denominator $N$ and arrange each label's multiset of $N$ choices in any order along $N$ lists. Every assembled list is legal by the independent group-basis classification. One common move and the common exit split realize the bound. This also follows from finite minimax, viewing the chooser of the initial split and the chooser of one basis per label as the two players. The archive instead supplies both sides explicitly.

For $000$ take frame index 22, common operation index zero in ordered pairs of distinct intact positions, and exit split 2. Basis indices start at zero in the [catalogue](../artifacts/campaign54/ternary.json). The nonzero counts are given as (basis, multiplicity).

| Label | Choices across 51,768 lists |
| --- | --- |
| 14 | (8, 14118), (9, 18667), (10, 9059), (18, 9924) |
| 12 | (9, 25048), (19, 26720) |
| 2 | (2, 11691), (3, 40077) |
| 4 | (14, 51768) |
| 15 | (10, 21004), (27, 30764) |
| 10 | (10, 51768) |

The two best local bills are 3,821,616 and 2,645,120. The common step writes 1,307,336 entries. Their ratio of gain to cost reduces to $147062/163417$.

### Why fewer lists cannot attain the bound

At a sharp edge, every inequality used in (1) is tight after summation. This forces every positive marginal count to be on a maximizing row of its own label. Every split with positive weight must be an initial optimum. Thus impose equal initial totals across the support of $w$ and unit total mass per label. Pool rows of the same label only when their coefficients in these equations coincide. The retained system has full column rank on each candidate edge at a strict batch gap. Its integer minors, row supports and forced rational masses are [archived](../artifacts/campaign54/splitmultiples.json).

For $000$ exactly twelve obligations survive the upper-bound equality test. Each forces a denominator 51,768 in the sense of the least common multiple of the pooled mass denominators. A batch yielding that value must have size divisible by 51,768. The other strict rows give denominators 2, 30 and 18 by the same calculation. In $003$ pooling matters since distinct rows can have identical difference signatures. Repeating the constructed batches proves the converse. Where the one-list threshold agrees, repeating a single extremizer suffices. For arbitrary growing sizes, take as many complete copies of an extremal batch as fit and fill the bounded remainder with any legal lists at the same frame. Bills for the remainder are bounded independently of batch size. The optimum thresholds therefore converge to the all-batch value, even off the exact multiples.
