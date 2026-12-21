# Campaign XXVIII · Paying once and reusing a choice

[Register](campaign28.md) · [Earlier geometry](campaign27_geometry.md) · [Protocols](twentyeight/protocol.md)

## A raw coordinate can serve several classes

[Coordinate search](twentyeight/transport.cpp) · [Minimum covers and quotient replay](twentyeight/transport.py) · [All eleven purchases](../artifacts/campaign28/transport.json)

Install the coordinates before learning the deletion context within an address. Form each pair of binary linear forms from this common support. A context accepts the pair precisely when the two signatures and their XOR pass its tests. Retain the 345 individual and 49 joint successes.

For the other eleven addresses, remove duplicate columns of the signature map and project injectively onto independent coordinates. For a support $S$ collect all contexts covered by a pair using a subset of $S$. Inherit those covered on a proper subset. For pairs using all of $S$, each coordinate is absent from exactly one of the three forms $a,b,a+b$. Order the three by naming the form missing the first coordinate, then the form missing the first coordinate present in that first form. Enumerating the remaining memberships tests the whole support. Stop at the first successful cardinality but keep every successful support at that size. For each, reconstruct the raw forms and solve exact set cover by branching on the first uncovered context. Replay the assigned pair in each original quotient.

| Objective in the order optimized | Total supports | Total classes | Sum of fixed address widths over eleven problems |
|---|---:|---:|---:|
| XXVII classes first, supports separately | 92 | 25 | 13 |
| XXVIII union of coordinates first, then classes | 53 | 30 | 16 |

The two support columns use their stated accounting rules. The 39-unit difference is the change from purchasing separate occurrences to optimizing shared coordinates. It does not measure the improvement over the union of an already installed XXVII library. The largest class change is two to five at one address. Width here is the ceiling of the binary logarithm per address. There is no assumption of uniform traffic.

## A common selector library

[Physical lists](twentyeight/paired.py) · [Local enumeration](twentyeight/install.inc) · [Dynamic program](../artifacts/campaign28/paired.json) · [Exact prices](../artifacts/campaign28/lifts.json)

A full write changes every eligible frame. Restricting it to a proper nonempty subset uses a selector, identified by its **actual eight-bit frame mask**. The same mask is reusable even across different eligible sets. Charge $x$ once per installed mask and $y$ for every use, both nonnegative. The base bill is instructions plus individual frame writes. Optimize the sum over all 48 cuts. There is no shared memory cap or probability distribution.

For a cut let $D$ be the sum of its eight rank deficiencies modulo three. Each write repairs at most one unit in one frame. At a bill strictly below the best unselected plan, at most three instructions remain after reserving $D$ writes. A plan with the same base as the unselected plan cannot improve any of these prices. Enumerate sorted tuples of actual masks. A frame touched once must become invertible under that operation alone. For repeated frames test the combined columns. Three instructions leave exactly $D$ writes, so no frame can be touched more often than its deficiency. There is at most one deficiency of two. This avoids exploring long sequences of equivalent edits at the difficult cut. For each price and multiset of selectors one witness suffices. Reconstruct the signed updates of size 256, verify eligibility, invert modulo $256\cdot81$ and compare with the original binary inverse modulo 256. The earlier trial 186 and the 12 strict obstructions are replayed as controls.

Within a cut remove a plan dominated in base, uses and inclusion of the selector set. Globally, remove mask $i$ in favor of $j$ only if **every** option using $i$ can be replaced at that cut using a subset of its other masks plus $j$, without increasing base or uses. Applying this substitution at every affected cut cannot enlarge the installation. There are 91 such eliminations and 17 remaining masks. During the search retain the total installations, uses and the installed masks that occur at a future cut. Minimize base at each such state and store a path. Forgetting an expired mask never permits a later free use.

There are **37 nondominated triples** $(a,h,b)$ of installations, uses and base. The minimum is $\min(b+ax+hy)$. Intersect pairs of equality boundaries with one another and the axes, retaining only rational points satisfying all comparisons for that plan. The [price file](../artifacts/campaign28/lifts.json) lists 15 vertices with all tying nondominated triples. The reduction preserves prices and one witness per retained triple. It does not count all physical programs tied at a free price.

* At zero fees the smallest library attaining 209 has **14 masks, 24 uses, 62 instructions and 147 writes**.
* With installation free the previous envelope is $\min(209+24y,227+6y,239)$. All earlier cut prices and the archived tie indices are checked.
* With uses free the envelope is $\min(209+14x,217+6x,225+2x,229+x,239)$. The changes occur at 1, 2, 4 and 10. A single mask used eight times can save ten units before installation.
* At $x=1,y=1/2$ seven triples tie at $463/2$. Optimizing each cut separately would lose the installation comparison.

## Which insertion is known at initialization?

[Static transition construction](twentyeight/fold.py) · [All ordered pairs](../artifacts/campaign28/fold.json) · [Shared signal partitions](twentyeight/dispatch.py)

Allow the original hidden two-insertion horizon with a possible refill for two more. An early signal can name the first two bits $b,c$ in order. The bits themselves are seen at their transitions. Keep current queries legal at every stage and forbid a counter bit. Distinguish two reset guarantees.

**Arbitrary future refills.** After the first two steps two distinct masks have a separating suffix of length at most three. Hence histories initialized together must have the same $x\lor b\lor c$. Within each resulting group of at most four, enumerate all partitions requiring common answers before the first and after the first insertion. The fewest blocks is a lower bound. In all 81 cases it is attained by a partition whose images under $b$ each lie in one block. Initialize to the block of $x$. On $b$ use that common successor. On any other letter use the block of the updated largest member. The saved groups determine all answers by intersection. Replay both steps from every start. The block reached has largest member exactly the updated mask, and every later update preserves this property.

