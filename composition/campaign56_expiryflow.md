# Campaign LVI · Exactly how many prices a rotation calendar must remember

[Prediction](fiftysix/front_predictions.md) · [Physical reduction](campaign54_renewal.md) · [Three places](campaign55_thirdrent.md) · [Checker](fiftysix/expiryflow.py) · [Physical and grid certificates](../artifacts/campaign56/expiryflow.json)

For $c\ge1$ independent spare counts, keep the number of blocks and the sum of clipped margins. The remaining information in the entire real surcharge curve has **exactly $c-1$ continuous coordinates** in the worst case. Each one can independently change the result of a *further* positive-price read. This statement concerns continuous summaries for arbitrary real fees and later disclosure of the budget. It does not bound arbitrary discontinuous encodings or the memory for one prescribed budget.

A second result holds for every $c$. Splitting a fee into smaller positive fees can only increase the normalized deficit. This gives an exact grid algorithm for the worst transient at any capacity. In the limit over budgets and partitions the largest deficit at $u=b-S$ is
\[
V(u)=\max_{0\le j\le c}\{ju+j(c-j)/2\}.                 \tag{1}
\]
The finite-budget correction in LV is genuine. The supremum here allows shifting the budget and the fee total together.

## A physical difference with no extra diagnostic flag

Keep the eleven mandatory versions, count one root loss as a single expiry, and subtract the clean total. Evaluate backwards starting at a terminal block with no next first price. Margins below exclude that terminal and are listed in order of evaluation. In each row compare the alternative with its displayed base and apply the same last positive read to both. Deficits are in grid units.

| Capacity, grid | Base | Alternative | Only changed budget before read | Last read in grid units |
|---|---|---|---|---|
| 3, fifths | 1 2 4 | 2 2 3 | 1 | 1 |
| 3, fifths | 1 2 4 | 3 3 1 | 2 | 3 |
| 4, eighths | 1 1 2 4 4 5 6 | 1 1 2 4 4 6 5 | 2 | 2 |
| 4, eighths | 1 1 2 4 4 5 6 | 2 4 6 3 2 3 3 | 3 | 4 |
| 4, eighths | 1 1 2 4 4 5 6 | 1 3 4 4 2 3 6 | 4 | 6 |

Every alternative increases that one deficit by one grid unit and still increases it by one after the read. The first base has deficits $(1,9,24,39)$ at budgets 1 through 4. The second has $(0,2,14,36,68)$ through budget 5. All higher deficits follow from the common total. The surcharge falls when the deficit rises.

The checker installs each fifth-grid pair on all 24 original board orders, with rent one and next first price $8-k+\alpha$ at last switch $k$ as in LV. Half have capacity three and realize both separations. The rest implement the two-place control. It reproduces both old contacts at $2/3,5/6$, both neighboring values on each side on the $1/36$ grid, the odd grid and the terminal cost eleven. The four-place example uses a **new** star version system. Both boards have common root 1, common children 2 through 7, and respectively children 8 through 11 or 12 through 15. We retain all $3^4$ combinations of absent, occupied and valid optional keys. All three archived switch patterns of the final board pair are tested. Full enumeration checks each switch, independent ancestor losses, the common root and every double loss. This extension is a physical catalogue under the same expiry rules. It makes no claim that the original rotation census included a capacity-four catalogue.

## A conservation law

