# Campaign VI · Exact Walsh circuits and the cost of a gadget search

**18 December 2026** · [Main results](campaign6.md) · [Plan and disjoint lower bound](campaign6_plan.md) · [Dense report](../artifacts/campaign6/walsh.json) · [Box report](../artifacts/campaign6/boxes.json)

There are three different tasks here. Computing a complete ordered transform at 512 points costs 4,352 charged scalar operations with the scaled eight-point block. Computing every requested coefficient across the matrix search benefits more from reusing partial transforms. Finding just a single best gadget admits a cheap stopping rule. None of these guarantees a cheaper matrix multiplication.

## 1. Dense target and exact small search

The target is $H_N(i,j)=(-1)^{\operatorname{popcount}(i\mathbin{\&}j)}$ in binary index order, $N=2^d$. [The compiler](six/walsh.py) operates on signed references and explicit powers of two. It checks each of the $N^2$ coefficients over exact dyadics, using a common fixed-point denominator and checking every division for zero remainder. A second execution tests $H_N^2 x=Nx$. The stored circuits include any final rescaling. No modular sign collapse is involved.

**Unscaled addition model.** A disjoint-support circuit needs $Nd$ binary gates by the [support and orthogonality bound](campaign6_plan.md#why-the-compiler-needs-a-larger-search-space). For $H_4$ we also admit all 40 nonzero ternary vectors up to sign, including arbitrary overlap and cancellation. The [VI-C optimizer](six/overlap.py) closes at eight gates after 112 visited subsets. This permits more cancellation than the previous terminal rule. Intermediate coefficients of magnitude two or more fall outside that proof.

### A search over signed centres

The eight-point circuit shown by [Sussman](https://github.com/jacobalansussman/wht-fewer-operations#the-8-point-circuit) motivates looking for many nearby sign patterns around a common half-sum. We solved the following finite optimization problem independently.

* Fix a full balanced addition tree with $N=4$ or $8$ leaves in an arbitrary input permutation $p$. Give the leaves arbitrary signs $(-1)^{z_i}$. Keep every subtree sum. The centre is the root divided by two.
* A state $x$ is the half-sum with signs flipped relative to the centre at precisely the positions in mask $x$. Global negation is free, so identify complementary masks by taking the one with top bit zero.
* A move adds or subtracts one saved proper subtree sum. Its support $S$ must be entirely flipped or entirely unflipped. This condition is necessary and sufficient for all coefficients to stay at magnitude $1/2$. The new state is $x\mathbin{\mathrm{xor}}S$ up to complement. At the end restore each row sign and its position.

For fixed terminals this is an **unweighted Steiner tree** problem. A program reaching all the required states gives a connected subgraph rooted at zero. Conversely a tree oriented away from zero gives a legal program with one addition per edge. Free fan-out permits branching. The initial $N-1$ sums and one halving are charged separately. The argument covers only this generating rule. It excludes other trees, several centres and arbitrary combinations of two new states.

[The solver](six/steiner.py) forms every permuted row set, translates it by every relative sign mask and groups the terminal sets under rooted tree automorphisms. These automorphisms preserve the root and all legal moves. For each orbit, let $D(S,x)$ be the minimum edge count connecting terminal subset $S$ to $x$. Singletons use graph distance. For a larger set take the minimum of
$$
D(A,y)+D(S\setminus A,y)+\operatorname{dist}(x,y)
$$
over nonempty proper $A$ and all $y$. Split a minimal tree at its first branch or a terminal, allowing the branch to be $x$. Conversely the union of those paths and subtrees is connected. Subset splitting followed by shortest-path closure implements this recurrence. The traceback checks that each new state occurs once.

| $N$ | Permuted row sets | Translated sets | Tree orbits | Histogram of minimum additions, before the one scale |
|---:|---:|---:|---:|---|
| 4 | 1 | 2 | 2 | 7 on 2 sets |
| 8 | 30 | 480 | 20 | 19 on 4, 21 on 72, 22 on 92, 23 on 280, 24 on 32 |

The selected eight-leaf witness uses input order $0,\ldots,7$ and centre mask 5, so inputs 0 and 2 have negative signs. Seven initial sums and twelve transitions yield $H_8/2$. The ordered transitions are stored as `(parent,child,subtree_mask)` in [the report](../artifacts/campaign6/walsh.json). This matches the published arithmetic count. The new result here is the restricted search and its distribution. Doubling each patch in place of halving the root gives the **integer variant**, with each doubled patch usable in a fused instruction.

We also checked every permutation of the physical axes and every ordered tiling by one-bit butterflies and two- or three-bit winning trees in either the half or integer version. The 6, 42 and 360 layouts at $N=4,8,16$ include equivalent permutations. Their best fully charged counts are 8, 24 and 64, respectively. Their best fused counts are 7, 19 and 54. The 16-point scope is a search over **compositions**. It leaves unrestricted 16-point cores open.

## 2. Which savings survive scaling?

For the pure addition ledger, doubling costs one addition and a halving is unavailable. For the charged ledger each power-of-two scale costs one, independent of exponent. For the fused ledger a single-use scale may feed one input of an addition at no extra charge, giving a line of the form $\pm u\pm 2^k v$. At most one operand is fused per line. This is a feasible instruction count under that convention. We do not optimize arbitrary fusions, hardware scheduling or rounding. All three ledgers permit sign and permutation wiring.

**Reference replays.** We implemented the combination in [Alman and Rao, Fast WHT from Non-rigidity of $H_8$](https://arxiv.org/pdf/2211.06459) with the seven nonzero child indices weighted by two. Each radix-eight combine takes 22 additions and one halving. Pull input weights through the tensor layers to the leaves. With $d=3j+r$ and $0\le r<3$ use $r$ low butterfly stages, $j$ eight-point layers and one scaling for every input having any nonzero radix-eight digit. The resulting price is
$$
rN+23jN/8+N-2^r .
$$
For the [published 19-addition block](https://github.com/jacobalansussman/wht-fewer-operations#the-8-point-circuit) we encoded the formula independently of the tree search. For both half-transform constructions a power $8^j$ needs $19jN/8$ additions, $jN/8$ halvings and $N$ final multiplications by $2^j$. The cost is $(5/6)N\log_2 N+N$. When $r>0$ the additional low butterfly stages cost $rN$ and the same final rescaling works for $j>0$. This follows from multiplying the block scales in the tensor product. [The OpenAI finite tensor savings paper](https://github.com/openai/math/tree/main/preprints/Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026) motivated checking that accounting explicitly. The Walsh identity here follows from the binary dot product splitting over disjoint axes.

We also implemented [Sussman's separate recursive family](https://github.com/jacobalansussman/wht-fewer-operations/blob/main/tools/circuits/gen.py). At a nonroot block retain only the lower half of the frequencies for a left child and the upper half for a right child. Each pair of requested values uses one centre and two corrections from the quarter blocks. At the root make two further corrections for the complementary rows. The recurrence for a half block is $E(2)=1$, $E(m)=2E(m/2)+3m/4$. The full root takes $2E(N/2)+5N/4=(3d+1)N/4$ fused instructions. We checked both the integer version and the scaled version that stores level $i$ at scale $2^{-\lfloor i/2\rfloor}$. This reference improves the fused count over the tilings at 16 points.

| $N$ | Butterfly | Alman–Rao charged | Published half block and searched half block, charged | Integer tree charged / fused | Recursive family scaled charged / integer fused |
|---:|---:|---:|---:|---:|---:|
| 4 | 8 | 8 by base case | 12 for searched $H_4/2$ | 11 / 7 | 12 / 7 |
| 8 | 24 | 30 | 28 | 31 / 19 | 34 / 20 |
| 16 | 64 | 76 | 72 | 78 / 54 | 76 / 52 |
| 64 | 384 | 431 | 384 | 496 / 304 | 416 / 304 |
| 512 | 4,608 | 4,927 | **4,352** | 5,952 / 3,648 | 4,864 / **3,584** |

Use the integer tree's charged count for its direct addition-only implementation. At 512 points the unscaled integer recursive family similarly costs 5,888 by separate doublings. The ordinary butterfly remains the cheapest of the compared addition-only implementations. No best-known or unrestricted lower bound is claimed.

**Resource checks at 512.** Depth and peak live scalar counts refer to the displayed unfused order, allowing reuse of a last-read slot and retaining output references. Reads and writes count instruction operands and results. The growth column is the largest absolute coefficient of an individual input at any wire. It does not bound the value on an arbitrary input. The [Python times](../artifacts/campaign6/walsh-seconds.json) include interpreter and list traffic, using the unfused fixed-point evaluator. These short runs under shared CPU load do not resolve small speed differences.

| Program | Depth | Live | Reads | Writes | Growth | ms per transform |
|---|---:|---:|---:|---:|---:|---:|
| Butterfly | 9 | 513 | 9,216 | 4,608 | 1 | 1.75 |
| Alman–Rao | 22 | 517 | 9,151 | 4,927 | 8 | 2.73 |
| Published half | 22 | 517 | 8,000 | 4,352 | 1 | 1.66 |
| Searched half | 22 | 517 | 8,000 | 4,352 | 1 | 1.63 |
| Integer tree | 18 | 517 | 9,600 | 5,952 | 2 | 2.13 |
| Recursive integer | 18 | 513 | 9,472 | 5,888 | 2 | 2.29 |
| Recursive scaled | 23 | 513 | 8,448 | 4,864 | 1 | 2.99 |

## 3. Overlapping requests

Take the first six size-seven and the first six size-eight windows per original host that survive the cut and tight-span tests, in lexicographic slot order. These 48 cases come directly from [VI-A](campaign6.md#1-the-23-to-22-search). They are deliberately difficult cases. For the integer residual $R$ of deleted terms, use every product of three nonzero active binary factor supports of weight one or two whose box meets the nonzero support of $R$. Active factor spaces equal the spans of the removed columns by companion independence. For a singleton the sign is fixed. Each doubled axis allows a relative sign. Ignoring global sign, the resulting pairings are exactly the Walsh transform of the box in lexicographic cell order.

[The implementation](six/boxes.py) compares every output to direct signed summation and to independent butterflies. Select a maximum absolute coefficient over all boxes, break ties by request order and choose the global sign making the pairing positive. Verify the signed atom by direct contraction, subtract it and attempt the remaining $k-2$ products. In 45 cases the cut and first contraction-moment bounds already exclude that choice. Full binary completion excludes the other three. This restricted proposal mechanism is separate from the exhaustive shortening certificate. Large correlation alone does not ensure a useful completion.

For a fixed axis order split each request on its last doubled axis. Both subcalls replace that axis with a singleton. Add and subtract matching coefficients from the two results, interleaving by the original stride to restore order. Memoize by the three ordered supports. Identical subcalls have identical coefficients including their signs. The six orders agree on all **151,308** requested scalars.

| Work on 27,584 boxes | Additions or subtractions |
|---|---:|
| Direct, summing each signed form separately | 830,270 |
| Independent butterflies | 392,822 |
| Memoize, fixed axis order $(0,1,2)$ | 205,122 |
| Memoize, choose by pair overlap | 187,232 |
| Memoize, select cheapest of six per residual | 187,078 |
| Choose a split locally for each new box | **183,676** |
| Only the maximizing witness, with the bound below | **126,592** |

**A local choice beats every global order on these workloads.** Process requests by increasing volume, retaining their original order within ties. To price a new box, try every doubled axis as the final split. A cached box or a single cell costs zero. Otherwise pay the volume plus the recursive prices of the two children. They have disjoint support, so their fresh subcalls cannot overlap. Take the cheapest alternative, breaking ties by the last-to-first axis priority of the best global order. Commit the new subcalls to the cache and continue. The recurrence minimizes the immediate additional work for one request under these splitting rules. Future reuse can make a different choice better overall.

This improves on the best fixed order in **each of the 48 windows**. It saves another 3,402 additions for a **53.2% reduction** against independent butterflies. An elementary lower bound is the number of requested nonsingleton forms, since each is distinct up to sign and each scalar gate supplies at most one. There are 334 single-cell requests, leaving an aggregate cost interval of **150,974 to 183,676** for all outputs on the independent residuals. The lower bound is for linear forms on arbitrary weights, with no cross-residual sharing. The local construction does not close it. For the full set of singleton and pair boxes the [plan's exact all-output count](campaign6_plan.md#a-direct-payoff-for-matrix-composition) is 530,712.

**Incremental work.** Split each list in half. With the same best global orders, the first halves cost 108,444. Cold second halves cost 94,600 and extending the cache costs 78,634. After subtracting the chosen atom, invalidate every cached support meeting a changed cell. Recomputing all original requests needs 36,056 new additions. The code checks the full changed output. This conservative policy scans dependencies even when a value might happen to be unchanged.

**Maximum only.** The sum of absolute input values on a box bounds every absolute signed pairing there. Scan boxes in order. Skip a transform if its bound cannot improve the running best, preserving the first witness on ties. Charge $m-1$ additions for the bound on $m$ entries. Only 199 boxes need a transform. The search uses 152,395 input reads including rereads, 28,671 bound and coefficient comparisons in a single-pass implementation, and 126,592 additions. It returns the identical signed witness in all 48 cases. This price cannot be used for clients that need every coefficient.

## 4. What overlap predicts

For every intermediate box $b$ let $v_b$ be its volume and $m_b$ its number of visits without memoization. All six orders of one request set have the same marginal charge $\sum_b v_b m_b$. Predict the better order by maximizing $\sum_b v_b\binom{m_b}{2}$. The actual saving is $\sum_b v_b(m_b-1)$ over visited boxes. The two coincide when no multiplicity exceeds two. A few frequently repeated calls can dominate the pair score. It selected a cheapest order on **44 of 48** residuals, losing 154 additions across the other four. Ties use lexicographic order.

The predictor required **742,344** intermediate visits for the six orders. Once that dictionary exists, summing distinct volumes prices the schedule exactly. Thus the score is informative here but offers little reason to compute it in preference to the exact price. A useful next test would estimate the same counts from a small prefix before constructing the whole dictionary.

**Storage and time.** The best fixed orders retain 40,409 nontrivial subcalls containing 187,078 coefficient slots summed across the 48 distinct tasks. The local schedules write 183,676 results and read 367,352 operands. The fixed orders use 374,156 operand reads and 187,078 writes plus output gathering. The independent lists use 785,644 reads and 392,822 writes. The simple replay keeps all results, with 729 input slots per task. The [recorded seconds](../artifacts/campaign6/boxes-seconds.json) sum each method over all tasks.

* One-off direct summation took 1.50 s and independent butterflies 0.39 s. Extracting the maximum from materialized coefficients added 0.09 s. The bound and witness search together took 0.27 s.
* Building and evaluating the dictionary for the known best order took 1.97 s. Building dependency counts for all orders took 18.71 s. The straightforward dynamic Python version lost time despite the smaller arithmetic count.
* Tracing the independent and fixed-order shared programs into reusable scalar lists took 2.84 s and 4.28 s respectively, **excluding** order selection. Replays on the same target took 0.398 s and 0.218 s, including output gathering. Both lists also passed a changed-target replay. The local policy required another 2.52 s to select splits, 3.56 s to build its list and 0.228 s to replay. Its smaller operation count did not improve the observed replay time. Use these as implementation observations. Planning and repeated execution should be timed separately on the intended machine.

For the legal rewrite relations on dense schedules and the angle calculation on shared wires, see [VI-F and VI-G](campaign6.md#5-which-angles-change). Reproduction uses the [VI runner](campaign6.md#7-reproduction).
