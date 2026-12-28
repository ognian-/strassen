# What can one advance reading buy?

[Protocol](fiftyseven/display.md) · [Earlier tariffs](campaign56_menugame.md) · [Two receipts](../artifacts/campaign57_verification/) · [Calibration](fiftyseven/calibrate.py) · [Game](fiftyseven/_displaygame.py) · [Contracts](fiftyseven/forecast.py) · [Replay](fiftyseven/validation.py) · [Independent price arrays](fiftyseven/choices.py) · [Tests](../test_composition57_display.py)

A pending price on job nine was worth **1,225 ms** in guaranteed loss under the old postings at 600 ms credit. At the larger of the two new measured reading prices on each date, rounded up to whole milliseconds, withholding the same pending facility costs **zero**. Now withholding the immediate job-nine query costs **2,215 ms**. These differences are over all admissible strategies. An extra right may become useless when the price of exercising it changes. The fitted gain and the price of learning a fee play different roles.

## Two fresh physical collections

Run the [same workers](campaign56_menuclock.md) and original receipt verifier. Pin everything to a single logical CPU with a 30 percent duty target on the group. Other checks share that CPU and the host load changes. Both result streams reproduced the LVI answers exactly. The first unpaced attempt was terminated for temperature and discarded. There are no timings from it in the fit. Use the complete paced A for calibration. Commit the fit and generate the forecast before inspecting the complete B. The [first collection](../artifacts/campaign57_verification/menuclock.a.json) and [second](../artifacts/campaign57_verification/menuclock.b.json) are distinct from LVI A. The [pace record](../artifacts/campaign57_verification/menu.pace.json) includes thermal holds. Rereading receipts reproduces the arithmetic. Timing a new worker would give a new sample.

| Conditional measurement | A | B |
|---|---:|---:|
| One installation, seconds | 36.084 | 37.012 |
| First job recovering installation | 3 | 4 |
| Nine cold builds, seconds | 333.565 | 390.514 |
| Cold wins at 36, 96, 288 calls out of three each | 0, 0, 1 | 0, 0, 0 |
| Pending wall seconds | 1.144 | 1.401 |
| Certified overlap seconds, all eight jobs | 1.095 | 1.204 |

As before, inclusion and exclusion bound the overlap. For serial workers use both durations in the launch window. For concurrent workers use their maximum. An overlapping query is still charged. The receipt checker prices cold and reused installations, each loader, checking and preparation separately. The experiment with posted fees **replaces** physical build prices. It compares gains over either each route's own reference or the common arithmetic mean. All new games keep integers in half-nanoseconds.

## Calibration with two possible gains

In each group let $[l,h]$ be the smallest interval containing both gains in the calibration jobs. Let $d$ be the largest simultaneous difference in absolute value. Test equal gains, the band $|x-y|\le d$, and the entire square. A fixed choice incurs the largest of the three fee-adjusted surpluses minus its own. This is convex in the two gains, so it suffices to check vertices. Six points suffice even at the two degeneracies. Use the [prior move order](campaign56_menugame.md) including both expiries, pending and current readings, two activation stages and the next pending charge at each unknown stop. In the compulsory variant every public revision requires a current quote, including after an unpaid advisory. For optional service reproduce all six old modes at 600, including the independent endpoint values and stopping premiums.

The nine-job fit in A has zero misses by construction. In B, 6 of 9 pairs lie outside the pooled lifetime square with paired references, 7 with common references. Splitting by concurrency increases those counts to 8 and 9. Splitting by order alone or both markers also gives 8 and 9. These [calibration comparisons](../artifacts/campaign57/validation.json) are conditional on nine jobs, including sparsely populated strata. They carry no distribution-free coverage claim.

