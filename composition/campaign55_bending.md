# When does the dimension of a periodic Julia set read order?

[Periodic spiral assessment](campaign55_spirals.md) · [Explore two curves](campaign55_curves.html) · [Transfer calculation](lv_pilot/bending.py) · [Evidence](../artifacts/campaign55_pilot/bending.json) · [Tests](../test_lv_marked.py)

## A periodic quadratic comparison

Take prescribed complex centres $c_j$ and weights $w_j$, periodic of period $L$. For small **real** $t$ use
\[
 f_{j,t}(Z)=c_{j+1}+(Z-c_j)^2+t w_j,\qquad
 g_{j,t}(z)=z^2+t w_j.
\]
At phase $j$ the relative coordinate is $z=Z-c_j$. Changing origins alone cancels in the return. Choose $v_j=c_{j+1}-c_j$ and $w_j=v_j\exp(i\gamma\log p_j)$ for given positive departure labels $p_j$. Keep the complex axes fixed. The [Collatz-preserving maps](campaign55_julia.md) form a separate family.

**Result.** Write $J_t$ for the Julia set of the degree-$2^L$ period return starting at phase zero. Then
\[
 \boxed{\dim_H J_t
 =1+\frac{t^2}{4L\log 2}\sum_j|w_j|^2
 +\frac{3t^3}{8L\log2}\Re\sum_j w_j^2\overline{w_{j+1}}+O(t^4).}
\]
Include the seam from $L-1$ to zero. The remainder is for a fixed finite list. We use [Ruelle's analytic repeller framework](https://www.ihes.fr/~ruelle/PUBLICATIONS/74.pdf) and [Rugh's proof of Bowen's formula](https://annals.math.princeton.edu/2008/168-3/p01). The calculation of periodic coefficients below is a project deduction. The single-step quadratic term agrees with the [classical calculation for $z^2+c$](https://www.impan.pl/~rams/warsaw-lectures.pdf#page=2).

Continue the repelling orbit $z_j(0)=1$ by the implicit function theorem, since the return derivative is $2^L$. If $\mu(t)=\prod_j2z_j(t)$, differentiation of $z_{j+1}=z_j^2+tw_j$ gives
\[
 z'_{j+1}(0)=2z'_j(0)+w_j,\qquad
 (\log\mu)'(0)=-\sum_j w_j .
\]
Thus the [measured power](campaign55_spirals.md) is exactly the squared magnitude of this log derivative divided by the squared path length.

## From the circle to the Julia set

On the unit circle let $D(u)=u^2$. Seek $h_j(u)=u\exp(\eta_j(u))$ close to the identity with $g_{j,t}\circ h_j=h_{j+1}\circ D$. Solve
\[
 \eta_j(u)=\tfrac12\eta_{j+1}(u^2)+
 \tfrac12\log(1-tw_j u^{-2}\exp(-\eta_{j+1}(u^2))).
\]
Use the logarithm near 1. In periodic tuples of Hölder functions with exponent $0<\alpha<1$ and angular distance, the derivative of the right side in $\eta$ at zero has norm at most $2^{\alpha-1}<1$. The implicit solution is analytic near $t=0$. Iteration from zero uses only strictly negative even frequencies in $\eta_j$. In particular
\[
 [t]\eta_j=-\sum_{n\ge1}2^{-n}w_{j+n-1}u^{-2^n}.
\]

For the [viewer](campaign55_curves.html) there is a uniform bound. If $\max_j |tw_j|\le.12$, the sup ball $\|\eta\|_\infty\le.2$ maps into itself, since $(.2-\log(1-.12 e^{.2}))/2<.2$. The derivative norm there is below $.59$. Forty iterations in exact arithmetic leave error at most $.2\cdot.59^{40}$ in the **logarithms at the sampled angles**. This excludes floating-point error and interpolation between angles. It makes no quantitative claim about the dimension remainder.

For distinct circle points some forward doubling puts their shorter angular distance in $[2\pi/3,\pi]$. Below $\pi/3$ the distance doubles, and between $\pi/3$ and $2\pi/3$ the next one is at least $2\pi/3$. The image points at that phase cannot coincide since each moved by at most $e^{.2}-1$. This proves injectivity. The curves expand under the maps since $2|h_j|\ge2e^{-.2}>1$. All $2^L$ preimages of each point of the phase-zero curve lie on it by the conjugacy and degree. Repelling periodic points are dense there by the circle model, so the curve lies in the Julia set. Conversely, off this closed completely invariant curve all iterates omit any three of its points, yielding normality by Montel's theorem. This identifies the full Julia set. The same proof at each phase gives the same dimension, also seen from the local diffeomorphisms between phases.

## The pressure calculation

Write $b_j=\log|h_j|$ and
\[
 A_{j+1}(u)=-\log(1-tw_j/h_{j+1}(u)).
\]
From the conjugacy,
\[
 -b_j=(\Re A_{j+1})\circ D+b_j-b_{j+1}\circ D.
\]
The last difference telescopes on a whole orbit up to bounded endpoints. After removing the constant part of the geometric potential the normalized transfer at trial dimension $s$ is
\[
 T_j f=\exp(s\Re A_{j+1})\,\mathcal L f,\qquad
 \mathcal L f(u)=\tfrac12\sum_{x^2=u}f(x).
\]
The return pressure is $L(1-s)\log2$ plus the log of the leading eigenvalue of $T_{L-1}\cdots T_0$. Write $T_j r_j=\rho_j r_{j+1}$ with each $r_j$ of Haar mean one. The product of $\rho_j$ is that eigenvalue. At zero the densities are constant, and on mean-zero functions $\mathcal L$ contracts the Hölder seminorm by $2^{-\alpha}$. Inverting identity minus the linearized normalized return by its geometric series gives a local analytic family. The densities stay positive, so comparison with constants gives the same growth rate on iterates of 1.

The operator $\mathcal L$ kills odd frequencies and halves even ones. Put $B_j=\exp(s\Re A_{j+1})$. At first order its coefficient is $s\Re(w_j u^{-1})$. At second order the analytic logarithm contributes
\[
 [t^2]A_{j+1}=\tfrac12 w_j^2u^{-2}
  +w_j\sum_{n\ge1}2^{-n} w_{j+n}u^{-(1+2^n)}.
\]
Thus
\[
 [t^2] B_j=\frac{s^2}4|w_j|^2+
 \left(\frac{s}{2}+\frac{s^2}4\right)\Re(w_j^2u^{-2})
 +\text{odd frequencies of magnitude at least three}.
\]
The cubic coefficient of $B_j$ has zero mean. The logarithm has only negative modes, its linear and quadratic parts have disjoint frequency magnitudes, and the cube of a first harmonic has zero mean.

At order one the normalized output density equals the first harmonic, which vanishes on the next transfer. At order two only the displayed frequency two survives the next transfer after removing the mean. It then has frequency one, so it cannot propagate another step on its own. This solves the periodic recursion, including $L=1$. The only cubic contribution to the normalization is its pairing with the next first harmonic. Since $\int\Re(a/u)\Re(b/u)=\Re(a\bar b)/2$ in normalized Haar measure, one obtains
\[
 \sum_j\log\rho_j
 =\frac{s^2t^2}{4}\sum_j|w_j|^2+
 \left(\frac{s^2}4+\frac{s^3}8\right)t^3
 \Re\sum_j w_j^2\overline{w_{j+1}}+O(t^4).
\]
The unique pressure zero is $s=1+O(t^2)$. Substitution proves the result.

## What the two centre choices do

At $\gamma=0$, the five displacements for the two [LIV switches](campaign54_flows.md) are
\[
 (1,2i,2-2i,1,-4),\qquad (1,2+2i,-2i,1,-4).
\]
They have equal Fourier power on the open steps and equal discrete cyclic power after closure. Both energies are 30. Their real cubic sums are **4 and $-6$**. For all sufficiently small $t>0$ the first Julia set has larger dimension, with difference
\[
 \frac{3}{4\log 2}t^3+O(t^4).
\]
**The ordering reverses throughout $14.134724\le\gamma\le14.134726$**, an interval containing the [first positive zeta ordinate](https://www.lmfdb.org/zeros/zeta/list?N=1&limit=5). The real cubic sums lie respectively in $[.192,.197]$ and $[5.130,5.135]$ by [rational enclosures](../artifacts/campaign55_pilot/crossing.json). Use the same [phase estimate](campaign55_spirals.md#preserve-every-local-integer-trajectory) at the midpoint. Each approximate unit phase has error at most $d=3\cdot10^{-10}+5\cdot10^{-6}$ over the band. The error of the cubic sum is at most $120((1+d)^3-1)$ by expanding the three phase factors and using $\sum |v_j|^2|v_{j+1}|\le4\cdot30$. The dimension ordering follows at sufficiently small positive $t$ for each such frequency. This reversal uses a specified phase convention. Multiplying all labels by a constant rotates the complex cubic sum even though the measured power is unchanged.

For $k$ switches $s_j=\pm1$ before closure, the unmarked displacements per block are $1,1+s_j+2i,1-s_j-2i,1$ with final chord $-4k$. Direct substitution gives energy $16k^2+14k$ and real cubic sum $16k^2-16k-1-5\sum s_j$. Up through order three the dimension sees the **count** of choices. It misses their arrangement at a fixed count. With phase labels the new ordered term uses $\exp(i\gamma(2\log p_j-\log p_{j+1}))$. This supplies a concrete next comparison with the earlier signed lags, including what happens if the compass is forgotten.

### Independent transfer check

The checker uses the two literal inverse roots, bypassing the circle conjugacy. At $s=1$ conjugate the inverse transfer by $|z|^{-1}$ to get the average over the two square roots of $z-tw$ multiplied by $|1-tw/z|^{-1}$. On a monomial $z^{-a}\bar z^{-b}$ with integral difference, odd difference vanishes. For even difference the two series have exponents $-(1+a)/2$ and $-(1+b)/2$ in the binomial factors. Retain degrees through three. Averaging the output over the target unit circle keeps $a=b$. The second traversal minus the first includes one complete cyclic seam at these orders. The [tests](../test_lv_marked.py) also enumerate the numerical inverse trees and continue the repelling orbit directly. These are checks on the proof, with no numerical estimate of the full Julia dimension at a selected finite $t$.
