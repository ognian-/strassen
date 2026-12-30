# A prime-power measurement in one quaternionic cup

[Assessment](../../campaign57_gln.md) · [The two-point formula in gln](cup.md) · [LV observations](../../campaign55_waves.md) · [Frozen tests](covariance_design.md) · [First-return filters](delays.md)

The same two-point measurement that detects a relative phase can read the entire finite wave from Campaign LV. There is a sharp limit on passing to infinitely many frequencies. **One exponentially weighted integral in log time makes the required Hilbert norm finite.** A second difference on integer labels recovers the individual prime-power weights from the integrated signal. The loss of resolution in a finite truncation can therefore be measured.

The deductions here use the classical explicit formula. The interpretation inside the model is conditional on the specified clauses of [Results.Definitions](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Definitions.lean#L59-L60). The classical equivalences below can also be proved directly, independently of the submitted proofs. In particular we do not assume RH to prove a converse.

## Arithmetic and spectral definitions agree unconditionally

Use $x=e^t\ge1$, $\psi(x)=\sum_{n\le x}\Lambda(n)$, with $\Lambda(p^j)=\log p$ and zero otherwise. Write
\[
 E(x)=\psi(x)-x+\log(2\pi)+\tfrac12\log(1-x^{-2}),\qquad
 C=2+\gamma_E-\log(4\pi).
\]
The integrable endpoint in $E$ causes no problem. Define
\[
 B(t)=\sqrt x\left(C+\int_1^x E(u)\frac{du}{u^2}\right)
     =\sum_\rho\frac{\exp((\rho-1/2)t)}{\rho(1-\rho)} . \tag{1}
\]
The second expression includes **every** nontrivial zero with its multiplicity. For negative $t$ extend evenly. The sum converges absolutely and locally uniformly by [the zero counting estimate](https://www2.math.uu.se/~ast10761/analtalt23/lecture_notes.pdf#page=191). Symmetry follows by pairing $\rho$ and $1-\rho$.

Here is a justification that avoids differentiating a conditionally convergent series. Use the [Hadamard logarithmic derivative](https://people.math.harvard.edu/~elkies/M259.02/zeta2.pdf#page=2) and the standard [explicit formula convention](https://www.math.kth.se/math/GRU/2008.2009/SF2724/primenumbers.pdf#page=17). Let $\xi(s)=s(s-1)\pi^{-s/2}\Gamma(s/2)\zeta(s)/2$ include the two pole-clearing factors. The difference of its logarithmic derivatives at $1$ and $0$ gives $\sum 1/[\rho(1-\rho)]$. The functional equation makes this twice $\xi'(1)/\xi(1)$ and expansion at $1$ gives $C$. For $\Re s>1$,
\[
  \int_1^\infty E(x)x^{-s-1}dx
  =-\frac{\zeta'(s)}{s\zeta(s)}-\frac1{s-1}
      +\frac{\log(2\pi)}s-\frac12\sum_{\nu\ge1}\frac{1}{\nu(s+2\nu)}
  =-\sum_\rho\frac{1}{\rho(s-\rho)} .
\]
The first identity integrates the prime-power steps and the elementary terms. For the second, the logarithmic derivative of the gamma factor cancels the last series. The constant in the zeta logarithmic derivative at zero is $\log(2\pi)$. Integrating the arithmetic definition of $B$ against $e^{-(s-1/2)t}$ on $t\ge0$ yields
\[
 \frac{C-\sum_\rho1/[\rho(s-\rho)]}{s-1}
   =\sum_\rho\frac{1}{\rho(1-\rho)(s-\rho)} .
\]
This is also the transform of the continuous spectral expression. Uniqueness proves (1). In particular $B(t)e^{-t/2}\to0$ at positive infinity by dominated convergence. Thus for $t\ge0$
\[
 B(t)=-\int_0^\infty e^{-u/2}Y(e^{t+u})\,du,\qquad
 Y(x)=E(x)/\sqrt x .
\]
Here the improper integral is obtained by taking a finite upper limit first. Away from the jumps $(\partial_t-1/2)B(t)=Y(e^t)$. The one-sided derivatives jump by $\Lambda(n)/\sqrt n$ at $t=\log n$, $n>1$.

The connection with [Suzuki, Theorem 1.1](https://arxiv.org/pdf/2206.03682#page=1) and [the associated Hilbert space construction](https://arxiv.org/pdf/2209.04658#page=2) is precise. With $z_\rho=(\rho-1/2)/i$, the increments $C-B(t)$ use $(1-\cos(z_\rho t))/(z_\rho^2+1/4)$. Suzuki's function uses the denominator $z_\rho^2$. The difference has two continuous derivatives by the zero count. The denominators encode the same prime-power derivative jumps, with the sign reversed for the increment. These classical precedents matter when assessing the construction. No priority claim is made.

## The exact energy bill

Assume RH in this paragraph. Group equal positive ordinates $\gamma$ with multiplicities $m_\gamma$. The logarithmic wave at cutoff $T$ in LV is
\[
 Z_T(t)=-2\Re\sum_{0<\gamma\le T}\frac{m_\gamma e^{i\gamma t}}{1/2+i\gamma}
        =(\partial_t-1/2)B_T(t),\qquad
 B_T(t)=2\Re\sum_{0<\gamma\le T}\frac{m_\gamma e^{i\gamma t}}{1/4+\gamma^2}.
\]
In the [cup geometry](cup.md) choose a unit vector $x_\gamma$ for each positive frequency. Write $U(t)=U(\mathrm{real}(t))$ and use a unit reference $(u,Ju)$ in a positive frequency. For complex coefficients $a_\gamma$, set
\[
 X=\sum_\gamma\sqrt{|a_\gamma|}\,x_\gamma,\qquad
 V=\sum_{a_\gamma\ne0}\frac{a_\gamma}{\sqrt{|a_\gamma|}}\,Jx_\gamma .
\]
Then $\omega(u,Ju)=1$ and $\omega(X,U(-t)V)=\sum a_\gamma e^{i\gamma t}$. Both ordinary off-diagonal Hermitian products within the two tuples vanish. At fixed widths the ordinary terms in the mixed volume are constant in $t$. The admissible lower thresholds for the widths can depend on the tuples and their representatives. A bounded common threshold over all times is not assumed. Its residual is $-8\varepsilon$ times the real part of this sum. The choice $a_\gamma=m_\gamma/(1/2+i\gamma)$ gives $4\varepsilon Z_T$. With marked $y_\gamma=c_\gamma Jx_\gamma$ use the relative phases from the [two-point experiment](cup.md) in both the coefficients and reference.

For this **complex coefficient** with the indicated one-sided spectrum the minimum possible $\|X\|\|V\|$ is $\sum |a_\gamma|$. Indeed for the frequency projections of $U(-t)$ the contributions are inner products of projections of $JX$ and $V$. Bessel and Cauchy–Schwarz bound the sum by the norm product. Equivalently take time means against the individual exponentials and apply the mean ergodic theorem. The displayed square-root split attains equality. Even when only a real trace is needed, combining the two signs still bounds the sum of absolute complex Fourier coefficients of the real part by the same norm product.

* For the original wave, partial summation of $N(T)=\frac{T}{2\pi}\log(T/(2\pi))-\frac{T}{2\pi}+O(\log T)$ gives minimum product $\log^2(T/(2\pi))/(4\pi)+O(1)$. No fixed finite-energy pair can realize the full prescribed spectrum. A matrix coefficient is also continuous, whereas the prime-power residual has jumps.
* For the integrated wave, the positive-frequency cost through **all** heights is $C/2$. We have $V=JX$ and $B(t)=2\Re\langle JX,U(-t)JX\rangle$. Its residual is $-4\varepsilon B(t)$. A multiplicity $m$ needs a coefficient of magnitude $m/(1/4+\gamma^2)$ even if we choose a single unit vector at that frequency. An alternative is to use $m$ independent vectors each with unit multiplicity.

The infinite vector exists by completeness. This conditional interpretation uses the [nonempty joint model](Cup.lean), the equality of zero orders with the specified eigenspace ranks, and the sharp presentation clause. It does not construct an arithmetic representative with a finite stopping rule. Conversely that joint model already forces any nontrivial zero onto the line, since unitarity and the real section forbid a nonzero eigenvector of a different real weight. This reasoning is distinct from the direct [Hecke proof in the clone](../../campaign57_gln.md).

## Recovering the integer weights without taking a derivative

For $z\in[0,1]$ set
\[
 J_0(z)=(1+z)\log(1+z)-(1-z)\log(1-z)-2z
\]
with $0\log0=0$. Its derivative is $\log(1-z^2)$. Integrating the step function on the arithmetic side of (1) gives a finite expression
\[
 B(\log x)=\sqrt x\left(
  1+\gamma_E-\log x-\frac{\log(2\pi)}x-\frac12J_0(1/x)
       +\sum_{n\le x}\Lambda(n)(1/n-1/x)\right).
\]
Consequently put
\[
 A(x)=\sqrt x\, B(\log x)+x\log x+\tfrac x2 J_0(1/x).
\]
This is affine plus the exact sum of ramps $\sum_n(\Lambda(n)/n)(x-n)_+$. Thus
\[
 \boxed{n\,[A(n+1)-2A(n)+A(n-1)]=\Lambda(n),\qquad n\ge2.}
\]
This is ordinary incidence of three consecutive samples with the bend of a ramp. It uses no numerical differentiation of the zero series. Normalizing the answer by $\log n$ gives $1$ at primes, $1/j$ at a prime power of exponent $j$, and zero away from prime powers. The encoding already contains that arithmetic information. An identity with an infinite sum does not give a finite certification by a specified list of ordinates.

For example, assuming RH the absolute truncation error for $B$ is bounded by the omitted mass $C-C_T=O(\log T/T)$ uniformly. Passing through the integer second difference amplifies that bound by at most $4n\sqrt n$. With any fixed finite list, expanding the powers $(n\pm1)^\rho$ instead shows the recovered weights tend to **one** with error $O_T(n^{-1/2})$. The constant comes from $n\Delta^2(n\log n)$, and each spectral contribution has leading term $-2\cos(\gamma\log n)/\sqrt n$ per positive pair. Fixed truncation approximates the average of the weights at this resolution. It cannot track individual weights in the tail.
