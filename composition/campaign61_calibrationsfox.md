# Four ordinary readings suffice for the entire gain quadrant

[Prediction](sixtyone/calibrations.md) · [Earlier denominator law](campaign60_calibrationsfox.md) · [Exact calculation](sixtyone/calibrationsfaces.py) · [Incidences, projected supports and prices](../artifacts/campaign61/calibrationsfaces.json) · [Checks](../test_composition61_calibrationsfox.py)

## The same four readings in both protection orders

Keep the continuous Fox square, the eighteen mandatory readings, all 104 original banks, fallback to the old reading, deletion of 15 and 26, no derivative, and two withdrawals outside the protected position. Protect either 23 or 35, give it gain $a\ge1$ and give the other gain $b\ge1$. There are five ordinary purchase positions besides these two.

**The unique smallest common ordinary list attaining every optimum in both orders is**
\[
                       \{4,12,18,29\}.
\]
Thus any legal fifth position completes it. This result means that the same list attains each context's own optimum, even if the gains and protection order are announced after ordinary purchase. A stronger demand to reproduce every response of the full library would be different.

Two tiny gain tests already force all four.

| Protected | Gains in protected-first order | Ordinary positions forced | Price if any of these is missing, at most | Optimum |
|---|---|---|---:|---:|
|23|$1,1$|4, 12, 18|.024906817435|.024960151753|
|35|$263/250,1$|4, 12, 29|.025421738749|.025450846735|

Here and below ordinary means excluding 15, 23, 26 and 35. Numbers in this table are displayed to 12 decimals, with the upper bounds rounded out and the optima rounded to nearest. In particular the [earlier low-gain plan](campaign59_gainsieve.md) omits 29 and fails on the second control. The change is caused by the **lower** contact with the fifth reading. In neither of these tests is a top change required.

## A finite formula at arbitrary gains

