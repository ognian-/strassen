# Campaign VII · From parsimony to Walsh circuits and back

**18 December 2026** · [Main report and replay](campaign7.md) · [Pilot and definitions](campaign7_plan.md) · [VI circuit controls](campaign6_walsh.md)

**Shared paths change which geometry wins.** At eight points, selecting placements by distance to a nearby output or the centre found an optimum in 19 of 21 held-out shapes. Selecting by distance to the centre alone succeeded in 13. At sixteen points, the same heuristic gave useful rankings, but a lower bound excludes the target on every tested family. The reverse direction [prices matrix circuits by ternary parsimony](campaign7.md#signed-forest-experiment).

We use the ordered unnormalized Sylvester matrix $H_n(i,j)=(-1)^{\operatorname{popcount}(i\mathbin{\&}j)}$. Sign and permutation wiring are free. Binary addition, subtraction and each power-of-two scale cost one. A **core** may return $H_n/2$. The full program charges restoration on every output. The two targets were 19 charged operations at eight points and 53 at sixteen, **before** restoration.

## 1. All eight-leaf shapes

Build $n-1$ signed sums on a rooted full binary tree. Halve its root once. A state records the signs changed relative to that centre, modulo simultaneous complementation. A transition adds or subtracts one saved subtree sum. It is legal exactly when the bits on its leaves are uniform. The centre has relative mask zero. The [pilot proof](campaign7_plan.md#1-two-trees-with-different-jobs) identifies individual distance with binary parsimony. Sharing arbitrary prefixes and allowing intermediate states gives an unweighted Steiner tree problem in the legal graph.

[The census](seven/trees.py) splits each leaf count into two positive parts and removes child swaps. The 23 shapes have 480 distinct translated output sets each. These come from 30 linear row spaces under column permutations and 16 cosets of each. Rooted shape automorphisms preserve the legal edges and permute the inputs. Transporting the column order and signs restores the ordered map. The 11,040 placements reduce to **1,950** exact subset solves. The [archive](../artifacts/campaign7/trees.json) lists prices in [placement order](seven/geometry.py), score histograms and 242 schedules, one per optimal orbit of each shape.

| Minimum changes | Number of shapes | Additions with build | Core with halving | With eight restorations |
|---:|---:|---:|---:|---:|
| 12 | 1 | 19 | 20 | 28 |
| 13 | 4 | 20 | 21 | 29 |
| 14 | 12 | 21 | 22 | 30 |
| 15 | 6 | 22 | 23 | 31 |

Only the balanced tree reaches 12, at four placements. The threshold of 19 charged operations falls outside this entire model. The ordered programs include depth and peak live wires, ranging from 8 to 14 and 11 to 15 respectively across the selected schedules. The balanced witness has depth 8 and peak 13. These are measurements of actual schedules. We did not minimize either quantity over alternative tracebacks.

### Transfer of the pilot scores

For target set $T=z+C$, sum $d(0,x)$ over $x\in T$ for the individual score. For the neighbour score replace each summand by the smaller of $d(0,x)$ and the distance to the nearest other terminal. Keep **all** minimizers of each score. Regret is the extra number of changes relative to the shape optimum.

| Held-out criterion | Individual | Neighbour |
|---|---:|---:|
| Shapes with an optimum in the shortlist | 13 / 21 | 19 / 21 |
| Shapes where all shortlisted placements are optimal | 3 / 21 | 9 / 21 |
| Optimal placements among tied minima | 162 / 826 | 192 / 428 |
| Sum of regrets over all tied minima | 1,252 | 264 |
| Worst regret | 3 | 2 |

The balanced and comb pilots reproduce their earlier counts. They are excluded from this table. The neighbour misses are shapes 2 and 5 in zero-based archive order. All four ties on shape 2 are one change too expensive. All eight on shape 5 are two too expensive. A locally cheap neighbour may belong to a component still far from the centre.

The Walsh correlation and direct coset accumulation agree for both kernels at every centre. For a known linear space, take the first unassigned pattern, sum once over its coset and write the result to all members. This linear-time control took 0.033 s against 0.320 s for the transforms. Exact Steiner solutions took 142 s in the [same run](../artifacts/campaign7/trees-seconds.json). The useful transfer here is the score. A transform has no demonstrated runtime advantage on these disjoint cosets.

## 2. A certified sixteen-point search

[The search](seven/dense.py) grafts two eight-leaf trees at a root. Use the balanced shape $B$, the first thirteen-change shape $R$ in census order and the comb $C$. Try $(B,B),(B,R),(R,R),(B,C)$. For each use natural column order, Gray order with entries 1 and 2 swapped, and one shuffled order from seed 709. Unmodified binary Gray encoding would only permute rows. Each family has 2,048 cosets. A translated target set determines the core problem up to signed output wiring.

For exact pair distances, calculate oriented distances on each half, including its whole-half flip. Sum the two child distances, then take the minimum over the two common orientations of the destination. This works because without a global complement the child moves are independent, and a global complement commutes with every permitted flip. The tests compare the result with the [independent path recurrence](parsimony.py).

### Upper bounds from connected paths

For each family take 64 centres per score, breaking ties by increasing centre mask, and 64 sampled without replacement using seed 707. Keep the union. Attach the nearest unreached terminal to any built state along a shortest legal path. Try both forward and reverse traversal priorities and keep the cheaper. Across 2,159 distinct family-centre choices, **4,318** circuits passed ordered dyadic replay and the involution test. The totals over each method's 768 selections are 57,042 core operations for neighbour, 58,310 for individual and 59,351 for random. These are heuristic costs.

| Graft | Natural order | Modified Gray | Shuffled |
|---|---:|---:|---:|
| Balanced, balanced | 65 | 65 | 82 |
| Balanced, runner-up | 68 | 67 | 81 |
| Runner-up, runner-up | 69 | 69 | 82 |
| Balanced, comb | 67 | 69 | 82 |

The best direct tree needs 64 additions, one halving and sixteen restorations. As a control, two eight-point half cores and sixteen butterfly additions give **56** before restoration and **72** after it. An ordinary four-stage butterfly gives 64 for the full map. The direct search did not improve either control.

### Lower bounds from a tour and a missing median

The 53-operation target leaves **37** changes after the fifteen input sums and one halving. We can test every centre independently of the heuristic. Let $D$ be the legal graph distance on the distinct terminals including the centre. If a connecting tree has $L$ edges, doubling them and shortcutting repeated vertices gives a terminal tour of length at most $2L$.

1. **Plain tour.** Remove the centre from any such tour. The remainder is a spanning path through the other terminals, costing at least their minimum spanning tree. The two removed edges cost at least the two cheapest distinct centre edges. A sum above 74 rules out **24,302** placements.
2. **Prescribed pair.** For any terminals $i,j$ start a depth-first traversal at $i$ and go straight to $j$ first. Retain intermediate terminals on the path on their later visits. Now the tour contains edge $ij$. More precisely, if $\ell_{ij}$ is the length of their path in the connecting tree, its tour length is at most $2L-\ell_{ij}+D_{ij}$. This accounts explicitly for shortcutting the initial path.
3. **Integer certificate.** Give vertex $a$ potential $g_a$ and edge $ab$ weight $8D_{ab}+g_a+g_b$. Delete $i$ as in step 1, add the forced $ij$ and the cheapest other edge at $i$, and subtract $2\sum_a g_a$. Each tour vertex has degree two, so this is a lower bound $b$ in eighths on the forced tour. [The generator](seven/tours.py) varies potentials using degree minus two. Each recorded potential vector suffices by itself. A bound $b>592$ excludes another **262** placements.
4. **Missing median.** If $b>584$, integrality gives a forced tour length of at least 74. At $L\le37$ the inequality in step 2 forces $\ell_{ij}=D_{ij}$. Three such tight pairs forming a triangle would require a vertex common to the three shortest-path intervals, since three paths in a tree have a median. For the remaining **12** placements no such vertex exists among the 32,768 legal states.

For example, the balanced natural-order case at centre 854 has tight terminals $0,854,22019$. The three certificate values are 592, 592 and 586. Equivalently, the minimum over states $x$ of twice the sum of distances from $x$ to those terminals is strictly greater than their perimeter. This last test depends on the geometry of the allowed states and cannot be recovered from a score at the centre alone.

The [report](../artifacts/campaign7/dense.json) gives first-pass lower histograms, potentials for the 274 refinements, selected costs and witnesses. The field `lower` is the plain bound including the sixteen initial operations. The [verifier](../test_composition7.py) recomputes every exclusion with Kruskal's algorithm instead of the generator's Prim search and tests medians by the sum-of-distances criterion. **All 24,576 placements require at least 54 core operations.** The gap to 65 remains open. This leaves other trees, column orders, multiple centres and arbitrary two-parent circuits open.

### Tensor powers and scales

Compose the saved core on disjoint digit positions. Every halving remains charged. For $N=n^h$, $hN/n$ cores give the scale $2^{-h}$. Pay $N$ additional scalings by $2^h$. All ordered coefficients and $H_N^2=NI$ are checked on exact dyadics.

| Core | $N$ | Additions | Halvings | Final scales | Total |
|---|---:|---:|---:|---:|---:|
| Eight | 8 | 19 | 1 | 8 | 28 |
| Eight | 64 | 304 | 16 | 64 | 384 |
| Eight | 512 | 3,648 | 192 | 512 | 4,352 |
| Sixteen | 16 | 64 | 1 | 16 | 81 |
| Sixteen | 256 | 2,048 | 32 | 256 | 2,336 |

With explicit output signs in the [EML lowering](six/yields.py), the eight-point witness has six output negations, 34 source operations and 945 EML gates. The sixteen-point witness has twelve negations, 93 source operations and 2,072 EML gates. These counts include restoring the scale.

## 3. What survives a local rotation?

### Labelled first steps

For each placement make a binary array $A$ whose rows are required outputs and whose columns are legal first neighbours $v$ of zero. Set $A_{xv}=1$ if $1+d(v,x)=d(0,x)$. Intersect the labelled move masks on every subset of rows. Boolean inclusion-exclusion on their sizes recovers exactly the histogram of column patterns. Keeping the masks themselves also retains which move has each pattern. The [geometry code](seven/geometry.py) checks this identity on every placement.

Compare the neighbour score with the Gram statistic $\operatorname{tr}((AA^\top)^2)$, preferring higher concentration for the latter. Within each shape compare every pair of placements of unequal true cost satisfying the specified matching rule. The output order is the representative column permutation for the row space, with the least centre of its coset.

| Matched data | Neighbour wins / losses / ties | Gram wins / losses / ties | Groups with different costs |
|---|---|---|---:|
| Sorted individual distances | 60,116 / 13,820 / 78,040 | 69,160 / 64,708 / 18,108 | 143 |
| Sorted (distance, row sum) pairs and sorted column sums | 544 / 64 / 20,460 | 1,920 / 1,328 / 17,820 | 56 |
| Labelled distances and both labelled margins | 64 / 0 / 12 | 64 / 0 / 12 | 13 |
| Labelled distances and full array | No unequal costs | No unequal costs | 0 |

The four matching rules leave 360,828, 92,316, 6,978 and 278 pairs respectively before discarding equal costs. All 278 pairs matching the full labelled data tie on price. This finite observation leaves open whether first steps suffice in general. Even at the level of labelled margins only 76 comparisons have unequal costs. At identical labelled margins on $((0,1),((2,3),((4,5),(6,7))))$, the two target sets $(16,31,35,44,69,74,118,121)$ and $(16,31,37,42,67,76,118,121)$ both score 19 and 72. They cost 14 and 15 changes. Retaining the labels still leaves a real ambiguity at the level of margins.

### Rotations, distances and Gamma angles

Use all 429 planar full parenthesizations of eight fixed leaves. Join trees by one move $((a,b),c)\leftrightarrow(a,(b,c))$. Transport to the census by sorting children by size and shape, carrying the leaf names to the column order. For the fixed placement use natural order with centre zero. The best cost permits reoptimization of all placements. Both choices represent the same ordered map with the corresponding wiring restored.

Of 1,287 undirected edges, 967 preserve the fixed cost, 913 preserve the optimized cost, and 681 preserve both. None preserves the labelled split polynomial. The degree-one term already records the multiplicity of each clade mask modulo complement. Yet **42** preserve the entire labelled distance matrix, checked by equality of the legal adjacency sets at all states. These are the rotations $(0,(B,7))\leftrightarrow((0,B),7)$ with a six-leaf middle tree. The extra size-seven flip is redundant with a singleton flip up to complement. Its multiplicity still changes the polynomial. This separates a counting invariant from shortest-path geometry.

For a rotation take the set of saved clades containing each input, including that leaf and the root. Give the two Gamma legs shapes equal to their respective counts. The common shape is the size of the intersection, separately by input. Apply [VI's exact pairing](six/geometry.py) to the oriented triangles 012 and 013 at heights 2, 4 and 8. Also append three or nine fully shared unit coordinates. All 1,287 common profiles are nonuniform. The squared cosine is undefined on 255 edges because a vector has zero norm. Of the 1,032 defined cases, 775 change from height 2 to 8 and the same 775 change on extending dimension 8 to 17 at height 8. On edge $(0,14)$ the squared cosine moves from zero to $92/6885$ with height, then to $5/513$ with dimension. The independent-leg control stays at $4761/16472$. These are model measurements on specified cycle marks.

### Work2 and ordered relations

The [archived calculation](../artifacts/campaign7/geometry.json) retains the 14 verified Work2 generator labels. [The reader](route_words.py) checks the source chains, spanning tree, attachment hash and path section in the read-only continuation. We assign these free generators to 14 based face loops in the rotation graph, spreading them across interval widths. This assignment is a chosen map into a new experiment. It does not identify the two spaces.

Collapse a breadth-first tree. There are $1287-429+1=859$ chord letters. Enumerate the 990 squares and 495 pentagons. Each rotation changes two clade masks whose union is the affected interval. Fill a face when the smallest interval containing all its rotations fits the given width. Reduce the face boundaries over $\mathbb F_2$ in chord coordinates. For an ordered witness also kill every letter appearing in any attached boundary. The remaining free group is a quotient, so a nontrivial image proves survival. Vanishing in this projection alone would be inconclusive.

| Width | Attached faces | First homology dimension over $\mathbb F_2$ | Surviving marks in homology | Free letters in projection |
|---:|---:|---:|---|---:|
| 3 | 0 | 859 | 1–14 | 859 |
| 4 | 70 | 789 | 3–14 | 513 |
| 5 | 210 | 669 | 7–14 | 302 |
| 6 | 435 | 510 | 11–14 | 122 |
| 7 | 781 | 314 | 13, 14 | 10 |
| 8 | 1,485 | 0 | None | 0 |

At width seven marks 13 and 14 project to distinct single letters 442 and 445. Their commutator has zero ordinary flow but nonzero degree-two Magnus term $X_{442}X_{445}-X_{445}X_{442}$ in one-based notation. At width eight both loops are themselves filled. The rank calculation alone would not have settled the ordered question.

## 4. Overlapping transforms and the maximum alone

Use the first, middle and last two-dimensional extension masks on each original matrix host in the [window census](../artifacts/campaign7/matrix.json). Each residual gives one fixed list of boxes from [VI's request generator](six/boxes.py). All results agree with direct evaluation on the initial weights. Then subtract the winning signed atom and repeat five times, keeping the request list fixed. This is a changing-weight benchmark. A real replacement search might also change its requests.

For **all coefficients** on the initial 9,589 boxes, independent transforms cost 142,474 additions. The best of six global axis orders per residual costs 68,218. Adaptive local splits cost **66,774**, a 53.1% reduction. The local plan replays on every updated tensor. The [timing record](../artifacts/campaign7/boxes-seconds.json) separates order selection and compilation. Applying the saved local programs on 72 weights took 54 ms in total. Rebuilding the local programs with the already selected priorities and applying them on just the 60 updates took 1.46 s.

For **only a maximum**, cache the sum of absolute weights as a bound for each box. The [index](seven/boxes.py) stores 54,195 cell-to-box incidences. Invalidate bounds and exact entries touching changed weights. Try the previous winner first and visit every bound, breaking ties by original box index and then coefficient index. The test checks the winning signed integer tensor and its score against the full transforms.

| Work | Bound and transform additions | Boxes transformed | Weight reads |
|---|---:|---:|---:|
| Initial pass, either method | 45,518 | 55 | 54,528 |
| Updates, fresh streaming | 226,518 | 234 | 272,284 |
| Updates, indexed | 47,208 | 98 | 54,780 |

The indexed update still needs 43,740 weight comparisons, 47,945 bound tests and 8,972 dirty-box refreshes. Reads in the table are for sums and transforms, excluding the weight comparison scan. Across the six passes, index construction and indexed queries took about 9 and 44 ms, compared with 69 ms for streaming. The arithmetic reduction on updates is much larger than the elapsed saving. The [box records](../artifacts/campaign7/boxes.json) preserve every winner and the work of both policies.
