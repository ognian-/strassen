# LXI · Signed return maps and an orientation shared by two motions

[Overview](campaign61_strata.md) · [Prediction](sixtyone/strata.md) · [Transport verifier](sixtyone/strata_join.py) · [Replay](../artifacts/campaign61/strata_join.json)

## The native 318 pilot

Use [Theory 318 §§1–5](file:///home/ogi-agent/poly_complex/poly_complex/theory318-hodge.md) with $B=\mathbb Q(\zeta_8)$, $h=\zeta_8-\zeta_8^3$, $h^2=2$, $s=7ih/4$, $c^2=9ih/4$, $\gamma^2=8c/3$, $L=B(\gamma)$. The generator $\sigma:\gamma\mapsto i\gamma$ negates $c$. Here $\gamma^4=16ih$ and $ih$ is nonsquare in $B$ since $i$ is a square and $\pm h$ have negative norm from $\mathbb Q(h)$. Thus $L/B$ is cyclic of order four by adjoining a fourth root in a field containing $i$. The base curve and the two cubic maps are those of [the moving graph](campaign61_strata_motion.md), now at the displayed parameter. Pass from each cubic to the fixed quartic by
$$
      k=8/3,\quad T=X+kc,\quad
      q=\frac{Y}{h\gamma T},\qquad R=\frac{T^2+k^2c^2}{2\gamma^2 T},
      \qquad R^2=1+q^4 .
$$
Let these two composites be $E_+,E_-$. Interchange $x,y$ on the source by $\tau$. The coordinate $v$ stays put and $W$ changes sign. In the two new cubic coordinates the resulting maps agree with the **opposite** old channels followed by $(X,Y)\mapsto(-X,+iY)$ and $(X,Y)\mapsto(-X,-iY)$ respectively. Thus
$$
            E_+^\sigma\tau=(-q_-,R_-),\qquad
            E_-^\sigma\tau=(q_+,R_+).
$$
Here $q_\pm$ mean the final quartic readings. The formulas follow by substituting $T\mapsto -T$, $\gamma\mapsto i\gamma$. The archived finite reductions check the cubic and quartic equations, both signs and the two wrong-return controls at ordinary points with all denominators invertible.

The source swap induces the hyperelliptic involution on the $v,W$ quotient and acts as minus one on its $H^1$ by the differential basis. Negating the final $q$ acts as minus one by $dq/R$. The induced columns on the two pulled-back channels therefore form
$$
             J=\begin{pmatrix}0&-1\\1&0\end{pmatrix},\qquad J^2=-I.
$$
This distinguishes an ordered period frame from its two image lines. It also checks the geometric reason for the signs in the [moving projector](campaign61_strata_motion.md), where the additional involution comes from changing $v$ to $iv$.

For the next step retain the source-image theorem, pointed elliptic projectors and nonzero native Gram of Theory 318 §§4–5 as **historical hypotheses**. They concern a different surface sector with characters $(2,2,2,2),(6,6,6,6)$ and its conjugate channels. The earlier product resolutions and that entire comparison are not rerun here. In the ordered $++,+-,-+,--$ convention the native quotient is
$$
           M=\begin{pmatrix}1&0&0&-1\\0&1&1&0\end{pmatrix}.
$$
Directly $M(J\otimes J)=-M$. Replacing $J$ by the unsigned swap would give $\operatorname{diag}(-1,1)M$, suggesting a spurious fixed line. In characteristic two the two signs agree. Over the integers the sum of the two eigensublattices on the tensor square has index four, since each paired exchange has determinant two in its eigenbasis. The mod-two norm has rank two. Substituting unmarked eigenspaces loses two directions in this test, just as a rational splitting misses two units at three in the [K3 norm](campaign61_strata_kummer.md).

On the pilot, rational cycle trace divided by two suffices over $B(c)$ since $\sigma^2$ acts trivially on the native classes. No nonzero class of that plane comes from a rational cycle over $B$. Indeed pairing such a cycle with either channel has to be unchanged under $\sigma$ and to change sign, contradicting the nondegenerate Gram. This is a statement about classes of conjugate cycles and the stated intermediate field.

## Return to the universal octonionic planes

Take the actual complex **sixfold** over $\mathbb G_m$
$$
                     X_t\colon t x_0^{2m}+\sum_{j=1}^7 x_j^{2m}=0 .
$$
Over the double cover $a^2=t$, map to the standard quadric by $(a x_0^m,x_1^m,\ldots,x_7^m)$. Use the [two moving planes](campaign61_spinorplanes.md) at the null label $e_1+i e_2$ in the imaginary octonions. This label is fixed by the coordinate reflection $R$ negating the real slot. Since $R$ is minus octonionic conjugation, it exchanges the two planes exactly. Thus the deck involution exchanges their actual pulled-back cycles $Z_+,Z_-$, not only their projective marks. Both are flat on the cover by finite flat pullback. With $H=h^3$ now and the [spinor normalization](campaign61_spinorsigns.md),
$$
 Z_++Z_-=m^3H,\qquad
 u_m=(Z_+-Z_-)/\gcd(2,m^3)
$$
is the indivisible signed class in its rational direction. Each individual ruling extends over the double cover. The unsigned sum descends to the punctured line. The primitive signed class returns with a minus sign and hence cannot be a relative class there. A local test ignoring the return loop misses this. The central value of $m$ alone cannot tell which outcome occurs.

Now take $X_t^{(m)}\times X_t^{(n)}$ sharing the same parameter and cover. Both orientations are exchanged on return. The product class $u_m\boxtimes u_n$ is invariant. Charge integral coefficients in the menu consisting of $H\boxtimes H$ and the traces of products built on the cover from $H,Z_+$ on each factor. Its exact least positive multiplier is
$$
          \begin{cases}
           1& m\ \text{or}\ n\ \text{odd},\\
           2& m,n\ \text{both even}.
          \end{cases}
$$
Indeed when $m$ is odd trace $Z_+\boxtimes u_n$, and interchange factors when needed. For even $m$ the change from $(H,Z_+)$ to $(H,u_m)$ is integral unimodular, with the involution acting as $\operatorname{diag}(1,-1)$. If both are even every trace therefore has even coefficient on $u_m\boxtimes u_n$, and tracing that product attains two. The constant summand cannot help. This proof also permits arbitrary integral combinations before tracing. With independent base parameters a loop in only one factor negates the same product and blocks even rational descent.

The [144 exact checks](../artifacts/campaign61/strata_join.json) use the two original integral coordinates, compute the Smith valuations before and after adjoining the target and test the independent loop on the same vector. This is a relative example where **synchronization** can make two undescending choices jointly usable, and saturation can still leave one bit of cost. The index statement concerns the trace menu, not all algebraic cycles on the product. A next test is a common incidence correspondence on the two quadric covers, trying to realize the even-even missing class by a new invariant family in the way [a change of plane partition](campaign61_strata_planes.md) solved the other index-two problem.
