# Gadget composition XI · Which choices have to agree?

**19 December 2026** · [Scope from X](campaign10.md#6-next-experiments) · [RDIC and Fox H proposal](campaign11_rdic_fox.md) · [Companion report](campaign11_math.md) · [Evidence](../artifacts/campaign11) · [Runner](campaign11.py) · [Checks](../test_composition11.py)

**No 13-to-12 replacement exists in any of the 14,872,858 binary windows tested.** This completes the census on thirteen 23-product hosts for $3\times3$ matrix multiplication. Keeping 23 products while changing two of them is still useful. On Smirnov walk 2 it gives a verified 70-addition implementation.

The two historical lines earned a narrower place in the next campaign. A marked lift detects 32 failures hidden by separate tests. A shared clock leaves the highest integer logarithms unchanged yet changes the first half-integer term. These are different ways to test what happens when two calculations have to use a common choice.

| Experiment | Result | Decision |
|---|---|---|
| A · Compiler | 26 improving edits on eight hosts. Seven edit costs benefit from the expanded alphabet | Continue edit selection with wire removal controls |
| B · Lifting | Two overlaps already force rank two on each of seven components | Continue on sparse identifications |
| C · Matrix rank | 14,872,858 exclusions with no unresolved windows | Sample fourteen slots before considering a census |
| D · Walsh | 55 excluded in 589,824 placements. Moving the sharing boundary attains 56 | Change the permitted sharing operations |
| E · Execution | Training on two inputs suffices on one controlled shift and is unreliable on the mixture | Retain the frozen baseline and test selective retraining |
| [F · Digits](campaign11_math.md#f-changing-the-digit-complex) | The four at 3,085,553 survives deletion of decimal source squares and all single route deletions | Localize minimal joint deletions |
| [G · RDIC](campaign11_math.md#g-real-dimensional-incidence-and-common-lifts) | 32 strict intersections at modulus eight. All 558 incremental updates match | Continue common lifts and incremental work |
| [H · Fox H](campaign11_math.md#h-mixed-scales-exact-inverse-data-and-repeated-gamma-factors) | 21 clock pairs separate. Reusing Gamma prefixes saves 46.9% of rational arithmetic | Continue coupling and storage tests. Keep the inverse as a control |

## 1. Compiler

Use [X's forest alternatives](campaign10.md#1-choosing-expressions-and-purchases-together) with the full signed subform library. For each demand on the IX forest take all ternary assignments within one term of minimum and add every nonzero ternary sum of two terms they expose. Include the IX circuit wires on the original stages. The [solver](eleven/compiler.py) closes all signed two-parent rules on the resulting alphabet. It aborts if the state limit of one million is reached. All runs closed. The largest unedited solve visited 422 states. The minima are conditional on these finite alphabets.

Replay the forward and transposed maps and the 81 ordered matrix-unit pairs. The inputs cost their forward additions and the output costs its transposed additions. Every product edit is one of the existing two-slot shears. Keep the original forest and recompute the candidates for the changed demands. Unchanged stages reuse the unedited optimum. Reprice the same edit with the signed library alone. The table shows the best **strict** improvements, with edit slots and circuits in the [archive](../artifacts/campaign11/compiler.json).

| Host | Before | Edits | Improving | Best signed edit | Best expanded edit |
|---|---:|---:|---:|---:|---:|
| Courtois–Bard–Hulme | 73 | 6 | 1 | 71 | 71 |
| Oh–Kim–Moon | 71 | 12 | 1 | 70 | 70 |
| Smirnov walk 0 | 71 | 10 | 5 | 69 | 69 |
| Walk 1 | 70 | 10 | 3 | 68 | 68 |
| Walk 2 | 72 | 10 | 5 | 71 | **70** |
| Walk 3 | 73 | 8 | 4 | 71 | 71 |
| Walk 4 | 69 | 10 | 4 | 68 | 68 |
| Walk 5 | 71 | 10 | 3 | 69 | 69 |

The two previously edited hosts in the first two families and both original and edited Smirnov give no strict gain. Laderman has no such edit. Over all thirteen hosts the unedited signed, X and expanded totals are 906, 905 and 905. Taking the cheaper of the incumbent and its best edit on each host gives **891**. The aggregate counts hosts with multiplicity even if a walk can reach a previously seen program.

**Ablation.** Forbid each non-input, non-demand wire used by the selected circuit individually, then solve again. Six of 82 such tests cost one extra addition, the other 76 cost zero. For the eight selected improving edits six of 47 cost one. Zero means an equal-price circuit can avoid that particular wire. The tests do not establish that all zero-cost wires can be removed at once.

**Walk 2 by hand.** Edit index 8 changes zero-based slots 12 and 22. Its stages cost $(22,17,31)$ instead of $(23,18,31)$. The left-input wire $x_1-x_4-x_5$ lies outside the signed library and costs one addition to forbid both before and after the edit. The same edit costs 71 with the signed library. All seven of the 124 edits where the expanded price beats the signed control are on this walk.

## 2. Lifting

For each label use [X's binary correction equations](campaign10.md#2-a-criterion-for-three-overlaps-and-a-test-on-larger-fibres). Let $A_i$ be the covectors annihilating the digit derivative columns, and write $\lambda(x)=x^\top b$. Reconstruct the derivative spaces and enumerate all $15^3$ nonzero binary product covectors. Keep those in each $A_i$ reading one. On an edge $ij$ the two witnesses must be equal if either lies in $H=A_i\cap A_j$. Otherwise a basis of $H$ can be extended in each space by the respective witness. Use the reading-one vector to clear the remaining readings. This gives an invertible, reading-preserving edge map fixing $H$ pointwise.

For a tree, propagate aligned bases from a root. The test is then sufficient for flat transport, since a tree has no additional loop conditions. For a graph with cycles the test is used as a necessary condition. On the full graphs [X's rank-two frames](../artifacts/campaign10/transport.json) give the upper bound. Each singleton edge admits a product section. In every case the [new search](eleven/transport.py) finds **two** edges with no common product section. Thus the same two edges already force rank two, even before imposing loop conditions.

| Trial | First incompatible edge pair, labels from zero | Trees with rank one / tested | Example quotient / ambient dimension |
|---|---|---:|---:|
| 2275 | 02, 12 | 2 / 3 | 22 / 19 |
| 6213 | 02, 12 | 2 / 3 | 22 / 19 |
| 4 | 01, 02 | 2 / 3 | 22 / 19 |
| 12 | 01, 12 | 2 / 3 | 22 / 19 |
| 17 | 01, 02 | 2 / 3 | 22 / 19 |
| 107 | 03, 36 | 12 / 18 | 42 / 24 |
| 364 | 67, 68 | 8 / 18 | 42 / 24 |

Here the quotient is $\bigoplus_i A_i$ modulo the differences of the two copies of each retained overlap vector. It maps onto $\sum_i A_i$. A common frame factoring through that ambient sum would fix even the omitted overlaps and contradict the two-edge lower bound. Thus the extra dimensions really permit smaller witnesses on the successful trees. The full graph has quotient dimension equal to the ambient sum. For nine labels the table samples trees obtained by rotating a deterministic edge ordering. For three labels it includes every tree. [The evidence](../artifacts/campaign11/transport.json) gives explicit sections and bases, including the tree $01,02$ for trial 2275.

**Unequal fibres.** On trials 2 and 9 construct a common binary map $P:\mathbb F_2^{64}\to\mathbb F_2^{17}$ with the reading as first row. The restrictions to the eight labels are surjective. A chosen right inverse $S_i$ at each label gives transport $S_jP$ with identity round trips on $\operatorname{im}S_i$. Each trial loses one line at each of four 18-dimensional labels. Of the 24 directed original overlap restrictions, 15 in trial 2 and 13 in trial 9 lose one fixed dimension. The others fix the entire overlap. The archive records the lost lines and both dimensions on each edge. These are explicit retractions with the stated losses. They do not give invertible maps on the full unequal spaces.

## 3. Matrix rank

Use the [same thirteen distinct hosts](eight/corrections.py) over $\mathbb F_2$. A window fixes thirteen of the 23 terms and asks whether their sum has a decomposition with at most twelve products, allowing arbitrary binary factors. The remaining ten terms stay fixed. All three lists of 23 companion matrices are checked for independence on each host. This permits rank calculations in slot coordinates. The result is a local exclusion for this host set. It gives no general lower bound of 23 on multiplication rank.

### Sample and full pass

Enumerate the $\binom{23}{13}=1,144,066$ masks of each host and stratify by largest flattening rank. The [strata](../artifacts/campaign11/strata.json) retain sorted cut-rank triples and up to 256 sampled masks per host and maximum, using seed 1101. On the [3,328 rank-nine draws](../artifacts/campaign11/sample.json) the low-rank span excludes 116 and the forced-line calculation excludes 3,206. Of 49,967 candidate extensions only 16,324 require a plane test. Six sampled windows have five independent internal points on the chosen cut and survive this test. Applying [projection directly](../artifacts/campaign11/projection.json) clears all 3,328, including fourteen with no internal point on any cut.

The [full pass](../artifacts/campaign11/matrix.json) interleaves cheaper exclusions. Columns are mutually exclusive first reasons. The last column goes to the second pass.

| Maximum rank | Windows | Low span | Internal projection | Pair projection | Line extensions | Remaining |
|---:|---:|---:|---:|---:|---:|---:|
| 9 | 14,705,854 | 255,458 | 13,948,240 | 282,363 | 210,737 | 9,056 |
| 8 | 166,999 | 0 | 91,812 | 0 | 0 | 75,187 |
| 7 | 5 | 0 | 0 | 0 | 0 | 5 |

### Why a pair can remove two products

For one cut, let $W$ be its $r$-dimensional slice space and $U$ the span of the internal rank-one points of $W$, of dimension $u$. A budget-$B$ cover yields a space $S$ spanned by rank-one matrices with $W\subset S$ and $\dim S=r+e\le B$. Start a rank-one basis of $S$ with an internal basis of $U$. This is allowed because any rank-one point of $W$ already belongs to $S$, and the slices can be re-expanded in the new basis.

Group all remaining basis points by nonzero label in $S/W$. In each group add its first member to each of the others. Those differences and the internal basis are independent in $W$. Every difference has rank two because a rank-one difference would belong to $U$. Thus the span of points of rank at most two has dimension at least
$$
 r+e-(2^e-1).
$$
For $B=r+3$ this is at least $r-4$, in particular five at rank nine. If $u<r-4$, a pair is compulsory.

* [Internal projection](eleven/fast.cpp) annihilates the column span or the row span of $U$ on one companion leg. This removes at least $u$ products. A cut still exceeding budget $B-u$ gives an exclusion.
* For a candidate rank-two difference outside $U$, the two constituents of any rank-one split span its known row and column spaces. Annihilate these together with the corresponding span of $U$ and use budget $B-u-2$. Surviving differences together with $U$ must still span at least $r-4$ dimensions.
* [Line extension](eleven/cover.cpp) enumerates unordered splits over the binary field and deduplicates their labels modulo $W$. Adjoining one constituent $a$ increases rank by one and leaves at most two spare products. The new low-rank span must have dimension at least $r$ by the same count. Since $a+w$ of rank at most two forces $w$ of rank at most three, it suffices to augment the old low span by $a$ and qualifying rank-three directions. Run [IX's line and plane test](nine/windows.cpp) on survivors, now allowing ten independent slices.

### Finishing all 84,248 remaining masks

[The second pass](eleven/project.cpp) tries each internal point separately and then distinct pairs in one cut, killing one factor on each of the two companion legs. When that fails, project along possible product directions. A decomposition can be restricted to the active factor spaces by linear retractions. Its factors must span each active leg. A direction whose quotient cannot fit budget eleven cannot occur. If surviving directions fail to span an active leg the original window is impossible. Repeat on a projected tensor at budget ten when needed. The tests can return undecided when the spare budget is too large. Only an exclusion closes a mask.

| Maximum rank | One internal | Two internal | Direction span | Internal then deeper | Direction then deeper | Open |
|---:|---:|---:|---:|---:|---:|---:|
| 9 | 8,970 | 86 | 0 | 0 | 0 | 0 |
| 8 | 69,412 | 217 | 5,521 | 37 | 0 | 0 |
| 7 | 0 | 0 | 0 | 3 | 2 | 0 |

For example mask **3763405** on Oh–Kim–Moon and on its edit has no internal point on any cut. Each replay makes 7,571 directional queries. The [test](../test_composition11.py) rebuilds both and checks the second-level exclusion. Across the two full passes of the projection panel the cache served **425,310 cross-host hits**, keyed by all nine binary slices and the remaining budget within a mask bucket. The rank-nine sample control is separate. Positive controls supplied 30 known covers each at budgets ten, eleven and twelve. All survived the applicable screens.

## 4. Walsh

The operation model is [the charged legal graph](campaign8_walsh.md#1-what-a-change-on-the-tree-costs) for $H_{16}/2$. Wiring permutations and signs are free. The budgets below include the setup and exclude sixteen final doublings, restored in the ordered-output checks. This is separate from the matrix multiplication product count.

### Two clade changes

Make one local rotation in each eight-leaf half of the natural balanced tree. Each half has six proper internal clades with two replacements apiece. Use all $12^2$ choices for each centre set. An independent XOR translation of the three low address bits in each half is an affine permutation of the four-bit address. It permutes Walsh characters up to sign. With centres 0 and 85 the first translation must be even to preserve both centres. The [enumerator](eleven/walsh.py) checks the code and groups trees by the images of their clades. This leaves four and six representatives.

| Centres | Setup | Placements | Requiring prescribed-edge tours | Requiring directed cuts | Best live greedy core |
|---|---:|---:|---:|---:|---:|
| 0 | 16 | 294,912 | 87,296 | 7,808 | 66 |
| 0 and 85 | 25 | 294,912 | 35,520 | 1,760 | 64 |

Counts include orbit multiplicity. On each representative take all 2,048 placements modulo translation of the target row set and complement. Apply the metric bound, then [X's potential-weighted tour and directed cut bounds](campaign10.md#4-a-replacement-experiment-for-walsh-circuits). A directed cut separating a terminal from the root needs an entering arc. Arc-disjoint entering sets charge distinct steps of an oriented connecting tree. All 290 representative cases left after tours reach $56-\text{setup}$ cuts within eight orders. A second run rebuilds each packing from its key and checks every directed arc. [The archive](../artifacts/campaign11/walsh.json) retains the tour potentials and winning cut keys. All 240 sampled greedy programs are live.

Thus **55 is excluded** in this two-change family. The lower bound leaves open a cost of 56. The greedy programs only give upper bounds.

### Moving the butterfly

Start with two copies of each of VII's 242 archived eight-point schedules. Enumerate predecessor-closed sets of gates performed before changing basis from $(x,y)$ to $(x+y,x-y)$. Convert a pair of earlier wire values once if used by any later operation or needed as outputs. Share both converted values among all those consumers. Perform the remaining linear operations in the new basis. The [sharing data](../artifacts/campaign11/sharing.json) count **350,457** such choices. One winning boundary per schedule is recompiled and checked on ordered unit inputs.

For an eight-point core of cost $c$ with $b$ crossing wires this costs $2c+2b$. Each output on the sum side factors through those $b$ sums. That map has rank eight, so $b\ge8$. The smallest $c$ here is 20. The best costs across schedules are 62 on 184 schedules, 60 on 50, 58 on seven and **56** on one. Its eight minimum boundaries include the mixed set of zero-based wires $0,2,3,4,6,7,8,11$. The stored program costs 72 including the doublings. Further moves of this same boundary cannot save the next operation.

## 5. Execution

Use [the frozen order](ten/execution.py) from IX and X, the same computation graph and IX's calibration. For each of four populations make six disjoint splits, alternating 256 and 1,024 bits, with 16 training inputs and 64 held out. Train on prefixes of lengths two, eight and sixteen. The ordinary box uses uniform unsigned integers. The shifted box enforces $y=n+l+v$ and $e=2n+p+q+z$. Late examples perturb one of $b,s,t$ in the existing near solution. The mixture draws from all three populations. Seeds and orders are in the [deterministic record](../artifacts/campaign11/execution.json). All 1,536 held-out decisions are rejections. Instrumented execution and ordinary replay agree with direct constraint evaluation.

| Population | Frozen nodes | Train 2 | Train 8 | Train 16 | Splits with positive replay savings at 2 / 8 / 16 |
|---|---:|---:|---:|---:|---|
| Box | 3,072 | 3,072 | 3,072 | 3,072 | 3 / 3 / 3 |
| Shift | 12,672 | 3,840 | 3,840 | 3,840 | 6 / 6 / 6 |
| Late | 21,120 | 18,908 | 9,984 | 9,984 | 4 / 6 / 6 |
| Mixed | 12,112 | 15,628 | 9,099 | 8,014 | 1 / 4 / 6 |

Each row totals 384 held-out inputs. [Timing](../artifacts/campaign11/execution-seconds.json) uses the median of three plans including profiling and pricing, and fifteen shuffled replays after warmup. Identical orders share a timing. Divide planning time by the positive saving against frozen execution and round up to get the estimated number of 64-input batches to break even. No saving is recorded as `null`. Timing differences on the ordinary box are noise-sensitive given identical node counts and calibrated charges.

On the shift, two training examples always put constraint zero first instead of seven. Estimated repayment takes two to three batches. On late examples eight training inputs consistently choose constraint ten first, with repayment in four to five batches. On the mixture sixteen examples recover their cost in 13 to 61 batches in this run. Two examples can increase the actual work. Continue with the frozen order unless repeated workload evidence supports adapting it. This experiment provides no acceptance-rate benchmark.

### Forward polynomial controls

For $x^4+x+c$ and $x^5-x+c$ use the next two 32-input intervals and sixteen constants per shortlist. Freeze the X union selection at start 368. Rebuild the masks through 31 and compare the single, pair, union and spectral rules. Every selected value is trial-divided from the first prime and checked by an independent interval sieve. The [records](../artifacts/campaign11/primes.json) retain the constants and work.

| Degree and start | Frozen | Single | Pair | Union | Spectral |
|---|---:|---:|---:|---:|---:|
| 4 at 400 | 95 | 91 | 91 | 89 | 12 |
| 4 at 432 | 92 | 91 | 84 | 90 | 26 |
| 5 at 400 | 101 | 101 | 96 | 102 | 44 |
| 5 at 432 | 100 | 95 | 97 | 97 | 43 |
| Total | **388** | 378 | 368 | 378 | 125 |

The frozen shortlist wins this small forward comparison. Keep the two simple polynomial families as controls.

## 6. Next experiments

1. **Compiler.** Start from the 70-addition Walk 2 program. Refit the forest after the edit and compare two-step edit selection with and without the forced wire. Count distinct hosts separately.
2. **Lifting.** Enumerate minimal incompatible edge sets on larger components. Seek a cycle where every tree admits a rank-one section and the full graph fails. For unequal fibres minimize lost overlap dimensions at fixed retained rank.
3. **Matrix rank.** At fourteen slots and budget thirteen the largest cut has at least four spare products. The previous repeated-label argument can fail with fifteen available labels. Sample projection and the work of a second direction first.
4. **Walsh.** Try different gate sets on the two halves or a shared intermediate outside the paired linear schedule. Retain the live 55 target and the 56 control.
5. **Execution.** Use a held-out decision to keep or reject retraining. Charge for the decision itself and compare with frozen replay on the next mixtures and forward polynomial intervals.
6. **Digits.** Remove whole route components and find minimal joint deletions affecting the factor four. Retain the two endpoint rules and their kernel controls. Keep the prediction experiment closed.
7. **RDIC.** Test whether the marked dual rows anticipate obstructions on new chart stacks. Price updates including construction of the flags. Compare the smallest incompatible overlap sets with their individual feasibility tests.
8. **Fox H.** Test coupling when only a subset of modes shares a clock. Compare the half-order detector with direct exponential controls. Recompute the same regular jets under a storage limit with last-use eviction.

## 7. Reproduction

Run at repository root with Python 3.11 or later and `g++` with C++17 and unsigned 128-bit integers. [The runner](campaign11.py) builds in temporary directories, using up to ten host workers for the first matrix pass and five workers for projection. Each panel can read its prerequisites from the checked-in archive. The following commands instead regenerate XI in a fresh directory, retaining earlier campaigns as inputs. The full matrix search is the longest step. Timings depend on the machine and are separate from exact results.

~~~sh
out=$(mktemp -d)
python -B -m composition.rdic_fox_pilot > "$out/rdic_fox_pilot.json"
diff -q artifacts/campaign11/rdic_fox_pilot.json "$out/rdic_fox_pilot.json" || exit 1
for panel in strata sample matrix projection compiler transport walsh sharing execution primes digits rdic fox
do
    python -B -m composition.campaign11 "$panel" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    diff -q "artifacts/campaign11/$panel.json" "$out/$panel.json" || exit 1
done
python -B -m unittest -v test_composition11 test_rdic_fox_pilot test_composition10 \
    test_composition9 test_digit_pilot test_composition8 test_composition7 \
    test_parsimony test_composition6
~~~

For a short replay use `python -B -m unittest -v test_composition11 test_rdic_fox_pilot`. Coverage tests reconcile the large census through its counts, masks and projection outcomes. Recreate `matrix` and `projection` to recompute every exclusion. The digit experiment reads the compact Work2 and digit evidence already in the repository. No external checkout is required.
