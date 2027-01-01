# A simultaneous unit needs a large mixed side

[Forecast](sixtyone/pivot.md#simultaneous-integral-unit-pilot) · [Enumeration](sixtyone/pivotunit.py) · [Evidence](../artifacts/campaign61/pivotunit.json) · [Two local purchases](campaign60_bridgewalkpurchase.md#integral-transport-for-the-square-root-order)

Keep the order and functional fixed. Put $t=1+\sqrt5$, use basis $(1,t)$, and take $\lambda(1)=1,\lambda(t)=0$. Require the four-site array of the product on two auxiliary CZ copies with multiplier one, over the integers. Write $P,Q$ as four columns each representing a two-by-two rank-one matrix in row-major order. With the two-bit Walsh matrix $H$, require
\[
 PHQ^\top=W=
 \begin{pmatrix}1&0&0&4\\0&4&4&8\\0&4&4&8\\4&8&8&32\end{pmatrix}.
\]

**Every such answer has an entry of magnitude at least 49 on its uniquely mixed side.** The opposite list has no size bound in the exclusion. In particular at least one of the local site vectors on the mixed side has an entry of magnitude at least seven. This is a lower bound in the stated generator basis, before changing orders. Existence at larger size remains open. The [checks](../artifacts/campaign61/pivotunit.json) recompose the two old nonunit purchases, with multipliers two and three on exactly the same demand.

## How to discard a candidate before fitting the other side

Use the [previous simultaneous local necessities](campaign60_bridgewalkpurchase.md#what-a-common-unit-would-have-to-do). By interchanging the sides take $P$ mixed. Write $p_i=(a_i,b_i,c_i,d_i)$, $u_i=b_i-c_i$. All $u_i$ are odd, all $d_i$ even, two $b_i$ are odd and the sum of the $a_i$ is odd. The four $u_i$ sum to zero modulo four, since $Hu$ is divisible by four. Thus an even number of them are three modulo four.

At three both lists must represent four distinct projective points on their conics, any three independent. Each $u_i$ is a unit since the image plane of $W$ has no nonzero rank-one point modulo three. Also $Hu$ belongs to the kernel of $Q$, so its four entries are all nonzero modulo three. On four signs the Walsh sums are all nonzero modulo three exactly when the number of minus signs is odd. This is the second parity test, on the **same** four signed residues. Each applies before any rational fit.

The rational hyperplane containing $P$ contains the image plane $b=c,\ d=4a+2c$. Thus
\[
                (d_i-4a_i-2c_i)/(b_i-c_i)
\]
is constant since no $u_i$ vanishes. Enumerate all integral $a,b,c$ of height at most 48. Take $d=bc/a$ when integral and in range, or all even $d$ in range for $a=bc=0$. Group by the displayed constant, then by the projective point $p_i/u_i$ modulo three. Exactly 690 constants yield four different directions. Every permutation of these four slots is equivalent here. All permutations of two-bit addresses are affine, and the opposite contragredient permutation and signs preserve the equation. Choose one representative order, taking $u_0>0$ by a simultaneous sign change.

## The two polar readings

Let $F$ consist of the first three rows of $PH$ and let $D$ be its first three-column determinant. Its kernel modulo three is spanned by the four opposite differences $b'_j-c'_j$, all units. Indeed $F$ has rank three since the fourth row of $P$ is determined by the first three even modulo three, and $W$ kills the difference. Thus $D$ and each three-column minor are units at three.

Write $M=(1,0,0,4)$ and $V=(0,4,4,8)$. If $Z$ is the last unknown column of $Q$, the other three satisfy
\[
          D Q_j=m_j M+v_j V+k_j Z .
\]
These integers are the three Cramer numerators on right sides $(1,0,0),(0,1,1)$ and the negative last column of $F$. All $k_j$ are nonzero. Let $\beta$ polarize determinant. Since $Z$ and all $Q_j$ have zero determinant, the **two** readings $r=\beta(M,Z), s=\beta(V,Z)$ must meet the three linear conditions
\[
   k_jm_jr+k_jv_js=-4(m_j^2+2m_jv_j-4v_j^2).
\]
The two coefficient columns are independent by invertibility and $k_j\ne0$. Moreover if $Z=(a,b,c,d)$ is integral, both $r=4a+d$ and $s/4=2a-b-c$ must be integers.

After the simultaneous parity tests there are 178,160 lists. The rational equations disagree on **178,152**. All eight remaining lists fail integrality of the readings. For example take
\[
 (-59,-40,48),\ (15,18,-10),\ (-3,-8,0),\ (91,30,-82)
\]
as the four columns of $F$, from the archived mixed list. Here $D=352$ and the forced values are
\[
                 r=-11768/6655,\qquad s/4=1574/1331 .
\]
This explains why the two local tests alone miss a further obstruction. A rationally consistent configuration at this stage need not have an integral pair of polar readings. Conversely these tests do not assert that a rank-one $Z$ with prescribed rational readings exists.

The next test is to solve the two-polar compatibility relation on the conic parameters before imposing a box. A transfer in the other direction is to try these same two elimination steps on a fixed set of scalar Walsh readings of rank three with one free last matrix. The [integral turn calculation](campaign61_pivotnormal.md) supplies a control in which a quadratic condition on the kernel is decisive but the other side is still needed for the final exclusion.
