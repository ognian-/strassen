# Campaign XXXVII · Bounds and certificates

[Results](campaign37.md) · [Reproduction](thirtyseven/protocol.md) · [Replay tests](../test_composition37.py)

## One obstruction for all literal partitions

Keep the [XXXVI contract](campaign36_proofs.md) with one deterministic table and both orders of 2 and 256 followed by two arbitrary one-bit insertions. The distinction between maximal permissible groups and a disjoint initial partition matters. In the [literal enumeration](../artifacts/campaign37/fold.json) each of the 228 maximal groups has at least one private symbol, one that belongs to no other maximal group. Every valid initial block is contained in a maximal group. Thus at least 228 states are needed, and at equality there must be exactly one state per maximal group, with **every private symbol** of that group. The 496 unique owners, twelve binary choices and four four-way choices give $2^{12}4^4=2^{20}$ partitions per order. Every assignment is admissible at time zero since deletion preserves compatibility.

To relax all these partitions simultaneously, retain only the private members in the literal states. This can only enlarge the destination domains. [The certificate](thirtyseven/fold.py) recomputes them from the 25 cells and checks that the thirteen hosts and the spare used in XXXVI have lost no members. The pair 391,422 still saturates the thirteen hosts after the first two letters. The other 90 pairs in the fourteen compulsory arrivals have incompatible suffixes even with enlarged domains. For 55 pairs the shortest suffix is one insertion and for 35 it is two. The two forced later arrivals still lead to an empty domain for 415,510. The [full deduction](campaign36_proofs.md#why-the-229th-state-is-necessary) now applies verbatim at equality in the initial count. Replaying a single 229-state table per order gives equality for the **minimum over partitions**. This leaves the distribution of upper bounds across partitions open.

### The corresponding reader bound

Use the [three literal owner families](../artifacts/campaign37/readers.json) of sizes 83, 80 and 61. In the established private-interior model an all-negative path of length 80 can leave only the largest family A as the common winner. Every probe has to dismiss a different B owner and collectively they must dismiss all 61 C owners. This leaves exactly nineteen steps without a fresh C.

For each C owner collect the A owners of every available B-paired test of that C. Discard sets with an A-free option. The archive gives 24 nonempty, pairwise disjoint sets. By the first hit on each of those C owners some A in its set must have been tested. Charge the first occurrence of such an A, possibly earlier than the C hit. These are 24 distinct steps. At most nineteen occur without a fresh C. At least five therefore expose **three** live owners on a positive answer. This argument also allows earlier A hits paid alongside C owners outside the packing. The recorded policy has 47 triple branches. The bound concerns this reader model. The sample of new trees does not certify completeness of the families.

## One-sided projections and surviving relations

Use the [rational restriction](campaign28_extraction.md) and its singleton ceilings one and two in dimensions seven and eight. Project only the left factor by a subspace of dimension $k$. The identity still has rank $r=n-k$ as a map into the quotient. Write its projection in the span of $m$ surviving rank-at-most-one matrices $u_i v_i^T$.

Let $T$ be the union of supports of linear dependencies, $t=|T|$. Over the rationals a generic dependence has every coordinate of $T$ nonzero, since finitely many proper linear subspaces cannot cover the relation space. Absorb those coefficients into the left columns. The two column matrices restricted to $T$ have orthogonal row spaces since their product with one transposed is zero. Their ranks sum to at most $t$. Every contribution from $T$ has rank at most the lesser rank, hence at most $\lfloor t/2\rfloor$.

Each coordinate outside $T$ has a well-defined coefficient functional on the span. When the identity has nonzero coefficient there, pulling that functional back through the quotient gives a singleton after normalization. With $c$ such coordinates,
$$
 r\le c+\lfloor t/2\rfloor,\qquad c+t\le m,\qquad c\ge 2r-m .
$$
Zero coefficients on independent terms cannot improve this bound. Transposition gives the same conclusion for right factors.

* Ten in three gives $m=6$, $r=4,5$, so both ceilings fail.
* Eleven in four gives $m=5$, $r=3,4$. Only dimension seven survives, with $c=1$, $t=4$ and both factor spans on the four terms of rank two.
* For four nonzero terms without isolated coordinates, a disconnected relation structure requires two proportional pairs. A zero term would reduce $m$ and violate the bound. A connected relation structure remains open.

In the paired case normalize the singleton to address zero by translation and the induced character signs. For equal magnitudes within each pair, the remaining coefficient patterns are
$$
 P_y=(\chi_a(y)+s\chi_b(y),\ \chi_c(y)+t'\chi_d(y)),\qquad s,t'\in\{-1,1\}.
$$
The singleton gives the constant pattern and the two pairs have nonzero target coefficients because the projected identity has rank three. By the tensor restriction each coordinate targets a scalar multiple of $I_8$. An affine relation through more than eight of the sixteen points must hold at the target. Otherwise at most seven rank-one terms would supply a nonzero multiple of $I_8$. [Enumeration](thirtyseven/wires.py) over $\binom{15}4\cdot3\cdot4=16,380$ choices finds 630 with two independent homogeneous requirements forcing both coordinates to zero. This removes one family of patterns. The interval 44–56 is unchanged.

## Physical clock responses

The [simplex calculation](thirtyseven/clocks.py) uses the fifth-largest absolute reading divided by the largest. Walls include coordinates, zero readings and equalities up to sign. On each closed cell the two ordered readings are linear with positive denominator. The ratio at a convex combination is an average of vertex ratios weighted by the denominators. An interior flat minimum would require multiple minimizing vertices. The exact enumeration finds one minimizing vertex per instance in all 132 cases. Interior here refers to the simplex, so a minimizing vertex of the wall subdivision can be interior.

Each bank has column rank 21 already modulo 1,000,003, so a signed reading vector fixes its quadratic coefficients over the rationals. Form the symmetric matrix $M$ by doubling diagonal coefficients and placing cross coefficients in both symmetric positions. A physical difference has the form
$$
 M=ua^T+au^T-wb^T-bw^T
$$
with $u,w$ in admissible planes. Two selected interior responses have rank five. At rank four the four vectors span the image. [Exact kernels](thirtyseven/planes.py) give a line for the intersection of each plane with that image in all 27 remaining instances. A repeated plane cannot supply two independent vectors. For distinct planes the restriction of $M$ to the common annihilator of the two lines must vanish as a bilinear form. It fails on all $27\cdot3=81$ choices, even before requiring positivity. The result excludes these **signed responses**. Finding the physically optimal direction outside the selected triangles is a separate problem.

## A paid reader with substitutions and flags

[The two probes](thirtyseven/optics.py) of prices nine and eight distinguish all 2,556 states jointly. Allow at most $e$ arbitrary unflagged substitutions and $f$ flagged erasures at any positions. The exact worst charge is
$$
 25e+17+9f .
$$

Read the expensive probe until a symbol appears $e+1$ times. It must be true. If there are $i$ dissenting replies, at most $e-i$ substitutions remain. Stop the cheap probe at $e-i+1$ equal replies. Even if every flag costs nine, the charge is at most
$$
 9(e+1+i+f)+8(2(e-i)+1)\le25e+17+9f .
$$
A flag after a disagreement spends no additional substitution. The algorithm works with more than two symbols.

For the converse restrict to states 1286, 1278, 1500 and 1424. Every one of the 114 probes is constant or reads one binary coordinate on this rectangle. Fourteen read the cheap coordinate and 76 the expensive one. Erase the first $f$ attempts at the expensive coordinate. Until some coordinate has received $e+1$ unflagged readings, give truthful answers. A coordinate seen at most $e$ times can still be reversed. When the first coordinate reaches $e+1$, the other has at most $e$ equal replies. Extend that transcript until both values have occurred $e$ times, always giving consistent answers on the first coordinate. Both alternatives still fit. The remaining coordinate requires at least $2e+1$ unflagged readings in total. The cheaper ordering for this lower bound costs $9(e+1)+8(2e+1)+9f$, proving equality. [Independent minimax](../test_composition37.py) also checks the sixteen small parameter pairs.

## Pascal spacing at a common price

Keep the [signed corner and area theorem](campaign35_proofs.md) and take first coordinates $hi$ with integer $1\le h\le4$. Set $n=2k+1$ and $B=(n-1)^2+(2-h)(n-1)$, so $\max_i|w_i|\le B$ keeps the combined budget fixed. Strictly increasing integer slopes give at least $k$ consecutive positive slopes after reversal if necessary. For each adjacent positive pair $a<b$ write $r=(a+h)/(b-a)$. Solving the two noise equations around the missing middle sample gives a legal corner
$$
 (u,v)=\left(-\frac{1+r}{100h},-\frac r{100h}\right).
$$
A nonpositive mass fails admissibility, otherwise the area increases with $r$. To beat a proposed maximum ratio $R$ strictly, the smallest possible first slope is one and each successor must be at least
$$
 a+1+\left\lfloor(a+h)/R\right\rfloor.
$$
This recurrence is monotone. In every [archived row](../artifacts/campaign37/pascal.json) the required sum exceeds $2B$, sometimes already on a proper prefix. Bisection only proposes the candidate. The strict comparison is rational.

| Size | $h=1$ | $h=2$ | $h=3$ | $h=4$ |
| --- | ---: | ---: | ---: | ---: |
| 29 | 2 | 55/24 | 231/97 | 5/2 |
| 41 | 3 | 113/36 | 74/21 | 123/34 |

These are the optimal ratios for the positive-slope bound. With the recorded positive slopes $g$, set $w_i=-B+\sum_{j<|i-k|}g_j$ using zero-based indices. The balanced construction has no zero slope. [Interval evaluation](thirtyseven/pascal.py) checks strict convexity, mass positivity and the matching worst corner over 43,848 or 127,920 signed choices for each spacing. Rounding both shifts down first gives a safe upper screen by monotonicity. Surviving comparisons require either identical sorted rational arguments or disjoint intervals. The full noise square follows by the earlier convexity result. Within this menu spacing four wins at both sizes.

## Small obstructions and exact searches

**Digit inequalities.** At cap 19 and price at most 84, keep the 429 shared inequalities, layout constraints and the full physical column menu. For each feasible vector $v$ let $F(v)$ be the set of optional inequalities it violates. A purchase excluding every layout must hit each $F(v)$. The [joint search](thirtyseven/digits.py) alternates minimum hitting sets and feasible vectors. The accumulated failure sets have empty intersection in all three problems. Thus no singleton works. The first sufficient pairs are (1,7) on the left, (5,9) on the right and (6,16) pooled, using zero-based indices in the separately sorted lists. Each pair has twenty integer exclusion trees. [Replay](../test_composition37.py) reevaluates violations on installed columns and verifies all sixty trees. The previous price-85 witnesses for the two full individual panels remain valid for their respective subsets.

**Harmonic support.** Use raw nonconstant columns modulo complementation. Complementing one variable of a Boolean quadratic changes only affine terms in addition to that same quadratic. A global complement exchanges the sides. There are 36 distinct representatives on 3,106 addresses. For each active monomial require the activation of all its inputs. Propagate each assigned address to every edge it supplies on that side. A complete graph on fourteen labels cannot occur on a side of width thirteen. The [SAT run](thirtyseven/harmonics.py) starts with 21 such cuts, finishes with 26 and excludes caps three through five under a two-product ceiling. Smaller caps are included by monotonicity. The width-thirteen formula is
$$
 x_{11}\oplus x_{14}\oplus x_5x_{36}\oplus x_{24}x_{34}.
$$
The certificate reconstructs both colourings and every clique. The lower search requires rerunning the solver. For this truth table the adaptive query recurrence adds the total weight of the surviving addresses to the sum of the two child optima, with cost zero on a constant set. The weights sum to 18,996. One globally allowed extra bit can reduce the bill even though it does not appear in the formula.

**Dispatch.** A merged pair of states in different arms must have matching literal contents after every common suffix. Projecting each split child back to its parent commutes with transitions. Traverse the reachable ordered pairs in the unsplit tables. Disjoint groups rule out a merge, and unequal overlapping groups force each participating doubleton to split. Two distinct forced splits in one arm exceed the budget. The [implementation](thirtyseven/dispatch.py) counts possible mergers by literal label, charging only the first label of each unsplit doubleton. Starting from the raw three-arm total including both splits, subtract at most the eligible A–B count and then the union of possible C–A and C–B labels. This counts a triple merger twice and separate alternatives for one C state at most once. The lower bound even allows independent choices of incoming arcs. It meets a realizable quotient at 1,022 by sending incoming arcs to the second child in both arms. All 84 triples are included.

**Primary banks.** The [branch search](thirtyseven/search.py) forces singleton requirements, excludes branches with an empty requirement and adds a packing of disjoint uncovered requirements to the chosen size as a lower bound. Branching on inclusion or exclusion partitions all remaining banks. When coverage is complete it fills any spare positions in all possible ways. Exactly four size-85 sets result and each is checked against every original requirement. The size of the first jump is a property of this incidence system. Travel and spare prices are evaluated afterwards.

**Compiler.** The inherited minimum live peak of 17 forces at least two simultaneous stores outside a 15-slot file. With fixed order, whenever a live value must leave, exchange a proposed victim for the one used farthest in the future. Up to the earlier next use the latter is unnecessary. At that use the two schedules can synchronize with at most the displaced reload. Dead values are removed first. Under the [fixed storage convention](thirtyseven/compiler.py) this gives an optimal reload count for each tested order. Whether some other legal order reaches two remains open.

**Signed coverage.** [The enumeration](thirtyseven/sites.py) keeps the former maximal set of oriented implications as target. A cheapest positive-price family can be made irredundant by deleting any redundant member. The cheaper searches exhaust that class at both tariffs. The price-25 claim applies to this same target when the component charge is doubled.

## Reading prices and delay

For [witness measurements](thirtyseven/witness.py), first fix the damaged probe, reply and terminal alphabet cap. Each admissible second mask has a bill $2a+wb$ with $a$ the clean total and $b$ the one-error total. Optimize every third mask independently under the cap, charging at least one unit in its slot. Compare lines at every rational intersection in $[0,2]$, retaining ties. Each archived row stores $a,b$ before the factor two. At cap two, $12+834w=16+574w$ gives $w=1/65$. At $w=1$ discard dominated pairs of cap and bill to recover all 1,001 former records. A fixed-cap switch need not be a switch across caps.

The [delay proof](campaign35_proofs.md) still assumes the one-way answer contract. The [integer replay](../test_composition37.py) verifies the upward rounding, infinite geometric tail and every final coefficient of six new supersolutions. For the best two-letter rate $\lambda=126385/100000$, assume $N=\Omega(3^k/k)$ distinguishable answers and $L\le12k$. With $e=\lfloor251L/642\rfloor$,
$$
 e\le3012k/642,\qquad 126385^{3012}<3^{642}100000^{3012}.
$$
Thus the ratio $C\lambda^e/N$ tends to zero. This is the best strict fraction tested with denominator at most 700. For finite exponents the prefactor matters. Among the [combined candidates](../artifacts/campaign37/delay.json) the smallest rate first wins at exponent 1,118 within the 0–2,000 comparison. A failed trial below the certified rate gives no converse. The hypotheses do not imply convergence of arbitrary Collatz orbits. The cohort experiments measure possible messages on their recorded roots only.

## Reopening two incoming fibres

Fix either 6,900-state catalogue. For each of its sixteen forced rows all 108 [old failures](../artifacts/campaign36/union.json) share four vertices. In this experiment a fibre keeps its literal requirements, the closure under insertions remaining in the fibre, and one destination per packet for each insertion. Only its partition and the selected incident transitions are reopened. All other packet memberships stay fixed.

First discard **every** exterior arrival and exit on the four common vertices. [Exact search](thirtyseven/union.py) still excludes a one-state decrease there. Thus the smallest conflicting set of fixed exterior obligations has cardinality zero in this four-vertex model. Internal transitions remain compulsory. This differs from minimizing the original three-vertex conflict or the number of internal edges.

Now add the old incoming source and a second incoming source. For each added vertex compute a lower bound independently by dropping all its obligations to the other five vertices while keeping its fixed exterior. Whenever each source still needs at least its original number of groups, the four-vertex obstruction suffices by addition. This covers 230,096 of the 259,408 ordered choices in each catalogue.

The remaining 29,312 choices give 1,500 distinct unordered pairs per row. Reversing the source order changes no constraint once the same six vertices are reopened. [The second search](thirtyseven/neighbours.py) processes vertices in reverse topological order. At a vertex, intersect its exterior menu with the preimages of the chosen successor packets for each insertion. Keep maximal packets since enlarging inside that intersection preserves the chosen exits and weakens all predecessor requirements. One copy of a repeated packet suffices. Enumerate covering subsets up to the remaining budget after reserving the independent lower bounds for the other vertices. Cache on the vertex, reopened incident neighbours, actual successor packets and remaining slack. This leaves every legal solution represented. [All 48,000 tests](../artifacts/campaign37/neighbours.json) fail to save a state. The conclusion is local to these two catalogues and this choice of six vertices.

## The four-layer quotient and common priorities

A state in the [four-layer calculation](thirtyseven/smooth.py) records the current subproblem, remaining allowance and inherited price floor. Label every available action by its physical name, whether its price attains the best price and the ordered classes of its two replies. Include a distinct terminal marker. A label discrepancy distinguishes the states immediately. If only a successor class differs, prepend the action and reply to a shortest distinguishing trace there. Conversely identical labels permit exactly the same continuations by induction on remaining depth. This proves coarseness for that observation contract. It does not preserve absolute prices. The first through fourth refinements give 19,890, 24,174, 25,021 and 25,154 classes among the observed starting states. The last refinement splits 736 pairs. Intermediate successors outside the starting sample also participate in refinement.

For the [two priority windows](thirtyseven/links.py), collect every forbidden ordered triple $(a,b,c)$ by testing all permutations in the local critical-pair check. When appending $j$ to a prefix with unused set $S$, reject exactly when $a$ has been used, $j=b$ and $c$ remains unused for some triple. Each forbidden order is detected when its middle element is placed. Summing the counts for $S\setminus\{j\}$ gives 3,308 orders. One common order is
$$
 19,17,26,53,18,20,21,22,23,24,25,27 .
$$
The single-sink and critical-pair checks both pass on its restrictions. The count applies to avoidance of the specified triples. Connectivity of histories with a reloaded value is a different condition.
