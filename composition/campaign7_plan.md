# Campaign VII plan · Parsimony and equivalent geometric configurations

**18 December 2026** · [Campaign VI](campaign6.md#8-next-experiments) · [Walsh baseline](campaign6_walsh.md) · [New pilot](parsimony.py) · [Exact results](../artifacts/campaign7/parsimony_pilot.json)

**Add a separate line on trees of state changes.** A geometric arrangement specifies which changes are legal, which intermediate results can branch and which outputs have to be reached together. A Walsh transform can score many equivalent placements of the same target. Then replay a connected realization to determine the actual cost. The pilot below tests both directions. The completed [Campaign VII report](campaign7.md) and [Walsh and geometry results](campaign7_walsh.md) follow this plan.

## Scope

| Line | Next experiment |
|---|---|
| VII-A · Matrix rank | Test nine-slot substitutions and shear paths moving at least nine original products. Use the low-rank spanning condition from VI before enumerating extensions. |
| VII-B · Lifts | Investigate the four failures without a common termwise probe. Allow cancellations across terms and compare the basis-change orbits with the whole fibre. |
| VII-C · Compiler | Broaden the transformations around the 62-addition host. Use the trees from VII-L as sources of candidate intermediate forms. Check liveness, reversal and ordered integer coefficients. |
| VII-D, E, F, G · Geometry | Keep labelled incidence, compare spectral steering at fixed margins, measure angles under nonuniform sharing and test which path distinctions survive Work2 relations. |
| VII-H, I, J · Execution | Compare reused and rebuilt plans on fresh polynomial and constraint batches, including host and scale costs. Keep greedy and node-count controls. |
| VII-K · Dense and overlapping Walsh transforms | Continue the direct circuit search. Target at most 19 charged operations on eight points or 53 on sixteen, up to a common scale. Charge the final rescaling on tensor powers. Test shared and maximum-only box evaluation separately. |
| **VII-L · Parsimony** | **Optimize the tree of available sums and the connected paths of changes. In the reverse direction, use Walsh coefficients to choose an equivalent arrangement of a general computation.** |

## 1. Two trees with different jobs

On an **input tree** each leaf carries a signed input. Each internal node holds the sum of its children. The leaves below edge $e$ form a set $S_e$. Building a full binary tree on $n$ inputs costs $n-1$ additions. Halve the root once. A state $x$ records which input signs have been reversed relative to this half-sum. Complementary patterns are the same state up to a free global sign.

Adding or subtracting the stored sum on $S_e$ reverses exactly those signs if the current bits on $S_e$ are all equal. A mixed set would produce a coefficient of magnitude $3/2$. This gives a graph of **legal** changes. A second tree, the **execution tree**, starts at the centre, follows legal changes and branches whenever outputs reuse a partial result. Its edges cost one addition each. For this class the optimum is the smallest connected subgraph containing the centre and all required outputs. Removing cycles leaves an optimal tree. With more general two-parent gates, a circuit may need a DAG.

For one output, label the input tree's leaves by its bits and allow either binary state at each internal node. Charge one per edge whose endpoints differ, as in [binary parsimony](https://people.math.wisc.edu/~roch/teaching_files/285k.1.10s/285k-s10-lect4.pdf). For the legal graph above,
$$
\text{minimum changes on the input tree for }x=d(0,x).
$$

**Proof.** Each changed edge toggles the descendant leaves, so the leaf pattern is the XOR of its changed-edge masks, up to complement. Any legal path gives such an assignment by taking the parity of uses of every edge. Conversely take an optimal assignment and toggle its changed edges from ancestors to descendants. Before any such toggle, earlier changes have affected its whole subtree or none of it. The toggle is therefore legal and the costs agree. This argument also allows nonnegative edge weights.

For several outputs, summing these minima charges the same prefix repeatedly. The [witnessed operation folds charter in poly_complex](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/operation-fold-geometry.md) motivates keeping the common history and the allowed branchings. A path exists for every leaf separately even when no single cheap branching realizes them together.

## 2. A Walsh transform for parsimony and a recurrence for paths

Use the quotient group $G=\mathbb F_2^n/\langle\mathbf 1\rangle$, choosing the representative with top bit zero. Let $s_e$ be the image of $S_e$. Count assignments by their number of changes, with complementary assignments identified,
$$
P_x(t)=\sum_{B\subseteq E\,:\,\bigoplus_{e\in B}s_e=x}t^{|B|}.
$$
Each edge contributes independently to the XOR, hence
$$
\widehat P_u(t)=\prod_e(1+(-1)^{u\cdot s_e}t).
$$
An inverse Walsh transform in each degree gives every $P_x$. Its lowest nonzero degree is the minimum cost, and that coefficient counts optimal edge sets. This is a counting version of the split and path-set idea in [Hendy and Snir's Hadamard conjugation](https://arxiv.org/abs/q-bio/0505055). It uses formal weights and no substitution probabilities. The minimum is read **after** inversion. An ordinary Walsh transform does not turn minimum-plus recurrence into multiplication.

For motion between arbitrary states, the distance can depend on both endpoints. On the balanced tree, masks 1 and 2 differ on one sibling pair. Reaching mask 3 from zero takes one change, while going from 1 to 2 takes two. The pair is initially mixed.

**Exact path recurrence.** Work first with oriented bits. Let $D_v(a,b)$ allow all flips within node $v$, including $v$ itself. At a leaf this is the mismatch indicator. For an internal node let $B_v(a,b)$ be the sum of its two child distances, restricting the arguments to each child. Then
$$
D_v(a,b)=\min\left\{B_v(a,b),\, B_v(a,0)+1+B_v(1,b),\, B_v(a,1)+1+B_v(0,b)\right\},
$$
where 0 and 1 denote constant patterns on the node. Without a whole-node flip the children act independently. Otherwise consider the state just before the first whole-node flip and just after the last. Both are uniform. The entire middle segment can be replaced by zero moves if equal or one flip otherwise. At the root minimize over the two orientations of $b$. Only a constant number of endpoint pairs are needed per node for a single query.

[The pilot](parsimony.py) checks the polynomial, Fitch recursion and graph distance from zero for all 128 states on each of two eight-input trees. It also checks the path recurrence against graph search for all 16,384 ordered pairs per tree. The distance exceeds $d(0,x\oplus y)$ on 2,738 pairs for the balanced tree and 4,436 for the comb. This is where a model that permits every XOR shift loses the geometry.

## 3. Can the transform point to a cheaper geometry?

For each permutation of the columns of $H_8$, its eight row masks form a binary linear space $C$ in $G$. A centre sign pattern $z$ asks for all states in $z+C$. Restoring input order, output order, signs and scale recovers the same ordered map. The 30 different spaces give 480 distinct translated target sets per topology.

Let $H$ here denote the 128-point Walsh matrix on the pattern group $G$. For fixed $C$, compute two scores across centres by Walsh correlation,
$$
S_f(z)=\sum_{r\in C}f(z\oplus r)
=\frac1{|G|}H\big((H1_C)\odot(Hf)\big)(z).
$$
The first kernel is $f(x)=d(0,x)$. The second allows each output to look for a closer neighbour,
$$
f_C(x)=\min\left(d(0,x),\min_{r\in C\setminus\{0\}}d(x,x\oplus r)\right).
$$
The other terminals are exactly $x\oplus r$ for nonzero $r\in C$. These local choices can form disconnected cycles. Score them as a heuristic, then compute the true shared cost with [VI's Steiner solver](six/steiner.py). We checked both Walsh scores against direct summation. For a linear code direct accumulation into coset buckets is especially cheap. The spectral identity alone establishes no runtime saving.

| Input tree | Lowest independent score, optimal placements among ties | Lowest neighbour score, optimal placements among ties | Exact optimum |
|---|---:|---:|---:|
| Balanced | 0 of 264 | **4 of 4** | 12 moves, 4 placements |
| Comb, joining one new leaf at a time | 18 of 26 | 30 of 100 | 15 moves, 52 placements |

With identity column order on the balanced tree, centres **5 and 17** have the same individual costs $(2,2,2,2,3,3,3,3)$. Their neighbour scores are 12 and 16. Their true shared costs are **12 and 14**. Adding the seven initial sums gives 19 and 21 additions, plus one halving, for $H_8/2$. The better placement matches VI's best. The neighbour score was chosen after exploring the balanced cases. Its weaker performance on the comb makes topology transfer a primary question for VII-L.

Here is the actual execution tree for centre 5. Numbers are sign masks relative to the centre, reduced up to complement. The labels on the right give output rows of $H_8/2$. Every edge costs one addition or subtraction of a saved input sum.

~~~text
0
├── 1
│   ├── 5       row 0
│   │   └── 10  row 4
│   └── 9
│       ├── 54  row 2
│       └── 57  row 6
└── 16
    ├── 80      row 1
    │   └── 95  row 5
    └── 111
        ├── 99  row 3
        └── 108 row 7
~~~

For example, the centre has negative signs on inputs 0 and 2. Add $x_0$ to its half-sum to reach state 1, then add $x_2$ to reach the all-positive half-sum at state 5. Subtract the saved sum on leaves 4 through 7 to reach row 4. State 1 also feeds rows 2 and 6 through a different branch. The report stores each transition as `(parent, child, flipped_leaf_mask)`, including the complement convention needed to replay it.

## 4. In reverse, select equivalent matrix circuits

For each of the four original 23-product hosts use the three sets of signed forms stored in [VI](../artifacts/campaign6/compiler.json), deduplicated up to sign. Consider one layer of disjoint blocks of inputs. A block $S$ can supply a reusable signed sum $u$ at cost $|S|-1$. For a demanded row $r$, put a state $b\in\{-1,0,1\}$ at this branch, with parent state zero and leaf states $u_jr_j$. Charge absolute state changes. The cost in references is
$$
\min_b\left(|b|+\sum_{j\in S}|r_j-bu_j|\right).
$$
This is a three-state instance of [weighted parsimony](https://pages.cs.wisc.edu/~aasmith/biolec/trees.html). The compiler includes the shared sum with coefficient $b$ and makes the residual corrections from individual inputs. A jump of size two costs two references. Joining the references for each complete nonzero row costs one less than their count.

Against individual input references, the row saves
$$
\max\left(0,\ |\langle r,u\rangle|-1-\#\{j\in S:r_j=0\}\right).
$$
Fix the first block sign positive. Place its coefficient at index zero and the remaining coefficients at the singleton bit indices of a length $2^{|S|-1}$ vector. Its Walsh transform gives the signed dot product for **every** orientation of the block. Apply the savings formula, sum across distinct rows and deduct the one-time build cost. A subset program leaves the first available input ungrouped or takes any profitable block containing it. Disjoint supports make gains additive. This is exact for this single layer with separate residual assembly. Nested blocks and shared corrections belong to the next experiment.

| Host | Separate forms | Positive sums | Signed pairs | Signed blocks | VI compiler on same host |
|---|---:|---:|---:|---:|---:|
| Courtois–Bard–Hulme | 107 | 91 | 86 | 86 | 73 |
| Laderman | 98 | 80 | 74 | 74 | 62 |
| Oh–Kim–Moon | 130 | 100 | 89 | **88** | 71 |
| Smirnov | 84 | 75 | 74 | 74 | 66 |

Counts are additions or subtractions with free sign wiring, including reversal of the output dual. On Oh–Kim–Moon the three-input form $x_1-x_4+x_7$ in the output dual helps beat the signed-pair optimum by one. Every signed-block winner was compiled, transposed and checked on all 81 pairs of matrix units. The original 23 multiplications stay fixed. VI's broader compiler still wins on every host.

## 5. Next tests and stopping rules

1. **Geometry to circuits.** Compare all rooted binary input tree shapes at eight leaves, recording depth, scaling, live storage and exact cost. Freeze the two predictors above before scoring the remaining shapes. Report all ties, shortlist regret, planning work and the cost of a direct coset-bucket control. Advance promising tree families to sixteen leaves with explicit search budgets and replay every ordered coefficient.
2. **Circuits to geometry.** Let the three-state compiler choose nested branches. For each fixed tree price the internal states by weighted parsimony. Pass proposed sums to VI-C and check their actual reuse in a live DAG. Separate search time from execution. Test a new geometry on the same host before crediting a saving to a change in products.
3. **Path invariants.** Retain ordered edge histories and compare trees related by a local subtree exchange. Record when tied changes preserve the split spectrum, the legal distance matrix, or only the final outputs. Use the Work2 method to test which cycles survive the specified exchange relations. An arbitrary vertex relabelling needs a proof of semantic equivalence before it can enter the search.

### Replay the pilot

~~~sh
python -B -m composition.parsimony > /tmp/parsimony_pilot.json
diff -u artifacts/campaign7/parsimony_pilot.json /tmp/parsimony_pilot.json
python -B -m unittest -v test_parsimony test_composition6
~~~

The [tests](../test_parsimony.py) include independent enumeration of edge subsets on four leaves and all ternary rows through width five for the block formula. The pilot runs offline from the saved VI circuits. No changes to `poly_complex` are required.
