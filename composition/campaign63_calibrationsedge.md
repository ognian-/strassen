# LXIII · One missing cycle weight and one free output side

[Prediction](campaign63_calibrations.md#predictions-before-the-fresh-tests) · [Earlier six-cycle proof](campaign62_calibrations49.md) · [New purchases](sixtythree/calibrationsedge.py) · [All losses](../artifacts/campaign63/calibrationsedge.json)

Use the installed 49 and 21, the five original interiors and replacement 2, all 28 old answers, one announced loss anywhere, and the same ordinary outer four-space $W$. Two consequences of keeping actual purchase addresses are stronger than the apparent rank tests.

* **One missing cycle coefficient does not lower the six-purchase lower bound.** This includes targets with rank-two output weight, without height bounds or restrictions on mixing. We exhibit two such sparse targets protected together by ten additions.
* For the original LXI thirteenth answer, **freeing either output side completely still cannot achieve gain 100 with six purchases** if the other side retains its original combined direction. The result holds even in the changed second installation at arbitrary height.

## One exceptional edge can be ignored

Let the target modulo the old space be $C\otimes g$ where $C\in W$ has at least five nonzero coefficients among the six cycle slots $a,b,c,d,e,f$ and $g$ is outside the installed inner ten-space $H$ in the inner eleven-space $K$. Write matrices in [the physical bases](campaign61_displaced49.md#the-six-cycle-in-the-actual-seven). A five-purchase solution gives the same pencil as in [LXII](campaign62_calibrations49.md). At $A$ all old and new coefficients are nonzero. The five new coefficients have one vanishing point each away from $A$. At such a point of multiplicity $k$ the rank is at most $5-k$. Mark one cycle edge as exceptional, covering the possible zero. Each of the remaining five is nonzero away from $A$ and can have rank below two at most once there by the exterior projection obstruction. Call rank below two bad, including zero on the exceptional edge.

At a vanishing point with some bad edge, **at least $2k$ edges are bad**. For $k=1$ the proof excluding a single bad edge in LXII works without change for rank zero too. The other five ranks would all be two and cancellation would force rank two on the bad edge. For $k=2$ two good edges must meet by a triangular corner, leaving at least four bad. For $k=3$ each good edge would have a disjoint nonzero edge, impossible. Even $k=4$ is impossible since two disjoint edges are nonzero. An entirely good vanishing point has $k=1$ and rank four.

If the exceptional edge has a nonzero two-minor polynomial it can be bad at most twice. This gives at most seven bad incidences, hence at least two distinct entirely good vanishing points. Suppose instead it is always bad. Each vanishing point then consumes at least $2k-1\ge k$ bad incidences on the other five edges. Equality throughout is necessary. It forces five distinct points, each with exactly one additional bad edge, a different one every time.

Here is the obstruction to that equality case. Two bad edges at distance two around the six-cycle cannot be the only two. Permute the three cycle columns so that the structural zeros are diagonal. All three rows and columns contain a good edge because the two bad edges do not meet. Factor the cycle through four dimensions, padding if necessary. Write $U_i$ for the left block rows of the factorization, $V_i$ for the right block columns. Each has rank at least two, and $U_iV_i=0$. Hence each has rank exactly two with $\ker U_i=\operatorname{im}V_i$. Then
$$
 \operatorname{rank} U_iV_j
 =2-\dim(\operatorname{im}V_i\cap\operatorname{im}V_j)
 =\operatorname{rank} U_jV_i.
$$
The two bad edges would be opposite. A partner at distance two is required twice by the equality case, a contradiction.

Thus there are two good rank-four points. The [ordinary-outer and repeated-eigenvalue steps](campaign62_calibrations49.md#rank-four-forces-an-ordinary-outer-matrix) now apply verbatim. Indeed two real eigenvalues would give two rank-two parameters where every one of the five nonexceptional edges is bad twice. The bound also applies when the coefficient $p$ outside the cycle vanishes. It needs no assumption about the number of deficient coefficients inside the $H$ value of the exceptional edge.

## Two sparse answers on one list

For a two-by-two output weight $(x,y,z,w)$ in row order, the seven coefficients are
$$
 (x+w,z-w,y+w,x+z,y-x,w,x).
$$
An isolated zero among the last six forces $xw-yz\ne0$, by substitution. For instance $z=w$ would require $w=0$ or $x=y$ at rank one, and $y=-w$ would require $w=0$ or $x=-z$. The remaining four follow by the same substitutions or the determinant. Thus simply changing the two output vectors in the LXI construction cannot test this case.

Take $O=(1,1)^T(1,2)$ and $V=(1,2)^T(1,3)$. Buy both output weights $4O-V$ and $O-V$ at the **same** additional inner weight of LXI. Their seven-slot rows are
$$
 (5,0,7,5,2,2,3),\qquad(-4,3,-5,-1,-1,-4,0).
$$
The joint interval on every installation is $[6,10]$. For the upper end retain the four purchases of $O\otimes F$ in the [separated family](campaign61_displaced49.md#protecting-the-thirteenth-too), where $F$ has all eleven coefficients nonzero in the basis extended by $g$. In place of the two purchases of $O\otimes g$ take two for **each** of the weights
$$
 N(t)=((1,1)+t(1,2))^T((1,2)+t(1,3)),\qquad t=1,-1,2.
$$
On this list the interpolation coefficients of $6O,6V$ are $(6,2,-2)$ and $(-3,1,2)$. In particular the original relation still covers every purchase. Correct for the old seven components of $g$ when asking for its pure inserted weight. The [receipt](../artifacts/campaign63/calibrationsedge.json) checks the two targets on all 256 entries and the rank 79 relation with all 80 coefficients nonzero. The fields `peaks` give, by erased index, the maximum absolute sum with its demand index at the actual scales and in the limit when **only** the ten new products become arbitrarily large. `multiplier` clears every erased readout at the original scales.

At the installed height eight the peaks in order $1,2,3,4,5$, changed 2 are $1346,1442,768,3194,3064,1024$. In the unbounded new-scale limit they are $1304,1400,746,3066,2916,1002$. The least common readout multipliers at the installed scales are $144,144,72,864,4320,216$. These are exact service prices for these lists because the relation is unique and no coefficient in it is zero. They are not gain optima over other lists.

There is an exact restricted optimum here. Freeze the four $O\otimes F$ purchases and replace the $g$ list only, using arbitrary outer dyads times $g$. Recovering both outputs forces their outer span into the replacement span by projection modulo $H$. A parity using every essential purchase exists by the same subtraction argument. Reducing it modulo the old space, the replacement sum belongs to the span of the two outer dyads of the frozen four. More formally apply any inner functional vanishing on $H$ and equal to one at $g$. Either way its outer rank is at most two. The combined column and row spans of the replacements have dimension four since $4O-V$ has full output rank and ordinary contraction duplicates it. Product rank with all coefficients nonzero gives $8-n\le2$ for $n$ replacement dyads. Hence six replacements are necessary even allowing unbounded scales under this restriction. The unrestricted joint optimum remains open.

## Keep either combined direction and free the other one

Return to LXI's six purchases and original single extra answer $O$ at the exterior inner weight. Keep only the left output combination $(1,1)$, **or** only the right combination $(1,2)$. The free side can use all sixteen scalar coordinates. No height limit is needed. The following are lower bounds on worst absolute sum after loss, already on the old answers.

| Installation | 1 | 2 | 3 | 4 | 5 | Changed 2 |
|---|---:|---:|---:|---:|---:|---:|
| Either restriction |122|136|136|392|392|168|

**Why the old corrections usually lie on one line.** The eight-dimensional outer space with the single restriction enlarges the actual seven to dimension 13 on each side by [elimination](sixtythree/calibrationsedge.py). Its intersection with the seven is thus exactly the two ordinary free output entries. Write the new span's intersection with these two entries tensored with $K$ as $T$. After restriction to input supports and permutation, elements of $T$ are $Z\oplus Z$ with $Z=[X\ Y]$ or its vertical counterpart, $X,Y\in K$. Write $L$ for the subspace with $X,Y\in H$. These are exactly the corrections on old products. The extra demand gives a member of $T$ whose projection modulo $H$ is the prescribed outer weight. Conversely any such projection must be along that same weight **if** we restrict $T$ to its inverse image of that line. Make this restriction from now on. It leaves $L$ unchanged and $\dim T=\dim L+1$. The full-support relation supplies $A\in L$ using all purchases, and having all seventy old coordinates nonzero. The combined column and row dimensions of $Z$ are at most three each by duplication.

Suppose both are at most two. Project $Z$ onto each of the seven outer letters separately. Each projection has combined row and column dimensions at most two, contains a full $H$ coefficient list and an exterior direction, and lives in $K$. Hence it has dimension at most two by the [line or conic argument](campaign62_displaced49.md#a-rank-bound-from-the-doubled-representation). In particular the image of $L$ at each letter has dimension one. Three of these linear combinations are $X,Y,X+aY$ up to nonzero factors, with $a\ne0$. If $\dim L\ge2$ then $L$ consists of **all** pairs of scalar multiples of one matrix $P$. Indeed the first two coordinate images give the ambient two-space and the third identifies their lines. Its doubled free side forces $P$ to have rank one. On that side the two copies of its one-dimensional support occupy the whole two-dimensional space available to $T$. Thus each block of every $Z$ shares one factor with $P$. The rank-one locus of $K$ contains no line, so both blocks are multiples of $P$, impossible for an exterior answer.

Now suppose at least one combined dimension equals three. By the [same dual-basis argument](campaign62_displaced49.md#a-rank-bound-from-the-doubled-representation), $\dim T\le3$, and at equality $T$ has a basis of three rank-one rectangular matrices each entering $A$ nontrivially. In detail the six new factors on that side form a basis of the doubled support. Restrict its dual basis to the first copy and choose three independent restrictions. For each, the corresponding image on $Z$ lies on one fixed line, with nonzero coefficient at $A$. Equality gives independent access to these three coefficients, hence three rank-one matrices. Each is a pair of proportional inner dyads, because independent dyads sharing a leg would give a rank-one line in $K$. At least two of the three are exterior and both have the prescribed outer ratio, by cancellation at $A$ and the restriction on $T$.

Use the [exterior lists and counts](campaign62_displaced49.md#what-two-independent-corrections-can-cover). In banks 1 and 3 the returning exterior combination has only the $J$ direction among projected weights. To involve the unequal diagonal requires the third product to be of type $D$, which still misses the second extra coordinate. In bank 2 the returning combination has no projected weight and a single remaining product cannot reach all three extras. Thus in these three installations $\dim L=1$. In changed 2, returning exterior combinations are confined to slots 5 and 6. So projecting corrections away from those two leaves at most a line. In 4 and 5 the third product must be of type $D$, the only possible unequal diagonal. Its entire phase plane lies in the span of positions 5,6,9, since slot 9 is the installed $D$ dyad and the conic's two pure terms are slots 5 and 6. This is the same phase identity used in changed 2, with no change of the original seven. Away from those three slots only the two exterior terms remain and their cancellation imposes one equation. Again the projected corrections lie on a line. This proves the claimed one-dimensional property in all cases, keeping respectively all positions, all but 5,6 or all but 5,6,9. The projection is nonzero by full support.

**Cost of the line.** Normalize its generator to absolute sum one on the retained old positions. At each retained inner index the seven coordinates have one of the forms
$$
(r+s,r-s,2s,2r,s-r,s,r),\qquad
(r+2s,-s,2r+2s,r+s,r,2s,r).
$$
Their absolute sum is at least fourteen times the smallest absolute value. To verify, normalize the smallest to one, fix all signs and minimize the resulting linear function. Every minimum face has a vertex since each sublevel is bounded. The [vertex lists](../artifacts/campaign63/calibrationsedge.json) intersect all pairs of signed constraints and achieve fourteen on each side.

Let $G$ denote worst gain, $B$ maximum inner bill and $v_j$ the largest absolute inner demand coefficient on slot $j$, using the seven actual inner demands of LXII. Each outer slot has coefficient of absolute value one in some ordinary answer, whose absolute sum is at most four. Erasing that slot paired with $j$ forces a correction of magnitude $v_j$ there, with projected absolute sum at most $G+4B$. Thus every one of the seven normalized values is at least $v_j/(G+4B)$ in absolute value. Summing gives $G\ge14\sum_{\rm kept}v_j-4B$. This is an erasure argument on the six-purchase service even if multiple independent correction policies exist. It says nothing about either side if **both** directions change. In reverse it dictates an intervention for any gain-100 compiler. It must use private coordinates on both sides somewhere among the six, even when allowing arbitrarily accurate and inexpensive rescalings.
