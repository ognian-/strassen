# What does a second membership bit measure?

31 December 2026 · Geometry of Context · Assessment during the LIX pause

[Source handoff](file:///home/ogi-agent/strassen-resume/2026-12-31-lix-0558/green.md) · [Exact checks](green_check.py) · [RDIC and Gamma](../campaign58_radial.md) · [Fixed-threshold pilot](../lix_pilot/tetrahedral.md#3-recovering-two-hidden-dimensions-from-one-threshold) · [Five states](../campaign59_charts.md) · [Gradient](../campaign59_precision.md)

**Include the handoff.** The most informative experiment changes which hidden variables are shared while preserving every one-time observation. Next, change only how two thresholds are related. This separates three questions. Can the observer calibrate the radial law, detect a change, and recover the law of the changes? Each needs different control of the context.

The [Liu](liu-local.md) and [Coxeter](coxeter.md) extensions are accepted for the campaign. The additions here are proposed. This assessment gives mathematical deductions and small independent checks. The campaign runs remain paused. No priority claim is intended.

## 1. The calibration supplied by the handoff

Write $V_i=S_i U_i^{1/b}$ for squared radius, with $0<S_i\le1$ and fresh independent uniforms conditional on the scales. In each pair both membership questions use the same squared threshold $t=W^{1/s}$ for an independent uniform $W$, with chosen $s>0$. Count double misses $p$ and disagreements $d_*$. On a common scale $S$, the Green calculation on the square of squared radii gives
\[
  p=\frac{2b^2 M_s}{(2b+s)(b+s)},\qquad
  h=p+d_*=\frac{2b M_s}{2b+s},\qquad M_s=\mathbb E S^s .
\]
An independent derivation averages the maximum of the two powered radii for $h$ and subtracts it from their expected sum for $p$. Hence
\[
   b=s\,p/d_*,\qquad M_s=h(2b+s)/(2b).
\]
This eliminates the pilot's two local derivatives for arbitrary positive scale laws. For a uniform ball $2b$ is the dimension. The general conclusion concerns a radial exponent. For the ordinary rate-one Gamma control of shape $d$, $M_s=d/(d+s)$. At $b=s=5/2,d=3$ the probabilities of $00,01,10,11$ in hit bits are $(2,1,1,7)/11$.

Under independent restarts, retain all pairs having at least one miss. Conditional on the retained count $K$, the double-miss count is binomial with parameter $b/(b+s)$. This averages over $W$. Selecting pairs by observed threshold changes the law. The expected number of membership calls to obtain a prespecified $K$ is $2K/h$. A midpoint grid of size $2^B$ adds at most $2^{-B-1}$ to the error budget for $p,h$ and twice that for $d_*$. Include actuator error in the powered coordinate as well. If the lower band on $d_*$ reaches zero, report an unbounded upper limit for $b$.

The original clock has $S=X/(X+E)$ with a fresh unit exponential comparison $E$. Reuse both $X,E$ within a calibration pair. Repeating the point itself destroys the test. For a selected clock use a separate comparison after selection. The transform gives
\[
 M_s=1-s\int_0^\infty L_X(u)(1+u)^{-s-1}du .
\]
Truncating at $U$ costs at most $(1+U)^{-s}$ before quadrature error. A finite list of moments generally leaves the proposal price $1/(1-L_X(1))$ unresolved.

## 2. A metric and a control for the hidden context

**New deduction.** For $q=b/s$ let $m_i(w)=(1-(w/S_i^s)^q)_+$ be the conditional miss probability. Regard it as a vector in $L^2[0,1]$. Conditional independence and inclusion/exclusion give
\[
 p=\mathbb E\langle m_1,m_2\rangle,\qquad
 d_*=\mathbb E\int(m_1+m_2)-2p,\qquad
 \|m_i\|^2=\frac{2q}{2q+1}\int m_i .
\]
Consequently the handoff's movement score is a squared distance,
\[
 \boxed{qd_*-p=\frac{2q+1}{2}\mathbb E\|m_1-m_2\|^2.}
\]
For fixed $b,s$ the profiles have distinct support endpoints, so zero means the scales agree almost surely. For $b=s$ this gives the handoff's $\mathbb E[(C-c)^2/(2C)]$ with $C,c$ the larger and smaller powered scales. Summing such measurements over weighted edges gives the graph Dirichlet energy of the profiles up to the displayed factor. It discards time orientation. Exchanging the two ordered outcomes only sees the difference of the one-time means.

**Can the observer test the lock before learning the exponent?** Suppose either hidden state can be replicated with fresh point randomness within a restarted trial. Write $p_{ij}$ for double misses when sampling states $i,j$ at a common threshold. Then
\[
 p_{11}+p_{22}-2p_{12}=\mathbb E\|m_1-m_2\|^2
\]
for arbitrary conditional response profiles. Choose pairs $11,22,12$ with probabilities $1/4,1/4,1/2$ independently of the latent pair. Score a double miss by $+4,+4,-4$ respectively and all other outcomes by zero. This uses two calls per trial and is unbiased. Sampling the hidden pair and making a selected state available twice are extra operations. Equality certifies equality of response profiles. In the power family, support and interior slope identify scale and exponent separately. Other charts can hide angular changes.

This is why the handoff's counterexample survives every passive test. For $0<b_0<b$ draw $J=1$ with probability $b_0/b$ and otherwise $J=U^{1/b_0}$. Multiplying an independent power draw of exponent $b$ by $J$ gives exponent $b_0$, as is seen by multiplying moments. With fresh $J_i$ even the exact radius sequence under $S_0J_i$ mimics a locked $S_0$ at $b_0$. An actual replica must keep $J_i$ fixed. Compare [the marked braid](liu-local.md#a-control-prime-recovers-the-entire-quartet), where holding the unknown character through the second mark also changes identifiability. The transfer is the timing of reuse. No equivalence of the two mathematical models is assumed.

## 3. Recovering a transition law by changing the threshold distribution

In the [five-state receiver](../campaign59_charts.md#a-paid-inverse) use increasing labels $i=1,\ldots,5$ for the inverse powered scales. In general set $i=S_1^{-b}$ and $j=S_2^{-b}$, so $i,j\ge1$ can be real. Ask at powered thresholds $x$ and $\min(kx,1)$ for $k>0$. Keep only the slope and the two answers. A double miss has kernel
\[
 H^\rho_{ij}(k)=\int_0^1(1-ix)_+(1-jkx)_+\rho(x)\,dx .
\]
The saturation convention does not affect this integral. With known marginals, switching from joint hits to joint misses just adds known terms. One reading here means an exact probability at a given slope. Estimating it requires repeated trials.

**The handoff's pair.** I recover movement $281/3000$ and common uniform joint hit probability $1993/3000$ in both chains. Their joint hit difference at $k=2$ is $-23/540000$. The prescribed point $(1/5,1/2)$ gives $-1/500$. Choosing between these two laws is much easier than inverting all couplings.

### One lost dimension and its repair

For density $\rho_\alpha(x)=\alpha x^{\alpha-1}$, $\alpha>0$, write $A=\min(i,kj)$, $B=\max(i,kj)$. Direct integration gives
\[
 H^{(\alpha)}_{ij}(k)=\frac{B^{-\alpha}}{1+\alpha}
       \left(1-\frac{\alpha}{\alpha+2}\frac AB\right).
\]
Write $D_a=(e_a-e_{2a})(e_a-e_{2a})^t$. Scaling both indices by $a$ multiplies the response by $a^{-\alpha}$. Thus $2D_2-D_1$ is invisible for **every** uniform slope. It has zero row and column sums and small perturbations in either direction of the uniform law are physical. The exact check finds rank 15 on the 16-dimensional space of fixed-marginal changes. This proves it is the entire kernel. It is symmetric, so the loss persists under reversibility.

One additional reading with density $2x$ and $k=1$ pairs with this kernel to give $-1/24$. It completes the inverse using 15 uniform readings. Alternatively, mix the two densities with equal probabilities and hide which one was used. This single density $(1+2x)/2$ gives rank 16 on the first 16 distinct slopes in increasing order from $\{i/j:1\le i,j\le5\}$. This matches the dimension lower bound for scalar linear readings with known marginals.

### General sharp count for separate power laws

For the grid $1,\ldots,n$ with known positive marginals, exactly $\lfloor n/2\rfloor$ distinct pure power densities suffice and are necessary if every slope is available. The $D_a$ for $1\le a\le\lfloor n/2\rfloor$ are independent by their off-diagonal entries. Each density measures only one combination on their span, at any number of slopes. This proves necessity.

For sufficiency let $r=i/j$. Each kernel is linear up to $r$. Its second derivative is continuous there and its third derivative jumps by $\alpha i^{-\alpha}/r^3$. For a joint mass matrix $M$ the jump thus gives $\sum_{i/j=r}M_{ij}i^{-\alpha}$ up to a known factor. An off-diagonal ratio occurs at most $\lfloor n/2\rfloor$ times, since at least one of its two reduced indices is at least two. Use $\alpha=1,\ldots,\lfloor n/2\rfloor$. The resulting Vandermonde system in distinct nonzero $1/i$ recovers every such group. Row sums give the diagonal. These are exact curve arguments. On a known finite grid the same rank is attained by finitely many evaluations by finite dimensionality.

### A single law for unknown finite supports

**New inverse.** Choose $x=2U/(1+U)$ for a uniform $U$, giving $\rho(x)=2/(2-x)^2$. With known $b$, the exact double-miss curve for all slopes determines **any finitely supported joint law of the two scales**, even with unknown supports and marginals. The identity
\[
        \rho(x)=\sum_{a=1}^{\infty}2^{-a}a x^{a-1}
\]
explains the choice. One continuous random draw mixes every positive integer power. No label identifying a power has to survive.

For $k<r$ the kernel is linear. For $k>r$ the upper endpoint of integration is $1/(jk)$. The integrand vanishes there. Differentiating twice gives
\[
 (H^\rho_{ij})''(k)=\frac{1-r/k}{jk^3}\rho(1/(jk))
       =\frac{2j(k-r)}{k^2(2jk-1)^2}.
\]
Each occupied ratio gives a positive jump in the third derivative and there are no other breaks for $k>0$. On crossing $r$, subtract the rational continuation of the preceding second derivative. Multiply the difference by $k^2/(k-r)$. The result on an open interval is
\[
         \sum_{i/j=r}\frac{2j M_{ij}}{(2jk-1)^2}.
\]
Equality on an open interval determines a rational function. Its distinct double poles identify $j$ and the coefficients identify the masses. Now $i=rj$. The poles are outside the active interval and require no physical negative or singular query. This proves uniqueness under the finite support promise. Continuum support and stable extrapolation from noisy samples remain open.

### The cost of the inverse

Even all slopes under arbitrary mixtures of the power densities suffer a precision loss. Put $v=e_3-2e_4+e_5$. Its response $g(x)=\sum v_i(1-ix)_+$ is a triangular tent on $[1/5,1/3]$ of height $1/4$ and area $1/60$. On that interval every power density satisfies
\[
  \rho_\alpha(x)\le 1/(e x\log(1/x))\le 5/(e\log 5).
\]
A perturbation $\epsilon vv^t$ changes entry $(4,4)$ by $4|\epsilon|$ in magnitude and every double-miss reading by at most $|\epsilon|\,5/(240 e\log5)$, by integrating $g(x)g(kx)$. Hence the inverse in maximum absolute error needs a multiplier of at least $192e\log5>839$ even with the whole family of such readings. This includes the single law above. Compare **256** for the installed 16 rectangles. Both statements use known marginals and sufficiently small perturbations about an interior coupling.

The explicit 16-slope mixed menu above has inverse row-sum norm between **85,677,461 and 85,677,462** by exact elimination, including the recovered fifth row and column. This particular menu proves rank and is a poor choice for finite precision. The lower bound applies to mixtures of powers. The much larger measured multiplier is specific to the chosen slopes. Neither is a sample-complexity bound.

## 4. A prediction for the original clock

Use three interventions with identical one-time marginals and the same threshold inside a pair. Lock $X,E$, lock only $X$ and refresh $E$, or renew both. For a fixed $t$ let $A=(1-(t/S)^b)_+$. Before averaging over the threshold the three double-miss probabilities are $\mathbb E A^2$, $\mathbb E[(\mathbb E[A\mid X])^2]$, $(\mathbb E A)^2$. Thus
\[
  p_{\rm lock}>p_X>p_{\rm renew}
\]
for a nonconstant positive finite clock. The gaps are the integrated conditional variance in $E$ and variance of the conditional mean across $X$. For interior thresholds the comparison can cross the cutoff at each $X$ and the mean increases strictly with $X$.

**A quantitative return to [the rare-event experiment](../campaign59_taps.md#counting-rare-opportunities).** Suppose $1-L(v)\sim C v^\lambda$ at zero, $0<\lambda\le1$. With fixed $b$ and increasing $s$,
\[
 \begin{split}
 p_{\rm lock}&\sim 2 b^2 C\Gamma(1+\lambda)s^{-2-\lambda},\\
 p_X/p_{\rm lock}&\longrightarrow 3+\lambda-2^{1+\lambda},\qquad
 p_{\rm renew}/p_{\rm lock}\longrightarrow0 .
 \end{split}
\]

To see this put $\tau=t^{-1}-1$. The miss probability is
$b t^b\int_0^\tau(1+v)^{b-1}\mathbf1_{E<vX}\,dv$.
In the product integral on $[0,\tau]^2$ the three event probabilities at $(v,w)$ are
\[
 1-L(\min(v,w)),\qquad
 1-L(v)-L(w)+L(v+w),\qquad
 (1-L(v))(1-L(w)).
\]
Rescale to the unit square. After removing $C\tau^\lambda$, the first integral tends to $2/((1+\lambda)(2+\lambda))$ and the second to this value times $3+\lambda-2^{1+\lambda}$. The last tends to zero. The smooth weights tend to one apart from $b^2$. The power asymptotic bounds the rescaled integrands uniformly near zero. The threshold average uses $\mathbb E[\tau^a]=\Gamma(1+a)\Gamma(s-a)/\Gamma(s)$ for $s>a$, and the part away from $t=1$ contributes exponentially little to the probabilities. This gives the stated limits.

The one-time miss probability is the same in all three cases and is asymptotic to $b C\Gamma(1+\lambda)s^{-1-\lambda}$. Thus the apparent exponent $sp/d_*$ tends respectively to
\[
  b,\quad (7/2-2\sqrt2)b,\quad 0
\]
for the [original clock](../campaign58_radial.md#inputs-and-source-checks) with $\lambda=1/2$. This index also follows by substituting $y=\sqrt{3v/4}\,z$ in the exponent there and using integrability of $\log(1+z^{-2})$. Ordinary finite-mean Gamma has $\lambda=1$ and both refreshed limits vanish. A single selection with fresh radial comparison changes $L(v)$ to $(L(v)-L(v+1))/(1-L(1))$. For the original clock this divides the leading constant by $1-L(1)$ and preserves the ratios.

The partial-lock ratio decreases strictly on $[0,1]$. Estimate it on the new pairs and predict the old rare-event reading with its label hidden. In the other direction predict the three curves from the old transform before opening the intervention labels. Under full lock the original clock needs order $s^{5/2}$ pairs for a constant expected number of double misses. Require grid and actuator biases small relative to this probability and report what the available budget resolves.

## 5. Charts, angular data and Coxeter rotations

**Boundary transport.** The handoff's Euler identity for $Z=R V_\partial$ with independent $\Pr(R\le r)=r^\alpha$ follows by integrating the derivative of $r^\alpha f(r V_\partial)$. A homogeneous test of degree $k$ recovers the boundary expectation by multiplying by $1+k/\alpha$. A known gauge is needed to interpret the vector law as separate scale and direction. Keep radial exponent, symbolic measure, heat operator and octonionic trace dimension as separate controls.

There is a useful blind case in the proposed sector test. On a radial seam the normal component of $x\rho/\alpha$ is zero for both charts, even when the densities disagree. Add $Jx\rho/\alpha$ with $J$ a quarter-turn transported in the common oriented metric. For $\rho=r^{\alpha-2}a(\theta)$ this has seam flux proportional to $r^{\alpha-1}a(\theta)$, integrable for $\alpha>0$. Compare matched traces, a real density jump and a pure frame change. First apply inclusion/exclusion on overlaps. Then distinguish a local normal jump from a period along a closed route. Send one preselected angular harmonic back to the radial experiment and test whether the same two sectors still agree.

**A rotation that measures what exact integration discards.** Use the [corrected gradient](../campaign59_precision.md#a-fresh-reading-independent-of-old-errors) at a single date in a clean disk on the known flat branch. Transport the [Cartan metric](coxeter.md) to an orthonormal frame before using the circle. Write $h=z_0-C(t)$, $P=\|h_\parallel\|^2$, $B=A-1-\|h\|^2$, $r=R^2$, $L=(B-r)/A$. At normal $n$ and $u=h\cdot n$, the measured normal component is
\[
       6(L-2Ru/A)^2(R+u).
\]
Its harmonics stop at three. Equally spaced rotations of orders four and six integrate it exactly. For order three the flux estimate minus the exact flux is
\[
        \Phi_3-\Phi=\frac{12\pi R^3 P^{3/2}}{A^2}\cos(3\Delta)
\]
where $\Delta$ is the projected offset angle minus the first ray angle. Indeed the only surviving nonconstant term comes from $u^3$, with triangular mean $P^{3/2}\cos(3\Delta)/4$. Opposite triangles cancel this error. A second triangle turned by $\pi/6$ gives the sine component after subtraction of the exact mean. For nonzero projection these two differences recover the angle modulo $120^\circ$, and change sign on reversal. This is a use for the $A_2$ orbit alongside the $B_2$ and $G_2$ integration controls. Price all rays and the reference mean.

The handoff's four-site flux factors further,
\[
    \frac{A^2\Phi}{12\pi r}-r^2=(B-2P)(B-2r).
\]
At fixed trial point, date and depth the matrix indexed by plane and radius has rank at most one. Two radii on a nonzero row give $B$ from the intercept and slope, then $P$. The whole row vanishes at $B=2P$, a whole column at $B=2r$. Check minors, deliberately cross a cutoff and compare against a single full local vector. The four-site flux error is at most $2\pi R\eta$ for vector error $\eta$. Neither flux nor circulation supplies a global search speedup here.

## 6. Proposed order when the campaign resumes

1. **Calibrate and challenge the lock.** Compare the swapped Gamma pair, the five-ball control and a fractional power law against the fixed-threshold pilot at equal calls. Hold out a design exponent. Run the indistinguishable multiplier construction with and without physical replication. Record the date at which reuse must be requested, restarts, selection, threshold bits and installation costs.
2. **Predict before opening labels.** Use the three clock interventions in §4. Predict the rare-event reading in reverse. Bound the acceptance price consistent with a finite menu of moments and keep the existing selection measurement as a control.
3. **Identify the transition.** Start with the two named chains. Then challenge the full inverse using the invisible signed perturbation in §3. Compare rectangles, scaled paths, a changed density and a displaced receiver at common error and query budgets. Reserve a different finite support for the single-law prediction. Measure loss when threshold values are discarded.
4. **Transport the angular information.** Compare matched ellipses, displaced receivers and sector seams. Test the order-three signed prediction and the plane-by-radius minors on clean gradient instances, followed by a cutoff control. Keep the existing vector inverse and its error bound as the cost baseline.

**Verification during assessment.** Run `python3 -B composition/context/green_check.py` at repository root with Python 3.10 or later. I reproduced the handoff's 168 threshold cases, five-state probabilities and 72 clean flux cases. I also checked the new triangular error formula, the flux factorization, both finite ranks, the kernel repair and the two inverse norms by rational arithmetic. The general inverse and limiting clock statements above are deductions. Finite-budget trials, hidden labels, transported chart measurements and live gradient instances remain pending.
