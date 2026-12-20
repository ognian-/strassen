# Campaign XXIII · What must a decision preserve after an edit?

20 December 2026 · [Register](campaign23_plan.md) · [Frozen choices and extensions](twentythree/protocol_history.md) · [Tests](../test_composition23_history.py)

Order matters even when the answer is unchanged. For example, each of two questions about a hidden signed computation can be asked in depth six or less, yet recovering both requires eight levels. Conversely, observing just one slot at a time suffices for an entire family of price differences whose unrestricted coefficients require three independent slot marks.

## First appearances in repeated words

[Pascal implementation](twentythree/pascal.py) · [Prices and reconstruction ranks](../artifacts/campaign23/pascal.json) · [XXII unrestricted threshold](campaign22_history.md)

Take the [planner batch](twentytwo/comparisons.py) from seed 23023 with 16 perturbations. For each of its two pricing modes take consecutive signed differences across a four-point replacement and the subsequent change of node consumers. For a record of failure mask $F$ and consumer mask $C$, a charge is incurred exactly when the first label of the tested word belonging to $F\cup C$ belongs to $C$. A tie charges before failure. The empty intersection costs zero. Group by $(F,C)$ and subtract the earlier charges from the later ones. Keep negative entries.

For each eligible consumer mask in the union of the two presentations take its first three labels, with multiplicities $(2,2,1)$ and $(3,1,1)$ in turn. Use **all** ordered words of those contents. At later visits the node has already been paid for or the sample has already failed. The price thus factors through the order of first appearances. Direct planner replay and the grouped signed sum agree on all 64 cases and both contents, covering $64(30+20)=3,200$ words with multiplicity.

A transverse observation selects positions, reads their ordered letters and sums the coefficients over words with those letters and the same remaining content. The rank over $\mathbb Q$ for each number of marked slots is as follows.

| Content | Words | Unrestricted ranks from order 0 | Ranks on first-appearance prices |
|---|---:|---|---|
| 2,2,1 | 30 | 1, 9, 25, 30 | 1, 6, 6, 6 |
| 3,1,1 | 20 | 1, 9, 20 | 1, 6, 6 |

At full rank the driver recovers the coefficients by exact rational elimination. In the unrestricted problem mark all nonmajority positions to isolate a word. Below that order the alternating sum obtained by permuting each column of the content diagram independently vanishes on every observation. There are more unmarked positions than columns, so transposing two unmarked entries in one column pairs opposite signs. The driver also adds this kernel vector to each tested price vector and verifies the collision. Such alterations need not be planner prices.

**Three-letter theorem.** On words of positive content $(n_1,n_2,n_3)$, functions of first-appearance order are recovered by first-order transverse observations exactly when the three multiplicities are unequal in at least one pair. Reading the first, second and third positions separately already suffices then.

For a kernel vector, multiply each of its six values by the number of words with that first-appearance order. The first-position observations force these masses to be $u_a$ on cyclic orders $abc$ and $-u_a$ on $acb$. Write $N=\sum n_i$ and $T_a=(N-n_a)u_a$. Conditional on a first letter $a$ and either order of the other letters, the second position introduces the next distinct letter with probability $(N-n_a)/(N-1)$. The second-position observations therefore force $T_1=T_2=T_3$. For cyclic $abc$, the excess probability of seeing $b$ third in class $abc$ over class $acb$ equals
$$
\frac{(N-n_a)[(n_a-1)+(n_b-1)-n_b]}{(N-1)(N-2)}.
$$
The three contributions come from prefixes $aa$, $ab$ and $ac$ respectively. Seeing $a$ third is equiprobable in both classes. Hence the third observations force $(n_a-2)T_a$ equal as well. If the multiplicities differ this implies all masses vanish. If all are equal the alternating first-order sign survives. Swapping the two labels other than the observed one leaves the observation fixed and changes the sign, at any position. The first two readings already bound the kernel dimension by one. Independent enumeration checks all 64 positive multiplicity triples through four.

## Marked thresholds can skip arbitrarily many exponents

