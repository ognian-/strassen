# Gadget composition VIII · Which local improvements survive composition?

**18 December 2026** · [VII and its five questions](campaign7.md#5-next-experiments) · [Walsh experiments and proofs](campaign8_walsh.md) · [Evidence](../artifacts/campaign8) · [Runner](campaign8.py)

A shared intermediate has to work in more than one place. This campaign tests that requirement in five settings, with a different criterion for success in each.

| Question | Result | Scope |
|---|---|---|
| Can ten products become nine? | **No** in 11,440,660 windows. The last 56 required a quotient of dimension three. | Four original and six edited 23-product schemes, reduction modulo two |
| Does a lifting obstruction return unchanged around a loop? | **Yes** with one explicit choice of frames. A second rule moves the probe on eight of 25 loops in each example. | All normalized lifts modulo four of trials 2275 and 6213 |
| Can disjoint forests share corrections? | **74 to 62** additions for Laderman, reaching the known floor. Savings on all 13 hosts. | Pair sharing on fixed forest assemblies with 23 products |
| Do two centres or extra sums cut Walsh work? | **57** operations for four sixteen-point placements, with matching lower bounds. No eight-point extension ties 20. | Charged setup and half-scale outputs, [separate report](campaign8_walsh.md) |
| Do measured costs improve spectral steering? | The transform gives the exact schedule objective. Greedy chose the same held-out orders. Frozen orders remain competitive. | Four fresh batches of 96 inputs after training, plus four prime-yield controls |

## 1. Ten-product substitutions

**Any integer 22-product scheme must omit at least eleven products of each tested host**, counting identical rank-one summands up to ordering and equivalent factor signs. If 13 terms were retained, subtract them on both sides. At most nine terms would reproduce the other ten. A smaller substitution pads to ten by leaving some terms alone. Reducing modulo two can only decrease the number needed. The test thus also covers coefficients that admit reduction modulo two. It leaves unrestricted rank, other hosts and rational presentations with even denominators open.

[Reconstruction](eight/matrix.py) starts at Courtois–Bard–Hulme, Laderman, Oh–Kim–Moon and Smirnov. It also follows all six saved [Smirnov walks](../artifacts/campaign7/matrix.json), checking each transition against the allowed integer shears. Each host passes the 729 ordered integer coefficient tests. The 23 companion matrices in each cut are independent over $\mathbb F_2$, so the [slot representation from VII](seven/windows.cpp) is faithful on every subset. We enumerate $\binom{23}{10}=1,144,066$ masks per host. Windows on different hosts can overlap.

For a cut of the ten-term tensor let $W$ be the row space, viewed as a space of $9\times9$ matrices on the other two legs. Put $r=\dim W$ and $s=9-r$. A nine-term decomposition exists over $\mathbb F_2$ exactly when $W$ is contained in the span of at most nine rank-one matrices. In one direction take the two companion factors of each term. In the other, express each slice in a basis chosen from those matrices. The coefficients across slices give the missing factors.

The [archive](../artifacts/campaign8/matrix.json) groups masks by largest cut rank and first exclusion code. Test the largest cut first, then cycle through the other cuts for the inexpensive filters. Each column below counts windows once.

| Hosts | Tight span (2) | Low rank (3) | Pair count (4) | One dimension (5) | Two dimensions (6) | Sent to three dimensions (0) |
|---|---:|---:|---:|---:|---:|---:|
| Four originals | 3,107,478 | 414,767 | 362,538 | 666,874 | 24,600 | 7 |
| Six edited | 4,696,558 | 553,881 | 613,141 | 962,891 | 37,876 | 49 |

Codes 2 through 5 repeat [VII's necessary conditions](campaign7.md). In independent rank-one coordinates the subspace has at most $s$ equations. Pivoting leaves generators supported on at most $s+1$ coordinates. Hence the matrices of rank at most $s+1$ in $W$ must span it. At $s=1$, all external points lie in a single nonzero class modulo $W$. Their independent pair differences force a count of rank-two matrices, followed by an exhaustive test of the possible classes. The new work begins with the **62,476** surviving rank-seven windows.

### Two dimensions and the missing triple

Let $U$ be the span of all rank-one matrices in $W$. In each occupied nonzero class $q$ modulo $W$, choose a rank-one representative $a_q$ and form

$$
D_q=U+\operatorname{span}\{a_q+a\mid a\text{ rank one in class }q\}.
$$

Call a class productive if $D_q\ne U$. A two-dimensional quotient has three nonzero classes $p,q,p+q$. Reduce each external point to its representative modulo the corresponding $D$. To land back in $W$ the parities of the three representative counts must all agree. **The only possible extra generator, beyond the sum of the $D$ spaces, is $a_p+a_q+a_{p+q}$.** All three classes must be occupied to use it. Conversely these differences and the triple are available from the given points. Spanning $W$ this way suffices, since the total span has dimension at most $r+2$.

The [plane solver](eight/planes.cpp) exploits this description without listing every outside point.

1. If $U=W$ stop. At codimension one a matrix of rank at most three outside $U$ in $W$ is necessary by the low-rank test and sufficient by splitting it. Otherwise at least one class must be productive.
2. Every difference outside $U$ has rank two. For each such matrix in $W$ there are three unordered splits into rank-one summands. Choose two of the three nonzero row-space vectors as a basis. The coefficients determine both left factors. Group these pairs by their reduced coset keys. This recovers every productive class and its $D_q$.
3. A single productive class can already span $W$ by differences. If it falls one short, test whether $a_q+w$ has rank at most two for some $w\in W\setminus D_q$. Its two summands would complete the triple. With a larger deficit a second productive class is essential.
4. For each pair of productive keys join the two $D$ spaces and the third one if productive. Count each plane once. If one direction is missing, test the triple with the third representative. For an uncatalogued third class test every $a_p+a_q+w$ for rank one with $w$ outside the joined span in $W$. A deficit of two or more is final.

| Catalogue event, summed across windows | Count |
|---|---:|
| Rank-two directions outside $U$ | 464,624 |
| Productive classes | 1,101,242 |
| Planes with at least two productive classes | 9,936,755 |
| Of those, three productive classes | 115,014 |
| Planes missing exactly one direction after differences | 17,924 |
| Completed planes | **0** |

No single productive class came within one direction. Merely having enough compatible classes was common. The triple had to supply a direction outside the span already generated by the pairs.

### The last 56 windows

All had largest rank six. Two came from Oh–Kim–Moon, five from Smirnov and 49 from the edited hosts. For each we [rebuild the tensor](eight/matrix.py) and take a largest cut with smallest $\dim U$. Restrict the two other factors to their active spaces. This is safe because projecting each leg onto the span of its fibres fixes the tensor and sends each simple term to a simple term or zero.

Group the active rank-one points by coset. Give a class weight $\dim(U+\operatorname{span}(\text{class points}))-\dim U$. We test $W$, lines and planes as well as three-dimensional extensions. For the latter, order occupied classes by decreasing weight, with numeric tie breaks. Take the first two $a,b$ and then the first $c$ outside their plane. The only possible nonzero classes are

$$
a,\ b,\ a+b,\ c,\ a+c,\ b+c,\ a+b+c.
$$

The sum of their weights plus $\dim U$ upper-bounds the available rank. Prune when even the largest remaining weights cannot reach nine. If four more classes of weight one are required, restrict $c$ to those with $a+c$ present. The ordering uniquely identifies each relevant subspace. Occupied points of quotient rank three must span nine dimensions to contain $W$, and conversely that suffices. Lower quotient ranks use the corresponding thresholds seven and eight.

The search tried 54,504,424 third keys after the initial pruning and made 524,514 final rank tests. **All 56 failed.** The archive records each mask, all three ranks, the chosen axis, weight histogram and work counts. Tests compare the two-dimensional solver with all outside pairs on 90 small spaces, the three-dimensional solver with subset enumeration on 120 others, and a ten-slot rank-seven residual with the earlier minimum-basis search.


## 2. Loop transport of an arithmetic obstruction

[Trials 2275 and 6213](../artifacts/campaign7/contact.json) are two $4\times4\times4$ tensors for which every normalized five-term lift modulo four fails at the next digit. Neither admits a single binary covector witnessing failure everywhere. We ask whether one can instead carry a witness between the different presentations.

For a lift $z$ with tensor evaluation $F(z)$, set
$$
b_z=(T-F(z))/4\bmod 2,\qquad J_z=dF_z\bmod 2,\qquad
A_z=\ker J_z^\top,\qquad \lambda_z(p)=p^\top b_z.
$$
The correction equation is $J_z h=b_z$. A probe $p\in A_z$ with $\lambda_z(p)=1$ proves impossibility. Changing integer representatives shifts $b_z$ by a derivative image, invisible to $A_z$.

[The experiment](eight/transport.py) reconstructs all lifts, normalizes input units, sorts terms and enumerates reversible elementary shears modulo four on pairs with a common leg. For each trial the graph has 12 vertices, six neighbours per vertex and 36 undirected edges. A breadth-first tree leaves 25 fundamental loops. There are three binary presentations $i=0,1,2$ with four vertices each. Within each label, the derivative annihilator and its reading agree across all lifts.

| Space | Dimension in each trial | Number of probes reading one on all incident presentations |
|---|---:|---:|
| Each $A_i$ | 16 | 32,768 |
| $A_0\cap A_1$ | 13 | **0** |
| $A_0\cap A_2$ | 13 | 4,096 |
| $A_1\cap A_2$ | 13 | 4,096 |
| $K=A_0\cap A_1\cap A_2$ | 10 | **0** |

All readings agree on each pairwise intersection. On $A_0\cap A_1$ their common restriction vanishes. This explains the inconsistent stacked equations even before including presentation 2.

**Which maps are available?** For each pair we tried all $5!$ term permutations with fixed leg order. The full-rank binary factors determine at most one invertible linear map per leg for each permutation. Trial 2275 has none between distinct labels. Trial 6213 has two from 0 to 1, just one of which also sends the residual to the right class modulo the derivative image. It has none involving 2. We therefore distinguish transport of the spaces with their readings from an ambient tensor symmetry.

We require a linear isomorphism $A_i\to A_j$ fixing $A_i\cap A_j$ pointwise and preserving the reading. The reverse edge uses the inverse. Two constructions obey both rules.

* **Pairwise choice.** Start with the same echelon kernel basis for the intersection and extend it separately on each side. If the intersection contains a vector reading one, add it where needed to clear readings on the extensions. Otherwise move a vector reading one to the first extension position on each side and clear the others against it. Identify corresponding basis vectors.
* **Simultaneous choice.** Choose ordered complements $D,X,Y$ to $K$ in the intersections $01,02,12$ respectively. Each has three vectors. The readings are zero on $D$ and $(1,0,0)$ on both $X,Y$ after alignment. Use the frames
$$
B_0=(K,X,D+X),\qquad B_1=(K,D+Y,Y),\qquad B_2=(K,X,Y)
$$
where sums are componentwise. The pairwise intersections beyond $K$ occupy the diagonal, the first axis and the second axis in these common coordinates. Every frame spans its $A_i$ since two incident intersections meet exactly in $K$ and together have dimension 16. Identifying frame coordinates fixes all overlaps. The readings have the same coordinates in every frame. All loop products telescope to the identity.

For a loop product $L$ we computed $\operatorname{rank}(L-I)$ on the full starting space and transported a particular rank-one witness. The [archive](../artifacts/campaign8/transport.json) gives the paths, masks, frames and readings.

| Trial | Pairwise choice | Loops moving the chosen probe | Simultaneous choice |
|---|---|---:|---|
| 2275 | 17 identity, 8 of difference rank 5 | 8 | 25 identity |
| 6213 | 17 identity, 8 of difference rank 4 | 8 | 25 identity |

Thus a globally consistent family of local witnesses exists despite the failure of every constant ambient witness. The nontrivial loop action depends on the chosen transport rule. To turn it into an invariant of the arithmetic problem would require additional structure on the maps. In particular we have imposed no requirement that a transported vector remain a product covector.

## 3. Shared corrections across a signed forest

The [compiler](eight/corrections.py) retains VII's disjoint ternary parsimony components of at most five leaves. Each component stores oriented subtree sums. We allow a new gate to combine two references from different components and supply more than one final demand. The 23 products stay fixed during compilation. Signs, copies and permutations are free.

**The hosts genuinely vary.** Take every unordered pair of terms $i,j$ and reshape their three factors as $3\times3$ matrices over $\mathbb F_2$. Record the sorted triple
$$
\operatorname{sort}\big(\operatorname{rank}(A_i+A_j),\operatorname{rank}(B_i+B_j),\operatorname{rank}(C_i+C_j)\big).
$$
The histogram over 253 pairs is invariant under [VII's basis changes](campaign7.md#3-a-floor-of-62-additions). Each matrix sum undergoes invertible left and right multiplication. Reduction removes signs, and sorting allows leg permutations and transposition. **All 13 histograms differ**, including the six Smirnov endpoints. These samples lie in distinct orbits under the specified actions. Equal histograms in another sample would leave equivalence undecided.

For each stage unfold the final assembly back to input letters and paid subtree sums. Deduplicate identical output references up to sign. List every pair from distinct components appearing in at least two demands, modulo exchange and simultaneous negation. There were at most five candidate pairs per stage. For each subset $P$ of purchased pairs, use a maximum matching in each demand $d$ on its occurrences. The gain is
$$
\sum_d \nu_d(P)-|P|.
$$
Each matched pair removes one assembly addition, and each shared pair costs one gate. The matching condition prevents spending an occurrence twice. This exhausts the allowed single layer of pair sharing for the fixed assemblies. Forest selection, alternative expansions and higher layers of shared gates are outside that optimum.

| Host | Forest | With shared pairs | VI signed subform library |
|---|---:|---:|---:|
| Courtois–Bard–Hulme | 84 | 80 | 73 |
| Its first saved winning shear | 80 | 77 | 71 |
| Laderman | 74 | **62** | **62** |
| Oh–Kim–Moon | 78 | 74 | 71 |
| Its first saved winning shear | 79 | 76 | 70 |
| Smirnov | 70 | 69 | 66 |
| Its first saved winning shear | 71 | 70 | 66 |
| Smirnov walk 0 | 82 | 78 | 71 |
| Smirnov walk 1 | 80 | 76 | 70 |
| Smirnov walk 2 | 81 | 77 | 73 |
| Smirnov walk 3 | 81 | 78 | 73 |
| Smirnov walk 4 | 81 | 77 | 69 |
| Smirnov walk 5 | 80 | 76 | 71 |

The last column uses [VI's finite signed alphabet](six/overlap.py) on the same hosts. For Laderman, stages costing $(20,20,34)$ fall to $(16,16,30)$. For instance the first input stage stores $-x_1-x_4+x_5$ once for two demands. Four pairs save four gates on each stage. The resulting 62 matches the [proved lower bound](campaign7.md#3-a-floor-of-62-additions) for live separate bilinear stages in that basis orbit. This recovers the existing count from a forest construction. On the other twelve hosts the signed library still wins. The Oh–Kim–Moon edit even changes the two compilers' costs in opposite directions, so using forest cost alone to discard product edits can lose a better circuit.

[Saved gates and signatures](../artifacts/campaign8/compiler.json) include signed one-based references and exact wire coefficients for every new pair. Both orientations of the linear stages pass integer replay. The third is transposed for output assembly. All 81 ordered matrix-unit pairs pass on each circuit.


## 4. Walsh geometry

The [companion report](campaign8_walsh.md) follows the tree question in both directions. An extra saved sum improves twelve fixed eight-point placements by one gate in the exact sample. Paying for the extra setup excludes even a tie with the 20-operation core across **2,670,240** placements. For the sixteen-point search a new separation argument gives matching lower and upper bounds of **57** on four placements. The cheapest previously saved direct program cost 65. The composed core remains cheaper at 56.

Comparing equal-margin placements shows why the extra sum can matter. Which outputs have the same legal first step can change while all the marginal counts stay fixed. With sorted margins the nearest-neighbour score gave 4,372 correct strict rankings and 912 reversals. The squared Gram score gave 996 correct and 2,960 reversals. The labelled controls were much sparser. The scores are useful for choosing where to search, while the legal graph determines the price.

## 5. Execution on new inputs

### Fourteen simultaneous constraints

[The scheduler](eight/execution.py) continues [VI's shared polynomial computation](campaign6_arithmetic.md). The measured work here is integer evaluation and early rejection on the shared graph. EML primitives, symbolic width and elapsed time have different costs. No change to a mathematical predicate or to an EML identity is inferred from a faster evaluation order.

**Calibration and split.** Before scheduling the fresh batches, [time](eight/pricing.py) cached loads, tests and integer addition, subtraction and multiplication with cached reads and a result write for arithmetic. Use medians of nine batches at operand widths 8, 64, 256, 1,024, 4,096 and 16,384. Freeze the [table](../artifacts/campaign8/calibration.json). Sort the two magnitudes by bit length and round each up to a bucket, saturating the last. Isolated costs are proxies for interpreter work.

Exclude all 1,280 tuples from VI and VII. Each new batch contains 96 distinct tuples using [the previous mixture](six/transfer.py) of random inputs, conditioned examples and perturbations of hard controls. Train the frozen orders on seed 801 at width 8. Test on disjoint seeds 802 through 805 at widths 8, 64, 256 and 1,024 respectively. These widths describe the random parts. The largest observed operand on the last batch was 28,673 bits, beyond calibration. All 480 tuples failed at least one equality. The experiment measures rejection cost only.

**Weighted Walsh identity.** Give each computation node, including each final test, a mask $U$ of constraints using it. There are 35 distinct nonempty masks. For each mask let $h_U(f)$ sum the calibrated charges for those nodes on all tuples with failure mask $f$. After a prefix set $S$, the surviving charge for that group is
$$
C_U(S)=\sum_{f\cap S=\varnothing} h_U(f)
      =2^{-|S|}\sum_{T\subseteq S}\widehat h_U(T).
$$
Indeed, the sum of the characters $(-1)^{|T\cap f|}$ over $T\subseteq S$ cancels unless $f\cap S$ is empty. The next constraint $j$ costs $\sum_{U\ni j,\ U\cap S=\varnothing} C_U(S)$ because surviving tuples have already paid every group touching the prefix. This gives an exact subset dynamic program. The implementation compares every value against a direct subset zeta transform at the complement of $S$. A separate planner using explicit survivor and node sets reproduced every optimal order and price, including tie breaks.

**Held-out totals.** Frozen orders use only the training batch. Rebuilt orders have access to full measurements of the batch to be executed. Charge is the sum of the tabulated nanoseconds, expressed in milliseconds. Replay sums the four batch medians of ten timed runs in shuffled order after a warmup. Each pass uses fresh memo tables. Direct residuals, instrumented lazy evaluation and ordinary replay agree on every verdict.

| Order | Tests | Nodes incl. tests | Width charge | Model ms | Replay ms |
|---|---:|---:|---:|---:|---:|
| Printed | 1,454 | 16,997 | 2,305,918,583 | 13.864 | 98.32 |
| Frozen width | 1,126 | 13,186 | 66,655,751 | 3.933 | 50.09 |
| Frozen nodes | 606 | 7,020 | 19,296,297 | 2.009 | 27.72 |
| Frozen calibrated | 733 | 7,628 | 14,272,419 | 1.980 | 27.49 |
| Rebuilt width | 960 | 10,631 | 6,269,492 | 2.951 | 36.36 |
| Rebuilt nodes | 619 | 6,940 | 17,348,817 | 1.929 | 25.58 |
| Greedy calibrated | 663 | 7,134 | 15,111,015 | 1.895 | 25.12 |
| Exact calibrated | 663 | 7,134 | 15,111,015 | 1.895 | 26.53 |

Greedy and exact calibrated chose **identical orders on all four held-out batches**. Their measured time difference gives a direct check on noise under concurrent load. The [orders and charges](../artifacts/campaign8/execution.json) reproduce with the pinned table. [Timings](../artifacts/campaign8/execution-seconds.json) exclude planning from replay. For those same four batches, profiling and pricing used 0.676 s, grouping 0.036 s, the Walsh route 6.606 s, direct zeta 1.968 s and the grouped dynamic program 1.174 s. The separate explicit planner used 2.878 s and greedy planning 0.118 s. The online cost of rebuilding exceeds a single replay. **Reuse a frozen node or calibrated order for one pass.** The transform exposes how failure masks and shared work interact, with no speed advantage here.

### Prime-yield control

The [forward panel](eight/yield_check.py) continues $x^4+x+c$ and $x^5-x+c$ for odd $1\le c\le511$. Use two new 32-input intervals starting at 208 and 240. For the quintic, omit constants sharing a factor with 15 in the fresh shortlist search, since $x^5-x$ is divisible by 3 and 5. Each policy selects 16 constants. Frozen uses the last VII union shortlist. Fresh policies use divisibility masks for primes through 31 and rank by the negative sum of mask sizes, its pairwise inclusion-exclusion correction, the negative exact union size or normalized squared column overlaps. The oracle takes the 16 highest actual yields over all 256 constants in hindsight.

| Panel | Frozen | Single | Pair | Union | Spectral | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| Quartic, 208 | 84 | 86 | 89 | 94 | 25 | 127 |
| Quartic, 240 | 102 | 110 | 104 | 104 | 20 | 135 |
| Quintic, 208 | 100 | 105 | 102 | 104 | 82 | 136 |
| Quintic, 240 | 113 | 111 | 109 | 109 | 52 | 147 |
| Total hits | 399 | 412 | 404 | 411 | 179 | 545 |
| Trial divisions | 18,831,762 | 19,079,393 | 18,832,434 | 18,884,105 | 10,669,822 | — |

Every shortlist went through the same complete trial division **without skipping screened primes**, checked value by value against independent interval sieves. [The record](../artifacts/campaign8/primes.json) includes all selected constants. The spectral shortlist cheaply rejects many composites and returns the fewest primes. The one-hit difference between single and union gives little reason to favour either across new ranges.

## 6. Next experiments

1. **Matrix rank.** For eleven slots and a budget of ten, even full cuts have slack one. Precompute productive classes and estimate the distribution of plane and three-space work on a stratified sample before committing to a census. Use pair-rank histograms to keep genuinely different hosts.
2. **Lifting.** Require transport to preserve additional data, starting with the set of rank-one witnesses. Check whether such edge maps exist before interpreting loop products. The explicit flat frames give a control with the extra requirement removed.
3. **Compilation.** Retain multiple nearly optimal forest assemblies and optimize shared pairs jointly with their selection. Start with the Oh–Kim–Moon reversal. Compare the gain with allowing one more shared layer on the existing forests.
4. **Walsh.** Try one common signed partial sum spanning both halves, and multiple centre choices that reuse most of the same setup. Continue testing for 53. Use the region method to bound or solve the most promising placements and replay all scales.
5. **Execution.** Train on several batches with measured costs above 16,384 bits. Evaluate a fixed order on unseen batches, charging the planner when an order changes. Keep both direct zeta and greedy controls. Track verified prime hits separately from rejection throughput.

## 7. Reproduction

Run at the repository root with Python 3.11 or later and `g++` supporting C++17 and unsigned 128-bit integers. All inputs are in this repository. The matrix census compiles the cut solver into a temporary directory, with five hosts at a time. The compiler reuses the four archived VII forests and rebuilds the edited hosts. The timings are machine dependent. The matrix report records counts without an end-to-end timing.

~~~sh
out=$(mktemp -d)
for panel in matrix transport compiler legal sixteen execution primes
do
    python -B -m composition.campaign8 "$panel" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    diff -q "artifacts/campaign8/$panel.json" "$out/$panel.json" || exit 1
done
python -B -m unittest -v test_composition8 test_composition7 test_parsimony test_composition6
~~~

For a new local calibration, keep it separate from the archived table. The new orders and costs may differ.

~~~sh
python -B -m composition.campaign8 calibration > "$out/calibration.json"
python -B -m composition.campaign8 execution --inputs "$out" \
    --seconds "$out/local-seconds.json" > "$out/local.json"
~~~

The [tests](../test_composition8.py) include brute-force comparisons on small spaces and graphs, loop reconstruction, ordered program replay, a second spanning-tree implementation for the prescribed tours and direct survivor sums for random histograms. They do not repeat the entire census.
