# A command can be cheaper to replace than to retain

[LXII joint 6](campaign62_plan.md) · [Predictions](campaign62_renewal_predictions.md) · [Finite checks](../test_composition62_renewal.py)

The original arm is the bottleneck in the four-reply experiment. At 31 ppm the precision needed for an uninterrupted command is **four bits higher** than for its renewed counterpart. The branch where we might buy a replacement is also where we should sometimes keep extra precision on the original. This distinction between learning a command and learning its applicability returns on the [anonymous pilots](campaign62_renewal_live.md), [changing band and capacity](campaign62_renewal_band.md) and [proof dependencies](campaign62_renewal_clients.md).

## Independent precision of the two arms

[Response matrices](sixty/drift.py) · [Construction and upper test](sixtytwo/renewal_drift.py) · [Paired scores and prices](../artifacts/campaign62/renewal_drift.json) · [Earlier finite coins](campaign61_renewal.md)

Use the [five-state game](campaign60_drift.md#the-exact-restart-and-recalibration-tariff) with the strict target $V_1=88252150393/175072000000$. The hidden sign fixes the transition law. Each state has hit probability $\min(1,xv_i)$ with $v=(5,4,3,2,1)$. Renewing after two replies uniformly restarts the state and permits multiplicative command error up to $\delta$ on both remaining dates. No paid reference. Quantize **all original** commands to $2^{-k}\mathbb Z$ and both raw renewed commands to $2^{-r}\mathbb Z$, within $[0,1]$. Keep arbitrary private randomization, with the sign chosen before the draw. Each table entry is a minimum precision. Both minima in the same row can be used together.

| Error | Original $k$ | Renewed $r$ | Strict win at both minima, billionths above $V_1$ |
|---|---:|---:|---:|
|10 ppm|16|12|33.544…|
|31 ppm|23|19|0.609…|
|32 ppm|Impossible|Impossible|Even with continuous commands|

Thus there is just one minimal pair in each feasible row. For a common resolution the price is the larger of the two entries. In particular leaving renewed commands continuous still cannot rescue 22 bits on the original at 31 ppm.

**A response-dependent precision right.** Require the same $k$ on the first command and on all raw renewed commands. After seeing the first result permit exact uninterrupted commands on just one prescribed branch. The other uninterrupted commands keep precision $k$. A miss and a hit now lead to different prices.

| Error | Exact after miss | Exact after hit |
|---|---:|---:|
|10 ppm|16|15|
|31 ppm|20|20|

At 10 ppm granting the whole original continuation exact settings on the **more frequent hit branch** helps by one. Granting the same right on the miss branch does not help. In these winning trees the initial setting $1/2$ gives hit probability $9/10$ under either sign. If allowing an exact command is itself a priced action, the costs of these two permissions would be different.

### Forward realization

Each archived policy is a lottery over two actual trees. A list $(p_0,p_{01},p_{10},\text{mode},\ldots)$ starts at $q=1/2$. After a miss give $p_0$, after a hit give $q$. Guess minus on 00. After 01 give $p_{01},q$ and guess plus on at least one hit. After 10 give $p_{10}$ and guess plus on a hit. For 11 choose between

* continuing with $p_{11},q$, guessing plus on unequal replies,
* renewing with the specified pair, guessing plus on at least one hit.

All $p$ choices come from the neighbors of $1/5$ on their respective grids, or that value itself. The renewed pair uses neighbors of $(1/5,1/2)/(1-\delta)$. The worst disturbances on the OR branch shrink both settings under plus and enlarge both under minus, by monotonicity of the probability of two misses even with feedback. Forward mass multiplication therefore gives a simultaneous lower guarantee for each lottery. For example at 10 ppm with $(16,12)$ use $13107/65536$ throughout the original $p$ slots and $(819,2049)/4096$ on renewal. Use the first tree listed in the [receipt](../artifacts/campaign62/renewal_drift.json) with its recorded rational weight. The signs balance exactly. A sufficiently fine dyadic approximation also strictly wins. This comparison does not minimize private bits or count empirical trials needed to observe those small differences.

### Exclusion of every cheaper pair

The [LXI upper adversary](campaign61_renewal.md#excluding-every-other-budget) already excludes $r=11,18$ respectively even on the ideal original instrument. The [continuous LX bound](campaign60_drift.md#upward-correction) settles 32 ppm. For the other coordinate use the following strengthened adverse policy.

**On a second hit** apply the sign-directed disturbance to the renewed commands, shrinking on plus and enlarging on minus. This includes history **01**. On a second miss grant a perfect renewed arm with continuous settings. For a fixed prior on plus compute the maximum weighted score under these rules. The two artificial grants on second misses can only increase the upper bound. After 01 the grant matters. At 31 ppm, continuous renewed commands and original 22 bits, the blanket grant on every prefix except 11 puts this particular upper test about $9.96\cdot10^{-12}$ *above* the target at the chosen prior. Enforcing the allowed disturbance on 01 as well brings it $3.57\cdot10^{-11}$ below. The failed price was an inconclusive test.

For completeness let $x,y$ denote the two unnormalized state mass vectors after a history. A command $z$ splits each by the factors $\min(1,v_i z)$ and their complements, then multiplies by its transition matrix. The terminal optimum at prior $\pi$ is $\max(\pi\sum x,(1-\pi)\sum y)$. Add both descendant values and maximize over allowed commands backwards. At two replies compare this continuation to restarting from uniform vectors times $\sum x,\sum y$. Under the sign disturbance use the two corrected actuation maps. A fixed subsequent tree is affine in the present command between neighboring knots. Its maximum over a grid is attained at an endpoint or an immediate grid neighbor of a knot. Thus the original candidates are the knots $0,1/5,1/4,1/3,1/2,1$ or their grid neighbors. After renewal include the knots divided by both $1\pm\delta$ and intersect with the allowed range. Passing to the upper hull of score pairs only removes trees that cannot improve any nonnegative weighting. The implementation uses integer masses until division at each stage. The first-branch right stays assigned according to the actual first response.

At each proposed lower budget take for $\pi$ the supporting prior of the two nearly successful rounded trees on that budget. Evaluate the full upper test independently at that prior, storing it and the resulting signed margin. A nonpositive value against even one prior excludes every randomized strategy since the smaller success cannot exceed the weighted mean. Grids are nested. The joint failures take a continuous renewed arm and one fewer bit on the original. The conditional failures decrease the common cap by one on the first, the restricted and the renewed commands together. The reverse prediction to [the outage sender](campaign62_horizons_clocks.md) is that changing just the treatment on a rare history can decide a test with no apparent difference along the modal history.

## Reproduction and limits

~~~sh
for x in drift marks live band clients; do
    python -B -m composition.sixtytwo.renewal_$x --out /tmp/renewal_$x.json
    cmp /tmp/renewal_$x.json artifacts/campaign62/renewal_$x.json
done
python -B -m unittest test_composition62_renewal
~~~

## Research omissions and constraints

* **Policy restrictions.** These comparisons use the existing mathematical and proof-audit scope.
* **Interrupted investigations.** No proof checker or export rebuild was launched. The earlier conditional evidence remains in force.
* **Mathematical obstacles.** The two-arm precision result prices strict improvement with free private randomization. The adaptive band comparison prices coefficient recovery at fixed confidence, with no bound on the date of the last positive when the shared capacity vanishes permanently.
* **Technical limitations.** Grouped pilot stopping has finite-size failures as well as an asymptotic guarantee. The phase sender uses the fixed physical controls. Proof dependency counts price membership and selected closures only.
* **Scope deviations.** The comparison specifies which first response can trigger precision, which readings can clip and which clock grants common storage. These are additional explicit experiments on the earlier models.
