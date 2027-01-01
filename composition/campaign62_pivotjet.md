# LXII · Which parts of the product does an unknown acceleration hide?

[Prediction](campaign62_pivotforecast.md) · [LXI reconstruction](campaign61_spinorsplit.md) · [Verifier](sixtytwo/pivotjet.py) · [Exact examples](../artifacts/campaign62/pivotjet.json)

Keep the known unit and symmetric bilinear metric on the complex octonions. Allow products transported by complex orthogonal maps fixing the unit. Fix a marked pure null vector $u$. Read the image of left multiplication along a null arc of velocity 1. Its quadratic coefficient, modulo $u$, has a scalar part $\mu$ and a pure part $-p/4$. Here $p$ is pure null with $\langle u,p\rangle=2$. Indeed nullity fixes this pairing and adding a multiple of $u$ normalizes the square of $p$ to zero. Scalar multiplication of the arc does not change the plane.

**A single free scalar describes the product after the first derivative.** The second derivative fixes the product if the scalar clock $\mu$ is known. Disclosing the actual complementary vector $p$ one date later suffices even with the clock hidden. It is enough to disclose one component of $p$ along a direction computable from the first jet. With neither, a simultaneous change of the product, clock and label can even preserve an entire unparametrized conic of planes. Two first derivatives at distinct pure null lines suffice with no such disclosure, even when their planes intersect.

## The exact fibre

