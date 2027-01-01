# Three independent orientation and divisibility checks

[Source calculation](lxi_hodge/handoff.md#2-a-concrete-bridge-through-the-octonions) · [Normalization proposal](lxi_hodge/discussion.md#3-two-normalization-tests) · [Forecast](sixtyone/spinor.md#three-signs-on-actual-models) · [Exact matrices and arithmetic](sixtyone/spinorsigns.py) · [Evidence](../artifacts/campaign61/spinorsigns.json)

Fix the coordinate order $0,\ldots,7$ and upper-minus-lower grading throughout. Work on the smooth complex quadric $Q$ given by $q=\sum y_i^2$. Set $f_j=y_{2j}+i y_{2j+1}$ and $g_j=y_{2j}-i y_{2j+1}$, so $q=\sum f_jg_j$. Let $L_+$ use all four $f$ equations and $L_-$ replace just the last by $g$. Their difference is $\delta=[L_+]-[L_-]$. Write $H$ for the hyperplane class. For an admissible degree-$m$ chart $\phi:X\to Q$ below write $Z_\pm=\phi^{-1}(L_\pm)$, $h$ for the hyperplane class on $X$ and $\gamma=\phi^*\delta$.

## Ordered matrices and an independent exterior model

Write $E_j=L_{e_j}$ in the signed [octonion convention](sixty/lieorders.py). On the eight-space put
\[
  A=y_0 I+\sum_{j=1}^7 y_j E_j,\quad
  B=y_0 I-\sum_{j=1}^7 y_j E_j,\qquad
  D=\begin{pmatrix}0&A\\ B&0\end{pmatrix},\qquad \Gamma_j=\partial_j D.
\]
The alternating associator gives $E_j E_k+E_k E_j=-2\delta_{jk}I$. Consequently $AB=BA=qI$. The checker compares all 392 generator-pair actions on basis vectors and gets $E_1\cdots E_7=-I$. Thus
\[
       \Gamma_0\cdots\Gamma_7=\operatorname{diag}(-I_8,I_8),
       \qquad\operatorname{tr}=0,\qquad\operatorname{str}=-16.
\]
Reversing one coordinate negates the supertrace. The same scalar equation $q=0$ survives.

On $\Lambda^\bullet\mathbb C^4$ let $w_j$ be exterior multiplication by the $j$th basis vector and $c_j$ contraction by its dual. Use
\[
           D'=\sum_j (f_j w_j+g_j c_j).
\]
The volume operator is parity, since each coordinate pair contributes $i(1-2w_jc_j)$. The [explicit intertwiner](../artifacts/campaign61/spinorsigns.json) takes a vector killed by the four $(\Gamma_{2j}+i\Gamma_{2j+1})/2$, then applies the corresponding creation operators $(\Gamma_{2j}-i\Gamma_{2j+1})/2$ in exterior order. The sixteen columns give a Gaussian integral matrix $U$ with
\[
             \Gamma_j U=U\partial_jD',\qquad U^*U=2I.
\]
The conjugate transpose here checks column normalization, without changing the bilinear norm defining $Q$. The upper block is **odd**, the lower even. In particular $A$ maps even to odd. This identifies the grading with a concrete invertible change of basis and requires no choice of a residue constant.

For eight polynomials $G$ of equal degree write $D(G)$ for their substitution. The supertrace of the ordered derivative word is
\[
      -16\det \operatorname{Jac}(G)
        =-\det\operatorname{Jac}(f_0(G),g_0(G),\ldots,f_3(G),g_3(G)).
\]
Indeed repeated generator indices reduce to an even word of length below eight. Conjugating by an unused odd generator preserves that word and negates its supertrace. The surviving permutations give the determinant. The second determinant brings four factors $-2i$. On the diagonal powers this gives $-16m^8\prod x_i^{m-1}$, nonzero at the primitive Jacobian degree $8(m-1)$.

A nonorthogonal check is $G=(I+J)(x_i^m)_i$ for all-ones $J$. The scalar matrix $(I+J)^\top(I+J)=I+10J$ has every principal minor of size $k$ equal to $1+10k$. Hence the hypersurface is smooth. At a hypothetical singular point, restricting the gradient equations to the nonzero coordinates would give a nonzero vector in such a kernel. At all coordinates one the ordinary trace now equals $160000m^8$ while the supertrace equals $-144m^8$, checked directly at $m=1,2,3$ and scaling by the common derivative factor. Zero ordinary trace was a property of the original ordered frame. The determinant test persists on the new chart.

## Which cokernel carries which sign?

On $Q$ use the cokernels $E_A,E_B$ of the indicated maps $\mathcal O(-1)^8\to\mathcal O^8$ with **untwisted target**. These are vector bundles of rank four by the [constant-rank proof](campaign61_spinorplanes.md#the-two-sections). For background compare [Ottaviani's restrictions of spinor bundles](https://people.dimai.unifi.it/ottaviani/pubblic/spinor.pdf#page=8). Here the sign will follow from the labelled restrictions themselves.

On $L_+$ only contraction by $g$ remains. Let $K$ be the kernel of evaluation $\mathcal O^4\to\mathcal O(1)$ there. Fiberwise contraction maps $\Lambda^{j+1}\mathcal O^4(-1)$ onto $\Lambda^j K$, with zero image in top exterior degree. The quotient in degree $j$ is $\Lambda^{j-1}K(1)$ for $j>0$, with zero quotient in degree zero. Hence
\[
       E_A|_{L_+}=\mathcal O(1)\oplus K^\vee,\qquad
       E_B|_{L_+}=K(1)\oplus\mathcal O .
\]
Indeed $\Lambda^2 K=K^\vee(-1)$ and $\det K=\mathcal O(-1)$. Their classes in the vector bundle group are $\mathcal O(1)+4\mathcal O-\mathcal O(-1)$ and $4\mathcal O(1)-\mathcal O(2)+\mathcal O$. In that order the integrated third Chern characters are $1/3,-2/3$, and the Chern class coefficient lists in positive degrees through three are $(2,2,2),(2,2,0)$. Switching the last $f,g$ exchanges the restrictions. Conjugation of the exterior operators by the last creation plus contraction interchanges these two operators and negates all other odd generators, and the extra signs on other coordinate pairs can be undone by their parity actions. This change is odd.

On $Q$, the two three-plane classes have self-pairings zero and cross-pairing one. For example the all-$g$ plane is disjoint from the all-$f$ plane and in its family. Reversing three choices instead gives a single transverse point, in the opposite family. They are an integral basis by the [split quadric Chow calculation, chapter XIII](https://mahalex.net/teaching/seminars/qforms/EKM.pdf#page=315). Thus restrictions determine the classes. With the chosen grading,
\[
 \begin{aligned}
 \operatorname{ch}_3(\phi^*E_A)&=-m^3h^3/6-\gamma/2,&
 c_3(\phi^*E_A)&=2[Z_-],\\
 \operatorname{ch}_3(\phi^*E_B)&=-m^3h^3/6+\gamma/2,&
 c_3(\phi^*E_B)&=2[Z_+].
 \end{aligned}
\]
In particular the differences **$B$ minus $A$** give $\gamma$ and $2\gamma$ respectively. This proof works in rational Chow for the characters and integral Chow for the Chern classes. It makes no identification of a polynomial residue with a specified integral Betti vector from a scalar convention alone.

## The particular Chow lift

Suppose the $G_i$ are homogeneous of degree $m>0$ with no common projective zero and $X=\{q(G)=0\}\subset\mathbb P^7$ smooth. The morphism on $\mathbb P^7$ is finite since it is projective and pulls back the hyperplane bundle to the ample $\mathcal O(m)$, excluding positive-dimensional fibers. It is flat by [miracle flatness](https://stacks.math.columbia.edu/tag/00R4), using regular target, Cohen–Macaulay source and dimension zero fibers. The base change $\phi$ to $Q$ is finite flat of degree $m^7$ by the ambient hyperplane intersection number. Use [flat pullback with multiplicities](https://stacks.math.columbia.edu/tag/0EP7).

Set the first three $f$ coordinates equal to zero on $Q$. In the residual linear subspace the equation is $f_3g_3=0$, a reduced union of the two three-planes. Thus in integral Chow,
\[
                [L_+]+[L_-]=H^3,\qquad
      \gamma=2[Z_+]-m^3 h^3 .
\]
Every other edge of the four sign cube has the same sum. In particular $\int_X\gamma^2=-2m^7$ and $\int_X\gamma h^3=0$. Lefschetz primitivity follows by weak Lefschetz and duality since $H^8(X,\mathbb Q)$ has dimension one.

Let $D$ be a degree-$m$ divisor containing the chosen two cycles, for instance $f_0(G)=0$ or the marked tangent section when using the [two moving planes](campaign61_spinorplanes.md). For even $m$ choose two hyperplanes $H_1,H_2$ meeting $D$ properly. The cycle
\[
                  [Z_+]-\tfrac{m^2}{2}[D\cap H_1\cap H_2]
\]
is integral, supported on $D$, and doubles to $\gamma$ in the Chow group of $X$. Section lengths matter. For $G_i=x_i^m$, choose $H_1:x_0=0$ and $H_2:x_2=0$. The remaining equation of $D$ is $i x_1^m=0$. The reduced threefold $x_0=x_1=x_2=0$ in $X$ has multiplicity $m$ in this section. Indeed the remaining hypersurface equation uses $x_1^{2m}$, already zero, leaving a free length-$m$ thickening on the residual Fermat threefold. Dropping that length would replace $m^3/2$ by $m^2/2$ in the coefficient of $h^3$. For odd $m$ the pairing below rules out any half. These are assertions about the specified Chow lift.

## An integral detector in an affine chart

First take the diagonal power map. In $x_0=1$, the simplex
\[
 x_j=\exp(\pi i/(2m))t_j,\qquad
 t_j\ge0,\quad\sum_{j=1}^7t_j^{2m}=1
\]
is an oriented six-chain. Apply $\prod_{j=1}^7(1-\tau_j)$, where $\tau_j$ multiplies $x_j$ by $\exp(\pi i/m)$. Each face $t_j=0$ cancels with its partner. Under the power map all 128 orthants cover once the sphere $y_j=i u_j$, $\sum u_j^2=1$. The signed sums correct the orientation of reflections. This gives degree one, using the boundary orientation at the positive $u_1$ pole. It is not the sum of all inverse images of that sphere.

The sphere meets $L_+$ just at $u_1=1$. Local defining equations are the last three $f$ coordinates. On the tangent, each pair of real coordinates has real Jacobian $\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)$. Hence the pairing is $+1$ for the chosen orientation. Compute it on the **image sphere**, avoiding a spurious claim of transversality at the ramified faces upstairs. The hyperplane bundle is trivial in the affine chart. The projection formula gives pairing $+2$ with $\gamma$.

The $m^4$ linear three-planes of $Z_+$ are permuted transitively by independent $m$th roots of unity preserving the power map. Their total pairing with $\gamma$ is $-m^7$, so one gives $-m^3$. The [test](../artifacts/campaign61/spinorsigns.json) checks the orthant cancellations, signed angles, tangent determinant and branch arithmetic through $m=12$. Together with the explicit half these two detectors prove that the greatest integral divisor is
\[
                            \gcd(2,m^3).
\]
This value persists in Betti cohomology on the whole indicated family since the smooth basepoint-free tuples form a connected Zariski open subset of a complex affine space, the smooth proper family is locally topologically trivial and the pulled-back class exists on the total space. The displayed integral Chow lift has the same divisor, by its explicit lower construction and the Betti upper bound. This gives no claim about other homologically equivalent lifts. In particular the problem of identifying arbitrary integral classes is unchanged.

## Return tests

The orientation check can start at either end. The exterior identification predicts the cokernel restrictions, which in turn determine the sign of the class measured on the lifted sphere. The affine detector fixes the factor of two that a mere graded sign leaves ambiguous. The [product experiment](campaign61_spinorgames.md) asks what can be recovered **before** an ungraded trace loses the sign. A next comparison is to retain the third Chern class alone on a moving representative and ask which additional normal reading determines its orientation after an odd chart transition. Keep the independent integral pairing and the charged circuit probe as separate outputs.
