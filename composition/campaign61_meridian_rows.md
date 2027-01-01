# Between one marked vector and its twenty translates

[Meridians](campaign61_meridian.md) · [Scope](lxi_hodge/scope.md#52-a-common-divisor-and-what-changes-when-one-symmetry-is-hidden) · [Forecast](sixtyone/meridian.md) · [Replay](sixtyone/meridian_rows.py) · [Ledger](../artifacts/campaign61/meridian_rows.json) · [Tests](../test_composition61_meridian.py)

In the degree-33 example [higher orders](campaign61_meridian_higher.md) exclude every section through degree 33 as soon as the first-order conditions have reduced to termwise ones. This happens at every intermediate rank. The cost of the proof changes considerably. Ten moments of a single coordinate recover enough information for the first-order problem to be completely termwise, even with arbitrary nonzero complex weights. Two moments leave an arithmetic obstruction.

## Whose symmetry?

Let $X$, $v(t)$ and $\alpha$ be as in the [higher-order test](campaign61_meridian_higher.md). Write $T$ for pullback under $x_0\mapsto\zeta x_0$, $\zeta=e^{2\pi i/33}$, and $S(D)$ for the image of rational homology of a divisor $D$ in the middle homology of $X$, identified with cohomology. If $S(D)$ contains $\alpha$ and the divisor is invariant under the order-$q$ subgroup, $S(D)$ contains
$$
      L_q=\left\langle(T^{33/q})^j\alpha:j\in\mathbb Z\right\rangle .
$$
The same test applies to a divisor whose image contains $L_q$ by any other construction. There is no need to assume its equation is invariant.

Splitting over $\mathbb C$, $T$ acts by $\zeta^{19t}$ on component $t$. Separate the coefficients by $t\bmod q$. Each group gives one line, because all twenty projections are nonzero. The dimensions for $q=1,3,11,33$ are $1,2,10,20$ over $\mathbb Q$. This follows also from the Vandermonde matrix on the distinct phases. Consecutive powers starting at zero attain these counts. Fewer vectors cannot span the corresponding space. This is a linear span tariff when the probes give full translated vectors.

A setwise invariant support can be replaced by its reduced divisor. Its defining section in that degree must be an eigenvector, since two sections with that divisor differ by a nonzero constant on $X$. Through degree 32 the monomials therefore have one common $x_0$ exponent modulo $q$. At 33 take the eigenspace in the quotient by $F$. Averaging with the character gives an eigenvector representative. This check is stricter than invariance of the image. On the other hand each first-order row after splitting only relates monomials of a *single* such residue, so requiring an eigenvector can never break a cancellation **within** that row.

## Exact row prices

For $f=\sum a_b x^b$ write $c_t$ for the coefficient of $\alpha$ in the raw pole-three residue basis. The [pairing calculation](campaign61_orbit.md) gives, up to a common nonzero scalar, the first-order test
$$
     \sum_{b+v(t)=z,\ \ t\equiv j\bmod q} c_t a_b=0,
     \qquad 1≤z_i≤32 .
$$
This follows by choosing the complementary numerator and polarizing the multiplier, then projecting the translates by their phases. If $b+v(t)=b'+v(t')$ in degree $k$, the half $\ell^1$ distance between the characters is at most $k$. With a common last exponent in the columns, replace $k$ by $k-b_5$.

* At order eleven the two members of each packet differ by 11 or 22 modulo 33 in $t$. Their six entry differences are all $11$ or $-22$, or the opposite, and sum to zero. The half-distance is 44. Every nonempty row is a singleton through degree 33. At order 33 the statement is immediate.
* At order three the packets have fixed last character entry 11 or 22. In particular every row has a fixed $b_5$. The half-distances inside the packets are $24,27,30,39,51$. At $11≤b_5<22$ there can be no collision and no termwise survivor. At $b_5≥22$ the entire ideal is free. At $b_5≤10$ both packets contribute exactly as they do with last exponent zero, using first-five degree $K=k-b_5$.

For that last band enumerate the $\binom{K+4}{4}$ columns. Encode each surviving row by its packet and the first four values of $z$, with the fifth determined by total degree. Repeatedly delete every column appearing alone in some row. The ledger gives the incidence counts before each round and every surviving component after them. In this table the free columns are counted separately.

| $K$ | Free | Nonfree at start | After first | After second | Pairs | Triples |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 0 | 46,376 | 405 | 0 | 0 | 0 |
| 31 | 0 | 52,360 | 805 | 10 | 5 | 0 |
| 32 | 15 | 58,890 | 1,485 | 50 | 25 | 0 |
| 33 | 80 | 65,965 | 2,580 | 165 | 75 | 5 |

