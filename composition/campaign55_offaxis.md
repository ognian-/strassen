# Campaign LV · The first transverse coefficients of the quartic alternatives

[Previous branch proof](campaign54_lifts.md#a-free-input-rules-out-one-more-degree-budget) · [Symbolic checker](fiftyfive/offaxis.py) · [Coefficients](../artifacts/campaign55/offaxis.json) · [Tests](../test_composition55_offaxis.py) · [Other degrees](campaign55_coflags.md)

Consider the $(5,4,10)$ budgets for readings 5, 7 and 11 **after** substituting a final quartic coordinate $H$ used at most quadratically in 11. Keep $F,G$ formal and retain the LIV slice $a,e,r,n,d,u,y$. Write $R,J,Q$ for the resulting readouts in order 11, 5, 7. A subscript gives a homogeneous degree. The previous proof forces
$$
 R_{10}|_{e=y=0}=u^8L^2,\qquad L=n+4dc
$$
for a single rational $c$. Here and below a restriction at $e=y=0$ leaves $a,r,n,d,u,F,G$ free. Normalize $H$ by a rational constant and rescale its multipliers accordingly. If $K$ is the homogeneous quadratic multiplier of $H^2$, put $h=H_4|_{e=y=0}, k'=K|_{e=y=0}$. The normalized choices are $(u^4,L^2)$ and $(u^3L,u^2)$. The $(5,5,8)$ exclusion and the distinction between nonnegative coordinates and nonnegative coefficients are unchanged.

**New constraint.** Suppose $S=J_5|_{e=y=0}$ is nonzero. Then
$$
 [e]R_{10}(e,0)=8\kappa d u^7L
$$
for some rational $\kappa$. For the second alternative even this term is impossible unless $S$ is proportional to $u^4L$. If $c\ne0$, both first and second pure $e$ coefficients vanish on **both** alternatives. This rules out broad extensions of the slice identity. Neither normalized leading choice alone is excluded.

## Both directions of the transverse plane

Write $H_4=h+h_1+h_2+\cdots$, $K=k'+k_1+k_2$, graded now in the two variables $e,y$ only. Lowercase subscripts below refer to that transverse degree. Since $R_{10}=KH_4^2$, its next two transverse forms are
$$
 T_1=2k'hh_1+h^2k_1,\qquad
 T_2=k'(h_1^2+2hh_2)+2hh_1k_1+h^2k_2 .
$$
Thus for the first alternative the coefficients on $h_1,k_1$ are $2u^4 L^2,u^8$, and for the second they are $2u^5L,u^6L^2$. The expressions include the mixed $ey$ coefficient and the $y^2$ term, using arbitrary linear and quadratic forms for the corresponding increments. In the first reading $J$, a power $H^j$ with $j\ge2$ would have strictly higher top degree than any lower power with its allowed formal multiplier. Descending in $j$ removes these. A remaining multiplier of degree greater than one is excluded in the same way. Hence $S=hM$ with $M$ a homogeneous linear form, possibly zero. Let $T_1(e,0)=E_1e$ and $T_2(e,0)=E_2e^2$.

## The branch calculation

Use the [finite projection and integrality statement](campaign54_lifts.md#proof-using-every-branch) with base $e-a,r,n,d-y,u-y,F,G$ scaled by $t$. Write $z=1/t$ and use lowercase letters for limiting scaled arguments, with $a$ the negative of the first base direction. The scaled $e$ input is $x=e_{\rm raw}/t$. There exists a branch with $a_{\rm raw}/t\to a$, $x=O(t^{-1/4})$, and bounded unscaled $Y=y_{\rm raw}\to c$. On all such branches reading 5 gives
$$
 t x^4\longrightarrow S/a^2.
$$
Here $J_5$ is evaluated at $e=y=0$ in the limit. The other bounded-$Y$ branches have $a_{\rm raw}=O(\sqrt t)$ and the unbounded branches have $Y=O(t)$ and $a_{\rm raw}^2-1=O(t^{-2})$.

Suppose $S\ne0$. Let $D=8du^8L$. On the first branches normalization of reading 11 gives
$$
 Y-c=A x+B x^2+O(x^3),\quad
 A=E_1/D,\qquad
 B=(E_2+\partial_a E_1-16d^2u^8 A^2)/D .
$$
Indeed $a_{\rm raw}/t=a+x$ identically and the other scaled substitutions differ from their limits by $O(z)=O(x^4)$. The constant slice identity is independent of $a$. The derivative on the left with respect to $Y$ is $D\ne0$, so successive subtraction gives the expansion. Equivalently, with current scaled arguments and $Y=c+\delta$, the exact normalized left side is
$$
 ((u^4-au^2 z+a z^3)^2-z^8)(L+4d\delta)^2+z^{10}.
$$
The scaled $y$ argument on the right is $zY$. Thus the linear $y$ coefficient first occurs with $R_9$, the mixed coefficient with an extra $x$, and the pure quadratic $y$ coefficient with $z^2Y^2$. For example, after cancelling the constant identity with the **current** $n,d,u$, the explicit first-order forcing in $z$ at $x=\delta=0$ is $c[y]T_1+R_9|_{e=y=0}+2a u^6L^2$. The last two transverse directions cannot simply be set to zero using the pure $e$ argument.

## Integral restrictions

The polynomial $(a_{\rm raw}^2-1)(Y-c)^2$ is $O(t^{3/2})$ on all branches by these estimates. Thus any limit after division by $t^{3/2}$ is integral over the polynomial ring in the seven independent base directions. Squaring on a first branch gives $a^2 S A^4$, rational and hence polynomial by normality. The denominator of $A$ before cancellation divides $du^8 L$ up to constants. Let $p,q$ be the orders of $u,L$ in $S$. We have $p\le5,q\le2$, and the order of $d$ is at most one. Since $d,u,L$ are independent prime linear forms, $E_1$ must contain
$$
 d u^{8-\lfloor p/4\rfloor} L .
$$
Its degree is only nine. This gives exactly the announced restriction, with $A=\kappa/u$. In particular $E_1$ is independent of $a$.

When $A=0$, the same polynomial is $O(t)$ on all branches. Its limit on a first branch is $S B^2$. Thus $E_2$ must contain
$$
 d u^{8-\lfloor p/2\rfloor}L^{1-\lfloor q/2\rfloor}.
$$
At degree eight this leaves $B$ proportional to $1/u^2$ for the first alternative, or for the second when $M$ is proportional to $u$. If the second has $M$ proportional to $L$, it leaves $B$ proportional to $1/(uL)$. In all other cases of the second alternative $B=0$.

For $c\ne0$ the limit of reading 7 gives $Q_4|_{e=y=0}=16r^2a^2c^4$ identically. Subtract this identity at the current scaled arguments. Its next pure $e$ coefficient is $64r^2a^2c^3 A$, which has an impossible pole unless $A=0$. Now its next coefficient is $64r^2a^2c^3 B$, excluding each nonzero possibility for $B$ too.

For $A\ne0$, the second coefficient still has a necessary test. Apply the branch bound to
$$
 (a_{\rm raw}^2-1)(Y-c)\big(u_{\rm raw}(Y-c)-\kappa e_{\rm raw}\big).
$$
It is $O(t^{9/4})$ on first branches, $O(t^2)$ on other bounded branches, and $O(t)$ on unbounded branches. The fourth power of the scaled limit on a first branch is $a^2 S^3\kappa^4 B^4$. Thus $E_2-16d^2u^8 A^2$ must contain $d u^{8-\lfloor 3p/4\rfloor} L$ since $q\le1$ when $A\ne0$. The checker tabulates all three divisibility tests, the last to be used only under this condition.

The case $S=0$ still has the displayed transverse Taylor identities. The $t^{-1/4}$ comparison then has zero leading coefficient, and a different scale is needed. A second unresolved issue is separating the $y$ terms from the lower homogeneous pieces by additional compatible changes of projection. The forecast of eliminating an entire alternative remains unproved.
