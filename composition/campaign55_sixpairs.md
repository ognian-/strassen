# LV · Walk 19 at six releases

[Baseline and model](campaign54_release.md) · [Plan](campaign55_plan.md)

## Before the larger search

Measure distance by missing actual pairs from the same 132 catalogued lists. My prediction is that six releases will give additional 15-product presentations but still leave an addition penalty against the four best retained 16-product programs. Repeat the score as executed XORs, with output transposition. Test a new resource charge on both sides. Take the live values between formation and last use, excluding source coordinates and final output coordinates. Report the exact scope of any peak statement, including how operands and overwritten registers are counted. Use the 48 nearest repairs and the old witness as controls. A lower price of one witness does not bound the best possible price across all programs.

## The sixth release helps the unshared score only

For walk 19 axis zero over $\mathbb F_2$, retaining any seven actual $(y,z)$ pairs from a catalogue entry, exactly **184** unordered 15-product presentations exist. The earlier 48 all reappear. The $136$ others reduce the best unshared addition score by seven but leave the best shared score unchanged. At peak three registers the minimum executed XOR counts are **41 versus 35** for those 15 products versus the retained 16-product problem. Only the latter attains its minimum with two registers.

| Catalogue distance | Lists | Best unshared | Best disjoint | Best shared | Shared winners |
|---|---:|---:|---:|---:|---:|
| 5 | 48 | 52 | 34 | 34 | 2 |
| 6 | 136 | 45 | 34 | 34 | 3 |
| 0, sixteen products | 242,172 | 34 | 27 | 27 | 4 |

The last row uses the [retained classification](campaign54_release.md) and repeats its four best presentations. LIV's unrestricted sixteen-product minimum in relative dimension three is also 27. I make no completeness claim about sixteen products at higher relative dimension. The old fifteen-product witness at distance seven stays outside the test.

[Rank constraints](fiftyfive/_sixlabels.py) · [Enumeration](fiftyfive/sixpairs.py) · [Peak checks](fiftyfive/_peakcheck.py) · [Register search](fiftyfive/_twopeak.cpp) · [Archive](../artifacts/campaign55/sixpairs.json) · [Tests](../test_composition55_sixpairs.py)

### Why the columns are independent even at six releases

Represent a term by $x$ and its column $yz^t$. Let $B$ be the span of seven retained columns in one starting 13-space $A$. Let $\rho$ be the original first-factor rank on the six omissions. The old undeleted slices have rank $\rho$ modulo $B$ and the remaining slice adds one. For the span $W$ of the proposed solution,
$$
 15\ge\dim W\ge 7+\rho+4
