# LIX · A cost inferred before seeing the count

[Forecast](fiftynine/bands.md) · [Blind experiment](fiftynine/bands.py) · [Sealed answer](../artifacts/campaign59/bands.json) · [Subsequent code](fiftynine/taps.py) · [Ledger and estimates](../artifacts/campaign59/taps.json) · [Checks](../test_composition59_taps.py)

**The geometry priced the proposal process.** From radial bands alone the estimated interval was **1.0711–1.1080 proposals** per accepted draw. At commit `a585671` that interval was recorded before the count. The subsequently opened count gave $524288/481141=1.08968$ to five decimals. Both the original measurement and a derivative-free second estimate put the cost below the prespecified 1.2. The exact transform was already known from [LVIII](campaign58_radial.md). The withheld datum was the realized count on this new population.

## Interventions and sampling contract

Use the original positive clock $X$ at time three, transform $L(t)$, and the rate-one Gamma control of **shape three**. The CDF of $S=X/(X+H)$ at $1/(1+t)$ is $L(t)$ for an independent unit exponential $H$. A uniform five-ball observation of squared radius $V$ gives $V=S U^{1/b}$ with $b=5/2$, $U$ uniform. Accept a proposal if $E\le X$ for a separate unit exponential. Cost is the reciprocal of $Z=1-L(1)$. Reuse changes the experiment. Keep separate the probability of a latent mark, the squared observed radius, its volume coordinate $V^b$ and the date of the acceptance.

