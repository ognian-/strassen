# LXI · Which observations can actually be used together?

[Plan](campaign61_plan.md) · [Predictions, revisions and controls](sixtyone/observations.md) · [Tests](../test_composition61_observations.py) · [Earlier collection](campaign60_observations.md)

A context that looks individually admissible often cannot occur with its neighbours in the same object. Demanding simultaneous realizability gives an improved lower bound on three different costs and a cheaper adaptive measurement. It also suggests looking for **one late observation** that selects an entire physical plan.

## Start with the common geometry

* **Retired balls.** [Three missing labels](campaign61_observations_split.md) already force a matching on the fifteen-bit board at the 128 threshold to be one of the familiar types. Any new example of size at most 128 must use at least **thirteen** directions. The unrestricted interval left for the minimum is 50–128. In the [physical checks](campaign61_observations_anchors.md) only 15 of 135 normalized matchings cover all retired points. A return to simultaneous pair pricing forces 24 sites and six excess failures for a path or triangle of three overfull centres.
* **Shared purchases.** A compulsory double incidence on [two Pappus coordinates](campaign61_observations_union.md) forces global excess **above $1/248$** at early rate at most one bit. Repeating the test with an actual leaf budget excludes every 49-leaf purchase on 73 of the 189 regular essential triangle lists, including 63 where the earlier price allowed it. Nine parents still cost 49 or 50. The 23-parent, 29-leaf reversal still works. The end-3 experiment has exact finite prices at both exponential transitions. On the 148 retirement games knowledge of only the **type** of first loss gives the sender the fully public price.
* **One damaged record.** In [the forest sensors](campaign61_observations_forest.md) each option in a final choice can seem unsafe, but the rival explanations cannot agree on one place for the common four-set error. A fixed price of twelve drops to adaptive upper bounds ten and eleven. On the [live three-credit graphs](campaign61_observations_live.md) independent controls seeing their actual lists are limited to degree four. Between two separate copies one communicated parity reaches degree seven.
* **Physical labels.** [A single installation](campaign61_observations_maps.md) serving all eight ordered endpoint banks costs exactly fifteen paid labels, or 150 bits in the specified list convention. Forgetting the coupled four-client obstruction can make fourteen appear possible. On the harmonic side even arbitrary relocation of the five singleton blocks cannot eliminate the Walsh obstruction. A two-label exchange improves the number of drops from 112 to 106, at the two recorded work prices.

## Then vary when the distinction is disclosed

* In [the integer prefixes](campaign61_observations_digits.md) the two strict witnesses first lose all real continuations at integer depths 40 and 5. Applying modular tests at the later dates changes both answers. On the common valuation strip a single factor order prices all delayed alternatives at once. Deeper inputs can require more settings than factors. Two shifted readings suffice for the degree-four inverse on the nine-bit tails despite every shifted reading failing there alone.
* In [the service and deadline experiments](campaign61_observations_dates.md) two contracts suffice for arbitrarily many disconnected intervals of strict advantage for First. The other direction uses the physical geometry of a common last payment. Retain the last use of each of the three acts. Two families of slots then give a polynomial feasibility test even with arbitrarily many compulsory dates.
* The [guarded return law](campaign61_observations_transport.md) has growth factor $3(1+\sqrt5)/4$ per endpoint and two independently realizable endpoints for $n\ge5f$, up to polynomial factors. The extra charge to store both guard conventions together remains at most one bit over the unrestricted one. For the late-sale intervention, simultaneous discounts change the surviving pair by a strict inequality in the four direct tolls. Two individually ineffective cuts can switch it.

[Deleting contradictory responses](campaign61_conflicts.md) applies the same test to a client roster with a *single* admissible state. Releasing another label, moving a measurement to a different date, and excluding one client can change the achievable collection in different ways. A next joint test would charge one advance bit on the forest transcript and on the first shared triangle request. Compare allocating it to an early path choice with retaining it for a specific later ambiguity. The earlier label must describe a whole physical action under all subsequent compatible reports.

## Reproduction and limits

From the repository root in the project environment, use the following for the fourteen separate panels. The last uses a C++20 compiler and a temporary directory. The regular tests read the archived evidence. They include an independent seven-bit projection test and reweight the exceptional triangle orbits.

```bash
for part in anchors split clocks deadlines digits forest glue guard halves live lookup sales starts triangles
do
  python -B -m composition.sixtyone.observations_"$part" --out "/tmp/observations_$part.json"
  cmp "/tmp/observations_$part.json" "artifacts/campaign61/observations_$part.json"
done
python -B -m unittest test_composition61_observations
```

The [eight long cones](campaign61_observations_live.md#the-eight-long-cones) use one separate cold reconstruction, with the exact receipt retained for the routine replays. The forest reading count charges reports, allowing exact real decision tests. Small numerical searches for candidate digit prices were followed by exact determinants. Bounded local pricing and early termination on the three triangles leave surviving budgets undecided. The unrestricted matching, the unrestricted adaptive sensor minima and the full three-triangle 49 question remain open.
