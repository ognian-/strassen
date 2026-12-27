# Can the integer observations recover the frequency labels?

[Registered comparison](fiftyfive/ulam_plan.md) · [Earlier fields](campaign55_waves.md) · [Frequency lists](../artifacts/campaign55/ulamfreq.json) · [All scores](../artifacts/campaign55/ulamfields.json)

**None of the 80 registered reverse tests passes.** The first eight zeta ordinates as a group still reduce cumulative prime-power squared error by about 52% in one new band and 70% in the other. That agreement largely survives a shuffle within the radius and residue classes. After centring separately on each ring and arc the smaller gains do disappear under the shuffle. A line with the same integer labels reproduces all of these effects exactly.

## Fields and controls

For the square spiral start at $c=1,2$ and turn north after going east. The labels along each of the four oriented sides are $c+4r^2+(2s-3)r+t$ for $s=0,1,2,3$ and $t=1-r,\ldots,r$. The concatenation agrees entrywise with the line beginning at $(2r-1)^2+c$. Use the first and last $r$ entries on each side for disjoint samples A and B. The [code](fiftyfive/ulamfields.py) checks this identity on every ring in the two new windows $2048$–$2303$ and $3072$–$3327$. With these indices a difference between the line and square would be an implementation error.

Write $\psi(n)=\sum_{p^j\le n}\log p$ for primes $p$, $j\ge1$. At $x=n+1/2$ use
\[
 Y(n)=\frac{\psi(n)-x+\log(2\pi)+\frac12\log(1-x^{-2})}{\sqrt x},
 \qquad
 Z(x)=-2\Re\sum_{\gamma}\frac{x^{i\gamma}}{1/2+i\gamma}.
\]
These are the [pilot half-integer fields](campaign55_waves.md), used here as a finite predictor with predetermined coefficients. The new primary baseline intensity $b(n)$ is $30/8$ on the eight invertible residues modulo 30 and zero elsewhere. For the cumulative comparison subtract $\sum_{u=1}^n(b(u)-1)/\sqrt x$ from $Y(n)$. The resulting residual is compared with $Z(x)$, both directly and after removing their separate means per ring and arc.

For individual marks set $P(n)=1_{n\ \mathrm{prime}}\log n$. Use the residual $P(n)-b(n)$ and correction $b(n)\Delta(n)$ where $\Delta(n)$ is the increment of $\sqrt x Z(x)$ across $n-1/2,n+1/2$. Also keep just the odd sites and centre within each ring and arc. The smooth-only comparisons omit the cumulative residue term and take intensity 1, or 2 for odd sites.

For six sites on $r=3k$, split the starts at $2k$ and retain all twenty **exact** weight-three counts in each half. Predict the cell for $T$ by summing $\prod_{i\in T}p_i\prod_{i\notin T}(1-p_i)$ over the starts. The model uses $p_i=b(n_i)(1+\Delta(n_i))/\log n_i$. Its baseline sets $\Delta=0$. This independence model is a test of a particular predictor. It must not be used to infer independence of the marks. All probabilities in the tests lie in $[0,1)$.

For each field put $y$ equal to the baseline error and $z$ equal to the predicted correction, with any stated centring already applied. The fractional gain is
\[
   G=\frac{2\langle y,z\rangle-\|z\|^2}{\|y\|^2}.
\]
The archive records these three terms and the gains. Each full panel uses eight true, quarter-gap, midpoint, three-quarter-gap or uniform frequencies. At fixed scale use the first eight positive ordinates. At scaled frequencies use the first ordinates above $\pi jR/4$, $1\le j\le 8$, with band midpoint $R$. The [frequency generator](fiftyfive/ulamfreq.py) checks numerical substitution at 30 working digits and records the ordinates, indices, permutations and decoys. The scores use floating-point arithmetic with an extended-precision cumulative sum.

## Full-panel gains

These are fractions, with centre 1. Each cell gives A and B in that order. The second centre produces the same conclusions. It shares almost all addresses, so agreement across centres cannot supply an independent replication.

