# A common Whittaker reading on 24 lines

[Comparison](langlands.md) · [Curve and conditional dimensions](unramified.md) · [Spherical order](fibres.md) · [Reconstruction](whittaker.py) · [Record](../../../artifacts/campaign57_pilot/gln_whittaker.json)

There are two ways to ask about these 24 parameters. One marked tuple must have **four** legs to separate all of them. If we have the spherical data as well, a single **three**-leg measurement suffices. Its minimum total degree is five. The proof of this statement and the arithmetic of the evaluation tables do not depend on automorphic occurrence. The interpretation as scalar readings of unknown cusp forms below is conditional.

## 1. Removing the unknown scalar

Use the split constant $\mathrm{Spin}_8$, the genus-five curve $Y$ over $\mathbf F_{17}$ and the 24 finite parameters of [the unramified calculation](unramified.md). Use one pinning, one comparison of coefficient fields, one nontrivial additive character of $\mathbf F_{17}$ and one Haar probability on the unipotent quotient. Here one can use the stronger [Liu v2, Theorem 6.4](https://jihaoliu.org/pdf/2612.0205.pdf#page=56) with $n=4$, $E=F\times F$ and $U=Y$. The component character is trivial and each centralizer in the adjoint dual has order four. The statement supplies a vector in an irreducible cusp representation, fixed by the full hyperspecial level, with **both** the indicated generalized excursion character and a nonzero Whittaker integral. The word “generalized” matters in [§2.1(8)](https://jihaoliu.org/pdf/2612.0205.pdf#page=10). Extracting a common eigenvector from a generalized space can lose a prescribed nonzero functional. The mere occurrence in [Theorem 25.6](https://jihaoliu.org/pdf/2612.0205.pdf#page=390) does not give the needed normalization.

Assume that input and the [GLR upper bound with these parameters](unramified.md#4-from-parameters-to-dimensions). Each of the 24 generalized Vincent Lafforgue spaces at that level has dimension one. In particular there is a unique vector $f_i$ on each line with $W_\psi(f_i)=1$. This uses the upper bound on the **whole** common spherical space. No identification of excursion constructions is needed.

For [Liu's precise integral, Set-up 4.2](https://jihaoliu.org/pdf/2612.0205.pdf#page=30), take $\omega=dT/y$. At $0,\infty$ the orders of $dT$ are $1,-3$ and those of $y$ are $1,-3$ respectively. At each of the four simple roots of $(T^2-3)(T^2-7T+3)$ they are $3,1$. Elsewhere both are units. Thus $\operatorname{div}\omega$ is twice the sum of those four geometric points on $Y$, forming two closed points of degree two. Put $m_v=\operatorname{ord}_v(\omega)/2$ and $d_v=(2\varrho^\vee)(\pi_v^{-m_v})$. The reading integrates $f(xd)$ against the inverse character obtained by summing residues of the simple-root coordinates times $\omega$ and tracing to the prime field.

This normalization is invariant under the entire pinned diagram group and the order-eight curve symmetry $\iota$ of [§2](unramified.md#2-symmetry-and-cost-of-retaining-it). Diagram permutations preserve the sum and $2\varrho^\vee$. The pullback of $\omega$ by $\iota$ is $-3\omega/6=8\omega$, so all changes to $d$ are right integral units. In type $D_4$, $\varrho^\vee=(3,2,1,0)$ lies in the even-sum coroot lattice and has pairing one with every simple root. Conjugation by the constant $\varrho^\vee(8)$ therefore multiplies all four simple-root coordinates by eight. It preserves the quotient measure. Its left factor is rational and its right factor commutes with $d$ and is integral everywhere. The inverse substitution handles the inverse pullback convention. This proves invariance on the fixed vectors.

Consequently [transport on the indices](fibres.md#3-inversion-exchanges-the-hidden-pair) gives literal permutations of this basis, with no unspecified scalars. On the sum $\iota^2$ acts trivially. The resulting $S_3\times C_2$ action has two orbits of size six and one regular orbit of size twelve. On each size-six orbit the diagram action is regular and the other generator acts by right multiplication by a reflection in suitable coordinates. In each size-four spherical fibre the stabilizing diagram reflection and the curve involution act regularly together. On each fibre $W_\psi$ sums the coefficients, killing exactly its augmentation subspace. This conclusion about normalization depends on the stronger Whittaker input.

## 2. A shortest common tuple given spherical data

Write $k=0,1,2$ for the triality index. In each row order the labels by $1,E_1,J,E_1J$ with unreflected then reflected orientation for each. The corresponding spherical columns are $0,1,2,2$.

Use the points above $T=1,9$ in [the earlier table](unramified.md#3-exact-small-places-on-the-new-curve) and the cubic point
\[
           z^3=z+2,\qquad (T,y)=(6z^2,3z+10z^2).
\]
The polynomial has no root in $\mathbf F_{17}$. The curve equation holds and $T,T^2-3$ are both nonsquares in this cubic field by the norm test. We may choose based arithmetic Frobenii with images
\[
             r,\qquad \delta(1,0)r,\qquad\delta(0,1)\tau r^3 .
\]
Indeed the [odd-degree orbit test](descent.md#3-a-panel-of-minimum-size) works for $r^3$ too. The image of $1-(-1)^e\theta^3$ on $(\mathbf Z/4)^2$ is the even-sum subgroup, so just the two quadratic characters are required. The paths are part of the measurement. They are fixed across all parameters.

Take the last two ratios against the first entry on the right, with images $X,Y'$ of $\delta(1,0),\delta(0,1)\tau r^2$ respectively. Write $M$ for the bidegree $(2,2)$ mixed Pfaffian of [the integral convention](integral.md#1-why-arbitrary-markings-still-reduce-to-a-pair-of-torus-elements). Define
\[
 H(X,Y')=\operatorname{tr}(X)\operatorname{tr}(Y')\operatorname{tr}(XY')+2M(Y',XY').
\]
The three traces in the product are taken in compatible vector lifts. Each lift sign enters twice. Both terms give integral regular functions on the adjoint ratios by the same central descent. In row zero the ratios are toral. They have angles in units of $\pi/4$ given by $(2,0,2,2)$ and $(0,2,2,-2)$ with the column sign corrections from [the table](descent.md#2-frobenius-structures-and-the-three-systems). Reflection reverses the Pfaffian.

| $c$ | $1$ | $E_1$ | $J$ | $E_1J$ |
|---|---:|---:|---:|---:|
| trace product | 0 | 0 | 16 | −16 |
| $M$, unreflected | −16 | −16 | −16 | −16 |
| $H$, unreflected | −32 | −32 | −16 | −48 |
| $H$, reflected | 32 | 32 | 48 | 16 |

For the pinned triality $z_0$ write $c_j(X)=\operatorname{tr}(z_0^j X)^2$. The scalar
\[
     P=\sum_{j=0}^2(8-c_{-j}(X))
        \left(128j+H\big(z_0^{-j}X,z_0^{-j}Y'\big)\right)
       =4(128k+H_{\text{row zero}})
\]
uses the same selector as [the four-leg test](fibres.md#1-the-two-coordinates). It has eighteen distinct values and separates every fibre internally. A second reading, twice the squared trace at $T=3D$ with $D^2=3$, adds $128$ on column zero alone. The sum $P'$ has 24 distinct values. Adding just the squared trace leaves collisions.

For the lower bound allow every ordinary class reading. Two legs still see only a single ratio, hence fail within the fibres. For three positive degrees with sum at most four, three rational inputs leave the arithmetic choice invisible. The other pattern $(1,1,2)$ gives a geometric ratio and a degree-one ratio. The $d=1$ proof in [the conjugator table](descent.md#4-why-no-three-legs-suffice) always identifies either the two untwisted orientations or $J,E_1J$ with the same orientation. Both collisions occur **inside** a spherical fibre. In contrast the $d=2$ obstruction for our selected triple compares the first two columns, exactly where separate spherical data help.

A paid input is a **specified based Frobenius**. Fix the paths as part of the list. A new marking, power or composite is not available free, and these are fixed panels. If we pay separately per positive-degree input slot, including repeated slots, with arity at most three, a separating family for all 24 has minimum total degree **seven**. The cubic tuple and quadratic place attain it. Below seven, two triples must both be all rational. One triple of cost at most four fails even given all spherical data. A triple of cost five or six alone fails by the earlier single-tuple theorem, and a remaining ordinary rational reading is constant. Here a single-place class reading costs the degree of the place. If one charges only once for a shared marked input, the two triples from [the four-place panel](descent.md#3-a-panel-of-minimum-size), including its diagram selector on the $Z$ ratio, cost five. The four-leg lower bound applies to their union.

## 3. Recovering a linear combination

Return to the conditional normalized basis. For all spherical operators $A$ use the scalar readings $W_\psi(A P^j f)$ for $0\le j\le r$. Their rank is
\[
      3\left(2\min(r+1,2)+\min(r+1,4)\right).
\]
Spherical interpolation gives each of the nine fibre indicators over the coefficient field. On each fibre the readings form a Vandermonde system by the preceding table. The ranks are $9,18,21,24$. In particular the 15-dimensional ambiguity left by the spherical readings alone has a precise description as fibrewise zero sums. We can select 24 independent readings using the indicators and exactly the required powers on each fibre. Equivalently $W_\psi((P')^j f)$ for $0\le j<24$ works without indicators. No smaller collection of fixed linear scalar readings determines an arbitrary vector on this sum.

There is also a question over the integers. Use the specified basis of indicators as the target lattice of **tables**, and the [integral spherical order](fibres.md#2-a-sharp-spherical-lattice) with this particular $P$ as the source. It already contains $512k$, so adjoining $P$ is equivalent to adjoining $4H_{\text{row zero}}$ independent of $k$. The diagram part has Smith factors $1,4,4$. For each of the eight-column rows multiply the three arithmetic generators $1,32\mathbf1_{b=1},8\mathbf1_{b=2}$ by the powers of $4H$. Through degree three the nonzero Smith factors are
\[
              1,\ 8,\ 32,\ 128,\ 2048,\ 8192,\ 32768,\ 12582912.
\]
Degree four gives the same row lattice by inclusion and equal full index, hence all higher degrees do too. The least common integer multiplier for all point indicators in this specified ring is therefore $4\cdot12582912=3\cdot2^{24}$. The [second calculation](../../../test_composition57_gln_whittaker.py) keeps the shifts, uses the actual adjoint rows, constructs a Hermite basis in 24 coordinates and checks closure and the denominator of its inverse. This prices the chosen operators on integral value tables. It does not choose an integral structure on the cusp representation, or optimize over all joint functions.
