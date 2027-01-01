# LXI · Recovering a quadric from an unmarked frame

[Overview](campaign61_ruler.md) · [Prediction](sixtyone/ruler.md) · [Program](sixtyone/rulerframe.py) · [Record](../artifacts/campaign61/rulerframe.json) · [Checks](../test_composition61_rulerframe.py)

**The minimum equations form a smooth six-dimensional quadric in a projective seven-space.** The affine tangent test first finds eight directions. A single calibrated second variation determines the quadratic equation on them. Supplying the ambient polynomial as well as a polynomial basis for the eight directions removes the need to pay for any second variation. Neither recovery determines the sign of a marked cycle from its set of supports.

## Which class and which divisor?

Work on $X=V(F)\subset\mathbb P^7_{\mathbb C}$, smooth, with $F=G^t A G$, eight degree-$m$ forms $G_i$ without common projective zero, $A=B^tB$ nonsingular symmetric. Write $\phi=BG$ and $Q=\{y^ty=0\}$. This morphism of projective spaces is finite since the hyperplane pulls back to an ample class, and surjective by dimension. Its degree is $m^7$. Flatness follows from smooth source and target of the same dimension and finiteness. Restrict by base change to $X\to Q$.

Let $L_+$ have equations $y_{2j}+i y_{2j+1}=0$ for $0\le j<4$. Reverse the last sign for $L_-$. These are opposite rulings, since they meet in a projective two-plane. Each class has square zero (a general member of its own ruling is disjoint), and they pair to one. Write $h$ for the hyperplane class on $X$, $Z=\phi^{-1}L_+$ with its scheme multiplicities. Then
$$
\delta=[L_+]-[L_-],\quad \gamma=\phi^*\delta=2[Z]-m^3 h^3,\quad
\int_X\gamma^2=-2m^7,\quad \int_Z\gamma=-m^7 .
$$
Here support of a class means vanishing on the open complement of the section, as in the [support theorem](campaign61_invariant.md). We seek proper sections by homogeneous equations of smallest positive degree. At that degree the following proof also supplies an algebraic representative.

## Comparison including the sign

