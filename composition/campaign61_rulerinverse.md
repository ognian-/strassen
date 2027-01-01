# LXI · Recognizing a split and rejecting its closest rival

[Overview](campaign61_ruler.md) · [Prediction before this panel](sixtyone/ruler.md) · [Calculation](sixtyone/rulerinverse.py) · [Record](../artifacts/campaign61/rulerinverse.json) · [Checks](../test_composition61_rulerframe.py)

**An integral sum of algebraic cycles has exactly the same marked monomial moments as a quadric pullback on another smooth quartic.** Even their complete-intersection annihilators agree. Yet one minimum support locus is a smooth quadric of dimension six and the other is a singular cone of dimension five. A polynomial test separates them and also recognizes unequal-degree splits. These are comparisons of period functionals in common polynomial coordinates, without identifying the two Betti groups.

## Recognizing one complete-intersection line

Keep the dimension and degree hypotheses of the [weighted split theorem](campaign61_rulersplit.md). Start from $F$ and the nonzero normalized moments of a primitive rational class in degree $M$. Form the annihilator $I$ in the polynomial ring by all complementary contractions, including all degrees above $M$. Suppose it is a complete intersection on $2p+2$ minimal homogeneous generators $G_i$ of degrees $t_i$. Test the following two conditions.

1. $F\in I^2$. Solve by coefficient comparison for a symmetric polynomial matrix $A$ with $F=G^t A G$ and $\deg A_{ij}=d-t_i-t_j$, taking negative-degree entries zero.
2. The constant matrix $A_0=A(0)$ is invertible. This requires equal multiplicities in complementary degrees.

These are **necessary and sufficient** for the class to be a nonzero rational multiple of the primitive class of one projective complete intersection on $X$. The necessity follows from the [complete-intersection comparison](campaign61_rulerframe.md). The given split generators would be a minimal generating set of $I$, since they are a regular sequence. Any two such bases differ by a polynomial matrix with constant invertible diagonal blocks and strictly degree-triangular off-diagonal blocks. Thus the split hyperbolic matrix has an invertible constant part in every generating frame.

Even in a fixed frame there can be many solutions for $A$. If $G^t\Delta G=0$ for a symmetric difference, $\Delta G$ is a syzygy. Write it as $K G$ for a skew matrix $K$ by Koszul exactness. Every row of $\Delta-K$ is a syzygy and hence has entries in $I$. At the origin a symmetric matrix equals a skew one, so $\Delta(0)=0$.

For sufficiency let $N=A_0^{-1}(A-A_0)$. Its entry $ij$ vanishes unless $t_i>t_j$, since only complementary degrees pair under $A_0^{-1}$. Thus $N$ is nilpotent. Take the finite binomial series
$$
 B=(1+N)^{1/2}=1+\tfrac12 N-\tfrac18 N^2+\cdots .
$$
Each entry has the required degree and the diagonal blocks are identities. As $N$ is self-adjoint for $A_0$, $B^t A_0 B=A$. Hence $F=(BG)^t A_0(BG)$. Convert complementary-degree blocks to dot products by constant changes of bases and split the middle-degree symmetric block, of even size, into hyperbolic pairs over $\mathbb C$. This gives the required factors with the same ideal. The degree-$M$ quotient of $S/I$ is one-dimensional. Its nonzero functional determines the original primitive line by perfect pairing. Comparing one moment fixes the rational multiple since both Betti classes are rational. This produces complex subvarieties with rational cycle coefficients. It does not assert descent of the subvarieties to the field of the polynomial.

## Unequal reconstruction with a nonzero square term

Use $F=x(x^3-2y^3)+\sum_{j=1}^3(z_j^4-w_j^4)$. Only $y^2\prod_j z_j w_j$ has a nonzero moment, $-1/96$, for the primitive complete intersection with equations $x$ and $z_j^2-w_j^2$. The annihilator therefore has powers $x,y^3,z_j^2,w_j^2$. Change the minimal frame on the first two pairs to
$$
 G=(x,z^2+xy,w^2,y^3+2y z^2)^t .
$$
Leave the other two pairs fixed. In this block the constant form is $-2G_0G_3+G_1^2-G_2^2$, and the extra terms are $(x^2-3y^2)G_0^2+2yG_0G_1$. Here $N^2\ne0$, $N^3=0$. The finite square root returns the two products
$$
 x(x^3-9xy^2/4-2y^3-3y z^2)
  +(z^2+3xy/2-w^2)(z^2+3xy/2+w^2).
$$
They sum to the original polynomial on these pairs. The new first factors define the same cycle since $x$ is one of its equations. The [archive](../artifacts/campaign61/rulerinverse.json) records the matrix and factors. This replay supplies the changed minimal frame and one coefficient solution explicitly, testing the nonlinear removal step. The general recovery of those inputs is by linear algebra and selecting homogeneous bases as above.

## An actual rival on the first binary pair

Put $R=\sum_{j=1}^3(z_j^4-w_j^4)$ and compare
$$
 F_0=x^4-y^4+R,\qquad
 F_1=x(x-2y)(x^2-y^2)+R .
