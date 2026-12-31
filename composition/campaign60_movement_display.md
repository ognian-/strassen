# How far can an equally fitted display script move?

[Movement](campaign60_movement.md) · [Forecast](sixty/movement.md) · [Inputs and comparisons](sixty/movement_display.py) · [Threshold calculation](sixty/movement_display.cpp) · [Independent final date](../test_composition60_movement_display.py)

**On all three fits the prepaid and advance-commitment scripts attain exactly the same extremes on receipt B when the original fit on A must be optimal.** The [first-tie replay](campaign59_paidguards.md#equal-fitted-loss-with-different-results-on-b) had found opposite changes of several seconds on two of these fits. The extremes explain how this can happen. At the lifetime fit, B premiums from 8,801.408675 to 22,971.712453 ms are possible at the very same A optimum even after enforcing solvency. Those are sharp endpoints. There is no assertion that every intermediate premium is possible.

## Reopening the complete play

Keep the [nine-date game](campaign58_movement.md#withdrawal-after-prepayment), the [advance contingency](campaign59_paidguards.md#committing-the-response-to-a-blackout), the original fitted envelopes and the disjoint archived B tape. The intact A benchmark at each possible stopping point is held fixed across receipts. The three actions are neither route or one of the two active routes. The reader chooses the early installation mask at 40 per installed route and whether to order a pending quote, unavailable on date zero. An uninstalled route costs 70 at use. There are two public expiry flags, which can be spent even against an empty order after date zero. An unexpired pending quote is shown unless blacked out. With no quote and no blackout one may buy immediately or act blind. Stopping before service on any date after the first charges a pending order and its mask, or neither when there was no pending order. Include all three displayed quote labels and the blind menu. All displayed choices and adverse continuations remain legal when substituting the B costs.

Keep the known-date outages, the before-order announcement and the prepaid outage announced after the early order. In the committed variant, name a blind fallback for the next date at the present order, before seeing the current response. If the blackout occurs, apply the current blind name and continue without further blackout risk. Otherwise carry the same new name through every possible answer. The advent of the blackout still permits future decisions to depend on its occurrence.

For each history-dependent deterministic script evaluate its worst fitted A premium, worst B purchase bill and worst B premium. Each maximum is over all adverse histories including every stop and flag pattern. The bill and premium need not peak on the same history. B costs are evaluated retrospectively. Even when optimizing against B choose an entire script on the common public history tree with no extra receipt-identification signal. No cost that would only have become visible on B is supplied during playback.

## Local and global optima

First impose optimality at **every** local minimizing decision, retaining all ties. Compare that restriction with imposing only the optimal A value at the root. A poor adverse branch can leave slack on its sibling. A globally fitted script can use that slack and still attain the same worst A premium.

All amounts below are ms. The two middle columns bound the B premium under local optimality. The last column gives the exact B premium endpoints for globally fitted scripts that keep the actual bill at most 600, simultaneously for both rules.

| Fit | Fitted A | Local prepaid | Local committed | Solvent global, either |
|---|---:|---:|---:|---:|
| [Concurrency rectangle](../artifacts/campaign60/movement_display0.json) | 9,006.984114 | 14,588.881264–21,868.709470 | 10,093.521336–21,868.709470 | 10,093.521336–26,108.629474 |
| [Concurrency skew](../artifacts/campaign60/movement_display1.json) | 8,017.024215 | 11,564.633595–16,934.983646 | 13,163.351027–19,652.920718 | 11,564.633595–26,889.179532 |
| [Lifetime skew](../artifacts/campaign60/movement_display2.json) | 6,593.585886 | 16,058.760949–16,058.760949 | 13,150.952535–16,058.760949 | 8,801.408675–22,971.712453 |

In the last row the first committed replay had picked the best local endpoint and prepaid had no local flexibility at all. In concurrency skew the committed replay picked its worst local endpoint. The restriction to local minimizers is itself a behavioral constraint. The possible extremes under one contract need not contain the other even if every complete committed script can be mimicked in the prepaid model.

Keep all three blind names. On lifetime, naming route 2 costs 11,062.149365 on A. Names 0 and 1 retain the optimum but at their respective best solvent replays cost 8,801.408675 and 9,010.633259 on B. In concurrency skew names 0 and 1 attain the same best B premium but their worst solvent replays differ by 4,932.609586. Every fixed-date control and every initial name is evaluated at its own attainable optimum.

### Paying actual receipts

The rectangle uses 600 posted, and each skew fit uses 570 posted plus 30 reserve. These are the ranges of the **worst actual bill** among scripts fitted globally, again equal between prepaid and commitment.

| Fit | Before filtering | After enforcing 600 | Best A with no reserve |
|---|---:|---:|---:|
| Rectangle | 591.018739–596.061684 | 591.018739–596.061684 | 9,006.984114 |
| Concurrency skew | 571.431766–627.956279 | 571.431766–587.956279 | 8,451.350316 |
| Lifetime skew | 544.647907–622.846271 | 544.647907–586.129475 | 6,593.585886 |

The 1.431766 of reserve used by the earlier concurrency replay is compulsory at the A optimum. Eliminating it while holding the posted schedule fixed costs exactly **434.326101** in fitted premium. In lifetime, removing the insolvent scripts cuts the upper premium from the extrapolated 23,003.891745 to 22,971.712453. In concurrency the insolvent scripts add no new premium endpoints. The other model remains solvent even without filtering.

## A common target instead of a fixed fit

Permit giving up fitted optimality and minimize the larger premium across both receipts in the same solvent script. The optimum rises above the old 5,201 target even without a blackout. Here seeing B is allowed when *selecting* a script and all A prices, benchmarks and caps are retained.

| Fit | Intact | Before order | Prepaid | Committed |
|---|---:|---:|---:|---:|
| Rectangle | 5,665.117952 | 9,864.190609 | 10,093.521336 | 10,093.521336 |
| Concurrency skew | 6,232.381158 | 8,827.363005 | 8,827.363005 | 8,827.363005 |
| Lifetime skew | 5,758.304294 | 7,283.695456 | 7,283.695456 | 7,283.695456 |

Conceding on A buys nothing on the rectangle prepaid case. On prepaid concurrency skew it lowers the best simultaneous premium by 2,737.270590. On lifetime the decrease is 1,517.713219. None of these retrospectively selected scripts is a fresh validation. No new timing receipt was collected on the shared, thermally variable host.

## Computing sharp endpoints

Use integer half-nanoseconds. A first pass computes the ordinary minimum fitted premium, retaining the extrema of all local ties. For the second pass give each position remaining A credit, remaining B credit, and a remaining upper bound $v$ on A premium. For a terminal at stop $i$ with benchmark $a_i$, accept precisely when $-a_i≤v$, returning zero remaining bill and B premium $-a_i$. For a transition with A spending $d$, A loss $l$ inclusive of spending, B spending $e$ and B loss $r$, subtract the corresponding spending from each credit and pass $v-l$. Restore $e,r$ to the B answers. Reject negative credit at any stage.

For each of bill and premium store the smallest and largest attainable **worst** value.

* At a choice discard infeasible alternatives, taking the least lower and greatest upper value.
* At an adversarial branch require all children feasible and take the greatest lower and greatest upper value. The least worst value is attainable because the script can choose the continuation separately after each public answer. Any choice already promised has been fixed before this maximum.

Induction proves both endpoints for each quantity separately. It does not impose their simultaneous attainment. At the root choose $v$ equal to the A optimum. For a common threshold $t$ ask whether the lower B premium under $v=t$ is at most $t$. This test is monotone. For removing the reserve ask whether any script is feasible with the two credit limits equal. Every reported minimum is checked at its last successful and adjacent smaller half-nanosecond whenever a search was needed.

A direct enumeration of complete cost profiles grew rapidly. Instead, each exact threshold answer carries an interval of $v$ on which the same answer is certified. Subtracting a fee translates intervals, and intersecting intervals preserves every child's result. At an adverse node one impossible child suffices to certify impossibility over its own interval. Merge adjacent intervals only at equal results. Below the local optimum the branch is automatically infeasible.

One further simplification replaces a credit by the greatest possible remaining payment no larger than it, using a superset of the legal totals. The installation amounts in this set are 0, 40, 70, 80 and 110 plus any subset of the two quote fees per date. This is safe because no legal continuation can distinguish two credits between consecutive totals. Apply this to posted credit and to actual credit on the last three dates. If actual credit already covers posted credit plus the maximum possible actual quote overrun under that posted credit, it cannot bind. The sum of all positive fee differences is at most 352.746607 in the three panels, so the 2,000 sentinel exceeds even the unconstrained worst funded bill. Independent final-date enumeration verifies the global endpoints on intact, prepaid and committed-name controls for all three fits.

The [temporal calculation](campaign60_movement_cohort.md) found a short-branch charge which changes the optimal price while leaving the deadline charge fixed. Here the same distinction explains why a globally fitting policy can be locally expensive. A return test is to disclose only one bit about the future fee curve at a chosen date, then ask for the last date still allowing the best separate solvent premiums.