Distinct bits take **229–247** states. Repeated bits take **323–326**, reproducing the nine singleton widths. The overall worst width 326 already follows by naming just the first bit in nine ways. With fewer signals some two repeated words share a class. A merge then needs equality after either repeated insertion, forcing initial equality. Disclosure only after the first insertion also needs 512 initial states, since any initial merge would have to survive every repeated word.

**At most one refill.** Only two arbitrary further steps are guaranteed after the pair. The 103 compatible unequal pairs from XXVI must now be allowed. Pull back every maximal compatible final class under $x\mapsto x\lor b\lor c$. Split any failing set by dropping one member of a minimal obstruction at time zero or one. Minimum cover by the resulting admissible subsets bounds the initial width, relaxing the requirement of one static successor table. The bounds are **207–244** for different letters and **292–314** for repeats. Six distinct-letter cases meet the construction, with gaps up to 31 elsewhere. The worst width for nine signals is in **314–326**. For eight or fewer signals, intersect the possible merging edges for two repeated words. At most 44 survive, so at least 468 states are needed. A late signal still requires 512 since the first insertion can be followed by three arbitrary ones if the second letter is unrestricted.

The [dispatch task](../artifacts/campaign28/dispatch.json) includes a genuine empty event. Its class prevents *any* initial merge, since a separating suffix remains possible after doing nothing. Recompute the threshold ties on the 512 masks. Two, four and five signal values are still necessary for the two individual and the combined threshold targets. Even ten values leave worst width 512. The partition table also minimizes the event-weighted sum of widths at each alphabet size.

## Physical source predicates

[Trusted first actions](twentyeight/targets.py) · [Partitions and residual states](../artifacts/campaign28/targets.json)

Replay the source classes of the [264-vertex, 528-transition model](campaign27_geometry.md#physical-validation-at-every-possible-original-source). With no source promise no first step is universally legal. For action letters, among the 25 outgoing-set classes each trusted letter can leave one, two or three different residuals. Eight letters attain three. Three late values are necessary and sufficient. A single three-coloring of the classes also works without adapting the predicate to the observed letter. Starting after that trusted letter, 101 residual states including the sink are reachable. For the two richer letter models the letter alone identifies the residual, with 1,057 reachable states including rejection.

If the controller may *select* a legal first letter, partition the sources into blocks, each assigned a common letter and at most $k$ distinct successors. Recursion over the first unassigned class gives 25, 14 and 11 early blocks for $k=1,2,3$ on the action alphabet. This tradeoff buys control of the first letter. It does not justify using 11 early blocks under an external first action.

## Avoiding two labels

[Holdout](twentyeight/angles.py) · [Tied supports](twentyeight/angles.cpp) · [Counterexamples](../artifacts/campaign28/angles.json)

Use ordered six-leaf shapes 24–35, both changed leaf pairs and three attachments. The short terminal bank required cycling through its first twelve entries before the first score, recorded in the protocol. Preserve the earlier 175 forced changes. At equal price on the two graphs, solve again on their common labels. Intersect mandatory labels across tied alternatives and take their union across required children.

| Attachment | Ties with a common optimum | No common optimum, detected by a mandatory label | Missed by individual tests |
|---|---:|---:|---:|
| Two local changes | 19,023 | 1,317 | 8 |
| Root and first local | 21,664 | 274 | 0 |
| Root and second local | 25,219 | 219 | 0 |

All eight misses cost one additional operation on the intersection. Each changed label can be avoided separately. Joint avoidance fails. The opposite error is impossible because an optimum using only common labels avoids every changed label simultaneously.

## Trees may change between periods

[Periodic potential](twentyeight/rotations.py) · [All 192 periodic certificates](../artifacts/campaign28/rotations.json) · [Fixed-tour witnesses](campaign27_geometry.md#the-rotation-prices-extend-to-arbitrary-lengths)

Replay all 384 cold and periodic bounds. Now allow a different trimmed Steiner tree on every visit in the repeated four-corner order. Let the minimum demand size be $k$ and record each excess clipped at two. Use the XXVI overlap table for pairs of excess zero and at most one. For a minimum demand and one with excess $v$, let $k+q$ be their minimum possible union size. With no spare retention, the symmetric difference is at least $2q-v$. Over any interval the sum of successive symmetric differences dominates this distance. Around a cycle it equals twice the number of loads. At excess at least two the difference from a minimum has size at least two.

With capacity $k+s$ the intervening loads must be at least $\max(0,q-s)$, since the first cache holds at most $k+s$ keys. At capacity $k+1$ an excess of two is illegal. At $k+2$ a full trimmed ancestry tree and a minimum one require at least one load in either direction by the earlier strict containment argument. Bare values have no such guarantee. For two positive excesses use zero as a safe interval lower bound.

Keep the last two or three clipped excesses and the intervening charges. Require all suffix inequalities when appending one visit. Charges larger than the maximum pair demand may be clipped to it without invalidating an inequality. This gives a finite relaxation containing each periodic trace. If $G$ is the attained fixed-tour price, use edge weight four times visit cost less $G$, doubling throughout for symmetric differences. Relax integer potentials until every edge has nonnegative reduced weight. Then every cycle has mean cost at least $G/4$. The check succeeds with two remembered visits on 188 cases and three on the other four. Repeating the corresponding XXVI witnesses attains the bounds with the actual retained keys. **Changing trees between periods saves nothing in these 192 cases.**
