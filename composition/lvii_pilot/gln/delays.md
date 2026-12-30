# Can a single return layer retain the global zeta test?

[Wave and cup](covariance.md) · [First-return polygons](../../campaign56_returnlayers.md) · [Niven controls](../../campaign57_niven.md) · [Proposed test](covariance_design.md) · [Calculations](covariance.py) · [Data](../../../artifacts/campaign57_pilot/gln_covariance.json)

**Yes, under a precise rule about direction.** Observe a complete set of delays and keep only the primitive layer at one fixed period. Even an eventual one-sided bound on one sampled value per ring suffices. Yet the same filter can completely miss an infinite family of local prime-power jumps. Thus preserving an analytic decision and preserving the integer record impose different requirements. This is an equivalence with RH. It supplies no proof of the required bound.

## A filter built by incidence

Fix $m\ge1$ and a delay $h>0$. On a cyclic board of length $m$, let $c_m(j)$ be the sum of the $j$th powers of the primitive $m$th roots of unity. Keep the **address zero of the primitive projection** of the past values of (1) from [the wave calculation](covariance.md),
\[
 D(t)=\frac1m\sum_{j=0}^{m-1} c_m(j) B(t-jh),\qquad
 P_m(z)=\sum_{j=0}^{m-1}c_m(j) z^j .
\]
This is one real value. The sign of $j$ in the delay is part of the instrument. The primitive set is closed under conjugation. Grouping by first occurrence and inverting gives
\[
 c_m(j)=\sum_{d\mid(m,j)}d\,\mu(m/d),\qquad
 D(t)=\sum_{d\mid m}\mu(m/d)\frac d m\sum_{0\le l<m/d} B(t-ldh).
\]
Thus both the root calculation and the signed union of subgroup averages give the very same operation. The absolute coefficient sum after collecting entries is
$L_m=2^{\omega(m)}\varphi(m)/m$, by the prime-power formula and multiplicativity. The $\omega(m)$ in this expression counts distinct primes.

The key is a half-plane inequality. For $|z|<1$,
\[
 \frac{P_m(z)}{1-z^m}
    =\sum_{\lambda\ {\rm primitive}}\frac1{1-\lambda z},
 \qquad
 \Re\frac1{1-w}=\frac12+\frac{1-|w|^2}{2|1-w|^2}>\frac12.
\]
No zero of $P_m$ lies in the open unit disk. An exponential with exponent $\rho-1/2$ acquires multiplier $P_m(e^{-h(\rho-1/2)})/m$. It cannot vanish for $\Re\rho>1/2$. Exactly the same argument works for a nonempty conjugation-symmetric collection of board frequencies with nonnegative weights of positive total mass, equal on conjugate frequencies. For signed weights it needs a separate check.

## Sparse measurements and a one-sided converse

Let $\Theta=\sup_\rho\Re\rho$ and $\alpha=\Theta-1/2$. Let $t_j$ increase to infinity and $t_{j+1}-t_j=O(e^{-\eta t_j})$ for some fixed $\eta>0$. A reading $d_j$ may be $D(t_j)$ or **any convex combination** of values from $|t-t_j|\le K e^{-\eta t_j}$, even if the weights change with the ring. Then
\[
 \boxed{\quad\limsup_{j\to\infty}
    \frac{\log(1+\max\{d_j,0\})}{t_j}=\alpha .\quad} \tag{2}
\]
The same result holds for the negative part. These readings use (1) with all zeros. Any fixed finite central approximation would be bounded automatically. In particular RH is equivalent to the eventual bound $d_j\le C L_m$, with $C=2+\gamma_E-\log(4\pi)$ from the wave. The forward implication follows by the absolute sum under RH, for all times. The reverse needs only an upper bound growing slower than every positive exponential.

**Examples.** Take a single address from every square Ulam ring, the mean, any moving arc mean, or an arbitrary point on each of the rings $r=j^a$ with fixed positive integer $a$. Indeed the centre $t_j=\log(4j^{2a})$ has spacing $O(1/j)$ and the log width of the ring is $O(j^{-a})$. This works for each separate one of the 36, 60 and 70 clocks. Taking only the sequence $t_j=jh$ would fall outside this proof. A signed within-ring contrast whose weights sum to zero also falls outside it.

### Why the sparse converse works

First bound the continuous values using all zeros, without assuming RH. Equation (1) gives $|D(t)|=O(e^{\alpha t})$ for $t\ge0$. For $|v|\le1$ it also gives
\[
 |D(t+v)-D(t)|\le K' e^{\alpha t}|v|^{1/2}.
\]
Indeed each exponential difference contributes the minimum of a constant and a constant times $(1+|\rho|)|v|$, after removing the common growth estimate. The zero count gives $\sum_\rho(1+|\rho|)^{-3/2}<\infty$. Finite delays change only the constant. Thus a gap as above costs at most $O(e^{(\alpha-\eta/2)t})$. The same estimate applies between any averaged reading and a nearby value.

Suppose $\alpha>0$ and the positive part in (2) had smaller upper exponent. Interpolation gives $D(t)\le K'' e^{b t}$ for some $b<\alpha$, increasing $K''$ to cover the initial interval. The Laplace transform of $D$ has the meromorphic continuation
\[
 H(z)=\sum_{\rho}
 \frac{P_m(e^{-h(\rho-1/2)})}
 {m\,\rho(1-\rho)(z-(\rho-1/2))} .
\]
Indeed (1) holds evenly for negative times, and the sum of transforms converges normally away from the listed points. There is a genuine pole at each shifted zero with positive real part, since equal zeros add with multiplicity and the multiplier cannot vanish. There is no positive real pole. On the real interval $0<s<1$ the alternating zeta series and its prefactor give $\zeta(s)<0$.

