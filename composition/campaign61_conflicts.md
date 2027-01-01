# LXI · Deleting contradictory client responses

[Predictions](sixtyone/conflicts.md) · [Charts](sixtyone/conflicts.py) · [Exact prices](../artifacts/campaign61/conflicts.json) · [Actual paths](campaign61_conflicts_paths.md) · [Ordering marks](campaign61_conflicts_flags.md) · [Tests](../test_composition61_conflicts.py)

The [Jones charts](campaign60_sections.md) admit a sharp distinction between the largest number of *essential* contradictions and the largest number of *removals*. For eight sites the earlier maxima 21 and 35 for minimal failures coexist with removal prices **612 and 686**. At the opposite end of the scale we can force three deletions with just five union readings. A fourth deletion needs at least seven. The same records which price the [lag and shelf experiments](campaign60_lag.md) also price arbitrary nonnegative fees for discarding clients.

## Keep the whole set of witnesses

For a fixed state $s$ let $R_s$ be the set of clients it refuses. For records $C$ with nonnegative deletion fees $w_i$ the price is
$$
T(C,w)=\min_s\sum_{i\in C\cap R_s}w_i.
$$
After choosing $s$, discard exactly its refusals. Conversely every retained set needs a state whose refusals all lie among the deletions. Equivalently one must hit every minimal incompatible roster.

Two finite experiments on the same clients have equal prices for *all* fees and rosters iff the lists of inclusion-minimal refusals agree, including the empty refusal if it occurs. For necessity use only unit fees. The maximal zero-price rosters are the complements of the minimal refusals. Sufficiency follows by monotonicity. This gives three operational tests.

* A catalogue supporting every optimal decision after learning the roster needs one representative per minimal refusal. The complement forces its own refusal set. Distinct states with the same refusal set are interchangeable here.
* One extra action changes some price exactly when it refuses no superset of an old minimal refusal. A smallest exposed failure is a smallest old incompatible roster disjoint from the new refusal.
* With up to $k$ freely selectable messages about the client and no channel errors, take intersections of up to $k$ refusal sets, then minimize. Each client chooses its own best available message. Requiring a common message on some blocks or charging actual acquisitions changes this rule.

Weights can count physical starts, or multiple independent copies of one request. A bit price with a damaged signal imposes the additional simultaneous constraints from [the five-client experiment](campaign60_lagsections.md).

## Worst roster on the complete charts

Use one state with reset before each question, exactly one answer per **distinct Boolean question** asked. No repeated adversarial copies or simultaneous opposite prescriptions on one question. Every partial roster can be completed without decreasing its price. On the full chart take a uniform state. Each question contributes at most the larger of its two answer frequencies as expected error. The bound is attained by always requesting the rarer answer in each row, breaking ties uniformly in favour of positive answers. Site permutations act transitively on states, so every state then attains exactly the mean.

| State | Test | Questions | Positive states per test | Worst prescription | Deletions |
|---|---|---:|---:|---:|---:|
| Four of eight | $ab$ | 28 | 15 of 70 | 1 | 22 |
| | $acd$ | 56 | 5 | 1 | 52 |
| | $ab\lor acd$ | 840 | 19 | 1 | 612 |
| Three of six | $b$ | 6 | 10 of 20 | 1 | 3 |
| | $cd$ | 15 | 4 | 1 | 12 |
| | $b\lor cd$ | 60 | 13 | 0 | 39 |

All eight-site tests have strict frequency imbalance. Changing even one answer lowers the average upper bound strictly. On six sites the singletons may all be flipped. Any nonconstant choice on them makes the state-dependent costs unequal by exchanging two sites with opposite prescriptions. Thus the maximizing complete rosters are exactly those specified here. The archived replay also checks the prior private witnesses of sizes 35, 21, 10, 8 and 5.

## How few positive unions can force several deletions?

**Eight sites.** For $d=1,2,3,4,5$ the smallest numbers forcing at least $d$ removals are respectively
$$
3,4,5,7,8.
$$
These are sharp even allowing arbitrary polarities for the lower bound. Every pair of distinct tests admits every pair of answers. Positive answers contain their two $ab$ branches in a common four-set, negative answers exclude only 38 states at most in total, and the two positive supports are distinct of the same size.

Take the five positive roles $0136,0247,3416,3527,6714$ in $abcd$ order. No state answers three. The saved 70 refusal masks verify this directly by testing each four-subset. Every subfamily of sizes three through five therefore has the claimed price. A sixth role would break the pattern. With any negative prescription the total agreements across states are at least $6\cdot19+32>140$. For all positives a repeated $ab$ allows three agreements by adjoining any further pair. In the simple graph of these pairs no connected component can have three edges, since some three connected edges would occupy at most four sites. Components of at most two edges allow at most five edges in total. So every six questions admit three simultaneous agreements.

