# The Pascal metric and the middle-dimensional sign

[Chapter 6](monomials.md) · [Proof in the clone's ring](lattice/Support.lean) · [Actual completion](completed_box.md) · [Beyond boxes](place_sign.md) · [Integer encoders](cubic.md)

The closest exact overlap with our metric line is already present in the normalized box. Its three-axis signature is the Lorentz form of [Campaign XLI](../../campaign41_geometry.md). Its six-axis multiplication is precisely the incidence operation used for the [twenty messages](../../campaign54_bridge.md). A signed norm alone does not test the failure of primitivity of those messages.

## 1. Square-free coordinates and a metric chart

Use $d=2r$ normalized edges of a [setting](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/ShtukaLowerBound/Defs.lean#L17-L30), put $h_i=[s_{e_i}]$ and $H_0=\sum_i h_i$. The [segment relation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Toric/Chow.lean#L98-L110) gives $h_i^2=0$. Expanding the normalized volume gives $I(\prod_i h_i)=1$. For $h_S=\prod_{i\in S}h_i$ we have
\[
             I(h_S h_{T^c})={\bf1}_{S=T}.
\]
Indeed a repeated index kills the product and too few factors vanish by grading. Thus the whole subalgebra is $\mathbb R[h_1,\ldots,h_d]/(h_i^2)$. The generator lattice is explicit. [The Lean calculation](lattice/Support.lean) proves extraction even for a sum over several degrees with the top normalization as an input.

For $d\ge4$ even define
\[
            B(A,C)=I(AC H_0^{d-2})/(2(d-2)!).
\]
On three segment axes the Gram matrix has diagonal zero and off-diagonal $1/2$. Let $D(t)=(1-t^2,2t)/(1+t^2)$ and choose three distinct parameters in $[0,1]$. The unique linear chart given by
\[
   (1,D(t_i))\ \longmapsto\
    \frac{2|(t_i-t_j)(t_i-t_k)/(t_j-t_k)|}{1+t_i^2}\,h_i,\qquad
                  \{i,j,k\}=\{1,2,3\}
\]
is an isometry for the form $(a,x)\cdot(b,y)=ab-x\cdot y$. This follows by comparing $1-D(t_i)\cdot D(t_j)=2(t_i-t_j)^2/((1+t_i^2)(1+t_j^2))$ with the products of the scale factors. Pairings of unit future vectors give the hyperbolic cosine of distance. The chart sends $(1,W)$ to nonnegative coefficients exactly when $W$ lies in the triangle. Conversely the inverse null rays of such an isometry whose three projective points lie on the arc give such a triangle. Rationality is equivalent to rational vertices by the rational parametrization and its inverse.

This translates the certified **ideal arc** triangles at the [LIII thresholds](../../campaign53_metric.md) to real charts with rational approximations and rational nonattainment there. [LIV](../../campaign54_metric.md), [LV](../../campaign55_trianglejoint.md) and [LVI](../../campaign56_jumplens.md) furnish changes between distinct optimal charts up to axis permutations. The exclusion arguments can allow a larger set of competing vertices. A vertex on the open straight chord need not be a null ray. Real coefficients in class space also require a separate check if one wants a literal finite support on the full additive dual.

## 2. A sharp remainder for the primitive sign

Let $H=\sum a_i h_i$ with $a_i>0$, $A=\prod_i a_i$, $a_S=\prod_{i\in S}a_i$. For homogeneous $X=\sum x_S h_S$ put
\[
               \|X\|_H^2=A\sum_S |x_S/a_S|^2 .
\]
On middle degree,
\[
 \begin{split}
 (-1)^r I(X\overline X)&\ge\|X\|_H^2-\|HX\|_H^2,\\
 (-1)^r I(X\overline X)&\ge-\tfrac12\|HX\|_H^2 .                \tag{1}
 \end{split}
\]
Multiplication by $H$ in scaled coordinates is the unsigned inclusion matrix $U_k$ from $k$-sets to $(k+1)$-sets. The pairing is complementation. At level $r$ the signed complement acts as the identity on $\ker U_r$ by [the primitive formula](primitive.md) or by summing the vanishing proper marginals with alternating signs. On level $r+1$, comparison of equal and single-swap entries gives
\[
                U_r U_r^\top=2I+U_{r+1}^\top U_{r+1}.
\]
Thus off the kernel the squared norm is at most half the squared residual. Signed complementation is an isometry, preserving the orthogonal decomposition. Subtracting twice the squared norm of the off-kernel part proves (1). Both inequalities are equalities for
\[
            (a_1 h_1+a_2 h_2)\prod_{i=2}^r(a_{2i-1}h_{2i-1}-a_{2i}h_{2i}).
\]
In particular $r=3$ gives 20 coordinates, rank 15 and the earlier five-dimensional kernel. A quadruple row is equivalently indexed by the pair it omits.

## 3. What the hypothesis of domination buys

For the elementary box argument suppose $H\pm u$ are polytopes on the full additive dual, with a genuine box representative $H$ on rationally independent directions. Each summand of a box is a box up to translation. To see it, work in the finite rational span of all vertices and pass to the ordinary real dual of that coordinate space. A summand can have no width transverse to the frame. Where the box support is linear both convex summand supports must be linear. When adjacent orthants are crossed, the change in gradient is parallel to that wall's coordinate normal. Comparing across all orthants shows the change in each coordinate is independent of the other signs. This gives a translate of a box. Rational vertices give rational lengths in rational coordinates. The same coefficient calculation applies to real boxes after the [real specialization](flat.md) whenever the summand condition holds on the ordinary dual. Arbitrary place domination does not entail this geometric hypothesis.

Thus $u$ has class coefficients of absolute value at most $a_i$. For $D\ge0$ also dominated, its class is $\sum_i a_i d_i h_i$ with $0\le d_i\le1$ by adding its values on opposite coordinate rays. Its degree is $(2r-1)!A\sum d_i$. Each coefficient of $D\prod_{j=1}^r u_j$ in the scaled basis is bounded in absolute value by $r!\sum_{i\in S}d_i$. Squaring and summing gives
\[
          \|D\prod u_j\|_H^2\le r(r+1)\deg_H D.
\]
Use $(\sum_{i\in S}d_i)^2\le (r+1)\sum_{i\in S}d_i$ and count how many sets contain each given index. In the exact equality $HX=\sum_j\alpha_j D_j\prod_i u_{ji}$, formula (1) and the triangle inequality therefore give [the sign estimate of §6](https://hexagonmath.org/pdf/2612.11294v1#page=19) with $C_r=r(r+1)/2$ on this sector. No optimality claim for this last constant is required.

For a finite coefficient test suppose each side uses at most $N$ products, all coefficients have magnitude at most $M$, $a_i\le M$, $2\le N\le M$. Set
\[
 R=HX-\sum_j\alpha_j D_j\prod_i u_{ji},\qquad \delta=\max_S |R_S|.
\]
Every coefficient satisfies $|R_S|\le 2(r+1)!NM a_S$. Using this once and $\delta$ once gives
\[
 \|R\|_H^2\le 2\binom{2r}{r+1}(r+1)!\,N M^r\delta .
\]
This stays uniform even as some widths tend to zero. If $\alpha_j^2\deg_H D_j\le\gamma$ and $\gamma\ge M^{-1}$ then $\delta\le M^{-r-1}$ suffices for signed loss $O_r(N^2\gamma)$. Take $N=2,\gamma=1/M$, no terms on the right, and
\[
 H=M(\epsilon h_1+\sum_{i>1} h_i),\qquad
 X=M^{r+1}(\epsilon h_1+h_2)\prod_{i=2}^r(h_{2i-1}-h_{2i}).
\]
One product with coefficient $M$ realizes this. Its loss is $2^r M^{2r+2}\epsilon$ while $\delta=2M^{r+2}\epsilon$. Any smaller tolerance exponent fails by choosing rational $\epsilon$ near the corresponding bound. This exponent concerns the **ordinary maximum coefficient error with fixed axes**. The [norm of the actual completion](completed_box.md) has a different homogeneity.

## 4. A cubic failure of primitivity that passes the sign test

For the twenty multiplicative entries $t_T$ and their centered singletons $x_i$ in [the Segre calculation](segre.md#5-what-the-additive-reading-sees), put $O_T=(t_T-t_T^{-1})/2$. Then $O_{T^c}=-O_T$ and $x_i=\sum_{T\ni i} O_T$. With unscaled axes,
\[
 \begin{split}
 (H_0 O)_{\{i,j\}^c}&=-(x_i+x_j)/2,\\
 \operatorname{dist}(O,\ker H_0)^2
 &=\frac{\|H_0O\|^2}{6}
 =\frac{\sum_i|x_i|^2}{6}
 =\frac{|d_0|^2}{24}
        \sum_{\text{matchings }L}\prod_{ab\in L}|r_a-r_b|^2 .
 \end{split}
\]
Here $d_0$ is the scalar in $t_T=d_0\prod_{P\in\Psi(T)} r_P$. For the first identity split the odd array into triples containing zero, one or two of the pair. For the second, the projection off the kernel is $T\mapsto\sum_{i\in T} x_i/6$ by the singleton Gram matrix $6I+4J$. It has the same singleton sums and its difference from $O$ is odd with all singleton sums zero, hence primitive. The last equality uses the outer matching identity and $\sum x_i=0$. Vanishing means some branch value occurs at least four times. Otherwise order equal-value blocks consecutively and match positions three apart.

Along $r_i=\exp(\lambda s_i)$, $d_0=\exp(-\lambda\sum s_i/2)$ for real $s_i$, the leading squared distance is $\lambda^6/24$ times the same matching sum of squared $s$ differences, with error $O(\lambda^8)$ by oddness of $O$. The first visible displacement is cubic unless it vanishes identically. Yet $-I(O\overline O)=\|O\|^2$ for every such odd array. Even equality in that sign measurement cannot certify primitivity.
