# When does a released choice change the price?

[Prediction](campaign64_rightsets_predictions.md) · [Earlier prices](campaign63_rightsets.md) · [Independent replays](../test_composition64_rightsets.py)

A single optimum can hide which resources every possible optimum must use. This campaign reconstructs those alternatives in several different geometries.

* [All minimum binary lists](campaign64_rightsets_rank.md) and [thirteen early walks](campaign64_issued.md) ask what can change before a physical test is chosen.
* [Fourth-call cards](campaign64_rightsets_marks.md) and [observation directions](campaign64_rightsets_points.md) distinguish losing a copy from losing the address itself.
* [Grants and commands](campaign64_rightsets_steer.md), [joint counts and repeated attendance](campaign64_rightsets_joint.md) and [closing every return](campaign64_rightsets_return.md) impose different disclosure times.
* The next two tests retain the physical crossing dates or original successor graph. They determine which alternatives survive before using a packing or a price bound.

## Inspecting a path with one slack pair

[Physical masks](sixtyfour/rightsets_slack.py) · [Every profile and attaining paths](../artifacts/campaign64/rightsets_slack.json) · [Earlier zero-slack packing](campaign63_rightsets.md)

Keep the 496 minimum peak fees, legal moves and shortest whole-block service with no waiting. On the seven old complete trials with one slack pair and on $(0,25)$, the shortest length has the form
$$
          2(j-i)-1+2q,\qquad q=K+1,
$$
where $K$ is the least required radius in background inversions. At $(0,25)$ the previous sharp length is 53. Keep $(0,7)$ and $(0,8)$ as controls without slack. Once the path and the inspection date are independently committed, score one when the order outside the two marked letters has an inversion **after** that move. In addition to ordinary inspection, test a veto on the dates common to all shortest paths.

For each adjacent crossing use the actual prefix set, both letters and the allowed move masks. The threshold is symmetric in the two letters and independent of their order, permitting a reverse search on the same edges. The number of moves increasing the inversion distance to the target is exactly $q$. Traverse whole permutations in breadth-first order, charging such a move immediately. No crossing at cut $k<i-q$ or $k\ge j+q$ can participate. Across every used exterior cut, the set of letters on its left is initially the target set. Its first crossing moves a smaller target rank out and a larger one in, spending one excess move. The connected component of used cuts containing $i,\ldots,j-1$ therefore extends by at most $q$ cuts. Any disjoint component can be deleted without changing a remaining prefix set or pair, contrary to shortest length. The same applies at the other end.

Retain only a shortest distance at each visited permutation. Each prefix of a successful shortest path is shortest to its endpoint. The excess count of a prefix follows from its length and its current distance to the target. Then start at the goal and follow **all** legal edges to states at distance one less from the start. This is the complementary shortest-suffix test. A 600,000-state guard returns no exclusion if hit. On the resulting acyclic graph store the distinct bitmasks of inspection dates and a flag for whether a crossing outside $[i,j)$ occurred. Paths merging at an identical permutation with an identical mask and flag are interchangeable for this test. Store a physical witness per retained entry internally and publish one per minimal mask, plus an exterior witness when present. A flag records actual use of an exterior cut. It does not assert such use is unavoidable.

Strip the dates vetoed by the inspector and remove proper supersets of remaining dirty sets. An empty set means a path always escapes. Otherwise hit all remaining sets by branching on each date of a small unhit set. With a hitting set of size $r$ and $r$ disjoint dirty sets the value for $k$ hidden dates is exactly $\min(1,k/r)$. Sample distinct hitting dates uniformly for attainment, or mix the disjoint paths for the upper bound. Without a veto a nonempty common intersection already gives certainty. The inspection proof does not assume the dirty sets are intervals.


All ten searches finish. The exact-date inventory rises from 464 to **465** via the new $(0,25)$ closure. Counts refer to distinct date sets. Here the exterior flag is constant within each row. Every row except $(0,25)$ has a packing attaining its post-veto cover number, or an empty dirty set after the veto.

| Endpoints | Length | Distinct masks | Two intervals | Exterior cut | Common dates | One date after veto |
|---|---:|---:|---:|---|---|---:|
|0,7|15|49|0|never|none|1/2|
|0,8|17|57|0|never|12|1/2|
|0,25|53|44,527|43,991|never|none|2/7|
|1,7|15|28|12|never|8,9,11–13|1/2|
|7,10|11|3|0|always|4–9|0|
|20,25|13|12|5|never|7,8,10–12|1/2|
|20,31|25|168|77|never|13,14,16–18|1/2|
|23,29|15|44|29|never|8,9,12,13|1/2|
|25,29|13|17|0|always|6–10|1/2|
|25,30|13|84|75|never|3,10|1/2|

The first complete pass compared each mask against every smaller candidate. Its replay reduced the workload by keeping only inclusion-minimal candidates in increasing size. This gives the same answer because every strictly smaller mask contains a minimal one. The two archives agree.

### An exact seven-vertex inspection game

At $(0,25)$, 162,867 forward states reduce to 2,487 shortest-prefix and shortest-suffix states. There are 81 inclusion-minimal dirty sets. Each consists of **two runs of three consecutive dates**. The first minimum, for example, has dates 26 through 28 and 35 through 37. The following reduction is checked independently in the [test](../test_composition64_rightsets.py).

Use seven vertices numbered zero through six. The graph has edges
$$
   \{0,1\}\times\{3,4,5,6\},\qquad25,26,36