$$
All binary summands are squarefree, so both hypersurfaces are smooth. On the first take twice the primitive class of the complete intersection given by $x^2-y^2$ and $z_j^2-w_j^2$. On the second take
$$
 \alpha=3\alpha_{-1}-\alpha_{1},\qquad
 \alpha_r=[V(x-r y,z_j^2-w_j^2\ (1\le j\le3))]-2H^3 .
$$
Here $H$ is the hyperplane class. Both inputs are integral. The binary reductions of $P J$ modulo the two derivatives, in units of the Hessian determinant, give

| Pair with selected first factor | $P=y^2$ | $P=xy$ | $P=x^2$ |
|---|---:|---:|---:|
|$F_1-R$, $x+y$|$1/54$|$-1/54$|$1/54$|
|$F_1-R$, $x-y$|$1/18$|$1/18$|$1/18$|
|$F_0-R$, $x^2-y^2$|0|$-1/18$|0|

Every residual pair uses the last row in its own coordinates. Each binary gradient quotient has top degree four and the binary Jacobian degree two, so all four factors must use degree two. Multiplying the columns on the separate pairs with the [factor $3^8/6$](campaign61_rulerframe.md) gives in both cases exactly one nonzero moment, on $xy\prod_j z_j w_j$, equal to $1/48$. Thus $I$ in both cases is generated by the eight coordinate squares. But $F_1\notin I^2$ because $x^3 y$ and $xy^3$ have nonzero coefficients. No single complete intersection gives this second marked line.

## Recovering the entire second locus

The common first test requires degree at least two and at equality
$$
 h=u x^2+v y^2+\sum_{j=1}^3(c_j z_j^2+d_j w_j^2).
$$
For $F_0$ the condition is the smooth quadric $u^2-v^2+\sum(c_j^2-d_j^2)=0$. For $F_1$ it is exactly
$$
 \boxed{u+v=0,\qquad \sum_j(c_j^2-d_j^2)=0 .}
$$

To see the first equation, write $P=F_1-R$, choose multiplier $g=z_1 z_2+w_1 w_2$ and numerator $N=t^2 z_3 w_3$ for $t=y,x$. A sign flip of a residual coordinate preserves the marked cycle. Thus only the mixed term in $g^2$ can contribute to the second derivative since the volume form is odd. Terms in $h^2$ containing a residual square then reduce using the matching diagonal partial derivative. For example $z_j^2$ times $z_j w_j$ contains $z_j^3$. After division by $4z_j^3$ its numerator derivative vanishes unless there was a second such factor. In that case the reduced moment still contains $t^2$ and vanishes. The same holds for $w_j$.

For a binary sextic $K=P_x U+P_y V$, the divided divergence reading is $[xy] (U_x+V_y)$ before pole normalization. The representation exists since the binary gradient quotient ends in degree four. Its ambiguity is a constant multiple of $(P_y,-P_x)$, with zero divergence. On monomials $x^j y^{6-j}$ in increasing $j$, the [reduction](sixtyone/rulerinverse.py) gives
$$
 (5,-2,-1,-5,-7,-8,-13)/9.
$$
Apply it to $t^2(u x^2+v y^2)^2$. Including the mixed factor two, derivative factor twelve, pole divisor four and moment $1/48$, the Hessians are
$$
 -\frac{(u+v)(7u-5v)}{72},\qquad
 -\frac{(u+v)(13u+v)}{72}.
$$
They vanish together exactly when $u+v=0$.

Now $u(x^2-y^2)$ is a multiple of the first factor in each of $\alpha_{-1},\alpha_1$. For either split the [quadratic correction](campaign61_rulerodd.md) is exactly $\sum_j(c_j^2-d_j^2)/4$ since the first coefficient on the complementary factor is zero. Thus both Hessian identities add with that same multiplier. A nonzero first calibration for their combination is obtained with the same $g$ and $N=xy z_3w_3$. This proves necessity of the second equation.

Conversely, when it holds, choose an isotropic three-space containing the residual equation vector for the split form on the six square coordinates. Choose its ruling to agree with the original residual first factors. This can be done by a determinant-one orthogonal change, extending the null vector to a hyperbolic basis. With zero residual just retain the old factors. Use the resulting three equations and $x-r y$ for each $r$. Their classes are unchanged by the determinant formula and each lies in $V(h)$. The ambient corrections also have representatives there, using $D H^2/2$. This gives the entire minimum locus, a cone with vertex $[x^2-y^2]$ in the hyperplane $u+v=0$.

As a separate check, $x^2+y^2$ works on $F_0$ and has measured Hessians $-1/18,-7/18$ on $F_1$. There it cuts out two smooth hyperplane sections because neither $\pm i$ is a root of $P(x,1)$. Their intersection is the smooth residual fourfold with $H_5=0$. Mayer–Vietoris, weak Lefschetz and Gysin therefore give only the ambient middle class on that union. This rejects the same section without derivatives. The changed support locus provides a direct test of the boundary of [the weighted theorem](campaign61_rulersplit.md) on a sum of two marked classes.
