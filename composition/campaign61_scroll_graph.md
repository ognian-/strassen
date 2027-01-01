# Reconstructing the quotient and accounting for its boundary

[Results](campaign61_scroll.md) · [Scope](lxi_hodge/scope.md#53-recover-a-surface-and-a-correspondence) · [Chart code](sixtyone/scroll_chart.py) · [All exponents](../artifacts/campaign61/scroll_chart.json)

## The six triples force the cubic

On $X=\{\sum_{i=0}^5 x_i^{33}=0\}\subset\mathbb P^5$ take the character
$a=(19,7,13,10,28,22)$. In the homogeneous six-monomial model write $W$ with rows the monomial exponents downstairs. We require an invertible matrix with nonnegative integer entries, equal row degrees and $aW=0\bmod33$. Every column is nonempty and has sum divisible by three since all entries of $a$ are $1\bmod3$. Thus the row degree is at least three. In equality every column is a vanishing triple. The 56 triples with repetition give precisely six, namely $2e_i+e_{i-1}$ for $i\bmod 5$ and $3e_5$. All six must occur, so up to naming the columns
\[
 W_{i,*}=2e_i+e_{i+1}\quad(i\bmod 5),\qquad W_{5,*}=3e_5 .
\]
This recovers the [cyclic cubic](campaign61_scroll_surface.md). Coefficients are set to one. The terminal term in [Favero and Kelly (4.1) vs (4.4)](https://arxiv.org/pdf/2609.12759v2#page=25) must be $y_5^3=w^3$ for this map. The variant $y_3^3$ has determinant zero. See also the [historical Theory 146 erratum and pullback monomial](lxi_hodge/README.md#historical-sources).

We have $\det W=99$. The matrix $B=33W^{-1}$ has first row $(16,-8,4,-2,1,0)$ and its first-five cyclic rotations, then $11e_5$. Every row and column sums to eleven. On the coordinate tori $y_i=x^{B_{i,*}}$ defines a map $\phi$ satisfying $y_i^2 y_{i+1}=x_i^{33}$ and $w^3=x_5^{33}$. Its logarithmic Jacobian in projective coordinates has determinant
$\delta=\det B/11=33^4$. Thus $\phi:X^\circ\to Y^\circ$ is finite étale of degree $\delta$, by base change from the projective tori.

Let $D=(\mu_{33})^6/\mu_{33}$ be the diagonal group of $X$ and $H=\ker a$. The kernel of the torus map is contained in $D$ by $WB=33I$. The test on the six columns of $B$ gives $B_{*,j}\equiv 7a_j B_{*,0}$ modulo 33 and scalar columns, and the first has projective order 33. Thus the kernel equals $H$ and $D/H$ is cyclic. Let $\tau$ rotate $x_0$ by $\xi^7$ for $\xi=e^{2\pi i/33}$, so its pullback eigenvalue at $ta$ is $\xi^t$.

For $1\le t\le32$ with $3\nmid t$, write $v(t)$ for $ta$ in least positive representatives and $d(t)=v(t)W/33$. Each entry of $d(t)$ is 1 or 2. At $t=11,22$ the lists are constant 1 and 2, respectively. All other lists have three twos. The Euler forms satisfy
\[
 \phi^*\Omega_y=\delta\left(\prod_i x_i\right)^{10}\Omega_x .
\]
Indeed the logarithmic projective volume form gains $\delta$ and the product of the $y_i$ is $(\prod x_i)^{11}$. With the same denominator power $m=\sum d_i/3$ the numerator $y^{d(t)-\mathbf1}\Omega_y$ pulls back to $\delta x^{v(t)-\mathbf1}\Omega_x$. For $t=1$ the downstairs list is $(2,1,1,1,2,2)$, recovering $y_0 y_4 w$ and upstairs exponents $(18,6,12,9,27,21)$. These statements hold before any projection.

## Why the open comparison controls the projective class

Use rational cohomology. The primitive middle cohomology of $X$ has one dimension for each nonzero-in-every-slot character with sum zero mod 33. This is immediate from the Griffiths monomials in the Jacobian quotient by the six $x_i^{32}$, with the Euler form supplying the one-place shift. In particular its $H$-invariants have dimension 22. Among the multiples of $a$ precisely those with $3\nmid t$ have full support. The pole orders $2,3,4$ give respectively types $(3,1),(2,2),(1,3)$.

The restriction $H^4(X)\to H^4(X^\circ)$ kills exactly the ambient line. Indeed every coordinate boundary stratum is fixed by the rotation of a missing coordinate. Hence no such stratum contributes a character nonzero in all six slots. This applies to the kernel by the exact sequence with supports, or by filtering the boundary union by intersections and using homology of the closed union. The ambient class restricts to zero since a coordinate hyperplane trivializes there.

For a smooth compactification the image in degree four is exactly the bottom weight $W_4$ of the open cohomology by [Deligne's theorem, as stated by Voisin, p.15](https://webusers.imj-prg.fr/~claire.voisin/Articlesweb/voisinhodge.pdf#page=15). Finite transfer and the deck average identify the bottom weight for $Y^\circ$ with the $H$-invariant bottom weight for $X^\circ$. The latter has dimension 22. The cubic $Y$ has primitive rank 22, also obtained from the coefficients $1,20,1$ of $(1+z)^6$ at degrees $0,3,6$ in its Jacobian ring. Its ambient class vanishes on the torus. Thus primitive restriction is injective on the cubic as well.

Let $\Gamma\subset X\times Y$ be the graph closure. Over $X^\circ$ this is the graph itself. Over $Y^\circ$ there are no extra points either, since the finite map from $X^\circ$ is proper over $Y^\circ$ and its graph in $X\times Y^\circ$ is closed. Define
\[
  \Gamma^*\alpha=(p_X)_*([\Gamma]\smile p_Y^*\alpha).
\]
For a primitive class $\alpha$ on $Y$ choose a compactly supported lift on $Y^\circ$. Such a lift exists by Poincaré duality since the image of compact supports in $H^4(Y)$ annihilates exactly the kernel of restriction. Pullback on the graph of this lift is the finite pullback with compact supports extended to $X$. It annihilates the ambient class, since that class vanishes on $X^\circ$. For primitive $\alpha,\alpha'$ it follows that
\[
 \langle\Gamma^*\alpha,\Gamma^*\alpha'\rangle_X
  =\delta\langle\alpha,\alpha'\rangle_Y .
\]
This proves the primitive comparison, including the scale. In particular the residue identities extend by naturality on the tori and injectivity on primitive classes. The graph acts integrally on integral cohomology and on cycles by intersection in the smooth product. The compactly supported lift need only be rational.

This proves the proposed producer criterion. A nonzero rational primitive algebraic class on $Y$ gives a nonzero vector on the twenty characters, and its rational cyclic span is the whole summand since $\Phi_{33}$ is irreducible. The primitive part of either scroll has square four downstairs. Write
\[
 \beta_\epsilon=\Gamma^*([S_\epsilon]-H_Y^2),\qquad \beta_\epsilon^2=4\delta .
\]
The remaining two invariant primitive characters have the wrong Hodge types to occur in either class.

## A representative with a known ambient correction

Let $T_\epsilon$ be the sum of the closures on $X$ of all components of $\phi^{-1}(S_\epsilon^\circ)$. Each has multiplicity one by étaleness. The scroll meets the torus densely since its only linear relation is $w=\theta x$ in the eigenbasis and all five coefficients of $x$ are nonzero in the original basis. The restriction of $[T_\epsilon]$ agrees with that of $\beta_\epsilon$. Thus any difference from the graph including coordinate-boundary terms can only be ambient in cohomology. We compute its exact coefficient.

On $Y$ the map $[y:w]\mapsto [y_i^2 y_{i+1}]_{i<5}$ has base locus $w=0$ and cyclically nonadjacent support, a union of five coordinate lines. On the scroll $w=0$ comprises the directrix $g=0$ and the two fibers $m=0$ or $n=0$. In the original five $y$ coordinates the directrix is spanned by $M_a,M_A$, the corresponding columns of $M$. The [boundary calculation](sixtyone/scroll_support.py) checks [all ten two-row minors](../artifacts/campaign61/scroll_support.json) are nonzero. The other lines have spans
\[
  (M_A,M_B-CM_a),\qquad (M_a,M_b-DM_A).
\]
Here $C,D\notin E$ by the [root test](campaign61_scroll_period.md). Each two-row minor of either pair has nonzero coefficient at that root by the directrix test. Thus no point on any of the three lines can have even two prescribed zero coordinates. There is no base point on $S_\epsilon$.

On $X$ the map to $\mathbb P^4$ by $[x_i^{33}]_{i<5}$ is everywhere defined. On the closure of the finite correspondence over the scroll these maps to $\mathbb P^4$ agree on a dense open and hence everywhere. The projections have cycle pushforwards $[T_\epsilon]$ and $\delta[S_\epsilon]$. Comparing the two pullbacks of the hyperplane square gives
\[
 33^2\deg T_\epsilon=\delta\cdot 3^2\cdot 3,\qquad
 \deg T_\epsilon=29\,403,\qquad
 \boxed{\beta_\epsilon=[T_\epsilon]-891H_X^2}.
\]
This counts total degree without any irreducibility assumption on $T_\epsilon$.

For the rational projector version of [Theory 303](lxi_hodge/README.md#historical-sources), use graphs of the $D$-automorphisms. First apply the average over $H$. Then on this image apply
\[
 (1-\mathrm{Av}_{\langle\tau^{11}\rangle})
 (1-\mathrm{Av}_{\langle\tau^3\rangle}).
\]
On each character these are literal tests of primitivity of its order in $D/H$. They kill the ambient component and $t=11,22$. Applied to $T_\epsilon$ this again gives a cycle representing $\beta_\epsilon$. The formula with 891 has integral coefficients. The comparisons here are of cohomology classes, without asserting a Chow equivalence between the graph, averaged and boundary-corrected cycles.
