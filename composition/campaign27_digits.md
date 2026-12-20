# Campaign XXVII · What must a controller remember?

[Scope](campaign27_plan.md) · [Registered tests](twentyseven/protocol_digits.md) · [Previous evidence](campaign26_digits.md) · [Independent checks](../test_composition27_digits.py)

The sharpest change is on menu eight. A deterministic insertion controller needs exactly **2,032 states**, closing the old 1,800–2,204 interval. The lower bound charges several successors of one common ancestor at once. The upper bound lets a state handle an extra source only on part of its mask class. These two forms of sharing also give useful tests for the budget left after a physical measurement.

All minima in this report refer to the finite data, available actions, observation deadlines and costs specified below. Numbering starts at zero.

| ID | Result | Reproducible evidence |
|---|---|---|
| `union` | Menu eight costs 2,032 and menu two costs 17,216. The sum of the 24 separate minima lies in 135,124–153,115. | [Controller certificates](../artifacts/campaign27/union.json) |
| `rdic` | The pooled optimum policies can omit a reset flag. To support every viable fee-65 prefix, 235 of 43,218 public observations need a second state in the sorted-role convention. | [Suffixes](../artifacts/campaign27/rdic.json) |
| `faces` | An extra insertion costs at most 14 revised low bits per isolated triple. Consistency over all triples raises that bound to 16. | [Lift choices](../artifacts/campaign27/faces.json) |
| `incidence` | Two stored pivots and one comparison suffice on all 3,434 conflicting cubes. Six cubes have an additional cheap pivot that raises the later bill. | [Route menus](../artifacts/campaign27/incidence.json) |
| `digits` | After a second loss, one fixed panel of 17 pivot indices suffices with the marking hidden. There are exactly two minimum panels. | [Corrections](../artifacts/campaign27/digits.json) |
| `harmonics` | Degree one resolves each repair observable on all 2,791 seven-position backgrounds. A single clear changes every six-position controller. | [Moment and clear tables](../artifacts/campaign27/harmonics.json) |
| `exchange` | The first delayed pair separates after 40 or 50 directed rotations on optimal return trips. Requiring each return to retrace its outward path raises both minima to 140. | [Shortest words](../artifacts/campaign27/exchange.json) |
| `paths` | A single mixed-clade itinerary can decide at four repetitions. Its fee is 88. The best existing reading costs one. | [Probe and route prices](../artifacts/campaign27/paths.json) |

## A sharp insertion controller

### Common continuations and two possible owners

Use the [XXV labelled model](campaign25_digits.md) and [XXVI reset incompatibility](campaign26_digits.md). There are $2^{14}$ occupied masks and twelve sources. On each of two depths, choose the insertion of slot 12 or 13 with smaller absolute signed error. Either answer works on ties. In the alias case both choices tie. The positive commands insert a slot by union, or reset the source to any one of the twelve labels while preserving the mask. Readings are simultaneous. The lower bound permits remembered history and hence more than one state at the same mask and source.

Write $H(m,n)$ if some common insertion suffix followed by a common source reset forces opposite readings. Then **no** state carrying mask $m$ can carry mask $n$. Source-dependent clashes arise from a common insertion suffix without a reset. These two tests exhaust forced conflicts because only the final source reset matters. Enumerate suffixes by changed bits outside $m\cap n$. The [scanner](twentyseven/union.cpp) reconstructs the literal choices from the charts, computes $H$ by bitwise propagation, and checks all required additional conflicts by suffix enumeration. A candidate state carrying a set of histories is incompatible with a second such state as soon as one cross pair clashes.

The earlier certificate groups one or two old masks into blocks. Distinct blocks clash under $H$. A block costs at least its stored weight by colouring the graph of its labelled histories. The new scan independently rules out one fewer colour in every block. For a test mask $x$, take all blocks with any possible owner of a state at $x$. Inspect those with at most two such blocks. Three tests matter.

1. Can the old blocks and $x$ together use just the sum of those weights?
2. Can one state carry both sources $i,j$ at $x$, given just that budget? Add a vertex with both sets of conflicts.
3. For each old ancestor $m\subseteq x$, put the forbidden source pairs back as edges at $m$. If the old block cannot be coloured at its weight, either it exceeds its weight or the proposed destination budget fails.

The second test is a relaxation. It need only include the required joint state and the old blocks. A joint state at the ancestor reaches a joint state under the same insertions. Colouring obstructions thus hold even with multiple possible histories per source. The colouring search branches on an uncoloured vertex with the largest number of used neighbour colours and tries every available colour modulo permutations of unused ones. A vertex with neighbourhood contained in another's may reuse its colour.

The packed charges use disjoint lists of old blocks, including the ancestor, and pairwise $H$-incompatible test masks. If the blocks have no surplus, at least one state outside all old blocks serves that test mask. Such states cannot pay for two packed charges. There were no direct static improvements. The conditional test gives 174 disjoint charges each on menus 7 and 11, up from eight each, and eight on menu 8. The scan used 707,753,208 suffix evaluations across all menus, at most 67,957,938 on any one. The stronger argument below replaces the eight charges on menu 8.

### A lower bound of 2,032 on menu eight

Write the low twelve bits as $p+16q+256r$. Work twice, first adding 4096 and then 8192. Use sources $X=0,Y=2,Z=9$. For each of the 56 cells $0\le p<8,\ 0\le r<7$, consider the eleven values

$$q\in\{0,1,2,3,4,5,6,8,9,12,13\}.$$

