# Half an installation from three coordinate ranges

[Before testing](fiftysix/sensor_plan.md) · [LV area bound](campaign55_motionlarger.md) · [Integer bounds](fiftysix/sectorgap.py) · [All thresholds](../artifacts/campaign56/sectorgap.json) · [Grid and lifting checks](../test_composition56_sectorgap.py)

**Ten messages suffice at every $n\ge3$. At least four are necessary at every $n\ge20$.** These apply both to marked walks and to spatial cycles. The previous upper bound was sixteen messages and the previous lower bound was asymptotic. The first new obstruction below at $n=20$ has just **one cell** to spare. It uses only triangle pairs. The exact eventual requirement of four messages remains open.

Use the [LV count-only disclosure](campaign55_motionsummary.md). An early message names a public menu of at most $3(n-1)^2$ triangular sites, then the decoder sees all directed edge counts and the joint ray word there. The lower bound allows choosing any sites at that price. The upper bound works even if the installer is restricted to the $6(n-1)^2$ inner cells, or the reader chooses among those after the early message. With one reported copy erasure, double all budgets and use twins. Each compulsory cell still needs its own surviving copy. A whole-cell loss instead defeats any forced singleton and leads to the [spectral continuation](campaign56_lagcell.md).

## Ten templates

Set $m=n-1$. Use cyclic count differences $(a-b,b-c,c-a)$ with sum zero. Each has width at most $n$. If a width equals $n$, [LV's exceptional case](campaign55_motionsummary.md#a-bank-of-at-most-sixteen-menus-for-every-size) after a coordinate permutation gives the cycle outright and distinguishes the possible based starts with six central triangles. The first menu below includes these.

Otherwise each difference, divided by $m$, lies in an interval $[-p_i,1-p_i]$ with $0\le p_i\le1$, chosen from its extrema. For example take $p_i$ equal to the negative minimum. For each box of choices $a_i\le p_i\le b_i$, install every triangle contained in the intersection of
$$
 -\lfloor m b_i\rfloor\le x_i\le\lfloor m(1-a_i)\rfloor,\qquad x_1+x_2+x_3=0.
$$
This closed convex region contains the walk. Omitted interior sites are outside that region because all the cuts follow lattice lines. Those sites lie in the unbounded face of the walk graph and add no distinctions.

Divide the following endpoints by eight. Use these five boxes and their five reflections through $p_i\mapsto1-p_i$. They cover the entire parameter cube.
$$
\begin{array}{ccc|r}
 p_1&p_2&p_3&128\,\mathrm{area}\\\hline
 [0,4]&[0,4]&[0,6]&188\\
 [0,4]&[0,4]&[6,8]&188\\
 [0,4]&[4,8]&[0,3]&191\\
 [0,4]&[4,8]&[3,5]&190\\
 [0,4]&[4,8]&[5,8]&191
\end{array}
$$
Measure area before rounding and at unit scale using the first two differences. This lattice basis has determinant one up to sign. Write $s=\sum b_i$, $l_i=1+b_i-a_i$. Translating to nonnegative coordinates of sum $s$ and subtracting the overflows gives twice the area as
$$
 \sum_{S\subseteq\{1,2,3\}}(-1)^{|S|}(s-\sum_{i\in S}l_i)_+^2 .
$$
Each lattice triangle has area $1/2$. Thus all ten menus meet the half-price cap. The slight slack allows rounding for any $m$.

## How one private cell forces a sector

Use $L=n-3$ and the smaller hexagon $H_L$ inside $H_{n-1}$. It has six sectors of $L^2$ triangles each, one for each order of the three prefix counts. An anchor for a triangle is an incident vertex in $H_{L-1}$. In the sector with the displayed order, anchors are projections of
$$
 (r,t,0),\qquad 0\le t\le r\le L-1.
$$
For each $r$ the next strip has $r+1$ triangles anchored singly at $t=0,\ldots,r$ and $r$ triangles anchored at both $t,t+1$ for $0\le t<r$. We may take the lower anchor, giving weight $1+[t<r]$ at $(r,t)$. Reversing the orientation of a sector permits the corresponding reflected choice.

**A joint demand.** Two anchors can be visited together by a balanced path with $n-4$ copies of each letter if their triples admit comparable lifts into $[0,n-4]^3$. A lift adds a common integer to the three coordinates. We claim any two different triangles with such anchors are simultaneously compulsory in one count class.

For disjoint triangles at anchors $v,w$, insert the triangle circuit $T$ at $v$ and a different incident circuit $A$ avoiding $w$. Do likewise at $w$ with both circuits avoiding $v$. Each circuit uses one copy of each letter, using exactly the available four extra copies in each direction. Swapping $T,A$ keeps the edge counts and becomes invisible if $T$ is omitted, since it then contracts. To see the targets differ, decompose the spatial cycle into primitive returns to $v$. The inserted $T,A$ are consecutive return words. Some other return visits $w$, so at least one return has neither name. In the cyclic list sum, over occurrences of $T$, their distances since the previous return outside $\{T,A\}$. This statistic changes by one on the swap. The same proof works at $w$. If the two triangles touch, instead use a base with $n-3$ copies through a common vertex, and insert the two circuits there and any third distinct incident circuit. The same distance statistic distinguishes their swap and either omission hides it. These witnesses work even for free recovery.

Call a triangle private if it occurs in just one menu. Its menu must contain every triangle jointly compulsory with it. In particular it contains its **entire sector**. To see comparability, take $(r,t,0)$ and $(s,u,0)$ with $r\le s$. If $t\le u$ use the displayed order. Otherwise take the second first, then lift the first by $s-r$. This also proves that distinct menus cannot own private triangles in the same sector.

## The exact contact counts used in the bound

Put $D=L-r$. Number the concentric angular sectors in cyclic order using the following choices of the other anchor. Each entry is a lower bound on compulsory cells in that sector, counting the private cell itself.
$$
\begin{array}{c|c|l}
 j&\text{anchor}&\text{cells}\\\hline
 0&(s,u,0)&L^2\\
 1&(u,s,0)&2LD-D^2+t^2\\
 2&(0,s,u)&D^2+2tD\\
 3&(0,u,s)&D^2\\
 4&(u,0,s)&D^2+2(r-t)D\\
 5&(s,0,u)&(L-t)^2+2tD
\end{array}
$$

For sector 5 comparability is equivalent to $s\le L-1-t$ or $u\le D-1$. Up to the first limit count whole strips, then count $2D$ cells per strip using lower anchors. For sector 2 require $s\le D-1+t$ and $u\le D-1$. For sector 3 use $s\le D-1$. Reflecting the three counts and reversing the path exchanges 1 with 5 and 2 with 4, replacing $t$ by $r-t$. These tests follow by comparing the unshifted earlier anchor to the largest lift of the later one. In particular each immediate neighbor's bound dominates both distance-two bounds, each of which dominates the opposite bound.

## How many sites can be private?

Write $F=3(L+2)^2$ for the cap. By [individual necessity](campaign54_walkfaces.md#why-the-interior-and-the-directed-counts-suffice) every one of $2F$ full inner sites must appear. With three messages at least $F$ are private. Therefore **at least $6L^2-F$ private sites must lie in the six smaller sectors**. A menu owns a sector if it has a private site there. At $L\ge17$ no menu can own four sectors since these would take $4L^2>F$ sites.

* With one owned sector, sum all six contact counts. Each private site satisfies $2L^2+4LD-2t(r-t)\le F$.
* With two, orient a sector so that sector 1 is outside and the other owned sector has contact bound no larger than sector 5. Counting the two sectors in full plus the other four bounds gives $2L^2+4LD+t^2\le F$. For each of the two owned sectors we can also charge two **distinct outside sectors**, avoiding any double count across the pair. For owned pair $(0,1)$ assign $(5,4)$ to 0 and $(2,3)$ to 1. For $(0,2)$ assign $(5,4)$ and $(3,1)$. For $(0,3)$ assign $(5,4)$ and $(2,1)$. Orient each owned sector towards its first assigned neighbor. The four outside payments are at least the two separate maxima, on each side, of $2LD-D^2+t^2$ and $D^2+2tD$. For the exceptional assignment $(3,1)$ the second immediate neighbor dominates the second payment. The sum of the four maxima cannot exceed $F-2L^2$.
* With three, the three smallest outside counts total $2LD+D^2$. At least two owned sectors have distinct outside neighbors, by taking ends of a consecutive triple or matching two of the separated runs on the hexagon. For each such flank count that neighbor and two opposite-size bounds, imposing $3L^2+2LD+D^2+t^2\le F$. The two maxima of their first-neighbor payments $2LD-D^2+t^2$ must sum to at most $F-3L^2-1$ since one more outside sector contains at least one forced cell.

For a pair of bills $(a,b)$ with a common sector budget $z$, bound the number of private sites by trying each attainable maximum $a_*$, then counting all surviving anchors with $a\le a_*$ and $b\le z-a_*$. This gives the bound for all $z$ by sorting the second entries for each threshold on the first. At $n\ge23$ the weaker single bill $a+b$ per anchor suffices, bounding the maximum of the sum by the sum of the maxima. Combine the two sector budgets at every split of the allowance. For the flanks use the same test with zero second bill. Finally consider all three ownership counts with sum at most six.

At $n=20$ the one-, two- and three-sector private bounds per menu are 193, 208 and 249. The best sum is 650 with one of each. The minimum needed is **651**. [The archive](../artifacts/campaign56/sectorgap.json) repeats the comparison through $n=53$. At 19 these inequalities allow more than the required private count. This is a failure of this lower certificate.

## Closing the infinite tail

For $L\ge50$, at most $2L^2/3+37L/3+71/6$ sites per menu are private in the smaller sectors. Indeed the two-sector inequality alone gives
$$
 4\sum_{t=0}^{L-1}\left(\frac L4+3+\frac3L-\frac{t^2}{4L}\right)
 =\frac{2L^2}3+\frac{37L}3+\frac{71}6
$$
by bounding positive integer depths $D$ and allowing two triangles per anchor. For a single sector use $2t(r-t)\le L^2/2$, so $D\le3L/8+3+3/L$. This counts at most $L^2-(5L/8-3-3/L)^2$ sites, within the same bound. For three owned sectors $2LD+D^2\le12L+12$ gives $D\le6$, hence at most $36L-108$ across the three. Three copies of the displayed upper bound fall short of $6L^2-F$ since $L^2-49L-95/2>0$. This proves the claimed all-scale exclusion.

A future test for four messages must address cells occurring in two menus, because no private site is forced by capacity alone at that price. The cyclic return witness also tests simultaneous obligations beyond pairs. At each of several disjoint selected triangles insert its own helper while avoiding one other marked vertex. If the smaller prefix cube admits that ordered list, all the selected triangles become compulsory together. Such a failure of a four-menu candidate can occur even after passing every pair test. A universal solution must also meet the larger bounded-face obligations of the ray words.

## A quantitative margin beyond half

There is a stronger asymptotic price for **three** early messages. For any $n\ge5$ let $F$ now denote an arbitrary uniform cap. Put
$$
 u=\frac{1}{2(1+\log 2)}<\frac3{10}.
$$
Any successful bank of three must satisfy
$$
 F>(3+u)(n-3)^2 .
$$
Thus the liminf of the required fraction of the $6(n-1)^2$ cells is at least $(3+u)/6$, about **54.92 percent**. The all-$n$ bound with $u$ only improves on the exclusion at exactly half once the outer layers are comparatively small.

Suppose the cap is at most that threshold. Counting appearances among the $6(L+2)^2$ compulsory cells and discarding the outer two layers leaves at least
$$
 6(L+2)^2+6L^2-3F\ \ge\ 3(1-u)L^2+24L+24
$$
private sites in the smaller sectors. Some one menu must therefore have at least $(1-u)L^2+8L+8$ private sites there. It owns at most three sectors. Use exactly the contacts and the exterior sector assignments proved above.

* One sector. Since $2t(r-t)\le L^2/2$, the depth satisfies $D\le9L/20$. This gives at most $(1-(11/20)^2)L^2<0.7L^2$ private sites.
* Two sectors. Let $a,b$ be the two outside allocations, each paying both assigned sectors, divided by $L^2$. Thus $a+b\le1+u$. The separate contacts in either allocation imply $2D(L+t)+t^2\le aL^2$ on the first side, and the same with $b$ on the second. For $x=t/L$ there are at most two triangles per positive integer depth. Together at this $t$ there are at most
  $$
   L\frac{(a-x^2)_++(b-x^2)_+}{1+x}
   \le L\left(1-x+\frac u{1+x}\right)
  $$
  private triangles. The inequality follows by concentrating the two nonnegative allocations on one side at fixed sum. Sum over $t=0,\ldots,L-1$. The decreasing function on the right, after removing $L$, has integral $1/2+u\log 2=1-u$. The left endpoint sum is therefore at most $(1-u)L^2+(1+u)L$ including its rounding term.
* Three sectors. The middle sector uses $D\le uL/2$, giving at most $uL^2$ sites. Allocate distinct neighboring sectors to the two flanks. Now $a+b\le u$, and $2LD-D^2+t^2\ge LD+t^2$. As before both flanks together contribute at most $2L(u-x^2)_+$ at that $t$. Integrating and retaining the endpoint error bounds this by $\tfrac43u^{3/2}L^2+2uL$ in total. Even with the middle sector this is below $0.52L^2+0.6L$.

Each case contradicts the required count. The logarithm in the margin is the integral of a reciprocal affine function coming from the two simultaneous outside contacts. It arises before any estimation of actual message traffic.

This also constrains physical revisions. Suppose four half-size menus work. For every ordered pair $i\ne j$ one must have
$$
 |M_i\setminus M_j|>uL^2-12L-12 .
$$
Otherwise retire menu $i$, extend $j$ by those sites and reroute each former $i$ table to $j$. Forgetting extra punctures gives the old reading, contradicting the three-message bound. The lower bound is useful for large $L$. Even arbitrary reassignment of the retired tables would still require some recipient to grow past the same absolute cap. This prices a loss of one **installation choice** separately from the reported erasure of a physical copy.