With $h$ blocks including the terminal, cumulative nonterminal margin $S$, and surcharge $x_b$, put
\[
D_b=11\min(h,b)+cb-x_b,\qquad y_i=D_i-D_{i-1},\quad y_0=D_0=0.
\]
At the terminal $y_i=c$ for every $i\ge1$. For a new margin $0\le a\le1$, write
\[
G_a(x)=a\lfloor x\rfloor+\min(a,\{x\}),\quad H_a(x)=x-G_a(x).
\]
Then
\[
D'_i=D_i-G_a(y_i),\qquad y'_i=H_a(y_i)+G_a(y_{i-1}).                         \tag{2}
\]
Indeed [the minimax](campaign54_renewal.md#reducing-to-a-moving-price) gives $\max_j(\min(D_i,D_{i-1}+j)-ja)$ for $i\le h$. The two integers bracketing $y_i$ suffice, yielding (2). Beyond $h$ the old increments equal $c$ from index $h$ onward, so keeping all versions and charging the additional mandatory loss gives the same formula. This also follows directly by substituting $D_i=c(i-S)$ for $i\ge h-1$. Each step advances the constant tail by at most one.

Both $G,H$ are nondecreasing. Thus $y$ stays ordered in $[0,c]$ and each entry is nonincreasing with time. More strongly, **two adjacent entries strictly between 0 and $c$ have gap at least one**. For the induction suppose $y'_i>0$ and $y'_{i+1}<c$. It suffices that
\[
G_a(y_i)\ge G_a(y_{i-1})+a,\qquad
H_a(y_{i+1})\ge H_a(y_i)+1-a.
\]
The respective unit shifts and monotonicity prove these if the old gaps were at least one. At the left exception $y_{i-1}=0,y_i<1$, positivity requires $y_i>a$. At the right exception $y_{i+1}=c,y_i>c-1$, the strict upper condition requires $\{y_i\}<a$. Each gives equality in the corresponding bound.

Suppose the interior entries occupy $l,\ldots,l+m-1$. Then $m\le c$ and their sum is $c(l+m-1-S)$ by telescoping in the tail. It lies strictly between $m(m-1)/2$ and $mc-m(m-1)/2$. The only deficits that could differ from $\max(0,c(i-S))$ are $l$ through $l+m-2$, all satisfying
\[
 |i-S|<(m-1)(1-m/(2c))\ \le\ (c-1)/2 .
\]
When there are no such entries the lower curve is exact. Consequently one can retain at most $c-1$ values at specified integer addresses and compute every new value by (2). A continuous implementation can instead store excesses in slots indexed modulo $c-1$ for $c>1$. They vanish at the endpoints when a slot changes address.

## Refinement and exact waiting times

Let $a+d\le1$. In the maximization defining $D'_i$ at $a+d$ choose $j=\lfloor y_i\rfloor$ or $\lceil y_i\rceil$ giving the value. In either case $y_{i-1}\le j$ by the gap. After charging $a$, the predecessor retains at least $D_{i-1}-ja$, and $D_i$ retains at least $\min(D_i,D_{i-1}+j)-ja$. Use the same $j$ again at $d$. This proves the claimed dominance, which persists through any suffix by monotonicity in the two deficits.

On a grid of spacing $1/Q$ run (2) repeatedly with $a=1/Q$ to the first zero of $D_b$, after $N$ steps. It exists since $S\ge b+(c-1)/2$ suffices. For positive budget and a period with at least one positive margin, **the largest first stable positive horizon is $1+N$ complete periods**. Indeed $N\ge bQ$ and after $1+N$ periods at least $N$ positive nonterminal units have been seen. Refining to single units can only raise the deficit. The one-block period of minimum positive price attains the answer, counting its terminal fee only as the boundary of the next copy. A fixed positive time ordering is used here, allowing an increase of the number of blocks during the mathematical comparison. The normalization removes the extra mandatory term. A zero total and a zero budget retain the earlier conventions. The panel compares the rule with the direct minimax for capacities 1 through 11 and both parities through denominator 64, recovering the exact three-place envelope at every step tested.

## Why the window cannot be shortened

First prove (1). For each real $u$, take the supremum of $D_b$ over all histories with $b-S=u$. Starting with a unit margin shifts all indices by one in (2), padding with zero, so histories may always be compared at a common large budget. At equal $S$ take the union of partition points to increase every deficit simultaneously. Truncating or extending the total by $\delta$ changes any deficit by at most $c|\delta|$ along a partition containing the cut. For a truncation inside a step first refine there. Hence the supremum $V$ is nondecreasing and $c$-Lipschitz. It is zero for $u\le-(c-1)/2$ and $cu$ for $u\ge(c-1)/2$.

Put $\Delta(u)=V(u)-V(u-1)$. It is continuous, nondecreasing and ranges from 0 to $c$. To see monotonicity, approximate both adjacent deficits at any two arguments using the **same** budget and partition. Shift up to a common budget, extend each shorter history to the larger total, refine the whole family and take the appropriate prefixes. Every requested deficit only increases toward its supremum. The difference on each prefix is $y_b$, which decreases as the total increases. The same simultaneous approximation followed by one step gives
\[
V(u-a)\ \ge\ V(u)-G_a(\Delta(u)).
\]
Whenever $\Delta(u)\le j$ this loses at most $ja$.

For every $1\le j<c$ take $u_j$ with $\Delta(u_j)=j$. On $[u_j-1,u_j]$ every decrease of argument can lose at most $j$ times its length. Equality holds across the full interval, so $V$ is affine there with slope $j$. These $c-1$ unit intervals have disjoint interiors and all lie within the strip of width $c-1$ between the two known tails. They therefore tile it in increasing slope order, giving (1).

At a fixed phase $S$ away from the contact endpoints one can therefore reach $c$ interior increments. Choose the center of the stationary pattern, with $c$ entries $1/2,3/2,\ldots,c-1/2$, shifting the budget sufficiently high. This is obtained from the differences of (1) at consecutive integers for $S$ integral at odd $c$ and half-integral at even $c$. Approximate these finitely many deficits simultaneously to within $1/8$ by the common refinement argument. The resulting finite history has $c$ interior entries.

### From many active entries to independent changes

Here is a local rank argument to rule out redundant real coordinates. We can refine any finite history, with arbitrarily small perturbations to its partial totals, so that the $m$ interior entries reached after each new step vary over a real open set of dimension $m$ on an affine piece. This starts with $m=0$. On such a piece choose generic old entries, avoiding integers, shared fractional parts and unit gaps. Take a new margin strictly in $(0,1)$, with at most one interior fractional part below it. If the last interior entry is below $c-1$, take the margin below **all** fractions first. When there are no interior entries a new one is created by $c(1-a)$.

* With no fraction crossed, every old interior row has identity derivative in the old variables. If a tail row enters, its derivative in the new fee is $-(c-\lceil y_{\rm last}\rceil)\ne0$ and its old derivatives vanish.
* With exactly one fraction crossed, say at $x=y_i=k+f$, that old coordinate enters row $i+1$ instead of row $i$. Row $i$ has no old derivatives and its fee derivative is $-(k-\lceil y_{i-1}\rceil)$. This is strictly negative unless $i$ is the first interior row and $k=0$, when that row vanishes. Indeed a predecessor in $(k-1,k)$ would have smaller fractional part by the strict unit gap. In the crossing case the old last interior entry exceeds $c-1$, so a new tail row can enter only if the crossed row is last. In all cases the surviving rows have full rank. The unaffected rows have distinct identity pivots and row $i+1$ can use the crossed coordinate.

For clarity, these steps can subdivide a prescribed margin to arbitrary accuracy without an infinite procedure. When the remaining amount is below the smallest fraction, finish within an arbitrarily small tolerance. Otherwise cross only the smallest fraction, unless the rule first calls for a birth at the tail. Choose an interior value below the second fraction and within the remaining amount, perturbing in ties. A crossing decreases at least one integer part, including a first-row death counted as a decrease in the ceiling. Each forced birth uses a new index. Up to any bounded total only boundedly many indices can enter by the window bound, and every entry is nonincreasing, so the exceptional steps are finite. Generic perturbations of earlier steps can be made arbitrarily small in the open affine pieces. Equivalently compare with the original history whose segment totals are the sums after subdivision. Refinement dominates that history, whose prices depend continuously on those totals. Having $c$ interior entries persists under refinement because the leftmost positive deficit stays positive and the excess immediately before the final interior increment stays positive.

We therefore obtain a finite affine piece of rank $c$. Prescribing the sum $S$ fixes the sum of the $c$ entries, leaving an open set in dimension $c-1$. Partial sums give exactly the independent deficits. After any sufficiently small common positive read at a generic point, $D'_i=D_i-\lceil y_i\rceil a$ still separates each coordinate. A continuous summary recovering all such prices must be injective on a $(c-1)$-dimensional open slice of the history parameters, by restricting to a local affine section. Invariance of domain excludes fewer real coordinates. The argument works in the abstract expiry recurrence for all capacities. Larger physical realizations require boards with enough distinct optional keys and the same independent count rule.
