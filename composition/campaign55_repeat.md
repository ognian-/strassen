# LV · Do the pricing decisions survive independent replay?

[Original worker receipts](../artifacts/campaign55_replay) · [A pair of full regenerations](../artifacts/campaign55_verification) · [Price reconstruction](fiftyfive/_deployment.py) · [Summary](fiftyfive/_observations.py) · [Run instructions](fiftyfive/protocol.md)

We repeated the [posted-price experiment](campaign55_quotes.md) and [incoming filters](campaign55_jetgates.md) during the all-panel verification on the same host. These are additional observations on the same inputs. They test sensitivity to timing. The original conclusions and misses remain in the two studies.

## Posted offers

For each of three lengths there are four installed runs and four cold builds. Include both loading and compilation as appropriate. For the asynchronous experiment compare Python time with compiled time after loader and rent. The last two columns give regret in seconds at the public price per query. Reordering the jobs or charging the observed query time would define different tests.

| Pass | Installed wins / 12 | Cold wins at 36, 96, 288 | Positive delayed gains / 6 | Always defer | Trust previous posting |
|---|---:|---|---:|---:|---:|
| Original A |12|0, 0, 1|3|2.943|2.368|
| Original B |12|0, 0, 1|3|15.433|2.187|
| Regeneration A |12|0, 0, 2|6|65.120|25.468|
| Regeneration B |12|0, 0, 0|6|40.303|20.548|

The installed prediction holds on all 48 jobs. All four cold wins occur at 288. The delayed rule beats deferral on all four passes, reversing the fixed-price forecast by the same sign despite the change in gain counts. The immediate rule has the lowest posted-price regret among the four asynchronous policies on every pass. Its regrets move from 0.600 seconds on both originals to 24.818 and 9.954 on the later observations.

For synchronous offers, the unlimited threshold rule minimizes the paired-worker price on all four passes. Using the mean literal cost instead changes the winner on original A alone. See the [archived price definitions](campaign55_quotes.md) before comparing the two readings.

## Count filter against installation

Aggregate across the same 56 cases per pass. The units are milliseconds. Charge each predictor's sample and the setup of the installed index. Each cell gives the cold and reused measurements in that order.

| Pass | Direct | Count filter | Selector 256 KiB | Selector 1 MiB |
|---|---:|---:|---:|---:|
| Original A |783.3 / 665.9|453.9 / 341.5|695.5 / 599.8|701.3 / 584.1|
| Original B |578.9 / 821.0|362.9 / 500.4|508.2 / 772.6|503.4 / 764.8|
| Regeneration A |656.0 / 684.3|375.1 / 376.8|547.3 / 622.7|558.7 / 629.4|
| Regeneration B |1459.5 / 1584.0|760.6 / 753.0|1206.3 / 1298.5|1245.5 / 1391.1|

On all eight runs **both selectors beat direct and lose to the count filter**. Which selector costs less varies. The reported gain concerns this component on a shared machine. The graph solver is common to the methods. These measurements do not establish which individual case benefits or how the total application fares.

Run `python -B -m composition.fiftyfive._observations` to reproduce the comparisons. The full suffix arrays follow the seven rows of the [earlier table](campaign55_jetgates.md). The [verifier](fiftyfive/_repeat.py) also checks the worker intervals, byte counts, commitments and decisions separately from timings.