$$
where $25$ denotes the unordered pair of vertices 2 and 5. Represent vertex $i$ by date $28+3i$. Every minimal mask induces precisely one graph edge on these dates. Conversely, for **every** edge $ij$ the mover has a shortest physical path whose dirty set is exactly the two whole blocks
$$
   [26+3i,28+3i]\ \cup\ [26+3j,28+3j].
$$
Thus the inspector can play any graph strategy on the representative dates. Against the converse paths an arbitrary choice of dates hits at most as many vertices as there are dates. This certifies equality of the two games for every inspection budget, with no restriction on the mover or the inspector in the original problem.

| Hidden inspection dates | 1 | 2 | 3 | 4 or more |
|---|---:|---:|---:|---:|
| Sharp detection probability | 2/7 | 4/7 | 4/5 | 1 |

* With one date choose a uniform vertex. With two choose uniformly among $01,02,12,34,46,56,35$. These are independent pairs whose seven vertices each occur twice. The mover answers either inspection budget with equiprobable edges from the multiset $04,04,25,25,13,16,36$. Each vertex occurs exactly twice, so $k$ dates see at most $2k$ of the seven equally likely choices.
* With three dates choose uniformly among $456,356,345,016,012$. Every edge meets at least four of these triples. For the upper bound play uniformly on $04,25,13,16,36$. These five edges form two disjoint pairs and a triangle. Any four uninspected vertices contain a whole edge, so success cannot exceed four fifths.
* With four use $0,1,2,3$.

In particular the probability at one date differs from both the integral-cover prediction $1/4$ and the disjoint-packing bound $1/3$. The need for a fractional strategy survives an exact physical check. This returns the logic of the [product-card retraction](campaign64_rightsets_rank.md) to dates. A map of tests to a smaller graph gives one inequality. The missing inequality requires genuine witnesses going back, here the 11 aligned paths. Conversely the paired disjoint edges and triangle show why preserving an incidence relation without controlling multiplicity can give the wrong price on the [attendance side](campaign64_rightsets_joint.md).

## Two outgoing services made private

[Graph and tests](sixtyfour/rightsets_exit.py) · [Conflicts, retained masks and pressure](../artifacts/campaign64/rightsets_exit.json) · [Single-release controls](campaign63_rightsets.md)

Retain the 14,027 commissioned assignments, 4,129 states and 17,679 outgoing requests. For each of the three commissions privatize the outgoing requests of **two** distinct physical ranks from 3407, 3621, 3753 and 3565. This includes every combination with 3407 and either previously improving rank. Their reports and incoming names remain compulsory. Neither private table consumes a bit of the palette in this experiment. Keep the 14,035 reference on its original graph. These six pairs are a selection rather than a sweep over all 3,240 pairs of offered ranks.

First delete both outgoing tables, before any equality closure. Re-evaluate each old singleton and larger conflict. Cover the surviving prohibitions by as few omissions as possible. Whenever the complementary list still forces incompatible names, shrink the list to a conflicting sublist and repeat. Upon success, every list avoiding the retained conflicts has at least this many omissions, and closure checks on the whole minimum face give all unrestricted optima. The archive distinguishes two kinds of novelty. A new list was absent from both contributing one-release faces and the original face. An independent one contains none of those optima as a sublist.

Pressure at 128 names must be retested after both releases, even for an old list. For each optimum and earlier control use the full commissioned names and all retained prescriptions. Close under equal-name successors, then test each candidate boundary state against every used color. If none can be assigned, the state must receive a fresh name. The actual unused name is immaterial by symmetry. A 129th distinct name proves failure. At saturation, a state with only one legal existing color is forced. Apply its full closure before the next test. An empty choice set now proves failure. A stopped test under the cap supplies only a lower bound unless a complete assignment is given. The certificate fields retain the initial and final counts, any forced choices and every forced fresh rank.

### Result on the commissioned graph

Each cell lists minimum omissions then the number of unrestricted optima in this face. Counts treat a list at different private tables as different experiments.

| Released ranks | bdel=ek | behl=ek | No extra alias |
|---|---:|---:|---:|
|3407,3621|61 / 1|59 / 6|57 / 28|
|3407,3753|61 / 4|59 / 8|57 / 33|
|3407,3565|62 / 29|60 / 11|58 / 43|
|3621,3753|61 / 7|58 / 2|56 / 5|
|3621,3565|61 / 3|59 / 5|57 / 7|
|3753,3565|61 / 13|59 / 5|57 / 8|

There are **218 optima, 123 new and 21 independent**. The second and third commissions can now improve by two at 3621,3753. The first can improve by one even at 3407,3621, where neither single release had such a gain. All independent optima are ties at 3407,3565, thirteen on the first commission and eight on the third. Thus a new conflict face without an old optimum inside it did appear. This is precisely where a lower bound inherited only by containment would fail.

**All 218 force the 129th name.** The forecast of a seven-bit success at the unrestricted price fails even on the independent examples. Releasing both ranks does change some pressure tests below the optimum. For the first earlier small list at 3407 the lower bound is now 124 with 3621 and 125 with either other additional release. The second small list stops at 124 in all three cases. These six cases remain unresolved for completion. On the third commission with 3407 and 3621 the smaller control reaches 128 and fails by forced assignments at saturation. With 3753 or 3565 instead it needs a 129th name. These latter obstructions are conclusive for that list.

The converse [appointment](campaign64_rightsets_marks.md) test replaces a whole sibling continuation before fixing its final table. It saves the prescribed price on all twenty trials. Here changing continuations can save one or two omissions while still failing on the size of the physical alphabet. The natural next measurement is the least further omission restoring a complete 128-name policy, with priority on the six stopped controls.
