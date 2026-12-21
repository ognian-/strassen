# Campaign XXVIII · Paying for the next choice

[Plan](campaign28_plan.md) · [Frozen tests](twentyeight/protocol_digits.md) · [Earlier findings](campaign27_digits.md) · [Independent checks](../test_composition28_digits.py)

A decision can be correct now and leave no affordable answer to the very next request. Two observations have precisely this defect in the restoration controller. In the insertion controller the converse is useful. A state can serve an extra source on only those masks where that source actually arrives. This halves both outstanding 652-state gaps. The same timing issue appears in the price of revising an issued pivot and in the choice of a second trip.

All exact minima below concern the specified finite observations, operations and costs. Ordinal labels start at zero. The experiments use previously archived signed data. Additional diagnostics selected after measurement are identified below.

| ID | Result | Certificates |
|---|---|---|
| `rdic` | Forcing viable questions requires 237 extra states on sorted roles and 242 on physical addresses. | [Transition tables](../artifacts/campaign28/rdic.json) |
| `union` | Menus 7 and 11 both cost between 6,574 and 6,900. The optimum with full rectangles on the fixed mask classes is 6,986. | [Packed claims and assignments](../artifacts/campaign28/union.json) |
| `faces` | One fixed predicate achieves 14 at the low layer. Even full information costs 18 when preserving the five earlier limits. | [Lifts](../artifacts/campaign28/faces.json) |
| `incidence` | On all 3,434 conflicts the cumulative revision cost is one with timely advice and three if the same comparison arrives after the pair is fixed. | [Policies](../artifacts/campaign28/incidence.json) |
| `digits` | Recovering every tie takes 18 readings from scratch, or seven more after either old 17. After a clear, 16 suffice and are necessary. | [Minimum panels](../artifacts/campaign28/digits.json) |
| `harmonics` | One common action after a hidden clear needs 11 combined bits or nine given the repair fee. Every tie takes 35. | [Spectra and tests](../artifacts/campaign28/harmonics.json) |
| `exchange` | The first delayed pair needs at least 246 extra units of directed fee. The other three can separate for 11 extra. | [Physical returns](../artifacts/campaign28/exchange.json) |
| `paths` | At five repetitions a deadline decision costs 89 with an old reading. Even unbounded travel observations in the two channels alone cannot decide. | [Adaptive routes](../artifacts/campaign28/paths.json) |

## Forced probes and remaining fees