[Jet code](twentythree/jets.py) · [Full list and endpoint polynomials](../artifacts/campaign23/jets.json) · [Earlier construction](twentytwo/jets.py)

For the marked extension between $x^d$ and $(x-3)^d$ the denominator exponent through order $r-1$ is
$$
E_d(r)=\max_{0\le j<r}\{d+j-v_j\},\qquad v_j=v_3\binom{d+j-1}{j}.
$$
This follows by expanding the inverse of $(x-3)^d$ modulo $x^r$. The new term at index $j>0$ skips an intermediate exponent exactly when
$$
 h+v_{j-h}-v_j\ge2\quad (1\le h\le\min(j,v_j+1)).
$$
The remaining inequalities hold automatically. The adjacent binomial ratio $(d+j-1)/j$ bounds the increase by $1+v_3(j)$.

**The bound is sharp with no uniform bound on the number skipped.** Set $j=3^s$ and $d=2j$. For $1\le k\le j$, expanding the binomial as $d/k$ times $\prod_{i=1}^{k-1}(d+i)/i$ gives $v_k=s-v_3(k)$. Each factor in the product is a 3-adic unit since $v_3(i)<s$. Thus $v_j=0$ and $v_{j-h}=s-v_3(h)$ for $1\le h\le j$, including $h=j$. Minimizing $h+s-v_3(h)$ gives $1+s$ at $h=1$. The jump skips exactly $s$ exponents.

Across every $2\le d\le256$, the counts skipping one through five are 4,651, 1,521, 493, 139 and 4. All four five-skips occur at $j=243$. The running thresholds at degrees six and seven are $(6,6,7,9,9,9)$ and $(7,8,9,9,10,11,12)$. The final Smith exponent lists are $(2,3,4,9,9,9)$ and $(1,3,6,8,9,10,12)$.

At each endpoint construct polynomials $a,b$ with $ax^d+b(x-3)^d=3^{E_d(d)}$ and check the failure one power below. The checker verifies capping at the lower exponent, 468 endpoint maps across truncations, precisions and tower blocks of sizes 1, 3 and 9, and 6,280 compatibility tests with simultaneous coordinate embedding and precision reduction. It rejects the deliberately unequal endpoint control. For balanced Witt coordinates of lengths seven and eight the common lift of $(x+y)x$ agrees with integer arithmetic in every tested case. Replacing just the final occurrence by $x+t3^{s-1}$ alters the result by $(x+y)t3^{s-1}$. Among 17,496 and 52,488 sampled replacements, respectively 11,744 and 34,828 alter the result. The sample uses every first input and four seeded second inputs.

## First rival and the next repair

