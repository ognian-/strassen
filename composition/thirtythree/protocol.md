# Campaign XXXIII · Reproduction and model boundaries

[Report](../campaign33.md) · [Proofs](../campaign33_proofs.md) · [Joint study](../campaign33_larch3.md) · [Prior protocol](../thirtytwo/protocol.md) · [Plan](../campaign33_plan.md)

## Replay

Run from the root with assertions enabled. The measured system used Linux, Python 3.14 and g++ with C++20 and OpenMP. [The runner](../campaign33.py) discovers 54 panels and writes the result on standard output. The two archived pilots have their own entry points. [The tests](../../test_composition33.py) use the saved evidence without a sibling checkout. They include an independent exact-rational calculation of the two-letter bound, direct checks of physical trees, propagation of each fault position, Huffman repricing, complete replay of the successful static packet policies and regeneration of selected panels.

~~~sh
python -B -m composition.campaign33 links > /tmp/xxxiii-links.json
cmp /tmp/xxxiii-links.json artifacts/campaign33/links.json
python -B -m unittest -q test_composition33 test_composition32 test_geometry_pilot test_frontier test_rival_pilot
python -B -m composition.frontier
~~~

To reconstruct a complete archive in a fresh directory, keep the previous campaigns available. Use a fresh process for each job to isolate module imports and release caches. Some searches take minutes per panel. The transport subset transform alone can use several GiB. Keep large jobs sequential on memory-constrained machines. Local run times, tracing costs and temporary binaries are outside the evidence files.

