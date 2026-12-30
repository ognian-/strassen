# Spectral multiplicity in a prediction that tends to one

[Review](../../campaign57_gln.md) · [Wave identity](covariance.md) · [Ordinary replay](zeta_bands.md) · [Design before the new sums](gain_design.md) · [Program](gain.py) · [Data](../../../artifacts/campaign57_pilot/gln_gain.json)

A fixed list of wave terms gives vanishing relative improvement on individual prime-power weights far out on the integer line. One can still recover an exact spectral statistic. Retain the **signed difference of losses before dividing by the target energy**. Under RH its triangular logarithmic sum measures the multiplicity at any specified frequency. In the converse direction an upper bound on this sum, even for one fixed positive frequency and one fixed window width, suffices for RH.

The distinction from the [delayed wave test](delays.md) is in the information supplied. The prediction below has a finite list of frequencies, which need not be zeta ordinates. The observations still use the full arithmetic target $\Lambda(n)$ at all integers in each window. There is no claim of predicting the support from finitely many zeros.

## The exact statements

Let $\Gamma$ be a nonempty finite set of distinct positive real numbers with fixed positive real weights $c_\gamma$. Put
\[
 P(n)=1-\frac2{\sqrt n}\sum_{\gamma\in\Gamma}c_\gamma\cos(\gamma\log n),\qquad
 g(n)=(\Lambda(n)-1)^2-(\Lambda(n)-P(n))^2.
\]
Use the triangle $w_h(u)=h^{-2}(h-|u-h|)_+$, supported on $[0,2h]$ with integral one. For a left endpoint $x\ge0$ define
\[
                 G_h(x)=\sum_{n\ge2}g(n)w_h(\log n-x).
\]
There is no extra $1/n$ factor here. The gain supplies the correct scaling.

**Fixed width.** Let $\alpha=\sup_\rho\Re\rho-1/2$ over nontrivial zeros. For each fixed $h>0$,
\[
 \limsup_{x\to\infty}\frac{\log(1+\max\{G_h(x),0\})}{x}=\alpha. \tag{1}
\]
The same formula holds on any increasing unbounded mesh $x_j$ with gaps $O(e^{-\eta x_j})$ for some $\eta>0$. Each reading may even be a convex combination within $O(e^{-\eta x_j})$ of its mesh point. Thus RH is equivalent to an eventual constant upper bound on these readings. The [square rings and polynomially sparse rings](delays.md) supply such meshes. Each sample here is a **windowed score starting at a ring address**, not a single residual at that site.

**Increasing width.** Under RH, write $m(\gamma)$ for the order of the zero at $1/2+i\gamma$, or zero at a nonzero value of $\zeta$. Then uniformly for $x\ge0$,
\[
 G_h(x)=\sum_{\gamma\in\Gamma}(4m(\gamma)c_\gamma-2c_\gamma^2)
                    +O_\Gamma(h^{-2})\qquad(h\to\infty). \tag{2}
\]
The implicit constant also depends on the weights. For unit weight and one frequency, $(G_h+2)/4$ tends to the multiplicity. If amplitudes are allowed to vary over nonnegative reals, the unique maximizers of the limiting score are exactly the multiplicities, with maximum $2\sum m(\gamma)^2$. This identifies a precise measurement for the [multiplicity spaces in the Gaussian comparison](cup.md). No choice of basis within a multiple eigenspace can be reconstructed by this scalar.

**Resolution.** For a single frequency $\gamma+\theta/h$ at unit weight and fixed $\theta$, (2) becomes
\[
   4m(\gamma)\operatorname{sinc}^2(\theta/2)\cos(\theta(1+x/h))-2+O_{\gamma,\theta}(h^{-2}),
          \qquad \operatorname{sinc}(u)=\sin(u)/u . \tag{3}
\]
Use the continuous value at zero. The phase of the left endpoint survives. For the unshifted statements one can replace $P$ by the actual finite integer second-difference inverse from [the wave](covariance.md). The difference is $O_\Gamma(n^{-2})$ by the even binomial expansion and hence gives $O_\Gamma(h^{-2})$ in (2), and a bounded change for fixed $h$.