Use the signed residue normalization of [Villaflor Loyola, Theorems 1.1 and 1.2 and Proposition 6.1](https://arxiv.org/pdf/1812.03964#page=1). Let $\rho_F(P)$ denote the middle component of the residue of $P\Omega/F^4$, normalized by $(2\pi i)^{-3}$, with $\Omega$ obtained by contraction of the ordered volume form with the Euler vector. To specify the comparison unambiguously, for any split $F=\sum_{j=0}^3 f_jg_j$ of degree $d$ and $H=(f_0,g_0,\dots,f_3,g_3)$, write $J_H=\det\operatorname{Jac}(H)$, $Z_f=V(f_0,\dots,f_3)$, $\alpha=[Z_f]-(\deg Z_f/d)h^3$. Then
$$
 \alpha=-\frac6d \rho_F(J_H),\qquad
 \Lambda_\alpha(P):=\int_X\alpha\,\rho_F(P)
 =\frac{(d-1)^8}{6}\,c,\quad
 PJ_H\equiv c\det\operatorname{Hess}(F)\pmod{(\partial F)}.
$$
This specifies our convention even if the orientation of a residue tube is changed. Complete intersections carry multiplicities. One can deform the pairs to general ones on the smooth open and specialize the flat cycle and the identity together.

Here $f_j,g_j$ are the two opposite combinations of the corresponding rows of $BG$. Thus $J_H=(-2i)^4\det B\,J_G$. For $d=2m$,
$$
 \boxed{\gamma=-\frac{96\det B}{m}\rho_F(J_G)},\qquad
 \boxed{\Lambda_\gamma(J_G)=\frac{m^8}{48\det B}} .
$$

**Independent calibration.** On $Q$, the determinant of its Hessian is $256$ and $J_H=16$ in the identity frame. The signed convention gives $1/96$ on $L_+$ and $1/48$ on $\delta$. The following check details an orientation choice that matters in an analytic replay. On $y_0=1$, put $z=i\sqrt{1-w}\,\xi$ with $\xi$ on the outward unit sphere $S^6\subset\mathbb R^7$ and $w=1+z^tz$. The pulled back volume form is
$$
 \frac{i}{2}(1-w)^{5/2}\,dw\wedge\sigma,\qquad
 [w^3] (1-w)^{5/2}=-5/16,\quad \int_{S^6}\sigma=16\pi^3/15.
$$
Integrating around a **positive** $w$ circle first and dividing the tube integral by $(2\pi i)^4$ gives $+1/48$ on this sphere. Its class is $-\delta$. Indeed the hyperplane class restricts trivially, and the sole intersection with $L_+$ is at $\xi_1=1$, where each remaining pair maps to $-\xi_{2j+1}+i\xi_{2j}$ with positive real orientation. Thus to use the signed comparison above, take the negative of that particular normal-first tube integral. Using the positive tube instead reverses all residue moments and the scalar comparing the cycle to a residue. The square, recovered quadratic form and cycle incidences are unchanged.

For the degree dependence one can dispense with the complete-intersection Jacobian formula. Euler's identity gives $\phi^*\Omega_y=(\det B\,J_G/m)\Omega_x$ by contraction, since the radial field maps to $m$ times the radial field. The map is transverse to $Q$ along $X$ by smoothness of $X$. Pullback of a residue therefore uses a normal circle of degree one, even where the tangent map branches. Pull back the quadric comparison and apply the degree-$m^7$ projection formula. This reproduces both boxed constants. The sign of $\det B$ changes under the reversal of a ruling.

## All minimum equations

Put $S=\mathbb C[x_0,\ldots,x_7]$, $R=S/(\partial F)$, $M=4(d-2)=8(m-1)$. The socle of $R$ has degree $2M$. For $m\ge2$ apply the [fixed-support argument](campaign61_invariant.md) in degrees $k\le d\le M$. In brief, $F+t f g$ fixes the supporting set for every $g\in S_{d-k}$. Its middle homology image is a fixed Hodge quotient by strictness, also on a singular support. Hence the flat extension stays Hodge. The pole-three tests of degree $M-d$ have first derivative $-3\Lambda_\gamma(fgN)$ for numerator $N$. The products $gN$ span $S_{M-k}$, so $f$ belongs to the annihilator of the periods.

By [Movasati and Sertöz, Proposition 2.5 and Corollary 2.6](https://arxiv.org/pdf/1908.03221#page=5) the ideal is $(G)$. Independently the adjugate applied to $\partial F=2\,\operatorname{Jac}(G)^t AG$ shows that $J_G G_i=0$ in $R$. The kernel of multiplication by $J_G$ from $S/(G)$ to $R$ would, if nonzero, contain its one-dimensional socle generated by $J_G$. But $J_G^2\ne0$ in $R$ by the nonzero comparison pairing. Thus the first candidate degree is $m$ and the candidate space $W=\langle G_i\rangle$ has dimension eight. For $m=1$ all linear forms are already candidates.

At degree $m$ write $f=c^tG$. Push forward the support to $Q$. It would support $m^7\delta$ on the corresponding hyperplane section. A smooth section gives only the ambient class by weak Lefschetz and Gysin. Thus the hyperplane must be tangent, exactly
$$
 c^t A^{-1} c=0 .
$$
Conversely through its tangency point $[B^{-t}c]$ choose maximal isotropic planes from both rulings. Each is contained in the tangent hyperplane. Their signed flat pullbacks give $\gamma$ on this section. This constructs all the equality cases, including $m=1$, without a smoothness assumption on the supporting section. An explicit [choice of planes](campaign61_spinor.md) is a further operation. For the selected frame one can take the equations of $L_\pm$ above and transport by an orthogonal matrix of determinant one sending $e_0+i e_1$ to the marked null vector. Such a matrix follows by completing a hyperbolic pair on each side and correcting the determinant on the orthogonal complement.

This is also an inverse test. If the annihilator returns such a $W$, check base points and test $F\in\operatorname{Sym}^2 W$ with nonsingular coefficient matrix. The surjection to projective space makes the polynomial multiplication map on $\operatorname{Sym}^2 W$ injective. The socle in degree $M$ leaves only one primitive line killed by $W$. Compare one nonzero normalized moment to fix its multiple. A failure rejects this particular presentation.

## One derivative calibration

Let $\mathcal P$ be local holomorphic Hodge equations from pairing a frame of the filtration with the flat continuation. For any $g\in S_m$ the path
$$
 G(t)=G+\frac t2 A^{-1}cg,\qquad
 G(t)^t A G(t)=F+tfg+\frac{t^2}{4}(c^t A^{-1}c)g^2
$$
carries the same marked family of cycles near zero. Twice differentiating its zero periods gives the affine straight-line value
$$
 D^2\mathcal P_F(fg,fg)=-\tfrac12(c^t A^{-1}c)\,D\mathcal P_F(g^2).
$$
A single $g$ and scalar period component with nonzero right-hand derivative exist for $m\ge2$. The complete intersection quotient $S/(G)$ has no gaps through its socle degree $M\ge2m$. Squares span degree $2m$ by polarization, and the socle pairing detects some surviving square. For $m=1$ the Hodge equations are vacuous on smooth quadrics, including nontangent sections. The geometric test above still applies. These are the [proposed variation and inverse experiment](lxi_hodge/followup.md) in an arbitrary basis.

## Withholding the frame on a quartic

The [calculation](sixtyone/rulerframe.py) generates $G_j=((Rx)_j)^2$ and $A=B^tB$ from triangular matrices with a nonunit diagonal and a fixed seed. Smoothness follows since $A$ is positive definite over the reals, making every principal submatrix invertible also over $\mathbb C$. At a singular point, the squared coordinates on their nonempty support would lie in the kernel of just such a submatrix. The raw frames are **withheld from the decoder**. The generating family, triangular assumption and rational square roots on the selected chart are known. This is a reproducible procedure with a disclosed model, without a claim of independent human blinding.

The decoder gets 49 nonzero polynomial coefficients and 16 nonzero moments out of the 6,435 degree-eight monomials. In $y=Rx$ these moments are
$$
 \Lambda_\gamma(p)=\frac{[\prod y_i]\,p(R^{-1}y)}{48\det R\det B}.
$$
Indeed $(G)$ kills the moments and the product is the unique surviving degree-eight monomial. Contract against all complementary monomials. In degrees zero, one and two the kernel sizes are $0,0,8$. Peel off a triangular square with largest variable $x_j$ by dividing its mixed coefficients by twice its $x_j^2$ coefficient, and subtract it from the span. Substitution of the recovered unit triangular $L$ yields the coefficient matrix on $y_i^2$ with $y=Lx$. A triangular square root $H$ is oriented by one moment. The recovered frames differ from the generating ones but reproduce the entire packet. With $Y=\prod y_i$ the exact values are

| $\det L$ | $\det H$ | $\Lambda_\gamma(Y)$ | $\Lambda_\gamma(J_G)$ in the recovered frame | Comparison scalar | Product |
|---:|---:|---:|---:|---:|---:|
|1|−12|$-1/576$|$-4/9$|576|−256|

All 36 quadratic monomial squares vanish on the Fermat quotient. Under the input shear six of them in the original coordinates survive, all pairs from $1,3,5,7$. In the recovered frame fix $g=y_0y_1+y_2y_3$ and $N=y_4y_5y_6y_7$. Then $D\mathcal P_N(g^2)=-6\Lambda_\gamma(Y)=1/96$.

For an independent pole reduction write $h=\sum c_i y_i^2$, $z=A^{-1}c$, now with $A=H^t H$. In $N g^2 h^2$ the two pure squares have zero period by flipping $y_0$, fixing the cycle and negating the volume form. For a mixed term,
$$
 Yh^2=\sum_i F_{y_i}\frac{z_i}{4}(Y/y_i)h,\qquad
 \sum_i\partial_{y_i}\left(\frac{z_i}{4}(Y/y_i)h\right)
   =\tfrac12(c^t z)Y .
$$
Divide the divergence by four to reduce pole five to four, then apply the factor twelve from the second derivative and two from the mixed term. Polarizing the resulting 36 readings gives a matrix whose product with $A$ is the identity. The archive keeps the readings and both matrices. This independent reduction uses $A$ as part of the polynomial, so it checks the identity, without providing a cheaper hidden-matrix query procedure.

**Two rival rules.** Shear $H$ on the left by $I+e_0e_1^t$. The determinant, marked moments in this degree and annihilator agree. The ambient polynomial changes. The old $c=H^t(e_0+i e_1)$ now has dual value $1-2i$, so the old first-order permission fails. Reversing the last row of $H$ keeps the polynomial and support form but negates the moments. On the Fermat family, continuing $a x_0^{2m}+\sum_{j>0}x_j^{2m}$ around $a=0$ changes the sign of $\sqrt a\,x_0^m$. A chosen tangent equation away from coordinate zero can return unchanged while the rulings switch. This last motion tests the cost of the missing sign in [marked monodromy](campaign61_meridian.md).
