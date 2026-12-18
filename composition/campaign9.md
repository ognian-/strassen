# Gadget composition IX · How much of a construction can survive a change?

**18 December 2026** · [Scope from VIII](campaign8.md#6-next-experiments) · [Digit proposal](campaign9_digits.md) · [Digit results](campaign9_digits_results.md) · [Runner](campaign9.py) · [Evidence](../artifacts/campaign9)

Two choices that looked interchangeable in the previous experiments have different downstream costs. In the lifting problem, choosing coordinates to fit a witness lowers the required tensor rank from three to two. In the compiler, even a forest that costs one more addition on its own can win after sharing. The matrix census also moves the boundary for local searches by one product.

| Line | Result | Boundary of the result |
|---|---|---|
| Matrix rank | **No 11-to-10 substitution in 13,520,780 windows** | Ten 23-product schemes for $3\times3$ multiplication, modulo two |
| Lifting | **Rank two is necessary and sufficient** for a transported witness with freely chosen flat frames | Two fibres, overlap fixed pointwise, obstruction reading preserved |
| Compilation | **12 of 13 hosts improved** by one to three additions | Bounded choice of signed forests, fixed 23 products |
| Walsh | **53 excluded** on 34,816 placements. The four best old placements still need 32 moves in every tested extension containing both old centres | Balanced tree, natural order, full setup charged, half-scale output |
| Execution | Fixed orders shorten replay. Planning still dominates. Fresh union shortlists return **408** verified primes in four panels | 256 held-out tuples, all rejections. Prime yield measured separately |
| [Prime digits](campaign9_digits_results.md) | **Nine** isolated decimal centres. Two-position scoring misses the cost target. Signed carry totals agree on all **514,224** path comparisons | Two new intervals for ranking, ten selected centres for geometry, old suffix blocks for the transform identity |

## 1. Eleven-product substitutions

**A 22-product integer scheme must omit at least twelve terms of each host.** If it retained twelve identical rank-one summands, subtracting them would express the remaining eleven as at most ten products. Reduction modulo two preserves such an equality, including reordering and equivalent factor signs. A shorter edit pads to eleven by keeping some terms unchanged. This argument also applies over coefficients admitting the reduction. It leaves unrestricted rank, different hosts and denominators divisible by two open.

### Sample and coverage

[Rebuild](eight/matrix.py) the four originals and all six integer shear walks used in VIII. Check the 729 ordered integer coefficients and independence of the 23 companion matrices in each binary cut. All ten [pair-rank histograms](eight/corrections.py) differ. Each histogram counts the sorted triples of matrix ranks of componentwise sums of two terms over $\mathbb F_2$. Distinct values separate these hosts under the tested basis changes, transpositions and leg permutations. Windows on different hosts may coincide.

Stratify all $\binom{23}{11}=1,352,078$ masks per host by the largest cut dimension $r$. The [sample](../artifacts/campaign9/sample.json) takes up to 4,096 per host and stratum using a partial shuffle with seed 901. Among 40,960 rank-eight cuts, dimension tests reduced 7,686,618 candidate pairs to 25,772 joins and 7,934 final triple checks. The rank-seven strata were all small enough to finish in the sample. This made a [census](../artifacts/campaign9/matrix.json) practical. It regenerates and matches the entire list of hard masks before reusing those results.

| Host | $r=7$ | $r=8$ | $r=9$ |
|---|---:|---:|---:|
| Courtois–Bard–Hulme | 446 | 180,528 | 1,171,104 |
| Laderman | 74 | 112,826 | 1,239,178 |
| Oh–Kim–Moon | 548 | 172,558 | 1,178,972 |
| Smirnov | 849 | 212,051 | 1,139,178 |
| Smirnov walk 0 | 570 | 163,191 | 1,188,317 |
| Walk 1 | 571 | 166,378 | 1,185,129 |
| Walk 2 | 439 | 150,312 | 1,201,327 |
| Walk 3 | 655 | 168,417 | 1,183,006 |
| Walk 4 | 539 | 158,365 | 1,193,174 |
| Walk 5 | 622 | 178,013 | 1,173,443 |
| **Total** | **5,313** | **1,662,639** | **11,852,828** |

### Why these exclusions suffice

In a cut, let $W$ be the $r$-dimensional span of the matrix slices. Ten products suffice precisely when ten or fewer rank-one matrices span a space containing $W$. Express each slice in such a basis to recover the remaining leg. Write $s=10-r$ and let $U$ be the span of rank-one points already in $W$. The quotient of a minimal covering span by $W$ has dimension at most $s$. Choosing independent representatives in the quotient and eliminating them from the other generators shows that matrices of rank at most $s+1$ must span $W$.

* **One extra dimension.** For $r=9$, [the solver](nine/windows.cpp) rejects 3,628,025 masks by the low-rank span and 2,826,320 by the [pair-count condition](seven/windows.cpp). The latter needs at least $\binom{10-\dim U}{2}$ distinct rank-two sums. Indeed, independent outside representatives modulo $U$ in one class require that many pair differences outside $U$. In the remaining 5,398,483 cases no class generates the missing directions.
* **Two extra dimensions.** For $r=8$, 825 fail the low-rank span. In each nonzero quotient class $q$ form $D_q$ from $U$ and differences of rank-one points in the class. [VIII's split catalogue](eight/planes.cpp) recovers all classes with $g_q=\dim D_q-\dim U>0$. A plane adds at most one further direction, the sum of three representatives. Order the gains $x\ge y\ge z$, allowing zero for an absent third class. If $\dim U+x+2y<7$, skip this and all later second choices. Test the actual third gain, join the spaces, and check a representative triple only at dimension seven. The solver retains VIII's single-class and codimension-one cases. Of 310,442,421 candidate pairs, 980,133 reach the join and 289,691 require a triple check. The plane test excludes all remaining 1,661,814 masks.
* **Three extra dimensions.** For $r=7$, choose a maximum cut with least $\dim U$. Retain independent coordinates on each other leg. Projection onto these active spaces preserves the tensor and can only reduce the number of products. Conversely an active-space decomposition embeds back. The [three-space solver](nine/fano.cpp) enumerates all rank-one points there and groups them by linear reduction modulo $W$. For a quotient subspace of dimension $e=1,2,3$ generated by occupied classes, success means that all its points together with $U$ have rank $7+e$. This checks the whole preimage. Any smaller covering set supplies one such generated quotient.

For the last search, a class has gain equal to the rank it adds to $U$, now **including** its representative. Sort by decreasing gain. Check one class, then the plane on the first two occupied keys $a,b$, then the four remaining possible keys $c,c+a,c+b,c+a+b$. Gains bound the additional rank from above even when the groups intersect. A key of gain greater than one outside the plane can be selected first among the remaining keys. If all remaining gains are one and at least three are needed among four keys, some pair differs by $a$. The same argument applies when at least four of the six keys other than $a$ are needed and all have gain one. Trying one member of each such pair suffices because either generates the same extension. Smaller deficits retain the full singleton search.

The counts at $\dim U=0,1,2,3$ are 1,165, 3,087, 1,046 and 15. The solver formed 8,748,983 plane spans and considered 104,197,389 third choices. Only 9,362,708 required the final rank computation. None succeeded. The five entries of `reasons` in [the runner](nine/matrix.py) count masks passed on, low-rank failures, pair-count failures, line failures and plane failures. The 5,313 passed on are exactly those settled by the three-space search.

## 2. How simple can a transported obstruction be?

[Campaign VIII](campaign8.md#2-loop-transport-of-an-arithmetic-obstruction) found flat coordinates for the five-term lifting failures of trials 2275 and 6213. Each graph has twelve lifts modulo four and three presentation labels. The binary correction equation on label $i$ has derivative $J_i$ and residual $b_i$. A witness $p$ lies in $A_i=\ker J_i^\top$ and reads $\lambda_i(p)=p^\top b_i=1$. Each $A_i$ has dimension 16. Pair intersections have dimension 13 and the common intersection $H$ has dimension 10. An allowed edge map is a linear isomorphism fixing the pair intersection pointwise and preserving the reading. A section chooses one witness per vertex consistent across all edges. Flat maps return every vector unchanged around every loop.

**No mixed edge admits a bijection of the rank-one witness sets under the overlap rule.** [Enumerate](nine/transport.py) the $15^3$ binary product covectors. Call the sets reading one in the three annihilators $W_i$. For each pair enumerate partial bijections by decreasing size. Start with the identity on the overlap and extend the matched vectors by simultaneous elimination. Equal dependencies on both sides are necessary and sufficient. The reading already agrees there. Align the remaining basis vectors by adding a reading-one anchor when necessary. For a nonempty match of span dimension $d$ including the overlap there are $\prod_{j=d}^{15}\frac{2^{16}-2^j}{2}$ extensions, since each new independent image must have prescribed reading.

| Trial | Sizes of $W_0,W_1,W_2$ | Best preserved on 01, 02, 12 | Same without fixing overlaps | Witness counts through rank two |
|---|---|---|---|---|
| 2275 | 3, 1, 4 | 1, 3, 1 | 1, 3, 1 | 89, 31, 94 |
| 6213 | 3, 3, 6 | **2**, 3, 3 | 3, 3, 3 | 98, 98, 142 |

There are eight edges of each mixed type and twelve within labels. Even the equal-sized pair 01 in 6213 fails. Its eight maximum partial matchings give 131,072 extending maps in total. [The archive](../artifacts/campaign9/transport.json) gives bases for a maximizing example on every pair.

**Even one rank-one witness cannot travel consistently.** In both fibres $W_2=W_0\sqcup W_1$. Every vertex of label 2 has neighbours of both other labels. A rank-one choice on a label 0 neighbour already lies in the 02 intersection, so the edge forces the same choice at label 2. The label 1 neighbour forces an element of the disjoint set $W_1$. This obstruction applies even without flatness.

**Rank two suffices with a change of frames.** To exhaust witnesses with at most two terms, group product covectors by $J_i^\top p$. A pair has zero derivative signature and reading one precisely when signatures agree and readings differ. Include individual witnesses and deduplicate. In VIII's flat frames the three coordinate lists have empty intersection in each trial. Explicit examples through rank three have coordinate masks 1026 and 3080 respectively. Their explicit three-term decompositions prove the matching upper bound in those frames.

For new frames use the three overlaps modulo $H$. Choose complements $D,X,Y$ for 01, 02, 12 respectively. Write sums of blocks columnwise. The frames are
$$
F_0=(H,X,X+D),\qquad F_1=(H,D+Y,Y),\qquad F_2=(H,X,Y).
$$
A coordinate match preserves $X$ on 02 and $Y$ on 12. Adding the corresponding two columns recovers $D$ on both sides of 01. The reading vanishes on 01. Take the first vector of $X$ to be a product witness $x\in W_0$. Pick a two-term witness $y\in A_1$ outside 12. Split $y=z+(y+z)$ using $z$ in the 01 complement and $y+z$ in 12. Make these the first vectors of $D,Y$. In both $X,Y$, add the first vector to later vectors of reading one. Thus both blocks read $(1,0,0)$ and matching coordinates preserves the full reading. The common coordinate $2^{10}$ transports $(x,y,x)$.

| Trial | $x$ on 0 and 2 | $y$ on 1 |
|---|---|---|
| 2275 | $(14,2,6)$ | $(14,5,1)+(14,6,7)$ |
| 6213 | $(13,14,6)$ | $(3,2,4)+(13,12,2)$ |

Each triple denotes the outer product of three four-bit vectors. The tests replay the readings at all twelve vertices, both directions of all 36 edges and all 25 fundamental loops on full bases. **The minimum possible maximum rank is two in both examples.** These are maps on the obstruction spaces. A factorwise change of tensor variables would impose additional constraints.

## 3. Choosing the forest with its consumers in view

For each of 39 linear stages, [the compiler](nine/compiler.py) regenerates VII's incumbent. For each subset of two through five inputs it retains the first three tied best signed trees where available, including zero savings. The subset dynamic program keeps up to 32 assemblies within two additions of the best standalone cost, with the old choice always available. This is a bounded search. It skips 57 assemblies with unused inputs or gates and evaluates 1,189 live stage candidates including incumbents.

For each candidate, [VIII's optimizer](eight/corrections.py) enumerates purchases of repeated signed pairs crossing components. For each set of purchases a maximum disjoint matching on each residual form determines the gain. For the second layer, keep the chosen first-layer pairs and their uses, unfold the unshared joins and allow a new repeated pair containing at least one purchased wire. Optimize this second matching the same way. This control does not reopen the first matching. Transpose the output stage and replay all 81 ordered matrix-unit pairs for each selected three-stage circuit. All counts below exclude the 23 products.

| Host | VIII, also fixed forest with two layers | Reselected, one or two layers | VI signed library |
|---|---:|---:|---:|
| Courtois–Bard–Hulme | 80 | 78 | 73 |
| Its edit | 77 | 76 | 71 |
| Laderman | 62 | 62 | 62 |
| Oh–Kim–Moon | 74 | 72 | 71 |
| Its edit | 76 | 73 | 70 |
| Smirnov | 69 | 68 | 66 |
| Its edit | 70 | 68 | 66 |
| Smirnov walk 0 | 78 | 75 | 71 |
| Walk 1 | 76 | 74 | 70 |
| Walk 2 | 77 | 75 | 73 |
| Walk 3 | 78 | 77 | 73 |
| Walk 4 | 77 | 74 | 69 |
| Walk 5 | 76 | 74 | 71 |

**Reselection improves 24 stages.** For the edited Courtois–Bard–Hulme left input, the incumbent costs 22 and exposes no pair. A 23-addition assembly exposes two pairs and finishes at 21. For the edited Smirnov output, $33\to32$ loses to $34\to31$. Only two candidate stages offer a second-layer pair, each saving one addition without improving the winning cost. [All costs, chosen forests and wires](../artifacts/campaign9/compiler.json) are retained.

The Oh–Kim–Moon reversal narrows. The original now costs $(24,17,31)$ and the edit $(24,17,32)$. The signed library still prefers the edit by one. The remaining gap is a concrete test for changing the decomposition of output forms before purchasing pairs. Laderman remains at [its proved floor in this model](campaign7.md#3-a-floor-of-62-additions).

## 4. Crossing the halves of a Walsh tree

Use [VIII's charged model](campaign8_walsh.md#1-what-a-change-on-the-tree-costs) for $H_{16}/2$. Wiring by sign and permutation is free. Charge additions, subtractions and each binary scale operation. Add sixteen doublings to restore $H_{16}$. A centre supplies the half-sum at a sign orientation. Pay for distinct proper internal sums up to sign, then a root addition and halving for each centre. A crossing sum combines two disjoint clade sums from opposite halves for one addition. Its move can be used repeatedly whenever the restriction of the current sign mask to its support agrees with the stored signs up to global reversal.

[The search](nine/walsh.py) uses a balanced tree in natural order. Each setup covers all 2,048 translates of the sixteen row masks modulo row translation and complement. In the first two rows try each of the mask pairs $(255,3840),(15,3840),(15,768)$ with both relative signs. The last five rows use only centres.

| Centres | Crossing choices | Setup | Placements | Forced-tour checks | Best greedy core |
|---|---:|---:|---:|---:|---:|
| 0 | 6 | 17 | 12,288 | 88 | 66 |
| 0, 85 | 6 | 26 | 12,288 | 630 | 61 |
| 0, 255 | 0 | 18 | 2,048 | 0 | 67 |
| 0, 85, 170 | 0 | 27 | 2,048 | 24 | 62 |
| 0, 85, 255 | 0 | 27 | 2,048 | 24 | 62 |
| 0, 85, 170, 255 | 0 | 29 | 2,048 | 0 | 66 |
| 0, 85, 5 | 0 | 28 | 2,048 | 0 | 63 |

**Excluding 53.** In the [legal graph](nine/cross.cpp) a path either avoids all crossing moves or touches an endpoint $p$ of one. In the first case minimize the sum of oriented half distances over the two signs of the destination. For the second, minimize $d(a,p)+d(p,b)$ over such endpoints using full-graph breadth-first distances. This permits any number of crossings. Finally take the minimum with the sum of distances to the nearest centres to account for their contraction.

Doubling a connecting tree and shortcutting gives a terminal tour of at most twice its cost. A minimum spanning tree after deleting the contracted root plus the two cheapest distinct root edges bounds the tour below. This alone excludes 53 on 34,050 placements. On the other 766 use the [prescribed-edge bound](seven/tours.py). A doubled tree can start along the unique path between the prescribed terminals, deferring intermediate terminals to their return visits. Vertex potentials cancel after subtracting twice their sum. Every [saved certificate](../artifacts/campaign9/walsh.json) exceeds twice the remaining move budget. An independent Kruskal implementation checks the integer bounds.

**What happens to the four old minima?** For $z=1331,1340,1382,1385$ and each of ten setups containing 0 and 85, split the sorted row code into halves before translation. Around each terminal take an open graph ball of integral radius at most its distance to the contracted root. Shrink radii so that $r_i+r_j\le d(i,j)$ across groups. Try both visit orders, keeping the larger radius sum. No edge can touch both open regions, since that would give a path of length at most $r_i+r_j-1$. The solver verifies separation, collapses the exterior of each region to a free vertex and [solves the two smaller connection problems](eight/regions.cpp). The costs add as a lower bound because they bill disjoint edges.

All 40 cases give $16+16=32$ moves. Replaying VIII's paths gives exactly 32 in every case. The totals including setup are 58 through 61. The inherited paths have one to four unused setup gates. Removing those simply recovers VIII's 57. Among 32 greedy paths per setup selected by bounds and region membership, 114 of 544 use every wire and the best such cost is 63. Every emitted circuit passes ordered dyadic replay including the final scales. The direct incumbent remains 57 and the composed eight-point construction costs 56. This search leaves arbitrary circuits and other trees open.

## 5. Execution on fresh inputs

### Fourteen constraints on a shared arithmetic graph

Extend the [timing table](../artifacts/campaign9/calibration.json) with 32,768, 65,536 and 131,072-bit buckets using the same median-of-nine primitive measurements as VIII. Exclude all 1,760 earlier tuples. Pool 64 tuples each at widths 64, 1,024 and 2,048 with seeds 901–903 for training. Record this pool under key 900. Freeze the resulting orders and evaluate four disjoint batches of 64 at widths 128, 768, 1,536 and 4,096 with seeds 904–907. The peak operand widths were 57,351 in training and 3,593, 21,501, 43,012 and 114,684 in evaluation. All are covered. All 448 tuples fail at least one constraint.

[The runner](nine/execution.py) compares the [Walsh survivor identity](campaign8.md#5-execution-on-new-inputs) on 35 shared-node groups against direct zeta summation at every prefix. A separate dynamic program over explicit survivors agrees on every calibrated optimum and order. The training optimum and greedy order coincide. On fresh batches greedy differs from the calibrated optimum on seeds 904 and 907. The total difference in model cost is only 5,661 ns.

| Order | Tests | Nodes | Model ms | Replay ms | Planning s |
|---|---:|---:|---:|---:|---:|
| Printed | 960 | 11,226 | 50.089 | 43.85 | 0 |
| Fixed width | 732 | 8,081 | 2.029 | 19.56 | 13.975 |
| Fixed nodes | 407 | 4,710 | 1.860 | 10.44 | 3.283 |
| Fixed calibrated | 471 | 4,944 | 1.446 | 10.48 | 15.471 |
| Fixed greedy | 471 | 4,944 | 1.446 | 10.48 | 3.204 |
| Adaptive width | 642 | 7,024 | 1.561 | 15.98 | 6.697 |
| Adaptive nodes | 440 | 4,633 | 1.380 | 10.09 | 3.235 |
| Adaptive calibrated | 454 | 4,688 | 1.185 | 10.11 | 7.550 |
| Adaptive greedy | 467 | 4,750 | 1.191 | 9.59 | 1.891 |

[Timings](../artifacts/campaign9/execution-seconds.json) sum four replay medians, each from nine shuffled runs after warmup. Identical orders share a timing. Planning includes profiling and, where required, pricing, once for fixed orders and on every batch for adaptive orders. The calibrated rows use explicit survivor planning. Replacing the adaptive planner with zeta or Walsh and the group dynamic program costs 16.20 or 34.74 seconds respectively for identical orders. The one-off [31.15-second calibration](../artifacts/campaign9/calibration-seconds.json) is separate. Planning already dominates without it. These are measurements on a shared machine with variable load. Small timing differences carry little weight. The useful result is the transfer of a fixed order to wider operands. The experiment measures rejection on an integer graph, without changing an EML identity.

### Verified polynomial prime yield

The [independent panels](nine/primes.py) take 32 consecutive $x$ values starting at 272 and 304 for $x^4+x+c$ and $x^5-x+c$. Choose sixteen odd constants from 1 through 511, restricting the quintic to $\gcd(c,15)=1$. Freeze VIII's union list from start 240 as a control. Fresh rankings use divisibility through 31. Use the same full trial division on all 512 values per shortlist, including screened primes in the divisor list. Confirm every label with an independent interval sieve. The hindsight bound uses the best sixteen constants by actual hits in the allowed pool.

| Degree, start | Frozen | Single | Pair | Union | Spectral | Hindsight |
|---|---:|---:|---:|---:|---:|---:|
| 4, 272 | 99 | 101 | 90 | 102 | 20 | 127 |
| 4, 304 | 93 | 95 | 100 | 100 | 22 | 114 |
| 5, 272 | 90 | 96 | 93 | 95 | 49 | 127 |
| 5, 304 | 101 | 111 | 111 | 111 | 48 | 129 |
| Hits | 383 | 403 | 394 | **408** | 139 | 497 |
| Trial divisions | 29,335,182 | 31,185,096 | 30,818,990 | 31,141,876 | 14,275,476 | — |

[The shortlists](../artifacts/campaign9/primes.json) count verified evaluations. The spectral score here rewards normalized overlap of small-prime masks. Its low verification work accompanies many early rejections. The five-hit union lead over single across four panels is small. The [digit experiment](campaign9_digits_results.md) has its own objective and budgets.

## 6. Next experiments

1. **Start with the compiler.** Use the two Oh–Kim–Moon output stages as a small target. Expose alternative residual expressions with identical coefficients, and choose decompositions and purchases together. Check whether the extra freedom recovers the signed library's preference for the edit. Then test all thirteen hosts under one fixed search budget.
2. **Lifting.** Turn the adapted frame construction into a criterion on three overlaps. Test it on other fibres, including ones with more than three presentations. Compare unrestricted flat frames with maps induced by actual changes in the three tensor factors. Report edge feasibility before loop behaviour.
3. **Matrix rank.** For twelve slots and budget eleven the largest cuts need a plane and seven-dimensional cuts allow four extra directions. Count strata first. Sample the expensive cases and measure how many survive the best of three cuts. Run the same screen on windows of the edited hosts where independent orbits add coverage. A 22-product search keeping twelve old terms is already excluded on the ten hosts here.
4. **Walsh.** Try *replacing* an internal sum or sharing work between two eight-point transforms while holding setup cost fixed. The four exact cases show the price of retaining every old sum. Seek a live 55 or better to improve on composition and retain 53 as the stronger target.
5. **Execution.** Freeze the inexpensive trained order as a reusable artifact. Test a planner on a small training subsample and count how many subsequent replays are needed to recover its cost. Keep the polynomial prime yield panels and the rejection benchmark separate.
6. **Digits.** Close the scored isolation race under its stop rule. For geometry, form a complex whose faces are legal in several bases. Compare cycles after fixing the integer vertices and then the signed carry data. Test whether any cycle invariants remain after imposing the [Work2 relations from VII](campaign7_walsh.md). Use the observed difference between distance two and actual square preservation as a control.

## 7. Reproduction

Run at repository root with Python 3.11 or later and `g++` supporting C++17 and unsigned 128-bit integers. All inputs are in this repository. The C++ programs build in temporary directories. The archived [sample](../artifacts/campaign9/sample.json), [calibration](../artifacts/campaign9/calibration.json) and [isolation data](../artifacts/campaign9/isolation.json) are the default inputs to the matrix, execution and geometry panels respectively. To regenerate dependencies in order while holding measured prices fixed, run the following.

~~~sh
out=$(mktemp -d)
cp artifacts/campaign9/calibration.json "$out/"
for panel in sample matrix transport compiler walsh execution primes isolation geometry
do
    python -B -m composition.campaign9 "$panel" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    diff -q "artifacts/campaign9/$panel.json" "$out/$panel.json" || exit 1
done
python -B -m unittest -v test_composition9 test_digit_pilot test_composition8 \
    test_composition7 test_parsimony test_composition6
~~~

For local timing calibration use a fresh directory. Orders and model prices can change with the machine.

~~~sh
local_run=$(mktemp -d)
python -B -m composition.campaign9 calibration > "$local_run/calibration.json"
python -B -m composition.campaign9 execution --inputs "$local_run" \
    --seconds "$local_run/execution-seconds.json" > "$local_run/execution.json"
~~~

The [new tests](../test_composition9.py) compare the three-space pruning with 252 small exhaustive searches, compare 72 larger line and plane cases with earlier implementations, and repeat one hard window in its original coordinates. They also replay the lifting sections, the three sets of selected circuits per host, prescribed tours and saved Walsh programs. The arithmetic and digit checks include disjoint inputs, budget ledgers, boundary divisors, carry masks from modular wraps, support counts from direct pair enumeration and symmetry of transported faces. The commands above rerun the census separately from the tests.
