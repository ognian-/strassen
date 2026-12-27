# LV · Thirty-eight colours fail on a single distant turn

[Prediction](fiftyfive/distant.md) · [LIV turn and joint certificate](campaign54_corners.md) · [Board controls](campaign54_rings.md) · [Algorithm](fiftyfive/distant.py) · [Permutation search](fiftyfive/_distant.cpp) · [Evidence](../artifacts/campaign55/distant.json) · [Independent test](../test_composition55_distant.py)

For jump four the earlier clique of 37 misses **two** necessary colours. A finite set of 138 destinations already requires 39. There is also a 39-colour code along the entire central strip containing those destinations. Extending to both unlimited arms is harder. If one diagonal step always acts by one permutation of the names, **even 40 fail** there.

| Jump $r$ | Largest distant clique | Exact central strip | Entire distant turn | First board certified here at the strip lower bound |
|---:|---:|---:|---:|---:|
|3|23|25|25–27|$R=10$|
|4|37|39|39–43|$R=15$|

Here “first” refers to the displayed witnesses. No minimality of the board radius is asserted. In particular this rules out 24 on all boards of radius at least ten at jump three. The radius-fifteen proof at four cannot be applied at radius twelve. The old 38–43 interval there needs [separate finite checks](campaign54_rings.md). The full-turn upper bounds in this table concern a single ordered plane. They do not automatically colour an actual board containing four overlapping turns.

## A finite certificate without a symmetry assumption

Use $h=\max(x,y)$ and $d=y-x$. The order of the ideal northeast turn is lexicographic in $(h,d)$. Join two distinct destinations when some **strictly earlier** common centre sees both at Chebyshev distance exactly $r$. The sender gets only its destination and the public jump length. In a bounded destination set still permit all such centres, including those outside the set.

The central strip consists of $-r-1\le d\le3r-1$ with every integer $h$. Each colour is an independent set. Give the vertices nonnegative weights. If their total is $W$ and each independent set weighs at most $t$, at least $\lceil W/t\rceil$ names are necessary.

| $r$ | Positive sites | $W$ | Exact independent maximum $t$ | Ratio |
|---:|---:|---:|---:|---:|
|3|62|97|4|$24+1/4$|
|4|138|267|7|$38+1/7$|

Here is a compact specification of the weights. Set $t=1+r(r-1)/2$ for these two radii. For $0\le h<t$ start each layer at
$$
 w_d=\begin{cases}1&d<r,\\\min(r+1,3r-d)&d\ge r.\end{cases}
$$
Give the next $r$ layers initial weight zero. For $0\le j<r$ subtract $A_j(d)$ from layer $j$ and add $B_j(d)$ to layer $t+j$. For $d<r$ both are $[j=0\text{ or }d>j]$. For $d\ge r$ they are
$$
 A_j(d)=\min(r-j,3r-d),\qquad
 B_j(d)=\min(r-j-[d>2r],3r-d).
$$
The endpoint corrections lose just three and six total weight respectively. They were found by optimizing the free boundary terms in a strip calculation. The check needs no fitted potential or floating-point optimizer.

Number positive sites by $(h,d)$. At a set of remaining sites pick the last $v$ and compare deleting it with taking its weight and removing its entire closed neighbourhood. These are exhaustive alternatives. Keeping answers for identical remaining sets gives 277 and 1,678 subproblems on the ideal graphs, including the empty set. The stored maximizing site IDs are $(8,18,30,61)$ and $(11,77,86,137)$ starting at zero. An independent test rebuilds every conflict by scanning physical centres, then uses the **opposite** branch order.

For ordinary placement use $(h-\max(d,0),h+\min(d,0))+(s,s)$. For the southeast seam follow this by $(x,y)\mapsto(y+1,-x)$. With $s=5r$ both physical graphs coincide with the ideal graph including order ties. With $s=r+1$ the ordinary graph retains all 1,256 edges for three, and 5,132 of 5,135 for four. The maxima and colourings still pass. Every site is reached. The seam at this shift also passes, one board radius farther. At $s=r$ ordinary placement, the same certificates fail. Individual colours can weigh six and ten respectively. This checks the geometric placement. Other witnesses there remain possible.

