# Gadget composition VII · Which changes can buy a saving?

**18 December 2026** · [Scope and pilot](campaign7_plan.md) · [Walsh, parsimony and path geometry](campaign7_walsh.md) · [Previous results](campaign6.md) · [Reproduction](#6-reproduction)

**A 22-product integer algorithm for $3\times3$ multiplication must replace at least ten products of each of the four original hosts.** We also reached six more hosts by changing ten products of Smirnov, then excluded every nine-slot shortening there. This is a local bound. There is no 22-product construction here.

There is a separate obstruction to saving **additions**. In the three-stage model, Laderman's 62 additions are optimal throughout the orbit of invertible binary changes of basis on the contracted indices. The proof uses a relaxation that allows every XOR helper. The most useful search directions now are product changes and circuits outside that model.

The [companion report](campaign7_walsh.md) gives the other main result. A tour bound and a three-path obstruction rule out the 53-operation target in all **24,576** sixteen-point placements of the twelve families tested. At eight points only one of 23 tree shapes attains the best cost. The reverse experiment uses signed subtree sums to improve three of the four matrix forest plans.

| Scope | Evidence |
|---|---|
| A · Replacements | [Nine-slot census and shear histories](../artifacts/campaign7/matrix.json) |
| B · Lifts | [Four complete fibres, moves and obstruction masks](../artifacts/campaign7/contact.json) |
| C, L · Compiler | [Basis bounds and executable forests and DAGs](../artifacts/campaign7/compiler.json) |
| D, E, F, G · Geometry | [Incidence, nonuniform Gamma laws and Work2 relations](campaign7_walsh.md#3-what-survives-a-local-rotation) |
| H, I, J · Execution | [Polynomial, EML and constraint batches](../artifacts/campaign7/execution.json) |
| K, L · Walsh | [Eight-point census](../artifacts/campaign7/trees.json), [sixteen-point certificates](../artifacts/campaign7/dense.json) and [overlapping requests](../artifacts/campaign7/boxes.json) |

## 1. Nine-product windows

The [runner](seven/windows.py) reconstructs the original signed factors from [VI's stored programs](../artifacts/campaign6/compiler.json), checks all 729 ordered integer coefficients and verifies that the 23 companion matrices in each cut are independent over $\mathbb F_2$. Slot indices start at zero. The low bit comes first. Products outside a window stay fixed. A shortening on fewer slots would also give one on nine by retaining additional products. Any integer solution reduces to a binary solution with at most as many products.

Write $W$ for the row space of a cut of the residual in matrix coordinates, $r=\dim W$ and $s=8-r$. Independence lets us represent $W$ in 23 slot coordinates simultaneously for every window. The [cut filter](seven/windows.cpp) starts with a largest cut. Its report stores triples `[largest rank, first exclusion code, count]`. It may also use a different cut to exclude a window.

1. **Cut**, code 1. A negative $s$ rules out eight products.
2. **Span**, codes 2 and 3. If eight rank-one matrices span a space containing $W$, take an independent subset. In those coordinates $W$ satisfies at most $s$ independent parity equations. Solve for the pivots. Setting each free variable alone gives generators of weight at most $s+1$, hence matrix rank at most $s+1$. Test the span of all such matrices in $W$. Code 2 is the tight case $s=0$.
3. **Pair count**, code 4. For $s=1$ let $U$ be the span of the rank-one points in $W$. If $U\ne W$, an extension needs $q=r+1-\dim U$ rank-one points independent modulo $U$. They all lie in the same outside coset. Their pair sums are distinct, nonzero and in $W$. Rank one would put the sum in $U$, contradicting independence. Thus $W$ contains at least $\binom q2$ rank-two points.
4. **Extension by one dimension**, code 5. For each rank-two matrix in $W$, try its six ordered decompositions into two rank-one summands. These are exhaustive because the two right factors must be an ordered basis of the two-dimensional row space and then the left factors are determined. For a first summand $a$, test whether $U$ and all $w\in W$ with $a+w$ of rank one span $W$. This is necessary because all outside points differ from $a$ by such vectors. The previous step guarantees a pair to try.
5. **Remaining extensions**, code 0. For every survivor of the filter the largest cut has rank six. [Minimum-basis enumeration](search.py) in the active spaces exhausts the remaining two dimensions. No binary solution survived. The archive stores every mask passed to this solver and its accumulated work counters.

| Host | Cut | Tight span | Low rank | Pair count | One dimension | Remaining |
|---|---:|---:|---:|---:|---:|---:|
| Courtois–Bard–Hulme | 277,414 | 502,959 | 8,978 | 10,478 | 17,296 | 65 |
| Laderman | 318,436 | 467,906 | 5,562 | 7,104 | 18,142 | 40 |
| Oh–Kim–Moon | 268,644 | 508,616 | 8,111 | 11,190 | 20,506 | 123 |
| Smirnov | 244,142 | 523,306 | 10,062 | 14,763 | 24,767 | 150 |
| Six edited Smirnov hosts | 1,668,763 | 3,002,542 | 44,045 | 66,688 | 119,928 | 1,174 |

Every host contributes $\binom{23}{9}=817,190$ windows. The 8,171,900 windows include overlaps between hosts. The tests independently enumerate possible outside directions on 500 smaller matrix spaces and exercise all three positive-slack rejection codes.

**Getting beyond the original radius.** Use [signed two-term shears](steering.py) on a shared factor. At each step maximize the number of missing original triples up to product order and unit signs. Shuffle ties with seeds 0 through 5, stopping at ten changes or fifteen steps. The six runs ended at four changes on Courtois–Bard–Hulme, zero on Laderman and five or seven on Oh–Kim–Moon. Smirnov reached ten in 7, 10, 6, 7, 6 and 8 steps. All six endpoints also lose ten original binary triples. The archive gives each pair of slots and its new integer factors. This search does not exhaust the shear graph or settle other hosts, rational coefficients with even denominators or ten-slot substitutions.

## 2. Cancellations across a lifting fibre

Take the four trials in [VI](campaign6.md#2-a-rank-jump-at-any-binary-digit) where the stronger term-by-term test failed. For each normalized solution $z$ modulo four, put $b_z=(T-F(z))/4\bmod 2$ and let $J_z$ be the derivative modulo two. A single binary mask $p$ would certify failure throughout the fibre if
$$
p^\top J_z=0,\qquad p^\top b_z=1
$$
for every $z$. Changing representatives shifts $b_z$ by a derivative image. The test is independent of that choice. With the zero-one lift of $p$ the aggregate discrepancy reads four modulo eight. Individual terms may contribute.

[The computation](seven/fibres.py) stacks these equations, eliminates over $\mathbb F_2$ and searches the signatures of all $15^3$ nonzero product covectors for a solution with one or two summands. The mask is a binary tensor, with XOR between summands. The archived residues use its zero-one lift.

| Trial | Normalized mod-four lifts | Orbits of shared-leg moves | Smallest common reading |
|---|---:|---|---|
| 2275 | 12 | 12 | Inconsistent linear system |
| 4519 | 4 | Four singletons | $(9,2,9)+(9,12,3)$ |
| 5045 | 40 | Two of size 12 and sixteen singletons | $(3,11,6)+(13,11,14)$ |
| 6213 | 12 | 12 | Inconsistent linear system |

For 4519 the five residues are always $(4,0,4,0,0)$ and the target reads four. For 5045 the sum always reads four and the target reads zero. On 2275 and 6213 one product mask per binary presentation suffices, with only two distinct masks needed in each trial. The lack of a common linear reading is compatible with every lift failing.

For the orbit calculation fix the first odd entry of each input leg to one, absorb both units into the third leg and sort terms. When two primitive legs agree up to a unit, align them, then shear the other two factors by opposite elementary operations with coefficients 1, 2 or 3 modulo four. Include both directions and all shared legs. The program checks closure and reverse edges against the full enumeration. These are orbits under the specified moves. A single orbit can still require different ambient readings because even the derivative image can change along it.

## 3. A floor of 62 additions

Consider a live three-stage circuit computing the two separate lists of 23 input forms, multiplying corresponding entries and applying the output map. Signs, copies and permutations are free. Each binary addition or subtraction costs one. The bound also allows arbitrary XOR overlap after reduction. It does not cover mixing the bilinear stages, free general linear maps or a different product decomposition.

**Basis changes.** In row-major matrix coordinates transform each factor triple by
$$
(A,B,C)\mapsto(P A Q^\top,\ Q^{-\top} B R^\top,\ P^{-\top} C R^{-1}).
$$
The two actions on each shared index are dual, so the ordered matrix tensor stays fixed. Over $\mathbb F_2$ each basis has 168 choices. Permuting its rows simply permutes coordinates in both incident factors. Sorting the rows leaves 28 choices, giving $28^3=21,952$ triples. Each stage depends on two choices. [The enumerator](seven/orbit.py) computes 784 bounds per stage and combines them.

**One helper is enough to test the threshold.** On each stage the 23 required binary vectors are distinct and nonzero. At most nine come free as unit vectors. A program with at most 15 gates can therefore have at most one gate outside the demands. Close the available set under every XOR that produces a demand. If stalled with one spare gate, enumerate all possible XORs of the available set and repeat closure with that helper. Advancing all feasible demands before the helper cannot remove a valid continuation. Repeated values and zeros can be removed or wired for free. Each stage needs at least **16** gates for every basis pair. The histogram records lower bounds, with 65 triples reaching the combined bound of 62.

**Reversal.** Apply the third test to the transpose of the actual output map. A live graph with $m$ used inputs, $n$ outputs and $g$ binary gates reverses in $g+n-m$ gates by summing at fan-outs. There are $2g+n$ uses and $m+g$ live sources. Here the actual output uses all 23 products and emits nine coordinates. The 16-gate dual bound therefore forces at least 30 output gates. Together this gives $16+16+30=62$. Reduction proves the same floor for integer basis changes invertible modulo two in this model. The checked original circuit attains it.

### Signed forest experiment

For each of the twelve original stages, deduplicate demands up to sign. Partition the nine inputs into disjoint components of at most five leaves. Each component stores all signed subtree sums of an unordered binary tree with $k$ leaves for $k-1$ additions. The parent of the root has state zero. A leaf has state $u_i r_i$ where $u_i=\pm1$ is its fixed orientation and $r$ the demand. For an internal node and parent state $a$, minimize
$$
D_v(a)=\min_{b\in\{-1,0,1\}}\bigl(|a-b|+D_L(b)+D_R(b)\bigr).
$$
A leaf costs $|a-u_i r_i|$. Each difference gives that many signed references to the subtree. Summing along the root path recovers the required coefficient. Deduct one join per distinct nonzero row. This prices separate residual assembly. A subset program picks the highest net gain, leaving singletons free.

[The compiler](seven/forest.py) considers 227,880 signed components per stage up to overall sign. For each profitable support it checks the winning tree's complete orientation table by Walsh convolution. Group rows by support, histogram their negative bits and convolve with the ternary cost table on that support. XOR shifts the leaf orientation. This is a second way to price all orientations, with direct lookup used in the inner search.

| Original host | Pilot flat blocks | Nested, cap 5 | VI compiler with proposals | Proposed subtree sums | Present in returned DAG | Used at least twice |
|---|---:|---:|---:|---:|---:|---:|
| Courtois–Bard–Hulme | 86 | 84 | 73 | 12 | 7 | 6 |
| Laderman | 74 | 74 | 62 | 12 | 12 | 6 |
| Oh–Kim–Moon | 88 | 78 | 71 | 16 | 15 | 15 |
| Smirnov | 74 | 70 | 66 | 10 | 9 | 9 |

The table includes reversal. Uses refer to the stored orientation of each stage, including the output dual. The winning forest sums already occur in VI's available alphabet. We also offered up to twelve new roots of locally profitable components per stage, 132 in total. None appears in the returned DAGs. All four costs equal VI on the same hosts. The [earlier product edits](campaign6.md#3-compiling-with-internal-cancellation) remain separate. Both circuit families pass liveness, integer transpose and ordered replay on all 81 pairs of matrix units. Timing separates forest selection, DAG planning and replay.


## 4. Reuse on new inputs

[The execution panel](seven/execution.py) continues [VI's conventions](campaign6_arithmetic.md). The [timings](../artifacts/campaign7/execution-seconds.json) are observations from one machine under concurrent load. Width charges, arithmetic gates, EML gates and seconds answer different questions.

### Polynomial yield and state

Use $x^4+x+c$ and $x^5-x+c$, all 256 odd constants through 511 and the next three disjoint intervals of length 32. Each plan selects 16 constants. Freeze the union ranking from the first VI interval, reuse the preceding interval's ranking, or rebuild using masks for the eleven primes through 31. The rolling plan starts with VI's final interval. Trial division with the same unscreened verifier for all three agrees with the independent interval sieve. The marginal control rebuilds from the sum of the eleven mask sizes.

| Degree | Start | Frozen | Rolling | Rebuilt union | Marginal | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| 4 | 112 | 111 | 117 | 122 | 122 | 142 |
| 4 | 144 | 119 | 120 | 122 | 127 | 149 |
| 4 | 176 | 98 | 97 | 107 | 106 | 131 |
| 5 | 112 | 124 | 113 | 119 | 118 | 152 |
| 5 | 144 | 104 | 103 | 107 | 111 | 144 |
| 5 | 176 | 110 | 118 | 119 | 116 | 145 |
| **Prime values** | | **666** | **668** | **696** | **700** | **863** |

Frozen, rolling and rebuilt union needed 12,548,331, 12,679,821 and 12,898,202 divisions. A rebuilt mask table uses 352 residues per interval and 2,816 or 1,507 mask lookups after fixed-divisor filtering. Across all six panels, forming masks and ranking by union took about 3.5 ms, against 1.41 s for unscreened confirmation of the newly selected constants. Candidate generation, sieve construction and the independent labels are separate. A higher prime count can itself increase trial division work.

The pair and spectral rankings gave 679 and 289 hits. At equal **total** small-prime incidence the spectral statistic wins 1,393 unequal-yield comparisons, loses 1,046 and ties 99. Matching all eleven labelled marginals leaves **zero** unequal-yield comparisons. This is insufficient to credit the spectral statistic with useful discrimination at fixed margins.

For each family keep the base polynomial's difference table across all 96 points. Replace only the constants at interval boundaries. The code checks every output against integer evaluation and independently initializes each interval. Pay for one triangular setup, 95 steps with updates and a final read. Each family emits 1,536 values. The host writes 385 or 481 registers including initialization. Residue masks, comparisons and divisions are extra.

| Family | Arithmetic direct | Restart | Carry | EML direct | Restart | Carry |
|---|---:|---:|---:|---:|---:|---:|
| Quartic | 1,824 | 1,983 | 1,941 | 21,216 | 13,104 | 11,344 |
| Quintic | 1,920 | 2,118 | 2,050 | 28,128 | 16,104 | 13,048 |

Direct shared arithmetic is still cheaper. Carry wins under the formal $E(a,b)=\exp(a)-\log b$ [lowering](eml.py). Only source arithmetic is executed. A symbolic EML gate count supplies no numerical stability guarantee.

### Fourteen simultaneous constraints

Five batches of 128 fresh tuples use seeds 701 through 705 and widths 4, 16, 64, 128 and 4 for the random parts. Exclude all 640 VI tuples and each preceding batch. The [sampler and planner](six/transfer.py) retain conditioned examples and perturbations of hard controls. Every tuple failed at least one equality. Independent direct and lazy predicates agree per tuple. This measures early rejection.

| Order | Tests | Nodes including tests | Width charge | Replay ms |
|---|---:|---:|---:|---:|
| Printed | 2,438 | 28,578 | 109,400,933 | 17.90 |
| Rebuilt for fewest tests | 781 | 16,644 | 91,345,705 | 10.91 |
| Frozen for fewest nodes | 1,041 | 12,298 | 30,250,562 | 7.54 |
| Rebuilt for fewest nodes | 1,041 | 12,298 | 30,250,562 | 7.49 |
| Frozen width | 2,042 | 24,998 | 11,434,474 | 15.56 |
| Previous width | 1,943 | 22,064 | 9,955,082 | 13.45 |
| Greedy, rebuilt | 2,064 | 23,457 | 11,027,472 | 14.24 |
| Exact width, rebuilt | 1,879 | 21,533 | 8,796,321 | 13.22 |

Frozen orders come from VI seed 601. Previous width starts at 605. Greedy maximizes fresh rejections per incremental width charge. The width model pays the product of operand bit lengths for multiplication and the maximum for addition or subtraction. The exact planner uses the subset of constraints already checked to determine survivors and paid nodes. Its 573,440 transitions across five batches cost 3.45 s. Greedy used 595 transitions and 38 ms. Profiling added 205 ms to either rebuilt width policy. The replay column sums batch medians of seven ordinary lazy interpreter runs with fresh memo tables, excluding instrumentation and planning. **Reuse the node order for this one-pass interpreter.** Rebuilding for width wins its own model and costs far more than one pass.

## 5. Next experiments

* **Matrix rank.** Move to ten slots on the same hosts. For slack two, assign outside rank-one points to the three nonzero quotient classes. Pairs in one class constrain the rank-two catalogue and triples across the three classes constrain rank three. First measure how many compatible triples survive.
* **Lifting.** On 2275 and 6213 transport a local probe and its derivative annihilator along each elementary change. Test agreement around loops. The inconsistent stacked equations give a control against claiming a constant ambient reading.
* **Compilation.** Search product changes beyond the basis orbit. Allow a residual correction shared between two demands across a forest boundary. Compare on the same host and then on edited products.
* **Walsh.** Use two centres or overlapping saved sums. Run the forced-tour and median filters on the resulting legal graph before spending time on path search. Test labels on new placements with many matches at identical margins.
* **Execution.** Train a cost model on measured operator times, then freeze it before the next width shift. The fresh-node baseline and unscreened verifier remain essential controls.

## 6. Reproduction

Use Python 3.11 or later and `g++` with C++17 and unsigned 128-bit integers. Run at the repository root. The [runner](campaign7.py) uses VI's archived integer circuits, trial tensors and training panels. No network or original corpus download is required. The geometry panel verifies the read-only Work2 archive when supplied. Without it the compact reconstruction records `verified=false`.

~~~sh
export COMPOSITION_WORK2="$HOME/poly_complex/poly_complex/evidence"
out=$(mktemp -d)
for panel in matrix contact compiler trees geometry dense boxes execution
do
    python -B -m composition.campaign7 "$panel" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    diff -u "artifacts/campaign7/$panel.json" "$out/$panel.json" || exit 1
done
python -B -m unittest -v test_composition7 test_parsimony test_composition6
~~~

Compare deterministic reports separately from timing files. The [tests](../test_composition7.py) include a second spanning-tree implementation for all sixteen-point certificates, a brute-force extension test, circuit replay, lift checks and an explicit accounting of the two interval boundaries. The [pilot](campaign7_plan.md) and its report are retained for comparison.
