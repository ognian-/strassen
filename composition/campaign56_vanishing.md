# LVI · A vanishing fifth reading constrains a mixed quartic coefficient

[Registered tests](fiftysix/changing.md) · [LIV projection](campaign54_lifts.md#proof-using-every-branch) · [LV alternatives](campaign55_offaxis.md) · [Symbolic controls](fiftysix/vanishing.py) · [Coefficients](../artifacts/campaign56/vanishing.json) · [Tests](../test_composition56_vanishing.py)

Three necessary conditions follow on the seven-input slice with the two surviving quartic shapes. They concern polynomial identities at the supplied readings with formal coordinates, including inputs failing the readings. No witness search is involved.

1. The constant $c$ of the LIV limit **must be zero**, whether or not the leading slice of the fifth reading vanishes.
2. If that slice vanishes, the first $e$ derivative cannot vanish. A nonzero $e$ term in $M$ then forces the **second** quartic shape. When $M=0$, a pole determines the large branch.
3. Two projections test the mixed $ey$ direction. They can reject coefficients indistinguishable by any pure $e$ or pure $y$ test of the top form. These are obstructions. We have no realization claim for surviving patterns.

## Contract and branch bounds

Use [LV's notation](campaign55_offaxis.md). After substituting the final quartic $H$ we have polynomials $J,Q,R$ in $a,e,r,n,d,u,y,F,G$ of formal degrees at most 5,4,10 for readings 5,7,11. Their values after substituting $F,G$ must be
$$
e^3(e+2)(a+1)^2+1,\quad 16r^2y^4(a^2-1)+1-u^2,\quad
((a+u^4-au^2)^2-1)(n+4dy)^2+1 .
$$
Assume the quartic usage rule of LV, with $R_{10}=K H_4^2$ and $J_5=H_4 M$ for homogeneous $K,M$ of degrees two and one, allowing $M=0$. At $e=y=0$ the normalized values $(h,k)$ of $(H_4,K)$ are either $(u^4,L^2)$ or $(u^3L,u^2)$, where $L=n+4dc$. Write $S=J_5|_{e=y=0}$.

Scale the independent base $e-a,r,n,d-y,u-y,F,G$ by $t$ in a generic direction and put $z=1/t$. Use the symbols $a_0,e_0,d_0,u_0,Y$ with subscripts where needed for **unscaled** values. Lowercase arguments in leading forms are scaled limits. We use three consequences of the cited projection and the monic equations there.

* Every input is $O(t)$. A polynomial $V$ of the inputs that is $O(t^b)$ on all branches has every limit of $V/t^b$ integral over the polynomial ring in the independent directions. Rational integral elements are polynomials. For $b=0$ the input polynomial must be constant.
* For $Y$ comparable with $t$, $a_0^2-1=O(t^{-2})$. Otherwise $Y$ stays bounded, and either $a_0/t\to a\ne0$, $x=e_0/t=O(z^{1/4})$, $Y\to c$ (type I), or $a_0=O(\sqrt{t})$, $e_0/t\to e\ne0$ (type II). Type I occurs. All asymptotic comparisons below permit subsequences of the finitely many embeddings.
* Put $P=(a_0^2-1)(Y-c)^2$. It is a nonconstant input polynomial, bounded on the large-$Y$ branches. On type I put $D=8du^8 L$ and $E_j=[e^j]R_{10}(e,0)$, keeping all other arguments free. If $E_1,\ldots,E_{j-1}$ vanish then
$$
 Y-c=(E_j/D)x^j+O(|x|^{j+1}+z).
$$
Indeed, the normalized eleventh equation has nonzero derivative $D$ in $Y$. Evaluate the constant slice identity at the **current** scaled inputs. The scaled $a$ is $a+x$, and the other arguments vary by $O(z)$, so the first surviving coefficient above is unchanged.

## Why the other bounded branches matter

**Lemma.** If $P=O(t)$ on type I, then $P=O(1)$ on every type II branch.

Use the leading forms $H'=H_4(0,e,r,n,d,u,0,F,G)$, $M',K'$ similarly. The fifth equation gives $a_0^2/t\to H'M'/e^4$. If $M'=0$, then $|a_0+1|^2=O(1+|a_0|)$ directly. Otherwise a limit $Y_*$ satisfies
$$
 u^8(n+4dY_*)^2=H'^2 K',\qquad (H'M'/e^4)(Y_*-c)^2\ \text{integral}.
$$
The second claim uses the bound on **all** branches. If the quadratic is irreducible the same integrality holds at the conjugate root. At $e=0$ one of the two differences from $c$ is $-L/(2d)$, a unit at the generic point of this divisor. This specialization can be made in formal series in $e$ because the roots at zero are distinct. Neither $H'$ nor $M'$ can cancel four powers of $e$ since $H'(0)=h$ and $M'$ is nonzero linear. This contradicts integrality. Thus $K'=V^2$ for a linear polynomial $V$ by normality, absorbing the sign in $V$.

Set $N=H' V-u^4 L$. Then $Y_*-c=N/(4du^4)$. If $N\ne0$, integrality says $e^4d^2u^8$ divides $H'M'N^2$. The orders of $H'$ at $e,d$ are both zero by its slice. Thus $e^2d$ divides $N$. It has degree five and therefore $b=\operatorname{ord}_u N\le2$. Now $\operatorname{ord}_u H'\le b$ because $H' V=N+u^4L$, and $\operatorname{ord}_u M'\le1$. This gives at most $3b+1\le7$ powers of $u$, impossible. Hence $Y_*=c$ and the derivative in $Y$ is nonzero. The scaled inputs differ from their limits by $O(t^{-1/2})$, giving $Y-c=O(t^{-1/2})$ and proving the lemma.

## Removing the translation

Suppose $c\ne0$. Type I yields $Q_4|_{e=y=0}=16r^2a^2c^4$. For $j=1,2,3$ in turn, if $|x|^j/z$ is bounded on all type I branches, the corresponding expansion gives $Y-c=O(z)$ and we stop. Otherwise take a subsequence on which the ratio goes to infinity. Subtract the constant identity at current scaled arguments and divide by $x^j$. The lower pure coefficients have already vanished on both sides. The result is
$$
 [e^j] Q_4(e,0)=64r^2a^2c^3 E_j/D .
$$
Since $D$ is coprime to $ar$, $D$ must divide $E_j$. Its degree ten exceeds $10-j$, so both coefficients vanish. After three such steps the $x^4=O(z)$ remainder suffices. Thus $P$ is bounded on type I and by the lemma everywhere, a contradiction. This proves $c=0$ without a condition on $S$.

## Vanishing $S$

Now $M=p e+q y$ and $L=n$. We prove $E_1/D=\kappa/v$ for some **nonzero** rational $\kappa$ and $v\in\{d,u,n\}$. In this section $Y=A x+O(|x|^2+z)$ with $A=E_1/D$.

**First suppose $p\ne0$.** On type I the fifth equation either gives $x=O(z)$ or, when $|x|/z\to\infty$,
$$
 x^3/z\longrightarrow p h/a^2 .
$$
This follows by dividing the normalized identity $x^3(x+2z)(a+x+z)^2+z^6=zJ_5+z^2 J_4+O(z^3)$ at current arguments by $zx$. A branch of the latter scale must occur, since otherwise the lemma gives bounded $P$ globally. On all branches $P=O(t^{4/3})$. At the latter scale the cube of its normalized limit is $a^2 p^2 h^2 A^6$. Any pole of $A$ is among $d,u,n$. Only a single power of $u$ is possible by comparing exponents. Since $A$ has degree $-1$, it is a constant multiple of $1/u$.

If $A=0$, write $B=E_2/D$. Then $P=O(t^{2/3})$ on type I. The lemma improves type II to bounded, so the cube of the new normalized limit is $p^4 h^4 B^6/a^2$ and must be polynomial. Again the only possible pole is $u$, now of order at most two. A nonzero $B$ has degree $-2$ and would need a factor $a$ in its numerator, impossible. With $A=B=0$, $Y=O(z)$ and $P$ is bounded, a contradiction.

**Suppose $p=0$.** Type II has bounded $a_0$ since $M'=0$. Type I now has $x=O(z^{1/2})$ by the fifth equation. Consequently $A=0$ would already bound $P$ everywhere. Put $J_* = J_4|_{e=y=0}$. If $J_*\ne0$, then $x^4/z^2\to J_*/a^2$. The square of the limit of $P/t$ is $a^2J_* A^4$. Hence $A$ can have at most one simple pole, and $J_*$ must be the fourth power of the corresponding linear divisor times a constant.

If $J_*=0$, the normalized fifth equation has right side
$$
 z^2\left(C x+O(|x|^2+z)\right),\qquad C=[e]J_4(e,0)+q h A.
$$
Here $J_*$ vanishes identically in all the slice variables. Some branch must have $|x|/z\to\infty$, and there $x^3/z^2\to C/a^2$. If $C\ne0$ this gives $x=O(z^{2/3})$ and the cube of the limit of $P/t^{2/3}$ is $a^2 C^2 A^6$. The possible denominators are among $d,u,n$ and $C A^3$ is homogeneous of degree zero. Hence $C A^3$ is a nonzero constant. Since $C$ is a polynomial plus a polynomial times $A$, $A$ can have no numerator factor in reduced form. Thus $A$ is a constant divided by one of $d,u,n$, and $C$ is a constant times its cube in the denominator variable.

**The apparent fourth scale cannot occur.** If $C=0$, expand the normalized equation once more. By the implicit equation for $Y$ with derivative $D$, the right side is
$$
 z^2\bigl(z W+O(|x|^2+z^2)\bigr),\quad
 W=J_3|_{e=y=0}+q h\,\frac{R_9|_{e=y=0}+2a u^6 n^2}{D}.
$$
Indeed $Y=A x+z(R_9|+2a u^6 n^2)/D+O(|x|^2+z^2)$ and $J_4$ vanishes identically on the slice. The scaled $y$ argument in $J_4$ is $zY$ and has no ordinary linear term. If $W=0$ then $x=O(z)$ and $P$ is bounded, impossible. Otherwise $x^4/z^3\to W/a^2$ and the square of the limit of $P/t^{1/2}$ is $a^2 W A^4$. But $W A^4$ has degree $-1$ with possible denominators only $d,u,n$. It cannot become polynomial after multiplying by $a^2$. This disposes of the $3/4$ exponent.

## Moving the projection

Write $H_e=[e]H_4(e,0)$ and $K_e=[e]K(e,0)$. Explicitly
$$
 A=\begin{cases}
 (2n^2 H_e+u^4 K_e)/(8d u^4 n), &h=u^4,\\
 (2 H_e+u n K_e)/(8d u^3), &h=u^3n .
 \end{cases}
$$
In the first case $A=\kappa/u$ would require $K_e$ divisible by $n$ and then $2nH_e+u^4(K_e/n)=8\kappa d u^3$, impossible on setting $n=0$. In the second case there is no $n$ pole. Thus $p\ne0$ forces $h=u^3 n$ and $H_e=4\kappa d u^2-u n K_e/2$. This also follows if $p=0$, $q\ne0$, $J_*=0$. Indeed $C$ must be a polynomial so $hA$ is polynomial and only $u$ can remain in the denominator.

Change the projection to
$$
 (e-a-\lambda y,r,n,d-b y,u-v y,F,G),\qquad b v\ne0 .
$$
For the formal elimination use graded lexicographic order in $a,y$ with $a$ first. The first and last identities still have leading monomials $a^6,y^{12}$, the latter with coefficient $16 b^2 v^8$. Thus the finite projection and integrality argument applies. The $O(t)$ bound holds because the two leading homogeneous forms $a^2(a+\lambda y)^4$ and $16 b^2 v^8 y^{12}$ have no common nonzero root. In this paragraph $v$ is a projection slope. The test compares $(\lambda,b,v)=(0,1,1)$ and $(3,-2,5)$ and works for all such rational triples.

There must be a large-$Y$ branch, as otherwise $Y$ would be bounded globally and constant. The leading eleventh identity forces either $u_0/t\to0$ or $d_0/t\to0$, mutually exclusive at generic directions. Call them U and D. The remaining arguments at $a=0$ are free. For example on U the directions for $e,d,y$ become $\alpha-\lambda\eta/v,\gamma-b\eta/v,-\eta/v$ from base directions $\alpha,\gamma,\eta$. This change has determinant $-1/v$. Thus the leading identity tests the **whole plane** of $e,y$, including their mixed coefficient.

* If $M\ne0$, the fifth equation requires $H_4 M=0$ on this large branch at scaled limits, since $a_0^2-1=O(t^{-2})$. The linear form $p e+q y$ is nonzero on each chart. D is impossible by $h|_{d=0}\ne0$. Thus $H_4|_{a=u=0}=0$, and $[ey]H_4$ lies in the ideal $(a,u)$.
* If $M=0$, $J_4$ at those limits equals 0 or $4 e^4$, since $a_0$ tends to $-1$ or 1. Its pure constant and linear terms in $e$ at $y=0$ therefore vanish. But $J_*$ or $C$ is a nonzero constant times the fourth or third power of the pole variable found above. So that variable must vanish on the large branch. Only a $u$ pole with U or a $d$ pole with D is possible. There is only one possible type, and the pole is unchanged under the new projection, as it was computed in formal coordinates.

For a $d$ pole with $M=0$, $d_0Y=O(t)$ globally. This holds on bounded branches, and on D the eleventh reading gives $n_0+4d_0Y=O(t)$ because $u_0/t$ stays nonzero. Its scaled limit is integral, so $K H_4^2/u^8$ on the free chart $a=d=0$ is polynomial. The restricted $K$ is nonzero by its slice and of degree two. Thus $u^3$ divides the restricted quartic and $[ey]H_4\in(a,d)$.

For a $u$ pole with $M=0$ we obtain a conditional test. On U the bound from the eleventh reading is $u_0=O(t^{3/4})$, since $a_0$ is bounded and $d_0,Y$ have linear growth. Hence $u_0 Y=O(t^{7/4})$ everywhere. The eighth power of its normalized limit is
$$
 \frac{y^6 K H_4^2}{16d^2}\bigg|_{a=u=0},
$$
where $y$ now denotes the free scaled argument. If $K|_{a=u=0}\ne0$, it cannot be a multiple of $d^2$ because $K(e=y=0)=u^2$ on this shape. Thus $d$ divides $H_4$ on this chart, and $[ey]H_4\in(a,d,u)$. If $K$ vanishes there, the displayed test alone gives no such constraint.

## Checks and limitations

For $H_4=u^3 n+4d u^2 e+eyW$, $K=u^2+y^2$, vary $W$ among $ur,dr,nr$. All three have $A=1/u$, and identical pure-axis restrictions of $R_{10}$. Their mixed terms differ by the multiplier $2u^5 n$. With $M=e$ only $ur$ passes the mixed test. With $M=0$ only $nr$ fails this particular test. These are formal top-form controls, without claims that the other necessary identities are all satisfied. They give a reverse test for [coordinate transport](campaign55_coflags.md). Agreement of separate axis restrictions misses an obstruction visible when the new chart keeps both transverse variables.

The checker verifies algebraic identities, scale balances, the divisibility budget, both projection orders and the mixed controls. The proof uses the all-branch bound, which testing formal coefficients alone would not establish. Surviving alternatives, general $S\ne0$ mixed terms, and the last vanishing-$K$ case stay open. The forecast about rejecting a mixed term with vanishing $S$ holds under the stated hypotheses.
