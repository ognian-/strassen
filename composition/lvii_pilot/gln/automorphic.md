# What an automorphic wave measures

[Global comparison](langlands.md) · [Local normalization](normalization.md) · [Arithmetic wave](covariance.md) · [Angles](ordinates.md) · [Twist prices](real_traces.md) · [Scale and erasures](shift_grid.md)

There are two distinct uses of a measured wave. Its long-time growth can detect a zero off the central line. Its short-time angles can read local Frobenius traces. **At a rational prime power the second measurement gives one sum over places.** The extra inputs in the induction and twisting arguments have an operational role. They are needed to separate labels even when the time measurement is exact.

This is a deduction in classical analysis. The Lean files cited below specify the normalization and the targets for comparison. The deductions on this page are external to the formalization.

## The contract with the supplied definitions

Read [Results.Main](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Main.lean#L132-L149), [order](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L21843), [completion, poles, conductor, dual and the main assertions](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L22046-L22080), and [the local determinant](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L1234-L1243) together. In the notation of `Riemann A x T`, put $c=1/2-x$, $X(s)=\Xi(c+s)$, and clear the specified polar factors just once. They are already present in $\Xi$. The dual centre is $1-c$. The scalar $x$ here is a **real** normalization shift. The imaginary translations below serve as different observations.

* First suppose $X$ is nonzero entire of order at most one with zeros $\lambda$ counted with multiplicity in a vertical strip $|\Re\lambda|\le b$. For example, nonvanishing sufficiently far right for both completions and the nonvanishing epsilon factor in their functional equation give this strip. The concentration on the central line in the submitted `equation` is a separate, much stronger clause. We do not assume it when testing for that line.
* For the arithmetic statement require the usual finite product of shifted gamma factors at infinity, the stated polynomial and an Euler product nonzero with absolutely converging logarithmic derivative in some right half-plane. Require that the determinant is the determinant of an actual endomorphism of the indicated subspace. The conductor clause identifies the actual local factors. The proofs of these analytic and representation-theoretic hypotheses for a given input are separate. A `HasProd` at each point alone is insufficient to justify termwise logarithmic differentiation.
* For angles assume also the central-line condition and the indicated zero-count asymptotic. In particular a finite divisor is allowed in the growth argument but excluded from the angle normalization.

These distinctions matter for the other direction of the comparison. The project can test a class of measurements without supplying the completed object, the local correspondence or its functional equation.

## The resolvent on the line and away from it

For real $R>b$ define on the **whole** real axis
\[
 B_X(t)=\sum_\lambda\frac{e^{\lambda t}}{R^2-\lambda^2},\qquad
 A_X(t)=\tfrac12\Re(B_X(t)+B_X(-t)).
\]
The series converge absolutely, locally uniformly, since order at most one gives $\sum_{|\lambda|>1}|\lambda|^{-1-\epsilon}<\infty$ for every $\epsilon>0$. Keep the complex $B_X$ for decoding. A real symmetrization is useful only for the growth test. With $L=X'/X$ let $p$ interpolate $L$ linearly at $-R,R$. Then
\[
  \int_0^\infty B_X(t)e^{-st}\,dt
       =\frac{L(s)-p(s)}{R^2-s^2},\qquad \Re s>b. \tag{1}
\]
Indeed subtract the interpolant in the logarithmic derivative of the genus-one Hadamard product. This cancels each constant, including the exponential factor. For a single pole, subtracting $(s+\lambda)/(R^2-\lambda^2)$ from $1/(s-\lambda)$ gives exactly $(R^2-s^2)/((s-\lambda)(R^2-\lambda^2))$. The zero at the centre, if present, contributes its multiplicity divided by $R^2$ to the wave. The apparent exceptional point $s=R$ is removable.

The classical comparison is [Suzuki, Theorems 1.1 and 4.1](https://arxiv.org/pdf/2209.12832#page=1), on screw functions and explicit formulas with a different kernel. His Theorem 1.1 assumes no real zeros away from the centre. Also see [Booker, Definition 1.3](https://arxiv.org/pdf/1308.3067#page=3) for the distributional treatment of local and archimedean terms. The following sign choice permits real off-centre zeros in the test itself.

## One retained layer gives a one-sided test

Fix any primitive return filter from [the delay experiment](delays.md), past-directed with $h>0$ and period $m\ge1$. Apply it to $A_X$. Let $d_j$ be its sampled or locally averaged value on the exponentially fine mesh specified there. Set $\alpha=\sup|\Re\lambda|$ with zero for an empty divisor. Then
\[
 \limsup_{j\to\infty}
   \frac{\log(1+\max\{d_j,0\})}{t_j}=\alpha. \tag{2}
\]
In particular a constant upper bound on the late readings is equivalent to all zeros being central. This supplies a test, with no bound assumed available from arithmetic.

The proof warrants care about a potential real pole. Symmetrization adds copies at $\lambda,-\lambda,\bar\lambda,-\bar\lambda$ with positive quarter multiplicities. At coincident exponents their denominators and filters agree. All poles with positive real part survive since $P_m(e^{-h\lambda})\ne0$ there. A **positive real** pole has positive residue since $R^2-\lambda^2>0$ and $P_m$ is positive on $(0,1)$ by the primitive-root formula. The upper growth bound is immediate. Absolute convergence with an extra factor $(1+|\lambda|)^{1/2}$ gives a modulus at most $C e^{\alpha t}|u|^{1/2}$ for shifts $|u|\le1$ at $t\ge0$. If $\alpha>0$ and the exponent of the positive readings were smaller, interpolation would give the full filtered function $D(t)\le K e^{at}$ with $a<\alpha$. The Laplace transform of $K e^{at}-D(t)$ has abscissa $\alpha$, by the surviving poles and the upper bound. Nonnegativity forces a singularity at the real abscissa as in [the proof of the delay bound](delays.md#sparse-measurements-and-a-one-sided-converse). Either the transform is regular there, or it has a simple pole of **negative** residue, tending to $-\infty$ from the right. Both are impossible. A real positive exponential alone illustrates why one should not automatically claim the negative-part version here.

This works for any nonempty symmetric selection of clock frequencies with nonnegative weights constant on conjugate pairs. Under the central-line condition, $B_X$ itself is positive definite with $|B_X(t)|\le B_X(0)$. A real even test can detect the presence of a growing exponent while losing orientation of the Euler coefficients.

## Which local information survives?

Use the finite place $v$ with $q_v=p^{f_v}$ and put $H_v=(V_v^{I_v})\cap\ker N_v$. Write $F_v$ for Frobenius on $H_v$, in the convention of the actual determinant. Let $J_X(h)=B'_X(h+)-B'_X(h-)$ at $h>0$. Then
\[
  \boxed{J_X(h)=
  \sum_{\substack{v,\ j\ge1\\ j\log q_v=h}}
     (\log q_v)\,q_v^{-jc}\operatorname{tr}(F_v^j).} \tag{3}
\]
In particular no agreement of unramified classes can be extended to a rule ignoring $\ker N$ at a ramified point. For instance in [the normalized rank-two example](normalization.md), killing the nilpotent can enlarge the visible space even if semisimple Frobenius stays fixed.

To prove (3), take $(R^2-\partial_t^2)$ in (1) with the wave cut off to $t\ge0$. Use distributions so initial terms are concentrated at zero. On $t>0$ the inverse transform of $p$ vanishes. The polar logarithmic derivative is a sum of exponentials. The shifted gamma terms have smooth inverse transforms there. For $\Gamma(us+v)$ with $u>0$ the logarithmic derivative on this interval contributes $-e^{-vt/u}/(1-e^{-t/u})$ by the digamma expansion. On compact subintervals of $t>0$ this and all derivatives converge normally as sums of exponentials. A conductor exponential contributes only at zero. The remaining logarithmic derivative is
\[
 -\sum_{v,j\ge1} (\log q_v)\operatorname{tr}(F_v^j)q_v^{-jc}e^{-s j\log q_v}.
\]
It is the transform of **negative** point masses. Hence $B_X$ is smooth between the marked times, continuous and piecewise smooth at each one, with (3) as its derivative jump. This derivation uses no assumption on the real parts inside the strip.

At $h=a\log p$ remove the known factor $(\log p)p^{-ac}$. The result is
\[
 C_a=\sum_{v\mid p,\ f_v\mid a}f_v\operatorname{tr}(F_v^{a/f_v}),\qquad
 -\sum_{a\ge1}C_a U^a/a
   =\log\prod_{v\mid p}\det(1-F_v U^{f_v}). \tag{4}
\]
If $D$ bounds the total degree, the first $D$ readings determine the inverse polynomial. Restoring coefficients recursively involves the same division by the degree seen in [the formal logarithm of polygon returns](frobenius.md). Conversely that product determines all jumps on this ray. Two linear factors with values $z,-z$ give the same product as one quadratic place with value $z^2$. Even if the residue degrees are supplied in advance, exchanging the values at two split places cannot change (4).

A past filter need not introduce extra collisions. With $h_0=\log(1+\sqrt2)$ no positive integral power of $e^{h_0}$ is rational, by its algebraic conjugate. At a positive log-integer time only the undelayed input contributes a derivative jump to the filtered **oriented** wave if the negative times also have singular support among signed log-integers and zero. The latter follows using the dual functional equation with identical hypotheses on the dual. Indeed $X(s)$ and its centred dual at $-s$ differ by a nonzero exponential, so $B_X(-t)$ is the dual wave. A delay colliding with either sign of another mark, or with zero, would require a power to be rational. Thus the jump multiplier is the known $\varphi(m)/m$. Compare [integral delays](delays.md), where cancellations can be exact.

## A metric realization in every dimension above one

Assume now $\lambda=i\gamma$ and $N(T)=\#\{|\gamma|\le T\}\sim A T\log T$, $A>0$, counting **both** signs. Use all ordinates with multiplicities, with no pairing assumption. For $0<\beta<2$ let
\[
 W_{\gamma}=(R^2+\gamma^2)^{-(1+\beta)/4},\quad
 U(t)_\gamma=e^{i\gamma t},\qquad v_\tau=(U(\tau)-1)W.
\]
Write $I_\beta=\int_0^\infty(1-\cos y)y^{-1-\beta}\,dy$. Then
\[
 \|v_\tau\|^2\sim 2A I_\beta \tau^\beta\log(1/\tau),\qquad
 -\log(1/\tau)\frac{\langle v_\tau,U(h+s\tau)v_\tau\rangle}{\|v_\tau\|^2}
 \longrightarrow
 \frac{J_X(h)}{\pi A}\,
 \frac{|s+1|^\beta+|s-1|^\beta-2|s|^\beta}{2}. \tag{5}
\]
Here $h>0$ and $s$ ranges over a bounded interval. The Hermitian product is linear on the right. Increment lengths give dimension $2/\beta$ on any nontrivial compact time interval by [the same covering argument](ordinates.md). The offset kernel is **even** because both halves of the spectrum are retained. The amplitude can be genuinely complex. Compare the signed profile of a one-sided spectral projection in [the zeta calculation](ordinates.md).

**Proof.** The norm follows by rescaling the counting measure by $\tau/\log(1/\tau)$ on $y=\tau|\gamma|$. It converges locally on $(0,\infty)$ to $A\,dy$. Dyadic summation with $N(T)\ll (1+T)\log(2+T)$ and $1-\cos y\le\min(y^2/2,2)$ controls both tails. At $\beta=1$ the ordinary correlation is $B_X$. In general apply the Fourier multiplier $(R^2+\xi^2)^{(1-\beta)/2}$ to $B_X$ as a tempered distribution. The resulting Fourier series converges absolutely and gives the correlation at $\beta$.

Localize $B_X$ by a smooth cutoff equal to one near $h$ and supported away from other singularities. The rest contributes a smooth function near $h$ after the multiplier. Indeed off zero the convolution kernel and all its derivatives decrease faster than inverse powers at infinity, by repeated integration by parts on the symbol, and the original wave is bounded. With Fourier convention $\widehat f(\xi)=\int e^{-it\xi}f(t)\,dt$, the localized second derivative is $J_X(h)\delta_h$ plus a piecewise smooth compactly supported function. Its transform is $J_X(h)e^{-ih\xi}+O(|\xi|^{-1})$. Thus after multiplication the high-frequency part of the correlation has transform
\[
      -J_X(h)e^{-ih\xi}|\xi|^{-1-\beta}
       +O(|\xi|^{-2-\beta}).
\]
Apply the increment multiplier $2(1-\cos(\tau\xi))$ and invert at $h+s\tau$. The remainder is $o(\tau^\beta)$ by splitting the integral at $1/\tau$, and any bounded frequency interval contributes $O(\tau^2)$. The leading term is $-2J_X(h)\tau^\beta I_\beta/\pi$ times the displayed second difference. This proves (5). For zeta the total counting coefficient is $1/\pi$ and (5) at $s=0$ agrees with the real part of the separate, unconditional ordinate result.

### What follows for Langlands

At a split prime in the induction setup of [the tensor product proof](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L404), the eigenvalues after tensoring run over products of the contributions from the labelled places. Whenever the corresponding completions satisfy the conditions above, (3) reads power sums of those products. Using the full complex readings, or using the real parts obtainable from lengths, gives [different exact prices](real_traces.md) even at rank one on each input. A common norm phase acts on a jump by a known rotation and can restore orientation [with a sharp spacing constraint](shift_grid.md). These prices concern independent local recovery. Global automorphicity and matching the answers across fields require further arguments. Numerical agreement in one spectral window gives none of these hypotheses.
