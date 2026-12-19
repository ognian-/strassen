# Campaign XX · Which summaries survive the next operation?

19 December 2026 · [Scope and poly_complex sources](campaign20_plan.md) · [Standing scope](campaign19.md#recommended-next-experiments) · [Arithmetic proofs](campaign20_math.md) · [Walsh proof](campaign20_walsh.md) · [Driver](campaign20.py) · [Archive](../artifacts/campaign20) · [Tests](../test_composition20.py)

**Three formal radical orders recover a nonnegative seven-mode Fox H product, and two can fail.** On six modes each of seven natural additional readings admits a strictly positive collision, including each member of the pilot's successful pair taken alone. The direction experiment gave another all-length result. In the two-position setting, different cyclic nullities force the rectangular box bound to be exact under the hypotheses below.

The operational question from the fold assessment was whether equal summaries support the same later decisions. The answer depends on the decision. For example, 61,173 Walsh classes determine a price on the new placements. Even after including price in the summary, none of 79,573 indistinguishable pairs has a common optimal move tree.

| Line | Outcome |
|---|---|
| A · Compiler | Broader input and output choices preserve all 511 curves in the tested menus |
| B · Overlaps | All 42,906 sections decided on 34,002 connected cyclic graphs |
| C · Binary rank | Ten exclusions in the full 2,641 rank-eight windows, 2,623 in the larger rank-nine sample |
| [D · Early corrections](campaign20_walsh.md) | 56 core gates remain optimal with a third gate combining both mixed parents |
| D · Trees and rotations | A twelve-bit conditional code. Graph bounds certify 690,807 unchanged held-out prices |
| E · Validation | Frozen six-batch probing loses to period nine on twelve fresh streams |
| [F · Digits and RDIC](campaign20_math.md#f-five-added-digit-bases-and-the-base-48-identity) | 12,078,881,250 strict five-base improvements. Base-48 proof tested through two deletions |
| [G · Directions](campaign20_math.md#g-unequal-cyclic-nullities-force-equality-with-the-box-bound) | No gap for the five new cyclic pairs at any length |
| [H · Fox H](campaign20_math.md#h-three-orders-are-sharp-for-seven-fox-h-modes) | Seven-mode proof, seven scalar counterexamples, six-mode height-five certificate |
| [I · Unions](campaign20_math.md#i-changing-the-union-panel) | Replayed 61,440 queries and 37,530 first-consumer changes. An axis change splits 68 insertion summaries |
| J · Jones | 771 new masks. Comparison dimension at least 96,200 for width and 96,180 for calibrated charges |
| J · Chiral coefficients | For five or more labels every singleton probe is necessary under the stated numeric pricing |
| K · Planning updates | Exact order and multiplicity through 54 edits. Fewer states but slower aggregate planning on the measured batches |

## J. Jones failure masks and comparison ranks

[Constructions](twenty/variations.py) · [Projected ranks and actual tuples](../artifacts/campaign20/variations.json) · [XIX coordinate proof](campaign19.md#closing-the-472-dimensional-gap)

For a tuple with failure mask $F$ and a node used by tests in $U$, the charge is paid if the first test of $T=F\cup U$ belongs to $U$. Subtract the largest label's coefficient from the others within each $T$. Adjacent swaps and Boolean inversion recover these coordinates from all comparisons. There are 98,305 unrestricted coordinates. All dimension statements below concern **linear recovery of every price comparison**.

The original family meeting tests 4, 5 or 11 fills 89,088 dimensions in both models. Project onto supports avoiding these three tests, so all original rows vanish. The [pilot](campaign20_plan.md) gave 3,248 dimensions here on 512 masks containing 6 and 13 and 64 further boundary masks. We reproduced that number before adjoining new masks.

### The arithmetic construction

Choose $0\le e\le9$, $n=0$ or 2 and $p+q+z=e-2n$ with nonnegative terms. This solves equation 4. For $e>0$ take
$$
 o+Y\sqrt{e(e+2)}=(e+1+\sqrt{e(e+2)})^e,\qquad a=Y/e-1.
$$
The binomial expansion gives $e\mid Y$, and the norm gives equation 5. At zero take $o=1$ and $0\le a\le3$. The choice $u=1,d=0,x=0$ or 1 and $c=1-x$ solves equation 11. Varying both $x$ and $a$ lets the constructions change tests 6, 12 and 13. At fixed $p,q,z,n$ and $g=k=0$, retain a representative of every attainable first-two status in the small grid of $h,j,w$. Then vary $y,\ell,m$ and use the single-residual switches in the generator. Check the original fourteen residuals on every selected tuple. The archive writes the failure mask followed by all 26 coordinates in alphabetical order.

This adds 771 masks, **468 of them also avoiding test 6**. For 1,347 masks use alternative scales and individual input increments of $2^{2048}$ when the actual failure indicators stay fixed. A second pass retains a representative for each new $(F,e)$ among the small-grid choices. The two pricing models use the same tuples and the frozen IX calibration.

| Rows used | Width rank lower bound | Calibrated rank lower bound |
|---|---:|---:|
| Pilot masks only | 3,248 | 3,248 |
| 10,172 initial profiles | 7,091 | 7,085 |
| 12,690 profiles with additional scales | **7,112** | **7,092** |
| With the original family | **96,200** | **96,180** |

Sparse elimination modulo 1,000,000,007 gives the lower bounds. To bound the same projected family from above, group all actual compiler consumer sets by $T=F\cup U$. For each $T$ take the rational rank of the centred indicator vectors of all such $U$, allowing independent charges. Sum over $T$. The resulting **7,123** leaves gaps of 11 and 31 within this mask family despite 7,131 active columns. Other failure masks can enlarge the projected space. The upper bound for unrestricted masks remains 98,305.

## K. Solving after changes of first consumer

[Planner](twenty/comparisons.py) · [Updates](twenty/folds.py) · [Static cases](../artifacts/campaign20/comparisons.json) · [Edits](../artifacts/campaign20/folds.json)

Use the [pilot recurrence](campaign20_plan.md#3-a-common-calculation-for-arriving-unions-and-jones-prices). At each step keep the union of supports unhit by the prefix. For each possible next active label add its charges on all newly hit supports. Merge the remaining inert labels into the child order in lexicographic order. If active size falls from $d$ to $e$, multiply the child's tie count by $(d-1)!/e!$. This includes all interleavings. Apply the analogous factor at the root.

Each memo entry is the optimization restricted to supports contained in its active set. When a coefficient changes on $T$, invalidate all entries whose sets contain $T$, including when $T$ enters or leaves the active family. Recompute the root and child masks under the new supports before looking up an entry. Otherwise a newly active label can be forgotten. A constant change adjusts only the final price.

### Static comparison

From seed 20001, use eight fresh batches of 48 rows in two charge models, then ten further perturbation batches with calibrated charges. Both solvers receive the same centred table. Compare to sending that table through the XIX decoder with dense subset planning. Every cost, lexicographically first optimum and tie count agrees.

| Cases | Folded states | Full states | Folded edges | Full edges | Folded seconds | Full seconds |
|---|---:|---:|---:|---:|---:|---:|
| 16 primary | 125,156 | 262,144 | 932,446 | 1,835,008 | 15.72 | 5.71 |
| 10 stress | 120,745 | 163,840 | 889,599 | 1,146,880 | 25.07 | 4.14 |

The [measurements](../artifacts/campaign20/comparisons-seconds.json) exclude the common table build and include solver initialization. Python allocation tracing was a separate run. On the box-width, mixed-calibrated, first perturbation-width and last stress cases the folded peaks were 6,420, 1,739,004, 5,074,516 and 4,091,748 bytes. Full peaks were 6,048,348, 7,470,700, 7,778,588 and 8,152,076 bytes. The fold won on time in four primary cases and no stress cases. Iterating supports and rebuilding child masks can consume the saving in transitions.

### Replacements

With fresh seed 20100, replace the first row, the next three, then the next four in each of 18 cases. Compare every update to an entirely rebuilt folded plan, a full subset solution and the actual costs of first consumers. The 54 edits needed 323,005 new states across all updates versus 522,262 for rebuilds. In 23 edits the first optimal order changed. The new orders reassigned 338 node-group charges on untouched rows, counting only groups paid both before and after.

In the [edit measurements](../artifacts/campaign20/folds-seconds.json) the four numbers per edit are seconds to change coefficients, reoptimize, reacquire the table and rebuild the fold, and solve from that rebuilt table using full subsets. Their totals were 0.057, 63.80, 81.45 and 20.83. Timings are local observations from concurrent experiments. Dense planning remains the practical default on these stress batches.

## J. Signed attachments and repeated slots

[Assessment](campaign20_plan.md) · [Decoder](twenty/chiral.py) · [Probe counts and controls](../artifacts/campaign20/chiral.json)

Use the simple-pole matrix coefficient from the [chiral assessment](campaign19_plan.md). A live symbol retains support $D$ and an ordered pair $i,j$ of distinct labels in $D$. Right attachment adds the label to $D$. Left attachment also reverses the pair. Repeating a slot preserves the support when its label is already present. The zero symbol stays zero. Under numeric mask charges, the readout after right attachments $S$ is
$$
 (2^i-2^j)2^{r-2}3^{m-r},\qquad r=|D\cup S|.
$$
An unseen singleton multiplies the value by $2/3$. Thus the initial value and all singletons recover $D$ and then the signed pair from the power of two and odd part of the difference.

**For every $m\ge5$, omitting any one singleton fails**, even with the initial reading. Given an omitted label $e$, select $h,h+1,h+2$ with $h+1,h+2$ both different from $e$. One of $(1,2)$ and $(3,4)$ always works as the upper pair. Take the support of all labels except $e$ with pair $(h+2,h+1)$ and the full support with pair $(h+2,h)$. The pair differences have ratio $2:3$, exactly offsetting the support factor. Their readings agree under any attachments avoiding $e$. Attaching $e$ separates them. This is a fixed-probe result for the specified prices.

| Labels | Symbols | Initial values | Minimum extra singletons |
|---:|---:|---:|---:|
| 3 | 13 | 11 | 1 |
| 4 | 49 | 29 | 3 |
| 5 | 161 | 63 | 5 |
| 6 | 481 | 119 | 6 |
| 7 | 1,345 | 195 | 7 |

The test exhausts two further signed attachments per symbol, including repeated slots. A five-label direct matrix calculation covers 26,375 triples of generators and records, 13,715 with repetition. The independent matrix-unit controls check 360 disjoint contractions (72 with both brackets live) and 360 overlapping Jacobi triples. These statements concern the finite current representation used for the four-geometry comparison. They make no assertion about the existence of a new chiral algebra.

## D. Walsh price, placement and witness

The [mixed-parent proof](campaign20_walsh.md) extends the three-gate model. Projecting each short suffix separately still permits a score of 26 with three related two-term supplies. Enforcing the matching signs and the opposite arm's short requirements excludes that last case. A [live circuit](../artifacts/campaign20/walsh.json) uses the new mixed-parent gate and achieves 56 before final scale restoration.

### Twelve bits for a third ordered target

[Codec](twenty/trees.py) · [Exact trees and price intervals](../artifacts/campaign20/trees.json)

Normalize sixteen-bit Walsh signs by complement so leaf 15 is zero. Given two normalized targets $x,y$ at distance eight, split coordinates by $x\oplus y$. The displacement $x\oplus z$ to a legal third row must choose exactly four positions in each octet, since both distances are eight. Leaf 15 is unavailable, leaving $\binom74\binom84=2450$ possibilities. Rank the four-subsets of the two ordered lists lexicographically, then use their mixed-radix index. **Twelve bits are necessary and sufficient** for a fixed-length code given $x,y$. The [XIX linear code](campaign19.md#recovering-a-third-target) uses thirteen bits with a different algebraic requirement. The rank code needs the coordinate order and the two octets. A permutation can be applied by decoding, permuting and normalizing the three rows, then encoding again.

Use sixteen unseen shapes with two placements apiece from seed 2016, disjoint in shape from XIX. All 78,400 targets round-trip through both codes. Recompute the exact cost from the four-terminal Steiner recurrence on the clade moves. Group by distance from zero and all labelled first hops of shortest paths. Take the minimum and maximum cost per group.

| Width of price interval | Groups |
|---:|---:|
| 0 | 61,173 |
| 1 | 828 |
| 2 | 11 |

For example on shape 7364 with $x=6826,y=8582$, the third targets 3085 and 589 have the same distance 4 and first-hop mask 66. Their costs are 12 and 13. After splitting by exact price, the 79,573 pairs still together were tested by following all tied optimal splits and shortest branches. None admits a common optimum. One concrete optimum per placement was backtracked and checked for adjacency, connectivity, target membership and cost.

### Adjacent planar rotations

[Move graphs](twenty/rotations.py) · [Comparison by rotation](../artifacts/campaign20/rotations.json)

On the XIX placements, keep the 112 training and 336 held-out rotations. A rotation removes a clade and introduces another. For the three nonempty local pieces (removed only, shared, introduced only), record whether each target is constant there. This gives nine bits. Predict equality only for patterns seen during fitting with zero changes. On the held-out cases this would skip 136,716 prices, including **24,112 changes**. The archive gives a counterexample at rotation 114, costing 12 before and 13 after.

A safe alternative uses the move graphs with both clades and with neither. The graph with both contains both original move sets, hence gives a lower bound. Keeping only the common clades gives an upper bound. Equality certifies equality of both prices, and any optimum reconstructed in the common graph then works in both. The experiment checks the intervals against both actual prices. It claims only prices for these rotations.

| Split | Prices compared | Changed | Equality certified | Tied but uncertified |
|---|---:|---:|---:|---:|
| Fit | 274,400 | 38,951 | 232,558 | 2,891 |
| Held out | 823,200 | 123,435 | 690,807 | 8,958 |

Both bound calculations presently use full dynamic programs. This measures the strength of the certificate. A runtime saving would require cheaper bounds or shared computations across rotations.

## C. Fifteen-slot binary windows

[Census](twenty/matrix.py) · [Projection tests](twenty/projection.h) · [Strata](../artifacts/campaign20/population.json) · [Window records](../artifacts/campaign20/matrix.json)

On the thirteen ordered hosts from XIX, ask whether fifteen selected products could be replaced by fourteen over $\mathbb F_2$. Repeat the [first-pass quotient test](campaign19.md#c-fifteen-slot-binary-windows). Take every rank-eight mask and up to 128 surviving rank-nine masks per host and sorted flattening-rank triple, preserving the previous 64-mask prefixes.

| Largest rank | Population | First exclusions | Screened after first pass | Further exclusions | Unresolved population |
|---|---:|---:|---:|---:|---:|
| Eight | 2,641 | 0 | 2,641 | 10 | 2,631 |
| Nine | 6,371,441 | 432,668 | 7,885 | 2,623 | 5,936,150 |
| All | 6,374,082 | 432,668 | 10,526 | 2,633 | **5,938,781** |

The 435,301 total exclusions contain all XIX exclusions, with 1,467 more. Unscreened survivors are included in the unresolved column. There is no extrapolation from the rank-nine sample. These are local exclusions on the stated hosts.

**Rank eight.** A decomposition can be projected into the active subspaces on all legs without increasing its length. Its factors must span each active leg. Killing a direction used by a term lowers the budget by at least one. Thus directions passing a necessary test after projection must span. Apply that argument on leg 1 at budget fourteen and recursively on leg 2 at thirteen, using zero-based leg indices. Try directions outside the span already accepted. Stop when enough pass or no remaining direction can complete the span.

At budget twelve test every surviving rank-eight cut for spanning by matrices of rank at most five. In a covering basis the quotient has at most four dimensions. Choose representatives for a quotient basis and reduce all other basis elements by them. These reduced elements span the cut and each is a sum of at most five products. For stronger checks, force either factor of an internal rank-one matrix using basis exchange, recomputing after each projection. Try up to four further directions at budget eleven with the [slack-three obstruction](eleven/cover.cpp). Where rank eight remains, try up to eight next directions at budget ten with the [slack-two test](nine/windows.cpp). Six windows fail the nested spanning condition. For the survivors also try up to twelve distinct tensors reached by two forced projections. Four more fail on deeper checks.

**Rank nine.** Extend the old limit of 24 pairs to 96 distinct projected tensors, with the low-internal-rank and isolated-label checks of XIX. Codes 2, 6 and 8 account for 2,517, 74 and 32 exclusions respectively. Within the Courtois–Bard–Hulme stratum 799, masks 4144470 and 6262351 yield an undecided test and a code 2 exclusion. The rank triple alone cannot reproduce the test result.

**State and controls.** For a fixed original mask cache the two-step residual tensor by all nine ordered slices in the original coordinates. Equality makes every subsequent direction and cut test identical. This skipped 2,051 repeated paths at rank eight and 23,465 at rank nine. The path is still needed to lift a witness back to the original coordinates. All 10,526 controls passed after dropping one term and splitting a remaining product to obtain fifteen slots with a known fourteen-term cover.

Rows begin with the mask, reason, forced-pair attempts, low and high cut counts, incident attempts and prunes, then three corresponding planted counts. The last eight entries are two groups of four, actual then planted. They count budget-twelve probes, deeper projections, budget-ten cuts and repeated paths. Reason 11 denotes failure on the forced deeper branch, 12 failure of nested spanning, and zero an undecided window. The probe count combines residual tensors in the spanning branch and rank-eight cuts in the forced branch.

## A. Joint input and output choices

[Compiler](twenty/compiler.py) · [Hidden parents](twenty/compiler.cpp) · [Programs](../artifacts/campaign20/compiler.json)

Reopen input synthesis at the same time as the joint transposed output stage on the [XVII multiple-hit menus](seventeen/compiler.py). For each plan retain the ordered signed product requests. On each input leg allow all oriented signed forms of support up to four, plus target subforms. Use the same support limit for the XIX output stage. Signs and repeated product addresses are used when emitting the circuit.

The smaller input search already closes its alphabet. With $r$ required distinct nonunit forms, an incumbent costing $r$ or $r+1$ cannot improve, since a strict improvement would use only the targets as gates. This settles 193 of 267 distinct input requests. On the other 74, seek a smaller solution in order of increasing hidden count. At most three hidden forms need testing in this panel. Close the chosen set under available signed parent pairs starting with the nine units. A required form without a pair among the chosen forms forces adding a missing parent set. If all blocked forms have pairs internally, branch on the first blocked form produced in a successful completion. Its parents cannot use other blocked forms. The selected hidden indices sorted within a fixed request determine the search state, including legal future additions. Packed radix five distinguishes signed parent differences coordinate by coordinate.

The search visited 476,198 states across the budget passes. No input request improved. All **511 price curves** agree with XIX on 15,568 multiple-hit patterns and 960,844 retained plans. The 59 shared winning programs and a separate example pass liveness and all 81 ordered matrix-unit input tests. These claims apply to the retained menus and alphabets.

## B. Deeper overlap deletions

[Deletion rule](twenty/transport.py) · [Graphs, section choices and seeds](../artifacts/campaign20/transport.json)

Remove exactly four induced edges at eight vertices and five at nine. Keep connected cyclic graphs on equal-dimensional lifts and replay the XIII section reductions. Positive codes record verified frame seeds. Zero records loss of injectivity in the identified quotient. No case exhausted the thirty-seed search.

| Lift | Vertices | Graphs | Verified frames | Lost injectivity |
|---|---:|---:|---:|---:|
| 107 | 8 | 8,559 | 15,488 | 344 |
| 107 | 9 | 8,442 | 3,504 | 88 |
| 364 | 8 | 8,559 | 17,638 | 1,824 |
| 364 | 9 | 8,442 | 3,572 | 448 |

One graph may support several compatible sections or none. The 34,002 graphs yield 40,202 verified sections and 2,704 losses.

## E. Frozen validation and independent prime counts

[Execution rule](twenty/execution.py) · [Streams](../artifacts/campaign20/execution.json) · [Prime checks](../artifacts/campaign20/primes.json)

Freeze the validation choice from XIX on seeds 20001 through 20012. Include training and probes in the charged node counts. Period six beat period nine on only one new stream. The aggregate for nine is 6,631 nodes lower.

| Rule | Charged nodes |
|---|---:|
| Every batch | 507,147 |
| Once | 467,779 |
| Frozen period 6 | 453,688 |
| Period 9 | **447,057** |

Period nine is also the hindsight best among periods 1 through 24 on these streams. The reversal from XIX argues for carrying both rules into another predeclared comparison.

Freeze the union-selected sixteen constants from start 944 by degree. On the two following windows of 32 inputs, the independent segmented checks agree with trial division on every shortlist. The oracle uses the completed window.

| Degree | Start | Frozen | Singles | Pairs | Union | Spectral | Oracle |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 976 | 70 | 72 | 72 | 80 | 17 | 101 |
| 4 | 1008 | 89 | 93 | 78 | 89 | 28 | 115 |
| 5 | 976 | 92 | 83 | 92 | 92 | 47 | 123 |
| 5 | 1008 | 65 | 69 | 69 | 69 | 44 | 104 |

## Reproduction

Run at repository root with Python 3.11 or later, g++ supporting C++17 and 128-bit integers, and the previous archives. The saved Fox H seeds suffice for all exact certificates. The numerical search that found the seeds is unnecessary for verification. The digit table alone needs about 2.2 GB. Keep population before matrix when replaying into a fresh directory.

```bash
set -eu
out=$(mktemp -d)
for panel in compiler transport population matrix walsh execution primes digits rdic union \
             fox wires trees comparisons variations chiral rotations folds pencil
do
    python -B -m composition.campaign20 "$panel" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json"
    cmp "$out/$panel.json" "artifacts/campaign20/$panel.json"
done
python -B -m unittest -v test_*pilot.py test_composition*.py
```

The [fold pilot](campaign20_plan.md#reproduction) has its own replay. All wall times and traced allocation peaks are separate from the deterministic results.

### Verification completed

All 19 panels ran, including the full rank-eight screen and all planted controls. A second run reproduced 18 deterministic panel files byte for byte. For the matrix panel the second run recomputed 96 records, taking the first mask in each of 86 host and rank strata plus every rank-eight exclusion. All fields agreed. The tests independently reconstruct the rank triples on every sampled mask and check that all earlier exclusions survive. The 25 new tests passed. The earlier suite had 318 passes and ten optional skips under the default settings.

## Recommended next experiments

1. **Jones and arriving unions.** Investigate the 11 and 31 dimensions left by the per-support upper bound. Seek masks beyond the 1,347 and test a solver that switches between dense and folded planning using only features available before solving. For changing union panels, classify states jointly across a specified menu of future axes and depths.
2. **Fox H and directions.** Test families of linear combinations between the two successful six-mode readings. Look for an obstruction covering a continuum of scalars. Keep the unbounded rational question separate. For directions the next cases are equal nullities with different cyclic ranks, and three free positions where the four-cell argument no longer suffices.
3. **Walsh and currents.** Try a fourth early mixed gate. Reuse distance and split data across rotations to measure the cost of certifying equal prices. Test adaptive attachment probes and new consumer prices, retaining signed slot order and disjoint and overlapping controls.
4. **Matrix and compiler.** Separate the 2,631 surviving rank-eight windows by internal ranks after projection. Try strengthening the budget-twelve test on cuts with no internal products. Change the retained dot menus and measure gains beyond enlarging signed alphabets. Delete five and six edges respectively on the eight- and nine-vertex overlap panels.
5. **Arithmetic and execution.** Test whether the five-base gains concentrate in a few quotient classes before extending the search. Classify alternate RDIC proofs after two deletions. Compare frozen periods six and nine on a further independent block and continue the independent prime controls.
