# Campaign XXVI · What must travel together?

[Register](campaign26.md) · [Knot and search measurements](campaign26_recovery.md) · [Editable geometry](campaign26_digits.md)

## Four visits with all tied trees

[Controller](twentysix/rotations.py) · [Steiner sets](twentysix/rotations.cpp) · [Overlap bounds](twentysix/near.cpp) · [Witnesses and counts](../artifacts/campaign26/rotations.json)

On each of the 16 XXIII faces keep every minimum program and every tree one edge longer, at each corner independently. A program induces either its set of intermediate values or its set of complete labelled ancestral paths. Edge order within a tree cannot change either demand set. A clade sign or a different spanning tree can change ancestry. The proof below bounds all of them simultaneously. Count extra tree edges above the corner minimum $k$ at price one and a load at price $f=1,2$. When retention is allowed, capacity is $k+1$ or $k+2$. As in XXV, the spare slots hold undemanded items between visits.

The table gives optimal scores for fees one and two, in that order. Both spare capacities give the same minima. The third column of each archived cost record retains the old 96-program comparison.

| Keys and face indices, zero based | Cold without retention | Cold with retention | Periodic without retention | Periodic with retention |
|---|---|---|---|---|
| Values, 0,1,6,7 | 13 / 26 | 12 / 24 | 2 / 4 | 0 / 0 |
| Values, 2,4,8,10 | 13 / 25 | 12 / 24 | 2 / 4 | 0 / 0 |
| Values, remaining eight | 14 / 27 | 14 / 27 | 3 / 4 | 1 / 1 |
| Ancestry, all eight $k=11$ | 16 / 28 | 16 / 28 | 4 / 4 | 4 / 4 |
| Ancestry, all eight $k=12$ | 17 / 30 | 17 / 30 | 4 / 4 | 4 / 4 |

For example, at face 0 a cache of 12 holds all values needed around the period with minimum trees. The least ancestry score is four even with capacity 13. The common longer program is optimal in the latter model. At face 2 with no retention and fee two on cold arrivals, a single extra edge improves 26 to 25.

### Why the lower bounds include every feasible tree

Use the normalized clade graph, root zero and three requested terminals. The Steiner recurrence at $(x,S,d)$ keeps the full sets of vertices of trees rooted at $x$ spanning $S$ with exactly $d$ edges. Either move to a neighbour using one edge or split $S$ into two proper subsets at the root and try all budget divisions. Discard costs below the minimum DP entry and unions with repeated vertices other than the split root. Every tree whose leaves are designated terminals or the current root admits such a decomposition, including when a requested terminal equals the split root. A nonterminal leaf can be deleted at strictly lower price. Its removal preserves the other paths and reduces demands. Thus an omitted pendant extension costs at least its trimmed score plus one. Trees with two extra edges at a corner lie beyond this menu.

There are **104,040 minimum and 21,141,472 extra vertex sets** summed over faces, deduplicated across corners of a face. Each retains the mask of corners where it is realized. XXIV minimum counts are checked per corner. For an ordered pair of corners with at least one minimum, write $r=|A\cup B|-k$. For values count common nonroot vertices. For ancestry every shared path must lie in the root component of the intersection, using labels available at both corners. Even allowing edges just by the XOR label in the common clade list gives an upper bound on the number shared. This relaxation and taking the best possible originating corner for a multiply realized minimum only weaken the lower bound. No claim of compatible spanning trees is needed. A separate actual program certifies attainment.

For two minima cap the recorded lower bound at six. For a minimum and a longer set cap at four. To find all cases below four, at most two nonterminal vertices of the minimum can be missing from the longer set. Index each minimum with two nonterminals removed and probe the longer sets with three removed. The three terminals and root are present in every set. An XOR hash only brings candidates together, then literal sorted intersection and connectivity are checked. Coincident hashes therefore cannot suppress a candidate.

Fix the mask of $a$ longer visits. For each minimum position take the maximum bound against the three other requests, minimize over its possible sets, then maximize over minimum positions. Call this $r_0$. Some pair in the tour must have union size at least $k+r_0$. Cold loads are at least that many. With $c$ spares the two arcs between that pair each require at least $(r_0-c)_+$ loads. Without retention their round trip requires at least $2r_0$ loads for equal minimum sizes or $2r_0-1$ against a longer set. When all four visits are longer use $k+1$ cold and zero periodic. Add $a$ to the priced loads.

There are three elementary refinements for value reuse.

* No minimum works at three corners. A cyclic tour with at most one longer visit must therefore have at least two unretained loads. One change of a single item in a period could only alternate a fixed smaller set with that set plus one item.
* One unretained change on a line of four minimum visits would require a cut with a constant set on either side. Check the two required corner masks.
* With exactly one longer visit, a union of size $k+1$ must contain two distinct minima. Enumerate such unions by deleting one nonterminal from each minimum and joining identical remainders. Try all contained minima at their legal corners and check connectivity at the missing corner. If no such choice pays just $k+1$ cold loads, increase the lower bound by one.

The minimum of those bounds over all sixteen masks matches an explicit price on every face, fee, capacity and reuse law. The witness pool also includes the common XXIII tree and a repeated minimum with a single added vertex on the other two corners. Compile every path against the actual corner and reprice the gaps by the XXV retention recurrence. The archive retains all corner-set counts, bound profiles, tight small-union counts and witness indices. It does not count all optimal orderings of edges within trees.

