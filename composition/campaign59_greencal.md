# Paying for a replica and a rejected proposal

[Geometry of Context](context/README.md) · [Green handoff and audit](context/green.md) · [Forecast](fiftynine/greencal.md) · [Reconstruction](fiftynine/greencal.py) · [Counts and numerical bounds](../artifacts/campaign59/greencal.json) · [Independent checks](../test_composition59_greencal.py)

The most useful return to the original clock is a price certificate. At a known ball dimension, **65,536 single membership replies** bound the expected number of proposals per accepted proposal between **1.0242 and 1.1565**. This uses a programmed distribution of thresholds. The equivalent translation to nineteen noisy moments can multiply absolute errors by over 387 million. A separate lock experiment lets us cover uncertainty in the dimension, too. The proposal bound concerns the original law before selection.

## Equal budgets, different reuse

Use squared radii $V_i=S_iU_i^{1/b}$ and the threshold $t=W^{1/s}$ from [§1](context/green.md#1-the-calibration-supplied-by-the-handoff). Here $U_1,U_2,W$ are independent uniforms, independent of the scales. Retain the hit bits $[V_i\le t]$ and the design exponent. A pair of misses has probability $p$. Write $d_*$ for a disagreement and $h=p+d_*$. Under a common positive scale,
\[
 b=sp/d_*,\qquad \mathbb E S^s=h(2b+s)/(2b).
\]
The expectation of the larger of the two $V_i^s$ gives $h$, and that of the smaller gives $p$. This calibration applies to positive real $b$. Only the uniform Euclidean ball gives it the dimension interpretation $2b$.

The table reports 32,768 independent pairs per row per design, two replies each. Match points across designs for comparison and restart between trials. Columns use the first design $s$, a held response at $s=3$, and a fixed squared radius of $1/2$. The ordinary controls have $S$ distributed as $U^{1/d}$ as in [LVIII](campaign58_radial.md#ordinary-control-and-a-second-critical-logarithm). Unlabelled threshold values are discarded. The swap exchanges $b,d$ in the one-point model.

| $b,d$ | $s$ | Double misses at $s$ | At 3, predicted rate and count seen | Calls per retained pair at $s$, then 3 | Fixed, locked then released |
|---|---:|---:|---:|---:|---:|
| $5/2,3$ | $5/2$ | 5,883 | $25/176$, 4,730 | 5.5, 6.4 | 12,957 / 10,432 |
| $1,3$ | 1 | 8,131 | $1/20$, 1,629 | 4, 10 | 4,061 / 3,174 |
| $3,1$ | 1 | 10,656 | $1/12$, 2,808 | $14/3$, 12 | 7,456 / 3,278 |
| $3/4,2$ | 1 | 5,544 | $2/75$, 913 | 5, 15 | 2,069 / 1,286 |

Retention means at least one miss. Given the retained count the double-miss probability in the ideal experiment is $b/(b+s)$. The archive's `kept_band` uses the actual grid probability, before correcting to the ideal law. For $b=5/2$ the first four counts in order $00,01,10,11$ were $(5883,3031,2886,20968)$ against $(2,1,1,7)/11$. Repeating the point itself gave $(8914,0,0,23854)$. That gives no finite ratio. In both swapped laws the fixed released reading is a product of the same marginals. Locking can separate those two named alternatives at a fixed radius too. In contrast to this known-law comparison the powered random reading calibrates with the scale distribution unknown.

**Physical replica.** Fix outer scale one. At each date choose multiplier $J=1$ with probability $1/3$, uniform otherwise, and independent power $1/3$ on point randomness. Each fresh product has the uniform law, even in a long passive sequence. To test the context the controller must request reuse before the multiplier is released. Generate both latent states per restart and select $11,22,12$ in proportions $1/4,1/4,1/2$ with two random bits. The [replica score](context/green.md#2-a-metric-and-a-control-for-the-hidden-context) pays $4,4,-4$ respectively on double misses, zero otherwise. The target squared profile distance is $2(3/7-1/3)=4/21$. We measured **0.171875** with a replica and **−0.014282** on forced release. Each has radius 0.106143 by Hoeffding plus threshold error. Only the replica excludes zero. The result uses 65,536 calls for either arm plus 32,768 pairs of latent draws. A passive strategy cannot buy this effect by increasing endpoint precision.

**Measurement error convention.** All experiments here have separate within-row restarts and can share random variables across rows. Budget $0.01/512$ failure probability per probabilistic interval, fewer than 512 in total. Clopper–Pearson intervals are numerical evaluations with equal tail budgets, except where specified. On the common powered coordinate a 24-bit midpoint and $2^{-26}$ actuator tolerance give $\epsilon=2^{-25}+2^{-26}$. Condition on the two radii. One threshold endpoint affects $p,h$ by at most $\epsilon$, two affect $d_*$ by at most $2\epsilon$. The conditional binomial intervals use iid restarts, including any setting rule. The nominal trials use zero actuator displacement. Uniform worst-case endpoint allowances assume fixed settings or identically distributed independent jitter. Code uses floating draws and arithmetic, with the grid and analytic approximation errors treated separately. The claimed probability budget refers to the sampling model. It does not certify the random number generator or floating evaluation.

## Three interventions, one marginal

For the [time-three clock](campaign58_radial.md#inputs-and-source-checks) use $S=X/(X+E)$ with a unit exponential $E$, and for selection require an independent earlier exponential at most $X$. Compare locking both, locking $X$ alone, and renewing both, always with fresh points at $b=5/2$. Predict from $L(v)=\mathbb E e^{-vX}$ using the original transform, the selected transform $(L(v)-L(v+1))/(1-L(1))$, or $(1+v)^{-3}$.

Here is a compact numerical integration rule for the [handoff integrals](context/green.md#4-a-prediction-for-the-original-clock). Integrate $t$ first, restrict to $v\ge w$ and double. The resulting density is proportional to
$(1+v)^{-b-s-1}(1+w)^{b-1}$.
Set $y=(1+v)^{-b}$ and $x=((1+w)^b-1)/((1+v)^b-1)$. The expectation now has independent $y\sim\mathrm{Beta}(s/b,2)$ and uniform $x$, multiplied by $2b^2/((2b+s)(b+s))$. Its three integrands are
\[
 1-L(w),\qquad
 1-L(v)-L(w)+L(v+w),\qquad
 (1-L(v))(1-L(w)).
\]
They increase with $x$ and decrease with $y$ by the event representation. This gives opposing endpoint sums on a uniform quantile grid with 193 cells per side, 385 at 4096. Treat the corner ambiguity conservatively by zero or one. Numerical inverse beta and sine/cosine integrals are used. Independently $M_s=\int_0^1(1-L(z^{-1/s}-1))\,dz$ gives a lock check by a monotone mesh of 8,193 cells with midpoint-of-sums error at most $1/16386$. These are discretization bounds in exact arithmetic.

Double-miss counts in actual intervention order and theoretical partial/locked ratios from the two-dimensional midpoint of bounds follow. The reader sorts shuffled rows by count alone. With nondegenerate $X$ the shared-$X$ arm strictly beats complete renewal by positive covariance. Locking the comparator as well strictly increases the expectation by the same conditional argument.

| $s$ | Original, counts / predicted ratio | Selected once, counts / ratio | Ordinary, counts / ratio |
|---:|---|---|---|
| 1 | 16811, 16427, 15760 / .974 | 17628, 17365, 16971 / .981 | 14649, 13816, 13573 / .940 |
| 4 | 4959, 4628, 4172 / .940 | 5084, 4814, 4420 / .948 | 3066, 2381, 2257 / .777 |
| 16 | 496, 439, 332 / .888 | 545, 485, 373 / .893 | 156, 76, 64 / .449 |
| 128 | 5, 5, 3 / .803 | 5, 4, 3 / .803 | 0, 0, 0 / .196 |
| 4096 | integration only, .727 | integration only, .725 | analytic bound .0029–.0030 below |

The ranking succeeds on all ten strict triples. Two ties prevent full recovery. Only the first ordinary comparison at 1 and 4 separates adjacent arms by nonoverlapping simultaneous marginal intervals. The shuffle is a deterministic check of a decision rule with the counts withheld from that rule's calibration. It makes no claim to independent blinded testing. The same 32,768 first states are used for each design. To accommodate two states per trial we used 65,536 original and ordinary draws apiece. Producing the selected states consumed 35,678 proposals for one per trial, 71,422 for two. The separate membership price is 65,536 per arm and design. Recording common random numbers can share first replies, reducing a three-way comparison from six calls to four per trial.

The 112-stick [LVIII truncation proof](campaign58_radial.md#what-the-actual-samples-cost) gives a quarter-moment remainder $B_*<2.850\cdot10^{-7}$. A hit disagreement at squared threshold $t$ has probability at most $t^{-1/4} B_*$ by the exponential density bound on the changed comparison interval and interpolation with one. Averaging over the ideal powered design costs at most $4B_*/3$ here, also true for midpoint sampling by convexity. A selection flip costs at most $B_*$. Conditioning on selection, a conservative penalty is $(2+4/3)B_*/0.9$ per point using the acceptance lower bound $0.9$ from the known law. Eight times $B_*$ covers both. The price experiment below uses unselected proposals and needs no prior selection bound.


## Returning the ratio to a rare event

Under $1-L(v)\sim C v^\lambda$ at zero, $0<\lambda\le1$, the [partial-lock ratio](context/green.md#4-a-prediction-for-the-original-clock) tends to $r(\lambda)=3+\lambda-2^{1+\lambda}$. It decreases from one to zero. At $s=4096$ the original ratio is bracketed numerically by $[.7003,.7531]$. Inverting its central estimate as if it were the limit gives .4401. For the selected law the corresponding estimate is .4421. The original limit has $\lambda=1/2$, preserved by one selection. Its slow approach matters. At $s=1$ the same operation on the original would give .0625.

**Ordinary control and a failed quadrature.** At $4096$ the ordinary midpoint of bounds in the archive gives a ratio above one. The bracket is too loose to use. Discard its clipped inverse. A sharper analytic estimate comes from $xv\le w\le x(y^{-1}-1)/b$ by concavity. Integrate $X^2 e^{-X(a+c)}$ over the rectangle $[0,v]\times[0,w]$, bounding the exponential by $1-X(a+c)$ and one. For shape three $\mathbb E X^2=12$ and $\mathbb E X^3=60$. The partial probability divided by the common prefactor is between
\[
 6\,\mathbb E v^2-60\,\mathbb E v^3
 \quad\text{and}\quad
 (6/b)\mathbb E[v(y^{-1}-1)] .
\]
The lock term after division is $3/(s+3)$. Substitute $\mathbb E y^{-a/b}=s(s+b)/[(s-a)(s+b-a)]$ for $a<s$. Exact rational arithmetic gives the interval $(.0029,.0030)$ for the ratio and an apparent index above .998. This analytic repair uses the known law.

The [rare comparison](campaign59_taps.md) reuses the successful exponential at radius .65, spacing 4096. Its limiting reading predicted by index $\lambda$ is
\[
 .65^5\int_0^1 (1+u^{1/\lambda})^{5/2}\,du .
\]
The original .4401 reading gives .2482 by 40-node Gauss–Legendre integration. The earlier finite rate was $8178/31621=.25863$ against the half-index limit .26100. The ratio and the target each have a finite-scale bias. This is a retrospective check of a reconstruction rule on previously published observations. There is no supported inference of an unknown index from the high-power *sample* with five double misses.

**Why the apparent index converges so slowly.** This further deduction concerns the original law, independent of the simulations. Set $a=\sqrt{3}/2$ and let $\gamma$ be Euler's constant. Expand the exponent in the [transform routine](fiftynine/greencal.py) at $x=a\sqrt v$. The bracket multiplying three is
\[
 \pi x/2+x^2((\gamma+\log x)/2-3/4)+O(x^3).
\]
This follows from $\operatorname{Si}(x)=x+O(x^3)$ and $\operatorname{Ci}(x)=\gamma+\log x-x^2/4+O(x^4)$. Hence
\[
 1-L(v)=c\sqrt v+d v\log v+e v+O(v^{3/2}|\log v|),
 \quad c=3\pi a/2,\quad d=3a^2/4,\quad
 e=3a^2((\gamma+\log a)/2-3/4)-c^2/2 .
\]
For $R=p_X/p_{\rm lock}$ and $r_0=7/2-2\sqrt2$ this gives
\[
 R=r_0+\frac{d(1-4\log 2)-r_0(e+d(1-\gamma-\log s))}
 {c\Gamma(3/2)\sqrt s}+O((\log s)^2/s).
\]
Indeed a term $v^\lambda$ in $1-L(v)$ contributes $A_\lambda=2b^2\Gamma(1+\lambda)s^{-2-\lambda}$ and $r(\lambda)A_\lambda$ in the two experiments to leading order. Differentiate the *integrals of these individual power terms* at one to obtain the logarithmic terms. On a fixed small square the ignored weights differ from their leading values by $O(\tau)$ with $\tau=t^{-1}-1$. The integrated error there is $O(s^{-3-\lambda}(1+\log s))$ including differentiation, by the beta integral for $\mathbb E[\tau^q]$. Outside this region the threshold density gives exponential suppression for all the indicated polynomial and logarithmic terms. The remainder in the transform contributes $O(s^{-7/2}\log s)$. Since $r(1)=0$, the partial measurement cancels the entire linear term and the leading $\log s$ contribution of the logarithmic term. The denominator retains both. A separate exponential selection replaces $(c,d,e)$ by $(c,d,e+L'(1))/Z$. Thus selection changes the next constant but preserves even the leading $\log s/\sqrt s$ delay in the ratio. This gives a second transfer from the original Gamma singularity to the marked measurement without inferring a rate from the plotted points.

## A bounded functional for selection cost

**New derivation.** Can a short list of scale moments bound the mean number of original proposals consumed by one accepted proposal? Let $Z=1-L(1)$ and $S=X/(X+E)$. For any positive finite clock,
\[
 f(w)=F_S((1+w)/2)=L((1-w)/(1+w)),\qquad -1<w<1 .
\]
Its analytic continuation is bounded by one on the unit disk, since the argument has positive real part. Each Taylor coefficient is at most one in modulus. Use an even polynomial $K$ on $[-1,1]$ with moments
\[
 \mu_j=\int_{-1}^1 K(w)w^{2j}\,dw
 =\prod_{r=1}^m (1-j/r)
 \prod_{i=0}^{k+m}\frac{2i+1}{2j+2i+1},
 \qquad k,m\ge1 .
\]
Take the partial fractions in $j$, using the residue at $-i-1/2$ as the coefficient of $w^{2i}$. This works since $\int_{-1}^1w^{2i+2j}dw=1/(j+i+1/2)$. The $O(j^{-k-1})$ decay forces $K$ to vanish through order $k-1$ at both ends, by repeated integration by parts on $[0,1]$ and evenness. The constant moment is one, the next $m$ vanish and the remaining moments have one sign. Dominated integration against $|K|/(1-w^2)$ justifies the series. Thus
\[
 \left|\int_{-1}^1 Kf-L(1)\right|
 \le\sum_{j>m}|\mu_j|
 =\left|\int_{-1}^1 \frac{K(w)}{1-w^2}dw-1\right|.
\]
Equivalently evaluate the polynomial $\int_{2S-1}^1 K(w)\,dw$ by averaging its monomials. This gives bounds for *any* law matching those finitely many exact moments and the exponential comparison. The archive gives rational coefficients for the chosen degree 19. Its bias bound is $1/96$. Absolute errors bounded by $\eta$ on each of the nineteen input moments can contribute up to $387710465\,\eta$ by the triangle inequality. The archive's separate 65,536-cell lock moments are much too coarse for this evaluation. Exact moment matching need not identify the price uniquely.

**A single paid reading per proposal.** Use $H(t)=\Pr(V\le t)$ in squared units and the [radial derivative identity](campaign58_radial.md#exact-and-finite-observations), $F_S(t)=H(t)-tH'(t)/b$. Integration by parts gives
\[
 \int Kf=\int_0^1 g(t)H(t)\,dt,\quad
 g(t)=2\left[(1+1/b)K(2t-1)+2tK'(2t-1)/b\right].
\]
Form $2^{14}$ equal cells with exact signed weights $G_i=\int_{\text{cell }i}g$. Write $W_*=\sum_i|G_i|$. Choose cell $i$ with mass $|G_i|/W_*$ using rounded cumulative ranks on 24 bits. Ask one membership at its squared midpoint. For positive $G_i$ keep the hit. For negative $G_i$ complement it. A returned bit $A$ scores $W_* A-(W_*-1)/2$ for the rejection probability since $\sum G_i=1$.

Write $D=2(k+m)$ and $L_2=\int_0^1g^2$. Then $W_*\le\sqrt{L_2}$ and $\|g\|_\infty\le (D+1)\sqrt{L_2}$ by expanding in normalized shifted Legendre polynomials, whose squared maxima sum to $(D+1)^2$. Given the point, changing the threshold to its cell midpoint affects only the segment between that point and the relevant cell edge. Charging additionally $2^{-26}$ actuator displacement gives a bound $(2^{-15}+2^{-26})\|g\|_\infty$ for nominal midpoints or a common offset. For separately displaced midpoints, when the point is within $2^{-26}$ of a midpoint only this one cell can be affected and either side costs at most this bound. Rounded cumulative ranks contribute at most $\sqrt{L_2}(D+2)2^{-24}$ by summation by parts. The Boolean reply changes across at most one point threshold and the sign changes of the cell integrals are bounded by the degree. Truncation costs at most $\|g\|_\infty 4B_*/3$ on the ungridded reading.

Search $k,m\ge1,\ k+m\le10$ on the deterministic risk bound *before* opening the extra memberships. The $(3,3)$ design has radius .07941. The winning $(8,1)$ has $L_2=20.7361$ rounded up, $W_*=2.83729$ and 14,596 cells with positive sampling mass. A simple installed table can use 25-bit cumulative counts and a sign per cell, 425,984 bits total, with midpoint generated from the address. This is one possible implementation. The random selector uses 24 fresh bits per call. Index arithmetic, comparisons and installing the table are separate from membership calls.

| Contribution | Bound rounded up |
|---|---:|
| Analytic bias | .010417 |
| Sampling, Hoeffding on the score range | .042722 |
| Cell, actuation and selector | .002648 |
| Positive-stick truncation | .000033 |
| Total from unrounded terms | .055819 |

On the 65,536 original inputs with fresh exponential and point randomness, 23,055 complemented-or-kept replies were one. The acceptance estimate was .920510 against .918102 from the transform. Invert the positive interval for acceptance to get $[1.0242,1.1565]$ rounded outwards for the mean number of proposals. For comparison the [seven-bit reading](campaign59_taps.md) used $2^{19}$ proposals, giving a narrower $[.902535,.933554]$ for acceptance by a different observation contract.

### A second control when the dimension is concealed

This is a deduction after the trial. Keep the **same programmed table** for $B=5/2$ but suppose the true $b$ must be inferred from the correctly identified lock arm. Keep the exponential-scale form and the original stick approximation. The row at $s=1$ gave 16,811 double misses among 23,609 retained pairs. The marginal interval gives $b>2.30$. A sharper upper bound comes from conditioning. At $\theta=.7245$ the exact binomial left tail at 16,811 is below $1/51200$. Bound it by the endpoint probability divided by one minus the first descending ratio. Hoeffding and the setting and truncation allowances give $h>.707$. Thus even adding $2(8B_*+2\epsilon)/.707$ to $\theta$ leaves $p/h<263/363$, hence $b<2.63$ and $\mathbb E S>.84$. See the [integer checks](../test_composition59_greencal.py) for the numerical comparisons.

The integral observed using the $B$ table differs from the desired functional by
\[
 (1-b/B)\int K(w)\,[H(t)-F_S(t)]\,dw,\qquad t=(1+w)/2.
\]
To upper-bound the true rejection probability only the positive part of the correction matters. Here $K$ is proportional to $(1-w^2)^8(1-7w^2)$. Its positive mass is below 1.14. For $b<B$ the negative mass therefore costs at most $.08\cdot .14$. For $b>B$ use
\[
 H(t)-F_S(t)=\mathbb E[(t/S)^b\mathbf1_{S>t}]
 \le t^2+(1+t)(1-\mathbb E S)
\]
by the chord bound for $(t/S)^2$ over $t\le S\le1$. Integration on $|w|\le1/\sqrt7$ gives a correction below .031 even at $b/B-1=.052$. The positive-part integrals become rational after multiplication by $\sqrt7$. Consequently **the upper price stays below 1.2** even with this calibration uncertainty, using 65,536 extra replies for calibration if it has not already been obtained. The law of reuse still has to be known for this arm. The event bounds can be combined without independence between price and calibration.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. The [fixed unknown character](context/liu-local.md) and a multiplier hidden inside the radius are both tested by choosing whether a mark can be repeated *before* release. Conditioning on the whole mark gives an exact squared profile distance here. In return, ask for a second independently randomized probe of a fixed character and compare a mandatory fresh-character control. A positive gap identifies some latent variation, while a zero gap for a restricted probe family can miss angular or character distinctions.
2. The [earlier one-bit integral](lix_pilot/tetrahedral.md) and LVIII's radial inverse together change the numerical price of an algebraically identical moment functional. The selection certificate predicts a cost on the *next* acquisition. In reverse the old rare-event reading predicts a partial-lock ratio only in the limit. The finite counts and the failed ordinary quadrature identify two independent losses. Next test choosing threshold precision and reuse rights under a common storage cap, including an independently hidden selection rate.

## Research omissions and constraints

### Policy restrictions

None on these experiments.

### Interrupted investigations

No mathematical test in this chapter was abandoned. An initial run needed a correction before the completed pair of replays. Thermal pacing delayed the jobs.

### Mathematical obstacles

The ratio inversion is asymptotic. The high-power counts do not identify a latent index at the purchased precision. A finite list bounds selection cost under the exponential model, with no universal exact inverse claimed. The passive multiplier collision rules out an unconditional calibration from passive radial data alone.

### Technical limitations

The 4096 ordinary numerical midpoint failed and is retained for diagnosis. The analytic replacement uses its known second and third moments. Sampling and quadrature bounds exclude floating-point and generator error. Programming and evaluating a threshold table is a real installation cost.

### Scope deviations

The mixed unknown-dimension check and the ordinary extreme bound were added after seeing the counts. The high-power 4096 row uses integration and exact control only. The rare-event return uses a previously opened population. Separate investigations handle the five-state and directional extensions of the handoff.