## Proof of the upper estimates and multiplicity formulas

Let $t_n=\log n$ and use the even integrated wave $B$ of [equation (1) there](covariance.md). On $t>0$, distributionally,
\[
 (\partial_t^2-1/4)B(t)
 =\sum_{n\ge2}\frac{\Lambda(n)}{\sqrt n}\delta_{t_n}
       -e^{t/2}+\frac{e^{-t/2}}{e^{2t}-1}. \tag{4}
\]
This follows by applying $\partial_t+1/2$ to the first-order equation, including the jumps. Pair against $w_h(t-x)e^{i\omega t}$. Replacement of $\sum n^{-1/2}w_h(t_n-x)e^{i\omega t_n}$ by the integral against $e^{t/2}$ costs $O_\omega(h^{-2})$ uniformly in $x$. Indeed the sum-integral error is bounded by the endpoint value and the integral of the absolute derivative in the original integer coordinate. After substitution the latter is bounded by a constant times $\int_0^\infty e^{-t/2}(t+1)dt/h^2$ since $|w'_h|\le h^{-2}$ and $0\le w_h(t-x)\le t/h^2$. The omitted $n=1$ has zero weight. The last term of (4) has the same error bound after weighting, including at the origin.

For fixed $h$, integrate (4) by parts twice. The second derivative of the triangle is a finite measure with three atoms. At $x=0$ the endpoint formula uses the continuous $B(0)$ and $tB'(t)\to0$ from the arithmetic expression. The spectral series gives $|B(t)|\ll e^{\alpha t}$ and
$|B(t+v)-B(t)|\ll e^{\alpha t}|v|^{1/2}$ for $|v|\le1$ as in [the sparse mesh argument](delays.md). Translating the test function transports its piecewise smooth density and the three atoms. The cross term is therefore $O_h(e^{\alpha x})$, with change $O_h(1+e^{\alpha x}|v|^{1/2})$ on translating by $v$. The squared cost term is bounded since $\sum_{x\le\log n\le x+2h}1/n=O_h(1)$. This proves the upper bound in (1), boundedness under RH, and the interpolation estimate for the stated meshes.

Under RH the absolutely convergent wave has exponentials $e^{i\lambda t}$ with coefficients $m(\lambda)/(1/4+\lambda^2)$ at signed ordinates $\lambda$. Integration by parts against the triangle multiplies each coefficient by $-(1/4+\lambda^2)$. This step is valid first for finite sums then by uniform convergence against the finite second-derivative measure. The resulting frequency response is
\[
 \sum_n\frac{\Lambda(n)-1}{\sqrt n}w_h(t_n-x)e^{i\omega t_n}
 =-\sum_\lambda m(\lambda)e^{i(\lambda+\omega)(x+h)}
        \operatorname{sinc}^2((\lambda+\omega)h/2)+O_\omega(h^{-2}). \tag{5}
\]
The series after pairing is absolutely convergent. Away from the one selected ordinate, the sum is $O_\gamma(h^{-2})$ since $\sum_{\lambda\ne-\gamma}m(\lambda)/(\lambda+\gamma)^2$ is finite. This bound persists under the $O(1/h)$ detuning in (3) for large $h$. Taking real parts and multiplying by $-4c_\gamma$ gives the gain's cross term.

The prediction cost uses $4 n^{-1}(\sum c_\gamma\cos(\gamma t_n))^2$. The same sum-integral argument now gives Lebesgue measure in $t$, and only equal frequencies retain a constant term. Its value is $2\sum c_\gamma^2$. All other terms are $O_\Gamma(h^{-2})$ by the triangle response. This proves (2) and (3), with no uniformity claimed as two distinct target frequencies approach each other.

