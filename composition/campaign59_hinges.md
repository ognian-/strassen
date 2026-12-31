# LIX · Which high multipliers can survive on both charts?

[Forecast](fiftynine/hinges.md) · [Flags and scales](fiftynine/hinges.py) · [Records](../artifacts/campaign59/hinges.json) · [Checks](../test_composition59_hinges.py)

## Excluding the two normalized quartic shapes

**Under the [LVI quartic usage rule](campaign56_vanishing.md#contract-and-branch-bounds), neither shape is possible.** More explicitly, on the seven-input slice take rational coefficients and any polynomial coordinates $F,G$ and a formal quartic $H$ in those inputs and $F,G$. Assume that after substituting $H$, readings 5 and 7 have formal degrees at most five and four, the degree-five part of 5 being $H_4 M$ for a linear $M$. Require the actual reading 11 to have form
\[
 R=H^2\widetilde K+H C_{\le3}+B_{\le4},\qquad \deg\widetilde K\le2 .
\]
Then the three readings already contradict one another. This last form follows in the quartic contract when $H$ occurs at most quadratically in 11. The theorem does not exclude arbitrary readouts of formal degrees $(5,4,10)$ with no common $H$, or other usage rules.

Use the [LVI notation](campaign56_vanishing.md#contract-and-branch-bounds), with $c=0$, $K=(\widetilde K)_2$, $J=MH+J_{\le4}^\circ$ the fifth readout, $h=H_4|_{e=y=0}$, $S=J_5|_{e=y=0}$, $A=E_1/(8du^8 n)$ and $P=(a_0^2-1)Y^2$. Unscaled inputs have subscripts or the capital $Y$. The seven independent directions are those of $e_0-a_0,r_0,n_0,d_0-Y,u_0-Y,F,G$. Primes on leading forms indicate restriction at $a=y=0$. The normalized pairs of slices of $(H_4,K)$ are $(u^4,n^2)$ and $(u^3n,u^2)$. The [case $M=0$](campaign58_calibrations.md#a-bounded-polynomial-rules-out-the-vanishing-fifth-form) was already excluded.

The first tool is an additional *input polynomial*. On either large-$Y$ chart the seventh reading gives $a_0^2-1=O(t^{-2})$. The eleventh gives $u_0=O(t^{3/4})$ on the $u=0$ chart, and $d_0=O(1)$ on the $d=0$ chart. Consequently $(u_0d_0)^m/t^{2m}=O(t^{-m/4})$ on both, but has nonzero generic limit $(ud)^m$ on the two bounded charts. This single choice suppresses **both** large charts while leaving a possible pole in $a$ exposed. Throughout, a rational limit of a suitably normalized input polynomial with a global growth bound is polynomial in the seven directions by [finite projection and normality](campaign54_lifts.md#proof-using-every-branch).

### First elimination

Suppose $S=0$ and $M=pe+qy$ with $p\ne0$. LVI gives $h=u^3n$, $A=\kappa/u$ with $\kappa\ne0$, and $x=e_0/t=O(t^{-1/3})$ on type I. At least one type I branch has $tx^3\to ph/a^2$. Also $Y=A x+O(|x|^2+t^{-1})$. Thus $(a_0^2-1)Y^3=O(t)$ on **all** branches, including type II where $a_0=O(\sqrt t)$ and $Y$ is bounded.

In fact $Y=O(t^{-1/2})$ on type II. Write $H',K'$ for the leading forms at $a=y=0$. Each limiting $Y_*$ satisfies
\[
 u^8(n+4dY_*)^2=H'^2 K',\qquad (pH'/e^3)Y_*^3\quad\text{integral}.
\]
An irreducible quadratic would force the same integrality on its conjugate, impossible at $e=0$ since one of the distinct roots there is $-n/(2d)$ and $H'(0)=u^3n$. Thus $K'=V^2$ with $V$ linear after choosing the sign. Write $N=H' V-u^4 n$ so $Y_*=N/(4du^4)$. If $N\ne0$, then $e^3 d^3 u^{12}$ divides $H'N^3$. Hence $ed\mid N$ and $b=\operatorname{ord}_uN\le3$. Since $H' V=N+u^4 n$, $\operatorname{ord}_uH'\le b$. Divisibility forces $4b\ge12$, hence $b=3$ and $N=c_1 e d u^3$ for a nonzero constant $c_1$. It also requires $u^3\mid H'$, which would factor $un+c_1 ed$ as two linear forms. Its bilinear matrix on the four independent variables has quadratic rank four, impossible for a product of two linear forms. Thus $Y_*=0$ and the nonzero derivative in $Y$ gives the asserted order.

Now take $(a_0^2-1)Y^4(u_0d_0)^8$. After discounting the factor $t^{16}$ its growth exponents on I, II and large branches are at most $2/3,-1,0$. On a fast branch the **cube** of the leading limit is
\[
                  (ud)^{24} A^{12}(ph)^4/a^2 .
\]
This rational expression has a genuine pole at $a=0$. The projection bound excludes it.

### Second elimination

Suppose $S\ne0$, $A=0$. On type I we have $t x^4\to S/a^2$ and $Y=B x^2+O(|x|^3+t^{-1})$ with $B=E_2/(8du^8n)$. Hence $P=O(t)$ there. The [LVI lemma](campaign56_vanishing.md#why-the-other-bounded-branches-matter) makes it bounded on type II and gives $Y=O(t^{-1/2})$ there if $M'\ne0$.

If $B\ne0$ then $S B^2$ is polynomial by the normalized limit of $P$. The only possible poles of $B$ are among $d,u,n$. It has degree $-2$ and $S$ has degree five, so in lowest terms its denominator has degree exactly two and numerator is constant. When $a$ does not divide $S$, necessarily $M'\ne0$. Use $(a_0^2-1)Y^9(u_0d_0)^{48}$. After discounting $t^{96}$ the corresponding exponents are $-5/2,-7/2,-5$. The square of a type I leading limit is
\[
                    (ud)^{96} B^{18} S^9/a^{14},
\]
a contradiction at $a=0$.

If $B=0$ write $Y=C x^3+O(t^{-1})$ on I, with $C=E_3/(8du^8n)$ from the transverse equation. Now $P=O(t^{1/2})$ globally. On I the square of the normalized limit is $S^3 C^4/a^2$. If $a$ does not divide $S$, the numerator of any nonzero $C$ must include $a$, and its denominator can use only $d,u,n$. Since $C$ has degree $-3$ that would require at least sixteen degrees from $S^3$ of degree fifteen.

Check separately $S$ divisible by $a$, so $S$ is proportional to $a h$. For $h=u^3n$ the divisibility of $S B^2$ allows only one denominator degree and that of $S^3 C^4/a^2$ at most two, ruling out $B$ and then $C$. For $h=u^4$, write $H_j^*=[e^j]H_4(e,0)$ and $K_j^*=[e^j]K(e,0)$. The vanishing of $A$ gives $2n^2H_1^*+u^4 K_1^*=0$, so both terms vanish by degree. Now
\[
 B=(2n^2 H_2^*+u^4K_2^*)/(8du^4 n).
\]
Since $B$ must be a constant times $1/u^2$, first set $n=0$ after clearing denominators to get $K_2^*=0$, then cancel $n$ and set $n=0$ once more. This forces $B=H_2^*=0$. Now $C=n H_3^*/(4du^4)$, and integrality of $S^3 C^4/a^2$ would require the linear $H_3^*$ divisible by $du$. Thus $C=0$ throughout. This gives $Y=O(t^{-1})$ on I, making $P$ bounded everywhere, impossible for a nonconstant input polynomial.

### An unavoidable second bounded branch

This paragraph concerns $S\ne0$ only. The [LV restriction](campaign55_offaxis.md#integral-restrictions), [moving projection](campaign56_vanishing.md#moving-the-projection) and preceding exclusion force
\[
 h=u^3 n,\quad S=\lambda u^4 n,\quad A=\kappa/u,\quad
 M=\lambda u+p e+q y,\qquad \lambda\kappa\ne0 .
\]
On I, $Y=A x+O(|x|^2+t^{-1})$. At least one type II limit $Y_*$ must be nonzero. Otherwise $Y=O(t^{-1/2})$ on II by the nonzero derivative at zero in the eleventh equation. Take $(a_0^2-1)Y^5(u_0d_0)^{12}$. After discounting $t^{24}$ the exponents on I, II and large branches are at most $3/4,-3/2,0$. On I the fourth power of the leading limit is $(ud)^{48} A^{20} S^5/a^2$, impossible.

For such a nonzero $Y_*$ use **one extra $e_0$**. The polynomial $(a_0^2-1)Y^3 e_0$ is $O(t^2)$ on all branches since $e_0=O(t^{3/4})$ on I. Its type II limit after scaling gives
\[
 u^8(n+4dY_*)^2=H'^2 K',\qquad (H'M'/e^3)Y_*^3\quad\text{integral}.
\]
As in the first elimination the two roots at $e=0$ are distinct, and $H'M'$ is nonzero there, so $K'=V^2$ and $Y_*=N/(4du^4)$ with $N=H'V-u^4n$ for a linear $V$ of the chosen sign. Now $e^3d^3u^{12}\mid H'M'N^3$. Thus $ed\mid N$ and $b=\operatorname{ord}_uN\le3$. Since $4b+1\ge12$ we get $N=c_1 e d u^3$, $c_1\ne0$. The factor $un+c_1 ed$ has no linear divisor. Hence $V$ is proportional to $u$, $H'$ has order two in $u$, and the required order twelve forces $u\mid M'$. In particular
\[
                      p=0,\qquad u^3\mid J_5'=H'M'.
\]
Here the extra $e_0$ rather than a fourth $Y$ was essential to bound the large branches.

### Why there is only one large sign

Both remaining cases now share the same experiment. Either $S=0$ and $M=qy$, $q\ne0$, or $S\ne0$ and $M=\lambda u+qy$ with the extra restrictions just proved. In both, $u^3\mid J_5'$ and $M$ has no $a$ term. A large branch must occur by nonconstancy of $Y$. Its normalized fifth reading gives $J_5=0$ on its whole free chart. A $d=0$ chart is impossible because the restriction of $H_4$ there is already nonzero at $e=y=0$ and $M$ is nonzero on that chart. Thus all large branches use $U$, where $a=u=0$. The other seven arguments are independent on $U$.

Write $T=u_0=o(t)$, $a_0=\sigma+O(t^{-2})$ for $\sigma=\pm1$, and $e_0=t e+a_0,\ d_0=t d+T,\ Y=t y+T$. Denote coefficient extraction in $u$ at $a=0$ by
\[
 L=[u]J_5,\qquad Z=[u^2]J_5 .
\]
Both are divisible by $y$. On $U$ set
\[
 \Delta=(\sigma+1)^2e^4-J_4|_U-\sigma(\partial_a J_5)|_U,\qquad
 \Delta_0=\Delta|_{y=0}.
\]
Here $J_4$ means the homogeneous part of the full $J$. The derivative term vanishes at $y=0$ since $M=0$ at $u=y=0$. We prove $d\mid\Delta_0$ for every sign attained. This is automatic if $\Delta_0=0$, so assume it nonzero. Orders at $y=0$ below are orders of rational functions on the independent chart, after taking the large-$t$ limits.

Also put $\Gamma=(\sigma+1)^2e^4-J_4^\circ|_U$. For $q\ne0$ we have $\Gamma-\Delta=qy(H_3|_U+\sigma(\partial_a H_4)|_U)$, so $\Gamma|_{y=0}=\Delta_0$. For $q=0$ we have $\Gamma=\Delta$.

**Bounded $T$.** Taking the fifth equation at order $t^4$ gives $T\to w=\Delta/L$, where $L\ne0$. Put $h_0=\operatorname{ord}_y L\ge1$. If $q\ne0$, $H_4|_U=0$ and the leading limit $H/t^3=\Gamma/(qy)+o(1)$ has a pole. If $q=0$, then $L=\lambda H_4|_U\ne0$ and $H/t^4$ tends to that nonzero quartic. In both cases $\widetilde K$ is bounded, by dividing the eleventh equation by $H^2$. Its limit is regular at $y=0$, being respectively $-C_3|_U/(\Gamma/(qy))$ or zero.

In particular $K|_U=0$, so the shape is $h=u^3 n$ and the pure $u^2$ coefficient is one. Write $K_u=(\partial_u K)|_U$. At order $t$ in $\widetilde K$ we have
\[
             K_u w + \sigma(\partial_a K)|_U+(\widetilde K)_1|_U=0 .
\]
If $K_u=0$, the bounded term is $w^2$ plus terms at most linear in $w$ with regular coefficients. Indeed every other monomial in $K$ then contains $a$. Its pole is impossible. Otherwise $K_u=\ell y$ and $h_0=1$, since $K_u$ is linear.

To see precisely what survives in this last case, expand the fifth equation one order further. We have $T=w+\mu/t+o(1/t)$ since the leading coefficient of $T$ is the nonzero $L$. Collecting the order $1/t$ terms after dividing by $t^4$ gives
\[
 L\mu+ \big(Z+(\partial_d+\partial_y)L\big) w^2 + B_1w+B_0=0
\]
with polynomial $B_i$. The two derivative terms account for the $T$ shifts of $d_0,Y$. All other corrections come from replacing one of the free arguments by $a_0$, the lower homogeneous parts, or the fifth input polynomial, which has no $T$. Since $y\mid Z$ and $L$ has a simple zero, $\mu+w^2/y$ has pole order at most two. The bounded term of $\widetilde K$ is now
\[
                 (1+\ell)w^2+\ell y\mu + D_1 w+D_0
\]
with regular $D_i$. The $\ell w^2$ comes from $u_0Y$ and cancels. A double pole from $w^2$ remains. Thus a bounded branch cannot have $\Delta_0\ne0$.

**Unbounded $T$.** Pass to a subsequence with $|T|\to\infty$. The fifth equation first forces $L=0$ by division by $Tt^4$. Consequently
\[
                  \Delta= Z T^2/t+O(|T|^3/t^2+|T|/t+1/t).
\]
If $q\ne0$ then $H/t^3\to\Gamma/(qy)$, by the fifth equation. The eleventh gives $T=O(t^{1/2})$. If $q=0$, the fifth gives $T H/t^4\to\Delta/\lambda$. The leading magnitude on the input side of 11 is comparable to $|T|^8t^4$, whereas the readout is $O(t^{10}/|T|^2)$ by the usage rule. Thus $T=O(t^{3/5})$. The error in the expansion tends to zero in either case. Hence $Z\ne0$ and $T/\sqrt t\to w$ after a subsequence, with $w^2=\Delta/Z$ having a pole of order $j\ge1$ at $y=0$.

For $q\ne0$ the eleventh equation at order eight gives
\[
            16d^2 y^2 w^8=K|_U\,\Gamma^2/(q^2 y^2).
\]
Comparison of orders forces $j=1$ and $K_0=K|_{U,y=0}\ne0$. Consequently
\[
                  16 q^2 d^2 \Delta_0^2= K_0 (Z/y|_{y=0})^4 .
\]
The quadratic $K_0$ is not divisible by $d^2$ since its restriction at $e=0$ is $n^2$ or zero. Hence $d$ divides the last factor's base, and then $d\mid\Delta_0$.

For $q=0$, $H/t^{7/2}\to\Delta/(\lambda w)$. Thus $\widetilde K=O(t)$ by 11, first requiring $K|_U=0$ and then $K_u=0$ by the nonzero $\sqrt t$ scale. The quadratic slice is $u^2$. The limit of $\widetilde K/t$ is $w^2+D$ with $D$ polynomial on $U$. At order eight we get
\[
           16d^2 y^2 w^8=(w^2+D)\Delta^2/(\lambda^2 w^2).
\]
The left order is $2-4j<0$ and the right order zero, impossible.

This proves $d\mid\Delta_0$ in every case. Two signs would imply $d\mid4e^4$. Therefore **the same sign $\sigma$ serves every large branch**.

### Return to the bounded branches

If $M=qy$ then $x=O(t^{-1/2})$, $Y=O(t^{-1/2})$ on I and $a_0$ is bounded on II by [LVI](campaign56_vanishing.md#vanishing-s). The polynomial $(a_0-\sigma)Y^2$ is globally bounded, a contradiction as in [LVIII](campaign58_calibrations.md#a-bounded-polynomial-rules-out-the-vanishing-fifth-form).

If $S\ne0$ use $(a_0-\sigma)^2Y^4$. This is bounded on large branches and $O(t)$ on I and II. On the required type II branch the normalized limit $(H'M'/e^4)Y_*^4$ must therefore be integral. But $\operatorname{ord}_u(H'M')=3$ while $\operatorname{ord}_u Y_*=-1$. This last pole completes the exclusion. The conclusion depends on a common formal chart for all three readings and on enforcing them on every input.

## Index 34 fails at both quotient dimensions

Use the [37 remaining degree-fifteen flags](campaign58_calibrations.md#the-price-of-a-quotient-direction) with both priorities $udylera,yudlera$. Here the independent letters are $a,d,e,l,r,u,y$ and the five readings are $5,6,7,9,11$. In this section lower case $p,q,r$ denote the top parts of installed $P,Q,R$ of degrees $3,4,6$, and $\rho$ denotes the input letter $r$. Write $V$ for the last coordinate. At flag 34 the common leaders are $u^2y,u^3y,u^5y,u^{12}y^3$. Thus $p,q,r$ are linear in $y$. Normalize their leading coefficients to one. By [the previous coefficient test](campaign58_calibrations.md#a-necessary-cancellation-at-index-34) we must have
\[
                 pq=Jr,\qquad J=y+J_0 .
\]
The dimension $d_{\rm quot}$ of the readings modulo old cubics in $P,Q,R$ and the inputs is one or two. **One is impossible.** We give the additional argument since it uses the definition of $R$, the actual coefficients of two different high readings and the smaller input charts simultaneously.

Assume $d_{\rm quot}=1$. The volume test permits only pivot 5 or 7. After echelon subtraction, reading 11 is an old cubic modulo that pivot. Its degree-twelve part must equal a nonzero multiple of $d^2u^8y^2$. The term of degree thirteen can only cancel through $R(PQ-JR)$. The complete possible degree-twelve part is
\[
        r Z+\alpha r^2+\beta p^2 r+\gamma q^3,\qquad
             Z\text{ a constant multiple of }(PQ-JR)_6 .
\]
Indeed the only higher possible products have distinct leaders beyond thirteen. Also
\[
 V=PR^2+\lambda Q^2R+\text{terms of degree at most thirteen}
\]
by inspection of the same words. The nonconstant multiplier of $V$ has either degree one or degree three.

### Restricting the two possible multipliers

A linear multiplier forces $q=pL$ at degree sixteen. Since $L$ is independent of $y$, $J$ divides $p$. Set $p=JA_2$. Then $r=p A_2 L$ so $A_2 L$ divides the entire displayed degree-twelve part, including $q^3$ because $q=JA_2L$. Its leader is $u^3$, hence $A_2=u^2,L=u$. The common divisor $J$ must be $y$. At degree fifteen in $VL-QR^2$ the only further old leader available is $pr^2$. Consequently $Q_3-uP_2$ is proportional to $p$, since $u q^2/r=p$.

A cubic multiplier has degree-three part $C$ with $r=pC$ by cancellation at eighteen. Thus $q=JC$ and $C$ is independent of $y$. Divisibility of the reading again gives $C=u^3$. We first exclude $(PQ-JR)_6$ lying in the span of $p^2,r$. Under that assumption the degree-twelve part must be a combination of $p^2u^6,p^3u^3,J^3u^9$. The first alone fails by its leader. The last two must occur together and cancel in degree three in $y$, forcing $p=u^2(y+X)$ with $X$ independent of $y$. Divide by $u^{10}$. Over the rational function field in the other letters we need
\[
 \alpha(y+X)^2+\frac{\beta}{u}\{(y+X)^3-(y+J_0)^3\}
       = c_2(d/u)^2 y^2,\qquad \beta c_2\ne0.
\]
If $X=0$, then $J_0=0$ and the $y^2$ equation fails. Otherwise the constant and linear equations give $(z-1)^2(2z+1)=0$ for $z=J_0/X$. If $z=1$ the same contradiction follows. If $z=-1/2$, the linear equation forces $X/u$ constant. The left $y^2$ coefficient is again constant. This proves the exclusion.

In a multiplier of cost two, the only possible cancellation above six is at seven between $PQ$ and $JR$. It cannot continue below six by the preceding exclusion. At six the leaders of $P^2$ and $R$ differ. At five the $Q$ times an input have distinct leaders. At four one must use $Q-LP$ to produce a cubic part outside the span of $p$. Thus $q=pL$ again, and the same divisibility forces the same $J,A_2,L$. Subtracting a constant multiple of $P$ from $Q$ if needed, both cases have
\[
                 p=u^2 y,\quad q=u^3 y,\quad r=u^5y,\quad
                 Q_3=uP_2+\tau u^3.
\]
This affine change preserves the two priority leaders and all formal costs.


### Why the definition of the sixth-degree coordinate matters

Let $A=P_2$ and $B=Q_3$. In the actual cubic definition of $R$, above nine the leaders are isolated. At nine the only possible cancellation is $\theta(P^3-yQ^2)$. At eight and seven the other high terms come from $I Q^2+J'PQ$ with $I$ constant and $J'$ linear, and at seven also $P^2$ times a linear form and a constant multiple of $PQ$.

Suppose $\theta\ne0$, temporarily rescale $R$ to make it one. This may rescale the top $r$ but it still vanishes at $y=0$. Degree eight forces $2B=3uA+u^2D$ for $D=Iu+J'$. At $y=0$, divide the degree-seven equation by $p$ **before** restricting. As in the [earlier calculation](campaign58_calibrations.md#a-necessary-cancellation-at-index-34) the surviving relation there is
\[
             (A+uD)(3A+uD+2Iu^2)=0.
\]
The first factor forces $B=uA$. If the second vanishes then $B=-Iu^3$ and the restricted degree-six term $(A+Iu^2)^3$ must vanish. Again $B=uA$. Hence $\tau=0$ and $A|_{y=0}$ is divisible by $u$.

Put $E=Q-uP$, now of degree at most two. Expanding the definition of $R$ in $P$ gives $P^3+D' P^2+B'P+C'$ with coefficient degrees at most $3,4,5$ in that order after the cubic, and $C'_5=-y E_2^2$. To see the lower-degree consequence, absorb the cubic into $(P+D')P^2$. At degrees nine and eight the degree-three and degree-two parts of $P+D'$ must vanish. The rest can therefore be absorbed into the coefficient of $P$, which must have degree at most three because degree seven is absent. Its degree-three part is a nonzero constant times $u^3$. Returning to the original normalization gives $R_5|_{y=0}=u^3 A|_{y=0}$. Now divide the degree-twelve equation for reading 11 by $u^8 y^2$ and set $y=0$. In $r(PQ-yR)_6$ this leaves $A|_{y=0}$, while $r^2$ contributes $u^2$ and the other terms disappear. The result cannot equal a nonzero multiple of $d^2$, proving $\theta=0$.

Hence $J'=-Iu$ by degree eight, leaving $I Q(Q-uP)$. Its degree-seven term $I\tau q u^3$ is the only one linear in $y$, so $I\tau=0$. The remaining degree-seven terms must cancel exactly, since $q=up$. In particular a combination of $P^2$ times an input and a constant multiple of $PQ$ reduces to a multiple of $P(Q-uP)$. That last polynomial is absorbed into $P$ times a quadratic **if $\tau=0$**.

When $\tau\ne0$ this last reduction needs one extra step. Write the coefficient of $P(Q-uP)$ as $\mu$. It contributes $\mu p\tau u^3$ at degree six and can be kept as part of the expression $P Z$ with $Z_3=\mu\tau u^3$. Thus the full normal form, up to ordinary input terms of degree at most three, is
\[
          R=a_0P^2+Q W+P Z,\qquad
          \deg W\le2,\quad Z_3=\mu\tau u^3,\quad
          W_2=(1-\mu\tau)u^2-a_0uy.
\]
Here $a_0$ is a scalar coefficient. In particular
\[
 R_5|_{y=0}=u^3 A|_{y=0}+(1-\mu\tau)\tau u^5.
\]
Again $r(PQ-yR)_6$ must occur with nonzero coefficient since the other terms give no $d^2u^8 y^2$ at the normalized pure leaders. Dividing by $u^8 y^2$ and setting $y=0$ shows
\[
                     A|_{y=0}=c_3 d^2+c_4 u^2,\qquad c_3\ne0.
\]

### A second chart removes the apparent escape

Set $u=0$ and denote restrictions by bars. Then $\bar P,\bar Q$ have degree at most two and $\bar R$ has degree at most four. The complete degree-five part before restriction is
\[
 R_5=2a_0pA+B W_2+qW_1+\mu\tau u^3 A+pZ_2.
\]
It is divisible by $u^2$. Divide the degree-twelve equation by $u^7 y^2$ and restrict to $u=0$. All terms vanish except a multiple of $y\,(\bar A a_0+\bar Z_2)$. Indeed $R_5/u^2$ there is $y(a_0\bar A+\bar Z_2)$, whereas $(pB+qA)/(u^2 y)$ vanishes. Thus $\bar R_4=\bar A(a_0\bar A+\bar Z_2)=0$.

On this chart the old cubic representing reading 11 has degree at most seven. Its only possible degree-seven part comes from $PQR-yR^2$ and $P^2 R$. If an order-eight pivot 7 was subtracted, its coefficient must therefore be zero, since reading 11 itself restricts to degree six. A pivot 5 has degree six already. Hence
\[
         \bar R_3\,(\bar A\,\bar Q_2-y\bar R_3+c_5\bar A^2)=0.
\]
Since $y$ does not divide $\bar A$, we conclude $\bar A\mid\bar R_3$ even when the latter vanishes.

If the pivot was 5 then reading 7, possibly adjusted by reading 5, has leading monomial $a^2\rho^2y^4$ up to scalar on this chart. To produce degree eight the only possibilities are $\bar R_3^2$ times one of the two quadratic parts. A degree-nine cubic in $\bar R$ would be isolated if $\bar R_3\ne0$, and otherwise degree eight is unreachable. The forced factor $\bar A$ containing $d^2$ is impossible. If the pivot was 7, reading 5 is itself an old cubic. Restrict further to $d=y=0$ in this chart. There $P$ has degree at most one, $Q$ and $R$ degree at most two. To see the resulting obstruction without an extra assumption on $Q_2$, if $\bar R_3\ne0$ the displayed identity forces $\bar Q_2|_{y=0}=-c_5\bar A|_{y=0}$, so only $R^3$ could contribute degree six. Its top term cannot be $a^2e^4$.


If $\bar R_3=0$, all three coordinates at $u=0$ have degree at most two. Let $U=\bar A,V'=\bar Q_2,W'=\bar R_2$. The two homogeneous degree-six responses force both $(ady)^2$ and $(ae^2)^2$ into the cubic span of these three quadratics. Over the rational function field in the inputs the span of their differentials would contain the differentials of $ady,ae^2$ by division. Those two together with $dU$ are independent even on $y=0$ at generic nonzero $a,d,e$, because there $U=c_3d^2$ and $d(ady)=ad\,dy$. They thus span the same differential space. Wedge with these three differentials and then restrict **the coefficients** to $y=0$. Every differential of $V',W'$ there must annihilate $2a\partial_a-e\partial_e$. A quadratic on that hyperplane killed by this operator is independent of both $a,e$, since the least positive-degree monomial in them of weight zero is $ae^2$. The same holds for $U$. They cannot generate $a^2e^4$ there. This closes the last case at quotient dimension one.

This forces **both quotient words** $u,u^3$ simultaneously at index 34. At dimension two the single-pivot argument giving reading 11 in the old algebra no longer applies. In particular it would be incorrect to discard the cases where 11 itself is an independent pivot. A next test is to require consistency of the degree-seventeen cancellation $VB-R^3$ and the linear one on the same degree-five part $R_5$.

### Two independent directions cannot be installed together

In fact the whole flag now fails. Here the omitted readings can include 11 itself. Instead of assuming its leading part is available in old cubics, use the same definition of $V$ twice.

If the dimension is two, normalize the multipliers to a linear $L$ (a constant can be absorbed in the old cubic space) and a formal quadratic $Z$ with substituted top cubic $C$. Both $VL$ and $VZ$ must agree with old cubics in every degree above twelve. Comparing degrees sixteen and eighteen gives $q=pL$ and $r=pC$. Since all three leading forms have degree exactly one in $y$, $L,C$ are independent of $y$. From $pq=Jr$ we obtain
\[
                p=J D,\qquad q=J D L,\qquad r=J D^2 L,\qquad C=D L
\]
where $D$ is a quadratic independent of $y$.

Put $A=P_2$, $B=Q_3$. Recall $V=PR^2+\lambda Q^2 R+\text{terms of degree at most thirteen}$. Compare degrees fifteen in $VL-QR^2$ and seventeen in $VZ-R^3$. At fifteen only a multiple of $pr^2$ can be absorbed, and at seventeen there is no further term. This gives
\[
 B-LA=\chi p+\lambda J L^2,\qquad
 R_5=A C+p(Z_2+\lambda L^2)
\]
for a constant $\chi$. In particular both $p$ and $B-LA$ vanish modulo $J$.

The old quadratic representation of $Z$ must now use a cancellation at degree seven. Otherwise, as in the [degree list](campaign58_calibrations.md#a-necessary-cancellation-at-index-34), the only sources of its cubic part are $p$ and $B-LA$, impossible for $C$. The terms at seven, $PQ$ and $-JR$ with a common nonzero coefficient, have to cancel also at six against $P^2,R$. Write
\[
               p B+qA-JR_5=\alpha p^2+\delta r .
\]
Substitute the two formulas above, divide by $p$ and restrict to $J=0$. We get $A|_{J=0}=\delta D$ since $C=DL$. Thus $A=\delta D+J D_1$ with $D_1$ linear.

Make the invertible affine input change $Y=J+\delta$, retaining the other six inputs. Subtract an affine input polynomial from $P$ so it becomes **exactly** $P=Y(D+\widetilde D_1)$, where $\widetilde D_1$ is linear. Indeed the only terms to correct after the shift and multiplication have degree at most one. These operations preserve every formal degree budget used here. Still $Q_4=YDL$ and now $Q_3$ is divisible by $Y$ since its restriction is $B|_{J=0}-\delta DL=0$. In these coordinates the quadratic representation just found takes the form
\[
 Z=b(PQ-YR-\alpha P^2)+Q U+P V_1+E,\qquad
 b\ne0,\quad\deg U,\deg V_1\le1,\quad\deg E\le2 .
\]
In fact the constant term accompanying $R$ has been included in $Y$ by precisely the same $\delta$. Bars in the rest of this argument mean setting $Y=0$ after the affine change. Let $F=\bar Q_2$.

We show $\bar R_4=D F$ directly from the actual cubic definition of $R$. Write its terms
\[
  \theta P^3+S Q^2+T PQ+N P^2+Q W+P X+I_0
\]
where $S,T,N$ are affine, $W,X$ at most quadratic and $I_0$ at most cubic in the inputs. The higher words $Q^3,P Q^2,P^2 Q$ have isolated degrees and cannot occur. Degree nine requires $S_1$ proportional to $Y$ because $\theta Y D+S_1 L^2=0$. Write $I=S_0$. Divide the degree-eight cancellation by $Y^2$ and restrict to $Y=0$. Since $P_2,Q_3$ are divisible by $Y$ we obtain $\bar T_1=-I L$. Next divide degree six by $Y$ and restrict. The surviving terms give
\[
         D^2 L=D L(\bar W_2+2 I F)+D F\bar T_1 .
\]
For example $S_1 Q^2$ contributes nothing here since $\deg \bar Q\le2$. Thus $\bar W_2+I F=D$. But $\bar P=0$ and $\bar S=I$, proving $\bar R_4=F(\bar W_2+I F)=D F$.

Finally divide degree five of the displayed formula for $Z$ by $Y$ and restrict. Its left side vanishes and its right side becomes
\[
                       b(D F-\bar R_4)+D L\bar U_1 .
\]
Hence $\bar U_1=0$. Restrict the entire expression for $Z$ to $Y=0$. It now has degree at most two, although its cubic part $C=DL$ is independent of $Y$ and nonzero. This contradiction disposes of the second possibility. **Of the previous 37 equal flags, at most 36 remain.** A useful return test on another flag is to normalize its first pivot to an exact linear factor by an affine input change, then require the next pivot to respect the fourth-degree restriction of the same installed coordinate.

## Larger omissions at the other flags

The [calculation](fiftynine/hinges.py) keeps the 37 previous flags and their two exact orders. For the 17 with zero cubic surplus above fifteen and older degrees at most seven, use every subset of proposed nonconstant multiplier leaders of size $d$ up to **five**, and every possible omission of $d$ of the five readings. Paid multipliers live in the space of old quadratics. If row reducing that space creates a new pivot, it consumes one duplicate among the original product leaders strictly above it. Sorting targets and surplus in descending order is the matching test. This also applies to the cubic space. Demand **all** products of each selected multiplier with each old generator or input there, in addition to the non-omitted leading readings after elimination. These demands concern the whole vector space and do not require individual rows to have separate scalar prices. Distinct pivots each need an independent row. Both priority orders must pass with the same omitted readings and the same multiset of multiplier degrees by the total degree filtration. The actual words within a degree can differ.

The record keeps counts for each priority, the number of common degree and omission patterns, the number of paired word assignments and the surviving patterns. At dimensions one and two the final list also intersects with the [existing exact volume tests](campaign58_calibrations.md#the-price-of-a-quotient-direction), retaining the larger graph bound $6^7\,3^2\,5$ for indices 1 through 5. There is no assumption of a cost-three definition after eliminating the third coordinate in those five cases. At larger dimensions the tests are flag obstructions alone. This is complementary to the complete coefficient argument at 34. No conclusion that a four-coordinate cubic lift exists follows from the surviving patterns.

Before the new coefficient exclusion the common tables at 34 had four degree-and-omission patterns in dimension one and seven in dimension two. In the 17 directly priced flags, indices 14,37,43 lose all one-dimensional patterns while retaining six two-dimensional and six three-dimensional ones each. Only 3,12,28 retain any five-dimensional patterns, six apiece. These values count patterns in the tests applied, without any higher-dimensional volume requirement. The volume cut at index zero uses the ordinary cap, and that index already fails at the larger cap. Nothing here prices the remaining twenty flags as though the surplus-free hypothesis held for them.

The formal calculation is one way of returning [the context question](context/README.md) to representation design. The two large signs need different fifth-reading values at the same direction. Once the value is charged on the common chart, the ambiguity disappears and one bounded polynomial suffices. In the cubic problem two individually affordable directions require incompatible coefficients on the same zero hyperplane. Each example tests an installed function again at a second observation, with no free change of its coefficients.