The $K=30$ result also forces zero at lower $K$, since multiplication by $x_0$ preserves the equations. Every lower first-order test required for the product occurs among the old ones. Thus at section degree 32 there are **30 pairs** over the whole band. In degree 33 there are **105 pairs and five triples**. These counts give exact extra dimensions for the artificial test with $c_t=1$ everywhere, one per pair and zero per triple. That test fails to enforce the rational marking.

## What the marking removes

Use [the Betti comparison, equation (3)](campaign61_orbit_arithmetic.md). Put $K_0=\mathbb Q(\zeta)$ and $\sigma_t(\zeta)=\zeta^t$. Up to a common nonzero factor **within each packet**, the raw weights are
$$
          \sigma_t(u)\,r_{t\bmod3}^{p(t)},\qquad
          p(t)=[t\bmod 11\in\{1,3,4,5,9\}],\qquad
          r_1=6+\sqrt{33},\quad r_2=6-\sqrt{33},
$$
where $0\ne u\in K_0$. Both $r_i$ have field norm $3^{10}$. No comparison between the two packet constants is needed.

For a pair of columns the ratios $c_t/c_{t'}$ would have to be identical over all rows joining the pair. But their norms are $3^{10(p(t)-p(t'))}$. The ledger verifies at least two distinct exponents on each pair. For example, $(0,11,0,18,2,0)$ and $(12,5,3,0,11,0)$ have labels $(1,16),(10,25),(17,32),(31,13)$. Their exponent differences include $-1,0,1$. This excludes that entire connected component. With freely chosen equal weights the difference of the columns survives.

All five triples are rotations of
$$
      (0,0,3,21,9,0),\quad (3,15,12,0,3,0),\quad (21,6,0,6,0,0).
$$
The rows on the displayed columns, in order, have labels $(4,16,-)$, $(17,29,2)$ and $(-,1,7)$. The rotations multiply all labels by powers of 16. The determinant is
$$
 c_4c_{29}c_7-c_{16}c_{17}c_7-c_4c_2c_1 .
$$
Changing just $c_{29}$ to two in the equal-weight version makes the vector $(1,-1,1)$ survive. This distinguishes the arithmetic condition from an assertion solely about the support of the matrix.

For completeness, write $\tau=\sigma_{16}$, $X_i=|\tau^i u|^2$, $Y_i=\sigma_7 X_i$. The determinant equality after removing packet constants would force
$$
 (X_{i+3}-X_{i+1})^2Y_i=r_1^2 X_{i+3}X_{i+4}X_i
$$
at every $i$ modulo five, by multiplying by the complex conjugate and applying $\tau^i$. At a prime over three use $v(3)=2$. The [splitting calculation](campaign61_orbit_arithmetic.md) gives $v(r_1)=1$ and both $\tau$ and $\sigma_{-7}$ fix the prime. All the $X_i,Y_i$ therefore have the same valuation $h$ since $Y_i=\sigma_{-7}X_i$. Each difference $D_i=X_{i+3}-X_{i+1}$ would have valuation $h+1$. Stepping by two shows $X_i/X_j\equiv1$ at the prime for all $i,j$, and likewise for $Y$. Consecutive equations now give $(D_{i+1}/D_i)^2\equiv1$. The signs agree under $\tau$ and their product is one, forcing the positive sign. Then $\sum_i D_i/D_0$ reduces to five in characteristic three but is identically zero. This excludes the last triple and all rotations. This shorter row calculation for order three uses just one of the three exceptional triple types needed in the [undivided test](campaign61_orbit.md).

## Geometric comparison at equal degree

Let $m_q$ be the least section degree supporting $L_q$ and $M_q$ the least for an invariant divisor supporting $\alpha$, with infinity if absent. We have
$$
    34≤m_1≤m_q≤M_q≤q\,m_1,\qquad m_q≤m_{33}.
$$
The lower bound uses the [single-vector comparison](campaign61_orbit.md) and [higher-order exclusion](campaign61_meridian_higher.md). The last upper bound in the chain uses the product of the $q$ translated sections. By the [surface construction](campaign61_scroll_support.md) all 33 physical translates of either scroll family can be contained together at degree 396. Their primitive combinations span the rational summand and the ambient correction is available on that same support. This gives $M_q≤396$ for every $q$. It does not equate any two minimum degrees.

Here is an exact image comparison on $X$. Start from **any** order-$q$ invariant common support $D$ as above with $q>1$. Add one of
$$
 H_{\rm fix}=V_X(x_1-\lambda x_2),\qquad
 H_{\rm move}=V_X(x_0-\mu x_1)
