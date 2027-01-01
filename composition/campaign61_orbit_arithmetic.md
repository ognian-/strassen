# The arithmetic behind one supported vector

[Section test](campaign61_orbit.md) · [Scope §5.1](lxi_hodge/scope.md#51-one-rational-vector) · [Integer checks](sixtyone/orbit.py)

**The relative coefficient field already needs a cube root.** Work relative to the character field $K=\mathbb Q(\zeta)$ for $\zeta=e^{2\pi i/33}$. A nonzero rational vector in [Theory 146's orbit](lxi_hodge/README.md#historical-sources), written in the raw monomial residue basis, has projective coefficient field $K(\sqrt[3]{11})$ over $K$. With the Tate normalization the absolute coefficients require degree six over $K$. For determinant tests one can remove two common factors. What remains is in $K$, and each conjugate contributes one of just two valuation costs at three.

## What is measured

Let $X\subset\mathbb P^5$ have equation $F=\sum_{i=0}^5 x_i^{33}=0$. Put $U=(\mathbb Z/33)^\times$, $a=(19,7,13,10,28,22)$ and $v(t)=ta$ in least positive residues for $t\in U$. All have sum 99. Use integral singular homology of $X(\mathbb C)$ as the marking. For $\alpha$ in the rational primitive summand with these twenty characters write
\[
  \alpha=\sum_{t\in U} c_t\,\omega_t,\qquad
  \omega_t=\operatorname{Res}\frac{x^{v(t)-\mathbf1}\Omega}{F^3},\qquad
  \Omega=\sum_{i=0}^5(-1)^i x_i\,dx_0\wedge\cdots
                            \widehat{dx_i}\cdots\wedge dx_5 .
\]
Residue here divides a positively oriented tube integral by $2\pi i$. We integrate this class itself. If instead a cycle is paired against test forms, the resulting linear functional must be converted through the intersection pairing. Complementation exchanges $t$ and $-t$. The [pairing proof](campaign61_orbit.md#why-the-raw-coefficients-are-the-right-ones) verifies the common scalar up to a nonzero constant for the local test.

Use the positive affine simplex $\sum_{i<5}x_i^{33}=1$ with $x_5=-1$. Orient its interior by the first four real variables. Its alternating translates $S=\prod_{i<5}(1-\tau_i^{-1})\Delta$, $\tau_i:x_i\mapsto\zeta x_i$, form the Pham cycle. Each face cancels at its zero coordinate. The translates generate primitive homology by [Sertöz, Corollary 4.8](https://arxiv.org/pdf/1803.08068#page=18). Write $q=v_5(t)/33$, $\beta=3-q$,
\[
 G_t=\prod_{i<5}\Gamma(v_i(t)/33),\qquad
 \Psi=\prod_{i<5}(1-\zeta^{-a_i}),\qquad
 \sigma_t(\zeta)=\zeta^t .
\]
The following direct calculation fixes even the common factor in our convention. In this chart $\Omega=dx_0\wedge\cdots\wedge dx_4$. The last monomial contributes $(-1)^{v_5(t)-1}$. Substitute $x_i^{33}=s z_i$ on a radial tube over the simplex, with $\sum z_i=1$. The Jacobian of $(s,z_0,\ldots,z_3)\mapsto (s z_0,\ldots,s z_4)$ is $s^4$. Thus the integral separates into the simplex beta integral $G_t/\Gamma(\beta)$, five factors $1/33$, and the residue of $s^{\beta-1}/(s-1)^3$ at one. This substitution can first be made in the interior. All exponents $v_i(t)/33-1$ exceed $-1$, and the radial tube extends to each face with the same branch of $s^{1/33}$, so boundary integrals match on the signed translates. Consequently
\[
 I_t=\int_S\omega_t=
 \frac{(-1)^{v_5(t)-1}}{33^5}\sigma_t(\Psi)\,
      \frac{\binom{\beta-1}{2}}{\Gamma(\beta)} G_t
 =\frac{(-1)^{v_5(t)-1}\sqrt3}{4\pi\,33^5}
      \sigma_t(\Psi)\,G_t\Gamma(q).
 \tag{1}
\]
The second expression uses $\binom{\beta-1}{2}/\Gamma(\beta)=1/(2\Gamma(1-q))$ and $q=1/3,2/3$. Compare the character dependence and change of the final coordinate in [Sertöz, Propositions 4.13 and 4.17, Theorem 4.19 and (4.4.16)](https://arxiv.org/pdf/1803.08068#page=21). The common power of the degree in (1) is taken directly from the five substitutions. It drops out of every relative calculation.

In fact the first coordinate alone distinguishes the twenty characters since 19 is invertible modulo 33. Put $e_j=\int_{\tau_0^j S}\alpha\in\mathbb Q$. Then
\[
 c_t I_t=\frac1{33}\sum_{j=0}^{32} e_j\zeta^{-19tj}
         =\sigma_t(\Psi u)
\]
for a single $u\in K$. Every $I_t$ is nonzero, so $u\ne0$ whenever $\alpha\ne0$ and all $c_t$ are then nonzero. Conversely every $u\in K$ gives rational evaluations on **all** translates by taking a field trace. The residue class annihilates the ambient homology, so this gives a rational Betti vector. Even the direct observation count can be reduced from 33 to twenty consecutive translates. The restricted exponential matrix is Vandermonde on twenty distinct roots. Fewer rational linear readings cannot be injective on the twenty-dimensional rational space.

## Both triplications and the eleventh multiplication

Define $p(t)=[t\bmod11\in\{1,3,4,5,9\}]$. Write $G_E=\prod_{b\in E}\Gamma(b/33)$ for a set of first-five entries, with
\[
 A=\{5,14,20,23,26\},\quad B=\{2,8,17,29,32\},\quad
 C=33-A,\quad D=33-B.
\]
Direct reduction gives the following table.

| $t\bmod3$ | $p(t)=0$ | $p(t)=1$ | $q$ |
|---:|---|---|---:|
|2|$A$|$B$|$1/3$|
|1|$D$|$C$|$2/3$|

Apply [Gauss multiplication](https://dlmf.nist.gov/5.5#E6) with $z=s/33$ at each $s$ in the five nonzero squares mod 11. Of the three lifts of $s$ one is a multiple of three. Its factor is $\Gamma((3^{-1}s\bmod11)/11)$ and these factors cancel the five $\Gamma(s/11)$. The representatives sum to 22, giving $G_A G_D=(2\pi)^5\sqrt3$. Nonsquares sum to 33 and give $G_B G_C=(2\pi)^5/\sqrt3$. Thus with $R=G_A/G_B$,
\[
 G_D/G_C=3/R,\qquad
 R=\sqrt3\prod_{b\in B}2\sin(\pi b/33),\qquad
 R^2=3\prod_{b\in B}(1-\zeta^b)(1-\zeta^{-b})
 \tag{2}
\]
by [reflection](https://dlmf.nist.gov/5.5#E3). Each cyclotomic factor is a unit since $\Phi_{33}(1)=1$. Moreover $\eta=e^{\pi i/33}=-\zeta^{17}$ gives
\[
 R=-(1+2\zeta^{11})\prod_{b\in B}(\eta^b-\eta^{-b})\in K .
\]
The [exact reduction](sixtyone/orbit.py) of this product verifies $R^2-12R+3=0$. To reproduce it by hand, in increasing powers of $\zeta$ through degree 19 the coefficient list is
\[
 (3,0,0,-2,0,2,-4,4,0,-2,4,-2,-2,4,0,-2,2,-4,0,4).
\]
Square and reduce using $\Phi_{33}(z)=(1-z^{33})(1-z)/((1-z^3)(1-z^{11}))$. The terms with $b=32,2$ give $R\le\sqrt3(2\pi/33)(4\pi/33)2^3<6$. Hence
\[
        r_2=R=6-\sqrt{33},\qquad r_1=3/R=6+\sqrt{33}.
\]
Both have norm $3^{10}$ to $\mathbb Q$. The order-five map $\tau=\sigma_{16}$ fixes both. Its action cannot exchange two roots.

Now $A\cup B\cup\{11\}$ comprises all eleven lifts of $2\bmod3$. Multiplication at $z=2/33$ gives
\[
  G_A G_B\Gamma(1/3)=(2\pi)^5\,11^{-1/6}\Gamma(2/3).
\]
Consequently the positive real number $b=\sqrt3\,G_A\Gamma(1/3)/(2\pi)^3$ satisfies
\[
 b^2=3 R\sqrt[3]{11}/\sqrt{33}, \qquad
 \sqrt3\,G_D\Gamma(2/3)/(2\pi)^3=3/b.
\]
Combining with (1), the full coefficient law is
\[
 (2\pi i)^2 c_t=
 \frac{-2\cdot33^5}{b}\ \sigma_t(u)\,r_{t\bmod3}^{p(t)}
 \begin{cases}
  1&t\equiv2\bmod3,\\
  -b^2/3&t\equiv1\bmod3.
 \end{cases}                                                     \tag{3}
\]
Changing the global orientation changes $u$ by a sign. Reversing the orientation of just one of the character projectors would change the comparison.

In particular, ratios across the two rows require and suffice to adjoin $\sqrt[3]{11}$ to $K$. An abelian extension of $\mathbb Q$ cannot contain the nonnormal real cubic field, so this has degree three. The second step is genuinely quadratic. In $K(\sqrt[3]{11})$ extend the conjugation of the real quadratic field that sends $\sqrt{33}$ to $-\sqrt{33}$ by fixing $\sqrt[3]{11}$. Such an automorphism exists since the cubic is still irreducible. It commutes with complex conjugation on the indicated generators and therefore preserves reality. It sends $b^2$ to a negative real number. This is impossible for the square of a real element of that field. Any one nonzero scaled coordinate in (3) generates $K(b)$ over $K$. This is a calculation of the field of the class in the chosen de Rham coordinates. It does not construct an algebraic representative over that field or an integral cycle.

## The valuation rule

Each entry $c_t$ of a collision matrix connects a column $w$ to a row $z=w+v(t)$. A nonzero term of a square minor uses the same rows and columns once each, and
\[
       z_5-w_5=11+11[t\equiv1\bmod3].
\]
Hence all its terms contain exactly the same common factors from (3), including the power of $-b^2/3$. Cancel these before using field arithmetic. A permutation term now has norm $N(u)^m3^{10j}$ for an $m$-row minor of cost $j=\sum p(t)$. Signs have norm one. Two terms of unequal cost cannot cancel.

For longer determinants, three has order five modulo eleven and its powers are exactly the squares. In $\mathbb Q(\zeta_{11})$ there are two primes above three, with residue fields of order $3^5$. This follows also by splitting the ten primitive roots into two Frobenius orbits. Adjoining $\zeta_3$ gives total ramification of degree two at each prime, by $T^2+3T+3$ for $\zeta_3-1$. Compare the [cyclotomic splitting and ramification formula](https://openmaths.org/courses/NT-ANT/cyclotomic-fields.html). The decomposition subgroup at either prime consists of the labels with $p=1$. Its reduction mod 11 must preserve one Frobenius orbit and all such maps extend since the prime above each base prime is unique.

Write $v_\mathfrak p(3)=2$. Equation (2) gives $v_\mathfrak p(r_1)=v_\mathfrak p(r_2)=1$. Let $a_+,a_-$ be the valuations of $u$ at the chosen prime and the other prime. The valuation of the remaining term of cost $j$ is
\[
        m a_-+(1+a_+-a_-)j.
\]
At the other prime the two $a$'s exchange. Their two slopes add to two. At least one prime gives **strictly positive** slope for every minor of this vector. A unique minimum-cost permutation therefore proves nonvanishing. No assumption on the height, denominators or integrality of $u$ is needed.

## The last fifteen degree-33 blocks

[The enumeration](campaign61_orbit.md#the-exhaustive-test) leaves three blocks up to the five rotations. In a row $A4+B16$ read $A c_4+B c_{16}$ with $A,B,C$ now column unknowns. Each list gives a sufficient square submatrix. Put
\[
 x_i=\tau^i u,\qquad y_i=\sigma_7 x_i,\qquad X_i=x_i\bar x_i,\qquad
 Y_i=y_i\bar y_i,
\]
with indices mod five. In particular $X_i>0$ and $Y_i=\sigma_{-7}X_i$. Since $-7\equiv4\bmod11$, all ten real numbers have the same valuation at any fixed prime over three. Multiplying the labels by 16 shifts every index together.

**A normalized trace at three.** Take $A4+B16$, $A17+B29+C2$, $B1+C7$. Singular would give
\[
 c_4 c_{29} c_7-c_4 c_2 c_1-c_{16}c_{17}c_7=0.
\]
After cancelling (3) this says $(X_3-X_1)y_0=r_1 x_3\bar x_4 x_0$. Conjugate and multiply, then shift by $\tau$. The differences $D_i=X_{i+3}-X_{i+1}$ would satisfy
\[
               D_i^2 Y_i=r_1^2 X_{i+3} X_{i+4} X_i .
\]
Let $v(X_i)=v(Y_i)=h$. Then $v(D_i)=h+1$. Because step two visits every index, all $X_i/X_j$ reduce to one. The same holds for $Y_i/Y_j$ since $\sigma_{-7}$ fixes the prime. Dividing consecutive equations gives $(D_{i+1}/D_i)^2\equiv1$. The five ratios have the same residue, as $\tau$ fixes both signs. Their product is one, forcing the sign to be positive. Now $0=\sum_i D_i/D_0$ reduces to $5$ in characteristic three. This is impossible.

**An ordinary positive trace.** Take $A4+B2$, $A17+C2$, $A31+B29+C16$. Divide the determinant by $c_2$. Equality to zero would require $c_2c_{31}=c_4c_{29}+c_{17}c_{16}$. This gives $X_4=X_3+X_1$. Sum the five conjugates under $\tau$. One copy of the strictly positive sum would equal two.

**A signed tie in the residue field.** Take $A17+B10$, $A26+B19+C31$, $A29+C1$. The determinant is
\[
          c_{17}c_{19}c_1-c_{10}c_{26}c_1+c_{10}c_{31}c_{29}.
\]
The costs are $1,2,1$. Use the positive-slope prime. The first and last terms have the same sign. Pair labels $(17,29)$, $(19,10)$, $(1,31)$ in their ratio. Within each pair the class factors cancel and the labels differ by a power of 16. For any nonzero $z\in K$, the reduction of $\tau^j(z)/z$ is a square. Indeed divide $z$ by the requisite power of the uniformizer $\zeta_3-1$, fixed by $\tau$. A finite-field automorphism preserves the two nonzero square classes, so the two reduced units are in the same class. The ratio of the two minimal terms is a square. It cannot be $-1$ in a field of $243\equiv3\bmod4$ elements. The tie therefore still excludes singularity.

These arguments work for any one nonzero rational vector before imposing extra invariance on its support. None holds merely because the twenty labels are present.