## Matching codes and a second derivation of the bound

Use the following phases in increasing order of $d$. Send $h$ plus the phase, modulo the indicated alphabet.

| $r$ | Modulus | Phases |
|---|---:|---|
|3|25|6, 12, 11, 10, 17, 18, 24, 22, 3, 14, 7, 19, 0|
|4|39|26, 1, 0, 38, 37, 36, 8, 17, 15, 13, 22, 4, 32, 27, 9, 18, 0|

Translating the centre along the diagonal preserves all lists and adds a constant to all names. Normalize the centre to height zero and take every centre diagonal within $2r$ of the strip. Enumerate its shell and retain exactly the later sites in the strip. Every pair in a list must have distinct names. There are 361 and 799 distinct tests after collecting by the two destination diagonals and relative height. This proves an all-height upper bound and verifies the two sparse optima separately in the actual placements.

The interior weights came from a transfer of the overlap test used in [ordered histories](campaign55_otherorigins.md). Two confusable heights differ by at most $r$. Keep one independent colour on $r$ successive layers. A possible next layer gives a transition exactly when their union is still independent. Charge $z$ equal to the weight on the oldest layer, then forget it. A transition $U\to V$ must satisfy
$$ z+P(U)\le1+P(V). $$
Start $P$ at zero and simultaneously raise each destination to at least the largest required value. After four and five rounds respectively every inequality holds. There are 453 states and 1,860 transitions for three, 4,138 and 16,777 for four. The maximum final potential is $r$. Summing shows one colour carries at most $H+r$ weight in $H$ layers, extending by empty layers for the last transitions. Since $\sum_d w_d$ is 25 or 39, arbitrarily long strips require at least those prices. The finite endpoint correction above replaces the long-strip argument by a small witness. These same lower bounds hold for fractional covers of the infinite central strip by summing the inequality over a weighted cover and letting $H$ increase.

## A full-turn code for every $r\ge3$

Set $m=r^2+(r+1)^2$. Reserve two additional names, one for each entire diagonal $2-r$ and $r-1$. These diagonals are individually independent. Two same-diagonal sites increase strictly in both coordinates, and the earlier point in $|d|<r$ cannot be seen together with a strictly larger one. A centre at distance $r$ from the smaller and within $r$ of the larger must reach $r$ **above** the smaller in some coordinate, exceeding its height.

Elsewhere send the residue of $(r+1)x-ry$ plus a side-dependent offset modulo $m$.

| Zone | Range of $d$ | Offset | Equivalent translation |
|---|---|---:|---|
|A|$d\le1-r$|0|$(0,0)$|
|B|$3-r\le d\le0$|$r$|$(0,-1)$|
|C|$1\le d\le r-2$|$r^2-1$|$(r-1,0)$|
|D|$d\ge r$|$r(r+1)$|$(r,0)$|

To see why this works, the two vectors $(r,r+1)$ and $(r+1,-r)$ generate the kernel of the unshifted residue. Both vanish there, their determinant has magnitude $m$, and a diagonal step adds one. Same-diagonal collisions are impossible within $2r$. Order a putative colliding pair by increasing diagonal and write its displacement as $(u,v)$. Adding the second translation and subtracting the first produces
$$
 i(r,r+1)+j(r+1,-r).
$$
Since $|u|,|v|\le2r$ the translated coordinates have magnitudes at most $3r,2r+1$. Taking dot products and dividing by $m$ gives $|i|,|j|<3$.

Here are all possibilities surviving the two zone restrictions, coordinate bounds, strictly increasing diagonal and height gap at most $r$.