## Actions and angles

[Target machine](twentysix/targets.py) · [Transitions](../artifacts/campaign26/targets.json) · [Attachment test](twentysix/angles.py) · [Errors](../artifacts/campaign26/angles.json)

Start with all 264 possible sources. Take a word as legal if at least one starting point admits the entire word. Maintain the set of possible current vertices and the composed action. The transition takes the union of matching outgoing endpoints and updates the common product via the checked 150 links. Empty successor set goes to a permanent error. The observable result of stopping is that error or one of the 51 distinct actions on 2,450 messages. This is existential validation. A guarantee for a particular concealed physical source would require a different specification.

| External edit reveals | Reachable states including initial and error | Minimal |
|---|---:|---:|
| Action alone | 136 | 136 |
| Destination and action | 1,058 | 1,058 |
| Both endpoints and action | 1,058 | 1,058 |

Partition first by the 52 outputs. A single transition refinement already separates every reachable state. The earlier product subgroup, action table and all message applications are replayed. A public source permits 1,056 source-current combinations before minimization. An address or a message payload is charged separately. The [closed exchange test](campaign26_digits.md#impose-legal-returns) uses an explicit choice of channel labelling on the same components.

The fresh attachment experiment uses blocks of 2,4,4,6 leaves. Use even indices of twelve six-leaf shapes to train and odd indices to test. Record the canonical-path disagreement, usage counts for the removed and inserted clades and the old squared-angle threshold $97/1000$. Within each attachment predict mandatory change by majority in the exact cell, ties and unseen cells defaulting to zero. A third solve on the intersection graph decides whether a common optimizer exists even across ties. Exclude price differences from prediction.

| Edited attachment | Held price ties | XXIV local rule errors | New errors |
|---|---:|---:|---:|
| Root | 6,133 | 0 | 0 |
| First four-leaf block | 5,611 | 26 | 64 |
| Second four-leaf block | 4,077 | 158 | 113 |

Thus conditioning helps only one local transfer. The [XXV controls](../artifacts/campaign25/angles.json) retain the earlier reversal and individual failure lists. The new archive retains the prior counts and every new disagreement.

## Transported replacements

[Program](twentysix/transport.py) · [Results](../artifacts/campaign26/transport.json)

Use the fixed XXV coordinate convention, same edges, quotient pivots, marked section and greedy prefix. For each common deletion 6, 13 or 14, record a functional by its bits on the anchors and ordered two-dimensional defects. A coordinate contributes a fixed binary signature. Breadth-first XOR addition gives a shortest representative per signature in raw coordinate weight. Every valid functional vanishes on the anchors and is nonzero on each defect. Over the binary field a pair is independent there exactly when the two letters differ. Scan by sum of weights. A missing pair is certified only after exhaustion of the generated signatures. The memory limits were never reached in the final run. All winners are mapped back through the inverse frame equations at every vertex.

The earlier 1,675 feasible deletions give 345 individual cases on these three common positions. Costs two through five occur 40, 156, 130 and 19 times. Pooling codes for each repeated host and edge mask in the same ambient coordinate ordering gives 60 joint tests. **Eleven are impossible.** The 49 feasible costs, in increasing order two through nine, have counts 1, 7, 16, 16, 2, 4, 1, 2. A change to the coordinate identification changes the price problem.

## Signed lifts and common corrections

[Shears](twentysix/lifts.py) · [Trial records](../artifacts/campaign26/lifts.json) · [Common solver](twentysix/paired.cpp) · [Two-sided verification](twentysix/paired.py) · [Frontiers](../artifacts/campaign26/paired.json)

In each of the three normalized trial-186 families, among even shear parameters modulo four only $(0,0)$ gives entries in $\{0,1,-1\}$. Every indefinitely continuing signed lift has a signed reduction modulo four. Signed entries are distinct there, so all actual entries are forced to be those of the original witness. Replay verifies the integral equations, every even parameter through modulus 64 and the trial-61 duals. This fixes the normalized lifts even though the unrestricted two-parameter families continue.

For the 48 paired cuts keep the twelve universal-support obstructions. In the relaxed model an instruction names a column, position and sign. It writes $\pm256$ at that address on exactly the frames where it is present. Price one per instruction and one physical write per participating frame. A rank deficiency is a lower bound on remaining writes at that frame. At a fixed instruction cap search by increasing total writes, testing ternary column ranks after each step. A column correction can improve each participating rank by at most one. A remaining allowance equal to total deficiency requires an improvement on every touched frame. Opposite signs on a repeated address cancel, and two like signs equal the other sign modulo three. Thus one instruction per address suffices for minimum prices. The inverse verification works modulo $256\cdot81$ and checks the old binary inverse.

The old 62 instructions cost 348 writes. At that minimum instruction count **188 writes suffice and are necessary**. Minimizing writes first gives **154 writes in 85 instructions**. The unrestricted per-frame rank sum is 147. Seven cuts cost exactly one additional write apiece. Further instruction counts cannot improve the result once the rank sum is reached or any longer code would already exceed the incumbent write budget. Counts sum independent cut costs. The archive supplies the intermediate trade-offs too.