Add a residual cell with $p=0,r=7$ and $q\in(0,1,4,8,5,9,12,13)$. Across the resulting 114 cells, all **771,912** cross-cell mask pairs clash under $H$. These counts and the following source clashes are checked in [the cell verifier](twentyseven/union_extra.hpp).

Write $q.XZ$ for a state carrying both sources at the indicated mask. If it exists at zero it must exist at four by the insertion of the corresponding bit. Thus the existence patterns at zero and four are only $(0,0),(0,1),(1,1)$. In each pattern take $q.X,q.Y$ at $q=2,3,6$, giving six states. For each $q=0,4$ take three further states $q.X,q.Y,(q+1).Y$, and add three more as follows.

| Condition | Three additional states |
|---|---|
| No $q.XZ$ state | $q.Z,\ (q+1).X,\ (q+8).Z$ |
| A $q.XZ$ state exists | $(q+1).XZ,\ (q+8).XZ,\ (q+9).XZ$ |

In the second row, all three are forced images of that same joint state. Among these 18 witnesses every pair clashes except the $q.X,q.Z$ pair in a no-joint case, where the assumed absence of a joint state itself forces distinct states. This proves 18 per regular cell. Testing one destination alone had missed this charge.

For the residual cell, project arbitrary states onto the 16 histories given by those eight $q$ and the two sources $X,Z$. Ignore empty projections and remove duplicates. Pair conflicts leave **156** possible nonempty subsets. Require all singletons covered and each selected subset's image under inserting 1, 4 or 8 into $q$, or resetting to $X$ or $Z$, contained in a selected subset. Any full controller induces such a cover. This accounts for nondisjoint states and deterministic transitions.

[The residual search](twentyseven/union.py) branches on an uncovered requirement with fewest candidates, trying each possible first covering set. It adds that set's image requirements and removes every requirement covered by any already selected set. Disjoint candidate lists require separate future selections. At cap seven all 1,124 recursive visits fail to produce a cover. Eight suffice even on that projection. The full bound is therefore $2(56\cdot18+8)=2,032$.

### A matching deterministic construction

Begin with the XXV mask congruence $t$ and old source classes at each representative. Each retained class has an anchor source $k$. A state $(r,k)$ on insertion $b$ goes to $(t(r\cup b),\operatorname{rep}_{t(r\cup b)}(k))$. A reset to $i$ goes to $(r,\operatorname{rep}_r(i))$. The initial assignment of history $(m,i)$ is $(t(m),\operatorname{rep}_{t(m)}(i))$. Close the sets of histories served by these states under the prescribed transitions. This lets a surviving class receive displaced sources on only some member masks. At each depth the forced answers for every state must be consistent. It suffices to check these unions, every transition and the old mask congruence. An unconstrained bit may be set either way.