| Zones | $(i,j)$ | $(u,v)$ |
|---|---|---|
|AA, BB|$(1,0)$|$(r,r+1)$|
|AB|$(1,0)$|$(r,r+2)$|
|AC|$(1,0)$|$(1,r+1)$|
|BC|$(0,0)$|$(1-r,-1)$|
|BC|$(1,0)$|$(1,r)$|
|BD|$(1,0)$|$(0,r)$|
|CD|$(0,-1)$|$(-r-2,r)$|
|DD|$(0,-1)$|$(-r-1,r)$|

The BB and second BC rows require $r\ge4$. For reproducibility take $d$ in the first interval and $d+v-u$ in the second. The height difference is $u$ on the right, $v$ on top and $v+d$ across. Intersect all lower and upper bounds on $d$ by comparing each lower to each upper. Every remaining inequality is affine in $r$. The [checker](fiftyfive/distant.py) computes the value at three and the slope by first difference and intersects the resulting integer half-lines with $r\ge3$ for all ten zone pairs and 25 choices of coefficients. This eliminates the unbounded parameter exactly.

In AA, BB and AB the centre would have first coordinate at least $x$ and second coordinate strictly above $y$. It cannot precede this right-side point. In AC the first diagonal must be $1-r$, hence the strict increase in both coordinates is impossible. In both BC cases the smaller point is also in $|d|<r$. In BD the first diagonal has to be zero. A centre with second coordinate at least $y=x$ cannot precede the corner. In CD and DD the centre would have second coordinate at least $y$ and first strictly less than $x$, later than the initial top-side point. All possible collisions are excluded. This gives $2r^2+2r+3$ on the full turn. It also specifies precisely the overlap obligations for passing to other orientations.

## Why extending the optimal strip is hard

Suppose translation by $(1,1)$ acts by a fixed permutation $P$ of the names. This permits arbitrary independent phases at different diagonals and any disjoint cycle structure. Write a name as $P^h x_d$. At jump four there is no such colouring with 40 or fewer names, already on $-20\le d\le20$. Pad unused names by fixed points. The top-side LIV clique $K_0(4,0)$ lies on diagonals from 4 through 20, each with self-conflicts at all height differences 1 through 4. Every name in this clique therefore lies on a cycle of length at least five. There are only three places left for shorter cycles.

Enumerate all 1,667 partitions of 40 with at most three elements on short cycles. Give each cycle consecutive labels in its cyclic order. Visit diagonals from 20 downwards. A conflict at relative height $t$ forbids $P^{-t}x_i$ on the later visited diagonal. Propagate every such deletion up to 16 diagonals away, including self restrictions before the recursion. Try every surviving choice, breaking symmetry only on first use of a cycle. Its first label suffices by rotating that cycle, and equal-length unused cycles can be put in order of first use. These relabellings commute with $P$. The [exhaustion](fiftyfive/_distant.cpp) visits 34,563,411 nodes. No cap or tail regularity assumption enters this exclusion. The central 39-colour code itself has just such a shift. **No** 39- or 40-colour extension can preserve that kind of action, even after refitting the phases.

The unrestricted full-turn minimum stays in 39–43. In the permutation class it stays in 41–43. At three the unrestricted interval is 25–27. Further searches with two height phases and fitted linear ends supplied no smaller certified upper bound. Their failures do not narrow these intervals. A useful next test is to allow a permutation only after two diagonal steps and to force the saturated strip transition inequalities before trying the tails.

## Multiple requests

For $n$ independent requests with separate earlier centres, a pair of words is confusable when each coordinate is equal or confusable. The [LIV square-sum bound](campaign54_corners.md) still gives a base of at least $37+38/(37\cdot609^2+1)$ at four on the whole distant turn, by tensoring its positive semidefinite witness. We rechecked its actual coordinate certificates and the old clique boxes. At three the 23-clique gives the stronger old bound. Repeating the new single codes bounds the respective joint bases by 43 and 27. The new scalar weight certificate does **not** by itself tensorize for this confusability rule. Independent sets of words need not project onto independent sets. A single moving path with successive dependent centres uses the different [ordered path contract](campaign54_pathfront.md). No equality of these prices follows here.
