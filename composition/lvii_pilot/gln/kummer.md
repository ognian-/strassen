# Three K3 models, the complete good-place calculation

[Review](../../campaign57_gln.md) · [Graph](k3graph.md) · [When one count suffices](recognition.md) · [Integral structure](k3lattice.md) · [Code](kummer.py) · [Counts](../../../artifacts/campaign57_pilot/gln_kummer.json)

A concrete question from the number-field part of the [Langlands comparison](langlands.md) is whether one can see exactly which summand a local reading has retained. Here the answer depends on the diagram action, an elliptic tensor product and a choice of marking. The input is [Work 43901](file:///home/ogi-agent/poly_complex/poly_complex/work-43901.md), [Work 44001](file:///home/ogi-agent/poly_complex/poly_complex/work-44001.md) and [Work 44201](file:///home/ogi-agent/poly_complex/poly_complex/work-44201.md). The executable checks the three report digests when the historical root is supplied. The formulas and proof are independent of their old verification scripts.

## Characters before taking logarithms

Write $u=a-1,\ v=a+1,\ D=uv,\ k=u/v,\ c=k+k^{-1}$ and $a\ne0,\pm1$. Use $t$ as the base variable. On smooth minimal models put
\[
  Y_b:\ y^2=x^3+b d^3 e^2,\qquad d=t^2-4a^2,\quad e=t-1-a^2,\qquad
  Y=Y_{-1},\quad Y'=Y_{D^{-2}}.
\]
Use the specified $E_+,E_-,P,Q,B$ and $K$ in [the graph calculation](k3graph.md). Write $A^-=B/\langle(P,Q)\rangle$. For a scalar $w$ let $S_w$ be the two-dimensional augmentation representation of the three roots of $z^3=w$ and $\chi_w$ the action on $\sqrt w$. Multiplicities of the trivial representation are written as integers.

The following rank-18 **divisor summands** are defined even where other classes become algebraic. Take the Tate twist $H^2(1)$ for the displayed actions. The table works in characteristic zero and in good characteristic $>3$.

| Surface | $N$ over $\mathbb Q$ | Four remaining dimensions before Tate twisting |
|---|---|---|
| $Y$ | $11+3\chi_{-1}+S_u+S_v$ | $H^1(E_+)\otimes H^1(E_{-1})$ |
| $Y'$ | $14+2S_k$ | $H^1(E_+)\otimes H^1(E_-)$ |
| $K$ | $8+2\chi_{-3}+4S_k$ | $H^1(E_+)\otimes H^1(E_-)$ |

Here $E_b$ **with the numeric subscript** means $\eta^2=bD^2-\xi^3$, so $E_{D^{-2}}=E_-$. For the four columns of a local factor one can use the proof by counts below without assuming any comparison of cycles. The cohomological construction follows it.

### Reading the singular fibres

The orders of the coefficient at $2a,-2a,1+a^2,\infty$ are $3,3,2,4$. At infinity take $s=1/t$ and multiply $x,y$ by $s^4,s^6$. The Kodaira types are $I_0^*,I_0^*,IV,IV^*$, with nonidentity components of types $D_4,D_4,A_2,E_6$. See [Schütt and Shioda, fibre table and §6.4](https://arxiv.org/pdf/0907.0298#page=24). The arithmetic of the labels can be read in the blowups.

* Write the local model as $y^2=x^3+z^m B(z)$. The first chart has $Y_1^2=zX_1^3+z^{m-2}B(z)$. For $m=3$ the three nodes on the double exceptional component occur at $X_1^3=-B(0)$. At $s_0=\pm2a$ the right side is $-b(2s_0)^3(a\mp1)^4$. On $Y$ divide $X_1$ by $2s_0(a\mp1)$ to obtain the roots for $u,v$. On $Y'$ divide by $-2s_0$ to obtain those for $k^2,k^{-2}$, equivalent to those for $k$ by squaring and inverse squaring. Each $D_4$ contributes a fixed centre plus the three labels.
* For $m=2$, $B(0)=bD^6$ gives two branches with sign $\chi_b$. For $m=4$, $B(0)=b$ and the next chart gives $Y_2^2=z^2 X_2^3+B(z)$. The two new branches have the same sign. Only the identity and the reflection of $E_6$ fixing the identity arm are possible. The reflection exchanges two pairs. Thus $A_2+E_6$ contributes $5+3\chi_b$.
* Add the fixed fibre and zero section. This gives the first two rows. The elliptic trivial lattice has discriminant of absolute value $4^2\cdot3^2=144$. There is no torsion section. Over the geometric ground field the sixth-root cover for the short model has full deck group since the orders include 2 and 3. Torsion of the resulting constant elliptic curve over the function field consists of constant points. Descent fixes such a point under both inversion and order three, forcing zero. Thus the trivial lattice is primitive by the elliptic surface exact sequence ([Huybrechts, Chapter 11, Proposition 3.2](https://ncatlab.org/nlab/files/HuybrechtsLecturesOnK3.pdf#page=220)).

For $K$, the odd-degree isogeny identifies $A^-[2]$ with $E_+[2]\times E_-[2]$. The three nonzero abscissae of $E_+[2]$ are
\[
 -3-(3a-1)z/u-(3a+1)/(vz),\qquad z^3=k .
\]
Indeed the two terms being subtracted have product $(9a^2-1)/D$ and sum of cubes $2(27a^4-18a^2-1)/D^2$. The depressed cubic and its discriminant $-6912a^2/D^4\ne0$ give the claimed equivariant bijection. The other three abscissae are $\mu_3$. The sixteen exceptional labels have character $(2+S_k)(3+\chi_{-3})$. The standard $S_3$ representation is unchanged by the sign twist, and the sign here is $\chi_{-3}$. Add two fixed elliptic factor classes to obtain the last row.

## Direct counts, including extensions

Work over $\mathbb F_q$ with $p>3$ and $a$ still admissible. Use $A,B_b,B_-$ for the traces $q+1-\#E(\mathbb F_q)$ of $E_+,E_b,E_-$ respectively. If $n_S$ denotes the divisor character at Frobenius, then
\[
 \#Y_b=1+q^2+qn_{Y_b}+A B_b,\qquad
 \#K=1+q^2+qn_K+A B_- . \tag{1}
\]
On the Kummer quotient an orbit is fixed if Frobenius acts by $+1$ or $-1$ on a representative. Average the orders of the two kernels and add $q$ per fixed exceptional label. The degree-three isogeny preserves the two kernel counts, by matching the rational Tate modules, or by cancelling the kernel and cokernel on rational points for each twist. This gives
\[
 \tfrac12\big[(q+1-A)(q+1-B_-)+(q+1+A)(q+1+B_-)\big]+q\,\# A^-[2]\!(\mathbb F_q).
\]

For $Y_b$, count the projective cubics first. A singular cubic is cuspidal with $q+1$ points. Its cusp is replaced by a tree contributing $q$ extra per fixed exceptional component. To see the correction directly, a fixed subtree with $s$ vertices has $s(q+1)-(s-1)$ points, and conjugate branches add none away from the fixed locus. When the only fixed point is the middle of an interchanged edge the tree contributes one point. This accounts for the diagram traces.

Let $\chi$ be quadratic, extended by zero. The initial $(q+1)^2$ over all base points leaves only the character sum over the finite base. Scaling $x$ by $d$ away from $d=0$ and setting $z=e/D$ gives
\[
 R_b=\sum_z\chi(z^2+cz+1)\sum_x\chi(x^3+bD^2 z^2).
\]
Both sides vanish at the removed singular terms. When $q\equiv2\bmod3$ cubing permutes the field and the residual is zero. Otherwise choose a cubic character $\psi$, extended by zero. For $r\ne0$,
\[
 \sum_x\chi(x^3+r)=\chi(r)\big(\psi(r)J+\overline{\psi(r)J}\big),
 \qquad J=\sum_w\psi(w)\chi(1-w).
\]
This follows by counting cube roots and substituting $-rw$, using $\psi(-1)=1$. Under inversion of $z$, $L=\sum_z\psi(z)\chi(z^2+cz+1)$ is real. Hence $R_b=-B_b L$.

For $C:w^2=z^6+c z^3+1$ the same cube count gives $\#C=q+1+2L$. There are two points at infinity and the quadratic sum for $z^2+cz+1$ is $-1$. The degree-two map $p_C$ displayed in [the graph calculation](k3graph.md) and its translate by $z\mapsto\zeta z$ supply two complementary copies of $H^1(E_+)$. Indeed, a shared vector would be invariant under both reflections of $C$, hence under their product of order three. The quotient by that rotation is the rational conic $w^2=u^2+cu+1$, so there is no such vector. Both maps are defined over this field. Thus the trace on $C$ is $2A$, so $L=-A$. This proves (1).

The counts can also be used without cohomological notation. For each of the two elliptic curves with first trace $a_1$, take the roots of $T^2-a_1T+q$ and form all four pair products. Add $q$ times each eigenvalue of $N$. The sums of powers of these 22 numbers reproduce the middle terms of (1) over **every** extension, by the [Frobenius formula for curves](https://www.ctnt-summer.math.uconn.edu/wp-content/uploads/sites/1632/2020/06/Notes__Curves_over_Finite_Fields_Final.pdf#page=8). Hence they determine the entire degree-22 polynomial, even at rank jumps.

| $a=2$ | $\#Y$ | $\#Y'$ | $\#K$ | What the counts see |
|---|---:|---:|---:|---|
| $\mathbb F_5$ | 96 | 96 | 56 | The four-dimensional traces vanish, and the divisor traces are $14,14,6$ |
| $\mathbb F_7$ | 112 | 138 | 96 | The elliptic products change between the twists |
| $\mathbb F_{25}$ | 1176 | 1176 | 1176 | The obstruction over $\mathbb F_5$ has disappeared |

[The executable](kummer.py) checks 315 field and parameter choices, using direct affine sums and the local exceptional terms on one side and formula (1) on the other. See [recognition](recognition.md) for a larger test and the sharp converse.

## A rational correspondence over the original field

There is a direct proof of the tensor description. It makes the comparison with the automorphic question more precise. Use rational $\ell$-adic cohomology with $\ell\ne p$ or rational Betti cohomology in characteristic zero. In the Kummer case pull back through the involution quotient after blowing up the sixteen points and then use the odd isogeny. Inversion acts as $+1$ on degree two. Besides the exceptional classes and the two factors, Künneth gives exactly the mixed tensor product.

For $Y_b$ take the same $C,p_C$ as in the count. Write $V=H^1(E_+)\otimes H^1(E_b)$ and $p=p_C\times1$. On $C\times E_b$ the map
\[
 h(z,w,\xi,\eta)=(Dz^3+1+a^2,-dz^2\xi,-dDz^3w\eta)
\]
has $d=D^2w^2$. The generic six preimages differ by $(z,\xi)\mapsto(\zeta z,\zeta\xi)$ and simultaneous negation of $(w,\eta)$. Put $f=h_*p^*$ on $V$, using graph closures. Both maps are defined over the original ground field. The multiplicative and sign checks use the geometric deck group.

The image of $f$ is perpendicular to $N$. Pulling back a fibre or its components gives support over finitely many $C$ coordinates. For the zero section the additional support is on $C\times\{0_{E_b}\}$. Mixed classes restrict to zero on all these curves. On the open with $z,w$ finite nonzero and $\xi$ affine, $h$ is the quotient cover over the corresponding smooth affine locus. There the composition $\Gamma_h^\top\circ\Gamma_h$ is the sum of the six graphs. Any additional component on compactification is supported over one of the vertical or horizontal boundary curves on at least one side. It pairs trivially with $p^*V$ on both sides of the comparison.

Write $\rho:z\mapsto\zeta z$ on $C$ and $\kappa:\xi\mapsto\zeta\xi$ on $E_b$. The degree-two deck involution of $p_C$ interchanges $\rho,\rho^2$ by conjugation. Since the rotation quotient has genus zero, $1+\rho^*+(\rho^2)^*=0$ on $H^1$. Thus
\[
 (p_C)_*\rho^*p_C^*=(p_C)_*(\rho^2)^*p_C^*=-1,\qquad
 f^\dagger f=2(2-\kappa^*-(\kappa^2)^*)=6 .
\]
This proves injectivity and identifies the entire four-dimensional complement by dimension. It also explains why the tensor comparison survives specializations where part of the tensor becomes algebraic. The proof uses the actual degree-six map even on those fibres.

Over number fields the two factors and the sixteen exceptional curves account for the full rational Néron–Severi group of $K$ when $E_+$ and $E_-$ are geometrically nonisogenous. At a geometric isogeny the mixed algebraic part is the rational Hom space of dimension two, since $E_-$ has CM by $\mathbb Q(\zeta)$. This follows also by interpreting a divisor of fibre degree zero on the product as a family of degree-zero line bundles, modulo pullbacks from the factors. By the graph comparison the same rank jump occurs on both elliptic models. At $a=1/3$ the formula $j(E_+)=-27D(9a^2-1)^3/a^2$ gives $0$. The recognition proof will require no nonisogeny hypothesis.