| Rectangle policy with optional current query | Terminal optimum, ms | Extra for unknown stop, ms | B purchases by the stopping policy, ms | Maximum scale on B query durations |
|---|---:|---:|---:|---:|
| Paired, lifetime | 93,250.34 | 6,104.32 | 1,247.01 | 0.344 |
| Paired, lifetime and concurrency | 24,010.32 | 6,086.69 | 594.64 | 1.018 |
| Common, lifetime | 93,598.57 | 6,333.93 | 741.61 | 0.647 |
| Common, lifetime and concurrency | 25,036.56 | 5,922.94 | 604.22 | 0.986 |

All four premiums exceed the 5,201 allowance. All four realized service-plus-purchase losses stay under their large limits on B. Only the second policy stays solvent. Making its refresh compulsory costs about 1,060 ms of credit on B. The last column takes the minimum over stops of (600 minus all activations due) divided by actual reading fees due, with the next pending order already paid. This is the scale for the **frozen script**. Reoptimizing the policy has a different threshold.

The [LVI stopping script](../artifacts/campaign57/validation.json) for the joint 600 game fails the service guarantee on B at job five. Credit fails later, at seven. On A those dates are five and six. This reproduces the forecast of a service failure before a credit failure. Both clock conventions agree on these dates. The archive retains all four budgets, every stop, both terminal and unknown horizons and the two activation controls. Forecasting too wide a range can protect service while inducing excess spending.

## An exact error allowance

For sorted observed gains $p\le q$, the least possible oscillation of $(0,p-x,q-y)$ over the width-$d$ band in the square is

$$
D=\max(0,l-p,q-h,q-p-d).
$$

Each term is forced by one pair of entries. Set $r=\min(q-p,d)$, clip $p$ into $[l,h-r]$ to obtain $x$, and put $y=x+r$. This meets the bound. The change in any regret is bounded by the oscillation because each regret is the maximum of pairwise differences. Therefore every posted cap remains valid after adding the sum of these distances and the actual minus posted purchases to date, including next pending purchases. The distance is sharp for this perturbation norm. An individual chosen action can need less. Comparing only to vertices and the diagonal adds **10,075.56 ms** unnecessarily over the nine B jobs in the first table row. This gives a useful transfer to the route problem. Distances to two separate scalar bands ignore the coupling constraint $q-p-d$.

## How long may the flag be delayed?

Allow a single extra installation in the nominal game after a paid pending answer, before learning the expiry flag. The loss is nondecreasing in its fee, since the right can be ignored and a cheaper realization can imitate a dearer one. At 70 a late installation always suffices. The last integer fees that strictly improve the guarantee at 300, 600 and 900 credit are **34, 64 and 69**. At 600 the extra right for 40 improves terminal loss from 11,462 to 9,610 ms. The stopping premium rises from 3,308 to 3,890 ms. The [forecast](../artifacts/campaign57/forecast.json) saves both sides of each threshold.

In a second game the pilot reveals the serial or concurrent regime at one named job. Other jobs face the union of both possible squares, maximizing the loss of each available action over regimes. Choose the pilot location and pay in advance. Compare disclosure at time zero with disclosure just before the named job's first activation or pending quote. The second version must share the entire earlier strategy. The [independent backward arrays](../artifacts/campaign57/choices.json) take a pointwise maximum of the two continuations **at that date**, then propagate the result backward. At location seven and price 300 this delay costs 394.001726 ms paired and 60.5922575 ms common. With the location free to choose, only a zero fee wins on the integer grid, at job one or four. Even a free signal is useless at seven other dates.

Finally forbid each named pending or immediate query throughout the policy tree and optimize again. With nominal paired service and nominal charges, withholding both on jobs 3, 6 and 9 raises the best loss by 295, 2,343 and 3,243 ms. Pricing queries with the two receipts gives an **ex post** whole-ms tariff. The guaranteed optimum on that tariff is 12,554 ms. No individual pending query is essential there. The lost immediate rights on those three jobs cost 2,213, 2,208 and 2,215 ms. This prospective offer test keeps every indistinguishable history coupled before learning the price. It does not assert that a particular recorded script could be run unchanged after deleting its information.
