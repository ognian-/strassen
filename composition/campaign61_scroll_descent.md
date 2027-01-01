# The smallest field for a given class

[Results](campaign61_scroll.md) · [Absolute periods](campaign61_scroll_period.md) · [Integral lattice](campaign61_scroll_lattice.md) · [Surface fields](campaign61_scroll_descent_geometry.md) · [Checks](sixtyone/scroll_descent.py) · [Data](../artifacts/campaign61/scroll_descent.json)

**The normalized de Rham field is attainable.** For any nonzero rational class in this twenty-character summand its smallest field of definition as a class of a rational algebraic cycle has degree $12,24,60$ or $120$ over $\mathbb Q$. For an integral class its smallest field as a class of an integral algebraic cycle is the same. These are signed sums of cycles. The minimum normalized self-intersections for integral classes at the four **exact** field degrees are respectively $20,70,4,4$.

Work in the fixed embedding into $\mathbb C$. The field of a class means the field generated over $\mathbb Q$ by its $(2\pi i)^2$-scaled coefficients in the raw monomial residue basis of $X$. Since the forms are algebraic de Rham classes over $\mathbb Q$, this field is contained in every number field over which a cycle representing the class is defined. The Tate factor and compatibility with field automorphisms are essential here. See [Charles and Schnell, pp.5–7](https://www.math.ens.psl.eu/~charles/AH.pdf#page=5) and [the conjugation identity on p.10](https://www.math.ens.psl.eu/~charles/AH.pdf#page=10). In particular an automorphism fixes the cycle's de Rham class whenever it fixes the defining coefficients of the cycle. The same necessity applies to the exceptional projection of any cycle, since the monomial expansion splits off these twenty terms over $\mathbb Q$ on the de Rham side. The rational Betti projector onto their sum is the [group average](campaign61_scroll_graph.md).

## The order-120 action

Use the notation of the [period calculation](campaign61_scroll_period.md), with $b=b_0>0$, $E=\mathbb Q(\xi)$, $L=E(b)$, $\eta=-\xi^{22}$,
\[
 r_1=6+\sqrt{33},\quad r_2=6-\sqrt{33},\quad b^6=9r_2^3/\sqrt{33},\quad
 \alpha=(2\eta-1)/r_2=\sqrt{-3}/r_2 .
\]
Thus $\alpha^2=-r_1/r_2$. Let $U=(\mathbb Z/33)^\times$ and $\chi(s)=1$ if $\sigma_s:\xi\mapsto\xi^s$ fixes $\sqrt{33}$ and $-1$ otherwise. It is the product of the quadratic characters mod three and eleven. Write $e(s)=(1-\chi(s))/2$. Every lift of $\sigma_s$ sends
\[
 b\longmapsto\eta^k\alpha^{e(s)} b,\qquad 0\le k<6.
\]
Indeed the sixth powers match and $[L:E]=6$. Thus $L$ is normal of degree 120. Denote the lift by $(s,k)$ without assuming these coordinates add under composition.

On the Betti parameter $u\in E$ the action on the scaled de Rham coefficients is
\[
  (s,k)\cdot u=\eta^k(-1/\alpha)^{e(s)}\sigma_s(u).
\]
To check it, the coefficient at $t$ in [formula (3)](campaign61_orbit_arithmetic.md) is $-2\cdot33^5$ times $\sigma_t(u)r_i^{p(t)}d_i$ with $i=t\bmod3$, $p(t)$ the indicator of a square modulo eleven, $d_1=-b/3$, $d_2=1/b$. When $\chi(s)=1$ the multiplier on the last two factors is $\sigma_t(\eta^k)$. When $\chi(s)=-1$ the extra multiplier is
\[
 \alpha^{[i=1]-[i=2]}(r_{3-i}/r_i)^{p(t)}
    =\sigma_t(-1/\alpha).
\]
For $i=1$ the two possibilities are $\alpha,-1/\alpha$ in order $p=0,1$. For $i=2$ they are $1/\alpha,-\alpha$. The [check](sixtyone/scroll_descent.py) evaluates every lift against every coefficient. Confusing the action on $u$ with plain coefficient conjugation would erase the order-six generator. Its cube negates $u$.

Let $H$ stabilize a nonzero parameter $u$. Its projection to $U$ is injective since only the identity over $E$ fixes $u$. The involution $10\bmod33$ fixes $\eta$ and reverses $\sqrt{33}$. A lift squares on $b$ by the scalar $-\eta^{2k}$, never 1, so it cannot belong to $H$. Since $U\simeq C_2\times C_{10}$, any subgroup with order divisible by four includes this involution. Hence $|H|$ divides ten, proving the degree restriction. In particular every number field supporting a cycle with nonzero exceptional projection has degree divisible by twelve.

For $u=1$ the stabilizer consists of $(s,0)$ with $\chi(s)=1$. Its fixed field is $\mathbb Q(b)$ since $b^6\sqrt{33}=7290-1269\sqrt{33}$ recovers $\sqrt{33}$, and $b$ has degree six over $E$. This achieves the smallest degree.

## Descent without dividing the cycle

All the [integral and rational recipes](campaign61_scroll_lattice.md) are defined over $L$. Let $B$ be the image of $H$ in $U$. Choose one representative $j$ per coset of $B$ in $U$ and set $a=\sum_j\xi^j$. Then
\[
 \sum_{s\in B}\sigma_s(a)=\sum_{s\in U}\xi^s=1 .
\]
This follows by subtracting the multiples of three and eleven from the full sum and restoring their intersection. Since $a\in R=\mathbb Z[\xi]$, multiplication by $a$ preserves $\Delta^{-1}R$, our [integral lattice](campaign61_scroll_lattice.md).

Produce a cycle for $au$ over $L$ and push forward along $X_L\to X_{L^H}$. After base extension its class is $\sum_{h\in H}h\cdot(au)=u$ by the semilinear formula and the trace-one identity. This uses the genuine field pushforward, including its multiplicities on components with nontrivial stabilizer. Integer coefficients suffice if $u$ is integral. Thus the fixed field, necessarily contained in any defining field, actually suffices. For $u=1$ the multiplier $a=\xi+\xi^{10}$ works, so just add the first and tenth shifts of the [displayed integral program](campaign61_scroll_lattice.md) before descent.

A different loss occurs when one identifies all conjugate labels. For the relative generator $D=(1,1)$, the coinvariants of the integral lattice by $D,D^2,D^3$ respectively are zero, $(\mathbb Z/3)^{10}$ and $(\mathbb Z/2)^{20}$. Indeed $\eta-1$ is a unit, $\eta^2-1$ has norm three in $\mathbb Q(\eta)$ and $R$ is free of rank ten over $\mathbb Z[\eta]$, while $\eta^3-1=-2$. In contrast, the fixed subgroup is zero for each. Forgetting the distinction between invariants and coinvariants would give a false descent at two or three.

## Price in intersection norm

For the intersection divided by $\delta=33^4$, the [complementary pairing](campaign61_scroll_period.md) and the two rows of the normalized coefficient formula give
\[
 Q(u)=\mathrm{Tr}_{E/\mathbb Q}(11 r_1 u\bar u).
\]
Indeed the common scalar in a complementary product after pairing and normalization is $33/3=11$. For $t$ and $-t$ the two indicators $p$ are complementary, leaving $r_1$ when $\chi(t)=1$ and $r_2$ otherwise. This also reproduces the previously computed Gram scalar of each marked surface.

A stabilizer of order divisible by five contains the unique lift of order five above the subgroup generated by 16, since that subgroup fixes $\eta$ and $\sqrt{33}$. Thus $u$ belongs to the field
$J=\mathbb Q(\sqrt{-3},\sqrt{-11})$. The invariant part of $R$ is
$\mathbb Z[\eta,B_0]$ for $B_0=(1+\sqrt{-11})/2$. Indeed the basis $T,\ldots,T^{10}$ over $\mathbb Z[\eta]$, $T=\xi^3$, splits into the square and nonsquare orbits under multiplication by 16 mod 11, and their two sums are $B_0-1,-B_0$. Relative trace onto this invariant ring is surjective by the same trace-one argument. Hence $\Delta^{-1}R\cap J$ is exactly its trace dual inside $J$. Taking the product of the two quadratic trace pairings gives
\[
 \Delta^{-1}R\cap J
     =\frac{1}{\sqrt{33}}\mathbb Z\{1,\eta,B_0,\eta B_0\}.
\]
The two quadratic derivatives are $\sqrt{-3}$ and $\sqrt{-11}$, whose product is $-\sqrt{33}$. In the order of this basis the Gram matrix is
\[
 M=\begin{pmatrix}
 40&20&20&-45\\20&40&65&20\\20&65&120&60\\-45&20&60&120
 \end{pmatrix}.
\]
In particular norms here are multiples of ten. For $n^{\mathsf T} M n\le80$, Cauchy–Schwarz bounds $|n_j|$ by $\lfloor\sqrt{80(M^{-1})_{jj}}\rfloor$, giving $(5,5,3,3)$. The [bounded calculation](../artifacts/campaign61/scroll_descent.json) labels each nonzero survivor by its full stabilizer.

| Exact degree | 20 | 30 | 40 | 50 | 60 | 70 | 80 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 12 |12|12|12|12|24|0|12|
| 24 |0|0|0|0|0|24|24|

Columns are $Q$. Witnesses for the two minima in this basis are $(-2,0,1,-1)$ and $(-5,1,2,-3)$ respectively. No norm ten occurs. Restricting to $\mathbb Q(\sqrt{33})$ alone would miss the first minimum. On its trace-dual lattice $u=(m+n(1+\sqrt{33})/2)/\sqrt{33}$ the norm is $10(4m^2+26mn+45n^2)$ with minimum 30 by completing the square.

## The shortest vectors take larger fields

Use the [independent norm-four enumeration](campaign61_orbit_lattice.md) and its [orbit representatives](../artifacts/campaign61/orbit_lattice.json). There is no smaller nonzero norm. Order-five stabilization is impossible by the matrix above. Thus only the lifts above base involutions 23 and 32 can reduce the field degree. For every representative the [descent test](sixtyone/scroll_descent.py) reconstructs $u$ from the 33 integrals, checks its norm, and tests
\[
  \frac{(s,0)\cdot u}{u}\,\xi^{(s-1)j}\in\mu_6
\]
for each shift $j$ and both $s=23,32$. This is equivalent to stabilization by some lift. The remaining operations in each 330-member orbit are sign and the five powers of $\sigma_{16}$. Neither changes the test, since $\sigma_{16}$ fixes $\eta,\alpha$ and permutes the 33 shift labels. Each successful shift therefore counts ten vectors.

| Defect in the cyclic stock | Degree 60 via 23 | Degree 60 via 32 | Degree 120 |
|---|---:|---:|---:|
| None |0|360|3600|
| Five factors 3 |660|0|0|
| Factor 67 |0|0|3960|
| Factor 199 |0|0|1320|
| Factor 331 |0|0|1320|
| Factor 463 |0|0|1320|

This proves the remaining two minima and counts **1020** shortest vectors defined over some field of degree sixty. A single cyclic generator can attain that price, but none of our uncombined marked scroll classes is such a generator. See the [actual geometry of the six stabilizers](campaign61_scroll_descent_geometry.md). We have not assigned an individual smooth scroll to every shortest vector.
