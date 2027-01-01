# LXI joint 6 · When must the reference be replaced?

[Predictions](sixtyone/renewal.md) · [Five-state certificate](sixtyone/renewal.py) · [Paired scores](../artifacts/campaign61/renewal.json) · [Tests](../test_composition61_renewal.py)

A precision limit can act on the caller, on the reply or on a name that will be required again. Even a command that keeps the original instrument can reduce the private randomness needed to exploit its replacement.

## A sharp simultaneous price

Keep [the four-reply game](campaign60_drift.md#the-exact-restart-and-recalibration-tariff) including its signs, feedback, fresh disturbances and optional renewal before reply three. Disallow the paid reference. A renewed command must belong to $2^{-k}\mathbb Z\cap[0,1]$. Initial and uninterrupted commands remain exact. Cap the total independent private fair bits per path at $m$. Let the hidden sign be chosen before the private draw, and the actuator disturbance see the sign, the settings and the past.

Ask to **strictly beat** the ideal uninterrupted minimax $V_1=88252150393/175072000000$. The complete list of coordinatewise minimal $(k,m)$ is

| Drift limit | Precision and coin cap |
|---|---|
| 10 ppm | $(12,10)$ or $(14,9)$ |
| 31 ppm | $(19,14)$ |
| 32 ppm | Impossible even continuously, by [LX](campaign60_drift.md#upward-correction) |

Both winning caps are below the preliminary expectation. Even continuous renewed commands cannot reduce the required private bits. Disclosing the private seed before choosing the sign defeats the strict improvement, since deterministic trees already lose. Giving the disturbance that seed **after** the sign costs nothing in the constructions.

### Actual installations

Use $p=1/5,q=1/2$. Plan B, plan C and the renewal plan all start with $q$, then $p$ on a miss and $q$ on a hit. Decide minus on 00. After 01 take $p,q$ and decide plus on OR. After 10 take $p$ and guess plus on a hit.

* B on 11 continues with $p,q$ and decides plus on XOR.
* C on 11 continues with $q,p$ and decides plus on OR.
* D on 11 renews and uses the grid pair below, deciding plus on OR. Taking both inputs at the lower disturbance endpoint is worst for plus and taking both at the upper endpoint is worst for minus, even with feedback.
* X changes the opening to $p$, then $q$ always. On 00 take $p,q$ and guess plus only on 10. On 01 take $q,p$ with OR. On 10 take $p$ and guess plus on a hit. On 11 take $p,q$ with XOR. No renewals. This pair of successes is $(.61438875,.39301075)$.

Assign the $2^m$ equally likely seeds as follows. Adjust **one** indicated seed via $r$. On B after 11 replace the first command $p$ by $(1-r)p$. On C after 111 take $rp$ and decide plus on a miss. Everything else stays fixed. At $r=0$ the ordinary plan is recovered and the paired scores are affine through $r=1$.

| ppm | $k,m$ | D numerators | Counts X,B,C,D | Adjustment | Smaller success less $V_1$ in billionths |
|---:|---|---|---|---|---:|
| 10 | 12,10 | 819,2049 | 6,907,0,111 | B, $73/2048$ | 24.5848 |
| 10 | 14,9 | 3277,8193 | 10,449,1,52 | C, $479/16384$ | 2.0883 |
| 31 | 19,14 | 104861,262153 | 1,14572,214,1597 | B, $1/8192$ | .5083 |

The exact equalizing fractions and the rounded controls are checked by fresh rational forward multiplication. The improvement is a population score. Finite resolution on the original instrument or a confidence test based on empirical successes is outside this price. The extra command adjustment is on an uninterrupted branch. Thus the continuous control budget on the original instrument matters even when pricing its replacement.

### Excluding every other budget

Use [LX's directional upper adversary](campaign60_drift.md#proof-of-optimality-over-continuous-commands) on 11 only, shrinking all raw settings under plus and raising them under minus. Give an exact free renewal after other prefixes. For a fixed deterministic controller let its score pair be $z$ against this adversary. Any hard cap is an equally weighted list of $2^m$ such controllers by preallocating all private bits, including unused ones. Partition the controllers according to actions they would take on specified prefixes, even if those prefixes have zero probability.

1. X class if the opening is at most $1/3$.
2. Y class for a high opening and command at most $1/3$ after a hit.
3. B class for two high commands along that path and continuing on 11 with command at most $1/3$, followed on 111 by a command at least $1/5$ with miss-plus and hit-minus verdict.
4. D class covers the remaining high-high openings including every renewal on 11.

Compute an upper convex polygon in each class. Include ties at the splitting thresholds in either neighboring cell. The implementation permits any final action at the shared third-command boundary $1/3$. Every deterministic controller is included. This cut is useful because the uninterrupted XOR plan and the renewed plan lie in different cells. Just splitting by the renewal decision would leave the uninterrupted OR plan with XOR.

To verify the polygons, work backwards. A fixed history's score is affine in a single action on each interval between consecutive response knots. The listed boundaries are knots. Grid commands need only the immediate grid neighbors of $x/(1\pm\delta)$ for response knot $x$ and the endpoints. Add the polygons for different replies and take the upper hull over admissible commands and modes. Dominated points and unsupported vertices can be discarded because only nonnegative linear prices are used. This convexification relaxes the controller **within** a class. We keep its class count integral. The resulting unrestricted upper hull at $k=11$ for 10 ppm and at $k=18$ for 31 ppm has upper support $V_1$ at the old B,C prior, excluding these entire grids.

For each remaining lower test take the supporting prior $t$ of B and its upper neighbor in the combined hull. Write $M$ for the common weighted value, $W_t(z)=t z_++(1-t)z_-$ and $a(z)=z_+-z_-$. In class $i$ let $z_i$ be the vertex maximizing $W_t$. Price its slack $g_i=M-W_t(z_i)$ and the two distances $u_i,v_i$ from $t$ to its next supporting priors above and below. For every $z$ in the class,
$$
 M-W_t(z)\ge g_i+u_i(a(z)-a(z_i))_++v_i(a(z_i)-a(z))_+.
$$
This follows by applying the two neighboring supports separately. For integer class counts $n_i$ summing to $n=2^m$, put $d=\sum n_i a(z_i)$. A strict win requires
$$
 \sum n_i g_i + (-d)_+\min_{n_i>0}u_i + d_+\min_{n_i>0}v_i < n(M-V_1).
$$
Indeed, leaving a positive final total imbalance costs $t$ per unit in the minimum score and a negative one costs $1-t$. These exceed the corresponding slopes for moving it back to zero. The same inequality also follows by shifting the common prior toward the appropriate neighboring support.

Only X and Y have positive slack. Enumerate their counts up to the displayed budget. For fixed counts the remaining expression is piecewise linear in the D count. Check endpoints (including neighboring integers in case a class vanishes) and integers on both sides of $d=0$.

| ppm | $k$ | $m$ excluded | Integer checks | Closest X,Y,B,D | Excess over required budget, millionths before averaging |
|---:|---|---:|---:|---|---:|
| 10 | continuous | 8 | 90 | 1,0,227,28 | 4.15112 |
| 31 | continuous | 13 | 42 | 2,0,7285,905 | .37959 |
| 10 | 13 | 9 | 132 | 10,0,449,53 | 2.88156 |

All three exclusions are strict. Downward closure and the installations finish the proof. The paired score of X is a useful near-extremum in another part of the controller space. Its contribution reappears in the winning installations even though it fails to be optimal by itself.

### Exact attainment is arithmetically different

Throughout the open useful range $0<10^6\delta<31.334999\ldots$ (upper endpoint the exact [LX root](campaign60_drift.md#upward-correction)), **no** finite binary or decimal grid of renewed commands combined with any finite fair-bit cap can attain the continuous no-reference optimum.

For the proof use [the LX equality conditions](campaign60_drift.md#the-exact-coin-and-the-first-finite-cap). The balanced 11 renewal is compulsory with probability
$$
 \frac{96758}{875160+68850e-35640e^2},\qquad e=2\delta/(1-\delta).
$$
We need one additional equality condition on the **first** renewed command. Decompose a raw tree into knot trees under the sign adversary. Every positive-weight constituent must achieve the exposed upper score. In LX's common Bernstein interpolation all seven coefficient weights are positive at the given interior drift. At each coefficient, equality of a tree at the interior prior forces equality at both outer priors by affinity, hence also at their midpoint. In particular freeze the same knot labels at the last coefficient, where $\delta=10^{-4}$. The [endpoint check](../artifacts/campaign61/renewal.json) conditions on each first knot and reoptimizes the entire remaining response. Exactly $p/(1-\delta)$ and $q/(1-\delta)$ maximize there. Their labels stay separate and nonadjacent throughout. Any non-knot command would include a losing neighboring endpoint. Thus the actual first command on the branch must also be one of the two corrected settings.

If either corrected setting lies in a finite binary or decimal grid, $e$ is rational with denominator prime to three, since $1+e/2$ is that command divided by $p$ or $q$. After clearing this denominator squared, the forced coin numerator is prime to three and the denominator is divisible by nine. It cannot be dyadic. Adaptive fair-bit timing cannot supply it because the forced opening leaves the seed uniform conditional on 11. This obstruction also handles raw command grids restricted to finite binary or decimal multipliers of the two nominal settings.

These certificates settle the improvement frontier at the specified disturbances. The exact value at every pair of caps remains open.

## What the reference changes in the other services

* A [variable sharing probability](campaign61_renewal_band.md) can remain hidden by a sign rarely renewed. The two variation budgets admit sharp acquisition prices for the matched band. The [posterior calculation](campaign61_renewal_posterior.md) gives two cube-root terms under coin disclosure. One unequal mixed request, priced using the other setting's marginal, cancels both histories of arbitrary changes and identifies the carrier.
* On the [Green bins, the shifted inverse and grouped flags](campaign61_renewal_references.md), the identity of the pilot can be encoded in its amplitude or learned through a targeted group probe. On [the marked phase observations](campaign61_renewal_marks.md#a-change-of-amplitude-reverses-the-preferred-deadline) an optimal binary message is forced to be the quadratic character. Changing the pilot from 3 to 5 reverses the preferred time for sending it. The respective alphabet sizes before and after the loss are 2 and 3 for the first pilot, 6 and 3 for the second.
* Sharing [one actual dormant length pair](campaign61_renewal_pairs.md) restores the private linear price except on a narrow interval. There an extra fee survives at **every** population size. Under caps a more expensive label can save a load.
* For [the rational twists](campaign61_renewal_node.md), a common smooth archive hides three support schedules. The two smallest disagreement densities under smooth agreement are $1/8$ and $2/9$. One ordered inspection replaces the three-way scheduling choice for future places.
* In [the frozen proof selections](campaign61_renewal_clients.md) one edit mask has a different deadline. With one lie and no early knowledge of the selected names, buying names in two rounds cuts the worst total from ten to nine on the full menu. Precise knowledge cuts it to eight.

The common discovery is that timing can itself supply part of the measurement. In the band study an unchanged positive test advances the comparison clock. In the arithmetic receiver the first genuinely discriminating place changes the cost of all later purchases. Neither inference applies when the missing information is the name of a physical setting that must already be installed. The Pascal and proof comparisons expose that difference with explicit names.

Regenerate the eight [archived panels](../artifacts/campaign61/) from repository root with the usual dependencies.

~~~sh
for panel in renewal renewal_band renewal_references renewal_marks renewal_labels renewal_pairs renewal_node renewal_clients; do
    python -B -m composition.sixtyone."$panel" --out "/tmp/$panel.json"
    cmp "/tmp/$panel.json" "artifacts/campaign61/$panel.json"
done
python -B -m unittest -v test_composition61_renewal
~~~

The horizon and private randomness statements concern the specified channels. The posterior minimax step gives sample complexity without an efficiency bound for computing its decision rule. The exploratory quadrature controls carry the earlier numerical limitations. The physical and proof comparisons use frozen receipts, without new compression timings or proof-kernel workloads.