## A one-sided converse from the actual arithmetic score

The Dirichlet series of $\Lambda(n)-1$ is
\[
               F(s)=-\zeta'(s)/\zeta(s)-\zeta(s)
\]
for $\Re s>1$. The pole at 1 cancels. Its poles at zeros have residues **negative** their multiplicities. Take the Laplace transform in $x\ge0$ of $G_h$. Initially $\Re s>1/2$. Integrating each translate and completing its interval incurs only finitely many entire corrections near the origin. The transform differs by a holomorphic function on $\Re s>0$ from
\[
 -2\left(\frac{e^{hs}-1}{hs}\right)^2
 \sum_\gamma c_\gamma\bigl(F(s+1/2+i\gamma)+F(s+1/2-i\gamma)\bigr). \tag{6}
\]
The prediction cost contributes an absolutely convergent series on that half-plane. The triangle multiplier is nonzero there and positive on its real axis. Coinciding shifted poles **add** because all $c_\gamma$ are positive. If $\alpha>0$ the supremum of the real parts of these poles in the half-plane is $\alpha$, whether or not attained. Every positive real pole has positive residue.

If the positive part in (1) had strictly smaller exponential growth, there would be an eventual bound $G_h(x)\le K e^{b x}$ with $0<b<\alpha$. The Laplace transform of $K e^{b x}-G_h(x)$ on the tail has abscissa at most $\alpha$ by the upper estimate, and at least $\alpha$ by the poles. By the [nonnegative-transform argument](delays.md) it must be singular at the real abscissa $\alpha$. Equation (6) makes that singularity either absent or a simple pole of **negative** residue for this nonnegative function, both impossible. For a mesh, the interpolation error $O(1+e^{(\alpha-\eta/2)x})$ also has strictly smaller exponential growth. The same contradiction applies. Symmetry of the zeros then gives the stated RH equivalence.

The pole sign is essential. Allowing signed mixtures without a noncancellation proof would change this test. Likewise a finite window, an observed sign, or a numerical comparison using the stored decimal ordinates does not establish a bound for every translate.

## Finite comparison

All 157 windows use the fixed [design](gain_design.md). The entries below count positive gains. The last two columns shift just the first frequency by the indicated amount. Rows include overlapping windows and have no independence interpretation.

| $h$ | Windows | First | First 8 | First 32 | Midpoint | Midpoints 8 | Midpoints 32 | $+\pi/h$ | $+2\pi/h$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 57 | 55 | 51 | 48 | 14 | 3 | 0 | 6 | 13 |
| 2 | 49 | 49 | 46 | 43 | 0 | 0 | 0 | 0 | 0 |
| 4 | 33 | 33 | 33 | 33 | 0 | 0 | 0 | 0 | 0 |
| 6 | 17 | 17 | 17 | 17 | 0 | 0 | 0 | 0 | 0 |
| 8 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |

At $(x,h)=(0,8)$, on the labels through 8,886,110, the first frequency gives $1.92583$, its midpoint $-1.99697$ and the two detunings $-3.67243,-2.02492$. The first 32 give $48.71265$ against $-68.99021$ for the 32 midpoints. The loss of the constant one is $1\,803\,893.33$. Thus even the gain of the first 32 is only about 27 parts per million of the loss on this window. At width four the first 32 range from $3.08785$ to $64.93017$. Small windows retain substantial translation dependence.

The stored ordinates are numerical input. The program checks 48 aggregated cross terms and costs against direct sums, with absolute tolerance $2\cdot10^{-11}$ and relative tolerance $3\cdot10^{-12}$. No rounding tolerance in this replay bounds the asymptotic error of (2). The sign test at width one exhibits failures in both directions. The limiting statements concern exact frequencies, including exact detuning relative to a zero when specified. Even a small fixed rounding error ultimately matters in (5).
