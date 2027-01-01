# Which erasure needs a second edge?

[Forecast](campaign63_rightsets_predictions.md) · [Earlier point and window tests](campaign62_rightsets_points.md) · [Double cuts and restricted trees](sixtythree/rightsets_outage.py) · [Policies and cut optima](../artifacts/campaign63/rightsets_outage.json) · [Both damage tests](sixtythree/rightsets_pair.py) · [Attained charges](../artifacts/campaign63/rightsets_pair.json)

## The fixed return programs

Retain the two physical route orders at each of 383, 577, 769. One return point fails, erasing exactly the readings with nonzero reduced coefficient there. Use the same signed pair names on both routes, route disclosed to the decoder and both external endpoints retained. An additional surviving reading can be erased at a declared index. Charge every acquisition separately, even a second copy of a pair. With no repeated acquisition allowed, losing a pair already makes this impossible. Each example has cuts with just one useful label.

Here are the lexicographic minimum counts on a common installation, total signed pairs and the number requiring external instruments. Each column includes a point outage.

| Route target | No further loss | One raw loss | One pair loss | Either loss |
|---|---:|---:|---:|---:|
|383|28 / 21|29 / 22|47 / 40|48 / 41|
|577|31 / 23|32 / 24|52 / 44|53 / 45|
|769|31 / 23|32 / 24|52 / 44|53 / 45|

If the route is known at installation, for 383 the corresponding first route costs are 24/17, 25/17, 41/34 and 42/34. The other route adds one to the first number throughout. For each of 577 and 769 the first route costs 27/19, 28/19, 46/38 and 47/38. Again the other adds one to the first count. Concealment even at decoding still fails by the earlier matched failed-column example. Repeating readings does not change it.

For a failed point with column $c$ and support $I$, the [earlier signed cut lemma](campaign62_rightsets_points.md#which-cuts-must-be-crossed) applies. It uses the checked nonzero weighted sum on every proper nonempty subset of $I$. Each cut must have one surviving signed pair crossing it with sign $-c_i c_j$. To withstand loss of a pair, require at least two copies crossing each cut. A second kind of obligation arises from a raw survivor $x$ outside $I$. If it is lost, a surviving pair linking it to another index outside $I$ determines its missing value. If there is no such pair, that residual is absent from every remaining report. Its weight is a unit, so the same height-two change as in LXII alters the terminal sign while all surviving data agree. This uses the triangular invertibility of the residual coordinates with fixed start. Every pair touching $x$ and $I$ was already erased by the point. Thus each surviving raw index must have degree at least one in the graph induced **outside** $I$, with either sign. If the erased reading is unknown in kind until service, impose both conditions simultaneously. Two missing survivors at once would require different tests.

The solver first removes duplicate and containing cuts. Keep the bitsets of rows requiring one or more units and rows requiring two. Branch on every signed edge of one still-required cut, decrementing every obligation it hits. Compare costs lexicographically with the actual [single-gate list](campaign61_rightsets_programs.md#retaining-pairs-before-the-route-is-known). Start with only point cuts and add one failed raw obligation of an optimal menu at a time until every outside graph passes. Each interim optimum lower-bounds the full objective. The last menu satisfies it. **Doubling cuts alone is insufficient**, including on the paired routes where a different double-cut optimum can repair a first failed outside vertex without resolving them all.

## The 144-question windows

Keep the clean depth-four service, the first trusted count, the original base trees and one helper estimate for a silenced support or two for one wrong support. Each helper estimate is parity up to known complement with disjoint physical supports. As in LXII, exclude every base support from the helper stock and do not reuse a helper on a path. Test first requiring an estimate to agree only throughout its trusted half of eight alternatives, then only on its actual subtree. Sharing across incomparable branches remains legal.

**Width two suffices at all three starts and width one is impossible**, even permitting the original tree to change. The first call after the trusted measurement has to split eight alternatives into four and four to keep base depth four. On the half where the first count is one, identify balanced splitters up to complement and collect distinct eligible supports per split. At 51 there are three singletons. At 78 there is one singleton and two pairs, at 79 two singletons and one pair. No split has the three different supports necessary for two width-one estimates beside the base. This lower test ignores each particular base bank. For upper bounds enumerate all one- and two-question estimates at each node, select disjoint pairs, recurse on both children and replay all sixteen alternatives against every eligible fault. The silence policy uses the first of each pair. The majority policy uses both.

| Start | Half, installed / silence / majority | Current subtree, installed / silence / majority |
|---|---:|---:|
|51, revised bank|35 / 9 / 14|30 / 8 / 12|
|78|30 / 9 / 15|27 / 7 / 12|
|79|32 / 9 / 15|25 / 8 / 13|

These installation and call counts are witnesses. Only width is optimized. Both width-two searches fail on the older 51 bank under the stronger base exclusion, so changing the bank still matters. The archive records three there as a lower bound. The earlier unconditioned four-helper control remains an upper bound. The older failure is a fixed-tree result, with no assertion about every rearrangement of its base calls.

The double cut suggested looking for three supports on each *conditioned* splitter. Conversely the window result isolates a possible saving on point designs. Require sign recovery only within a preannounced family of routes and failed points, then restrict each signed acquisition to the relevant outside graph and compare the price to the all-point guarantee at identical damage timing.
