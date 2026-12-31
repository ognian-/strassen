# The first missing degree, and an exact test for every precision

[Physical task](campaign60_north.md) · [Earlier bounds and first lengths](campaign60_north_height.md) · [Capacity and finite differences](sixty/north_drop.py) · [Certificates](../artifacts/campaign60/north_drop.json) · [Closed digit rule](campaign60_north_digits.md)

Take the two maxima over finite physical strips beginning at radius five. For $D_E$ maximize the least fitting degree at one actual placement of a request that fits separately at every placement. For $D_J$ maximize the least degree fitting the whole union of placements, among requests admitting one polynomial. Keep integer coefficients modulo $5^p$. There is no bound on strip length. **The two maxima agree at every precision**, even though their first attaining lengths differ. Neither can fall more than one short of the universal degree ceiling.

| Precision $p$ | Universal ceiling | Both maxima | Witness determining the outcome |
|---:|---:|---:|---|
| 19 | 79 | 79 | One marker, both original unit charts stop at 78 |
| 21 | 89 | 89 | Both original charts, despite the first isolated-marker example giving 87 |
| 22 | 94 | 94 | Both charts |
| **23** | **99** | **98** | First global loss |
| 24 | 99 | 99 | The same ceiling, recovered on both charts |
| 29 and 30 | 124 | 123 | Both upper obstructions recur |
| 36 | 149 | 149 | The marker obstruction persists but a unit chart succeeds |
| 54 | 224 | 223 | A third size with a loss |
| 153 | 624 | 623 | A power of five in the support recursion |

The global drops occur infinitely often. Two separate mechanisms must coincide. One is a restriction on how many independent positions can fit above each residue. The other is a cancellation in the highest finite difference of **both** local unit functions.

## The exact rule

Define
$$
 s(n)=n-1+v_5((n-1)!),\qquad c(B)=\max\{n\ge1:s(n)\le B\},\qquad
 K=c(p-1),\quad q=\lfloor(p-1)/3\rfloor.