Search ordered source pairs, with four preferences for ties and a choice to reverse preferences on the other side. Compute compatibility with a destination class backwards under insertion. Try coalescing complete compatible fibres, greatest gains first, and replay the entire closure after a proposed combination. The archive stores triples $(r,k,k')$ in `overlay.moves` changing anchor $k$ to $k'$ on representative $r$. On menu eight all 336 changes send 9 to 0. Propagation gives 4,032 additional incidences of a labelled history in a state. Starting with 2,368 states leaves precisely **2,032**. Both the compiled search and the Python verifier check this construction. For menu two retain the old 160 merges and 32 partial sinks. All earlier bounds and controllers remain available.

| Menus | Lower | Upper |
|---|---:|---:|
| 0 | 9,153 | 11,263 |
| 1, 5 | 6,796 | 7,920 |
| 2 | 17,216 | 17,216 |
| 3, 4 | 9,153 | 11,278 |
| 6 | 5,015 | 5,696 |
| 7, 11 | 6,574 | 7,226 |
| 8 | 2,032 | 2,032 |
| 9, 10 | 5,014 | 5,696 |
| 12, 15, 16 | 3,527 | 3,955 |
| 13, 17 | 4,598 | 4,954 |
| 14 | 3,904 | 4,588 |
| 18, 22 | 1,872 | 2,224 |
| 19, 21 | 2,415 | 2,613 |
| 20 | 11,964 | 13,780 |
| 23 | 2,415 | 2,853 |

The old sum interval was 134,560–153,643. The new one is **135,124–153,115**. The other 22 minima remain open. No sharing between different menus is assumed.


## A shared restoration policy

### What is observed

[The solver](twentyseven/rdic.py) reconstructs all admissible masks from the two [pair-price tables](../artifacts/campaign25/rdic.json). Keep 47 physical addresses and all 16,215 initial triples of losses. The hidden fourth loss has 44 possibilities. A first action restores one of the triple. After disclosure of the fourth address, a further restoration can be optimized separately under each table in the first task, or must be the same in both tables under shared recourse. The regret thresholds are zero and 63 relative to each table's own optimum. Check every mask and all 96 exchangeable repairs from [XXVI](../artifacts/campaign26/rdic.json). Their 258 exchanges have the unchanged profile. All 132 changed size-40 supports can add physical address $(2,15)$, and 113 unchanged supports already suffice. Without a reset the unchanged first task has eleven infeasible nonconstant roots at zero regret and ten at 63. With one reset the maximum feasible fee remains **65** in every profile and task. No observation can resolve an empty admissible menu.

The public observation is $K=(S,A_0,A_1,A_2)$. Here $S$ is the set of surviving physical possibilities for the fourth loss and $A_j\subseteq S$ gives those allowing restoration of entry $j$ in the sorted triple. The caller retains the triple to translate an answer to a physical action. Every set in the machine uses global address indices, including sets that happen to leave the same three answer symbols. An action is terminal if some $A_j=S$. Only nonterminal observations require a continuing controller. We count the smallest number of copies of these public observations, retaining the observations in the interface. An unrestricted machine allowed to forget public observations has a different minimization problem.

On $S$ ask whether the fourth loss belongs to a proper nonempty $X=S\cap M$ or $S\setminus M$. The eleven predicates are the six base equalities and five row-index bits. Charge $c(X)=1+|X|+3\#\{\text{bases in }X\}$. A yes consumes one reset if testing continues. A no consumes none. Terminal answers can follow any test. For $r$ resets, terminal suffixes cost zero and nonterminal negative budgets are impossible. Otherwise

$$
f_r(K)=\min_X\Big(c(X)+\max\{f_{r-1}(K|_X),f_r(K|_{S\setminus X})\}\Big).
$$

All sets shrink at a split. The recurrence follows by conditioning on the next answer. It rechecks the zero- and one-reset optima on every nonconstant feasible root.

### Two deadlines

First extend only prefixes that can participate in a fee-optimal policy for their own root. Next allow **every** prefix of any valid policy within fee 65. In both tests include a candidate transition only if both its outcomes can be completed in budget. Initial budget bits are placed at the root's optimum or at 65. At each split shift the bitset down by the charge, keep budgets at least the maximum child optimum, then propagate them. The 131,332 attained triples of public observation, remaining resets and fee in the pooled fee-65 test include distinct continuations that no single optimal tree uses together.

At $K$ with both reset counts, let $b_r$ be the smallest attained remaining fee for count $r$. Merge the two reset counts **exactly when** $f_0(K)\le b_1$. Necessity follows because a single suffix must work without a reset and afford the tightest one-reset arrival. For sufficiency, a merged node uses a zero-reset optimum, directing a continuing child to its zero-reset state even if the actual caller has a spare reset. All continuing children on this policy have an attained zero-reset history. They can follow the same zero-reset optima recursively. A separate one-reset state follows its own optimal first test. Every child inherits an attained budget, so a later permitted merge stays within that budget. This is a simultaneous construction by decreasing $|S|$. It proves optimality of the additional state count for this interface.

| Profile and task | Regret | Empty-menu roots | Nonconstant roots | Optimal observations | Fee-65 observations | Both counts | Forced splits |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unchanged first or shared | 0 | 0 | 261 | 530 | 34,852 | 12,986 | 183 |
| Unchanged first or shared | 63 | 0 | 255 | 536 | 34,787 | 12,940 | 182 |
| Changed first | 0 | 22 | 246 | 432 | 33,240 | 12,997 | 181 |
| Changed first | 63 | 2 | 255 | 555 | 34,636 | 12,878 | 181 |
| Changed shared | 0 | 180 | 185 | 297 | 23,300 | 9,166 | 85 |
| Changed shared | 63 | 59 | 246 | 525 | 33,287 | 12,616 | 149 |
| Pooled by public observation | Both | — | 343 | 734 | 43,218 | 16,180 | 235 |

In the pooled test the old chosen trees visit 594 distinct nonterminal observations. The entire optimal-prefix test uses 734 with **no** hidden reset bit required. Under fee 65 the 235 forced splits give **43,453** states instead of the 59,398 obtained by always retaining the count. Although 376 shared observations have different suffix optima, 141 have enough slack to share. Insisting on zero-reset feasibility even where that budget was never attained would exclude 583 observations entirely and overcharge another 5,853.

For a concrete obstruction take initial triple indices 4,001 and 4,000. The former tests mask 93826468566085 and receives yes, spending 41. The latter tests 46911019690666 and 65536, receiving two no answers and spending 40 and 5. They reach the same $K$ with remaining fees 24 and 20. The cheapest suffix costs 24 without a reset and 15 with one. Thus separate states are forced. Over the whole pooled set, the deficits $f_0-b_1$ range from 1 through 11 among the positive cases. The archive gives each descriptor, both minimum budgets, optimum costs and first question masks. This witness also explains why a rule based only on equal observations misses a resource conflict.


### Physical restoration labels

As a stricter control, name the restored addresses themselves instead of their positions. The grouped observation is now $S$ and the sorted nonempty pairs $(a,A_a)$ with actual address $a$. The number of optimal observations rises to 847, again with zero splits. Under fee 65 there are **52,724** distinct physical observations, 18,935 with both counts and **240** forced splits, giving **52,964** states. Even within the single triple $(4,8,16)$ the example persists. The preceding yes history is unchanged. For the other history ask 131072 and 46911019592362, receiving two no answers and spending 5 and 40. The resulting physical action masks agree. The tests reconstruct both histories directly from the first price table.

The all-prefix result is a suffix handoff guarantee. At handoff the prefix indicates which copy to start when two are necessary. The subsequent tests belong to the controller. An external operator forcing every possible future probe while the controller updates its memory would add transition constraints. This is a separate question.

## Consistent lifts on triples of faces

[The face computation](twentyseven/faces.py) re-creates the signed matrix after removal of slot 14, the original 25 coefficients modulo four, all 166 odd replacement types and the missing even singleton. The latter fails the first lift. Re-solving all singleton and pair equations gives the saved menus. Replaying the XXVI joint constraints recovers the distinction between 17 individually and 18 in the simultaneous prescription. Add every third distinct odd type to each exceptional pair $(13,161),(19,27),(31,104),(108,161)$. One triple occurs twice, leaving **655** triples.

For columns in increasing type order, let $t$ be the old coefficients with zero on new columns and $B$ the enlarged matrix. First minimize $|x|$ in $B(t+4x)=0\bmod8$. Among those minima minimize $|y|$ in $B(t+4x+8y)=0\bmod16$. Enumerating all eight assignments on new columns reduces each step to the same binary linear system on old columns. Enumerate its entire kernel to keep all sparsest solutions. On every triple check the original integer rows for all 1,781 low solutions and 1,381 two-layer solutions.

Every vertex of a route gets a single optimal answer shared across all occurrences of its chart. At an insertion, remove the newly issued coordinate of the later mask and count all changed older bits by XOR, including prior additions. At 16 charge the sum across both layers. The cumulative cost is the sum of both steps. For each of six routes per triple make a table of prices on the singleton, pair and triple choices. At a candidate cap, propagate supports of the admissible rows until stable. If the first choices within remaining domains fail a table, branch over all values of a nonconstant variable in it. Empty tables refute a cap. A surviving assignment is checked against every route. Search attainable prices in order by bisection. The archive orders assignments by sorted tuple of type indices.

| Price | 8 free | 8 fixed | 16 free | 16 fixed |
|---|---:|---:|---:|---:|
| Maximum single step | 16 | 18 | 30 | 30 |
| Maximum cumulative route | 26 | 34 | 56 | 58 |
| Final step only | 16 | 16 | 30 | 30 |

Fixed means keeping the precise XXVI simultaneous singleton and pair choices, restricting them to their low layer for the 8 test. Each row optimizes separately. In the free case the first two rows remain attainable when every old pair must still have an optimal endpoint within its prior revision bound, 17 or 30 respectively. For cumulative optimization this includes the first edge of every current route. Untouched pairs can be eliminated by asking if either endpoint assignment to their incident singletons admits a legal pair choice.

**A two-triple obstruction.** If the last step alone is charged, each triple in isolation costs at most 14 at 8. At pair $(108,161)$ the optimal masks in order are 67303441, 83968346, 83968810 and 83971114. The two triples obtained by adding 59 and 80 have unique low masks 42534026 and 38449153. Even after optimizing both other incident pairs for each triple we get

| Added type | Choice 0 | Choice 1 | Choice 2 | Choice 3 |
|---|---:|---:|---:|---:|
| 59 | 16 | 10 | 10 | 8 |
| 80 | 6 | 16 | 16 | 16 |

Every shared choice thus costs at least 16. The displayed global construction meets it. In particular a measurement of which extension comes next can save two revisions.

Finally use the five XXVI bounds $(18,8,30,21,15)$ on low changed bits, low newly set bits, total changed bits, distinct changed columns and total newly set bits. Optimize common nonnegative excess over those limits, doubling them for cumulative costs. Free choices give zero excess, including on untouched pairs. The fixed prefix gives exactly one extra unit on a single edge type. For $(13,28)\to(13,28,161)$ the old two-layer assignment $(42770453,101450122)$ must go to $(151079978,134426625)$, giving $(17,8,30,22,13)$. It is the distinct-column constraint that fails. The cumulative excess stays zero. In `records` each triple has free and fixed entries in the order of the three table rows.

## Conditional alternatives on seven signed charts

[The incidence run](twentyseven/incidence.py) repeated the [XXVI signed reconstruction](twentysix/incidence.py) from XXV inputs, including 59,773 and 612 literal checks of the last kernel generator with both signs. The records agree at all seven corners and on all six paths in each of 7,302 incidence and 156 digit cubes. A path can keep a final support $m$ exactly when each prefix chart admits an allowed support contained in $m$. Recompute the full path menus by minimizing the unions over the three charts in that path. The simultaneous bill minimizes over all seven.

For each cube enumerate one cheapest mask per order, at most 36 combinations. Minimize the number of distinct alternatives, then total stored pivots if alternatives are stored separately, then size of their union. Independently minimizing either storage cost gives the same price throughout. An arbitrary binary order question needs $\lceil\log_2 k\rceil$ questions for $k$ alternatives because each leaf has one answer and an optimal assignment can be encoded directly. With pair-order questions, stop at a common mask or minimize one plus the worse child depth over the three comparisons. Test every fixed comparison subset separately.

All 3,434 targeted cases have an affordable endpoint along every order and no common such endpoint. Each needs **two alternative one-pivot masks** and **one comparison**. Comparing the first two named deletions suffices on 3,428 cubes. Comparing the first and third suffices on the other six. Learning only the first, middle or last deletion never suffices on these cubes. The single comparison can be decided on seeing the first member of the compared pair, a useful distinction from waiting for the whole order. These are final policy prices under the stated order information. A menu already issued on an earlier prefix may need revision.

On the six exceptions one extra locally cheapest choice is a poor commitment. Record 610, at 1,282,529 with stack $(8,10,43,57)$ and deletion labels $(0,2,4)$, has three final singleton masks 8192, 32768, 65536. The last two together cover all charts. Issuing 8192 on its affordable order leaves two further pivots to buy. The archive records for each path-minimizing mask its minimum additions at each chart and the joint addition count. Across all targeted cubes 6,868 distinct within-cube alternatives need one further pivot and six need two.

The other cubes provide controls against generalizing the one-comparison rule. Across the incidence set 716 three-alternative and 70 four-alternative instances require three fixed comparisons but only two adaptive ones. In the digit set 16 two-alternative instances require two comparisons even adaptively. In the record format the first two entries are the all-affordable and common flags. Next are $(k,\text{stored},\text{union})$, the number of optimum assignments, the independent storage minima, unrestricted depth, adaptive depth, fixed depth, a three-bit mask of individually sufficient positions, the first comparison mask and the addition table. Order bits index the lexicographic permutations of $(1,2,4)$.


## Labelled pivots after two losses

Keep the mandatory observation bases and the XXVI pivot ordering in the original frame for each stack. Start at marking 10 or 60, delete 20, and try every further physical address. Compare markings by the same transposition of 14 and 70, leaving all other labels unchanged. The address and class are public. The occupied subset of the six optional arms is hidden. In the alias case the last arm maps to the preceding physical one before evaluation.

[The signed projection](twentyseven/digits.cpp) treats the three parity layers in increasing depth, with decreasing leading bit within each elimination. Rebase by subtracting the new root's coordinate. At layer $t=1,2$ starting from zero, enumerate all coefficients modulo $2^t$ on the one or two signed generators of the simultaneous kernel. Reduce successively against stored pivots, dividing the even remainder by two at each step. A missing leading pivot of legal depth precludes that candidate. Record the union of charged pivot indices and the projected remaining class modulo the bare flag. For a rank deficit one any nonzero class works. At deficit two distinct nonzero binary classes span. Take all unions across layers, discard proper supersets and keep **all** minimum-cardinality masks. Costs refer to this fixed old-pivot elimination model. A pivot number denotes the index in the stack's saved ordered basis. Equal indices on different stacks need not be the same signed row.

All 4,595 distinct physical subsets were computed at 84 charts including the baseline, on both markings. [The Python recheck](twentyseven/digits.py) compares every baseline mask, all 197,540 old marked arrivals and 394 independently solved literal cases, retaining the 87 maximum families per marking and maximum effective-loss count 17. Along the $83\cdot170\cdot64=903,040$ matched positions the marks agree on arrival, projected prediction and signed union error. Their **cheapest support menus differ at 63,998** positions, up from 181 among the 10,880 baseline positions. This counts indexed positions and includes genuine ties.

### What the measurements determine

Compute signed union error by applying the alternating subset sum to the gap between separate and true intersections. Read its present sign and the degree-zero and degree-one Walsh data of that sign over the six optional future insertions. Equivalently read the total future sum and the six totals after one specified insertion, counting all $2^6$ future subsets each time. The latter are twice the corresponding forced conditional sums. Extra readings ask membership of a labelled pivot in the **first** minimum support, with ties ordered by integer mask. Selecting one common cheapest support may require fewer bits than identifying the first. Reporting every tie can be impossible from these readings.

| Available histories | Fixed first-support panel | Number of minima | Local maximum | Local zero-bit cases | All ties impossible |
|---|---:|---:|---:|---:|---:|
| 10 | 14 | 1 | 8 | 8,165 | 428 |
| 60 | 15 | 2 | 8 | 8,187 | 319 |
| Both | 17 | 2 | 9 | 4,661 | 527 |
| Both, alias only | 13 | 1 | 7 | 10,938 | 0 |
| Both, alias status also hidden | 17 | 2 | 9 | 4,637 | 527 |

Local rows choose questions separately for each of the 14,110 public class and address pairs. Fixed panels use the same ordinal indices throughout, keeping the public information in the decision rule. An absent index answers no. For the two nominal markings together the compulsory indices are $4,7,8,9,10,12,13,18,22,23,24,25,26,27,28,29$, plus either 2 or 3. This gives a direct lower bound from 16 singleton differences and one disjoint two-element difference. Every additional requirement meets each winning panel. Minimizing for a common cheapest action gives the same fixed-panel minima in all five tests. It saves locally in 14 cases with both nominal marks hidden, also 14 when the alias status is hidden.

To see why these tests are exact, group by free readings. For identification take each nonzero XOR between first masks within a group. For a common action, find subfamilies with empty intersection of entire answer menus. A distinguishing reading must hit the union of XORs against any one reference member of that subfamily. These requirements suffice because an unsolved remaining group would contain such a subfamily. The search uses disjoint pairs and enumerates larger candidates, retaining only steps that strictly shrink the common intersection. A minimal obstruction of size at least three has no singleton menu and no disjoint pair. None was needed on these data. After deleting redundant supersets, branch on the least selected bit of one remaining requirement and forbid its earlier bits. This partitions the feasible panels exactly. The archive stores size, count, intersection, union and one example among all smallest panels. Each zlib stream indexes the first and common requirement families, the number of unresolvable full-menu buckets and the larger obstruction count. The first 170 rows in each are baseline controls.

For example, after further loss 0, class 1, marking 10, the empty and full arm masks have zero free readings. The first answer is 4609292 in both. The full mask also accepts 1078347020. No number of first-answer membership questions distinguishes them. At loss 15, class 39, full occupancy, both markings accept 990196872. One also accepts the smaller 990193412. This is how committing to the least mask can cost information.

## What positive moments and one clear reveal

### Reconstructing the seven-position experiment

[Rebuild the signed cells](twentyseven/harmonics.py) on all 2,791 [seven-position backgrounds](../artifacts/campaign26/wires.json). Each nonempty ideal includes the empty face. For excess $D-2C$ the empty contribution is negative and each singleton positive. Every higher face has negative contribution. The full star has positive margin strictly smaller than every singleton. Thus every violation of price two contains all seven singletons. Identifying the last arm with the preceding one leaves an omitted singleton and no violation. The checks on $D-C$ at the empty face together with the prior cell price controls and the upper bound obtained by adding all positive contributions to $D-3C$ retain the price-three catalogue. Enumerate extensions of each star by increasing face index, requiring all parents and discarding a negative total. A zero total would fail the check. Family and cardinality checks reproduce **625,659 violations** in **1,120 distinct labelled families**.

Use all 127 positive commands $T_j$ adjoining a principal ideal. At a violation record the least number of newly inserted physical cells to reach safety in one command, the least minimizing face index and the full set of minimizing indices. Safe states have zero cost and empty repair. For price use the violation indicator. Keep every subideal of a violation and one absorbing safe state. An omitted face outside the union of violating ideals sends every state to that absorbing state. Consequently all terms involving its insertion vanish in each unnormalized sum. The largest live table including the absorber has 78,438 rows. The [implementation](twentyseven/harmonics.cpp) uses unsigned 128-bit masks and two limbs of that width for sums.

For signal $f$ let $B_f(x)=\sum_J f(T_Jx)$ over subsets of the command alphabet. Compute it by successive frozen updates $B\gets B+B\circ T_j$. The sum with $J$ forced is $2^{-|J|}B_f(T_Jx)$ by idempotence. Inclusion and exclusion convert these to Walsh moments through the same degree. Starting with classes of $B_f$, refine by adjoining the labelled successor classes once per degree. Independently start at the literal output and refine until stable. The latter classes are exactly future equivalence by induction on suffix length. For each degree combine the moment classes with the current output. All these observables are constant on full future classes, so equality of class counts suffices.

| Seven-position signal | Literal depth 4 | 5 | 6 | 7 | Least conditional degree |
|---|---:|---:|---:|---:|---:|
| Price | 52 | 893 | 862 | 984 | 1 |
| Repair cost | 53 | 892 | 862 | 984 | 1 |
| Least face | 80 | 899 | 831 | 981 | 1 |
| Full tie mask | 185 | 795 | 830 | 981 | 1 |

The degree statement is for measurements **of each signal itself**. Price alone is weaker. With present price and degree zero, 70 backgrounds contain ambiguity about repair cost, 233 have a violation fibre with no common cheapest action and 1,709 have differing tie sets. With degree-one price, which gives all future price classes here, these numbers become **0, 0, 466**. Even the least-index rule remains ambiguous on 435 backgrounds. To check the last figure, the least-face signal distinguishes zero from nonzero and so refines price. If it were constant on each stable price class, every successor output would be too. Equality of stable class counts is therefore the exact criterion. On the first archived seven-arm example, an additional face 11 becomes an equally cheap choice without changing any future price.

### Clearing a six-position face

Recheck all 2,020 six-position backgrounds and all 538 labelled families against XXVI. The 49 short arrivals are retained separately in `six.short`. Write $C_jx=x\setminus\uparrow j$ for a single clear of a nonempty face and its supersets. Attempting to clear an absent face is legal. The command can occur before, within or after positive insertions. For a positive stable class map $q$, the exact observation needed before an unspecified future clear is

$$
\big(q(x),q(C_1x),\ldots,q(C_{63}x)\big).
$$

Necessity follows by choosing no clear or choosing a specific clear first and then distinguishing with a positive suffix. For sufficiency, $C_j(x\cup y)=C_jx\cup C_jy$ and the remaining part of any added ideal can be inserted positively. Thus all words with at most one clear are covered. If $j$ is fixed in advance only the first entry and the $j$ entry are necessary. The same positive moments can be measured on each constituent. A lone original positive moment vector loses information.

Enumerate every predecessor of a live cleared ideal by adjoining the missing face when all parents are present, then extending freely among its strict supersets subject to all parent constraints. Include the already live ideals. Everything else stays dead after every clear. The largest predecessor list has 180,340 distinct ideals. The largest price machine with advance notice of the address has 7,782 states. The maximum without that notice is **51,087**, also attained among the 49 short arrivals. Every background strictly enlarges its machine on each of the four signals. On the first family the positive price machine has 65 states. With advance notice the counts are 65 on 42 addresses, 81 on 15 and 96 on six. The joint price machine has 461.

A different control hides **which** clear just happened. Even given that the resulting price is three, there are 18,530 indexed histories across the 2,020 backgrounds with no common cheapest action among the resulting violations. Family 83 at mask 4295033119 gives an example. Clearing an absent face leaves cost one and menu $\{40,48\}$. Clearing face 3 gives mask 4295033111, cost four and 19 minimizing choices, neither 40 nor 48 among them.

To transfer a strict split back to physical digits, compare the star with one doubleton added to the full ideal. Both are permanently safe under positive insertion in the first family. Clearing the doubleton returns only the smaller history to the star. On both actual digit markings evaluate all 15 choices of doubleton across all 170 classes. Charge each requested face's saved pivot mask separately and count precisely its depth-three arrivals. For class zero with doubleton 3 the full history has a single depth-three arrival. Its disappearing full-face support has 16 indices at marking 10 and 15 at marking 60. After the clear both bills and depth-three counts are zero on both histories. The wire price distinguishes the two cleared histories. The digit arrival counts no longer do. The signed pivot rows, mask orders and fees are retained in `cross`.


## Directed rotations as a restriction on signed words

[The joint calculation](twentyseven/exchange.py) takes the two roots 0 and 428 of the 429-tree graph, all six placements and repetitions 2, 4 and 5. Retain every path reaching a minimizing endpoint at minimum directed travel cost. On a directed edge $u\to v$ the charge is one plus the number of switched mixed clades plus the price of the two new tables. The difference between the two directed fees equals the change in total table price. Summing along a path proves that reversing the complete set of cheapest outward paths gives exactly all cheapest returns to the root. The stored predecessors and path multiplicities agree with XXVI.

Give $((A\,B)\,C)\to(A\,(B\,C))$ positive sign and its reverse negative sign. Channel number is one plus parity of switched mixed clades. A control uses one plus parity of the rotated interval's left endpoint. Apply the signed letters via the [XXVI nine-character transition](twentysix/exchange.py), tracking both transport orders on the same initial label. Compare both the nine ranks and their sums. Replayed all 694 archived pairs of shortest free and physical witnesses, including free length two versus physical three, and reran the old delayed labelled-return search yielding 28 versus 30.

There are 74 tight outward trips and 230 returns paired with an outward trip, counting each placement, root and repetition separately and retaining stationary cases. Requiring exact retracing leaves 74 round trips. For the gap pair, 60 outward trips differ in aggregate on the mixed channel. Among the 230 round trips, 220 differ somewhere in the labelled ranks and 192 differ in aggregate. The first aggregate difference costs three rotations outward, six for a round trip. A labelled difference returns already at two. Retracing retains 60 aggregate differences. The interval control gives 44, 88 and 44 aggregate differences respectively. **None** of the four delayed pairs separates on any single trip in this test, even on an individual label.

### Concatenating legal returns

As a follow-up, hold the placement, repetition, channel and root fixed. Concatenate complete tight round trips, allowing an independent cheapest return each time. The comparison variant requires retracing each outward route. Discard stationary loops with no effect. Use shortest-path search weighted by number of rotations on the full nine labelled blocks. Every arc ends back at the root, so any future sequence legal after a prefix remains legal after a shorter prefix reaching that same state. At a tie, add counts for distinct signed words and separately multiply by numbers of physical realizations. Each alphabet of nonempty loops is checked to be prefix-free. The first successful layer is completed before stopping. If the reachable states exhaust, no such concatenation succeeds. The minimum refers to rotation count. It does not minimize a separately weighted table-reload objective.

For the four delayed pairs **only** placement index 1 at five repetitions on the mixed channel succeeds. Each round trip here has ten rotations, eight possible outward routes and 64 outward and return pairings. Their signed words collapse to four loop letters. With retracing there are two.

| Pair and condition | Root 0 labelled / aggregate | Root 428 labelled / aggregate | Shortest signed aggregate words at each root | Physical realizations at each root |
|---|---:|---:|---:|---:|
| First delayed, independent returns | 40 / 40 | 50 / 50 | 2 and 8 | 373,248 and 11,943,936 |
| First delayed, retrace | 140 / 140 | 140 / 140 | 2,940 and 2,940 | 105,345,515,520 each |
| Each other delayed, independent | 20 / 20 | 20 / 20 | 2 and 4 | 96 and 192 |
| Each other delayed, retrace | 70 / 80 | 70 / 70 | 16 and 14 | 331,776 and 145,152 |

For the first delayed pair from root 0 use the two loop words $u=(-2,-2,-2,-1,-1,1,1,2,2,2)$ and $v=(-2,-2,-2,-1,-1,1,2,1,2,2)$. The return $vuuv$ gives 50 versus 51. The 70-to-80 difference for the other three pairs at root 0 is an explicit cancellation under summation. Reflection preserves the physical directed fees once placements are reflected, and negates the mixed-channel signs. It need not preserve the resulting comparison on fixed transport signatures.

In the archive, `trips` indexes the two channel choices, the exact tree itineraries with an outward, independent or retraced flag, the signed-word index and the directed fee. The two references at the end select the applicable loop alphabets. In `loops` each shortest record gives length, number of terminal states, signed word count, physical count, one sequence of loop indices and the 18 final ranks. Re-running the positive-length recurrence on the stored loop alphabet recovers every minimizing sequence.

## The new readings as paid probes

[The route panel](twentyseven/paths.py) chooses a fixed itinerary before learning the placement. It can be a nonempty tight outward trip or complete round trip for **any** of the six placements at that repetition. Re-evaluate the exact same itinerary under all six assignments. A single observation is the sum or one chosen labelled rank for one transport order and one of the five tested pairs. Charge one for the answer plus the actual directed traversal. Only that answer is observed. Compare a new probe, a new probe with one old probe, no observation, the 14 walks, 256 boundary probes and all 3,584 walk and boundary pairs. The reflected control permutes the observation labels separately from the travel and contraction data. An old walk's fee follows its permuted reading. Check the geometric reflection independently on all edges and goals.

Three objectives have different meanings.

1. For a deadline decision, every reading fibre must admit one common minimizing tree for the original travel and contraction objective. Minimize worst probe fee.
2. Price the whole trip. After the fixed probe prefix require one common continuation route per reading fibre. Compare requiring an original minimizing tree with allowing a robust choice of terminal tree. The continuation starts where the probe left off.
3. Repeat the two full prices after subtracting the omniscient optimum separately at each placement. This minimizes worst regret.

For the continuation, carry vectors of six directed charges. A componentwise cheaper vector at the same vertex can follow every suffix of a dominated route. Process vectors by increasing sum and retain all nondominated costs. Every kept vector is replayed on an actual common path and every one-edge extension checked for coverage. Across the ten possible continuation starts this gives 7,266 nondominated vectors. Equal cost vectors can use one representative for decisions. The outward and return itineraries themselves retain every route tie. For each fibre minimize its worst adjusted total and take the maximum across fibres. The finite minima count all candidate probes, including different labels giving equivalent partitions.

There are respectively 2, 14 and 84 nonempty itineraries per root. Every nonempty return costs at least 56, 56 and 128 respectively on every placement. An old identifying pair costs at most ten and allows a placement-optimal suffix from the root. Consequently no concatenation with an additional completed return can improve the overall optima. The standalone new-probe columns below refer to the registered one-trip menu.

| Repetitions | Root | Best old deadline fee | Mixed alone | Mixed plus one old | Best full cost with deadline | Best full cost without deadline | Least worst regret without deadline |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0 | 10 | — | — | 230 | 220 | 2 |
| 2 | 428 | 6 | — | — | 226 | 220 | 2 |
| 4 | Both | 1 | 88 | 40 | 424 | 423 | 1 |
| 5 | Both | 10 | — | 89 | 507 | 497 | 8 |

A dash means no valid decision in that probe family. Every old test retains 320 identifying pairs. At four repetitions the root-0 itinerary $(0,1,6,11)$ and first transport aggregate for the gap pair yield fibres with bitmasks 30 and 33. Choose trees 70 and 11 respectively. Fees by placement are $(55,88,86,86,88,83)$. The interval channel alone never suffices. With one old observation it can decide only at four. At five the mixed-plus-old menu has 57,216 identifying choices from root 0 and 77,184 from 428. The original probes remain cheaper. The reflected test interchanges the two old deadlines at two repetitions. The reflected standalone mixed probe at four achieves full deadline cost 513 against 530 with fixed labels. In `minima` and `witness` the order is deadline fee, full cost with and without deadline, then regret with and without deadline.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Joint images can force surplus states.** On menu eight, simultaneous descendants of $q.XZ$ close a gap that the one-destination and even the two-owner test alone leave open. In restoration, 240 physical observations already require separate states at handoff. For XXVIII, permit an outside operator to continue forcing any fee-viable test after the handoff. Propagate each forced separation backwards through common no answers. Compare that lower bound with a machine retaining a reset flag at every backward-reachable split and allow overlapping state covers in the gap. In reverse, take the RDIC distinction between attained and merely possible budgets to menus 7 and 11. Map all ancestor-to-owner transitions around the 174 charges and try to close the remaining 652-state interval on each by jointly conditioning several images. Recheck all 24 bounds, both exact menus, both regret thresholds and the physical repair and exclusion counts.
2. **A locally cheap pivot can be the wrong shared choice.** The two extensions of $(108,161)$ force incompatible answers below 16. The six incidence exceptions have a cheap third singleton that cannot belong to the best two-pivot library. Give the face controller one binary comparison about the remaining type before committing the pair. Test whether a single fixed predicate on third types, and then one chosen per pair, attains the isolated bound 14 on every triple without sacrificing the 16-level control. In reverse, impose the face revision charge on every shared prefix of the 7,302 and 156 signed cubes. Compare knowing an order before the first deletion with learning the decisive comparison only when one member has arrived. Track masks issued, withdrawn and reused, preserving the 3,434 one-comparison cases.
3. **Positive equivalence and recoverable output are separate tests.** On 466 backgrounds full price loses tie information. After two physical digit losses even all first-support bits miss tie information on 527 public menus. Test one additional observation of whether a pivot occurs in **some** or **every** cheapest support. Optimize exact tie recovery, then return a remaining collision to a single face clear on both physical markings, keeping the 17-index certificate. In the reverse direction, send the 18,530 ambiguous post-clear histories through the same union/intersection readings on cheapest faces. Test whether the fee and a minimum set of those bits determine a common action without the undo address. Extend the positive and alias controls to the [185 new eight-position instances](../artifacts/campaign27/wires.json), carrying 7,558 violations, the full seven-position data and all 49 short arrivals.
4. **Returning by a different optimal route changes what can be learned.** Delayed comparison drops from 140 to 40 or 50 by retaining the independent return ties. Yet at four repetitions a successful mixed observation costs 88 against a single old reading. For XXVIII allow bounded additional directed travel above each shortest trip, initially one reload and then the first slack where a delayed discrepancy appears on one return. Optimize actual fee as well as rotation count. In reverse, take itinerary partitions still unresolved by the aggregate, select a single labelled coordinate before traversal, and test whether a second itinerary chosen after that reply improves worst regret at five. Keep the two roots, all six physical and reflected assignments, the 320 identifying pairs and the old free, physical and return controls.

## Reproduction and limits

From the repository root, with the campaign drivers and earlier archives available, run

```sh
for panel in faces harmonics digits rdic incidence union paths exchange
do
  python -B -m composition.campaign27 "$panel" \
    --seconds "artifacts/campaign27/$panel-seconds.json" \
    > "artifacts/campaign27/$panel.json"
done
python -B -m unittest -v test_composition27_digits
python -B -m composition.frontier
```

Every data file was regenerated separately and compared byte for byte. Timings are kept apart and varied with parallel work. The eight independent tests check the two-triple obstruction, conditional order masks and additions, direct suffix fees at a physical collision, both exact union costs and the residual cover, the disjoint lower bounds on pivot questions, tied repair witnesses, repeated signed words and common-route prices. Coverage checks on the overall register are separate from mathematical checks. These are finite calculations and proofs within their stated models. They do not establish minimality among arbitrary encodings of the underlying matrices, unrestricted probing alphabets or all possible controllers that can discard the public observation.