~~~sh
set -e
out=$(mktemp -d)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for p in $(python -B - <<'PY'
from composition.campaign33 import PANELS
first = ['nine','lower','forced','replay','sixth','net','exceptional',
         'compiler','steering','residual','suppliers','windows','policies',
         'jones','signatures','closure','stems','trace','winners']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    python -B -m composition.campaign33 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
    cmp "$out/$p.json" "artifacts/campaign33/$p.json"
done
python -B -m composition.geometry_pilot > "$out/geometry_pilot.json"
python -B -m composition.rival_pilot > "$out/rival_pilot.json"
~~~

The comparisons above use the same interpreter, inputs, ordering and numerical libraries. A different tied representative or last floating-point digit may change the bytes. The local [reader](common.py) defaults to XXXII. Only explicit `inputs` arguments read the current run. When reconstructing a single panel the default current directory is the committed XXXIII archive.

### External inputs

The five readers `closure`, `stems`, `trace`, `display` and `temporal` use the [XXXII input pin](../thirtytwo/larch.py). Set `OGI_PHYLO` to a separate checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a`. Set `PHYLO_RESULTS` to the existing results root, with `larch3-r21.e5SIe8JE`, `larch3-A13-B13.Qmik1IPg/run/all`, `larch3-A14-B14.nva7PCJK/replay` and `larch3-A15-B15.PsYgo0iE`. The usual `LARCH_DATA` is under `~/matsen/larch/data`. This campaign read a separate pinned clone and the existing result directories. External inputs are not bundled. For standalone reconstruction retain the committed copies of these five panels in the input directory and skip those five commands. The directed tests in [winners](winners.py) need only the archives.

## Reading the evidence

### Decision and observation rules

* [Disclosure](disclosure.py) prices both unknown visits, retains optimal first banks and stores every single chart continuation. The law experiment checks the unique available service at each time. The arrival experiment unions conflicts over all named insertions before coloring. Return-code rows give alphabet, word count, common-depth flag, then maximum cost, search count, summed cost and the physical words. Stopping rules are checked on all received prefixes with at most one substitution.
* [Routes](routes.py) admit a predicate of the true placement, with its price, in addition to the spelling instrument. Forbidden common-goal branches have an infinite sentinel. The exchange experiment preserves the designated reading and the two-edge bill at each replacement. Its finite closure is smaller than the set of all routes of a given total price.
* [Packing](packing.py) fixes the private minimax trees and public cache menu. The bit is reliable, sent only after the private first tree stops. The flag means that every possibility has spent its error. The goal predicate is a bit of the lowest common goal of that leaf. An arbitrary partition search considers at most 64 choices up to complement plus named choices per branch. The Boolean field records exhaustion of that short list of all partitions when applicable. In the explicit audit, clean rows have a remaining substitution and spent rows have none. All 300 public transcripts per task are repriced with elapsed cost carried through the second reader.
* [Count probes](witness.py) use all nonzero second masks and all third masks including stopping. The [compiled search](counts.cpp) compares final alphabet first and then second-mask weight plus maximum third-mask weight. The first probe is already paid. A result row gives first probe, reply, old second minimax, new alphabet, then the price, second mask and ordered pairs of agreeing-row mask and third mask. The two-site [recovery](recovery.py) experiment uses two fixed outward probes, a return alphabet of size two or four and one optional final observation. It charges actual symbols in both fault models.
* [Optics](optics.py) charges one actual regime change when required. For erasure, the replay enumerates every possible erased and substituted position including absence. Every unequal substitution has the same effect on the repetition rule. In [jets](jets.py) a distinction surviving ordered inputs cannot be learned from an orientation of those inputs.

### Finite table construction

* [RDIC](rdic.py) passes a candidate coloring to the existing solver before accepting a complete assignment. Reject only a three-block solution with all three pair-only incidence masks. Rebuild all predecessor packets and test all three targeted keys together. [Union](union.py) retains all internal cover and transition constraints, removes exterior constraints successively and retries each retained constraint individually. For a one-test certificate the empty test set is explicitly feasible in the relaxation. Reopening an exterior node restores its legal constraints.
* [Packet placement](fold.py) tries two tie orders with and without a spare. Accept only an actual transition table on all starts and suffixes. The shared-arm calculation starts from pairs having the same literal group and removes pairs with a successor outside the relation. Stabilization gives the largest relation for those groups. It does not optimize the initial private groupings.
* [Digits](digits.py) compares disjoint pairs to two banks whose common arm may read their union. [Lifts](dictionary.py) require a shared position and at least one new position. Prices use integer numerators at the stored denominator. A simultaneous branch pays for one bank covering both classes, and a missing second demand adds the single specified worst-case surcharge.
* [Fragments](versions.py) generate minimal cuts through four, combine active nonsingleton cuts and fill remaining capacity by singleton savings. Cache replacement and fragment choice have separate costs. [Marks](marks.py) replays the baseline trees, then prices acquisition of two cold coefficients at one fee plus its rounded-up half. The extra local constant is allowed in a splitting read. Every reset and retained coefficient is checked.
* [Rotations](rotations.py) enumerate all six checkpoint pairs per four-slot period. Use the original compulsory-value calendar, retaining complete gaps up to capacity. Allow one extra load by omitting one saved gap or reloading a retained requested entry. Begin at the earlier checkpoint with spare tags empty and clear unrequested tags there on return. Keep spare values. Between checkpoints, inheriting a tag requires all kept ancestors. Reprice conversions parent first. Discarding an extra load when at most one conversion remains cannot lose a strict improvement at either load fee. [Boxes](returns.py) consider two paid interventions with a shared or separate deadline and keep the original peak ceiling when optimizing the bill.
* [Transport](transport.py) indexes a plane by the rows accepting its three nonzero forms and the union of input positions. The [subset transform](library.cpp) finds maximal classes on every support below the proved stopping size. The archive gives cost pairs, sorted mass histograms and triples of assigned row mask and two physical forms. Each inverse assignment is rechecked. The other eight frontiers come from XXXII.

### Arithmetic and geometric controls

* [Matrix schedules](compiler.py) first map labels through signed inputs. Releasing a barrier changes readiness only. Check actual dependencies and replay signed coefficients. [Operation links](links.py) identify missing corners by prefix, direction masks, load, reachability and a prefix/suffix witness on each adjacent face. The small synthetic example and the two signed Walsh cuts are enumerated in full. [Steering](steering.py) perturbs actual legal schedules, preserves arithmetic and prices reloads at both capacities. [Stock](stock.py) tests two adjacent interchanges near a failed consumption. Exterior returns record the seal charge and full height trace.
* The [residual calculation](residual.cpp) regenerates labels from the represented residual after one or two terms. [Suppliers](suppliers.py) records whether each attempt was in the prior library, bound type and rejecting leg. The [shuffle](nine.py) preserves earlier stratum prefixes. Follow it with the lower, forced and replay passes before the [sixth exchange](sixth.py). Tests on an address exclude only the named completion class. Every actual candidate shortening must be checked as a tensor.
* [Signed banks](net.py) use both split-product differences before the three modular quintic rank tests. [Exceptional pivots](exceptional.py) search other coordinate pairs and test each surviving real ray. [Clocks](clocks.py) compare rational enclosures over the triangle. [Variations](variations.py) require both residual ranks after every double deletion on a passing bank. A coordinate seen at most twice is an immediate failure.
* [Insertions](jones.py) continue the earlier six edits through a common budget of 176. [Signatures](signatures.py) store edit, list, size, number of distinct keys and all nonsingleton groups. The key contains prices, interval limits and comparison rules. [Knot readers](knots.py) require clean injectivity of the first batch and two remaining adaptive readings at most. [Loops](loops.py) compare the odd determinant sets over cyclic rotations for each legal suffix, including the empty one.
* [Smooth routes](smooth.py) check every priced suffix against the endpoint recursion. [Pascal](pascal.py) uses 1,024 Simpson subintervals for each edge integral and an independent one-dimensional area integral. The backup error uses rational comparison on every triple. [Angles](angles.py) shuffles common labels, fixes the highest tip under permutation, and compares deletion queries with literal deletions. The shared-label exposures are denominators for frequencies.
* [Execution](policies.py) fits its pilot choice before the 24 fresh histories. Compare precharged observations, restart prices and never buying another pilot. [Windows](windows.py) supplies the separate short discovery problem. Training and validation use alternating historical windows per degree. At each of the three checkpoints, require weak improvement on both fixed controls and a strict improvement somewhere, with no deterioration in worst wait or area. Raw held-window comparisons are available even after abstention. [EML](eml.py) keeps previous output versions live until the second bank is written.

### Measurement charges

The [tree search](search.py) uses a bit for each interval of length at least two in a fixed leaf order. Lookup costs one mask difference and a population count. At size six, constructing 132 masks sets 792 bits in a 2,772-bit dense layout. Across graphs, edge calibration costs 596 comparisons and shared target evaluation costs 52,272 mask comparisons for both queue orders together. At size seven the corresponding counts are 429 masks, 3,003 set bits, 12,012 dense bits, 2,415 comparisons and 12,870 evaluations. The sample fixes goal IDs divisible by 47 and starts divisible by 19 before measuring expansions. Every edge satisfies the consistency inequality. Compare all optimal predecessors as well as distance.

In one timed run across both queue orders, size-six loop search took 5.232 s, combined search 4.690 s plus 0.001 s installation and 0.019 s evaluation. Size seven took 0.235 s and 0.203 s plus 0.0045 s and 0.0050 s. These exclude common preprocessing, reference checks and the separate deployment calculation. Actual memory for interpreter objects exceeds packed mask size. The primary placement search enumerates the initial allocation and every valid single-site replacement with two depots. The exclusion of a specified loss is conditional on receiving that information.

[Contacts](contact.py) compare inclusion ranks and four-point gaps at the first two edges matched by early presence and endpoint degree within each 16-root cohort and modulus. Use two clocks, 8 and 17, and moduli 32, 27, 64 and 81. After removing the named edge, recompute all shortest paths, with a common auxiliary hub at distance two. Separately, first synchronous meeting time along the actual ordinary map, capped at 18, is ultrametric. Adding one length-one shortcut to that tree gives a second four-point test. The gap is the largest opposite-pair sum minus the next largest. The difference between the held odd observations and the ordinary path is essential.

For each suffix-length residue modulo three, normalize on the other two residues and use the five nearest rows. Report the sum of absolute errors multiplied by five. Direct features give 11,049. Earlier expanded features give 11,477. Degree, deletion rank and graph gaps give 11,065, 11,170 and 11,606 cumulatively. Including the tree shortcut gives 11,604. Shuffling the graph and full measurements gives 11,734 and 11,738. These are exploratory predictions on the same held cohorts. [Temporal actions](temporal.py) uses the common graph statistic on the pinned founders. The [joint study](../campaign33_larch3.md) records the costs and limitations.

The [delay](delay.py) and [rival](rival.py) panels have different populations, clocks and claims. The former stores full integer roots and weighted inequalities. The latter computes both signs at height eleven with ordinary horizon 134, records both hit bits and replays marked exponents by exact inverse division. See [the proofs](../campaign33_proofs.md) for what persists outside these experiments.
