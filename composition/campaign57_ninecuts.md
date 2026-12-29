# Nine choices from the second threshold crossing

[Prediction](fiftyseven/menuwidth.md) · [Integer certificates](fiftyseven/ninecuts.py) · [All finite boxes and cuts](../artifacts/campaign57/ninecuts.json) · [Direct cell checks](../test_composition57_ninecuts.py) · [LVI ten boxes](campaign56_sectorgap.md)

**Nine public menus suffice at every size $n\ge3$** for the [LV early count message](campaign55_motionsummary.md). Each uses at most $3(n-1)^2$ of the $6(n-1)^2$ inner triangles. The same index serves both targets even if the choice between a marked word and a spatial necklace comes later. With a reported single-copy erasure double the physical sites. A whole-cell loss has [different consequences](campaign56_lagcell.md).

Write $m=n-1$. Follow counts $z=(a,b,c)$ of the three letters from zero to $(n,n,n)$. The plane uses coordinates $(a-c,b-c)$, with the three cyclic differences $x=(a-b,b-c,c-a)$ summing to zero. A unit triangle has area $1/2$ in either chart, using the first two differences for the second chart. Each coordinate of $x$ has width at most $n$. At width $n$ use the [exceptional case](campaign55_motionsummary.md#a-bank-of-at-most-sixteen-menus-for-every-size) and a panel containing the six central triangles. Henceforth every width is at most $m$, so $|x_i|\le m$.

## Recover a useful ordering from a count table

A table specifies directed edges and multiplicities. Choose any one Euler tour from the origin by a fixed rule. The tour need not reproduce the true order, since **every tour has the same occupied edges and bounded faces**. The cut below supplies enough sites for every order simultaneously. This use of an auxiliary order permits sharper guarantees than estimating the three widths separately.

For nonnegative bounds $A$ put
$$
 P(A)=\{z\bmod (1,1,1):z_i-\min_j z_j\le A_i\text{ for all }i\}.
$$
It is the projection of the box from zero to $A$. Each panel consists of all triangles in $P(A)\cup -P(B)$. This union of two convex polygons through the origin is star-shaped. Every point outside it can escape to infinity along its radial ray. Thus if the union contains the occupied edges it contains all bounded faces. Integral sides follow lattice edges. The [bounded-face criterion](campaign55_motionsummary.md#an-exact-test-for-any-size) proves sufficiency.

Fix integers $0<s<t<m$. Stop immediately before the **second distinct letter** passes from count $s$ to count $s+1$. In coordinate order $H,J,L$ the counts then read $(h,s,l)$ with $h>s$ and $l\le s$. Letter $J$ takes the crossing step.

| Condition | $A$ | $B$ | Choices |
| --- | --- | --- | ---: |
| $h\ge t+1$ | $(m,s,s)$ | $(m-t,m-s,m)$ | 6, ordered $H,J,L$ |
| $h\le t$ | $(t,t,s)$ | $(m-s,m-s,m)$ | 3, only $L$ |

Before the step the upper bounds follow from the counts. After it use the remaining counts $(n,n,n)-z$. Any entry bounded by $m$ in the table may use the width assumption. The crossing edge itself needs checking since a union need not be convex. In the second row both endpoints lie in $P(A)$. In the first row the new endpoint could leave $P(A)$ only if $l=0$. The old endpoint could fail the suffix box only if $h=n$, since $h\ge t+1$. The simultaneous event would have width $n$. Hence a single polygon contains this edge too. All nine panels include the central six triangles.

## Exact pricing and rounding

The area of $P(A)$ is $\sum_{i<j} A_i A_j$, by partition into regions with a specified lowest coordinate. For an overlap order $z_i\ge z_j\ge z_k$ put $u=z_i-z_j$ and $v=z_j-z_k$. In the overlap
$$
 u,v\ge0,\quad u+v\le d=\min(A_i,B_k),\quad v\le A_j,\quad u\le B_j .
$$
Twice its area is
$$
 d^2-(d-A_j)_+^2-(d-B_j)_+^2+(d-A_j-B_j)_+^2 .
$$
Subtract this over the six orders from the sum of the two panel polygon prices. At $s=.45m,\ t=.64m$ the two triangle prices are **$2.9855m^2$ and $2.9832m^2$**. With both thresholds rounded down, only the suffix polygon can grow. Growing one coordinate by at most one adds at most $4m$ to twice the area. The excess is at most $8m$ on either panel, within the slack for $m\ge552$. At every $41\le m\le552$ the archive verifies one of the four choices obtained by taking either floor or floor plus one in each coordinate.

## Finite boxes

For $2\le m\le40$ assign $p_i=-\min x_i\in[0,m]$. Then $-p_i\le x_i\le m-p_i$. An integer product box $a_i\le p_i\le b_i$ buys the convex region $-b_i\le x_i\le m-a_i$. Put $h=\sum b_i$, $l_i=m+b_i-a_i$. Translating to a nonnegative plane section gives the triangle price
$$
 h^2-\sum_i(h-l_i)_+^2+\sum_i(h-\sum_j l_j+l_i)_+^2 .
$$
The inclusion-exclusion here is the same clipped-simplex computation that prices the two-polygon overlap. Each archive row is a partition of the integer cube, with at most nine boxes. Verify integral endpoints, pairwise disjointness, total volume $(m+1)^3$ and every price. The box of $(1,1,1)$ includes all six central triangles. The certificate suffices independently of how the recursive search obtained it. Allocating the larger number of descendants to the low side of a cut was useful at $m=36$.

## What fails with four

Impose the extra requirement of buying the **entire** range polygon for every parameter $p$. Menus can be arbitrary subsets of the triangles and can serve any grouping of requests. At $m=2,3$ four menus pass. At $m=4$ the 85 requests already defeat four. The finite recursion takes one uncovered request and tries adding it to each menu whose resulting union fits, treating the first empty slot as representative of all empty slots. The negative tree has 438 nodes.

[The translated hexagon problem](campaign57_hexrange.md) reduces this obstruction to 19 essential requests and separates the continuum and discrete prices. At the same $m=4$, **three** menus work on the [actual walks](campaign56_jointreader.md). No impossibility for four arbitrary count-only menus follows from the range experiment. Attempts with extra coordinate symmetries and grid cuts did not settle the eight-menu upper bound. The previous unconditional lower bound of [four for $n\ge20$](campaign56_sectorgap.md) still applies.