$$
with nonzero $\lambda,\mu$, neither 33rd power equal to $-1$, avoiding the finitely many components of $D$ and their translates. Both are smooth by substitution. The two enlarged supports have equal degree. One is invariant and the other has trivial stabilizer in the subgroup, since $x_0$ rotates through $q$ distinct hyperplanes. Yet **both have precisely the original supported image**. Indeed in Mayer–Vietoris, $H_3(D\cap H)$ has weights at least $-3$. Only weight $-4$ can contribute to $H_4(X)$, so the two images add by strictness. Smooth $H$ contributes only the ambient class by weak Lefschetz, which $D$ already supports by its positive degree. This is the [support-sum argument](campaign61_invariant.md) applied to a change in symmetry. It works even when $D$ is singular and is a comparison at one extra degree, without asserting optimality or existence of a new irreducible support.

**Returned test.** To separate phase information from the invariant shape of the divisor, first hide which hyperplane was added and allow arbitrary questions about the supported image. No number can decide invariance. Allowing one comparison with its generator translate decides it sharply on this pair. Conversely the orbit split predicts how many phase moments suffice for the local arithmetic test. Three-fold symmetry reduces the last obstruction to one orbit of triples, eleven-fold symmetry removes even the need for the relative arithmetic weights. The geometric lower bound does not move. A future separating test should hold the section degree fixed at the first positive construction, cut the number of phase probes, and measure containment for the actual unprojected cycle and its projected translates separately. The packet calculation alone cannot predict a gap in the minimum geometric price.

## A sharper comparison when the physical surfaces are prescribed

There is a setting in which the first change of symmetry can be priced exactly. Fix **one** signed scroll family from [the surface study](campaign61_scroll_support.md) and require the section to contain the actual union of all its lifted translates. This is stronger than carrying their cohomology. Write $\pi:X\to\mathbb P^4$ for the finite map into the power hyperplane $\sum y_i=0$, $y_i=x_i^{33}$. Let $Z$ be the irreducible image surface in this hyperplane. The dense part of the prescribed union is the full inverse image over the torus. Taking closures suffices for testing equations. Write $U_j$ for degree-$j$ homogeneous polynomials on that hyperplane vanishing on $Z$.

We use two inputs from that study. The [restriction rank 1,365](../artifacts/campaign61/scroll_restrict.json) gives $U_j=0$ through eleven by multiplication to degree eleven. The [degree-twelve count](../artifacts/campaign61/scroll_support.json) gives $\dim U_{12}≥1110-1080=30$. These statements are about the projected surface and its polynomial equations. They do not assert that every support must contain that surface.

The whole space of **physical containing sections** in degree $396+s$ for $0≤s<33$ is
$$
      \bigoplus_{|a|=s} x^a\,U_{12}(x^{33}).
$$
Indeed the homogeneous ring of $X$ is free over the homogeneous coordinate ring of the power hyperplane, with basis $x^a$, $0≤a_i<33$. Reduce each exponent by 33 independently, or adjoin the six monic equations $x_i^{33}=y_i$ before eliminating the $y_i$. In one homogeneous degree distinct residue vectors have distinct characters under the full affine diagonal action. Vanishing on all translates forces each summand to vanish on the torus. Removing $x^a$ there gives a polynomial on $Z$. Any larger basis degree with the same residue of total degree would leave a polynomial of degree at most eleven and hence zero. This argument also rejects every degree below 396.

Thus every first containing equation is invariant under the entire diagonal group. At 397 there are six copies of $U_{12}$, five fixed and one with nontrivial phase for either first-coordinate subgroup. The first noninvariant containing support costs **397**, by adding a moving hyperplane as above. The invariant and moving versions at 397 can have exactly the same supported image. This is a one-degree difference with a specified list of surfaces, with no transfer of this lower bound to the free choice of a cohomological support.

The difference need not be due to attaching an isolated extra component. Choose independent $P,Q\in U_{12}$. Both are irreducible since $Z$ is irreducible and no lower degree suffices. They are coprime to one another and to every coordinate. Finite pullback preserves absence of common divisorial components. Hence $x_0P(x^{33})$ and $x_1Q(x^{33})$ have no common divisorial component. A general member of their pencil is reduced by generic smoothness away from the base locus, which has codimension at least two. Equivalently, on the locus of the ratio of the two sections the critical locus has finitely many components, each mapping to a point since its differential vanishes in characteristic zero. The general member cannot have a repeated divisor there. Its two labels differ under either subgroup, so even the reduced support moves. Replacing the two linear factors by $x_2,x_3$ gives an invariant comparison of the same degree. Both contain all prescribed surfaces. Equality of the *whole* supported images was shown for the hyperplane additions, and is not assumed for these pencils.