| Field | Window 1 fixed | Window 2 fixed | Window 1 scaled | Window 2 scaled |
|---|---|---|---|---|
| Cumulative | .5174, .5182 | .6990, .6989 | −.000026, .000006 | .000061, .000063 |
| Within ring and arc | .00427, .00484 | .00282, .00374 | .00049, .00160 | −.00076, −.00044 |
| Individual, times $10^6$ | .085, .488 | .418, .440 | −.747, .835 | .104, .138 |
| Odd, times $10^6$ | .038, .231 | .198, .207 | −.800, .749 | .158, .014 |
| Triples, times $10^6$ | 42.2, 100.4 | 102.5, −393.3 | −96.6, −116.6 | −8.7, −140.3 |

The matched controls help locate the apparent agreement.

* **Shuffle.** Permute observed residuals within ring, arc and residue modulo 30. The fixed cumulative A gains become .5172 and .6989. The corresponding centred gains become **−.00067 and −.00199**. Conditional on the original observations, a uniform permutation in each cell replaces the expected cross term by $\sum_g |g|\bar y_g\bar z_g$, where $g$ runs over permutation cells. The squared norms are unchanged. Thus this control retains the part explained by cell means. The archived realizations are single seeded permutations, with no Monte Carlo significance claim.
* **Partition.** Shift the cuts by $\lfloor r/2\rfloor$ so that arcs cross side boundaries. The same centred gains are now .00480 and .00338. Some ordered agreement survives, yet using the corners as boundaries is unnecessary.
* **Triple regrouping.** Reversing the sixth slot within each half, for observations and predictions together, changes the first fixed A gain from $42$ to $-77$ parts per million. Independently shuffling slots within half and residue gives $-49$. In the second window the fixed B gain changes from $-393$ to $+91$ under the shuffle. With the smooth model instead of residues it is $+114$. No robust triple improvement appears.
* **Alternative frequencies.** The fixed true panel beats all four alternatives on each cumulative and centred comparison at centre 1. On first-window B individual marks the uniform grid scores $1.76\cdot10^{-6}$ versus $0.49\cdot10^{-6}$ for the true panel. On scaled first-window B centred marks the three-quarter panel scores .00473 versus .00160. A high-rank matching instrument can still be a poor predictor of a particular population.

There is a quantitative reason to keep the scores separate. If $\eta=\|z\|/\|y\|$, then $G\le2\eta-\eta^2$. For the fixed A prediction in window 1 this ratio is .673 on the cumulative series, .0259 after centring, .000386 on individual marks and .00224 on triples. Thus even perfect alignment of the specified individual correction could remove at most .078% of the baseline squared error. Indeed each summand of $\sqrt{x}Z(x)$ has derivative bounded by $2/\sqrt{x}$, giving $|\Delta(n)|\le16/\sqrt{n-1/2}$ at **either** frequency scale. Raising the frequency alone cannot remove that restriction. No scale was fitted.

## Reverse test

For each of eight positions, the score computation receives the four gap candidates in a preassigned scrambled order. Compare their **single-frequency** errors strictly and count correct identifications on revealing the permutation. There are 80 primary comparisons across two centres, two windows, two arcs, two frequency scales and five fields. Under the registered independent uniform label reference, the adjusted upper bound for $w$ correct identifications is
\[
 \min\left(1,\frac{80}{4^8}\sum_{d=w}^8\binom8d3^{8-d}\right).
\]
Seven wins would give .03052. The observed maximum was six, giving .33813. For example cumulative A at centre 1 gave one and five fixed wins across the two windows, even though its combined panels scored well. The largest triple result was five. The additional requirements of positive gain and beating all four full decoy panels cannot rescue any task. This reference assesses the specified label randomization. Actual zeta ordinates are ordered and the decoys lie to one side. No randomness assumption on primes or zeros, or test of a zeta hypothesis, follows from the reference.

[Independent checks](../test_composition55_ulamfields.py) reconstruct the prime powers and half-site formulas, exact Bernoulli products, centred residual norms and reverse decisions. The principal open question is which observation could transfer from harmonic agreement to a genuinely spatial property. A useful next test would compare a spatially selected witness to a line control with the same addresses and with its order information deliberately suppressed. Any agreement depending only on the address list has already been explained here.