For clarity, the one-sided step uses the following elementary Landau argument. The Laplace transform of $K''e^{bt}-D(t)\ge0$ is $K''/(z-b)-H(z)$ initially on $\Re z>\alpha$. Its abscissa of convergence is at most $\alpha$, and at least $\alpha$ because poles occur with real parts arbitrarily close to it. A nonnegative transform must be singular at its finite real abscissa. Otherwise take a point just to its right with a Taylor disk extending to the left of the abscissa. Expanding towards the left gives integrals of the nonnegative Taylor terms of the exponential. Monotone convergence would give convergence to the left. Here the displayed meromorphic function is regular at the abscissa, a contradiction. Replacing $D$ by $-D$ gives the other sign. For $\alpha=0$ the elementary growth bound already gives equality. The argument does not require the supremum to be attained by any zero.

## What changes under reversal?

The opposite orientation reads $B(t+jh)$ and has multiplier $P_m(e^{h(\rho-1/2)})/m$. For $m=6$,
\[
 P_6(z)=(1-z^6)(2-z)/(1-z+z^2)
\]
as a polynomial after cancellation. Taking $h=\log16$ kills the growing test mode with exponent $1/4+2\pi i/h$. Reversing the observation retains this mode because the argument is now $1/2$. This is a control on the allowed exponential family. It makes no claim that an actual zero occurs there.

A different control works on the critical line. A clock kills an exact periodic mode when its sampled frequency lies on a discarded board character. For example $m=6$ at a half turn has zero multiplier. Thus even the direction that guarantees (2) need not reconstruct all central frequencies or their multiplicities.

## An exact classification of the lost local jumps

Take $h=\log q$ for an integer $q>1$. Beyond all initial delays, the jump in the derivative of $D$ at $t=\log n$ is
\[
 \frac1{m\sqrt n}\sum_{\substack{0\le j<m\\q^j\mid n}}
      c_m(j)q^{j/2}\Lambda(n/q^j). \tag{3}
\]
There are no endpoint singularities here because $n>q^{m-1}$. On late powers of $p$ when $q=p^a$, every surviving $\Lambda$ equals $\log p$, giving coefficient $P_m(\sqrt q)$. In the whole integer grid
\[
 \boxed{P_m(\sqrt q)=0
      \ \Longleftrightarrow\ (m,q)=(6,4)\text{ or }(12,2).}
\]
The two normalized filters are in fact the same operation on a different board. Since $P_{12}(z)=2P_6(z^2)$ their nonzero delays and collected coefficients coincide. Neither detects the late powers of two in (3). Each still gives the full global test (2). For $m=36$ the same six-site filter reappears if fractional lags are allowed, by taking $h=\log4/6$.

**Proof.** Write $m=dr$ with $r$ its squarefree radical. By the primitive root identity $P_m(z)=dP_r(z^d)$. Put $R=q^{d/2}>1$. Since the sum of $1/(1-\lambda R)$ over primitive $\lambda$ is $\Phi'_r(1/R)/(R\Phi_r(1/R))$, it suffices to classify $\Phi'_r(1/R)=0$.

First let $R$ be integral. For squarefree $r$, logarithmically differentiating the cyclotomic factorization at $1/R$ gives
\[
 0=\sum_{e\mid r}\mu(r/e)e\,\frac{R^r-1}{R^e-1}.
\]
Every term except $e=r$ is divisible by $\Phi_r(R)$. Hence $\Phi_r(R)\mid r$. For any prime $p$ common to these two numbers, reduction gives $\Phi_r(X)\equiv\Phi_{r/p}(X)^{p-1}\pmod p$. As $p\nmid r/p$, the order of $R$ modulo $p$ is exactly $r/p$. Thus only the largest prime $p$ dividing $r$ is possible and $\Phi_r(R)\le p$. The linear cases $r=1,2$ give no zero. For $r>2$, $R\ge3$ is excluded by $\Phi_r(R)>(R-1)^{\varphi(r)}\ge 2^{p-1}>p$. For $R=2$,
\[
 \Phi_r(2)\ \ge\ 2^{\varphi(r)}\prod_{j\ge1}(1-2^{-j})
 \ \ge\ (9/32)2^{\varphi(r)} .
\]
For the last inequality take the first two factors, then bound the remaining product below by one minus the remaining sum. This excludes $p\ge7$. At $p=5$ the cases of degree four are $r=5,10$ with values $31,11$. The others have degree at least eight. At $p=3$ we have $r=3,6$, and only $r=6$ works, since $\Phi'_6(1/2)=0$.

If $R$ is irrational then $R^2$ is integral and both signs of $1/R$ would be roots of the derivative. For odd $s>1$ and $r=s$ or $2s$, use $\Phi_{2s}(x)=\Phi_s(-x)$ and $\Phi_s(x)\Phi_s(-x)=\Phi_s(x^2)$. Differentiation gives $\Phi'_s(1/R^2)=0$, which the integral case excludes for odd $s$. This leaves $r=6$ and $q^d=4$, giving exactly the two stated clocks.

A finite number of exceptional samples on a sparse board does not affect (2). Infinitely many altered observations require a new check on the gaps or on the multiplier. Equation (3) also explains why an observation designed to retain a global obstruction can still require a supplementary local reading. The entire delayed signal with a known initial interval, in contrast, is invertible by recursion because $c_m(0)=\varphi(m)>0$.
