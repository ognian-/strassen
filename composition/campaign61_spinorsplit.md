# One marked plane, an unknown clock and the exact order of the jet

[Forecast](sixtyone/spinor.md#split-complex-receiver) · [Real reconstruction](campaign61_spinorplanes.md#reconstructing-the-product-and-pricing-the-missing-jet) · [Exact verifier](sixtyone/spinorsplit.py) · [Shears and actual coefficients](../artifacts/campaign61/spinorsplit.json)

The real structure in the one-point result is material. Keep the unit, the nondegenerate symmetric bilinear metric, and two marked pure null vectors
\[
           u=a+i b,\qquad v=a-i b,\qquad \langle u,v\rangle=2
\]
with $a,b$ orthonormal. Compare real orthogonal transports with $a,b$ real against arbitrary **complex orthogonal** transports. Both fix the unit. Observe the left plane along
\[
              c(t)=u+t-\tfrac14 t^2 v .
\]
This is a null arc. Allow an unknown local time change $t=\lambda z^k+\cdots$, $\lambda\ne0$, keeping its origin and the labels.

| Unknown multiplication | First sufficient order of the plane jet in $z$ |
|---|---:|
| Real transport, then complexified | $k$ |
| Complex transport | $2k$ |

Already for $k=1$ the first-order receiver over the real form has a strictly lower charge. Over the complex numbers one may replace the second coefficient by a single additional left plane at $v$ and retain only the scalar normal reading from the [paired-plane result](campaign61_spinorplanes.md#the-derivative-is-the-lost-scalar). Conversely one can forget $v$ if time is calibrated. Forgetting both can fail on the **whole unparametrized curve**.

## The graph coefficient predicts two operators

Put $U=L_u$, $B=L_v$, $V=\operatorname{im}U=\ker U$. Polarization gives $U B+B U=-4I$. On $V$ put $A=-B|_V/4$. Thus $U A=I_V$ and $BA=0$. The plane at $c(t)$ has the exact frame
\[
                 (U+t I-t^2 B/4) A x=x+t A x,\qquad x\in V .
\]
Use any fixed linear complement $D$ of the observed $V$ and write $A=S+K$ with $S:V\to V$ and $K:V\to D$. In this chart the graph is
\[
                 Y(t)=tK(I+tS)^{-1}
                     =tK-t^2KS+O(t^3).
\]
Here $K$ is invertible, since $U K=I_V$. Denote by $P$ the projection onto $D$ along $V$. If the time is calibrated, then from the first coefficient $U=K^{-1}P$. On the real model its real and imaginary parts are precisely $L_a,L_b$, which reconstruct the whole product by the [quaternion-complement argument](campaign61_spinorplanes.md#reconstructing-the-product-and-pricing-the-missing-jet). The planes alone fail by the rotation there.

Over the complex field, the second coefficient determines $S$. Knowing $A$ now gives
\[
                 B=-4 A(I-AU).
\]
Indeed $I-AU$ projects to $V$ with kernel $\operatorname{im}A=\ker B$. In particular the unobserved complementary input $v$ can be read off as $B1$ when the time is known. The two operators give $L_a,L_b$ by sum and difference, including when $a,b$ are complex. The quaternion and complementary formulas still hold over the complexification. They use orthonormality, alternativity and the Clifford identity. Equivalently their polynomial identities on real orthonormal pairs extend to complex pairs by density. The quaternion space remains nondegenerate because $1,a,b,ab$ are orthonormal.

## The clock can be recovered from the marking

With $t(z)=\lambda z^k+\cdots+\mu z^{2k}+O(z^{2k+1})$ read the first nonzero coefficient $R$ of $Y$ and the coefficient $Q$ at $2k$. Then
\[
                    R=\lambda K,\qquad Q=\mu K-\lambda^2 K S .
\]
No intervening coefficient contributes to the quadratic term. Since $U1=u$, the equation $\lambda R^{-1}P(1)=u$ determines $\lambda$. This already suffices for the real receiver. Form
\[
             A_0=R/\lambda-R^{-1}Q/\lambda
                     =A-(\mu/\lambda^2)I_V ,
\]
using the two summands in $D$ and $V$ respectively. Since $A u=-vu/4$ is perpendicular to $v$ and $\langle u,v\rangle=2$, recover
\[
               A=A_0-\tfrac12\langle A_0 u,v\rangle I_V .
\]
The remaining product recovery follows exactly as before. Thus a marked complementary vector supplies a precise replacement for a second-order time calibration.

## A split shear defeats the earlier receiver

Set $a=e_1,b=e_2,w=e_3$. Use the special orthogonal transformation
\[
           F=I+2(wu^\top-uw^\top)-2uu^\top .
\]
It fixes $1,u$ and the quaternion complement pointwise. It acts on the imaginary part of the quaternion subalgebra by a determinant-one isometry, hence preserves multiplication there. Thus it preserves the full operators $L_u,R_u$. It also acts by the identity on the common excess quotient at $u$. However, with $\star$ the transported product,
\[
                 e_4\star e_5=F e_1=-e_1-2i e_2+2e_3
                       \ne e_1=e_4 e_5 .
\]
This is a bilinear isometry, not a unitary one. Both marked planes, the skew derivative and the entire order-one left and right graphs agree. In particular with time $t=z^k$ the graphs still agree through order $2k-1$, proving the lower bound. In the [recorded fixed complement](../artifacts/campaign61/spinorsplit.json) the first graph matrices coincide and the second coefficient changes in the complementary two-square block. At the second label $v$ each transported plane meets its old plane in vector dimension two.

For comparison away from the trace divisor, write $h=1+i e_1$ and choose $r=h e_2,\ s=h e_4$. The shear $I+rs^\top-sr^\top$ preserves the unit and fixes $V_h$ pointwise, since $r,s$ lie in this isotropic plane. Its square correction vanishes and it preserves the bilinear metric. The right plane at $h$ and the left plane at $1-i e_1$ each intersect their old positions in dimension two. A single ordinary left reading does not provide the other eigenspace without the real structure.

## Retaining just the skew derivative and a second label

The left planes at $u,v$ determine $E_u,E_v$ by intersection with the imaginary space. They span the complex hyperplane perpendicular to $w=ab$ in that space, by the zero joint kernel of $L_u,L_v$. Select the sign of the unit $w$ by $1+i w\in V_u$. Thus the quaternion complement $C$ is known. Its two planes $P=E_u\cap C$ and $Q=E_v\cap C$ are the opposite eigenspaces of $J=L_a L_b$ and are perfectly paired. Here $Q$ denotes an eigenspace, distinct from the graph coefficient above.

On $P$ the previously defined skew reading satisfies
\[
                        \omega_u(x,y)=-\langle L_a x,y\rangle .
\]
Indeed the lifts use $-L_a x/2$ and $L_a y/2$, since $Jx=-i x$. As $L_a$ exchanges $P$ and $Q$, the displayed pairing identifies its map $P\to Q$. On $Q$ it is minus the inverse. This also gives $L_b=-L_a J$ on $C$. Thus one other left plane suffices to restore the missing data. Dropping the scalar still fails by the earlier real rotation which fixes both labels' planes.

## A whole curve can have the same appearance

Retain $u$ but drop both the time and the other label. In the sheared algebra choose $v'=v+2w-u$. It satisfies $q(v')=0$ and $\langle u,v'\rangle=2$. On $V$ the two lifts obey
\[
        A'=-L_{v'}^\star|_V/4=A+(i/2)I_V .
\]
For a direct verification on the quaternion space use that $F$ preserves its product, and on the complement use $F^\top v'=v-2w-u$ and $L_w=-L_aL_b$ there. Equivalently $L_{v'}^\star=B+2L_aL_b-U$, and $L_aL_b$ acts by $-i$ on $V$. The [script](sixtyone/spinorsplit.py) checks this on a full basis. With
\[
                    t'=\frac{t}{1-it/2}
\]
we have $(1-it/2)(I+t'A')|_V=(I+tA)|_V$. Hence the two entire left-plane curves agree up to reparametrization. The product test at $e_4,e_5$ still separates them.

The measured clock and the marked label can each restore what the other forgets. This is a return test for [delayed physical pricing](campaign61_choices.md). A future attempt should change the transverse conic itself while reporting its velocity but withholding its acceleration, then ask what the first two graph coefficients still determine. The proof here uses a fixed conic up to time change and the stated marking.