For the other two witnesses use the eight cyclic roles $(i,i+1,i+2,i+3)$ modulo eight. Four agreements require all four selected sites to work. At each run end this forces a single gap followed by at least two selected sites. All gaps would be single and all runs of length at least two, impossible at equal numbers selected and missing. Restrict to any seven for the other price.

**Six sites.** The corresponding first prices already change. Any three positive $b\lor cd$ hold by choosing their $b$ sites. Four suffice to force a deletion, as in $014,124,235,305$. For two deletions one needs **six**. Suppose five suffice. No four could be consistent, so their $b$ sites are all distinct. Each $cd$ must use the sixth site, since otherwise take the three $b$ sites containing its two ends and one further $b$ distinct from this role's own first site. This would meet four. Draw five arrows from each $b$ to its other end. Summing over the ten pairs of first sites, 15 arrows arrive from outside a pair, counting each arrow on three pairs. Select a pair receiving at least two and add the sixth site. This serves four again. For attainment take $i,i+1,i+2$ cyclically modulo six. Besides the selected sites, only a predecessor of a run of length at least two can qualify, giving at most four.

## The lag and shelf tests

Keep [the same timely disclosure, one transposition and one known missing scalar](campaign60_lag.md#the-actual-clients), and the same one-contact limit on the five-address stocks. The script rechecks the lag-distance thresholds on all 34 ambiguous classes among 1,894 starts and recomputes all single-contact choices on the two displayed populations and slot 10 by the residue gcd test. For the other slots it uses the LX refusal ledger. There are 776 physical slots, including those accepted by every stock.

With clients in the orders
$$
(35,47,20,15,41,50),\qquad (44,76,137,201,288,343)
$$
the useful packets $24,26,46$ and stocks $0,1,5$ have identical refusal masks $3,4,56$. Thus the price is the least total fee of the three blocks, one on the whole six at unit fee. The complete catalogue for optimal service on arbitrary subrosters requires all three choices. Each additional packet touching zero still fails every ambiguous pair. A stock is a different intervention.

For the [overlapping six clients](campaign60_lagsections.md#a-chart-and-a-board-with-identical-common-choice-tables), the three singleton refusals and three pair refusals have masks $1,2,4,24,40,48$. The price is the least fee among the first three or the sum of the two smallest fees among the last three, whichever costs less. At unit fees the whole roster again costs one deletion. Keeping *every* optimal decision problem requires six available choices. The two overlapping experiments agree over all weights and arbitrary roster restrictions. The archive retains all optimal actions at each of the 64 rosters, including dominated ones when they tie.

The multiplicities of actual starts on the six lag classes are $44,76,64,16,28,24$. Removing starts therefore costs $\min(120,64,68)=64$ at the useful packets, and the same minimum remains after admitting any one of the unused individual packets. Each unused packet loses all 1,288 ambiguous starts. On all 776 physical slots, stocks $0,1,5$ refuse respectively $7,4,9$. No addition of a single stock can improve four on that complete roster.

On the displayed six slots, six distinct additions rescue all six. They do **not** make the same prediction.

| Additional stock | Failed rosters among 64 | Failed rosters after including slot 10 among 128 |
|---|---:|---:|
| 2, 3, 12, 13 | 0 | 21 |
| 8, 9 | 0 | 0 |
| 4 | 12 | 33 |
| 10 | 12 | 24 |
| 7 | 14 | 28 |
| 11 | 18 | 36 |
| 6, 14, 15 | 21 | 42 |

For the first row the new minimal failures comprise one client from each old refusal block together with slot 10. There are six such quadruples. Stocks 8 and 9 have no corresponding failure on this population. Thus admission of a stock with a particular old optimum is insufficient to predict even feasibility after one further request. The [signed paths](campaign61_conflicts_paths.md) test this distinction on physically realizable decisions.

## Paying for a menu, then losing one state

[Exact construction and finite menu test](sixtyone/conflicts_menu.py) · [Issued and surviving costs](../artifacts/campaign61/conflicts_menu.json)

Use all **840 positive** eight-site union requests. Install $k$ states. Now a client may send a clean name selecting one state. Its choice may depend on the announced loss of any one menu position. Distinct positions may carry repeated states. The bill counts unserved clients. With six installed, a healthy menu can have zero bill and pay 72 after its worst retirement. Surprisingly, an installation deliberately missing **twelve** healthy clients brings the worst retirement to **69**, optimal. Insisting on perfect pristine coverage actually costs three clients under damage.

### Local counts

Represent each site by its subset of active menu positions. Each position occurs four times. For one role $abcd$ with leading site $a$, only states containing $a$ are useful. There are 105 roles starting at this site. With $d_a$ active states at $a$ the possible costs are
$$
 105\quad(d_a=0),\qquad 48\quad(d_a=1),\qquad
 g(t)=9,18,30,48\quad(d_a=2,\ t=1,2,3,4).
$$
Here $t$ is the intersection size of the two states, including $a$. Indeed one state answers 57 such roles. In two states, $15(t-1)$ roles have $b$ common, $6(4-t)$ have $b$ in exactly one with both remaining sites in the other, and $t\binom{t-1}2$ have $b$ in neither. Subtract the union size from 105. In particular with three active states the cost is zero if all seven other sites appear somewhere. Any missing site $b$ otherwise leaves at least six roles unserved, since the three states can supply at most nine of the fifteen possible pairs $cd$.

### Without a loss

At one through six states the respective minima are **612, 384, 246, 108, 36, 0**. Menus are recorded as membership words on the eight sites. A dash means no membership.

| $k$ | Site memberships |
|---:|---|
| 1 | 1,1,1,1,—,—,—,— |
| 2 | 1,1,1,1,2,2,2,2 |
| 3 | 12,12,13,23,1,2,3,3 |
| 4 | 12,12,34,34,13,14,23,24 |
| 5 | 12,34,13,24,145,145,235,235 |
| 6 | 135,135,146,146,236,236,245,245 |

Two actions cover at most 456. For three, let $t_{ij}$ be their pairwise intersection sizes. Then $\sum t_{ij}\ge4$, or at least five if there is any common site of all three. Two states overlap on $0,18,54,117,228$ roles for intersections zero through four by the local count. Without common sites the total overcount is at least $18+18+54=90$. With a common site the two largest overlaps alone sum to at least 108 and already account for any possible triple correction. This proves the claimed price $840-3\cdot228+90$.

For four the balanced degrees $d_a=2$ give $\sum t_{ij}=8$ across six pairs. Thus the price is at least $9\sum t_{ij}^2\ge108$. A site below degree two costs at least 48. A zero degree or two low sites already force at least 108 by the sum of degrees 16 and the displayed local counts. With just one degree one and one degree three, the other six degree-two sites would cost at least 54. At least one of their pairs must recur, either with another of them or within the degree-three site, adding at least nine. For five, $9(3-d_a)$ is always a lower bound. Sum it. Six covering states are explicit.

### One publicly announced loss

For one through six issued states the exact worst retirement bills are
$$
          840,\quad 612,\quad 438,\quad 246,\quad 150,\quad 69.
$$
There is a separate issue at each size. The first two prices are immediate, with the empty menu serving no one. Among three states at least one pair intersects in two or more sites, so losing the third costs at least $384+54$. The three-state row above attains this. Every triple of the four-state row has its optimal price 246. In the five-state row four erasures cost 150, the other 108. A finite check with repetitions independently exhausts all ordered lists up to relabelling the sites, obtaining $1,5,57,1450,61992$ menus at sizes one through five. Sites with identical memberships so far are interchangeable, so enumerate how many from each class to take next. The six-state proof below avoids a larger search.

For a direct proof at five, sum losses at a site over the five dates. At degrees zero through three the respective lower bounds are $525,297,123,45$. A degree-three site when affected sees three pairs of remaining states over its three erasures. The original nine other memberships are spread among seven other sites, contributing at least two extra intersections. Hence the lower bound $27+18$. Use zero at degrees four and five. The affine minorant $123-78(d_a-2)$ totals 672 over the eight sites. Degrees zero, one or five already give strictly over 750 by their excess above this minorant, so assume only degrees two through four.

There are then $4+s$ sites of degree two, $4-2s$ of degree three and $s$ of degree four. If some lost state touches three or more of the low sites, at least three surviving degrees are one, with either another one or at least one two. This costs at least 153. For $s=2$ such a loss is compulsory by averaging. With $s=0$ some loss touches two low sites. With $s=1$ all losses must touch two if none touches more, and take a loss hitting the degree-four site. Either way the remaining degrees are two ones, four twos and two threes.

The last pattern costs at least $96+36+18$. Indeed each two costs nine, with at least nine extra if its pair occurs at another site. If the two triples of positions differ, at most one pair is contained in neither. If they agree there are three such pairs, incident at the omitted position. A repetition among the four pairs charges both sites. Otherwise a pair inside the shared triple sees intersection at least three, costing at least 30 by itself. This proves sharpness.

### Why 69 is sharp after a retirement

First consider any six-state installation. Sum each site's price over the six possible erasures. For $d_a=0,1,2,3$ the respective lower bounds are $630,345,132,45$. The third follows from $2\cdot48+4\cdot9$. The fourth uses the three erasures hitting the site. Its three active states together have nine memberships besides the site, in only seven places. Thus at least two extra intersections contribute, giving $3\cdot9+2\cdot9=45$. Use zero at higher degree.

For unbalanced degrees these estimates already exceed $6\cdot69$ except for one degree two, one degree four and six degree threes. Indeed losing one degree below three increases the subtotal by at least 87 and a compensating higher degree saves at most 45. In this exceptional case the subtotal is 402. If the two states of the degree-two site intersect elsewhere, their extra charge is at least 36. If any triple misses a site its three unaffected erasures cost at least 18 more. Otherwise the two states each meet distinct triples on all six incidences, leaving the degree-four site disjoint from the degree-two site. With this latter site as $b$ the degree-four site loses at least three roles on every date. This again raises the total to 420. A pristine cover in the exceptional case requires the first alternative and hence a total of at least 438.

It remains to consider eight triples. Now $\sum t_{ij}=24$ over fifteen pairs. The erasures meeting each site contribute exactly $\sum_{i<j}t_{ij}g(t_{ij})$, with zero term for disjoint states. This is at least $9\sum t_{ij}^2\ge378$. Complementary site triples add at least 36 on the other dates by the two unserved partners. Thus their worst bill is at least 69.

Without complements the pristine roster is covered. In this case even 71 is impossible.

* If any $t_{ij}\ge3$, the contribution is at least 405. A four, or two threes, raise it beyond 426. This follows by minimizing the remaining squares at equal integers and adding the excess $g(t)-9t$ per shared site. With exactly one three, at most three dates incur the exceptional 30 charge. Those dates must each cost at most 69 and the rest at most 63 under a cap of 71, giving at most 396.
* Otherwise all bills are multiples of nine, so the cap would force equality at 378. There are then six single pairs of positions and nine double pairs. Each position touches exactly two single pairs because its four sites contribute eight pair incidences. The singles form a six-cycle or two triangles. At least two site triples have no single pair since there are only six singles. Two triangles do not admit such a triple. On a six-cycle only the two alternating triples qualify, and they are complementary. In the absence of complements one of them must be repeated, consuming both incidences on its three internal pairs. Each of the other six triples would then need at least two positions outside those three, using all twelve outside incidences. Each consumes one pair within the other alternating triple. Therefore none of those remaining six triples can contain a single pair other than a cycle edge joining the two parts. Consequently each of the three positions in the repeated triple has no single pair opposite it. Their retirement prices are four times 18, violating 71.

For attainment take positions numbered $0$ through 5 cyclically. Use the two alternating triples and the six triples $\{i,i+1,i+3\}$. Each position lies in four triples. The two alternating triples miss one another, causing six unserved clients each. On losing one position, exactly one of these triples is untouched and still costs six. The four affected sites see one surviving pair of intersection one and three of intersection two. Their cost is $9+3\cdot18=63$. Every other site still costs zero.

## What goes back to the physical studies?

On a fixed population, equality of all optimal prizes can require the entire antichain of refusal sets. Under the loss of one installed choice, even perfect initial coverage can force **higher** worst-case loss. This gives a prospective return to the physical calendars. On the exact ABABA prefix menu ask for installation of one spare route before a lost route is disclosed, then allow one more response at first retirement. Compare preserving today's undamaged optimum with freely reoptimizing the issue. The shared signed-label example and the real repeated-appointment instrument provide [controls](campaign61_conflicts_paths.md). Conversely their distinction between adding one stock and adding any stock with its current bill suggests testing two retired states on the balanced Jones menus.

To reproduce from the repository root, use the project environment and the previous archived panels. The [predictions](sixtyone/conflicts.md) record the order of the interventions. None of the deletion or path claims changes the earlier channel error allowances.

```bash
for panel in conflicts conflicts_menu conflicts_paths conflicts_flags conflicts_retire
do
  python -B -m composition.sixtyone."$panel" --out "/tmp/$panel.json"
  cmp "/tmp/$panel.json" "artifacts/campaign61/$panel.json"
done
python -B -m unittest test_composition61_conflicts
```