Use the saved seed, $2^{19}$ proposals, and the [96-stick approximation and error proof](campaign58_radial.md#what-the-actual-samples-cost). The first estimate observes seven nested bits per original proposal. Write $J(x)=\Pr(V^b\le x)$. At $x=2^{-5/2}$, $1-J+xJ'=Z$. For relative spacings $a=1/4,1/8,1/16$, estimate this by one minus the central frequency plus the band frequency on $[x(1-a),x(1+a)]$ divided by $2a$. Treat the band as a single Bernoulli event. Add the [centred remainder](campaign58_radial.md#exact-and-finite-observations), the stick error and simultaneous Hoeffding radii over the four counts. Intersect all intervals. The middle spacing wins with $[0.902535,0.933554]$ for $Z$ rounded outwards. This decision needs no selected trajectory.

### An independent formula without derivatives

For any positive clock write $H(t)=\Pr(V\le1/(1+t))$ and $G(t)=(1+t)^bH(t)$. A subscript 1 means acceptance followed by a fresh radial exponential. By conditioning on the ball,
\[
 G(t)=1+b\int_0^t(1+s)^{b-1}L(s)\,ds,\qquad
 Z(G_1(t)-1)=G(t)-1-\int_1^{t+1}(s/(1+s))^{b-1}dG(s).
\]
The second equation follows from $Z L_1(s)=L(s)-L(s+1)$. Integration by parts leaves two boundary values and $(b-1)\int_1^{1+t} s^{b-2}H(s)\,ds$. At $b=1$ the integral disappears, so three distinct probability readings suffice at $t=1$.

At $b=5/2,t=1$ put $a=2^{b-1}$, draw $D$ with $D^{b-1}$ uniform on $[1,a]$ and let $I(s)$ denote the threshold bit at $s$. The numerator uses the **same** original sample for
\[
           (2a+2) I(1)-1-3a I(2)+(a-1)I(D).
\]
This lies in $[-1,3a]$. The denominator uses $2a I_1(1)-1$ on the first $2^{18}$ acceptances. The extra charge beyond the old central bit is two threshold bits and a random setting per original sample and one bit per selected sample. If insufficient acceptances are available the design fails. Bounds apply to the first $2^{18}$ in an indefinitely extended sample with no conditioning on success in the budget. The finite run did supply enough.

The two empirical means were 0.494854 and 0.524030, yielding $\widehat Z=0.944323$. The padded ratio interval was $[0.86493,1]$ after clipping. No independence between the two estimators was assumed. Each design spends failure probability .005 by union bounds, hence the pair of confidence statements has at least .99 coverage under ideal independent proposals with their approximation allowances. These are intervals for the law. They do not guarantee containment of every realized frequency.

## Counting rare opportunities

At spacing $h$ use $K\mid X\sim{\rm Poisson}(X/h)$. Its positive-count event is realized by $hE\le X$. Keep the proposals fixed across spacings. Ask for a ball hit at radius 0.65 using fresh $H$, then replace it by the successful $hE$. Counts in each row use **the same accepted population**.

| Clock | $h$ | Accepted of 524,288 | Fresh hits | Reused hits |
|---|---:|---:|---:|---:|
| Original | 1 | 481141 | 91036 | 77893 |
| Original | 16 | 298113 | 41158 | 64876 |
| Original | 256 | 111157 | 13645 | 27628 |
| Original | 4096 | 31621 | 3818 | 8178 |
| Ordinary | 1 | 459219 | 136195 | 106936 |
| Ordinary | 16 | 87593 | 22857 | 29064 |
| Ordinary | 256 | 6002 | 1597 | 2048 |
| Ordinary | 4096 | 398 | 103 | 130 |

At large $h$ a fresh hit tends to $0.65^5=0.11603$ on the original and the shape-four probability $0.25630$ on the ordinary clock, as [predicted](campaign58_radial.md#what-are-the-new-deep-connections-between-the-recurring-lines-that-the-past-campaigns-revealed). The measured last rates were 0.12074 and 0.25879. The latter has only 398 trials.

**What reuse keeps.** On acceptance put $W=hE/X$. If $1-L(t)$ varies regularly at zero with index $0<\lambda\le1$, then
\[
 \Pr(W\le w\mid W\le1)=\frac{1-L(w/h)}{1-L(1/h)}\longrightarrow w^\lambda
       \quad(0\le w\le1).
\]
The reused squared scale is $(1+W)^{-1}$, always at least $1/2$. At any fixed $r<1/\sqrt2$ the limiting hit probability is therefore
\[
                 r^m\int_0^1(1+u^{1/\lambda})^{m/2}\,du .
\]
This is strictly increasing with $\lambda$. At the quoted radius the predicted values are 0.26100 for the original square-root singularity and 0.34191 for finite mean. The last empirical rates were 0.25863 and 0.32663. Thus one reused probability at fixed radius retains the regular variation index even when the fresh experiment has the same uniform-ball limit throughout $0<\lambda<1$. Returning this observation to the [search contract](campaign59_clock.md), the lower cutoff $T\ge1/\sqrt2$ after reuse removes all very small latent entrances. Revealing radii cannot recreate them. The strict exponent-five uniform estimate gives linear cost.

## Paying for the first height and the full turn

For each population use $2^{18}$ independent samples, a uniform eight-bit cell, its nine-bit squared midpoint and one membership bit. From this same bit compute the [two finite estimators](lix_pilot/tetrahedral.md#a-genuinely-finite-one-bit-estimator) for $1-S$ and $1/(1-i(1-S))$. The comparator directly reads $S$ once per sample. Values are empirical means rounded to five places. The complex pair is ordered real, imaginary.

| Population | First direct | First one-bit | Quarter turn direct | Quarter turn one-bit |
|---|---:|---:|---|---|
| Ordinary 3 | .24982 | .24945 | .92062, .21227 | .92149, .21200 |
| Ordinary selected | .23355 | .23324 | .92881, .20173 | .92971, .20137 |
| Original 3 | .13550 | .13605 | .95620, .11070 | .95564, .11097 |
| Original selected | .10211 | .10042 | .97186, .08891 | .97212, .08749 |

The first response from a bit is $-1/b+(1+1/b)I$. For the four first-height estimates the simultaneous 99 percent error allowance including midpoint bias is below 0.00774. The integrated estimate has corresponding separate allowance 0.02081 in each component, using $1+6/5$ and the pilot's range inequality. The first-height intervals separate both pairs while the integrated coordinate intervals overlap within each pair. A signed skew reading can still separate orientation since each observed imaginary part exceeds that allowance. These statements concern the sampled laws. A real advantage in attainable precision is not a minimal sample-size theorem.

## Which shift occurred?

For the original CDF of $S$ near zero, compare weighting by $S$ and renormalizing, advancing the time to five, and selecting once at time three with a fresh radius. All have expansions $F(s)=A s^{5/2}(1-cs+O(s^2))$. For weighting, integrate $s\,dF_3$ with $F_3(s)=C_3 s^{3/2}(1-(5/2)s+O(s^2))$. For the others use the [two consecutive transform terms](campaign58_radial.md#ordinary-control-and-a-second-critical-logarithm). For $M_j=\mathbb E(1-S)^j$ form
\[
 \frac{j+7/2}{7/2}\left(1-\frac{M_j}{A j B(7/2,j)}\right)=c+O(1/j).
\]
Indeed $M_j=j\int_0^1(1-s)^{j-1}F(s)\,ds$. Substitution and beta ratios give the assertion. This removes the common finite-height correction as well as the leading amplitude.

| Intervention | 256 | 4096 | 65536 | Limit |
|---|---:|---:|---:|---:|
| Weight by $S$ | 2.48056 | 2.93245 | 2.97336 | $125/42$ |
| Increase time | 3.47937 | 4.10664 | 4.16279 | $25/6$ |
| Select | 4.46243 | 5.32918 | 5.41098 | $65/12$ |

The two positive quadratures agree to within $10^{-4}$. This calculation uses the known transform and normalization, not fitted labels or an inversion of the sampled first heights. At fixed absolute probability precision $10^{-6}$ the centred band method at $t=2^{-10}$ has best tested width about .00841. At $t=2^{10}$ the selected CDF is only $1.32\cdot10^{-8}$ against width .000382. The near-one slope and near-zero relative signal have different costs. In the high-moment display the difference enters at absolute scale $j^{-7/2}$, making direct numerical discrimination costly.

The finite populations and quadratures are reproducible floating experiments. The derivative-free formula, asymptotic index observation and moment limits are deductions. Numerical quadrature, random draws, and bit costs of evaluating the ideal radial threshold are outside the proofs.

The [unknown-amplitude follow-up](campaign59_shortbands.md) cancels the scale and compares one and two placements before a restart.
