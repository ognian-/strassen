# Which common witness do the reports require?

[Assessment and unfiltered theorem](campaign55_interactions.md) · [Prospective test](fiftyfive/interlock.md) · [Panel](fiftyfive/shelljoint.py) · [Exact counts and witnesses](../artifacts/campaign55/shelljoint.json) · [Tests](../test_composition55_shelljoint.py)

The forecast that a clipped or ordered centre would need a fifth report fails. The four-report bound survives even when both restrictions apply. Five reports are necessary for a different question on a single square shell, namely the existence of an interpolating polynomial.

## An exact set of centres survives compression

For a finite nonempty set $P$ of lattice points and a common positive integer $r$, let $F(P)$ be all lattice centres of axis-aligned squares of side $2r$ having every point on their boundary. Allow any fixed set of eligible centres and optionally require that the centre precede every report in one public total order. These restrictions apply **after** forming the common centre set. An empty set of eligible centres even before requests needs no certificate.

If $F(P)$ is empty, the [unfiltered proof](campaign55_interactions.md#3-a-sharp-four-point-test-for-a-common-centre) gives an infeasible subset of size at most four. If it is nonempty, we prove something stronger. For **any** distinguished report, a subset including it of size at most four gives *the identical* $F(P)$. Choosing the earliest report therefore preserves all later filtering. This deals with a moving threshold, which a Helly bound for the underlying family alone would not ensure.

* A single occupied line needs its two extreme points and one interior point if present. Two different abscissae strictly less than $2r$ apart on a horizontal line force a horizontal side there. At separation $2r$ they could both use the vertical sides, an ambiguity removed by the interior point. Include the distinguished report.
* Suppose both spans are positive and one equals $2r$, say horizontally. Keep representatives of the two forced vertical sides. If there are no other abscissae, keep the vertical extrema as well. If the distinguished point is also needed, select it as one of the first representatives. Otherwise the points between the sides lie on one or both horizontal sides. Two levels there fix the square. Keep a representative of each level and both vertical sides. A single level requires just one representative and a point off the level to determine which horizontal side is used. In either construction the distinguished point can be chosen in its own role.
* Suppose both spans are positive and less than $2r$. Choose a feasible square. The points occupy parts of two adjacent sides, which give a horizontal and vertical supporting line of the bounding rectangle. Keep the two furthest tips on the two arms. If the joining corner is occupied, it and the tips force these two sides uniquely. Include the distinguished point too. Otherwise keep one additional point on each arm having at least two points, using the distinguished point if it is on that arm and was not already a tip. Two points on the same arm force its side, and the original bounding rectangle is preserved. All other points on that arm are then automatic. This covers the two-tip case too.

The result is sharp under a board restriction alone by placing all witnesses sufficiently far inside the board. The order can sometimes **reduce** the bound.

### Exact ordered bound on the one-based spiral

Use [the original labels](liv_pilot/shells.py#L13) and require a strictly earlier centre. At every jump $r\ge2$ put $t=r^2+r+1$. The requests
$$
                  t,\quad t+r,\quad t+2r+3,\quad t+3r+3
$$
give a minimal failure. At $r=2q$ their rectangle has horizontal coordinates $-q,q$ and vertical coordinates $-q,q+1$. At $r=2q-1$ these are $1-q,q$ and $-q,q$. Both spans are positive and less than $2r$, so the four corners fail. Each triple uses two adjacent sides. The possible centres over the four omissions have horizontal coordinates $\pm q$ and vertical coordinates $q,1-q$ in the even case, and horizontal coordinates $1-q,q$ and vertical coordinates $\pm(q-1)$ in the odd case. Substitution in the spiral order puts all four before $t$. All four lie on any complete board containing the reports. This also follows directly by following the eastern, northern, western and southern sides in order, since $t$ is the southwest corner in the even case and northeast in the odd case.

At jump one the answer is **three**, witnessed by 4,5,14. Fix the earliest request $p$. All allowed centres are earlier neighbors at distance one. The other reports must be within distance two of $p$ or fail already as a pair with $p$. The only possible four-point obstruction thus requires three later reports with pairwise intersecting lists relative to $p$ and empty common intersection. The checker excludes this on every local type. The type consists of earlier offsets on the unit shell and later offsets through distance two. The first 121 labels realize 28 types. To see the list is exhaustive, on a side of ring $R>5$ keep the side and clip each distance to its neighboring corner for purposes of comparison with the offsets of size at most two. A transverse coordinate within two of an endpoint can be placed at the same distance from that endpoint on ring five. Otherwise put it at the middle. For every tested offset, the comparison of ring numbers depends only on whether each coordinate is below, at or above absolute value $R$. On the same ring, the side order, the increasing or decreasing direction along it and ownership of corners are preserved as well. Thus the same type occurs on ring five. Further clipping by an arbitrary set of centres could only shrink the lists here. For this last three-point assertion we use complete spiral boards, so the earlier neighbors remain available.

On the first 25 labels the minimal failures of sizes one through four at jump two number $(0,0,648,1173)$ unfiltered, $(0,4,716,425)$ clipped, and $(4,22,142,6)$ ordered. The clipped pair 3,13 and ordered quadruple 7,9,14,16 are tests in opposite directions. Clipping creates failures and also makes some larger obstructions nonminimal.

## Return the geometric tests to the polynomial question

Use the [four rays](campaign55_rays.md) at labels 86,96,106,116 and the inserted northwest corner 101. Their **unique common centre** is label 1 at radius five, even under the earlier-centre rule. On these five sites require a common integer polynomial in the label realizing $x^2y$ modulo 625. Values in increasing label order are $0,0,125,0,0$. All pair differences are five times a unit at five. Each four-set admits integral Newton coefficients modulo 625 since its denominators involve at most three such differences. The fourth divided difference on all five sites has a term of valuation $-1$ and the remaining terms vanish. Changing any representative by 625 changes this divided difference by an element integral at five. For an integer polynomial divided differences at integer sites are integral, by division by monic linear factors. Thus no such polynomial exists. The archive verifies the four-set solutions on their actual labels, and repeats the four-ray $x^2$ control modulo 125.

For the single-anchor inclusion–exclusion test, all five individual requests have solutions. All joint requests do too except the full set. Hence the signed error polynomial in the [assessment convention](campaign55_interactions.md#a-signed-error-hidden-by-adding-a-fourth-query) is the negative product of all five markers. The common-centre polynomial is zero on the same labelled request family. Conversely the four sites of the ordered rectangle support the zero polynomial but have no common centre. This separates two failure mechanisms inside the same search over markings.

## What does it cost to know the chart?

On the [east-to-north edits](campaign55_interactions.md#2-a-chart-boundary-creates-interactions-of-arbitrary-order), with $d\ge3$ binary commands, the physical label is the east quadratic plus
$$
 (8X+2)\prod_i b_i,\qquad X=d-1+\sum_i p_i.
$$
Only the full set enters the north chart. A supplied switch is one bit and is necessary if the **chart identity** alone is to be transmitted to an observer without the edits. With the switch public, the remaining label formula is quadratic. When the edits are public no transmission is needed, but a computed switch has a price.

Use ordered integer polynomial auxiliary equations and one final readout, all of total degree at most two. Computing the Boolean switch as that readout requires **exactly $d-2$ auxiliaries**. Reduce modulo two and use Boolean idempotence for every variable. Eliminate the auxiliaries in reverse order. A monomial contains the variable being removed at most once, so each substitution increases multilinear degree by at most one. The product has degree $d$ on the Boolean cube, by its nonzero full mixed difference. Successive products attain the bound. Making the switch an actual stored coordinate adds its own slot.

Paying only for the final **label** can be cheaper. At $d\ge4$ take $T=b_1b_2+b_3b_4$. The product of these four indicators times two is $T^2-T$. Absorb the two into the coefficient, then continue multiplying by the remaining bits. This uses $d-3$ auxiliaries, all nonnegative. At three, four and five edits the respective minima are 1, 1, 2 by the ordinary degree bound $2^{m+1}$ with $m$ auxiliaries. At six edits when $3\mid(8X+2)$, take $T$ as the sum of three disjoint pair products. Compute $T(T-1)$ and use $T-2$ in the final readout, giving six times the full product with two auxiliaries, again optimal. For example $p_i=i$ gives $X=20$. General label minima are open. The checker tests both the small and injective edit families through twelve commands, with and without a supplied switch.

### Intrinsic failure and a change of amplitudes

On the [Jones cube](campaign54_jones.md#a-mask-obstruction-on-a-different-triple), the unwanted signed reading has the form
$$
 q(v)((2-hw/5)^2-4)=hvw\,U(h,v,w),\qquad U(0)=-16/5.
$$
The panel rechecks all fourteen readings and the prepaid correction on the other cube. Every smooth change of amplitudes preserving the three coordinate faces, allowing permutation, preserves a nonzero third interaction. Indeed each new defining coordinate is a nonvanishing multiple of its corresponding parameter by integration of its first derivative normal to the face and invertibility at zero. Thus the new coefficient is the old one times three nonzero scalings. For $h=x(1+y),v=\sqrt{1+y}-1,w=z(1+x)$ it is $-8/5$. Even under arbitrary invertible smooth reparametrization the leading homogeneous cubic remains nonzero, although an individual mixed coefficient can vanish when axes are mixed. A public branch bit constant on the chart cannot remove this obstruction.

The mask itself is the full product of the three active indicators, just as on the spiral seam. The mask alone therefore cannot diagnose the origin of the effect. Compare the signed leading term after fixing a smooth branch and test all proper subsets on the original physical domain. For a state-dependent correction that can be installed after a local read, see the [contingent patch experiment](campaign55_contingent.md).
