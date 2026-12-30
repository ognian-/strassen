# First returns on a family of sextics recover a local Euler polynomial

[The missing two marks](segre.md#6-the-information-omitted-by-projectivizing) · [Degenerations and monodromy](polar_limits.md) · [Global statement](jacobian.md) · [Program](polar.py)

This uses two orders of observation. First keep the scale of the six additive readings, having fixed their projective class. Then record the counts by scale over a finite field, with and without the order of the two remaining marks. **A first return of period two detects exactly the singular values away from the boundary. Ordered and unordered counts recover the two square operations from the same family.** Keeping one pole fixes the remaining sign.

## 1. The fibre with scale retained

Work first in characteristic zero with a binary sextic $F$ with distinct roots, writing $f(z)=F(z,1)$. For ordered points $u,v$ of the projective line put $G=F(u)F(v)$ and $\Delta=[u,v]^2$. The [marked chart](segre.md#6-the-information-omitted-by-projectivizing) gives
\[
           G=\kappa\Delta^3,\qquad \kappa=\tau^{-2}.                    \tag{1}
\]
Here $x=\tau X$ for the fixed reference brackets. Conversely away from the diagonal and the branch points put $w=(u-v)^3/\tau$ and $d'=f(v)/w$ in a finite chart. This recovers the marked triple system rationally. The ordered equation has bidegree $(6,6)$. Forgetting order gives a degree-six curve in the plane of binary quadratics. On that plane $G$ is the product of six lines tangent to the discriminant conic $\Delta=0$. Swapping the two points at *fixed* $\tau$ corresponds to $t\mapsto-1/t$. Inversion alone reverses $\tau$.

For finite nonzero $\kappa$ the ordered curve has six persistent ordinary nodes at $(r_i,r_i)$, with the two coordinate axes as tangent lines. The plane curve is smooth there. Indeed locally $G=(x^2-\Delta/4)H(x,\Delta)$ with $H(0,0)\ne0$, for $x=(u+v)/2-r_i$. The two branches upstairs are exchanged by the swap. There are no other diagonal or branch points. Thus when the off-diagonal part is smooth, the genera of the normalizations are **19 and 10**, with a free double cover between them. To see irreducibility upstairs, a decomposition of bidegrees $(a,b),(6-a,6-b)$ needs intersection $6(a+b)-2ab$, accommodated only at the six nodes. There can be no vertical or horizontal factor of (1). For $1\le a,b\le5$ the intersection is at least ten. The arithmetic genus upstairs is 25. Downstairs a smooth plane sextic has genus ten.

## 2. All nonzero finite exceptional values

The annihilator of $dF$ gives the intrinsic polar map
\[
       N=[-F_Y:F_X],\qquad N(z)=z-6 f(z)/f'(z).
\]
Its degree is five since $F$ is squarefree. Differentiating $\log(G/\Delta^3)$ as a logarithmic differential in each variable gives the two critical equations
\[
             v=N(u),\qquad u=N(v),\qquad u\ne v.                      \tag{2}
\]
For example, the first numerator is $(u-v)f'(u)-6f(u)$. This calculation also works at infinity by changing chart. The two derivatives of the critical equations show the Hessian is nonsingular exactly when $N'(v)N'(u)\ne1$ in compatible local coordinates.

The degree-25 second iterate has 26 fixed points with multiplicity. The six fixed points of $N$ are the roots of $F$, each of multiplier $-5$, hence contribute once each to that count. Exactly twenty ordered points with multiplicity remain. They give ten unordered two-cycles with multiplicity, but may give fewer **values** of $\kappa$.

For $f=z^6-1$, $N=1/z^5$ and $N^2=z^{25}$. All cycles are simple. The orbit $0,\infty$ gives $-1$, the three cycles with $u^6=-1$ give $-1/16$, and the six with $u^6=\pm i$ give $1/4$. Continue the simple cycles under deformation. The derivative of $\log\kappa$ along $\dot F$ is
$\dot F(u)/F(u)+\dot F(v)/F(v)$
because the point derivatives vanish at a critical value. Binary sextics interpolate on four distinct points and distinct cycles are disjoint. Thus a perturbation outside finitely many hyperplanes separates all coincident values. Generically each of the ten distinct critical values gives one ordinary node downstairs and two extra upstairs. The same intersection argument with eight nodes still gives irreducibility. The genera drop to **9 and 17**, respectively.

[The modular check](../../../artifacts/campaign57_pilot/gln_polar.json) divides the homogeneous fixed-point equation of $N^2$ by $F$. It checks degree twenty, squarefreeness, and the degree of the minimum polynomial of $\kappa$ in this reduced algebra. The characteristic polynomial counts the ordered points over each value. The example with roots $(1,24,-24,12,-4,3)$ has ten distinct values modulo 107 and just seven modulo 101. In both tests all twenty points are distinct over the algebraic closure. The first reduction proves separation in characteristic zero for this particular example.

## 3. Ordered and unordered local measurements

Now let $F$ be any squarefree binary sextic over $\mathbb F_q$, $q$ odd. This calculation needs no split branch assumption. The quadratic character at zero is zero. Let $D,D_2$ count nonbranch points of the projective line over the base field and its quadratic extension. Set
\[
 A=\sum_{\mathbb P^1(\mathbb F_q)}\chi(F),\qquad
 B=\sum_{\mathbb P^1(\mathbb F_{q^2})}\chi_2(F).
\]
These readings are independent of homogeneous representatives. The smooth hyperelliptic curve has $q+1+A$ points and the degree-four numerator of its zeta function is
\[
      1+A T+bT^2+qA T^3+q^2T^4,\qquad
          b=(A^2+B)/2 .                                               \tag{3}
\]
This follows from the trace formula at powers one and two and the reciprocal pairs, in the [geometric Frobenius convention](normalization.md). In particular $a=-A$ is the trace.

Let $Z_\kappa$ count rational unordered pairs with distinct nonbranch entries and $G/\Delta^3=\kappa$. Include conjugate pairs with no ordered rational lift. Let $T_\kappa$ be their signed sum weighted by $\chi(\Delta)$. Thus $Z_\kappa+T_\kappa$ counts ordered rational pairs. Use the actual open pairs **also at singular values**. Then
\[
 \begin{split}
 \sum_{\kappa\ne0}\chi(\kappa)Z_\kappa
      &= (A^2-B)/2=\operatorname{tr}(\mathrm{Sym}^2\mathrm{Frob}),\\
 D+\sum_{\kappa\ne0}\chi(\kappa)T_\kappa
      &= (A^2+B)/2=\operatorname{tr}(\wedge^2\mathrm{Frob}).
 \end{split}                                                         \tag{4}
\]
Indeed $\chi(\kappa)=\chi(G)\chi(\Delta)$. On distinct split pairs $\chi(G)$ sums to $(A^2-D)/2$. On nonsplit pairs the norm identity gives $(B-D)/2$, since each rational nonbranch point contributes one to $B$ and the remaining points come in pairs. This also explains why using only rationally ordered lifts for the unordered experiment gives the wrong answer.

## 4. Fewer data suffice

It suffices to have the totals $O,Z$ of the ordered and unordered open counts respectively over $\tau\in\mathbb F_q^\times$, using $\kappa=\tau^{-2}$. These are raw counts *before* logarithmic aggregation. The number of $\tau$ above $\kappa$ is $1+\chi(\kappa)$. Therefore
\[
       O=D^2-2D+A^2,\qquad
       Z=(D^2-2D+D_2)/2 + A^2-b.                                     \tag{5}
\]
Thus $A^2$ and $b$ are determined. When the branch orbit sizes are known no count over the quadratic extension is needed. $D_2$ is just $q^2+1$ minus the number of roots in orbits of size one or two. In the split model $D=q-5$ and $D_2=q^2-5$.

Fix the second point at a prescribed rational nonbranch pole $v$. The corresponding ordered total is
\[
                     O_v = D-2+\chi(F(v))A .                          \tag{6}
\]
The two missing units account for removing $u=v$ from both the ordinary count and the signed count. At infinity for a monic sextic one gets $D-2+A$. So one known mark resolves the sign. This is a fixed observation with a known local normalization. Arbitrary projective coordinates need not retain such a mark.

**Sharp sign failure.** Over $\mathbb F_{11}$ take the monic sextics with ordered roots
\[
           (0,1,2,3,4,6),\qquad (8,9,4,1,10,2).
\]
They are related by $g(z)=z^6 f(9+5/z)/7$ with $f(9)=7$ nonsquare. The projective matrix has determinant $-5$, whose cube is 7 in this field. Thus the scaling by $7^2$ in $G$ is exactly cancelled by the determinant to the sixth power in $\Delta^3$. **Every individual labelled $\kappa$ count, split and nonsplit, and every $\tau$ count agrees**, even after finite field extension. The bracket products agree too. Yet $a=-4$ and $4$. Both have $O=40,Z=80,b=6$, with the two marked readings $8,0$. This example concerns a specified affine measurement family on the sextics. It requires no choice of a particular torus point above every value of $\tau$.

At 17 the rational branch example of §2 gives $b=6$ and a direct count of **296** on the singular tangent quartic, agreeing with $1+17^2+b$. The [program](polar.py) enumerates projective representatives and checks the first two traces via independent quadratic characters. [The next comparison](jacobian.md) explains why one unmarked count at almost every prime has a different logical strength from a single local test.
