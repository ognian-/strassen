# Campaign XXVII · Reusing a path or a decision

[Register](campaign27.md) · [Earlier tree bounds](campaign26_geometry.md) · [Restoration and physical returns](campaign27_digits.md)

## The rotation prices extend to arbitrary lengths

[Lower bounds and witness check](twentyseven/rotations.py) · [All 384 cases](../artifacts/campaign27/rotations.json)

Allow a second extra edge at a single corner. In fact **no number of additional edges improves any of the 384 minima** for the same tree model. Keep the four visits, normalization, two key laws, load prices $f=1,2$ and capacity conventions in [XXVI](campaign26_geometry.md#four-visits-with-all-tied-trees). The result uses the previous two enumerated layers of 104,040 minimum and 21,141,472 extra sets. The new checker replays the upper programs and prices. There is no need to enumerate the larger layer.

Remove any nonterminal leaf. This reduces the extra-edge charge and can only reduce the demand and the load cost. For a trimmed tree at corner $i$ let $d_i$ be the excess over the minimum $k$. Its demand has size $k+d_i$. The only new problem has $d=\max d_i\ge2$.

* On a cold tour even the largest tree alone forces at least $f(k+2)+2$ including its excess. For ancestry keys and at least one smaller tree, the union has at least $k+d+1$ keys. Otherwise all the smaller tree's rooted paths are present in the larger. They include the paths to all terminals. Every edge in a trimmed tree lies on one such path, so strict containment is impossible. When all four have the largest size, the excess alone is at least eight. Either way the ancestry bound is at least $f(k+3)+2$.
* Periodically, without spare retention, the load count is at least the largest size minus the smallest. With minimum excess zero this gives at least $2+2f$ including excess. With positive minimum excess the bill is already at least four.
* Capacity $k+1$ is infeasible. At $k+2$ the largest feasible tree fills the cache. For values the excess alone suffices against the previous periodic minima of zero or one. For ancestry a smaller tree requires a key outside the full tree. On the way back at least one displaced key must also be loaded. This costs at least $2+2f$. Without a smaller tree all four excesses equal two.

The bounds match or exceed the earlier attained prices on every face. The argument uses complete path keys. Applying the strict-containment step to bare values would be unjustified.

## A tied optimum can be tested on one side

[Mandatory-label calculation](twentyseven/angles.cpp) · [Held edits](twentyseven/angles.py) · [Results](../artifacts/campaign27/angles.json)

Suppose two unit-weight clade graphs differ by deleting a label $l$ and inserting a label $r$, and suppose their optimum prices agree. A common optimal tree exists exactly when some left optimum avoids $l$. That tree uses only shared labels and is already optimal on the right. Thus a forced change is exactly membership of $l$ in the **intersection of the supports of all left optima**. Equivalently test $r$ on the right.

Calculate this set without a third optimization on the graph intersection. In each optimal Steiner subproblem take the union of mandatory labels for the children of a split, or add the current edge label for a move. Intersect across all equal-cost alternatives. Base sets are empty. This follows by induction on cost and terminal count. A child's choices can be combined independently on a tied split since any repeated edge reducing the total would contradict optimality. This is a structural rule motivated by the two opposite XXVI errors. It requires the optimized dynamic program and known price equality.

The earlier unordered generator has only six six-leaf shapes, despite the old reference to twelve. For indices 12 through 23 use the 42 **ordered** binary shapes in increasing left-size recursion. Exchange the four-leaf blocks and leaves 1 and 12. Check that the input clade sets are new. Hold out each attachment separately, use the fixed $97/1000$ angle rule as comparator and independently solve the intersection graph for the actual answer. No fresh labels enter the rule.

| Attachment | Tied prices | Forced changes | Old false alarms | Old missed changes | Mandatory-label errors |
|---|---:|---:|---:|---:|---:|
| Root | 29,026 | 0 | 0 | 0 | 0 |
| First local | 25,112 | 106 | 304 | 48 | 0 |
| Second local | 24,734 | 69 | 22 | 57 | 0 |

The XXVI local error totals under the earlier fit were 26 to 64 and 158 to 113. Both directions of error persist for the geometric indicator here. A canonical program that uses a deleted label may have a tied replacement avoiding it.

## Physical validation at every possible original source

[Source partitions](twentyseven/targets.py) · [Transitions and final actions](../artifacts/campaign27/targets.json)

Replay the earlier 264 vertices, 528 directed physical transitions, action products and existential recognizers with 136 or 1,058 states. Now a public class specifies a set of possible **original** vertices. A word must be legal from every member, with its pending message action as output. The rejecting sink counts. Invalid letters are implicit arcs to the sink. Start from any disclosed class. For each original source retain its possible endpoints, and require each set to remain nonempty at every letter. A superset obligation is redundant. Here the transition table is deterministic at each vertex and letter. Refine first by output and then by labelled successor blocks until stable.

| Alphabet and source disclosure | Values | Address bits | Classes admitting a first step | Minimal states including sink |
|---|---:|---:|---:|---:|
| Action, none | 1 | 0 | 0 | 2 |
| Action, first or second component alone | 68 | 7 | 4 | 6 |
| Action, outgoing action set | 25 | 5 | 25 | 101 |
| Action, exact | 264 | 9 | 264 | 101 |
| Target and action, none | 1 | 0 | 0 | 2 |
| Target and action, exact | 264 | 9 | 264 | 1,057 |
| Both endpoints and action, exact | 264 | 9 | 264 | 1,057 |

For action-only words the outgoing partition stabilizes immediately under successor refinement. Thus 25 values preserve every source's full language. Fewer values must conflate two different one-step domains if every legal word must be preserved. In contrast a two-state universal validator with no disclosure rejects every nonempty word. Both explicit endpoint alphabets have 264 distinct first-step domains.

## A partial signal before the first question

[Threshold and partition solver](twentyseven/dispatch.py) · [Masks, whole intersections and ties](../artifacts/campaign27/dispatch.json)

Signal one of a partition of ten events, the empty edit and the nine possible OR insertions. The starting mask is known. A final decision is made with the full edit, disclosed after two threshold answers or at the end of a shorter query budget. For a signal class list its distinct resulting masks. A consecutive price interval is valid if, **for every resulting mask**, its 25-cell optimum sets over that interval have nonempty intersection. Distinct edits may receive different decisions on final disclosure. Take maximal valid intervals from left to right. Extending an earlier interval removes a prefix of subsequent intervals and cannot increase their number, proving optimality. A depth $d\le2$ suffices precisely if at most $2^d$ intervals are needed.

Replay all 512 masks including the old timing ties. At 504 there is no gap to restore. For each remaining demand test all 1,023 nonempty event subsets and partition by fixing the class containing the first remaining event. The signal is shared across starting masks.

| Target depth | Starting masks | Admissible event subsets | Least signal values | Optimal partitions |
|---|---|---:|---:|---:|
| Two | 254, 375, 471, 477, 502 | 356 | 2 | 16 |
| One | 447, 495, 507 | 130 | 4 | 1 |
| Both requirements | All eight | 51 | 5 | 2 |

For example encode event zero by the low bit and insertion $i$ by bit $i+1$. The partition 701, 322 works for all five adaptive gains. The combined optimum 533, 322, 8, 32, 128 takes three fixed bits. This prices the signal separately from the number of threshold questions.

## A hidden optional reset

[Fixed machines](twentyseven/fold.py) · [Transitions and answers](../artifacts/campaign27/fold.json)

Start with the hidden two-insertion horizon, with a possible refill for two more. Availability is hidden and the controller has no counter bit. The lower bound only requires the legal possibility of four insertions. The construction also works for arbitrary subsequent refills. A public signal names a class containing the **first** insertion. The exact insertion is available at its transition. Questions can also be posed before it. With an early signal choose the initialization and table for that class. A late signal first becomes available after initialization. Report width separately from the signal, which remains public. Keep the 273 and 482 machines without reset, the 103 distance-three pairs and the earlier synthetic joint-action failures by replay.

For two initial masks $x,y$ to share a state, every possible first insertion $b$ in their class must have $x\lor b=y\lor b$. Otherwise the old distance bound gives a separating continuation of at most three more insertions. Two distinct bits in the class force $x=y$. The same follows if the signal arrives after initialization. With a singleton early class only the pairs $x,x\lor b$ with $x$ missing $b$ can merge. Merge exactly those pairs with common answers at every current price. Use the member containing $b$ as the transition representative. The first update reaches the right class from both members and all later masks contain $b$, so the same table works forever.

The nine widths in bit order are **323, 325, 326, 323, 326, 323, 326, 324, 325**. Thus eight or fewer signals still need 512 states in the worst case. Nine early signals, costing four fixed bits, suffice for 326. Late disclosure costs 512 at every alphabet size. This is a different timing requirement from the threshold experiment.

## Addressing transported replacements

[Signature enumeration](twentyseven/transport.py) · [Two forms and their sum](twentyseven/transport.cpp) · [Assignments](../artifacts/campaign27/transport.json)

Replay the 345 individual inverses and the 49 joint successes. For each of the eleven failures keep every deletion and raw coordinate fixed. A binary form's signature records its values on the union of the local test vectors. Breadth-first addition of single coordinates finds a minimum-support representative of every attainable signature. Evaluate the admissibility mask on all contexts for the form, and for each pair intersect the masks for the two forms and their sum. Compress by independent signature coordinates, so simultaneous addition remains XOR. Keep the cheapest pair per exact coverage mask. Optimize the number of classes first and the sum of their two raw support sizes second. A cheapest-superset recurrence tests two classes, then a cover recurrence handles the rest. Assign overlapping contexts to their earliest class and replay the original quotient inverse separately in each context.

Nine failures require two classes, one requires three and one four. The latter two occur at mask 170880, deletions 13 and 6 respectively. Total purchased support is 92. A single bit works on the nine, and two bits suffice throughout. These are separate designs for the eleven settings.

## Selective frame writes

[Address search](twentyseven/selector.cpp) · [Integral verifier](twentyseven/paired.py) · [Envelope](../artifacts/campaign27/lifts.json) · [Edits](../artifacts/campaign27/paired.json)

Keep the 48 paired cuts. A move adds a signed 256 at one present column-position address. A nonempty proper subset of the eligible frames costs an extra $s\ge0$. Every instruction and every actual write costs one. The earlier unselected controls retain the 12 strict obstructions, 188 writes at minimum instruction count and 154 writes without an instruction cap.

At a node let $D$ be the sum of ternary rank deficiencies. The number of further instructions is at most remaining bill minus $D$ when searching at a fixed selector count. A deficiency equal to that instruction allowance forces participation. Each touched frame spends one write and can improve its deficiency by at most one. A chosen deficient frame must eventually be touched, and additions commute, so choose a move touching it first. Enumerate both signs and every permitted submask, charging all lost rank progress. Search increasing bills below the best solution with fewer selectors. Check the resulting inverses modulo $256\cdot81$ and the earlier lifts modulo 256.

With selectors the sum of rank deficiencies **147** is attained together with **62 instructions**. For cuts where the raw bound $D+\max d_i$ is missed by one, the largest deficiency is one. A single successful instruction could omit every frame with zero deficiency and would then meet that bound, which the search excludes. This proves the instruction lower bound here too. The minimum total charge is
$$
 \min\{209+24s,\quad233+6(s-1),\quad239\}.
$$
The three intercepts are 209, 227 and 239. Ties occur at one and two. The ability to select frames eliminates seven unavoidable writes in the earlier unrestricted-length model. Its operational price depends on where the selector is charged.
