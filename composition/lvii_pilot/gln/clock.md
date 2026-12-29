# Exact differential order of a shared clock

[Theory 365](file:///home/ogi-agent/poly_complex/poly_complex/theory365-synthesis.md#L17) · [The archived scale experiment](../../campaign11_rdic_fox.md) · [Jet witnesses](clock.py) · [Data](../../../artifacts/campaign57_pilot/gln_clock.json) · [Related linear calculation](legendre.md)

The earlier Gamma–GEM analysis separates a scale mixture from finite Fox H sums under specified Mellin hypotheses. The [differential-equation route](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/PCurvature/Statement.lean#L10-L15) in `gln` suggests a different test. How many derivative coordinates are intrinsically needed to describe the scale response, even if a nonlinear equation is allowed?

**Every nonconstant mixture below has finite nonlinear differential order and infinite linear differential order.** The exact nonlinear order has two parts. Two coordinates are needed per active scale. One more is needed per independent multiplicative amplitude, with independence over the rationals. A difference between shared and independent clocks can have strictly higher differential order than their ratio. This result uses a continuation and rank argument, without assuming the validity of any global theorem in the clone.

## Statement

Put
\[
 \Psi(v)=\frac12\int_0^\infty e^{-x}\log(1+3v/(4x^2))\,dx,\qquad
 L_u(v)=\exp(-u\Psi(v)).
\]
Fix finitely many distinct positive scales $e_j$. For $v$ a real vector write $M_v(t)=\exp[-\sum_j v_j\Psi(e_j t)]$. Thus multiplication adds vectors. Consider a ratio $H=P/Q$ of finite sums of these modes with constant complex coefficients, $Q\ne0$. Merge equal vectors. Work in the group algebra of the finitely generated additive group of exponents, a Laurent polynomial ring. Cancel common factors and divide both sums by a common monomial so that zero belongs to the combined support. Equivalently, one can work in the lattice of differences after removing a common monomial first and then reducing there.

Let $r$ count coordinates appearing nontrivially in the resulting exponents, and $h$ be their rational span dimension. The least $n$ such that
\[
      H,H',\ldots,H^{(n)} \quad\text{are algebraically dependent over }\mathbb C(t)
\]
is
\[
                              \boxed{2r+h}.
\]
Thus $n$ is the least derivative order in a nonzero polynomial differential equation for $H$. There is no linear differential equation over $\mathbb C(t)$ for $H$ unless it is constant. These are statements on analytic germs at positive regular points. No sampling at the singular point is assumed. Compare [general arithmetic of D-algebraic functions](https://arxiv.org/abs/2301.02512) for the distinction between an order bound from a construction and the minimum order.

### Examples at fixed $u>0$

In the first four rows write $S=L_u((a+b)t)$ and $I=L_u(at)L_u(bt)$ for $a,b>0$.

| Observation | $r$ | $h$ | Order |
|---|---:|---:|---:|
| $S-I$, $a\ne b$ | 3 | 2 | 8 |
| $S/I$, $a\ne b$ | 3 | 1 | 7 |
| $S-I$, $a=b$ | 2 | 2 | 6 |
| $S/I$, $a=b$ | 2 | 1 | 5 |
| Positive-mode sum on extended A at 2 | 1 | 1 | 3 |
| Positive-mode sum on extended B at 2 | 0 | 0 | 0 |
| Unscaled 16-point Walsh example at 2 | 4 | 4 | 12 |
| Ratio for $(0,1,4,4)$ over $(0,2,2,5)$ after dropping units | 4 | 3 | 11 |
| $L_1(t)+L_1(4t)+L_1(9t)$ | 3 | 3 | 9 |
| $L_1(t)+L_{\sqrt2}(t)$ | 1 | 2 | 4 |

For the archived sums the order is three times the number of distinct positive exponents, regardless of their multiplicities. At fixed $t$ in the external variable $u$ the original finite sum instead has a constant-coefficient linear equation. Both the observation and the independent variable matter.

## Proof

### 1. The source of the three coordinates

Let $t=z^2$, $c_j=\sqrt{3e_j/4}$, $f_j=-\Psi(e_jz^2)$ and $r_j=f_j'$, with derivatives now taken in $z$. This algebraic change preserves the first order of dependence by the triangular chain rule over $\mathbb C(z)$ and algebraicity over $\mathbb C(t)$. Differentiating the integral in $c=c_j z$ and substituting $x=cs$ gives
\[
 F(c)=\int_0^\infty\frac{e^{-cs}}{1+s^2}\,ds,\qquad
 F''+F=1/c,\qquad
 r_j=-c_jF(c_jz),\qquad r_j''+c_j^2r_j=-c_j^2/z .
\]
Variation of constants gives $F(c)=\sin c\,\log c+$ an analytic germ. Indeed $(\cos c-1)/c$ and $\sin c/c$ are regular. Integrating once, continuation around zero in $z$, denoted by $T$, sends
\[
 f_j\ \mapsto\ f_j-2\pi i(1-\cos(c_jz)),\qquad
 M_v\ \mapsto\ m_v M_v,\quad
 m_v=\exp\left(-2\pi i\sum_j v_j(1-\cos(c_jz))\right).
\]
This is two turns in $t$. All $m_v$ are single-valued. For distinct vectors their ratio is nonconstant by independence of exponentials at the distinct frequencies $\pm c_j$ and 0. For a single clock mode $M$ with coefficient 1 the identity
\[
              (M'/M)''+c_j^2 M'/M=-c_j^2/z
\]
already gives a nonlinear equation of order three by clearing denominators.

### 2. Independence of the derivative coordinates

Set $E=\mathbb C(z,e^{\pm ic_j z}:1\le j\le r)$. It is a rational function field in $z$ and the exponentials of an integral basis of the group generated by the frequencies. The basis frequencies are rationally independent, so a Laurent relation after clearing coefficients would be a relation among distinct exponential functions with polynomial coefficients. Repeated constant-coefficient differentiation annihilates all but one term while keeping a nonzero polynomial on the last. This also handles frequencies that are multiples of one another.

The $2r$ functions
\[
      e^{\mp ic_j z}(r_j'\pm ic_jr_j)
\]
have derivatives $-c_j^2 e^{\mp ic_jz}/z$. No nontrivial constant linear combination of these derivatives is a derivative in $E$. Use the valuation at the **formal** divisor $z=0$ in the rational function field, keeping the exponential variables independent. A rational function with a pole there differentiates to a pole of one higher order since differentiation of a coefficient in the exponentials does not lower the $z$ valuation. A regular function differentiates to a regular one. The proposed combination has a simple pole, its numerator a nonzero sum of distinct Laurent monomials. This is a divisorial calculation. Evaluating all exponentials at the analytic point $z=0$ before the test could cancel the residue.

For clarity, the antiderivative criterion here has a short proof, also compare [Kolchin–Ostrowski](https://arxiv.org/abs/0811.3004). In the field of meromorphic germs the constants are $\mathbb C$. If antiderivatives were algebraically dependent over $E$, take a polynomial relation with least leading monomial in a graded monomial order, normalized to be monic there. Differentiate coefficients and variables, replacing each variable derivative by its prescribed element of $E$. The leading monomial drops, so the resulting polynomial must be identically zero. Its top degree forces the previous top coefficients to be constant. The degree below then expresses a nontrivial constant combination of the prescribed derivatives as the derivative of a coefficient in $E$, by taking a nonzero partial derivative of the positive-degree top form. Contradiction. The transformation from $r_j,r_j'$ is invertible, so these too are algebraically independent over $E$.

### 3. Independence of the amplitudes

Take a $\mathbb Z$-basis $v^1,\ldots,v^h$ of the lattice generated by the normalized exponents. The $M_{v^a}$ are algebraically independent over $E(r_j,r_j')$. Indeed a relation after clearing denominators would be a finite sum of distinct $M_v$ with polynomial coefficients in $r_j,r_j'$ over $E$. Applying $T^n$ gives an exponential polynomial in $n$ with bases $m_v$ and coefficients polynomial in $n$ over the field of germs. The coefficients are polynomial because the logarithmic derivatives change additively by $n$ times single-valued functions. Distinct nonzero bases give independent exponential polynomials by successively applying powers of shift minus a base. All coefficients at $n=0$ would vanish, contradicting §2.

Since $M_v'/M_v=\sum_j v_jr_j$, the differential field generated by the $2r+h$ coordinates over $\mathbb C(z)$ is closed under differentiation. This proves the upper bound.

### 4. Every coordinate is visible in the scalar jets

Extend the coefficient field to $E$ for the rank test. Independence in §§2–3 makes the following variations legitimate derivations on a rational function field. They all kill $E$ and commute with differentiation.

* For each amplitude basis element independently give it logarithmic variation 1 and the other coordinates variation zero.
* For scale $j$ and $U=\cos(c_jz)$ or $\sin(c_jz)$, vary $r_j,r_j'$ by $U',U''$ and every amplitude $M_v$ by $v_j U M_v$. The commutation check uses $U''+c_j^2U=0$.

Their $2r+h$ responses on $H$ are linearly independent over $\mathbb C$. To see this suppose a constant combination $\delta$ annihilates $P/Q$. Then $P$ divides $\delta P$ and $Q$ divides $\delta Q$ in the Laurent ring over $E$, and their quotients agree. Coprimality is unchanged here, since we can use the lattice containing all normalized exponents in which the initial cancellation was made. If that ambient lattice is larger, extend the amplitude linear forms rationally to it. Each variation preserves monomial support or removes terms. By taking maxima and minima in every exponent direction the common quotient can only be a scalar in $E$. The zero exponent in the support forces that scalar to vanish. Consequently at every remaining exponent $v=\sum m_a v^a$ we have
\[
       \sum_a d_a m_a+
       \sum_j v_j\big(B_j\cos(c_jz)+C_j\sin(c_jz)\big)=0 .
\]
Distinct frequencies, activity of each coordinate and generation of the exponent lattice force all constants to vanish.

The Wronskian of these responses is nonzero. For analytic germs this follows by taking constant linear combinations of distinct leading orders and using the resulting Vandermonde determinant on the falling factorials. Since the variations commute with differentiation, this Wronskian is the matrix determinant of the variations on the first $2r+h$ jets, starting at order zero. A polynomial relation over $\mathbb C(z)$ of least positive total degree among those jets would give a nonzero gradient annihilating the matrix, impossible in characteristic zero. This proves the lower bound.

### 5. Infinite linear order

A finite-order homogeneous linear equation would place all iterated continuations in a finite-dimensional vector space over $\mathbb C$ at a regular point. Thus some nonzero constant polynomial in $T$ would kill $H$. For a Laurent polynomial the distinct multipliers immediately preclude this. For rational functions work over the larger field of single-valued meromorphic functions on a small punctured disc. The amplitudes are still algebraically independent over it by the same continuation argument without any derivative coordinates. In the corresponding Laurent ring $T$ scales every monomial by $m_v$. A nonunit irreducible denominator has infinite orbit up to associates. A finite orbit would preserve its finite support up to a translation, necessarily zero, and force a nonzero power of a ratio of two different multipliers to be one. Independence of the frequencies excludes this. In an orbit of pole factors choose the largest translate occurring in the denominator of $H$. In a finite relation the largest translated pole from that orbit occurs only in the last summand and cannot cancel. The same excludes inhomogeneous linear equations with rational forcing by homogenization.

## Relation to the Lean argument and checks

This uses the distinction between a genuine variation and one induced by a change of frame, central to [the effective deformation hypothesis](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/PCurvature/ZeroEstimate/Defs.lean#L10-L27). Here the rank is proved by explicit analytic variation. The [clone's zero estimate](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/PCurvature/ZeroEstimate/Main.lean#L11-L31) additionally involves a named system, flatness, irreducibility, tameness, heights, a jet cutoff and exponential approximation. No import of that estimate into the clock argument is asserted. There is a revealing linear control. The system for $(1,r_j,r'_j)$, cleared by $z$, has a square-zero residue with entry $-c_j^2$ in position $(3,1)$. For rational positive scales, after clearing denominators, the higher matrix at zero is nonzero for almost every prime by the [residue calculation](legendre.md). Its failure of the flatness test agrees with logarithmic continuation.

The program reads the [four archived histograms](../../../artifacts/campaign11/rdic_fox_pilot.json) and computes sensitivity matrices by Taylor convolution at $z=1$ over two residue fields at declared synthetic initial data. It checks full predicted rank in the first jets and stability for three more jets. These are exact checks of the variational formulas at test states. The proof of the order at the actual transcendental solution uses §§2–4. This strengthens the analytic side of the Fox line. It neither changes the [priced protection experiment](../../campaign56_foxhold.md) nor excludes every form of special-function representation.