Keep the [XXVII inputs](campaign27_digits.md#physical-restoration-labels), including both tolerances, physical predicates, both price tables, first and shared choices and the two label conventions. In the [solver](twentyeight/rdic.py) a public observation is $K=(S,A_0,A_1,A_2)$, where $S$ is the remaining set of possible fourth losses and $A_i$ lists the ones served by restoring the $i$th row of the initial sorted triple. In the physical convention retain the actual restoration labels. The code checks that carrying the triple index adds no distinctions beyond the nonempty labelled entries on these data. Constants stop immediately. Impossible roots are recorded separately and excluded.

A question tests a nontrivial restriction $X$ of a physical base or row-index bit predicate, with complements allowed. Its charge is $c(X)=1+|X|+3\,\#\{\text{bases met by }X\}$. Restrict every component of $K$ to $X$ or to its complement, yielding $u,v$. A yes answer needs a reset **to continue**. A controller may stop if some $A_i=S$ even after its last reset. Consequently, with $r=0,1$, the optimal ordinary cost is
\[
 f_r(K)=\min_X c(X)+\max\{f_{r-1}(u),f_r(v)\},
\]
using zero at a terminal and infinity for an unavailable continuation. The operator may force any test whose displayed cost fits the actual remaining fee. It may also hand the current decision back to the controller. No behavior is required for an illegal request.

Carry the two **sets of attained budgets** through every viable question in decreasing order of $|S|$. This matters when comparing histories. Given one attained zero-reset budget $a$ and one attained one-reset budget $b$ at the same observation, a common ordinary completion fails exactly when $b<f_0(K)$. The zero-reset history already has $a\ge f_0(K)$. Otherwise the same zero-reset plan works for both. A question viable on both sides must terminate on yes. On no, compare the two remaining budgets at $v$.

For a fixed $b$, a forced failure persists under increases of $a$. Compute the least separating $a$ backwards. The direct threshold is $f_0(K)$ if $b<f_0(K)$. A common test with one-reset cost at most $b$ and nonterminal no child contributes the threshold
\[
 \max\big\{c+\max(f_{-1}(u),f_0(v)),\ c+\operatorname{threshold}_v(b-c)\big\}.
\]
Take the least finite candidate attained or exceeded by a zero-reset budget. Keep every $b$ separately. Both child budgets are attained whenever the parent test is available, so this backward recursion suffices for the lower bound. Distinct public observations have separate rows by convention.

For an upper bound split by reset count on every direct failure and whenever a common test can enter a split child. This latter rule could oversplit if the two histories arrive there with the wrong budgets. **Both counts coincide** for every individual task and both pools. The default question uses an optimal zero-reset continuation whenever the row carries any such history. An unsplit row has enough money for that default on both sides. A one-reset-only row uses its one-reset optimum. An externally selected test must also have one successor per answer across its eligible histories. The table builder checks all remaining-budget inclusions and that each default is always available. This proves minimality even allowing history-dependent splits finer than the reset count.

| Public labels | Observations at 65 | Both reset counts | Direct splits | Forced splits | Total states | Probe entries |
|---|---:|---:|---:|---:|---:|---:|
| Sorted roles | 43,218 | 16,180 | 235 | **237** | 43,455 | 276,748 |
| Physical addresses | 52,724 | 18,935 | 240 | **242** | 52,966 | 314,421 |

At each root's own optimum all eight tasks have zero forced splits, also when pooled. The two pools then have 734 and 847 observations.

**Witness.** The two additional physical splits both concern triple 4208. A yes on set 56128296750284 costs 38, leaving 27 with no reset. A no on the complementary set within the root costs 44, leaving 21 with a reset. Both reach the same public problem where $f_0=17,f_1=14$. An operator can demand set 1610612736 at fee six on either history. On no the costs are again 17 and 14, but the remaining fees are 21 and 15. A common zero-reset plan now fails. `added` gives both pairs of prefixes and their separating requests.

In `panels[].all.table.data` decode base64, then zlib. Each line is a numbered state, carrying the four masks, the triple index or $-1$, two bitsets of remaining budgets, a default tested set and triples of tested set, yes successor and no successor. Negative successors encode $-1-\text{answer}$. A terminal answer is a role or a physical row as specified by the panel.

## Overlapping insertion controllers

Rebuild [all 24 old bounds and policies](twentyseven/union.py), including the exact 17,216 and 2,032 machines on menus 2 and 8. The sum of the separately optimized costs now lies in **135,124–152,463**. The decreases come from menus 7 and 11.

### Simultaneous obligations

Use the [XXVII controller and conflict definition](campaign27_digits.md#a-sharp-insertion-controller). A command inserts one of 14 slots, or resets to any of 12 sources. At each of two depths compare the absolute signed errors from inserting slot 12 or 13. Ties accept either choice. The alias makes both equal. The [scanner](twentyeight/union.cpp) reconstructs the votes from [the signed charts](twentyfive/charts.hpp). Masks that can be forced apart by a common insertion suffix and source reset cannot share any state. For other pairs, test source-specific disagreement over all insertion suffixes.

As before, 2,480 mutually exclusive owner blocks cost at least 6,400 states altogether per menu. A block contains one or two old masks. Inspect every destination whose possible owner blocks have at most four old masks altogether. Suppose each such block is tight and there is no extra unowned state at that destination. Color the source histories of those blocks **and all twelve source histories of the destination** with the sum of their budgets. To ask whether an incoming pair must split, append a vertex demanding their joint image, with the union of their conflict neighborhoods. If this fails, tightness forbids the merger at every ancestor. A state representing additional histories only has more restrictions, so this is a valid necessary test with arbitrary controller memory.

Collect **all** such forbidden pairs from all reachable destinations before recoloring each full ancestor block. The [joint check](twentyeight/union.py) finds 328 relevant destinations, 12,588 ancestor images and 1,733 ancestor masks on each menu. There are 394 ancestors with an individually fatal destination. Combining the individually feasible destinations alone yields zero new failures. Each of the 2,952 single-image claims consumes the ancestor owner or a destination owner or a new state at the destination. The 174 packed claims are disjoint in owners and incompatible for unowned states. Conversely, 174 owners meet every one of these resource lists. Thus this particular disjoint packing is exhausted. It leaves the general lower bound at **6,574**.

### Full rectangles and the cost of a forced image

Start from the 2,614 mask classes of the XXV representative map $t$. A full rectangle consists of one entire mask class and a nonempty subset of the sources. Restrict each state to such a rectangle. Every reset must reach a rectangle containing its requested source. Every insertion must reach a rectangle containing the entire previous source subset at the successor class. Check $t(m\cup i)=t(t(m)\cup i)$ at every mask and slot.

At class $r$, join two sources by a forbidden edge if their votes conflict anywhere in the class, even at different masks. Include all edges of all successor classes. Process representatives in descending order, possible because nontrivial transitions increase the representative. These edges are necessary by determinism and the full-rectangle restriction. Take **every maximal independent set** as an available state. Each stays independent at every successor, hence extends to an available set there. This is a closed deterministic construction by choosing the first containing set.

Summing the minimum numbers of independent sets covering each class separately gives 6,938. The maximal-set construction uses 6,986. The only difference occurs at 48 classes with maximal source sets written as integer masks $(260,3327,3835)$. A two-state cover must fit inside 260 and 3835. Each such class has its own distinct immediate predecessor whose maximal sets are the disjoint masks $(256,512,3327)$. At three predecessor states the whole 3327 must travel together. Neither of the two successor masks contains it. Each of the 48 disjoint predecessor-successor pairs therefore costs one extra. This proves **6,986 exactly for full rectangles on this partition**. The archive stores the successor, predecessor and slot for every charge. A follow-up scan of the 128 XXV construction orders found no smaller all-maximal-set implementation.

### Proper subsets

Choose a source group to retire and redirect its incoming arcs to another group of that mask class. Replay the retired histories through the destination's actual insertion transitions, adding each new source only at the physical masks it can reach. A trial fails on any output conflict. A reset can still go to the primary containing state or its redirect. Discarding the retired outgoing arcs cannot create any other obligations. Keep successful trials in the archived order. Verify every carried vote and every insertion image, and check reset coverage at every mask.

On each menu 86 groups can be retired. The remaining 6,900 states carry 912 additional mask-source incidences beyond their own original rectangles and pass all 179,400 transitions. The gap to the unrestricted lower bound is **326**. The proof for full rectangles does not cover these partial assignments.


## One bit before a face choice

Keep the 166 odd types, 655 triples from the four exceptions, 1,134 attached pairs and every unattached pair of the [signed face charts](campaign27_digits.md#consistent-lifts-on-triples-of-faces). On each chart the low mask is already a minimum correction modulo eight. To preserve the high layer require a minimum second mask among the lifts of minimum first masks modulo sixteen. Delete the new column when comparing a later issue with an earlier one. Charge a bit whenever the corresponding previous entry changes.

The [constraint solver](twentyeight/faces.py) has one variable per singleton and per triple, and one pair variable for each possible advice answer. The pair must work from either of its singleton prefixes. Copy it for each possible third type under full disclosure. With one bit, guard each pair-to-triple constraint by its predicate value. Use the same Boolean variable for a given third type across the entire catalogue in the global test. Unused copies can repeat another feasible answer. At an unattached pair, eliminate the pair by requiring a common legal answer for the chosen singleton values. For each binary relation remove unsupported values when active. Eliminate a guard value if its relation has no supporting pair at all. If choosing the first remaining value in every domain fails an active test, branch on every value of one unsettled variable of that test. This exhausts the possibilities. An entire Boolean table can be complemented together with its two answer names. For the sparse test explicitly bound the number of positive entries without that symmetry restriction.

| Conditions on both steps | No advice | One global predicate | One predicate per pair | Third type known |
|---|---:|---:|---:|---:|
| Low layer only, first step at most 17 | 16 | **14** | 14 | 14 |
| High layer retained, both masks together at most 30 changes | 18 | 18 | 18 | 18 |
| All five XXVI bounds | 18 | 18 | 18 | 18 |

The objective here is maximum low revision on the final edge. The global predicate **third type equals 80** works at 14. The pair-specific policy can restrict this bit to $(108,161)$ alone. Zero positive entries fail. At this pair the four possible first masks have final revision lists $(16,10,10,8)$ on adding 59 and $(6,16,16,16)$ on adding 80. The lower bound without advice is visible directly. The search also excludes 13 with full disclosure. Binary decision variables and issued choices are reproducible from the variable order in `instance` and the hex byte strings in `choice` or `sparse`.

At both steps the five limits are 18 low changes, eight new low entries, 30 changes in both layers counted separately, 21 distinct changed columns and 15 new entries across layers. The higher-layer condition produces 21 pair-extension edges where even the cheapest acceptable low change is at least 18. For example, from $(16,108)$ to $(16,108,161)$ both choices cost 18. The earlier distinct-column witness at $(13,28,161)$ with its fixed pair still costs $(17,8,30,22,13)$. It exceeds the fourth limit by one. The new feasible joint assignment reselects prefixes.

## Revising signed prefixes

Use every [signed chart](../artifacts/campaign26/incidence.json) of the 7,302 incidence and 156 digit cubes. First minimize the local number of pivots, keeping all ties. For masks $x,y,z$ issued after one, two and three deletions put $a=|x\mathbin\triangle y|$, $b=|y\mathbin\triangle z|$. Minimize the worst $a+b$, the worst $\max(a,b)$ and the worst $|x|+a+b$ **separately** over the six orders. A pivot withdrawn and later reissued is charged twice.

In the [enumeration](twentyeight/incidence.py) every first mask is unique, even among the larger inclusion-minimal alternatives. Two ordered deletions determine the third. Consequently an order known in advance and a policy sharing each ordered prefix have identical prices. A common unordered pair is an additional constraint. Register every variable required to agree between routes and enumerate the product of its available choices. Independent groups of routes can be optimized separately. The global cap is the maximum of the component minima. To count all optimizers retain every component assignment below or at that **global** cap. Multiply counts, union the mandatory labels of independent components, and retain every possible label and every marginal intersection along each issued route. A label mandatory somewhere can be optional at each particular step.

The following table holds row by row on all 3,434 conflicting cubes.

| Disclosure and shared choices | Sum | Peak | With first issue |
|---|---:|---:|---:|
| Ordered prefix, final choice free | 1 | 1 | 1 |
| Ordered prefix, one final mask fixed for all | 3 | 2 | 3 |
| Common unordered pair, final choice free | 2 | 2 | 3 |
| One answer on each unordered chart | 3 | 2 | 3 |
| XXVII comparison known by pair issue, one unordered policy per answer | 1 | 1 | 1 |
| Same comparison and old route-optimal final masks required | 1 | 1 | 1 |
| Comparison disclosed only after common pair issue, one final per answer | 3 | 2 | 3 |

The comparison asks which of two specified deletions comes first. At least one of the two has appeared by pair issue, so remembering its order is enough. Conditional final choices can save nothing on these cubes once the common pair is already issued. Records 610, 612, 621, 623, 625 and 634 each admit one extra cheap terminal pivot. Committing to that mask on all routes costs $(4,2,5)$ against $(3,2,3)$ for either other terminal. On record 610 the tempting mask is 8192. The other masks are 32768 and 65536. In the late comparison test only these six cubes allow the union of touched labels to vary among optimal assignments for each objective.

Across all 7,302 incidence cubes common unordered choices raise the cumulative minimum in 3,918 cases, by one in two cases and by two in 3,916. On the digit cubes the cumulative and peak optima agree throughout. Including first issue adds six on two of those cubes under unordered sharing. As a sensitivity check, open each chart to its full stored inclusion-minimal menu even when some masks are larger. This lowers the ordered cumulative minimum on 248 incidence and 22 digit cubes. Local sparsity can therefore have a later price.

The archive keys `records` carry a catalogue index and conflict flag. In `policy` the first policy uses locally cheapest corrections and the last uses the full stored menu. Identical menus are stored once. Each metric records the value, number of policies, mandatory and possible touched masks, the intersection of final choices across all orders and a witness with marginal intersections and unions.

## Recovering every digit tie

Use both markings, the common transposition of 14 and 70, the 83 further physical losses and 170 arm classes of [the signed projection](campaign27_digits.md#labelled-pivots-after-two-losses). Reconstruct the signed gap on every stack. The present sign, total future sign and six one-forced future sums are public. A question costs one bit and asks whether an ordinal pivot is in the first, some, or every cheapest support. Save these as three consecutive 44-bit fields. A pivot absent from the stack answers no. For aliasing, identify arm five with arm four. The marking and six-arm occupancy are hidden throughout.

### Exact binary panels

Within each public class and free reading, two different desired menus give a clause equal to the XOR of their recorded fields. A static panel must meet every clause. This is sufficient since equal selected readings then force equal menus. For one common action use every subfamily with empty intersection. Its clause is the union of the XORs against any one reference member. The [common solver](twentyeight/common_digits.py) checks disjoint pairs, then larger pairwise-intersecting obstructions, retaining only steps that strictly shrink the running intersection. Every member of a minimal obstruction must shrink that intersection. An empty clause proves impossibility. For prepaid tests discard clauses already hit. Remove supersets, take compulsory singletons and factor disjoint components. Branch on the first selected bit in one remaining clause, excluding earlier bits in that branch. The branches count each optimal panel once. The certificates give size, multiplicity, intersection, union and a least numerical example.

| Hidden histories | First alone impossible locally | Some alone impossible | Every alone impossible | Some and every, fixed minimum | All three, fixed minimum |
|---|---:|---:|---:|---:|---:|
| Nominal pair | 527 | 61 | 14 | 18 | 18 |
| Alias pair | 0 | 0 | 0 | 13 | 13 |
| Alias status hidden | 527 | 61 | 18 | 18 | 18 |
| Proper stacks, nominal or status hidden | 8 | 0 | 0 | 16 | 16 |

Allowing both some and every resolves every local menu and also admits one global panel. For both nominal markings, also with hidden alias status, there are 2,320 minimum 18-bit panels using some and every and 270,756 using the full menu. One 18-bit solution uses first indices $7,8,13,23,24,25,26,27,28$, some indices $2,7,9,29$ and every indices $4,10,12,18,22$. Each old 17-index panel identifies a single answer. Extending either to all ties costs **seven extra bits** with a unique minimum extension, some at $10,28,29$ and every at $4,8,10,12$. Neither old panel lies inside a new minimum. For one common action the old fixed price remains 17, even with all three readings allowed. The first-only common-action test still saves on 14 local menus relative to identifying the first answer.

### A physical clear

Removing face $c\ne0$ and all supersets from the principal ideal on $m$ leaves $m$ maximal if $c\nsubseteq m$. Otherwise the maximal stacks are $m\setminus\{i\}$ for $i\in c$. Reacquire the free data and the same panel **per surviving maximal stack**. The acquisition price is per stack, with no discount for repeated tests. Each stack is proper. At 16 bits the static optimum follows even if the single cleared arm is known. Every stack missing arm $i$ is attainable by a genuine removal of that arm. Group separately by $i$ and pool the clauses. There are 84,558,168 minimum panels with these public arm labels and 49,483,062 for the stronger task without them. The 16-bit certificate without labels works for every named face, whose menu includes single arms. These equal prices give an exact bound for both problems. Either old 17-index panel needs only **one** further bit after a clear. Eight local menus still lose ties with unrestricted first-only questions. Clearing arm three gives such a failure. With hidden alias status the six individual arm prices using every available question type are $13,14,14,14,14,13$ for a clear on the physical arms before identification.

A different test asks for every future answer from **pre-clear data alone**. Return the multiset of maximal-stack menus, including multiplicity. For each distinct response menu encode its multiplicities on commands 1 through 63 as digits in base eight. No command has more than six maxima. The [calculation](twentyeight/digits.py) also compares clearing the identified face on the identified stack. Absent clears are legal in this test.

| Public cases failing despite every bit before the clear | Single arms | Any named face | Single arms with initial occupancy also known |
|---|---:|---:|---:|
| Both nominal markings | 4,188 | 10,369 | 1,100 |
| Alias status hidden, clear physical arms first | 5,578 | 14,110 | 2,702 |
| Alias status hidden, identify first | 5,494 | 14,096 | — |

The final column is a follow-up for the physical-clear order. For further loss zero and class 38 the two nominal markings at full occupancy both have zero free readings and sole support 4609292. Clearing arm two leaves respectively 273044748 and 273044876. This failure survives knowledge of occupancy and all present ties. On each alias marking, reversing the operations changes some future answer on 649,232 indexed histories, including 15,081 with a single-arm change.

The compressed `stream` indexes 14,110 rows of seven integers. The first five refer to local certificates in the order nominal, alias, pooled, proper nominal, proper pooled. The final two are prediction failure masks in the nominal and pooled cases. Their bits record physical-first singleton, physical-first any face, identification-first singleton, identification-first any face, present tie and physical-first singleton with known occupancy. The twelve panel slots in `summary` and `classes` are first, some, every, some plus every, all three, the two prepaid extensions using some plus every, the two using all three, common action via first, common action via all and identification of first via first.


## Moments and a hidden clear

### Positive price without an explicit automaton

For each labelled family let $\mathcal B$ be the set of ideals violating price two. All contain the full star of singletons, and deleting any higher maximal face preserves a violation. If a positive insertion leaves $\mathcal B$ after starting in it, no later positive insertion returns. For $x\in\mathcal B$ define
\[
 F(x)=\{z\mid z\text{ is maximal in }\mathcal B,\ x\subseteq z\}.
\]
This small set determines **exact future price equivalence on violations**. A positive suffix with ideal $u$ preserves a violation precisely when $u\subseteq z$ for some $z\in F(x)$. Conversely a maximal $z$ in a symmetric difference is itself a separating suffix. The [calculation](twentyeight/harmonics.py) propagates the maximal indices downwards, checks the entire old charge and tie profiles, and computes all minimizing repairs. A repair inserts a principal ideal $\downarrow j$ that leaves the violating set. Charge $|\downarrow j\setminus x|$. First means least numerical $j$.

| Positions | Backgrounds | Labelled families | Violations with multiplicity | First ambiguous, backgrounds | All ties ambiguous, backgrounds | Ambiguous price classes with multiplicity | Extra command bits for all ties |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 | 2,020 | 538 | 81,769 | 174 | 186 | 1,231 | 11 |
| 7 | 2,791 | 1,120 | 625,659 | 435 | 466 | 4,609 | 14 |
| 8 | 185 | 46 | 7,558 | 2 | 2 | 2 | 1 |

Every full price class admits a common cheapest command. Some and every membership of the **physical arms** in the minimizing commands leave 1,221, 4,573 and two ambiguous classes respectively. The additional bits in the last column test whether a **particular command** belongs to the minimizing family. Their minimum number is unchanged when the two arm readings are also allowed. In eight positions, command seven suffices. The two failures are at labelled backgrounds 11 and 12.

### Full eight-position measurement

Reconstruct the signed cells for [every eight-position wire background](../artifacts/campaign27/wires.json). For $D-2C$ every higher face is negative. The positive star margin is smaller than every singleton, so missing any singleton makes the total negative. The direct bound adding all positive contributions to the empty cell for $D-3C$ is nonpositive, and $D-C$ at the empty cell is positive. Enumerate extensions by increasing face index, requiring all parents and a positive remaining margin. Check every count by size and minimum positive margin. Identifying the last arm with the preceding one leaves an omitted singleton. After this identification no violation survives either order of insertion and clear.

Take the downward closure of the violating ideals among nonempty ideals, and one absorbing state for the remainder. For each of four signals use zero away from violations and on violations respectively one, the minimum fee, the first minimizing command or the complete command bitset. Retain all insertion generators occurring in any violation. Every other generator leads to the absorber, so suffix sums with such a selected generator contribute zero. Obtain the sum of each signal over all subsets of the generators by applying $\prod_j(I+T_j)$ to it. Insertion is idempotent and commutes. Forcing a subset of generators gives its conditional sum up to the known power of two. By inclusion-exclusion these sums give the same data as Walsh coefficients through the corresponding degree. Refine the partition by all successor rows from these sums, keeping the present signal separately. Compare against stable refinement starting with the literal signal.

At all 185 backgrounds **degree one is necessary and sufficient for each of the four signals**. Literal stabilization depths range from five to eight. The largest positive machine has 22,181 live-or-absorbing states. At the first background, present price with degree zero gives 45 classes, and degree one gives all 22,181. Degree-zero price leaves 167 ambiguous tie classes on 107 backgrounds. Full price reduces them to the two in the table. The degree statement concerns measurement of the requested signal itself.

### One unknown deletion of a face

In six positions retain the entire prior ideal $x$ and observe that the resultant price is three. The address of the last clear is hidden. For a violating result $y$, enumerate every possible predecessor. An absent clear leaves $x=y$. Otherwise adjoin a missing face whose parents are all present, and extend among its strict supersets, maintaining downward closure. This lists exactly the $x$ for which $x\setminus\uparrow j=y$. An absent clear can be represented by 63, which is absent from every violation here. In the 49 short arrivals (where three maximal faces can suffice for a violation) the old hidden histories alone give 14,669 common-action failures. The full data reproduce 18,530.

For each predecessor compare all possible resulting repair menus. The two physical observations are the union and the intersection of the commands as six-bit sets. A command bit asks whether that particular nonempty face is minimizing. A disclosed fee is the minimum physical-cell charge on the resulting ideal. Count histories still admitting two different menus, or some observation fibre without a common cheapest command.

| Arm information | Different menus | No common action | Different menus given fee | No common action given fee |
|---|---:|---:|---:|---:|
| None | 284,711 | 18,530 | 281,941 | 7,280 |
| Some | 241,097 | 7,054 | 236,715 | 1,460 |
| Every | 258,134 | 4,462 | 255,115 | 233 |
| Both | 228,208 | 3,612 | 225,371 | **118** |

For instance, on family 83 at ideal 1103806660887, clearing face 40 gives 4295033111 while clearing 63 leaves the ideal fixed. Some and every coincide between the two resulting menus, whose costs are four and one and whose intersection is empty. The archive retains both answers. Across violating inputs the two orders of clear and alias give 176,247 differences of ideal, counted with background multiplicity over present nonempty clear faces. All collapsed outputs are safe.

Use the same clause proof as for digits, including subfamilies with no common action. The [dense search](twentyeight/harmonics.cpp) branches on the first selected member of a shortest remaining clause and prunes by disjoint unresolved clauses. Question counts below are exact minima over one fixed list used across backgrounds, with the background and prior ideal available when deciding.

| Test menu | One action | Minimum lists | One action given fee | Minimum lists given fee |
|---|---:|---:|---:|---:|
| Command membership | 21 | 6 | 21 | 285 |
| Arm and command membership together | **11** | 1,024 | **9** | 6 |

One 11-bit solution asks some at arms $0,1,2,4$, every at arm 3 and membership of commands $11,21,22,33,34,35$. With fee, some at $1,2,3,4$, every at zero and commands $14,21,44,50$ suffice. For exact ties every version allowing command membership needs 35 tests and has one optimum. The arm-only version remains impossible. These prices exclude any acquisition charge for the optional fee itself.

## Charged first returns

Keep all 429 binary trees, both roots, six labelled placements, the mixed and interval channels, two transport orders and horizons 2, 4 and 5 from [XXVII](campaign27_digits.md). Rebuild all earlier free, physical and tight words, including 40 and 50 rotations for the independent-return alphabets and 140 under retracing. Those prices permit concatenating trips. Here require a single nonstationary path visiting a prescribed optimal nonroot tree and first returning to its root at the final edge. Intermediate trees, including that goal, may be revisited. Deduplicating repeated horizons leaves **32** distinct root, placement, channel and goal tasks.

Charge each directed edge $1+\text{mixed charge}+\text{reload}$, where reload is the price of newly installed rule tables. Minimize separately under this full price, rotation count, and reload alone. Baseline is the cheapest first return visiting the same goal in that metric. A labelled discrepancy means at least one of the nine ranks changes when the order is interchanged. An aggregate discrepancy means the sum changes.

| Pair | Least extra fee | Least extra rotations | Least extra reload | Largest extra fee |
|---|---:|---:|---:|---:|
| Gap, labelled | 0 | 0 | 0 | 0 |
| Gap, aggregate | 0 | 0 | 0 | 56 |
| Late 1, either test | **246** | 18 | 208 | 378 |
| Late 2, 3 or 4, either test | **11** | **1** | 8 | 153 |

No delayed example succeeds for a single additional unit of fee or reload. One extra rotation works on precisely one of the 32 tasks for each of the last three pairs. From root zero, placement one, mixed channel, visit 106 by
\[
 (0,1,3,9,51,104,106,53,11,6,1,0).
\]
Its fee is $11+16+348=375$ against 364. Eight fee-minimizing paths separate and twelve rotation-minimizing paths separate. The same task for Late 1 costs $28+34+548=610$ with 2,560 minimum-fee paths. Four tasks attain its 246 surcharge. The aggregate for the gap pair already separates at the baseline fee on 26 tasks. At the others its fee can exceed the first labelled discrepancy despite a common observation rule.

### Why the search is exact

Use two copies of the physical graph to mark whether the goal has been visited. Forbid early root entry and make the visited root terminal. The [gap solver](twentyeight/exchange.py) uses the full joint transport state with shortest physical distance to the terminal as an admissible consistent bound. For the other pairs first minimize the deterministic block machine by the difference of the two order ranks and all three successor outputs. Late 1 keeps all 2,058 blocks. Late 2, 3 and 4 reduce from 2,058, 294 and 294 to the **same 147-state table**, verified by literal equality. The nonzero character labels number eight. The zero label stays zero and contributes no discrepancy. Every edge acts as a permutation on the joint block and character labels, checked when constructing the reverse transitions.

The [reverse search](twentyeight/exchange.cpp) starts from every nonzero terminal difference for one transported label. Let $d$ be the remaining charge and $k$ the least free number of letters needed to reach its block. An admissible prefix estimate is $h(v,k)$, the least physical charge to $v$ after at least $k$ steps. First compute unrestricted shortest distances, then take one incoming edge after the previous row. The free block depth can rise by at most one per move, giving consistency. Settle reverse labels in increasing $d+h$ to the first successful bound, continuing through equality. Any actual successful itinerary with this price has every contributing label settled on every prefix.

At the current price, carry all still viable labels together. Drop a label only when the edge and its remaining distance exceed the residual budget. Count once per actual tree itinerary by memoizing the vertex, remaining charge and sorted surviving labels with multiplicity. On final return check either nonempty discrepancy or nonzero sum of differences. Increase the bound if the first aggregate cancels. In these delayed tests the first labelled and aggregate prices and counts coincide. Late 1 has differences of just one sign. In Late 2 the table has both signs, so the aggregate check matters. The archive keeps a minimizing itinerary, its bill, spelling and full rank vector at each metric and target. The positive-cost recurrence reconstructs every tied path.

## Adaptive character readings

Read **one chosen coordinate** of one order, pair and channel on a nonempty tight outward or return trip available for at least one placement at the horizon. Buy it before learning the placement. Reprice the same route on all six placements and charge one for the answer. Only the answer is observed. At each root the 84 trips at five repetitions give 15,120 first choices. At two and four repetitions the numbers of trips are two and 14. Recheck all [old prices](../artifacts/campaign27/paths.json), including 320 identifying walk-boundary pairs per test, and the 88 versus one decision at four.

For a second acquisition allow stopping, buying an old walk or boundary observation at the current endpoint, completing a tight outward trip on a return to the same root, or paying to travel back to the root and making a fresh tight trip. A completion reads a newly chosen coordinate on the full stitched word. Both legs must be tight through that goal under at least one common placement. A fresh trip reads on its own word. Every observation costs one plus actual traversal, including the old walk's own charge. The [adaptive solver](twentyeight/paths.py) retains all nondominated six-placement travel vectors to the root or to a final tree. A more expensive vector in every coordinate can always use the suffix of a cheaper one. Equal vectors use one navigation representative. The designated probe trips retain their route and label multiplicities.

For each possible reply, require one continuation route shared by all remaining placements. The deadline requires ending at a tree optimal under full information from the original root. Without a deadline allow any final tree. Full cost includes all travel, reads and repeated contraction at that tree. Regret subtracts the placement-specific full-information optimum. Minimize the maximum over the reply fibre and then take the maximum over replies. For fixed acquisition choose the same second action before all replies. For adaptive acquisition optimize it separately per first reply. When counting ties, a component can use any action under the global optimum. The counts concern acquisition policies with representative navigation and one selected continuation for each solved fibre. The reflected control permutes readings by $(3,1,5,0,4,2)$ while keeping costs of physical tree routes fixed.

| At five repetitions | Deadline read fee | Full, deadline | Full, free | Regret, deadline | Regret, free |
|---|---:|---:|---:|---:|---:|
| Single character | — | — | 498 | — | 86 |
| Second itinerary required, fixed or adaptive | — | — | 693 | — | 203 |
| Fixed second old reading required | 89 | 605 | 499 | 108 | 87 |
| All options including stopping, fixed or adaptive | **89** | **605** | **498** | **108** | **86** |

Both roots and both observation conventions give the same minima. At root zero with physical labels only 292 initial choices permit a fixed successful second action. Adaptation increases this to 1,793. In the example $0,1,6,11$ read the mixed gap pair, order zero, coordinate one. Its replies $(0,6,5,5,6,0)$ give fibres 12, 18 and 33. Only fibre 18 needs a boundary reading, number five. It splits 18 into 2 and 16. The fee reaches 89 on placement one.

**Arbitrary travel cannot resolve this particular decision.** As a follow-up compare the full edge labels across all placements. On both channels together their partition is exactly 12, 18, 33, the three complement pairs of four-cell masks. Every possible travel word has equal spelling within each pair, hence the same observed response. This persists through an adaptive tree by induction. At five, placements one and four in pair 18 require different trees, 106 and 70 from root zero. Even the new separating first returns cannot identify which one is optimal. The stronger lower bound assumes travel charges remain hidden. As a sensitivity test permit a second unit-price answer asking if the first bill crosses a preselected threshold. A deadline decision then costs 174. The route $(0,1,6,11,53,106)$ and threshold 161 attain it.

**Unknown horizon.** Fix the first itinerary from the union of 86 words and reveal the horizon along with the first reading. Choose subsequent actions from the revealed horizon's menu. For this test a fixed second action may depend on the horizon alone. Using the same union of first words with horizon disclosed in advance gives identical worst values. The adaptive vector is $(89,605,498,195,15)$, and fixed acquisition gives $(89,605,498,196,15)$. Thus adaptation saves one in deadline regret here. Restricting the first word to those tight at the actual horizon before purchase is a different control. At horizon two no such first probe followed by a single allowed second probe decides. In `uncertain` the fields `advance` and `same_menu` distinguish these comparisons, and the hidden count reports only the number of minimizing first choices.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A resource split can be caused by a common forced successor.** In RDIC two extra splits survive actual fee propagation. The full-rectangle insertion model has 48 analogous charges. Yet the 174-owner cover blocks any further disjoint lower bound from the present pair claims, and partial histories beat the full-rectangle minimum by 86. For XXIX require every forced incoming source **set**, including triples and already forced overlaps, at a joint group of destinations. For each candidate coloring propagate its own surviving images, and require either an extra charge outside the 174-owner cover or a cheaper explicit partial controller on 7 and 11. In reverse allow two reset credits at the RDIC roots and optimize covers of the actually attained budget sets. Compare a split by credit count with overlapping states supporting several counts. One common request having no single eligible successor refutes a merger. Use the [early chart failures](campaign28_history.md#packing-with-an-early-chart-and-late-row-predicates) as controls for tests on triples whose pairwise intersections all survive.
2. **The time of advice matters as much as its alphabet.** The one face predicate isolates type 80 and the best incidence comparison works only by pair issue. At 21 face edges even full disclosure fails below 18 with the high layer. On each, price the least extra second-layer support or extra total revision that would recover 14. Test the same global predicate across the relaxed lifted menus, keeping all other bounds. In reverse apply one globally selected comparison to all 3,434 conflicts, permitting controlled extra local pivots. Find the smallest simultaneous library and latest valid disclosure. A lower local price fails as a policy whenever the same ordered prefix still needs disjoint choices. The six extra singleton commitments and all 156 digit cubes test this directly.
3. **A future question can be strictly more informative than all readings now.** Minimum digit panels of 17 and 18 do not nest. Even with occupancy known, 1,100 nominal menus fail to predict a single-arm change. The two eight-arm backgrounds with tie ambiguity each need the same command-seven bit. For XXIX allow a test at a named one-arm deletion before the actual command, charging the physical reconfiguration and restoration separately. Minimize static and adaptive panels preserving all future answers. In reverse carry maximal-extension sets into the [nine-position wire cases](../artifacts/campaign28/wires.json). Test whether the same observation predicts all cheapest repairs after one additional insertion. Preserve the two cases with identical action at the star plus edge 129 and different repairs after adding edge 384. A common observed code followed by a single legal suffix with disjoint optimal actions defeats any claim of sufficiency. Compare the static result with the 11 and nine question hidden-clear minima and require independent exact-tie verification.
4. **Distinguishing two transport orders can leave physical placements permanently indistinguishable.** Late 2 separates at fee 375. Every possible word still respects the same three complement pairs, while one extra fee threshold makes the five-repetition decision possible at 174. Search every directed prefix below 174 for the cheapest threshold and character decision. Keep nondominated physical charge vectors **within each induced threshold partition** only if all extensions preserve that dominance, since the paid observation itself can change under a cost decrease. In reverse allow one physically labelled bit of the reloaded table identity in the return alphabet. Retest the delayed minima and ask whether the same enlarged alphabet separates the two conflicting placements without the fee bit. A shared spelling with conflicting deadline goals or a cheaper route discarded by ordinary cost dominance falsifies the proposed reduction. Preserve the two roots, reflections, the hidden horizon and actual first-return charges.

## Reproduction and limits

Run at repository root with Python and a C++17 compiler. Timings are separate from mathematical results. The eight saved outputs were regenerated and byte-compared. Elapsed times of the archived passes, in the order below, were approximately 57, 299, 7, 8, 55, 222, 296 and 16 seconds under concurrent work. The programs read the archived earlier chart data. The union, exchange and path panels also run their XXVII controls, while the other panels directly check the related earlier certificates or menus.

```sh
mkdir -p /tmp/xxviii-digits-replay
for panel in rdic union faces incidence digits harmonics exchange paths
do
  python -B -m composition.campaign28 "$panel" \
    --seconds "/tmp/xxviii-digits-replay/$panel-seconds.json" \
    > "/tmp/xxviii-digits-replay/$panel.json" || exit 1
  cmp "/tmp/xxviii-digits-replay/$panel.json" "artifacts/campaign28/$panel.json" || exit 1
done
python -B -m unittest -v test_composition28_digits
```

The [checks](../test_composition28_digits.py) include a Python reconstruction of the insertion votes from the original ranks, physical bills on all recorded return witnesses, ordinary successor validation for both restoration tables, every sparse face decision and direct enumeration of unordered chart assignments. The remaining insertion intervals are open. The hidden-clear panels assume the prior ideal is known. A static membership list is measured in questions, separate from the cost of the selected repair. The travel-only impossibility assumes the two specified edge channels and no automatic disclosure of the bill.