Use the notation of the [upper witnesses](campaign60_calibrationsfox.md#then-let-the-winner-change) with the labels in the selected order. Let $D,C_3,P,C_5$ denote the first, third, fourth and fifth mandatory magnitudes, $X,Y$ the unamplified magnitudes at the protected and withdrawable readings. Set
\[
 q_*=\min P/D,\qquad M=\max X/P,\qquad
 N(a)=\max\frac{Y}{\min(C_3,\max(P,aX))}.
\]
The two piecewise affine functions of $1/a$ in [the earlier arc ledger](../artifacts/campaign60/calibrationsgain.json) give $N$ in the two orders.

Add a threshold coordinate $h$ between zero and $q_*$. Normalize all readings by $D$. Work over a single top polygon at a time. Cut by the walls at which **any** of the 54 original absolute readings equals $h$, and both sign walls of the two boosted coordinates. Retain the open cells with fewer than five mandatory successes above $h$ and at least one original bank with all its optional magnitudes below $h$. Each has exactly four mandatory successes. Assign it the mask $m$ of **all** ordinary successes and a witnessing weak bank. Use the closure of each such full cell in the formulas. Write $x=X/D,\ y=Y/D$.

Use the following two lists of cells, determined entirely before pricing the gains.

* $\mathcal F$ consists of cells with $x<h$ and $|m|\le1$ in the interior.
* $\mathcal H$ consists of cells with $x<h,\ y<h$ and $|m|=2$ in the interior.

For a cell $V$ take the convex hull of its projected vertices $(h,x)$ on the first list or $(h,x,y)$ on the second. The optimum is precisely
\[
 \boxed{
 \min\left\{q_*,\frac1{aM},\frac1{bN(a)},
    \min_{V\in\mathcal F}\min_{V}\max(h,ax),
    \min_{V\in\mathcal H}\min_{V}\max(h,ax,by)
    \right\}.}
\]
The inner minimum can be evaluated directly on supports of size at most two and three respectively. The [ledger](../artifacts/campaign61/calibrationsfaces.json) gives the `weak` and `mixed` lists, and the optional `retained` reduction uses only 11 and 13 cells total in the two orders. The code names projected cells by deterministic zero-based indices in `pieces`. To reconstruct exact rational coordinates, `project(list(pieces(q)), i, j)` uses the exact $q=q_*$ in the arc ledger. Stored test prices are rounded down in units $10^{-14}$.

To see the support rule, introduce a variable for the maximum and a probability vector on the projected vertices. Minimize that variable subject to each of the two or three linear inequalities and the sum constraint. At an extreme minimizer with $r$ positive weights at least $r$ value inequalities bind. Hence inspect singletons, two-way ties on segments, and three-way ties on triangles. In the last case the null vector of two value-difference rows gives the barycentric weights. Degenerate optima are covered by an extreme point. The receipt for a segment stores the two positions and two tied coordinate indices. A triangle uses three positions followed by $0,1$. Negative cell IDs $-1,-2,-3$ label the three earlier bounds in formula order.

### Why these are impossibility witnesses

When loss erases the unprotected boosted position, an original bank can still retain its old reading. That is why the weak bank is tested with **all** its old optional labels, separately from the purchased list. On $\mathcal F$ an adversary removes that position and the at most one ordinary success. On $\mathcal H$ it removes the two ordinary successes, leaving the boosted reading live. If an indicated purchase was absent, fill up the two losses elsewhere. In the closure, all formerly weak readings are still at most $h$. At most four mandatory readings are above $h$. The fifth is therefore at most $D\max(h,ax)$ or $D\max(h,ax,by)$ as appropriate. The denominator is at least $D$. This proves both bounds even against a hypothetical purchase of all ordinary labels.

For the other three upper bounds use the earlier fourth-order witnesses, with 1 removed if necessary and the unprotected label removed in the $M$ test. At the $q_*$ witness all ordinary labels were already strictly below $q_*D$. Conversely if the protected reading takes over the top, four mandatory readings give a fifth of at least $P$. If the unprotected reading does, the protected reading is still present, giving a fifth of at least $\min(C_3,\max(P,aX))$. This covers all denominator ties in either order. These comparisons do not assume that both gains remain below the old first visibility threshold.

### Why a four-position installation attains them

Suppose the denominator is the mandatory top and the installation strictly fails a promised value at or below all five bounds. Choose a slightly smaller $h$ still strictly above the actual fifth divided by $D$, avoiding equality walls. We can perturb off sign walls or top ties by continuity while retaining the strict inequalities against $D$. Then the sign-independent original bank must be weak, four mandatory readings are strong and $ax<h$. If $r$ of the four purchased ordinary labels are strong, failure is impossible for $r\ge3$. At $r\le1$ the cell threatens the bound $\max(h,ax)$, and at $r=2$ it can threaten only $\max(h,ax,by)$ with $by<h$. If the full ordinary library had the same relevant success count, the cell itself supplied the universal bound. The remaining cases are the real test.

In each such case the verifier finds **one** universal cell, of the same or lower projected dimension, such that every threatened vertex dominates a point of that other cell, coordinate by coordinate. Each point used is either a vertex or an interpolation of two vertices. For an interpolation from $u$ to $v$ and a threatened point $p$ check
\[
 [0,1]\cap\bigcap_l\{\lambda:u_l+\lambda(v_l-u_l)\le p_l\}\ne\varnothing.
\]
Use just $h,x$ if the other cell is on the first list. The necessary intervals are calculated exactly. Since the same cell works on all vertices, taking convex combinations extends this domination to every interior point. Merely choosing different cells on different vertices would not suffice. Positive gains and the maximum preserve the domination. A threatened point below the promise would force its universal bound below the promise, a contradiction. This proves attainment without requiring the chosen list to match every strong set at every point.

The two strict necessity tests above use vertices 5 of cell 18 and 4 of cell 16 respectively, with original bank zero. The only possible strong ordinary readings there lie in the stated triples. If one is missing, erase the remaining ones. Both gained readings and the fifth mandatory reading meet the upper bound in the table. Strict comparison with the attained optimum forces the purchases.

### Construction and controls

For exact clipping represent a point by $(v_0,v_1,v_2,w)$ with $D(v)>0$, physical coordinates $(v_1/v_0,v_2/v_0)$ and $h=w/D(v)$. The section $D(v)=1$ is a convex prism over the normalized top polygon. A threshold test is a homogeneous linear cut $\pm t\cdot v-w=0$. Keep incident face labels with each vertex and add the crossing vertices on edges. Two distinct vertices of a three-dimensional polytope lie on an edge precisely when they share two independent supporting walls. Initial polygon edges are taken after a convex hull, and a new wall is recorded only on a genuine cut through the interior. This prevents coincident supporting walls from producing false edges. Additional equalities on a lower-dimensional face need no separate open cell in the strict failure argument.

There are 236 retained cells and 146 distinct ordinary masks. Demanding the full truncated success count $\min(2,|m|)$ on every such mask is already impossible with five ordinary positions. In contrast the projected comparison exhibits four positions attaining the full guarantee. This is a distinction between restoring an incidental feature and restoring a specific decision.

| Gains in protected-first order | Protect 23 | Protect 35 |
|---|---:|---:|
|1.001, 1.1|.025023260766|.024796995059|
|1.2, 1.1|.029345870916|.027896993694|
|3, 1|.049614898512|.049614898512|
|10, 1|.057357819759|.049615593150|
|20, 1|.087512887335|.049797951543|
|40, 1|.083666387399|.049889634349|
|1, 180|.016545321188|.018592530533|

At $1.001,1.1$ with 23 protected, the calculation checks equality to the entire [old rational contact](../artifacts/campaign58/calibrations_fox.json). The last two controls exercise both top-change tests. With 35 protected the zero of the protected reading in cell 233 already limits the guarantee to below .05 before either top test. On the other orientation the first ceiling and its later loss are recovered directly. A mixed condition survives at low gains as forecast, even though no more than four ordinary labels need be bought.

**Return.** To test a launch with an unknown bank, keep the same mixture of replies on all resources **inside a single installed book** before taking the convex comparison. The projected comparison here predicts that pointing each vertex to a different book can give a false positive. In reverse test the Fox installation after one more retirement, asking whether a common set of four can still dominate by two-vertex interpolations when the required strong count advances by one.


## When storage may be chosen at the lost depth

[Calculation](sixtyone/calibrationsloss.py) · [Histograms and programs](../artifacts/campaign61/calibrationsloss.json) · [Earlier common directory](campaign60_calibrationsfox.md#refitting-the-directory-on-every-clean-tree)

Keep every original clean tree and its whole demand of repairable invocations, including a lost root when repairable. Compare three purchase times. First, book a single repair format and all the words before any loss. Second, disclose only the **depth** of the lost position before the repair purchase. Third, disclose the entire address. In the last two contracts charge the maximum storage over these events, with the original clean word, one mandatory format bit and the **whole** $P$-position mask or pointer array still charged. This is a staged purchase with freely supplied disclosure. If storage is committed before the loss, the first price applies.

| Decision | Clean trees | Depth costs equal to address | Excess 2 | Excess 20 |
|---|---:|---:|---:|---:|
| A | 16,100 | 16,100 | 0 | 0 |
| C | 349,489 | 339,134 | 3,463 | 6,892 |

The strict frontier maximizing the original ratio of protected visits to all visits at a storage budget changes as follows.

| Decision | Original common storage | Depth disclosure | Protected / total |
|---|---:|---:|---:|
| A |102|dominated|17,844 / 42,588|
| A |110|81|24,748 / 40,414|
| A |122|91|24,752 / 40,418|
| A |141|101|24,808 / 40,474|
| C |103|83|18,304 / 31,396|
| C |114|103|18,316 / 31,408|

There is a shortcut for proving the new bills, but only on the rooted part of the population. Let $D$ be the sum of private repair lengths over the $t$ repairable invocations of a fixed clean tree. Every repairable invocation is mixed. Its repair has length at least eleven, at depth two **exactly** eleven, with no deeper repairs possible. The [earlier exact counts](../artifacts/campaign60/calibrationsprograms.json) give private root length 38 for all A and 47 for C except on 11,517 unrepairable roots. The [original histogram](../artifacts/campaign58/calibrations_poles.json) has exactly that many C trees with $D<47+11(t-1)$. Thus it identifies the entire exceptional population without guessing the root from a representative.

On rooted C cases the other lengths sum to at most 44. On A the other lengths are either a single 29 or at most three words of eleven, of which at most one can rise to twenty. At depth one at most two can occur. At depth two at most three occur. Consequently **each depth's private sum** fits the root length even when the sum over all depths does not. Write the clean length as $l=9P+2$. Both staged prices are exactly $l+1+P+\text{root length}$ by inline storage at that depth and the single root's lower bound. The C directory discrepancies arise entirely from the unrepairable-root population.

For that population enumerate the clean trees with first register 0 or 4. Check that restoration fails at each such root and recover the exceptional histogram exactly, including private charges, protected and total visits, clean length and multiplicity. For each of depths one and two, optimize the actual words with each consumed register count in place. A pure child stops on the **combined** masks of a shared program. The recursive search can advance a register with no immediate split. With a single step left try every separating digit, reinstating all consumed names before the constant-time first-bit filter on a singleton demand. At a loss the register value has been consumed even though its reply is unavailable.

If the depth has invocations $S_i$ of private prices $p_i$, the inline alternative is $P+\sum p_i$. For a partition into $K$ distinct shared words the alternative costs
$$
 \lceil\log_2(P+1)\rceil+P\lceil\log_2(K+1)\rceil
       +\sum_{w\text{ distinct}} |w|.
$$
Use the entire word within the remaining depth. Enumerate partitions and minimize each block jointly. Coincident words can be merged, and any optimum is represented by its partition by word. For the address control use $P+\max_i p_i$. This establishes the losses in the first table with the original register semantics. The reverse prediction for the purchased [phase bank](campaign61_calibrationsphase.md) is precise. A disclosed date alone can restore the private optimum when one unavoidable request on a distinct date sets a large enough floor. Removing that request can make finer disclosure valuable again.
