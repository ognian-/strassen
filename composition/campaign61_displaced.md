# LXI · Which products can be bought before disclosure?

[Forecast](sixtyone/displaced.md) · [Joint experiment two](campaign61_plan.md) · [Other calibration results](campaign61_calibrations.md)

A displacement of the diagonal difference alone leaves the two off-diagonal responses unchanged and preserves the sum of the diagonals. That observation gives an exact purchase date under loss. The corresponding diagonal correction is much smaller in a different gallery, where even a positive combination of every squared error misses the decisive constraint.

* [Eleven common products at order six](campaign61_displacedlate.md). The latest sign disclosure moves from the interval 8–11 to **exactly eleven** at $0.0011$. The same solution works with zero, one or two disclosed losses, and over an interval of amplitudes.
* [A failed generator step](campaign61_displacedmoves.md). The order-five angular test requires **eight** fixed height-four measurements with one silent failure. At order six a modular comparison forces a fresh prefix, raising the common full-matrix price to **nine**. The first step can merge two histories permanently.
* [Thirteen fixed old pivots](campaign61_displacedretained.md). The order-five path beginning with $S$ attains the lower price **seventeen** after two losses at $0.0011$, gain at most 98.128. The particular candidate for $t=0$ on this path requires gain at least 101.805. Repricing the actual decoder excludes the entire proposed installation there.
* [Thirteen total products at the tiny probes](campaign61_displacedthirteen.md). At orders three, five and six a bounded list of thirteen works without a gain cap. Its unavoidable fees exceed 2,000. With gain 100 the general lower bound fourteen holds through $10^{-6}$ tolerance, using three measured phases and their multiplication law to handle arbitrarily close products. At $10^{-3}$ the answer with capped gain remains 13–14.
* [A diagonal tilt at order three](campaign61_displacedtilt.md). Both eleven clean and twelve with one loss have transition brackets of width $10^{-39}$. No weighting of the squared responses can match the new upper certificate by a spectral trace alone. The extra constraint is that all readings must use a single projection.
* [Nine finite-displacement sites](campaign61_displacedphase.md). The three actual error laws select different calibrations of a common bank even on the same side of the singularity. Independent choices lower the worst one-error amplification times displacement from about 108.196 to 80.301 at $+10^{-6}$. The near-coincident fourth angle needs its own gain test.
* [Recursive 49](campaign61_displaced49.md). Protecting the original outputs and twelve inserted answers after one loss costs four additions over the installed 70. Changing representatives inside the same span can bring the price down to two. The mixed products protecting a thirteenth answer improve worst gain and worsen the integral multiplier on every tested bank.

These comparisons separate the span needed to serve the client from the dependence among the actual purchased rows. A concrete next experiment is to transport the low-rank dependency of the 49 to the two-loss test on the retained pivot products. Require two independent dependencies, testing **every** pair of entries in the resulting two-column matrix. For the reverse experiment try to protect the thirteenth inserted output using only five extra buys, taking the earliest missing pair on the retained path as a design warning. Keep original scales and compare rational and signed choices before changing the decoder.

## Reproduction

From the repository root in the project environment, use a separate output directory for each replay.

```bash
out=$(mktemp -d)
for suffix in 49 late moves phase retained thirteen tilt
do
  python -B -m "composition.sixtyone.displaced$suffix" --out "$out/displaced$suffix.json"
  cmp "$out/displaced$suffix.json" "artifacts/campaign61/displaced$suffix.json"
done
python -B -m unittest discover -p 'test_composition61_displaced*.py'
```
