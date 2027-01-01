# Two determinantal sections with six nodes each

[Results](campaign61_scroll.md) · [Earlier exclusions](campaign61_scroll_negative.md) · [Cyclic chart](campaign61_scroll_graph.md) · [Actual periods](campaign61_scroll_period.md)

We need a surface on
\[
  Y=\{K(y)+w^3=0\}\subset\mathbb P^5,\qquad K(y)=\sum_{i\bmod 5} y_i^2 y_{i+1}.
\]
It is smooth. A simultaneous zero of the partials has $w=0$ and $2y_i y_{i+1}=-y_{i-1}^2$. A zero propagates and a nonzero product would require $1=-32$.

## Changing the order of the symmetry

The [before and after record](sixtyone/scroll.md) matters. The first independent construction attempt gave three exclusions. [Favero and Kelly §4.3](https://arxiv.org/pdf/2609.12759v2#page=25) obtain existence using the family and its span. I found no explicit scroll matrix there. Compare [Billi, Grossi and Marquand §4](https://arxiv.org/pdf/2501.03869#page=10). The next attempt used the group generator pattern of [Fisher, p.16](https://www.dpmms.cam.ac.uk/~taf1000/papers/congr7and11.pdf#page=16) to select a different symmetry. The following construction and tests do not require a classification of the automorphism group or of the scrolls.

Put $\xi=e^{2\pi i/33}$, $E=\mathbb Q(\xi)$, $T=\xi^3$, $\eta=-\xi^{22}$, $U=(1,3,9,5,4)$, $G=1+2\sum_{u\in U}T^u=i\sqrt{11}$. Use
\[
 R_{ij}=\frac{(T^{U_iU_j}-T^{-U_iU_j})T^{3U_j^2}}{G}.
\]
For $j=0,1,-1,2,-2$ in that order, form the column $\sum_{n=0}^5 G^5\eta^{-jn} R^n e_0$ and divide by the positive gcd of its integer coordinates in powers $0,\ldots,19$ of $\xi$. Denote the resulting matrix by $M$. The [eigenbasis computation](sixtyone/scroll_basis.py) checks these columns have eigenvalues $\eta^j$ and records [all their coefficients](../artifacts/campaign61/scroll_basis.json) as pairs of an ascending numerator list and a denominator. The exponents 3 and 8 in place of 3 both passed the six-step basis test. The rest of the study uses 3.

Set $y=M(x,a,A,b,B)^{\mathsf T}$. Expansion gives
\[
 K=\kappa x^3+u x a A+v x b B + r b A^2+s B a^2+p b^3+q B^3,\qquad
 \frac{u^2v}{4rs\kappa}=-12,\quad \frac{u^2pq}{rsv^2}=-\frac{11}9.
\]
Every coefficient is nonzero. The seven monomials all have weight zero mod six, so $R$ preserves $K$. Here and below $a$ and $u$ inside the determinant calculation are local symbols distinct from the six-entry character and the Betti parameter.

## The two sections

Fix $\epsilon=\pm1$ and choose
\[
 c=-u/2,\quad C^2=-q/s,\quad CD=\epsilon Gv/(3u),\quad
 L=\frac{v+uCD}{rs},\qquad \theta^3=-\kappa-Lc^2=\kappa(11+4\epsilon G).
\]
Then $D^2=-p/r$. On the hyperplane $w=\theta x$ the equation $K+w^3$ is the determinant of
\[
 \begin{pmatrix}
 rb&cx&a+CB\\ cx&sB&A+Db\\ -a+CB&-A+Db&Lx
 \end{pmatrix}.
\]
The root choices are arbitrary for existence. The [absolute normalization](campaign61_scroll_period.md) fixes them for both signed tests. Changing $C,D$ to $-C,-D$ gives the transposed matrix up to changing the signs of its last row and column.

For calculations replace $(x,a,A,b,B,w)$ above by
\[
 (X/c,Ca,CA,b/r,B/s,\theta w/c)
\]
where the right hand symbols are now the normalized coordinates. Put
\[
 d=D/(Cr),\quad h=1/s,\quad \ell=L/(c C^2),\quad k=v/(crs C^2)=\ell+2dh,\qquad
 \rho=\kappa/(c^3 C^2),\quad \omega=\theta^3/(c^3 C^2)=-\ell-\rho .
\]
They belong to $E$. The [literal identity check](sixtyone/scroll_surface.py) gives
\[
 F=\frac{K+w_{\rm old}^3}{C^2}
 =\rho X^3+\omega w^3-2XaA+bA^2+Ba^2+kXbB-d^2b^3-h^2B^3
 =\det N+\omega(w^3-X^3)
\]
where
\[
 N=\begin{pmatrix}
 b&X&a+hB\\ X&B&A+db\\ -a+hB&-A+db&\ell X
 \end{pmatrix}.
\]
The surface $S_\epsilon$ is $w=X$ and the vanishing of the three minors of the first **two rows**. Equivalently
\[
 b=m^2g,\quad X=w=mng,\quad B=n^2g,\quad a=mz-hB,\quad A=nz-db .
\]
Indeed the three columns of the two-row matrix have a common direction $[m:n]$ and symmetry of its first square forces the first two multipliers to be $mg,ng$. The three columns cannot all vanish in projective space, so the direction is recovered regularly on the corresponding three open sets. This identifies the surface with the smooth scroll $\mathbb P(\mathcal O(2)\oplus\mathcal O(1))$. Its linear span is the hyperplane $w=X$. Projection forgetting $w$ is an isomorphism onto a cubic scroll in $\mathbb P^4$. Applying $R$ multiplies $a,A,b,B$ by $\eta,\eta^{-1},\eta^2,\eta^{-2}$ respectively. It exchanges the two choices of sign of $C$ at fixed $CD$, as follows from $\eta^3=-1$. The square $R^2$ preserves the surface.

## The singularities of the section and the class of the smooth surface

The singularities of $F|_{w=X}$ are
\[
 X=1,\quad b^3=h/d,\quad B=1/b,\quad a^2=b(dh-\ell),\quad A=a/b .
\]
Here are checks on exhaustiveness. At $X=0$, $Ba=bA=0$, $a^2=3h^2B^2,\ A^2=3d^2 b^2$, which leaves no point. At $X=1$, the equations in $a,A$ give $A=Ba,\ a=bA$. The case $a=A=0$ forces either $\ell=0$ or $k^3=27\ell d^2 h^2$, both excluded in the [coefficient tests](../artifacts/campaign61/scroll_surface.json). In the other case $bB=1$. The $X,B$ partials give the two displayed power equations. The remaining partial vanishes there. These four independent equations after eliminating the invertible factors have simple roots since $dh\ne\ell$. Their differentials lie in the span of the gradients of the affine first derivatives, using Euler's identity for the omitted derivative. Thus all six Hessians have rank four. At each point $N$ has rank one by substitution. The section has six ordinary nodes while the surface stays smooth.

Write $H$ for the hyperplane on the scroll and $f$ for a fiber. Then $H^2=3,\ Hf=1,\ f^2=0,\ K_S=-2H+f$ and $\int_S c_2(TS)=4$ by the projective bundle description. The tangent classes of the cubic in degrees one and two are $3H$ and $6H^2$. Consequently
\[
 [S]^2=\int_S c_2(N_{S/Y})=18+3H K_S+K_S^2-4=7,\qquad
 ([S]-H_Y^2)^2=7-6+3=4 .
\]
This gives a nonzero primitive integral class before any residue calculation. Its [graph pullback](campaign61_scroll_graph.md) has square $4\cdot33^4$. The [marked lattice](campaign61_scroll_lattice.md) distinguishes the two signs of $CD$ even though these squares coincide.