$$
The first factorial divisible by $5^p$ has index $5K$, so the universal ceiling is $d=5K-1$. Define $M(1,B)=0$. For $n>1$ and $B\ge s(n)$ put
$$
 B'=B-n+1,\qquad m=\max(1,n-4c(B')),\qquad
 M(n,B)=n-1+M(m,B').
$$

For $a=1,3$ define a function $F_a$ on the integers. Of the branches
$$
 x=1+4r^2,\qquad x=1+4r^2+8r
$$
use the one admitting $r\equiv a\pmod5$, if any. The two residues are distinct. Return $r^3$ modulo $5^p$ after lifting $r$ in that class to precision $p$. Return zero outside both branches. The derivatives are units, giving unique lifts and [integer polynomial representatives](campaign60_north_height.md#two-unit-charts-and-where-they-fail). Form
$$
 T_a=\sum_{j=0}^d(-1)^{d-j}\binom dj F_a(j)\pmod{5^p}.
$$

**Theorem.** Through $p=22$ the common maximum is $d$. For $p\ge23$ it is
$$
 \boxed{D_E(p)=D_J(p)=d-[M(K,p-1)>3q\ \text{and}\ T_1=T_3=0].}
$$

The [verifier](sixty/north_drop.py) exposes the rule as `decision(p)`. For $p=24$ it also checks the direct chart control. The finite computations supporting the initial range use [the two earlier constructions](campaign60_north_height.md) through 16, followed by both actual unit charts at every precision from 17 through 24 and the isolated marker at 19. These are explicit finite witnesses. The rest of the proof gives the uniform rule.

## Why the tree counts denominators

For a finite set of distinct arguments in one residue put $D_i=\prod_{j\ne i}(x_i-x_j)$. Under the cap $v_5(D_i)\le B$ for **every** point, the maximum size is $c(B)$.

At size $n$ each product pays at least $n-1$ for the shared first digit. Above it the five possible next digits have independent budgets $B-n+1$ for their own products after removing that first digit. Thus the least possible largest valuation is $s(n)$. Explicitly a largest child has size at least $\lceil n/5\rceil$, and
$$
 s(n)=n-1+s(\lceil n/5\rceil)
$$
by summing the valuations in the factorial. Induction gives the lower bound. If a single child retains all $n>1$ points, strip their additional common digits up to the first split, only increasing the charge. The consecutive list $x_i=1+5i$, $0\le i<n$, attains the bound by the binomial coefficient identity for $i!(n-1-i)!$.

Make one point distinguished. The smallest possible valuation **there** under the same cap is exactly $M(n,B)$. Its child must contain at least $m$ points because each other child holds at most $c(B')$. Reducing its size cannot raise its minimum cost, by deleting points. Put exactly $m$ in that child and distribute the rest in the others, each meeting its cap by the consecutive construction. The recursion follows and terminates. Translation within the given residue allows the distinguished point to be placed at 1.

### Why these products control every possible request

If the ceiling $5K-1$ is attained, then for **each** residue no monic polynomial of degree $K-1$ can vanish modulo $5^p$ on its requested arguments there. Otherwise multiply that polynomial by monic vanishing polynomials of degree $K$ on the other four residues. Such polynomials always exist, for example $\prod_{j=0}^{K-1}(x-a-5j)$ on residue $a$ because $K+v_5(K!)\ge p$. The product gives a monic polynomial of degree $5K-1$ vanishing on the request, so division lowers the needed degree.

It follows that each residue admits a subset of $K$ points with all $v_5(D_i)\le p-1$, **starting with any prescribed point**. Choose that point and proceed by the least-valuation Newton rule of [the short strip](campaign60_north_strip.md#what-the-enumerator-certifies). No pivot through the $K$th can vanish modulo $5^p$ since the product of previous factors would then be a monic vanisher of degree below $K$. Nor can any product of differences to the other $K-1$ chosen points vanish. Otherwise removing that point would give a monic vanisher of degree $K-1$ on this ordered subset. Expand it in the chosen monic Newton basis. Vanishing at each point forces the corresponding coefficient times its pivot to vanish, since each earlier term that vanished at its own pivot still vanishes at all later points. This is impossible for the leading coefficient one. This argument also handles redundant requests by retaining distinct arguments.

## When one marker suffices

For $K\ge20$ write $C=p-K\le v_5(K!)\le(K-1)/4$. Then $q\ge C+3$. For $L=K$ or $L=K-1$, if $M(L,p-1)\le3q$, both tasks have witnesses of degree at least $4K+L-1$.

Use the minimizing list in residue 1 with distinguished point 1. Increase its product valuation to exactly $3q$ if necessary. Pick a neighbor of largest distance valuation from 1, and multiply its displacement from 1 by the needed power of five. If a positive shift was needed, its new product has the same valuation as the marker's because the moved point is strictly closer than all other neighbors in the five-adic metric. None of the other points' product valuations increase. All stay below $p$. Use $K$ consecutive representatives at spacing five in each other residue.

Apply [the physical zero lifts](campaign60_north_height.md#realizing-the-positions-on-the-physical-strip) to these representatives. Every pair distance valuation in a list of length $l$ is at most $p-1-(l-2)$, hence at most $C+2<q$. Lifting the zero sites modulo $5^q$ preserves the valuations and allows distinct ring addresses. Use the actual marker of radius $5^q$. At the marker the largest distance valuation to a zero is at most $3q-(L-2)$. Consequently moving the marker changes the product of zero factors by a relative multiple of at least
$$
 5^{q-(3q-L+2)}\quad\text{with}\quad L-2q-2\ge p-3q.
$$
The same unit multiple fits both placements. No other variant creates another zero in residue 1. The residue projectors fit the rest with zero. The exact Lagrange lower test now has one unit term, from the marker, and all error terms vanish modulo five. This proves the claimed degree lower bound on both lists.

**At most one degree can be lost.** In fact $M(K-1,p-1)\le3q$ always for $K\ge20$. Put $L=K-1$. In the first split the child cap is at least $\lfloor L/5\rfloor+1$ since $p-L\ge v_5(L!)$. The distinguished child can therefore be strictly smaller than $\lceil L/5\rceil$ by the explicit formula for $m$ and $L\ge19$. Thus $M(L,p-1)\le s(L)-1\le p-3\le3q$.

## When one marker is necessary

Assume the ceiling is attained. It suffices to treat $K\ge21$ and $(K,p)=(20,23)$ since the remaining case $p=24$ attains the ceiling by direct witnesses. At any residue a subset of $K$ as above has at most $c(C)\le\lfloor K/5\rfloor+1$ points in one next digit. Here $4c(C)<K$ because for $K\ge21$ one has $4(\lfloor K/5\rfloor+1)<K$, and at $(20,23)$ the cap is four. Thus **every residue must be represented in all five of its classes modulo 25**.

Suppose residue 1 contains a nonzero marker at a multiple of five. Unit markers there are excluded by eligibility. No marker of valuation-one radius can occur, by the [five-class cubic argument](campaign60_north_height.md#the-nonunit-exception). That argument uses only precision four once all five reduced classes are required. It is local to residue 1 even if unit markers occur in other residues. It works unchanged at higher precisions since all other nonunit marker values vanish modulo 625. For the physical experiment, eligibility at other cuts is essential in this step.

Start the chosen subset of $K$ in this residue with a marker whose ordinate is nonzero modulo $5^p$. Let $r$ count the nonzero ordinates in the subset and $b$ be the smallest radius valuation among them. All $r$ lie in reduced class zero since $b\ge2$. Hence $r\le c(C)$. Two bounds hold.
$$
 3b\ge K-r,\qquad (r-1)(b-1)\le C .
$$
For the first, divide a fitting polynomial by the product of the $K-r$ zero factors and evaluate at a marker of valuation $b$. The product term is divisible by $5^{K-r}$. Interpolate the remainder on the zero points. The errors in those ordinates are divisible by $5^p$, their Lagrange denominators have valuation at most $p-1$, and the numerator at the marker has at least $K-r-1$ factors divisible by five. The same divisibility follows for the remainder. For the second, each other marker has distance valuation at least $b$ from the chosen one. The total budget beyond the common $K-1$ is $C$.

If $r\ge2$, these would give
$$
 C\ge (r-1)(K-r-3)/3\ge (K-5)/3 > (K-1)/4,
$$
a contradiction. The middle inequality uses $2\le r\le\lfloor K/5\rfloor+1$. Thus the subset has exactly one nonzero marker.

The divided difference on the subset is integral since the input is an integer polynomial. This follows by reducing modulo the monic product of all its linear factors and taking the leading coefficient. The error terms have positive valuation. Therefore the marker term itself must be integral and $M(K,p-1)\le v_5(D_{\rm marker})\le3b\le3q$. This proves necessity whenever any nonunit marker contributes a nonzero ordinate.

## Why just two finite differences remain

Suppose now that all nonunit markers contribute zero. A unit marker of radius type $a=r\bmod5$ uses the following two residues across its placements.

| $a$ | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Residues | 0 and 3 | 2 and 3 | 2 and 1 | 0 and 2 |

By [physical co-occurrence](campaign60_north_long.md#which-cuts-can-be-erased) the selected types must have disjoint pairs, and zero sites must avoid every selected pair under both of their placements. This holds even when testing only one actual placement of an eligible request.

* Type four is impossible since all its shifted markers equal 22 modulo 25, missing four required classes of residue 2.
* Type two is impossible since the allowed zeros in residue 0 then occupy only 10 and 15 modulo 25.
* Types one and three together leave no zero site in residue 4.

The last two facts follow by checking the four zero sites at radius residues 0 through 24 and both placements, recorded by [the incidence test](sixty/north_drop.py). Thus the remaining data are a restriction of $F_1$ alone or $F_3$ alone, or all zero.

For either $F_a$ reduce an integral representing polynomial modulo the monic falling factorial of degree $5K$. The top coefficient of the degree-$d$ remainder times $d!$ is $T_a$ modulo $5^p$. If $T_a=0$, remove the top term in the **falling factorial basis**, since $(x)_d$ is divisible by $d!$ at every integer. This gives a global representative of degree below $d$.

If $T_a\ne0$, realize all positions $0,1,\ldots,d$ modulo $5^p$ by distinct physical ring addresses. In each residue take the corresponding site, radius type and cut from [chart 1 or 3](campaign60_north_height.md#two-unit-charts-and-where-they-fail). Each position map has unit derivative in its radius on that chart. Successive lifts therefore work and adding multiples of $5^p$ separates the rings. All variant values agree with $F_a$, so the request fits jointly. The prescribed finite difference on the physical list is nonzero modulo $5^p$, forcing degree $d$ in both tasks. This proves the theorem.

## Why the ceiling fails infinitely often

Take $K=5^a$ with $a\ge2$ and $p=s(K)+1$. Then
$$
 s(K)=\sum_{j=1}^a(5^j-1)\equiv\lceil a/2\rceil\pmod3 .
$$
The tree at minimal total cap forces all five children to have size $K/5$ and the same minimal-cap problem repeats. Hence $M(K,p-1)=s(K)$. Whenever $\lceil a/2\rceil$ is nonzero modulo three this exceeds $3q$.

Both chart differences vanish at this precision. Since $v_5(d!)=p-1$, it suffices to show the degree-$d$ remainder coefficient vanishes modulo five. The monic divisor reduces to $(x^5-x)^K$. In the local variable $t=x-b$ for a residue $b$, division of that divisor by $t^K$ gives $(t^4-1)^K\equiv-1\pmod{t^K}$ over $\mathbb F_5$. Thus the top coefficient of the remainder is minus the sum of the coefficients at $t^{K-1}$ of the local Taylor series. Indeed summing the negative of each truncated series times the divisor divided by $(x-b)^K$ gives exactly the desired local remainders. These series can be used because the integral inverse series may be truncated at order $p\ge K$, and the residue projectors reduce to constants through this order modulo five.

On the first branch the local cube is a constant multiple of $(1+u t)^{3/2}$ for a unit $u$. On the second it is a linear combination of a constant, a linear term and powers $1/2,3/2$, by writing the inverse in terms of $r+1$. The shifts in the constants are taken at the chosen residue using the unique lifted root. Modulo five write $z=u t$. The formal square roots have constant term one and
$$
 (1+z)^{1/2}=(1+z)^3(1+z^5)^{-1/2},\quad
 (1+z)^{3/2}=(1+z)^4(1+z^5)^{-1/2}.
$$
The first has no coefficient at an exponent ending in digit four in base five. The second can have such a coefficient only from the fourth power term, leaving exponent $5^{a-1}-1$ in the inverse square root. But
$$
 (1+z)^{-1/2}=(1+z)^2(1+z^5)^{-1/2}
$$
also has no coefficient ending in digit four. Therefore both Taylor coefficients vanish. For the stated infinite subsequence the exact degree is $5K-2$. The archive checks both finite differences directly for $a=2,3$, corresponding to precisions 29 and 153.

## What returns to the other lines

The lower proof translates a limit on polynomial degree into a capacity on the five-way digit tree. The reverse construction picks the place of one nonzero physical reading by that tree, then certifies the required degree by the full valuation of its Lagrange denominator. At a forced balanced tree, two terminal base-five digits in a Taylor exponent can erase the top term on both charts. This returns the digit observations to real placement and interpolation. The separately priced [advice problem](campaign60_north_long.md) gives another way of quantifying the same motion of a deep argument.

The [digital classification](campaign60_north_digits.md) simplifies this test to eleven possible prefixes and a trailing-zero count. It proves a logarithmic law for the number of exceptions. In reverse test the minimum number of **early** messages when every eligible request must be served at its own best degree, checking the all-cut answer against the optimal physical degree before assuming that one degree bound covers both.

Reproduce with `python -B -m composition.sixty.north_drop --out north_drop.json`. The finite verifier includes direct short-grid checks of distinguished valuations, two independent unit-chart calculations at precisions 17 through 24, and the complete degree test from 23 through 55 and at 153. The all-precision conclusion is mathematical. The [main chapter](campaign60_north.md#research-omissions-and-constraints) records limits.