The first graph coefficient gives $U=L_u$ by [inverting the transverse map](campaign61_spinorsplit.md#the-graph-coefficient-predicts-two-operators), using $U1=u$ if the speed was unknown. Choose **any** pure null $v$ with $\langle u,v\rangle=2$ and set $a=(u+v)/2,\ b=(u-v)/(2i)$. Then $w=ab$ is known since $Uv=-2-2iw$. Consequently the entire quaternion subalgebra $H=\langle 1,a,b,w\rangle$ and its multiplication are fixed. Write $C=H^\perp$. Both summands are stable under multiplication on either side by elements of $H$.

Let $V=\ker U=\operatorname{im}U=V_H\oplus P$ where $V_H=\langle u,1+iw\rangle$ and $P=V\cap C$ both have dimension two. For a reference product let $B=L_v$ and $A=-B|_V/4$. This is an isotropic lift, $UA=I_V$. Another such product has the same lift on $V_H$, and on $P$ its lift differs from $A$ by an endomorphism $D$ of $P$. The form $\Omega(x,y)=\langle Ax,y\rangle$ is skew and nondegenerate on $P$, since $C=P\oplus AP$ is a sum of complementary isotropic planes. Isotropy of the second lift gives
\[
                   \Omega(Dx,y)=\Omega(x,Dy).
\]
On a symplectic two-plane this forces $D=cI$. With $\Pi$ the projection of $V$ onto $P$ along $V_H$ the possibilities are therefore
\[
             A_c=A+c\Pi,\qquad B_c=-4A_c(I-A_cU).
\]
The two known operators $U,B_c$ determine the entire product by the [quaternion-complement argument](campaign61_spinorplanes.md#reconstructing-the-product-and-pricing-the-missing-jet). A reference can be chosen from the compatible products before fitting any second reading. Equivalently one can choose an arbitrary isotropic lift on $P$ since every such lift occurs.

Indeed the orthogonal shear
\[
 F_s=I+2s(wu^\top-uw^\top)-2s^2uu^\top
\]
preserves the quaternion product, fixes $u$ and fixes $C$ pointwise. Transport by $F_s$ preserves $U$. On $C$ the new $B$ is $B-4sL_w-4s^2 U$ since $F_s^{-1}v=v-4sw-4s^2u$. Here $L_w$ acts as $i$ on $P$ and $-i$ on $AP$ by the quaternion action on its complement. Thus $c=is$ ranges over the full line. Pure $H$ products are unchanged, mixed ones use one $F_s^{-1}$ and $C$ by $C$ products land in $H$ and use one $F_s$. All structure constants are at most quadratic in $c$.

## How to change the label without moving the reading

Write
\[
 \eta=\alpha w+\xi,\qquad \xi\in C,\qquad
 p=v-4\eta-4\langle\eta,\eta\rangle u.
\]
These are all possible complements. Use the fixed graph chart $V\oplus AV$ with bottom coordinates read by $U$. The second coefficient as an endomorphism of $V$ for product $c$ is
\[
                 M=\mu I-c\Pi-L_\eta^{(c)}|_V .
\]
Indeed applying the arc operator to $A$ gives the inclusion at order zero, $A$ at first order and $(\mu I-L_p^{(c)}/4)A$ at second. Apply $U$, using $UB_c+B_cU=-4I$ and $UL_\eta^{(c)}+L_\eta^{(c)}U=0$. The top block has no linear correction in this chart.

The diagonal blocks are $(\mu+i\alpha)I$ and $(\mu-i\alpha-c)I$. For the off-diagonal blocks,
\[
 L_\xi^{(c)}u=-U\xi,\qquad
 L_\xi^{(c)}(1+iw)=2(I-A_cU)\xi .
\]
The second equation uses the two eigenvalues of $L_w^{(c)}$ on $P$ and $A_cP$. These two vectors determine the opposite block by self-adjointness for $\Omega$ extended to $V$. In fact $A_c$ gives the same form as $A$, and anticommuting $L_\xi^{(c)}$ with $B_c$ gives self-adjointness. Comparing to parameters $(\mu,\alpha,\xi)$ at zero, the **entire** ambiguity is
\[
   \mu'=\mu+c/2,\qquad \alpha'=\alpha+ic/2,\qquad \xi'=\xi+cU\xi.
\]
In particular $\operatorname{tr}M=4\mu-2c$. Alternatively $\langle p,w\rangle=-4\alpha$ supplies the missing scalar from the first diagonal block and then the second. Merely announcing an unrelated reference $v$, or comparing the clocks of two such arcs by their difference, leaves freedom.

For the exact conic $u+t-t^2p/4$, let $Q=-L_p|_V/4$. Its left plane has frame $I+tQ$. The changed label and product give $Q'=Q+cI/2$ by the same block formulas. Substituting $t'=t/(1-ct/2)$ preserves the whole plane curve. The clock correction required at second order has integrated to a projective change of parameter.

## An intersecting measurement replaces both labels

Take a second marked pure null line $h$ orthogonal to $u$. Then $h=\rho u+\alpha w+\xi$ with $\xi\in C$ nonzero by independence and nullity. The planes intersect in dimension two. Indeed $L_h$ preserves $V$ and squares to zero. Choose pure $h'$ orthogonal to $u$ with $\langle h,h'\rangle\ne0$. Its left operator also preserves $V$, so the Clifford identity gives $\ker(L_h|_V)=\operatorname{im}(L_h|_V)$.

From the second first derivative read $L_h^{(c)}$ as before. Compare with the reference at the **known** input $v$. Anticommuting imaginary vectors and cancelling the common scalar gives
\[
 R=(L_h-L_h^{(c)})v=(B_c-B)\xi,\qquad
 (B_c-B)|_C=-4c(I-2AU)+4c^2U .
\]
If $U\xi\ne0$, then $UR=4cU\xi$. Otherwise $R=-4c\xi$. Either recovers $c$. At nonorthogonal labels take the second one rescaled as $v$ directly. Thus every product coefficient survives the two first derivatives, with no second derivatives required. Plane positions alone are a weaker experiment.

The exact checks use $u=e_1+i e_2$, $h=e_4+i e_6$, three shears and three accelerations per shear. The largest absolute real or imaginary coordinate of the transported product table is respectively 9, 3 and 9. These examples verify the signs and projective change of parameter independently on actual multiplication tables. The fibre argument works over the complex bilinear model. Over the real form conjugation already supplies a second direction.