$$
by the [LIV exclusion of three extra dimensions](campaign54_release.md#three-extra-dimensions-force-sixteen-products). Enumerating the $\binom{13}6$ choices on all 132 lists and identifying actual subspaces leaves 499 distinct $B$ with $\rho=4$ and three with $\rho=3$. The latter three need another test.

On those three, if $\dim W\le14$, choose seven independent new columns modulo $B$, extending within the proposed span if necessary. (The bound above already gives at least seven.) Write four independent target slices modulo $B$ on these columns. Each of the 15 nonzero combinations must read at least the minimum matrix rank in its target coset, computed on all 128 representatives. The lower bounds are
$$
 (2,3,3,3,4,3,4,3,3,4,5,3,5,5,4).
$$
They sum to 54. A coefficient label zero on one column would give a total at most $6\cdot8=48$. Among seven nonzero four-bit labels, **no multiset** satisfies the fifteen bounds. Thus all fifteen columns are independent in all cases. This rules out a hidden kernel that could otherwise permit extra first factors on dependent slices.

### Eight labels at once

Use the same rank tests on eight new columns. Each coefficient label has $\rho+1$ bits, is nonzero and determines the actual first factor by changing back from the target slice basis. To enumerate without permuting eight columns, insert the binary rows of the code one at a time. At each step select a new independent combination in a deterministic order favouring large lower bounds. Within each tie of all previously inserted bits place ones first. Check all newly determined combination weights and forbid all-zero columns at the end. Undo the basis change and sort. This visits every multiset satisfying the tests once, including repeats.

Of 8,729 surviving multisets, 8,546 fail the common-column test and another 14 fail on whole tuples. For each tight reading of weight at most three enumerate every rank-minimizing representative and its minimal decompositions. These are obtained by bases on the matrix image, giving $1,3,28$ unordered decompositions at ranks $1,2,3$. Permit all permutations. Intersect the permitted column cosets separately, then join full tuples at shared positions. The remaining 169 codes can leave zero, one, two or three columns unassigned.

For **every** reading subtract the assigned columns. The residue modulo $B$ must depend only on the subset of unassigned columns seen there and have minimum rank at most its size. This eliminates every three-column gap. All surviving bounds are tight. The only two-column gaps still possible have equal labels, so use the minimal decompositions again. Lift each resulting column through all its rank-one representatives. Solve for the retained terms in every basis of rank-one points of $B$. Each such basis extends to a catalogue basis by LIV. Recheck actual distances, nonzero factors, full columns and every target cell. This overcomes the ambiguity between *having* a rank-one point in the intersection and *using* that pair in the presentation.

### An extra register can change the winner

Use separate binary XOR circuits, two-input products and the LIV transpose on the output leg. Copies and fanout are free. Every gate including each product needs a destination register at birth, allowed to overwrite either last-use operand. Source bits are always available. The final eight output accumulators can be updated immediately from a produced value and are reserved exclusively for their own output. All other live intermediates cost one each. The transpose makes the executed XOR count the shared score plus the number of products minus eight, by counting incoming contributions to each active node.

For each of the five score-34 lists enumerate **all** minimal input circuits. A minimal circuit has no repeated value, and every demanded non-unit value costs one gate. Close under available demanded sums while branching on the remaining intermediate values. The last intermediate must immediately enable some demand. Once the value set is known try all operand pairs for every gate, rejecting cycles. This puts back all order and dependency choices that the early closure ignored. Recomputation could only matter above the minimum score.

| List in archive | First-leg circuits | Second-leg circuits | Feasible at peak two even with immediate free product disposal |
|---:|---:|---:|---:|
| 0 | 4,428 | 13 | 0 |
| 4 | 984 | 13 | 0 |
| 42 | 4,428 | 103 | 0 |
| 48 | 984 | 103 | 0 |
| 57 | 3,536 | 103 | 0 |

For each of the 992,000 pairs retain only the two input programs and product dependencies. Give away all output work and storage after product birth. Independent weak components can run separately. Within each component the unexecuted node set determines the live cut of executed terms with an unexecuted consumer. Try every ready node if fewer than two earlier registers must survive its execution. Memoize failed sets. Even this relaxation fails throughout. In the reverse direction, explicit schedules including output propagation achieve 41 at peak three on both sides of the distance-five/six boundary and 35 at peak two for sixteen products. The archive's `physical` entries give list number, XOR count, peak, all three forward circuits, schedule of node indices and physical destinations. The node order before scheduling is input gates, products, then internal sums in reverse output traversal. Each list examined needs two simultaneous operands on at least one product.

With product price $p$ and live peak price $h\ge0$, compare $15p+41+3h$ with $16p+35+2h$. For $0\le h\le1$ these are the **exact minima** for the two specified families. A two-register competitor at fifteen products must spend at least 42 XORs, which cannot improve the first expression there. Thus at $p=6.5$ increasing $h$ from zero to one reverses the order. A retained sixteen-product list above the minimum would spend at least 36 XORs and still need a register, so cannot improve the second expression in this range. The sixth release changes neither side. At $h>1$ the exact price of a two-register fifteen-product repair remains open. Paying for peak alone never removes the six-XOR advantage of the retained sixteen when products are free.

**Connection and reverse test.** The rank tests are the local information from one query. A common representative at each named position is stronger, and the 14 failed tuple tests witness a further loss even after intersecting single-coordinate answers. The register calculation reverses this information flow. Forget all future output obligations as a lower bound, then put the actual output obligations back on the constructive side. Any peak-two minimum-score fifteen-product schedule would already pass the easier input test. This gives a concrete test of which projected failures can safely reject a physical search state.
