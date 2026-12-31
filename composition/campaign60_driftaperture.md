# LX · Moving a polygon sensor or buying its gain

[Main comparison](campaign60_drift.md) · [LIX physical contracts](campaign59_aperture.md) · [Independent gains](sixty/driftaperture.py) · [Locked gains](sixty/driftlocked.py) · [Census](../artifacts/campaign60/driftaperture.json) · [Locked witnesses](../artifacts/campaign60/driftlocked.json) · [Checks](../test_composition60_drift.py)

At 10 ppm a single translated second reading restores the integrated receiver on 21/42 by tick two. At 32 ppm it also avoids two recalibrations on 15/30. A known erasure changes the answer. At 5,000 ppm with four reports and one known loss on 15/30, changing addresses twice and recalibrating only tick three is efficient under a hard cap, though no positive linear price on travel and reference count selects it. Applying the common-gain idea of the [fractional inverse](campaign60_driftinverse.md#what-changes-when-two-heights-share-a-rank) to the same four dates eliminates the need for any change there. A precise obstruction survives on 21/42.

## Contracts and independent controls

Embed both polygons in $2m$ with $m=15,21$. At offset $u$ compare exponents $x=s+2g u$ and $y=t+h u$ modulo $2m$, with $s$ even, $t$ arbitrary, $g$ a unit modulo $m$, $h$ a unit modulo $2m$. One choice of $(s,t,2g,h)$ accounts for every report. At tick $j$ choose a unit address $a_j$ giving $u=j a_j$. Use either height one or the integrated response at $c=\cos(\pi x/m)$, and likewise at $y$,
$$
 H(c)=\tfrac13+c/12,\qquad
 I(c)=\int_0^1\frac{(1-r)^2(1-rc)}{1-2rc+r^2}\,dr.
$$
Both are positive and at most $1/2$. This is a scalar cosine experiment, distinct from the ordinary [Niven comparisons](campaign60_horizons_returns.md). The sign pair of the underlying strength cannot be inferred from cosine alone. No pre-logarithmic records are aggregated away to decide a history.

Take two positive ticks with no loss, or ticks 1–4 with one report erased at a known position. Each erased position is possible and the script, including recalibration, is chosen in advance. A reference sets the recording gain at that date to one. It costs a reference even on an erased report. The absolute noise radius is $\epsilon=1/4000$ on every retained report, including calibrated ones. Initially gains at uncalibrated dates can vary independently in $[1-\eta,1+\eta]$. Under the two possible subjects the unknown gains may also differ. Nominal readings $a,b$ have disjoint closed intervals exactly when
$$
 |a-b|>2\epsilon+\eta(a+b).
$$
Use zero in place of $\eta$ on a calibrated date. The two-tick decision needs at least one such separation on every pair of histories. For the damaged experiment it needs at least two. This tests each report against the same candidate pair.

The [LIX two-tap law](campaign59_aperture.md#where-to-pay-for-a-second-angle) gives the nominal fixed-address half-gaps. A uniform 10 ppm error allowance of at most $0.000005$ adds to $0.00025$. Height one passes both boards, with half-gaps $0.000910517$ and $0.000465382$. The integrated half-gaps are $0.000256824$ and $0.000130844$, so the second board fails even at zero drift. At offsets $1,-2$ the odd difference has greatest common divisor three with both $m$. The integrated half-gap on 21/42 becomes $0.000394897$, proving the sharp zero and one change claims. The census includes all actual lifts.

The following rounded half-gaps recompute the older **four-tick damaged** optima at zero drift before imposing the new absolute threshold.

| Orders | Receiver | Zero changes | At most one | At most two | At most three |
|---|---|---:|---:|---:|---:|
| 15/30 | Height one | .000910517 | .004355353 | .005828600 | .005828600 |
| | Integrated | .000779611 | .001330457 | .001930288 | .005409403 |
| 21/42 | Height one | .000465382 | .001385751 | .003113754 | .003113754 |
| | Integrated | .000394897 | .000394897 | .000949618 | .003860140 |

## What a reference can replace

Travel is the number of adjacent steps round the cyclically ordered installed units, minimized over joint multiplication of the word by a unit. The first unit is free under this tariff. Every switch is also counted. The archived fronts retain switches, distinct addresses, travel and references in that order. Below project to travel and references, keeping the integrated sensor and independent hidden starts.

| Orders | ppm | Two reports, no loss | Four reports, one loss |
|---|---:|---|---|
| 15/30 | 10 | $(0,0)$ | $(0,0)$ |
| | 32 or 600 | $(0,2),(1,0)$ | $(0,0)$ |
| | 5,000 | $(0,2),(1,0)$ | $(0,2),(2,1),(3,0)$ |
| 21/42 | 10 or 32 | $(1,0)$ | $(0,0)$ |
| | 600 | $(1,0)$ | $(0,2),(2,0)$ |
| | 5,000 | $(1,0)$ | $(0,4),(1,3),(2,2),(5,0)$ |

Only seven of twelve normalized two-report words on 21/42 can be made adequate even if every date is calibrated. At four reports that number is 1,598 of 1,728. For height one the corresponding counts are twelve and 1,728. On 15/30 every normalized word is repairable on each deadline. The price columns depend on the drift allowance despite these unchanged feasibility counts. A unit of travel changes which physical observations are available. On 21/42 the two-report integrated optimum at 10 ppm includes $(1,5)$, while at 5,000 ppm the unique normalized one-step choice has a lift $(13,17)$. Thus a stable scalar price can conceal a required installation change.

### A cap-optimal mixed purchase

Here are actual four-date scripts at 5,000 ppm. Each script works for **both** receivers with the indicated dates calibrated, when the receiver type is known to the decoder. A common script does not identify an unknown sensor.

| $m$ | Word | Dates calibrated | Travel |
|---:|---|---|---:|
| 15 | 1 1 1 1 | 2,3 | 0 |
| | 7 11 7 7 | 3 | 2 |
| | 7 11 17 17 | None | 3 |
| 21 | 1 1 1 1 | 1,2,3,4 | 0 |
| | 17 17 17 13 | 1,2,3 | 1 |
| | 13 17 13 13 | 3,4 | 2 |
| | 17 5 1 41 | None | 5 |

On the first board a travel cap of two requires at least one reference. For this point to minimize travel cost $T$ per step and calibration cost $R$ per reference one needs both $2T+R\le2R$ and $2T+R\le3T$, impossible at positive prices. This is the [Pascal menu obstruction](campaign59_sharedlengths.md) on another actual incidence problem. Conversely, the distinction between *when* the first movement occurs and the mere presence of a switch suggests testing the Pascal budget after a first actual page change. Here an alternative actuator that remains exact until the first switch eliminates the entire fixed-address four-date bill on both boards, while the two-date integrated receiver on 21/42 still needs the switch. Later dates in this alternate control can drift even after switching back.

### Charging the origin

Additional runs either buy the chord $2-2\cos(\pi s/m)$ at offset zero as one more vulnerable report, enforce $s=t$, or enforce $s=t=0$. At 5,000 ppm and two positive dates on 21/42, keeping the address fixed on **height one** costs two references with the chord, one with shared phase and zero with named phase. With four positive dates and one loss the corresponding integrated costs are two, two and zero, compared to four with independent starts. At 15/30 the four-date fixed integrated script needs no reference under any of those three extra contracts, compared to two without them.

### Completeness

The two deadlines have respectively $8,512$ normalized words at 15/30 and $12,1728$ at 21/42. To normalize the first purchased address, jointly rescale both hidden strides by that unit. Minimize travel over all physical lifts afterwards. Independent reflections of both reports give 7,200 and 31,752 distinct test pairs under unknown independent starts. With shared starts only simultaneous reflection is allowed, giving 480 and 1,512. Named zero leaves 16 and 36.

For each word enumerate subsets of calibrated dates by cardinality. A bit set marks exactly the histories separated at that date. Keep the union and the subset hit at least twice. For each receiver and their common installation save the first successful cost and witness for that word. More calibration on the same word cannot improve any of the four prices. The front counts are numbers of normalized **words**, not of calibration subsets.

The [code](sixty/driftaperture.py) evaluates the integrated response by the closed form in [LIX](campaign59_aperture.md#audit), enclosing each entry by interval arithmetic within $10^{-14}$ of a scaled integer. It checks every sign comparison and rounding boundary with the resulting allowance. The archive also records separate first failures when available.

## Returning a locked gain to the same schedules

Suppose one unknown gain is held across dates on each possible history, with independent absolute errors as before. Let $(a_i,b_i)$ be the nominal values on a nonempty surviving set. Put $l=1-\eta$, $u=1+\eta$. On the half of the gain square where the first gain is larger, scale both down until the smaller equals $l$. This cannot increase the maximum absolute difference. The ratio $q$ is then in $[1,u/l]$. For a candidate gap $D$, compatibility requires
$$
 q\in[1,u/l]\ \cap\ \bigcap_i
 \left[(b_i-D/l)/a_i,(b_i+D/l)/a_i\right].
$$
Lower endpoints must all be at most all upper endpoints. The exact minimum maximum gap on this half is therefore
$$
 \max\left\{0,\ \max_i l(a_i-b_i),\ \max_i(lb_i-ua_i),\
 \max_{i,j}\frac{l(a_j b_i-a_i b_j)}{a_i+a_j}\right\}.
$$
Exchange $a,b$ and take the smaller result. Half this value is the excluded additive endpoint for this pair of histories. If a move resets the gain, compute one maximum per uninterrupted group of dates and take the largest, still on the same history and erasure. The determinant term can preserve a distinction even when every scalar interval overlaps separately. It is the same ratio obstruction used for the two radial bands, now with additive error and a bounded scale.

The [locked calculation](sixty/driftlocked.py) gives the following **fixed-address** endpoints, using all pairs and surviving subsets. Each gain is fixed across all retained dates. Numbers are in millionths and the target noise is 250 in these units.

| $m$ | Reports and losses | Height at 600 ppm | Height at 5,000 | Integrated at 600 | Integrated at 5,000 |
|---:|---|---:|---:|---:|---:|
| 15 | 2,0 | 661.063 | 342.211 | 128.456 | 127.890 |
| | 4,1 | 759.970 | 511.808 | 615.282 | 390.830 |
| 21 | 2,0 | 215.661 | 161.503 | 65.414 | 59.301 |
| | 4,1 | 315.103 | 266.699 | 230.950 | 197.222 |

This verifies the return prediction. On 15/30 at 5,000 ppm, keeping the gain fixed restores both damaged receivers without travel or reference. Among the 21 words with exactly one switch, 19 suffice for the integrated receiver if gain is held through that switch, but only eight if it resets. On 21/42 none of the 33 one-switch damaged words suffices for that receiver even at 600 ppm with gain held. Conversely height one on 21/42 at 5,000 ppm keeps 31 such words with gain held, only ten with a reset.

For example, the fixed integrated failure at 21 with 5,000 ppm uses $(s,t,2g,h)=(14,16,2,1)$ at ticks 2,3,4. The extremal normalized endpoints use exact rational arithmetic on the enclosed integer values. Under the allowed gains the true half-endpoints differ by at most $2\cdot10^{-14}$, since perturbing any reading by at most $10^{-14}$ changes each gain-weighted gap by at most $2(1+\eta)10^{-14}$. Independent-date lower bounds discard candidates that cannot meet a witnessed ceiling. The [archive](../artifacts/campaign60/driftlocked.json) numbers surviving dates from zero for these witnesses.

Run `python -B -m composition.sixty.driftaperture --out /tmp/driftaperture.json` and `python -B -m composition.sixty.driftlocked --out /tmp/driftlocked.json`. The all-switch census allows independent recording errors. The locked test covers the fixed address and exactly one switch, independent starts, both deadlines and the two stress rates. A first-reference decision selected after an unknown loss, a clock with deliberate waits or a continuously wandering phase is outside this calculation.
