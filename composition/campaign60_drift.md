# LX · When does the next measurement need a new calibration?

[Forecast and amendments](sixty/drift.md) · [Four-reply certificate](sixty/drift.py) · [Exact records](../artifacts/campaign60/drift.json) · [Checks](../test_composition60_drift.py) · [Three questions](lix_pilot/tetrahedral.md#what-are-the-new-deep-connections-between-the-recurring-lines-that-the-past-campaigns-revealed)

At the [10 ppm test](campaign60_receive.md) the five-state receiver still benefits from renewing after two hits, even if the new actuator is uncalibrated. A deliberate upward correction and a different private coin more than double the guaranteed improvement. The point at which the advantage vanishes is **31.334999… ppm**. This cutoff concerns multiplicative error in $x=r^4$ on the renewed branch only.

The same numerical tolerance has different consequences on the other receivers.

* In the [polygon comparison](campaign60_driftaperture.md) a change of address restores the integrated two-report decision on 21/42. At 32 ppm on 15/30 either buy **both** references or move. Four dates with one known loss can do better.
* In the [fractional inverse](campaign60_driftinverse.md) the common rank of a nested stream is recoverable by paid comparisons. It reduces a critical logarithm to its square root. Two differences of high moments on the original clock can share the rank and cancel a common gain. At height 65,536 the competing three numerical templates overlap under separate 10 ppm gains. One reference suffices.
* The [return to gradient disclosure](campaign60_driftflags.md) separates flags at the same activation rate. Requiring simultaneous evidence in two disjoint groups halves the exponent of the saving. For the critical independent clock a conjunction of 26 groups still improves the order, while 27 groups do not.

The transfers concern when uncertainty starts, what survives it and which measurements can share one intervention. The underlying responses are different. In particular a recording gain on the final answer is different from an error in the value requested of a sampler.

## The exact restart and recalibration tariff

Use [the LIX experiment](campaign59_replies.md). The common sign $\sigma=\pm1$ selects the transition matrix
$$
 P_\sigma=\frac{\mathbf 1\mathbf 1^\top}{5}
   +\sigma\frac{ab^\top+ba^\top}{20},
 \qquad a=(1,-1,0,0,0),\quad b=(0,0,1,-2,1).
$$
Start uniformly. The command $x\in[0,1]$ produces a bit with hit probability $\min(1,xv_i)$ in state $i$, with $v=(5,4,3,2,1)$. The ball draws are fresh. A renewal before the third bit restarts uniformly with the same sign. The controller sees each previous bit and can randomize privately. Its score is the smaller success probability after subtracting the expected fees **under that sign**. A fixed cap of four replies is retained.

Renewal itself is immediate and free. At renewal choose either to pay $f\ge0$ for both new settings to be exact or to leave both uncertain. Only those two raw settings may be replaced by $x(1+e)$, $|e|\le\delta$, saturating at one. Permit the disturbance to know the sign and respond to the command and history before the next sample. No additional readback is offered. The upper adversary below uses only the sign and the first pair of replies. The guarantee also tolerates separate errors at each of those two dates.

Let $p=1/5,q=1/2$. Command $q$ then $p$ on a miss or $q$ on a hit. Decide minus on 00. After 01 use $p,q$ and decide plus on at least one hit. After 10 take $p$ and guess its bit, with a hit meaning plus. Ignore any unneeded reply. Three possible treatments of **11** give the following paired successes before fees, with perfect actuation.

| Plan | Action after 11 | Plus success | Minus success |
|---|---|---:|---:|
| A | Renew and take $p,q$, decide plus on any hit | .891931 | .113529 |
| B | Continue with $p,q$, decide plus on unequal bits | .455881 | .552639 |
| C | Continue with $q,p$, decide plus on any hit | .8920285 | .1134265 |

Each sign gives 11 with probability $r_0=81/100$. Denote the rows by $A,B,C$. Write $W_\pi(Z)=\pi Z_++(1-\pi)Z_-$ and $i(Z)$ for the prior where $W_\pi(Z)=W_\pi(B)$. Here
$$
 \pi_0=i(A)=287/572,\qquad
 \pi_1=i(C)=175685/350144,\qquad
 F(\pi)=\frac{W_\pi(A)-W_\pi(B)}{r_0}.
$$
The line $F$ increases from zero to $f_*=697/262608000$. Uninterrupted minimax is $V_1=W_{\pi_1}(B)=88252150393/175072000000$.

### Upward correction

For now let $0\le\delta\le10^{-4}$. Set $e=2\delta/(1-\delta)$ and
$$
 \ell(e)=0.085 e-0.044e^2,\qquad
 D_\delta=A-(0,r_0\ell(e)).
$$
The raw version D of A requests $p/(1-\delta),q/(1-\delta)$ **after** renewal. Conditional on the fresh hidden path the OR decision is monotone. Even with feedback the all-miss probability is largest when both controls are minimal and smallest when both are maximal. Its formula at commands $u,v$ is
$$
 m_\sigma(u,v)=
 (1-u\,\mathbf v)_+^\top P_\sigma (1-v\,\mathbf v)_+/5,
 \qquad \mathbf v=(5,4,3,2,1)^\top.
$$
The lower settings give the original plus success. In the minus case both commands can rise to $1+e$ times their original values. Substitution gives exactly $\ell(e)$ lost conditionally, establishing the whole guaranteed pair $D_\delta$.

Define
$$
 \pi_2=\min\{\pi_1,i(D_\delta)\},\qquad f_\delta=F(\pi_2).
$$
Then the **exact optimum** is
$$
 V(f,\delta)= W_{\pi_0}(B)
  -r_0\,\frac{48379}{437580}\,\min(f,f_\delta).
$$
For $f<f_\delta$ mix A and B on 11 with A chosen with probability $48379/437580$. Only A buys the reference. For higher fees mix B with D if $\pi_2<\pi_1$, otherwise mix B with C. Equalize the two scores, choosing the high-plus row $Z$ with probability
$$
 (B_- - B_+)/(Z_+ - Z_- + B_- - B_+).
$$
The two constructions agree in value at the breakpoint. In particular the optimum with no reference available is $W_{\pi_2}(B)$. These coins can be generated by comparing successive fair bits to a fixed binary expansion. At the recorded nondyadic settings this costs two bits on average when the branch is reached, or $81/50$ per trajectory. This is the cost of the construction. The earlier necessity result is for uninterrupted minimax.

| Relative error in ppm | Fee breakpoint | Advantage with no reference over $V_1$ | Original commands and original coin |
|---:|---:|---:|---:|
| 0 | 0 | $2.3768910\cdot10^{-7}$ | $2.3768910\cdot10^{-7}$ |
| 10 | $8.4702634\cdot10^{-7}$ | $1.6183460\cdot10^{-7}$ | $7.2908363\cdot10^{-8}$ |
| 31 | $2.6257710\cdot10^{-6}$ | $2.5410981\cdot10^{-9}$ | $-2.7314150\cdot10^{-7}$ |
| 32 | $2.6541461\cdot10^{-6}$ | 0 | $-2.8962042\cdot10^{-7}$ |

For the last column the uncorrected conditional losses are $0.184\delta+0.177\delta^2$ and $0.085\delta-0.044\delta^2$ respectively. This verifies the pre-run prediction. The exact collapse point of the improved construction is the small positive root of
$$
 (1-\pi_1)\ell(2\delta/(1-\delta))=f_* .
$$
Rational bracketing gives $(31.334999,31.335000)$ ppm. Above this point throughout the indicated band the ideal reference remains useful up to the whole fee $f_*$. For larger uncertainty the same result holds by monotonicity of the available disturbances and the unchanged exact choices A, B and C.

### Proof of optimality over continuous commands

The following upper bound uses a finite exact calculation. The archive retains all seven normalized coefficient polygons and both final supports. The direct rational game at the recorded settings separately checks the endpoints and middle coefficient of the tariff.

1. **One adversary.** For a raw renewal on 11 replace every requested $x$ by $(1-\delta)x$ under plus, $(1+\delta)x$ under minus. On other histories leave it exact. Perturbing every renewed branch with that directional rule gave a loose upper bound already at 10 ppm and prior $\pi_0$, exceeding the ideal value by $1.5654\cdot10^{-7}$. A biased actuator can disclose the sign.
2. **Finite actions.** Conditional on a fixed tree the paid score against this adversary is affine on each interval between consecutive response knots in any one command. A command at a decision occurs only once on each path. The earlier and exact commands therefore need only $K=\{0,1/5,1/4,1/3,1/2,1\}$. On a disturbed fresh branch take 0, 1 and every $k/(1\pm\delta)$ in $[0,1]$ for $k\in K$. Include both independent choices of the last command after the third bit. A randomized rule is a mixture of these trees.
3. **Two likelihood ratios.** For every possible nonnull knot prefix producing 11, the ratio of plus to minus probability of that event is either 1 or $539/541$. This follows by direct multiplication. Indeed only the cross pairs $p,q$ and $q,p$ change the two-hit probability. Before renewal the full two state-mass vectors are still needed to price continuation.
4. **Continuous band.** Put $t=10^4\delta$. Multiply each binary emission by $d=180\cdot10^{12}(1-\delta^2)$. At these knot actions each scaled branch probability is polynomial in $t$ of degree at most three. No saturation boundary crosses another inside the band. Express it in the Bernstein basis of degree three by rational interpolation at $0,1/3,2/3,1$. Use $20P_\sigma$ for the intervening transition and an unnormalized uniform start. Each pair of replies then has common denominator $100d^2$. Products of coefficient $i$ and coefficient $j$ enter coefficient $i+j$ with weight $\binom3i\binom3j/\binom6{i+j}$. Divide each result by its corresponding positive denominator coefficient. Thus at any $t$ the conditional success pair of a fixed tree is a convex combination of its seven normalized pairs, with the **same weights for all trees**.
5. **Optimizing coefficients.** For each coefficient and first command, the last command and both verdicts can be optimized separately on the two outcomes. Form the upper polygon of their possible pairs on each outcome, add, then form the upper hull over first commands. At both $\pi_0$ and $\pi_1$ the corrected OR rule attains the largest weighted score on **every** coefficient. The balanced 11 branch therefore has raw score at most the ideal renewed score minus $(1-\pi)\ell(e)$ throughout this prior interval. For the other ratio permit any vertex of the union of the seven hulls, dropping the need for common weights. The zero-drift coefficient includes the ideal renewal.
6. **Pricing all other branches.** Choose any $\pi_0\le\pi\le\pi_2$ and charge $f=F(\pi)$. On a balanced 11, $(1-\pi)\ell(e)\ge F(\pi)$. Replace both renewal options by ideal renewal less this fee in the upper bound. On unbalanced 11 allow the union just described for free. On any other prefix give ideal renewal for free. Always allow exact continuation. All resulting scores for a fixed choice are affine in $\pi$, since the only retained fee multiplies the same branch probability under both signs. The two-command enumeration in `dual` verifies the enlarged optimum equals $W_\pi(B)$ at **both** $\pi_0,\pi_1$ when using these replacements and their respective fees. This endpoint check concerns the affine upper expressions. At $\pi_1>\pi_2$ the replacement need not be an upper bound on the actual game. Interpolation gives the bound on the required subinterval. Monotonicity in the fee finishes the plateau.

The exact controls recompute the unrestricted four precommitted commands at $97924137687/194390000000$ and compulsory exact restart under full feedback at $97759297/194399000$. They use the LIX supporting priors as inputs and verify that the two exposed endpoint successes straddle the diagonal. The [prefix contraction](campaign60_driftflags.md) returns to both the named and unmarked records.

### The exact coin and the first finite cap

There is a stronger statement in the open interval between zero and the collapse point. Take $f>0$ strictly different from $f_\delta$. Then every exact minimax policy must use the indicated renewal probability on 11. In particular at 10 ppm a finite cap on independent fair bits is impossible, even with exact real commands.

Here are the additional checks behind necessity. Take the affine upper comparison of step 6 at the midpoint of the two outer priors. Any maximizing action at an interior prior must give equality at both endpoints, since its upper score is affine and the bound there is the same line. This remains true for convex mixtures. Keeping ties in the calculation at the midpoint gives a unique first command $q$ and unique second commands $p,q$ after miss and hit. Non-knot commands cannot create ties from a unique maximizing knot. Off 11 all maximizing actions give the same *paired* scores, including the continuation versus renewal ties after a first miss. On 11 the sole continuing score is that of B. The other alternative is the balanced renewal row. In the strict paid regime raw is worse on this branch. In the strict raw regime the fee is too high for the exact renewal, and the OR score is the unique exposed pair on every coefficient polygon at the interior prior. It gives the actual pair D. These exposed pairs and the midpoint check are recorded in `interior`.

Under the specified upper adversary any optimal policy must equalize both scores since both prior weights are positive. Thus the probability of renewal is forced, even if a different continuation can reproduce a tied score. Conditional on the forced opening and observing 11 the private seed is still uniform. Exposing its binary digits only as needed suffices. For a nondyadic coin at least one binary cell must remain undecided at every depth, giving mean at least $\sum_{j\ge0}2^{-j}=2$ on the branch. For a reduced dyadic with denominator $2^m$ the same argument stops after $m$ terms, and comparison achieves $2(1-2^{-m})$. Multiply by $81/100$ for the unconditional cost. The score-equivalent choices on other prefixes need no seed.

**Selecting the allowed raw drift.** As $\delta$ increases across that open interval the compulsory raw mixture decreases continuously over the interval
$$
 \left(\frac{2813383987}{25446715200},\frac{48379}{437580}\right).
$$
The first denominator $2^m$ represented there is $2^{21}$, with probability $231861/2097152$. The exact setting is specified by $\ell(2\delta/(1-\delta))=95057/23475926250$, giving $23.818412<10^6\delta<23.818413$. Thus the *best possible* fixed cap for attaining the raw minimax value at some strictly positive useful tolerance is **21 private bits**. This assumes exact real commands and measures attainment of each chosen tolerance's own optimum. Increasing an allowed error cannot improve the minimax score. Pricing a finite grid of commands simultaneously is open.

### Replay

Run `python -B -m composition.sixty.drift --out /tmp/drift.json` from the repository root. The [two further chapters](campaign60_driftinverse.md) and [polygon records](campaign60_driftaperture.md) give their own commands. The [test suite](../test_composition60_drift.py) checks the three panels. Exact probabilities assume the stated setting and disturbance laws. No actuator fitting, hardware timing or count of bits needed to represent arbitrary real parameters is inferred.
