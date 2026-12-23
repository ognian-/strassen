# R3 · What adds when dimensions add?

[Campaign R](../campaignR.md) · [Executable checks](dimension.py) · [Exact and numerical record](../../artifacts/campaignR/dimension.json) · [Kernel calculus](representation.md)

## A no-go result and a construction

A normalized nonnegative Laplacian heat trace is the Laplace transform of a probability on energies. Independent products add energies. Suppose a family satisfied $H_{d+e}=H_dH_e$ for positive real $d,e$ and retained the ordinary one-bit Walsh law $(\delta_0+\delta_h)/2$ at $d=1$, $h>0$. By uniqueness of Laplace transforms this law would be the sum of two independent copies of the half-dimensional energy. A non-point support containing $u<v$ gives three points $2u,u+v,2v$ in the sum support. A point mass gives one. Thus those requirements conflict.

Instead let $a=d/2>0$. Choose $X$ Gamma with shape $a$ and rate one, $M\mid X$ Poisson of mean $2X/h$, and take an ordinary $M$-cube. Each sample has an integral chain degree and ordinary cubical boundary. Conditional on $M$, choose a Walsh character uniformly. The graph Laplacian scaled by $h/2$ gives energy $hK$ for a character with $K$ selected bits. Each bit contributes $h$ exactly when flipping it changes the sign, checked directly on all 5,461 character and vertex pairs up to six bits. Thinning gives $K\mid X\sim\mathrm{Poisson}(X/h)$. Therefore the expectation of the **individually normalized** vertex traces is
$$
H_{d,h}(t)=E[e^{-htK}]
=\left(1+u_h(t)\right)^{-d/2},\qquad u_h(t)=\frac{1-e^{-ht}}h .
$$
Independent blocks with the same $h$ add shapes, intensities and selected bits. At integer $d$ this still uses a random number of bits. Real dimension here parametrizes a law on ordinary complexes. Neither a fractional boundary operator nor natural chain maps between random samples follow. This respects the [RDIC distinctions](../../poly_complex_atg.md#7-rdic-metrics-and-spectra).

### One operation in three forms

Size bias by $K$, followed by deletion of the marked selected bit, biases $X$ by $X/E X$, hence changes its shape from $a$ to $a+1$. Indeed the conditional Poisson identity $k p_k=\lambda p_{k-1}$ supplies the factor $X/h$. Taking Laplace transforms gives
$$-e^{ht}\partial_t H_{d,h}(t)=(d/2)H_{d+2,h}(t).$$
The occurrence marker, clock derivative and two-dimensional shift agree. This calculation also works for a marked coordinate in one of several independent blocks.

**Converse.** Assume differentiability in time, positivity, normalization at zero, continuity in $d$, the product law and this shift equation. Then $H_{d,h}=F(t)^d$ by the continuous additive equation for the logarithm. The shift forces $-2F'/F^3=e^{-ht}$, giving $F^{-2}=1+u_h$. The traces are forced under those assumptions. The underlying cubical realization is not unique. Even the mixing law is identifiable only after fixing the Poisson model, where uniqueness follows from its Laplace transform on an interval.

### Which limit sees dimension?

For fixed $t$, $h\downarrow0$ gives $(1+t)^{-a}$. At integer $d$ this is the Laplace transform of half the squared norm of $d$ independent standard normal variables. The convergence follows already conditionally since $E[(hK-X)^2]=ha$. At fixed $h$ a zero mode of mass $(1+1/h)^{-a}$ survives. There is no ordinary uncentered Mellin strip in the physical time $t$ since convergence at zero requires $\Re s>0$ and at infinity requires $\Re s<0$. A valid beta transform in the smooth limit cannot simply be reassigned to the original clock.

The effective exponent $-2t\partial_t\log H=d\,te^{-ht}/(1+u_h(t))$ tends to zero at fixed $h$ as $t\to\infty$ and to $d$ if the smooth limit is taken first. More sharply, when $h\to0$, $t\to\infty$ and $ht\to\lambda$ finite, the limit is $d\lambda/(e^\lambda-1)$ with continuous value $d$ at zero. Time addition in the changed variable is $u\oplus v=u+v-huv$. A vanishing late-time exponent and a noninteger intermediate exponent can therefore belong to the same ensemble.

## From Walsh back to the Pascal simplex

Write $a_i=d_i/2$, $A=\sum a_i$, $r=1/(1+h)$. Independent Gamma mixing yields
$$
\Pr(K_i=k)=(1-r)^{a_i}(a_i)_k r^k/k!.
$$
Divide their joint mass by the total mass at $n=\sum k_i$ to obtain
$$
\Pr((K_i)=(k_i)\mid n)=
\binom{n}{k_1,\ldots,k_s}\frac{\prod_i(a_i)_{k_i}}{(A)_n}.
$$
For two equal one-dimensional blocks at total two the masses are $(3/8,1/4,3/8)$. Two-dimensional blocks give thirds. These are precisely the angular weights in [the Pascal calculation](../pascal_routes.md#from-sums-of-squares-to-a-gamma-family). Conversely a simplex draw followed by the independent negative-binomial total reproduces the block law. Sharing a single $X$ across two equal copies changes the answer. At the same $u$ the trace becomes $(1+2u)^{-a}$ instead of $(1+u)^{-2a}$. The distinction is observable already at order two.

## Retaining radial data changes the dynamics

The [Work 41993 report](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41993.md) and [Theory 383 synthesis](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory383-synthesis-v1.md#L110) give a stationary two-time fraction kernel. Derive a matching transition directly. Resample each $X_i'$ from its conditional law given $K_i$, Gamma with shape $a_i+K_i$ and rate $1+1/h$. The original Gamma product measure is stationary by conditional resampling. Given the starting fractions, the total count is negative binomial of shape $A$, its allocation is multinomial with those fractions, and the new fractions are Dirichlet with shapes $a_i+K_i$. Independence of the original total and proportions follows from the radial Jacobian. This identifies the stated mixture with this parameter convention.

The full scalar update has conditional transform
$$
E[e^{-sX'}\mid X=x]=C_r(s)^a e^{-xL_r(s)},\quad
C_r(s)=\frac1{1+(1-r)s},\quad L_r(s)=rs C_r(s).
$$
Sum the Poisson series to prove it. Direct substitution yields $C_q(s)C_r(L_q(s))=C_{rq}(s)$ and $L_r(L_q(s))=L_{rq}(s)$. Thus the full transitions compose by multiplication of $r$, also checked at 108 rational triples.

**A quantitative obstruction to forgetting the total.** On a centred fraction $p_i-a_i/A$ the stationary, fraction-only kernel acts by $c(r)=E[N/(A+N)]$ by taking the multinomial and posterior means. At $A=2$ two steps with $r=1/2$ and an independently restarted radius give $c(1/2)^2$. Retaining the radius gives $c(1/4)$. Sum $0\le N<50$ and bound each tail by its remaining probability, using exact fractions. The latter coefficient exceeds the former by between 0.02905397069 and 0.02905397071. Thus agreeing on the stationary one-step law does not justify composing the projected kernels as an autonomous process. This identifies one missing state variable. It gives no statement about excursion enumeration at zero.
