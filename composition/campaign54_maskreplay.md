# Campaign LIV · When can a cheaper prefix take over?

[Compression question](campaign54_compression.md#which-connections-are-already-testable-in-both-directions) · [Calculation](fiftyfour/maskreplay.py) · [Archive](../artifacts/campaign54/maskreplay.json) · [Independent checks](../test_composition54_maskreplay.py)

The [six-bit argument for moving centres](campaign54_frames.md#a-sharp-pruning-threshold) transfers as a test of **which continuations can be replayed and how much their price can change**. The resulting bounds depend on what the customer may prescribe. On one live RDIC component the sharp cutoff for retaining one optimal deployment is one overlap unit if only the addresses are specified. It rises to eight if the last patches can be specified by name. At a compiler cut even unlimited credit may fail to buy a legal replay.

## The comparison

Let two prefixes $x,y$ serve the same public request so far. Let $x$ cost $g\geq0$ less than $y$. For each legal future execution $s$ from $y$, require the identical choices to be available from $x$, meeting the same requests, observable obligations and terminal conditions. Include stopping where permitted. Write $c_x(s)$ for the additional charge.

If
$$
 B(x,y)=\sup_s \big(c_x(s)-c_y(s)\big)\leq g,
$$
then removing $y$ preserves a best price and a witness. Strict inequality excludes every optimal path through $y$. This follows by adding the two prefix charges. A failed replay invalidates this particular certificate. A different execution serving the same request could still work.

On a finite deterministic graph of concrete actions with additive costs, follow both states under each action and charge the difference on the paired edge. Check for a refused action or terminal mismatch on an accepting continuation first. Among reachable pairs that can finish, a positive cycle then makes the bound infinite. Otherwise deleting a repeated segment cannot decrease the difference, so a best simple path suffices. For the frame code the first nonliteral and the next different centre each contribute at most three bits, then the two states agree. Yet at $(0,15,15)$ two minimum paths still need opposite choices after $(2,13)$ and $(2,3)$. A bound on excess price alone cannot merge equal-cost states.

## RDIC with address requests

Use the [three-credit deployment](campaign54_patchclosure.md) on sources 10854, 11319 and 11754 with no marks, leaving all other sources untouched. The full bill starts at 35 four-channel overlaps, eight in this component. On requesting a fresh address install exactly one swap of a proper connected component on two colours there. Every patched address must still see its original ordered list when the entire graph is recomputed. The unpatched addresses follow the old optimiser. The width is unchanged. Charge the signed **difference** in overlap bills at each step. This telescopes to the final bill less 35. Search work, intermediate peaks and maintenance are unpriced.

The public mask lists the requested addresses. A search keeps multiple partial assignments and returns the winner after seeing the whole request. No irrevocable early installation is required. The comparisons below concern consecutive cuts of this search. Individual histories used to test equivalence have their past choices fixed.

Each of the 12 rows of `axes` in the archive is one address, numbered from zero. The entries are local patch IDs. The 167 choices give 52 distinct outgoing packet choices across addresses. Keep a least-price representative and record both total and cheapest multiplicities. Replacing another choice in the same class changes only its direct charge. A prescribed suffix containing a dearer member thus adds a common offset. Only cheapest members can win at a freely chosen position.

The [diagram calculation](fiftyfour/_patchdiagram.py) checks over the full product that legality is determined by forbidden pairs and the bill has degree at most three on legal sets. Thus every subset of an installation works, in every order. The archive gives forbidden bits and the nonzero coefficients indexed by sets of IDs. Summing over subsets recovers the bill change. There are 72,270 representative assignments on 412 masks, representing 272,866,590 concrete assignments including the empty one. Counting all minimum deployments separately for each mask gives 13,383 concrete winners in total.

### Replaying choices

At the same mask, inclusion of the allowed single additions suffices for inclusion of the whole legal language. Internal conflicts in a proposed suffix are independent of the prefix. A mask alone fails this test. After choice 31 the addition 59 works and the bill goes from 42 to 43. After 32 it fails.

For a common suffix, the difference of the two additional bills has degree at most **two** in future choices. Every term internal to the suffix cancels, leaving mixed terms of total degree at most three with at least one past variable. Hence equal singleton and pair responses on equal domains certify equality for every concrete continuation. Here even singleton responses suffice. A bottom-up comparison of each labelled successor, incremental charge and successor class confirms this for every same-mask pair. The mask with its permissions gives 466 classes. Adding the full incremental concrete price language gives 5,739.

Across all cuts group prefixes by their mask and a common nonempty concrete suffix. Take the spread of additional prices within each group. The maximum is **44**, attained even with identical legal languages. For suffix $(2,6,36)$ the bills are

| Past choices | Start | After 2 | After 6 | After 36 | Increment |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8, 19 | 90 | 94 | 98 | 117 | 27 |
| 11, 16 | 44 | 50 | 55 | 115 | 71 |

The dearer history starts 46 behind and ends two behind. A deficit greater than 44 consequently excludes a minimum if the cheaper prefix can replay everything. This bound on price change need not be the best pruning threshold.

### Sharp thresholds for actual winners

Let $F(A)$ be the minimum bill on mask $A$. At every cut with free choices so far, keep all prefixes at most $k$ above $F(A)$. The following smallest inclusive cutoffs work for every order.

| Request | Preserve one optimum | Preserve all optima |
| --- | ---: | ---: |
| All addresses free to choose a patch | 1 | 4 |
| Free prefix then a prescribed list of patches | 8 | 8 |

For free requests examine each final mask $M$ and all its winners $w$. Form a table with rows $w$ and columns $A\subseteq M$, entry
$$
 d(w,A)=\operatorname{bill}(w|_A)-F(A).
$$
The largest entry over all tables is four, attained at $(15,60)$ on the way to adding $(0,3,8)$. The largest **minimum row maximum** is one. Thus one winner per final mask survives every order. This also proves inductively that the true floor at each intervening mask remains available. For necessity the largest **maximum column minimum** is one too. At $M=504$, $A=288$ every winner is behind. Of 6,170 nontrivial cuts, 123 force this loss.

For prescribed endings enumerate all 233,319 pairs of a nonempty prefix mask and a nonempty feasible suffix of representatives on disjoint addresses. Minimize the joint bill over the prefix choices. Among winners the largest prefix deficit is eight. In 85 cases every winner is eight behind. This protects earlier cuts too, since freezing each remaining free choice of an optimal path gives an instance with a prescribed suffix and the same optimum. Pruning applies during the free prefix including the cut before the specified list.

One such cut has mask 296. The path $(12,29,59)$ costs 44, the floor. The path $(15,33,59)$ costs 52. With prescribed $(6,11,23)$ the former pays 53, 60, 60 and the latter 54, 53, 53. The optimum is 53. A cutoff of six would remove **every** winner even though these two paths both complete legally.

### A merger that loses the right choice

Now hide the patch names from the customer. At a fixed prefix answer each request for a further set of addresses by its best final bill or refusal. Group by current mask, current bill and answers through a specified number of additional addresses.

| Horizon | 1 | 2 | 3 | Full |
| --- | ---: | ---: | ---: | ---: |
| Classes on representatives | 7,869 | 8,014 | 8,018 | 8,018 |

At mask 268 histories $(8,15,61)$ and $(7,15,59)$ both cost 43. All single-address answers agree. Requesting addresses 1 and 5 gives best bills 47 and 48. Requesting 0 and 5 instead gives 52 and 51. Either fixed choice can lose. At mask 260 histories $(10,59)$ and $(9,61)$ cost 41 and agree even through two requests. Adding addresses 0, 1 and 3 first separates them at 48 and 49. These examples compare installed prefixes, with no requirement that they were cheapest from scratch.

This gives a reverse test for frame compression. Preserve the concrete action labels and first compare legal domains and incremental prices. Then repeat after minimizing over hidden actions for each public request. Here that minimization changes the necessary observation horizon from one to three. In the [square frame](campaign54_frames.md#what-the-checkpoint-must-say) both horizons are two. For prescribed centre labels, equal predictions imply equal one-step charges. Two consecutive predicted labels at zero correction cost six bits, and any different directed edge fails to achieve six on that pair. For requested bytes the same witness survives minimization because only those exact predictions can cost six. The uniqueness of the cheapest record protects this particular test.

## Two controls on the hypotheses

**Single-use gates.** Take [program 1874](../artifacts/campaign45/third.json) and its [viable cuts](fortysix/compiler.py) with at most 17 live values. Charge $(p-14)_++(p-15)_+$ on arrival with $p$ values live. Group 17,053 masks by remaining length, current price and the complete menu of viable next gate labels and arrival charges. The 16,865 groups hide 188 pairs, all first separated at depth two. The archived 32-gate prefixes both accept gate 19 at charge five. Gate 20 then fails on the first and costs five on the second. Every completion must name exactly the remaining gates, so distinct remaining masks never admit unrestricted same-choice replay.

**Repeated insertions.** Take the 128 [fold masks](campaign54_folds.md) after mandatory insertions 2 and 256. At the start and after each common bit insertion allow a fresh choice of one of the [25 price cells](../artifacts/campaign24/dispatch.json). Charge one exception if two hidden masks require separate answers because their acceptable sets are disjoint, zero otherwise. This is a new per-query charge. It measures the extra permissions compared with keeping separate states and gives no state-count theorem.

Of 8,128 distinct pairs, 5,908, 2,094, 121 and 5 first require an exception after zero, one, two and three insertions respectively. After separation repeat bit 2 and the same cell. The masks stay fixed, giving arbitrarily many exceptions. If each insertion must be fresh in **both** masks, the maximum instead is six. At each pair add its worst current charge to the largest child total, allowing stopping. The union grows strictly so this recursion is exact. Starting at 258 and 262, insert 128, 64, 32, 16, 8 and 1. Cells 8, 8, 8, 18, 12 and 6 respectively witness all six charges. Their numerical agreement with the frame bound depends on this alphabet and tariff.

## Checks

Run `python -B -m composition.campaign54 maskreplay` and `python -B -m unittest test_composition54_maskreplay`. The driver re-evaluates all 6,487 legal representative installations through size three on the original component and checks the tabulated paths on the full 261-source instance. The tests rebuild the population from the saved cubic, compare the [independent cardinality total](../artifacts/campaign54/patchclosure.json), compute the free thresholds over all masks and replay the prescribed, gate and fold witnesses. The numerical cutoffs concern this component, objective and disclosure order. They do not address patch reselection on changed lists or a committed online schedule.
