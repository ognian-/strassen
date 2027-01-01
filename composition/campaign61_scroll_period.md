# The absolute period of a marked scroll

[Results](campaign61_scroll.md) · [Surface coordinates](campaign61_scroll_surface.md) · [Graph](campaign61_scroll_graph.md) · [Pham convention](campaign61_orbit_arithmetic.md) · [Lattice](campaign61_scroll_lattice.md)

There are two distinct ambiguities here. The class of a scroll in the rational span does not specify which rational vector it realizes. Also a table of pairings with residue forms is dual to the table of its coefficients. Confusing the tables or forgetting the sign would preserve several earlier tests.

## Fixing signs before using the three-open cover

The [split quadric audit](campaign61_spinorsigns.md) separates the grading, the marking and the sign. Here the producer is the two-row scroll itself. We need no inference from an ungraded determinant to a Chern class. For its inclusion $i:S\hookrightarrow Y$, even if expressed via the sheaf $i_*\mathcal O_S$, the codimension-two component is $[S]$ by the degree-zero term of $i_*(\operatorname{td}(N)^{-1})$. All subsequent computations integrate over the smooth oriented surface. Neither a matrix factorization normalization on the cyclic cubic nor a choice of spinor shift enters.

Take the Euler form $\Omega$ with the coordinate order displayed and residue given by dividing the positive tube integral by $2\pi i$. Use the [Carlson–Griffiths formula in Villaflor Loyola (5),(6), and Proposition 4.1](https://arxiv.org/pdf/1812.03964#page=7). For a cubic fourfold the middle component of $\mathrm{Res}(P\Omega/F^3)$ on three derivative opens of indices $I$ is
\[
 \frac{P\,\Omega_I}{2\prod_{i\in I}\partial_i F}.
\]
Contract in increasing order for the listed triple. In our normalized order $(X,a,A,b,B,w)$ use indices $(3,4,5)$. The sign on the complementary Euler form of $(X,a,A)$ is $(-1)^{3+4+5+6}=+1$. The standard projective two-plane class $\Omega/(u_0u_1u_2)$ on its three opens has trace $-(2\pi i)^2$.

For a separate calibration take the plane $y_{2i}=-y_{2i+1}$ in the Fermat cubic and the test $P=y_1y_3y_5$. Choose the partials at $(0,2,4)$, again with positive contraction sign, and coordinates $u_i=y_{2i+1}$. On it $\partial_{2i}F=3u_i^2$, so the trace divided by $(2\pi i)^2$ is $-1/54$. This fixes both the factorial and the sign for this convention.

## A trace in a forty-dimensional polynomial space

The three partials of the normalized cubic restrict to
\[
  Q=(A^2-3d^2 b^2+kXB,\ a^2-3h^2B^2+kXb,\ 3\omega w^2).
\]
They have no common zero. At $w=0$ the directrix gives $(A^2,a^2)$ in the first two slots, the fiber $m=0$ gives $(A^2,-2h^2 B^2)$ and $n=0$ gives $(-2d^2 b^2,a^2)$. The map to $\mathbb P^2$ by $Q$ is finite since $2H$ is ample and has degree as a map $(2H)^2=12$.

On $m=g=1$ write $t=n$ and retain $z$. The surface coordinates are
\[
 X=w=t,\qquad b=1,\quad B=t^2,\quad a=z-h t^2,\quad A=tz-d .
\]
For a triple of functions $f$ let $J(f)$ have value the determinant with rows $f,\partial_t f,\partial_z f$. Then $\Omega_{345}=J(X,a,A)\,dt\wedge dz=-(ht^3+tz+d)\,dt\wedge dz$.

On this chart the sections of $K_S+lH$ have basis $t^i z^j\,dt\wedge dz$ in the $b^l$ frame, where
\[
 0\le j\le l-2,\qquad 0\le i\le 2l-3-j .
\]
The fiber infinity accounts for the first bound. On $n\ne0$ the new coordinates are $1/t,z/t$, the canonical transition has factor $-t^{-3}$, and the frame changes by $t^{2l}$, giving the second bound. Thus the relevant space at $l=6$ has dimension 40. Multiplying the 15 sections at $l=4$ by each of the three $Q_i$ gives rank **39** in both [exact reductions](sixtyone/scroll_period.py). The remaining monomial for the chosen elimination order is 1. The determinant $J(Q)$ is nonzero modulo these relations. Indeed its quotient by $Q_0 Q_1 Q_2$ pulls back the plane class, of trace $-12(2\pi i)^2$, while multiples of any $Q_i$ give Čech coboundaries. Define
\[
 \lambda(f)=\frac{[f]}{[J(Q)]}
\]
in this one-dimensional quotient. For a normalized cubic numerator $P$ the required trace divided by $(2\pi i)^2$ is therefore $-6\lambda(P J(X,a,A))$. This trace method applies to the actual scroll without a complete-intersection assumption.

## The twenty coordinates, with their roots

Let $t$ now denote a unit mod 33 and use the [chart labels](campaign61_scroll_graph.md). Let $\omega_{Y,t}$ have numerator $y^{d(t)-\mathbf1}$ with $y_5=w$ in the **original** coordinates. After the linear substitution defining $F$, remove a factor $\theta$ from the $w$ entry if present and expand this product as $E_t+C O_t$ using $U=C^2$. The pulled Euler form and denominator together contribute
\[
 \frac{\det M\cdot\theta}{r s c^2 C^4},
\]
since the numerator determinant contains $C^2$ and the cubed denominator $C^6$. The [two sets of twenty traces](../artifacts/campaign61/scroll_period.json) verify $\lambda(E_t J(X,a,A))=0$ everywhere, with
\[
 \begin{aligned}
 T_t&=\frac{-6\det M}{r s c^2 U^2}\lambda(O_tJ(X,a,A))\in E^\times,\\
 P_t&=\frac{\int_{S_\epsilon}\omega_{Y,t}}{(2\pi i)^2}
     =C\theta^{1+[t\equiv1\bmod3]} T_t .
 \end{aligned}
\]
Thus transposing, or changing the simultaneous signs of $C,D$, negates the primitive class. Merely measuring the two squares or the hyperplane would lose this sign.

On $X$ write $\omega_t$ for the monomial residues and $\beta_\epsilon=\sum c_t\omega_t$. The primitive comparison gives $\Gamma^*\omega_{Y,t}=\delta\omega_t$ and multiplies pairings by $\delta$. Hence $\langle\beta_\epsilon,\omega_t\rangle_X=(2\pi i)^2 P_t$. Only complements pair. By [Villaflor Loyola, Proposition 6.1](https://arxiv.org/pdf/1812.03964#page=15),
\[
 \langle\omega_t,\omega_{-t}\rangle_X=-\frac{(2\pi i)^4}{4\cdot33^5},\qquad
 (2\pi i)^2 c_t=-4\cdot33^5 P_{-t}.
\]
Indeed the complementary product is $\prod x_i^{31}$, the Hessian determinant divided by $(33\cdot32)^6$. These calculations check the complementary index, sign and scale independently of the group comparison.

## Matching the Pham marking absolutely

Use the positive number $b_0$ called $b$ in [the Pham calculation (3)](campaign61_orbit_arithmetic.md). Put
\[
 r_1=6+\sqrt{33},\quad r_2=6-\sqrt{33},\quad
 b_0^2=3r_2\sqrt[3]{11}/\sqrt{33},\qquad \sqrt{33}=-G(2\eta-1).
\]
Here is an exact root specification. Write $V=\theta^3$. For the plus family use $W_+$ with ascending coefficients in $\xi$ equal to
\[
 \tfrac19(-80,86,44,-127,116,127,-91,46,84,-60,30,-88,-47,112,-122,-62,155,10,-61,126).
\]
Use $W_-=(5-G)W_+/6$ for the other. The [exact identity tests](sixtyone/scroll_normal.py) reduce
\[
 W_\epsilon^6 b_0^6=U^3 V^2
\]
in $E$ for the respective $U,V$. Thus the choices
\[
 C=\frac{W_\epsilon^3 b_0^3}{UV},\qquad
 \theta=\frac{UV}{W_\epsilon^2 b_0^2}
\]
satisfy all required equations, with $C\theta=W_\epsilon b_0$ and $D$ determined by $CD$. This is a degree-six field over $E$. In detail, $b_0^2$ generates the cubic extension by $\sqrt[3]{11}$, since the nonnormal real cubic cannot lie in the abelian field $E$. An automorphism of $E$ reversing $\sqrt{33}$ extends by fixing the cube root and preserves reality. It sends $b_0^2$ to a negative number. Thus $b_0$ does not lie in that cubic extension. In particular $C,D\notin E$. Conversely a defining field over $E$ for this marked scroll recovers $\theta$ from its span and $C$ from the fiber with $b=x=0$ in the original eigenbasis, where $a=-CB$ and $B$ is generically nonzero. Its field of definition over $E$ is therefore exactly $E(b_0)$.

Write $p(t)=1$ for squares mod eleven and 0 otherwise. Solving (3) for the element $u\in E$ which parametrizes the rational vector gives
\[
 \sigma_t(u)=
 \begin{cases}
 -6W_\epsilon T_{-t}/r_1^{p(t)} & t\equiv1\bmod3,\\
 2UV T_{-t}/(W_\epsilon r_2^{p(t)}) &t\equiv2\bmod3 .
 \end{cases}
\]
Choosing $t=1$ gives $u_\epsilon$. Substitution of every other unit into the expression at 1 via $\xi\mapsto\xi^t$ agrees **exactly** with this formula. The [coordinates and recipes](../artifacts/campaign61/scroll_normal.json) are used in the [integral return test](campaign61_scroll_lattice.md). Neither the degree of the field alone nor the nonvanishing of the projections would have supplied the absolute marking.
