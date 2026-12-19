# Gadget composition XII · Pricing shared work

**19 December 2026** · [Scope from XI](campaign11.md#6-next-experiments) · [Digits, RDIC, Fox H and set unions](campaign12_math.md) · [Evidence](../artifacts/campaign12) · [Runner](campaign12.py) · [Checks](../test_composition12.py)

**Smirnov walk 2 now takes 23 products and 67 additions** in a verified integer program for $3\times3$ matrix multiplication. The improvement comes from changing the host. On a fixed host, refitting the forest made no further difference in these trials.

If the caller needs only some entries of the answer, the best program can change again. There are 511 nonempty requests. Selecting a program by pairwise inclusion–exclusion wastes work on 350 of them. Computing the union of the required gates gives an exact price. The [companion report](campaign12_math.md) follows the same question back to arithmetic geometry, where even the meaning of an intersection requires care.

| Experiment | Outcome in the tested model |
|---|---|
| A · Compiler | Two more edits take the XI winner from 70 to 67 additions |
| B · Lifting | Twelve cycles admit a product section on each spanning tree and fail when closed |
| C · Matrix rank | All 6,656 sampled windows excluded. First pass and sample together exclude 6,657,744 of 10,623,470 |
| D · Walsh | 56 remains sharp with separately chosen schedules. Requiring different active forms costs 57 |
| E · Execution | Validation catches a shift before deployment and misses the same shift after deployment |
| [F · Digits](campaign12_math.md#f-route-components) | Eight minimal joint deletions remove the four and another eight produce an eight |
| [G · RDIC](campaign12_math.md#g-lifting-a-common-parity-class) | All 7,560 incremental extensions agree with fresh elimination. A fixed certificate catches 100 of 136 failures |
| [H · Fox H](campaign12_math.md#h-partly-shared-clocks) | Two half orders recover all 60,366 observed weight vectors. Last-use eviction preserves full arithmetic savings at 232 slots |
| [I · Set unions](campaign12_math.md#i-the-geometry-of-inclusionexclusion) | A triple zero conceals sixteen incorrect intersection terms. Exact unions price all three computational applications |

## A. Two edits after the first improvement

The [search](twelve/compiler.py) starts twice, once from the original Smirnov walk 2 and once after XI's edit 8 on zero-based slots 12 and 22. Enumerate every path of length zero, one or two of the [two-slot shears](steering.py). The edit index is local to the current host. In both runs the selected continuation is `[1, 4]`. From the XI start these are slot pairs $(3,15)$ and $(4,21)$.

| Start | Paths including root | Distinct ordered hosts | Minima at 0, 1, 2 edits | With $x_1-x_4-x_5$ forbidden | Selected stage costs |
|---|---:|---:|---|---|---|
| Original | 119 | 62 | 72, 70, 69 | 73, 71, 69 | 22, 17, 30 |
| After edit 8 | 195 | 97 | 70, 69, **67** | 71, 69, **67** | 21, 16, 30 |

The original run's selected path passes through **71**, although 70 is available at depth one. The second run's selected path goes through 69. The union contains 128 ordered hosts, also 128 after sorting sign-normalized terms. Their binary signatures give at least 90 basis orbits. Signature equality alone leaves the orbit question open.

Price 235 distinct stage problems. For each stage compare the original IX forest, a fresh fit to the edited demands, and both alphabets pooled with the refit's additional candidates. Use [XI's signed forms and cancellation rules](campaign11.md#1-compiler) in each solve. Charge the third stage after transposition. The largest pooled solve visited 350 states. Every host has the same total in all three libraries. The finite solver establishes minima inside each library.

Banning XI's marked left wire costs one addition on 69 of 128 hosts. It costs zero on both winners. On these winners each of the six and five optional wires respectively can also be avoided individually at the same price. Simultaneous removal is a separate question.

The [archive](../artifacts/campaign12/compiler.json) stores every path and stage. To replay the 67, use `winners[1]`, result 74 and its three stage indices. The checks reconstruct the shears, verify each signed linear circuit and its transpose, and test all 81 ordered matrix-unit pairs on every host.

## B. A failure that needs a whole cycle

Use the [XI edge criterion](campaign11.md#2-lifting). At each vertex choose a binary product covector reading one in the annihilator of the derivative columns. On each prescribed overlap, if either witness belongs to the overlap the two witnesses must coincide. These conditions suffice on trees by extending bases along edges. Failure on a cycle proves impossibility even before imposing flatness.

The [enumerator](twelve/transport.py) shrinks an infeasible edge set to an inclusion-minimal one by deletion. Every other minimal conflict omits some member of that set. Branch on every such omission, memoize edge subsets and prune feasible subsets. This enumerates all minimal conflicts for the edge criterion. Test every spanning tree by containment of a conflict. For a minimal cycle, rebuild actual frames after **each** single-edge omission and check that all remaining maps fix their overlaps pointwise.

| Trial | Minimal conflicts by number of edges | Product trees / total | Minimal cycles |
|---|---|---:|---|
| 2275, 6213, 4, 12, 17, each | 1 of size 2 | 2 / 3 | None |
| 107 | Sizes 2 through 7 give 1, 5, 9, 16, 12, 4 | 6,626 / 11,664 | Six of length 6 |
| 364 | Sizes 2 through 9 give 1, 4, 5, 23, 25, 4, 3, 5 | 6,780 / 11,664 | Five of length 6 and one of length 8 |

For example, use the cycle $0,1,7,4,5,3,0$ in 107 or $0,3,5,8,2,1,7,6,0$ in 364. Impose only those edges. Every spanning tree admits a flat rank-one section. Closing the last edge forces rank at least two. Restricting [X's flat frames](../artifacts/campaign10/transport.json) gives the upper bound. On the full graphs smaller obstructions already exist. The [new certificates](../artifacts/campaign12/transport.json) include assignments, edge lists and the tree frames.

### A three-label control

In a binary $4\times4\times4$ space put $a_i=e_{iii}$ for $i=0,1,2$ and $u=e_{303}+e_{033}$. Take
$$
 A_i=\langle u,a_{i-1},a_i\rangle,\qquad
 b=e_{303}+a_0+a_1+a_2
$$
with subscripts modulo three. The two incident axes are the only products reading one. A component in $u$ gives a rank-two slice at third coordinate 3. Choosing a common axis pairs the two endpoints of its edge, so a product section would be a perfect matching of a triangle. Deleting any edge suffices for feasibility. In each fibre assign $u$ coordinate 1 and the three axes their labels 3, 5, 7 in binary coordinates. The two incident labels together with 1 form a basis, every reading is the first bit, and shared vectors have the same coordinates. This gives a flat rank-two section. The control is constructed separately from the digit presentations.

### Unequal dimensions

Retain a common dimension of 17 and a reading-preserving projection with one right inverse per vertex. Charge each directed overlap the codimension of its fixed space. At a dimension-18 destination the image is a hyperplane. Count the largest subset of incoming overlaps whose sum has dimension at most 17. Each omitted overlap costs at least one. With a fixed projection also require that sum to avoid the kernel line. Extend the sum to a complement of the line. This realizes the fixed-projection optimum because every noncontained overlap loses exactly one dimension. Dimension-17 destinations are already fixed.

| Trial | XI | Optimize inverses only | Change projection too | Lower bound | First attaining seed |
|---|---:|---:|---:|---:|---:|
| 2 | 15 | 9 | 8 | 8 | 1212 |
| 9 | 13 | 9 | 8 | 8 | 1208 |

Try XI's projection constructor with seeds from 1201 through 1300, stopping on equality. Both minima hold for this loss and retained dimension.


## C. Fourteen-slot substitution

A binary replacement of fourteen terms by at most thirteen would give a rank-at-most-thirteen tensor on the selected slots. Work on the thirteen [basis-inequivalent hosts](campaign8.md). [Count](twelve/strata.cpp) all $\binom{23}{14}=817{,}190$ masks on each host and sort their three flattening ranks. At a cut of rank nine a hypothetical independent cover can have four extra directions. That gives fifteen possible nonzero quotient labels. Thirteen points need not repeat a label, so XI's forced-pair argument cannot be applied directly.

### Full first pass

Let $W$ be the matrix slice space and $U$ the span of its internal rank-one matrices. In any rank-one span covering $W$ we can extend a basis of $U$ chosen from these points to a rank-one basis, by drawing the remaining elements from the cover. Quotient by the column span of $U$ or its row span. Both choices annihilate $\dim U$ independent products, leaving budget $13-\dim U$. The [screen](twelve/sieve.cpp) checks the selected surviving cut when within two of this budget. Use rank, internal spanning at zero slack, and the previous line and plane tests. A pass is inconclusive.

| Largest cut | Population | Excluded on first pass | Unresolved on first pass | Of these with no internal point |
|---|---:|---:|---:|---:|
| 8 | 26,387 | 49 | 26,338 | 2,874 |
| 9 | 10,597,083 | 6,653,086 | 3,943,997 | 194,114 |
| Total | 10,623,470 | 6,653,135 | 3,970,335 | 196,988 |

There were 9,111,070 calls to the low-slack tests. The [histograms](../artifacts/campaign12/matrix.json) give counts and one example per bin, keyed by largest cut and maximum internal span dimension across the cuts, with $-1$ for exclusion. The [stratification](../artifacts/campaign12/strata.json) includes all rank triples and the actual sample masks.

### Stratified projections

Take 256 masks per host and largest rank without replacement, using partial shuffles with MT19937 reset to seed 1201 on each host. The stored masks fix the experiment. Equal quotas oversample rank eight and give no population estimate without reweighting.

For each internal point, the same basis argument permits annihilating either factor to reduce the budget to twelve. When a factor is unknown, restrict to active spaces by applying retractions to a putative decomposition. The factors occurring on each leg must span its active space. Projecting away any occurring factor must leave a tensor of rank at most twelve. Accumulate independent directions passing the tests and exclude if they cannot span. This argument reuses the [XI projection tests](eleven/project.cpp) only after the budget has dropped. It allows different covers for different necessary conditions.

Measure the first direction in isolation, then try a **second** projection on the survivors with budget eleven. On the projected tensor test its internal factors, then spanning on the already projected leg first and the other legs cyclically. This order keeps larger cuts available to reject the second projection. An exploratory run recursively applying all of XI’s deeper checks was stopped because it spent substantial work on third directions before finishing the second-direction comparison.

The [sample](../artifacts/campaign12/sample.json) rows give the mask, internal point count summed over cuts, reason code, first screens, calls testing for a second projection, nested spanning directions, extension probes, plane tests and first-leg candidates revisited in the second spanning pass. The [driver](twelve/project.cpp) resets the cache per mask. Codes 1 and 3 mean failure on a forced factor or a spanning test at the first stage. Codes 2 and 4 are the corresponding failures with the second projection enabled. Zero leaves the case open.

| Largest cut | First forced | First spanning | Second forced | Second spanning | Open in sample |
|---|---:|---:|---:|---:|---:|
| 8 | 0 | 0 | 2,805 | 523 | 0 |
| 9 | 3,194 | 132 | 2 | 0 | 0 |

**Every sampled tensor needs fourteen products over the binary field.** Each has its original fourteen-term decomposition for the upper bound. The projection comparison ran on all samples, including 8 rank-eight and 2,039 rank-nine masks already excluded by the first pass. Thus the sample adds 4,609 distinct exclusions. Across the two experiments **3,965,726 windows remain open**, including 23,018 at rank eight. This is a sample result for the deeper test.

The cost difference is large. At rank nine the second stage needed just three calls and 56 nested spanning directions. At rank eight it needed 133,820 calls and 14,483,168 nested directions. The 456 rank-eight samples with no internal point accounted for 13,740,249 of those directions (94.9%). The most expensive by this count needed 32,385. Prioritize a faster way to reject these cases before a complete fourteen-slot census.

## D. Schedules on opposite sides of the Walsh interface

Choose each of four programs independently from the 242 eight-point schedules of VII. Two process the raw halves $x,y$. Two supply the suffixes on $x+y,x-y$. A suffix starts at an [XI predecessor-closed boundary](eleven/walsh.py). It asks for the early values read by late operations or by the outputs. Match values by the exact vector of twice their coefficients, up to sign. Sums at different scales remain distinct. The interfaces are sets of values, so both raw halves must supply the union of the two requests.

For suffix $P$ write $B_P$ for its interface and $b_P$ for its number of late operations plus $|B_P|$ crossing operations. Let $m_R(B)$ count the distinct producer gates needed by $B$ in raw program $R$, infinite for an unavailable value. Then the core cost is
$$
 b_P+b_Q+m_R(B_P\cup B_Q)+m_S(B_P\cup B_Q)
 \ \ge\ (b_P+\min_T m_T(B_P))+(b_Q+\min_T m_T(B_Q)).
$$
This follows by monotonicity of dependency cones even when the two raw programs differ.

The [search](twelve/walsh.py) checks 350,457 boundaries and 5,079,144 eligible boundary–producer matches. No individual score is below 28. Exactly 313 score 28 and 219 score 29. This excludes 55 and leaves $\binom{314}{2}+313\cdot219=117{,}688$ unordered pairs with lower bound at most 57. Exchange of the sum and difference arms preserves the cost. Price the union on every feasible pair. When distinct raw form sets are required, use the cheapest producer and the cheapest outside its class. This minimizes the sum because each arm has the same feasible producers.

| Requirement | Minimum before final scaling |
|---|---:|
| Independent choices, equality allowed | 56 |
| Different source schedule IDs for the suffixes | 56 |
| Different sets of crossing values | 57 |
| Different sets of live suffix gate values | 57 |
| Different sets of live raw gate values | 57 |

Schedule IDs can differ solely in discarded work. The last three conditions are tested separately. The [circuits](../artifacts/campaign12/walsh.json) include signed operations, required masks, outputs and the final sixteen scale restorations. Each is checked on the integer Walsh map. The lower bound applies to this library and interface. Unrestricted intermediate mixing remains open.

## E. When does retraining repay the decision?

Use [IX's frozen order and calibration](ten/execution.py). Each of 36 independent seeds from 1201 through 1236 produces 16 training, 16 validation and 64 test inputs. Alternate 256 and 1,024 bits within each group. Check disjointness and direct constraints. Accept the new order when it saves at least 10% of validation nodes. Both validation passes are charged. The final batch is used only for evaluation.

| Population | Accepted / 6 | Frozen nodes | Always retrain | After validation |
|---|---:|---:|---:|---:|
| Box | 0 | 3,072 | 3,072 | 3,072 |
| Shift | 6 | 12,672 | 3,840 | 3,840 |
| Late | 6 | 21,120 | 9,984 | 9,984 |
| Mixed | 6 | 12,244 | 7,558 | 7,558 |
| Switch before validation | 0 | 3,072 | 9,984 | 3,072 |
| Drift after validation | 6 | 3,072 | 9,984 | 9,984 |
| Total | 24 | 55,252 | 44,422 | **37,510** |

Use [XI's four populations](campaign11.md#5-execution). Both change tests train on late examples and end with box inputs. Only the validation population changes between the two designs. All 2,304 final inputs fail the predicate. The [evidence](../artifacts/campaign12/execution.json) measures rejection work on these distributions.

The [timing ledger](../artifacts/campaign12/execution-seconds.json) charges the median of three training runs and five validation decisions. Measure replay with fifteen shuffled runs after warmup. Divide training plus decision time by positive median savings per batch and round up. The accepted shift orders require eleven more 64-input batches to break even in this run, late orders nine and mixed orders 16–26. No drift case repays the decision. Rejected orders still incur training and validation overhead. The selected policy takes fewer replay nodes overall and loses on a single deployment batch once setup is counted. Wall times depend on machine load.

### Forward polynomial controls

Freeze the XI union shortlist at start 432. Compare it with fresh rules on 32 values per constant and sixteen constants per shortlist. Use $x^4+x+c$ and $x^5-x+c$, rebuild masks through 31 and verify every yield by trial division and an independent interval sieve. See [selected constants and work](../artifacts/campaign12/primes.json).

| Degree and start | Frozen | Single | Pair | Union | Spectral |
|---|---:|---:|---:|---:|---:|
| 4 at 464 | 104 | 103 | 101 | 101 | 35 |
| 4 at 496 | 102 | 110 | 97 | 103 | 23 |
| 5 at 464 | 91 | 92 | 93 | 93 | 46 |
| 5 at 496 | 79 | 89 | 88 | 88 | 44 |
| Total | 376 | **394** | 379 | 385 | 148 |

The single rule leads on these intervals, after the frozen rule led in XI. Keep both controls. These four panels do not establish a stable ranking.


## F–I. What carries over

The [companion report](campaign12_math.md) gives the route-deletion census, the four-chart obstruction and its dual, the clock and storage calculations, and the set-union analysis. The union of dependency cones is an exact ledger for a fixed program. The union of parity classes requires genuine intersections in the marked domain. In both applications low-order intersection counts can give a wrong decision.

## Next experiments

1. **Compiler and coverage.** Start from the 67-addition program. Separate lowering the full price from resynthesizing common partial-output requests. Compare with the exact pruned prices on all 511 requests.
2. **Lifting.** On the twelve cycles, impose additional overlaps systematically. Test when local feasibility suffices for flat maps and when a loop condition alone obstructs them.
3. **Matrix rank.** Test a rank-nine sweep first. At rank eight, cache by the two-dimensional quotient on one leg and compare the number of distinct tests on the 456 samples without internal points.
4. **Walsh.** Allow one shared form outside the two raw schedules. A price of 55 would have to bypass the present per-arm lower bound.
5. **Execution.** Use a small rolling validation block to detect late drift. Charge every probe and compare to staying frozen for the same number of batches.
6. **Digits.** Start from the eight-producing pairs and localize the mod-sixteen dual. Check whether a third deletion can create a higher exponent. Keep the endpoint and kernel controls separate.
7. **RDIC.** Predict four-way failures with a small library of marked dual rows and measure both missed cases and the cost of each extra certificate.
8. **Fox H.** Test the rank-nine two-coefficient observation on larger bounded profiles to locate its first collision. Compare other jet orders under a fixed slot budget.
9. **Inclusion–exclusion.** Test when a zero of the diagonal at one comes from a labelled redundancy and when different terms cancel only after diagonalization. Use this distinction in choosing which intersections to compute.

## Reproduction

Run at repository root with Python 3.11 or later and `g++` supporting C++17 and unsigned 128-bit integers. The [runner](campaign12.py) reads earlier campaign archives in place. The default XII prerequisites come from [the checked-in evidence](../artifacts/campaign12). These commands regenerate all fourteen panels in dependency order into a fresh directory. Timing files are machine-specific and separate from the exact records. The projection sample is the longest step and uses up to ten workers.

~~~sh
out=$(mktemp -d)
for panel in strata matrix sample compiler transport walsh execution primes digits refine union rdic fox reuse
do
    python -B -m composition.campaign12 "$panel" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    diff -q "artifacts/campaign12/$panel.json" "$out/$panel.json" || exit 1
done
python -B -m unittest -v test_composition12 test_composition11 test_rdic_fox_pilot \
    test_composition10 test_composition9 test_digit_pilot test_composition8 \
    test_composition7 test_parsimony test_composition6
~~~

For a shorter replay use `python -B -m unittest -v test_composition12`. This verifies the archived witnesses, counts and selected projection records. Rebuild the panels to repeat the complete searches.