[Pair code](twentythree/packing.py) · [Flags and decision histories](../artifacts/campaign23/packing.json) · [RDIC pricing](twentythree/rdic.py) · [Distance and weights](campaign22_history.md#a-pair-chosen-before-the-reading)

At 3,085,553 keep 46 loops, 36 context and reveal branches with total weight 276, and all 30 ordered pairs. Use the same first flag for all reveals within a fixed choice and context. Each score is the weighted sum of integer squared-distance numerators. The best common pair and runner-up are $(2,4)$ and $(4,16)$ with gap 696 under joint lifts. Intersecting single-base flags reverses them with gap 144. The projected case uses its own original winner as the decision to preserve. Fresh eliminations independently check all 1,080 entries at baseline, the three named single deletions and each of the nine literal plus critical deletions under both lift rules.

At a child of a repair decision charge the regret of retaining the original winner relative to full reoptimization. Repair penalty means the excess of that regret over its minimum among the possible one-row restorations. For each of 47 original addresses compute the surviving rival-minus-winner gap after deleting it alone. Restore the address giving the smallest singleton gap first. Use lexicographic ties. The base-48 rows are inert for these prices but retained in the shared proof histories. All nine histories restore a different address from the critical one and follow it with each of 49 possible deletions.

| Rule | Erased pairs losing the winner | Losses fixed by priority | Priority misses | Lexicographic misses | Total lexicographic excess |
|---|---:|---:|---:|---:|---:|
| Joint | 414 | 348 | 0 | 114 | 283,302 |
| Projected | 341 | 288 | 0 | 247 | 428,697 |

Across all 1,081 pairs the priority minimizes penalty in both models. It can still create an unavoidable loss twice under projection. For joint lifts, choosing separately for each context beats committing once in 445 cases, and disclosing the reveal as well helps in 919. The corresponding projected counts are 465 and 941.

**The frozen order fails on three erasures.** Take every triple containing at least one of $(2,15),(2,16),(10,4)$. On these 2,971 triples the priority misses 22 joint repairs and three projected repairs, with excess 22,819 and 126 respectively. The lexicographic policy misses 789 and 661. In the first joint example, erase $(2,0),(2,15),(4,0)$ in the zero-based row numbering. The child regrets in that restoration order are 4,646, 1,788, 2,162. The frozen order restores $(4,0)$.

Recompute just the original rival gap at each child and choose the largest. **Zero misses** on all these triples in both models. Even the oracle cannot restore the original winner in one step on 448 and 117 triples. This test supports a two-candidate rule for choosing a child. It does not certify the full optimal set from the gap or charge the frozen priority with an oracle call.

**Exhaustive follow-up.** For every singleton child the actual regret is $\max(0,-g)$ with $g$ the surviving rival gap. This proves why ordering the two erasures by singleton damage always works. Among the 1,081 double-deletion children a third pair $(16,4)$ defeats that formula twice under joint lifts and once under projection. The joint formula understates the regret by 104 and 91. Even so, choosing the largest child gap still gives a best repair on all **16,215** possible triples under joint lifts. Under projection exactly one triple breaks the rule. Erase $(4,6),(4,8),(16,3)$. Restoring $(16,3)$ leaves a positive gap of 2,025 against the old rival but loses 63 against $(16,4)$. A different repair has zero regret. The unrestricted triple audit uses the archived prices of every possible child. It does not require the unrepaired triple scores.

## Can one tree report both feasibility and price?

[Mark search](twentythree/marks.py) · [Depth distributions and trees](../artifacts/campaign23/marks.json) · [XXII observation model](campaign22_history.md#two-leg-marks)

Use all 91 rectangular operations, 117 circular question menus, 1,384 conditional starting families and 2,899 underlying binary minima. Recheck all companion masks through their archived recipes, exact sign lifts, target coefficients and independent sum prices. Preserve the odd-support companions of the hidden recipe, with a possible change in protection status for any one label. A label absent from the hidden recipe imposes no requirement. For each hidden recipe and edit, admissible outputs are the signed replacements satisfying the required marks. Use a distinct failure answer when none exist.

A price tree must determine the minimum cost, a feasibility tree must supply a common signed replacement, and a joint tree must do both. The joint replacement can cost more than the minimum. A fourth task requires a common cheapest replacement. When questions must be completed before the edit is disclosed, a leaf must admit an answer **for each** edit, with that answer allowed to depend on the disclosed edit. For each goal intersect answer sets across the leaf. At a nonterminal family minimize one plus the larger child depth over all questions splitting it. For separate deadlines $p,a$ also require each surviving path to have determined the price by $p$ and a common feasible answer by $a$. A determined answer stays available under further splits. This yields an exact recursion including the case that only one deadline has expired.

| Disclosure | Conditional instances | Joint depth above larger separate optimum | No tree meets both separate deadlines | Cheapest witness harder than joint |
|---|---:|---:|---:|---:|
| After questions | 1,384 | 47 | 72 | 2 |
| Before questions | 27,519 | 34 | 36 | 14 |

Precommitting increases joint depth beyond the worst disclosed edit on 382 families. For $2\times3\to4$ at 1,118,792 with all 68 minima initially possible, depths for price, feasibility, joint and cheapest witness are **6, 5, 8, 8**. Early disclosure reduces their individual maxima to 3, 5, 5, 5. At 1,196,568 there are 696 minima before exposure of the bits outside a menu. A conditional family of 24 has depths 5, 0, 5, 5 and disclosed maxima 2, 0, 2, 2. Hence delayed disclosure can be costly even when all possibilities have a common feasible replacement. These are conditional question depths. Overlapping families are counted separately.

## Signed transport and conditional target codes

[Target driver](twentythree/targets.py) · [Transfer columns and signs](../artifacts/campaign23/targets.json) · [Exact trees](../artifacts/campaign23/rotations.json)

Compile all 15 nonempty corner subsets of each of the 16 failures. For a corner order coordinates by membership in the available clades, largest clades first, breaking ties by mask and then leaf index. The resulting order changes along each edge. At each participating corner use the full binary clade tree to assemble its 16 leaves by 15 additions. Compute the half-root once. For a rooted transition $x\to y$ through a clade $m$, the bits of $x$ on $m$ are constant. Add the clade sum to the half-root form if those bits are one, subtract it otherwise, then normalize by the sign of the last coordinate. Work in doubled integer units to check all entries. Each edge costs one further addition. The 15 clade additions, one half-scale, signed output orientation and three final doublings are separate from the optimal move count. Fanout and sign changes are free in that addition count. This compiles the chosen paths without optimizing over more general arithmetic circuits.

The 240 trees yield 512 participating corners with multiplicity. For all six output permutations and all eight choices of output signs, direct checks recover the three raw forms, **24,576** signed output tuples. In a separate carry experiment compare single-corner paths in physical coordinates at 64 directed turns. Exactly one clade sum changes each time. Twenty turns preserve every move. At the other 44, carrying by normalized values requires 3 to 9 new values while requiring the same rooted sequence needs 6 to 12 fresh moves. The common path keeps every move on every turn, at one additional cold move per face. These counts compare selected programs and apply the stated cache rules.

The three outputs have pairwise difference weights eight. Conditional on the first two, the third has 2,450 positions, with 12-bit index or 13-bit linear encoding. A stored transition table occupies 29,400 bits in the first case. The second uses a 13 by 13 binary matrix, 169 bits, and XORs the selected columns. With precomputed coordinate permutations, signs remain separate orientation data. The driver visits every conditional index for 264 distinct transition tables. All 384 oriented order and edge occurrences violate the affine prediction fixed by zero and the twelve standard messages. Every linear matrix has rank thirteen. Each full tour composes to the identity on the 2,450 indices and on all thirteen basis columns. The archive counts XORs for the linear replay, independent of building the tables and of the program additions. The lookup size is a cost for this representation. It gives no lower bound for all nonlinear decoders.


## Moving signed transforms

[Box code](twentythree/boxes.py) · [Window winners, ties and maintenance](../artifacts/campaign23/boxes.json) · [XXII cache](twentytwo/boxes.py)

Use the 75 internal wires in each of the three [Walsh circuits](twentythree/walsh.py), scaled by four for exact integer coordinates. Also take the four selected single-corner paths and common path for every failed face. Include the 15 clade additions and every signed movement wire, in half units. These are 83 streams. Slide nine consecutive wires by one. Embed row $i$ and coordinate $j$ in cell $(i,\lfloor j/8\rfloor,j\bmod8)$ of a zero-padded $9^3$ tensor. Use singleton coordinates and consecutive pairs on the first two axes, with aligned consecutive pairs on the third. Omit all-zero boxes. Recompute the signed Walsh list directly and by fresh butterfly plans. For maximum-only service require the first logical box and first frequency attaining the largest absolute coefficient, with its sign restored in the atom. Check its scalar product.

**Moving addresses.** Store logical row $i$ at $(i+s)\bmod9$ on slide $s$. Eight rows survive in place. Sort each physical pair for a stable key. Across the wrap its first-frequency sum is unchanged, and every coefficient using the difference of the two rows changes sign. Restore that sign before returning logical results. Keep logical tie order even when using the previous winner as the first bound test. Otherwise equal magnitudes can return different atoms. Of 1,697 windows, **1,660 have ties**. All 2,108,526 requested coefficients and every selected atom agree.

| Stream | Service | Cold additions | XXII logical cache | Circular addresses |
|---|---|---:|---:|---:|
| Walsh | Full | 223,438 | 179,324 | 29,220 |
| Walsh | Maximum | 187,077 | 159,436 | 29,524 |
| Clade paths | Full | 1,818,880 | 1,391,344 | 292,222 |
| Clade paths | Maximum | 1,267,208 | 1,011,378 | 217,196 |

Circular storage reduces the number of dirty full-cache entries from 479,699 to 30,399. Full output also requires 72,960 sign reversals. Inverse cell incidences cost 299,094 insertions and 166,294 removals in the circular full cache, plus 2,049,443 dependency visits. The corresponding maximum-only cache has 283,296 insertions and 150,496 removals. Wall time on this host was 13.1 s for circular full service and 5.6 s for circular maximum service. Building and executing the fresh full plans took 21.7 s combined, and the cold maximum alone took 2.1 s. The last comparison reverses the arithmetic ranking. Row relocation, comparisons, plan compilation and incidence maintenance are real work.

## Scheduled resets after symbolic lowering

[Graph construction](twentythree/eml.py) · [Policies and register profiles](../artifacts/campaign23/eml.json) · [EML conventions](eml.py)

Take fourteen cyclic priority orders for each planner mode and all three interventions. Each grouped charge contributes to the orders whose first encountered label in its failure and consumer masks is a consumer. Group by that fourteen-bit answer profile. The three panels need 229 different nonempty profiles in union. The inputs to this experiment are the resulting profile totals. Formation of these totals, group discovery and detection of changed input coordinates stay outside the measured arithmetic graph. The archive supplies raw and grouped sizes. Recompute each price independently by the original planner.

For Walsh use all three signed programs. Every fresh evaluation has 75 program gates including two halvings and sixteen output doublings. Four negative terminal orientations are materialized by subtraction. Test every unit input and a 17-point trajectory with edit widths $1,2,4,8,8,4,2,1$ repeated twice. In both applications the carry update subtracts the old value from each changed coordinate and distributes its signed difference into the affected old outputs. This is exact by linearity. Keep input and output registers across updates, 243 for the planner and 32 for Walsh under the carry policy. Live counts inside each individual graph are separate. Arithmetic source values use exact integers and fractions. The EML counts measure a symbolic composition of exponentials and logarithms. We did not numerically evaluate those expressions on the large inputs.

| Program | Fresh | Reset every two | Continuous carry | Fewest source gates |
|---|---:|---:|---:|---:|
| Planner, either mode | 4,632 / 51,597 | 3,775 / 43,239 | 2,672 / 31,515 | 2,672 / 31,515 |
| Chain | 1,479 / 35,768 | 1,293 / 25,176 | 1,107 / 14,594 | 911 / 16,342 |
| Fork or pair | 1,479 / 35,717 | 1,293 / 25,149 | 1,107 / 14,591 | 911 / 16,327 |

Entries give source and lowered gates. The final column minimizes over deciding afresh between reset and update at each position. This local optimization is exact within those two choices because both return identical state. At width eight every Walsh program favors reset at source and carry after lowering. The EML minimum therefore equals continuous carry on the entire stream.


## Count probes on eight labelled currents

[Probe driver](twentythree/chiral.py) · [Readings, prices and policies](../artifacts/campaign23/chiral.json) · [Signed bracket model](twentyone/chiral.py)

For a nonzero current with support $D\subseteq[8]$, ordered pair $i,j\in D$ and $k=|D|$, the first reading is
$$
(w_i-w_j)\,2^{k-2}3^{8-k}.
$$
Appending a block $M$ on the right multiplies it by $(2/3)^{|M\setminus D|}$ and replaces $D$ by $D\cup M$. A reset restores the original current. All results concern these finite signed coefficients. The 3,584 nonzero states include both orientations. Zero is recognized immediately. Direct matrix evaluation with repeated and reversed attachments and Jacobi checks covers 706,237 elementary cases at seven labels and 3,228,160 at eight.

Take strictly increasing positive integer prices and translate the minimum to one. Distinct gaps are necessary because at full support further counts are all zero. Immediate identification of both the pair and size requires also excluding ratios $(3/2)^a$ of gaps for $1\le a\le6$. For delayed identification require the optimal singleton depths, five adaptive and seven fixed. To see the lower bounds, force a known pair and hide one missing label among six. For fixed probes omitting any two coordinates, choose a pair outside those two and compare which of the omitted coordinates is missing. Search all smaller spans, pruning used or conflicting differences and rejecting delayed candidates by exact singleton decision trees and fixed separating masks.

| Requirement | First attaining price vector | Span | Adaptive / fixed singletons |
|---|---|---:|---:|
| Distinct gaps | 1, 2, 5, 10, 16, 23, 33, 35 | 34 | 7 / 8 |
| Optimal delayed recovery | 1, 4, 11, 22, 39, 47, 48, 52 | 51 | 5 / 7 |
| Immediate identification | 1, 2, 8, 13, 27, 44, 57, 59 | 58 | 5 / 7 |

**For the delayed vector, the exact probe depths by reset allowance are as follows.** The initial reading is free in the depth count.

| Allowed resets | Fixed depth | Adaptive depth |
|---|---:|---:|
| 0 | 7 | 5 |
| 1 | 6 | 5 |
| 2 or more | 5 | 4 |

For the fixed lower bounds consider equal-size states with a common required pair. Every nonempty disjoint balanced difference $A,B$ of size at most three per side must be detected by some queried set having different intersection counts. It suffices to add two common labels outside their union. Within each epoch remove repeated attachments, leaving disjoint masks. With no resets each label therefore needs a distinct block, including the never-queried class. With one reset and $a+b$ probes form a bipartite graph on $a+1,b+1$ vertices, one edge per label joining its two classes. Multiple edges or an even cycle of length at most six violate balanced separation by alternating edges. With at most five probes this graph has at most seven vertices and eight edges, forcing a short cycle. At six probes it must be an eight-cycle, with twelve label attachments. The two epochs $(3,12,48)$ and $(6,24,96)$ in decimal mask notation attain this bound. For unlimited resets enumerate balanced differences, replace long masks by complements, and by label symmetry take the smallest mask first as an initial segment. The exhaustive test excludes four probes and five probes with fewer than twelve attachments. At five probes the three epochs $(3,24),(5,40),(78)$ attain the bound. All three fixed bounds survive the unequal-size ambiguities by full replay. Using these last five masks without any reset distinguishes only 2,672 states.

For adaptive lower bounds keep the set of possible initial supports, labels already touched in the current epoch, remaining depth and remaining resets. At each node remove constant labels, which add known offsets to any answer. Try every nonempty block of the remaining labels, splitting on its intersection count. If the block overlaps the current epoch's touched set, reset first. Without a reset the overlap would add no information. A reset on a disjoint block can be delayed to the first overlap, leaving at least the same future options. Minimize block size plus worst child cost, rejecting nontrivial leaves at the depth cap. This proves optimality of the computed worst attachment count. The archive uses 100 as an infeasibility marker. The support family alone suffices within each nonzero initial class because distinct gaps identify the ordered pair once the size is known.

Even with unlimited resets a known pair and three missing among the other six require four probes by exhaustive splitting of the twenty states. With a single reset those states remain inseparable at depth four. At two resets the archived policies cover the entire delayed vector, including a mixed group of 26 states at reading 1,944 which forces **eight attachments**. Unrestricted resets keep that bound. The immediate-size control needs at most seven attachments at depth four with fresh copies. At zero resets, five adaptive singletons attain the delayed bound. All reported policies replay the concrete readings.

**Response lengths.** Charge one sign bit plus absolute integer bit length per reading including the first. On the fixed five-block template, try every relabelling and all disjoint orders with two resets. The four size-two masks intersect the size-four mask, which must occupy its own epoch. The other epochs each contain two disjoint masks. Up to interchanging independent epochs there are 80,640 schedules. For any ordered pair, increasing the initial support can only decrease each reading magnitude, so the worst bit count occurs on a two-element support. Check all mixed ambiguities and replay each optimum on all states. At span 51, 37,488 schedules succeed and the minimum worst cost is **92 bits**, attained at $(5,18),(10,36),(92)$. At span 58 every schedule succeeds and the minimum is 94 bits. This comparison optimizes bits within the stated template. The span-34 control merges states on both the five- and six-probe schedules above. A full initial attachment followed by a reset and the five-probe schedule resolves them.


**A Pascal recurrence for adaptive resets.** Suppose precisely one label is missing among $n$ candidates. With $d$ remaining block probes and $r\ge0$ resets the exact maximum distinguishable $n$ is
$$
 C(d,r)=\sum_{j=0}^{r+1}\binom dj.
$$
Set $C(d,-1)=1$ and $C(0,r)=1$. A probe meeting the missing label consumes it. Further distinction on that branch requires a reset, whereas the branch missing it can use all remaining candidates on the same copy. Therefore $C(d,r)\le C(d-1,r-1)+C(d-1,r)$. For any $2\le n\le C(d,r)$ probe $k=\max(1,n-C(d-1,r))$ candidates. Both children fit their bounds, establishing equality. Moreover $k\le n/2$, so inductively worst total attachments are at most $k+\max(k-1,n-k-1)=n-1$. The path always answering that the missing label was outside the tested block must rule out at least $n-1$ possibilities. This proves sharpness of the simultaneous budget. The independent tests compare all results up to seven candidates and depth four with the exhaustive support recurrence. Multiple missing labels require additional state, as the twenty-state obstruction shows.


## Two extra directed services

[Stock code](twentythree/stock.py) · [Trial details](../artifacts/campaign23/stock.json) · [Original prefix and ownership model](campaign22_history.md#literal-supply)

Bind the same Plan 29 checkpoint, Plan 28 handoff, replayed named source and exact signed witnesses. The incomparable trial `dc56932…` has 24 original orders. The two minimal sets of initially missing terms are `{48efe04…,274745f…}` and `{48efe04…,df69b5f…}`. All service count tests use exact full witnesses. The short digests here identify their entries in the archive.

There is just one unused supplier node among the archived literal trials with this demand. It cannot fill two distinct roles. For the diagnostic over the outer union of all demands take every two of 21 unused archived supplier nodes, giving 210 pairs and 151,200 six-node orders. Track every literal term separately, check the signed sums in all 729 coordinates, and update maximum column occupancies after each node. A separate hypothetical run adds exactly the least missing starting stock. Replay both the envelope and original simulator for every dependency-ready order and for each order whose hypothetical additions meet the column limit. Check the envelope also on a fixed sample of other orders. Membership, protected and sealed ownership, target supplied by the designated relation, R2, resources and the peak are separate guards. A diagnostic does not authorize reassignment to a different demand.

For the larger test rebuild all directed fixed services from the [Plan 23 source](../u3_plan23_ingress.py) used by Plans 24–27. Require exact identity of the entire 37,030-service set with Plan 28. The named selector admits 35,623 services. Consider the 634,481,253 unordered pairs of distinct admitted services. To avoid excluding a solution, allow those roles even when a service was used in the original word. Reduce a service to the subset of the three missing ports among its outputs and its signed net R2 production. This reduction gives two **necessary** tests.

1. Delete the two additions from any successful order. Supply all their outputs at the beginning and ignore their consumed terms. At every remaining prefix, each term's supply can only increase. The two services must therefore cover one entire minimal deficit.
2. Summing signed R2 production over all six nodes must be positive. The original word contributes no net R2, so the two added nodes must have joint net contribution at least one.

Count all pairs of profile classes by multiplication or by a binomial coefficient within a class. Only pairs passing both filters can need full literal materialization. A second relaxation starts with the real input, applies the allowed services and the original nodes whenever their required terms are present, never consumes terms and ignores multiplicity and guards. Each round is a superset of every reachable support at that depth.

**No fixed-service sequence can repair this word.** Among the 35,623 eligible services, 15 produce the first alternative port and four produce the second. None produces the common port `48efe04…`. Even removing the selector and checking all 37,030 literal service outputs gives zero producers. That exact witness is absent from the source, required by the original zero relation and never produced by any original node. Its absence is invariant under every allowed extension by fixed services. Changing the consuming relation or the service alphabet would be a different question.

For comparison, 426,846 pairs meet the net R2 condition, and zero cover a deficit. Even the non-consuming closure under the selected services stays at the original 25 witnesses. In the outer diagnostic 136 of the 210 node pairs pass selector membership and none supplies positive net R2. Across all orders 35,372 pass upper capacities when requirements are ignored, 390 pass column and peak tests after adding the hypothetical deficit, and zero are ready from the original source. The observed ceiling is 32. The negative result concerns the specified directed services with literal signs, identities and the four original nodes retained.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Signed order and observation cost.** The Pascal calculation compresses arbitrary first-appearance prices to one-slot readings on unequal three-letter content. A single missing current label leads to Pascal's recurrence for the reset budget. Use that recurrence to design a probe family for signed first appearances at four labels. In reverse, the equal-content alternating kernel supplies a challenge for any current observation menu. Test actual repeated planner words, include equal multiplicities, and require either an attaining signed bracket or a concrete pair it merges.
2. **Choosing one repair and reaching two deadlines.** The original rival predicts every joint repair on all triples even where the gap understates the loss. Marks show 72 failures of simultaneous deadlines and a cost of late disclosure. Use mark-style intersections of feasible answers to merge repair histories that retain a common best continuation. Then test whether measuring only the first competitor can shorten the price questions for protected marks. Try two successive repairs and two protection changes with the same future and disclose the edits both before and after the probes. The projected triple is a mandatory failure control.
3. **Transporting an answer and its construction.** The two codes go round the square exactly while 44 corner turns replace actual wires. Circular storage removes most invalidation work, but a permutation of addresses can reverse a coefficient sign. Compile every subset tree under the same signed address stream and ask which transport preserves a physical cache key, then feed the cost of retaining that key back into the tree choice. Compare equal-value carry, identical rooted ancestry and a jointly compiled program, including incidence maintenance and all ties.
4. **Readiness and reset choice.** A signed stock guard can rule out a supplied rewrite before searching orders. A reset that minimizes source operations can increase the lowered cost. Put temporary output and old-input registers under the same prefix occupancy test as the stock, and in reverse price each legally supplied subexpression by measured reset and rebuilding costs. Check the first width at which a planned carry fails under a live-slot cap, preserving the width-eight Walsh contrast. For the named stock trial change the zero relation or seek an explicitly authorized new producer of the absent port, then replay literal ownership and every prefix.
5. **Thresholds and compatible observations.** The unbounded marked skips identify places where one more measured coefficient imposes several new precision requirements at once. Use those indices in multi-parameter lift and witness panels. Transfer the latter's distinction between repeated and independent lifts back to the marked extension by replacing the endpoint translation with two independently adjustable coefficients. Compare the predicted binomial gap with actual denominator cancellation, the capped Smith profile and tower compatibility at the same endpoint.

## Reproduction

Run at repository root after the rotations archive has been generated. The stock run also needs the named Plan 28 and 29 inputs and the earlier source plans. Its full service reconstruction is the expensive stage. The archives keep deterministic output separate from host timings.

~~~sh
out=$(mktemp -d)
for panel in jets packing marks pascal chiral targets boxes eml stock
do
    python -B -m composition.campaign23 "$panel" --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    cmp "$out/$panel.json" "artifacts/campaign23/$panel.json" || exit 1
done
python -B -m unittest -v test_composition23_history
python -B -m composition.frontier
~~~
