# Campaign XVIII · Closing the fourteen-slot search

19 December 2026 · [Scope from XVII](campaign17.md#recommended-next-experiments) · [Mathematical results](campaign18_math.md) · [Driver](campaign18.py) · [Data](../artifacts/campaign18) · [Tests](../test_composition18.py)

**Every one of the 10,623,470 fourteen-slot windows on the thirteen binary hosts is excluded.** None of these windows can be replaced by thirteen products. Separately, [two Fox H orders determine the five-mode product weights over the nonnegative rationals](campaign18_math.md#h-two-orders-determine-rational-five-mode-products), and [a nonrectangular direction ideal raises the exact wire dimension from the box bound of two to three](campaign18_math.md#g-a-nonrectangular-ideal-beats-every-endpoint-box).

| Line | Outcome |
|---|---|
| A · Compiler | All 511 curves survive the larger signed output alphabet |
| B · Overlaps | 23,844 graphs across the two eligible lifts |
| C · Binary rank | 1,164 rank-nine and 23,018 rank-eight exclusions complete the census |
| D · Walsh and trees | 56 core gates with chained corrections. An equivariant rule separates all 4,244 held-out pairs |
| E · Validation and primes | The frozen period beats both learned policies. Single-base screening ties or wins in all four forward windows |
| [F · Digits and RDIC](campaign18_math.md#f-triples-of-digit-observations) | 765,741,343 strict triple gains. 35 modular identities per depth on independent centres |
| [G · Directions](campaign18_math.md#g-a-nonrectangular-ideal-beats-every-endpoint-box) | A two-coordinate choice among 13 copies requires an intermediate ideal |
| [H · Fox H](campaign18_math.md#h-two-orders-determine-rational-five-mode-products) | A genus-two descent removes the height bound |
| [I · Restricted unions](campaign18_math.md#i-acquiring-restricted-unions-on-demand) | All 61,440 queries agree, with intersection acquisition restricted to the requested downsets |
| J · Jones orders | 552,339 rows per batch suffice for the degree-thirteen trade. Width comparison dimension 89,088 on realized masks meeting tests 4, 5 or 11 |

## C. All remaining binary windows

[Population](eighteen/population.cpp) · [Nested projections](eighteen/matrix.cpp) · [Join](eighteen/matrix.py) · [Per-window decisions](../artifacts/campaign18/matrix.json) · [Internal spans](eighteen/internal.cpp)

Work over $\mathbb F_2$ with the same thirteen ordered 23-product hosts as [XII](campaign12.md). Reconstruct the rank-eight stratum from every mask of weight fourteen, rerunning the inexpensive quotient exclusions and removing the already tested sample of 256 per host. For rank nine subtract [XVII's exclusions](campaign17.md) from the XVI survivors. The [population file](../artifacts/campaign18/population.json) records the exact masks entering this run.

| Largest flattening | Entered | Failed a forced second projection test | Failed spanning after two projections | Left |
|---|---:|---:|---:|---:|
| Nine | 1,164 | 1,163 | 1 | 0 |
| Eight | 23,018 | 20,263 | 2,755 | 0 |
| Both | 24,182 | 21,426 | 2,756 | **0** |

Adding the previous 10,599,288 exclusions gives $13\binom{23}{14}=10,623,470$. Any shorter substitution window on one of these hosts could be padded to fourteen with unchanged products. This therefore rules out a strict saving on any window of at most fourteen slots. The search makes no assertion about larger substitutions or the unrestricted tensor rank of $3\times3$ matrix multiplication.

### Why the new index is safe

If a tensor has a length-$s$ decomposition, projecting a leg along a factor in that decomposition leaves a length at most $s-1$ decomposition. The factors on that leg span its active space after restricting to the active coordinates. A rank-one matrix already in the slice space of another cut may be included in a covering basis by exchange. Thus either of its factors can be tested as a mandatory first direction, separately for each such rank-one matrix. After each projection reapply the same argument. In the absence of a forced failure, directions passing the tests must still span every active leg. Rank nine uses [XII's two-stage routine](twelve/project.cpp) directly, with budgets twelve and eleven.

At rank eight the first projected space has dimension at most eight, so there is little leverage from budget twelve alone. Screen the forced second directions, then index a second projection on the same leg as the first. On either untouched cut still of rank eight, transpose if needed to put the projected leg on the left. If projecting by $v$ drops the dimension, allow this test to pass. Otherwise write $W$ for the eight-space after both projections.

* With budget eleven, the covering space has at most three dimensions modulo $W$. There are at most seven nonzero binary labels. Relations among one representative per label supply at most $7-3=4$ independent internal directions, with an even smaller bound for smaller quotient dimension. Hence at least four dimensions must come from internal rank-one products and differences within classes.
* If internal products already span four, defer to the remaining tests. Otherwise at least one class must contribute a difference outside their span. Such a difference has rank two and its two summands appear in the [complete rank-two catalogue](eight/planes.cpp). Order classes by gain. Once the remaining differences with the internal products span fewer than four, no cover can use only that suffix.
* For each possible first class with representative $p$, the nine-space $W+\langle p\rangle$ must have an eleven-product cover. The quotient now has dimension at most two, so at most one independent representative relation remains. Rank-at-most-two points must span at least eight dimensions. Projecting on one factor decreases matrix rank by at most one and adding $p$ changes rank by at most one. Index original rank-three and rank-four matrices by nonzero vectors in their column spaces. These are precisely the directions where their ranks drop. Together with the unshifted low ranks this supplies an upper bound on the shifted low-rank span. Retain the extra coordinate of $p$ in that bound. Apply [IX's exact two-dimensional quotient test](nine/windows.cpp) to the extensions still possible.
* Killing $u$ then $v$ on one leg depends, up to a change of basis, only on the plane with nonzero points $u,v,u+v$. Cache the combined decision on both untouched cuts by the leg and this plane. A full pass still faces the uncached spanning checks on all three legs.

The rank-eight pass tried 706,117 first projections, made 75,815,521 second-direction requests and screened 28,045,740 planes after memoization within each window. It sent 112,114,489 candidate extensions to the exact test. Archive fields after the mask and rank are reason, first projections entering the nested routine, direction requests, planes screened, early low-span failures, exact extensions, large internal spans, full fallback calls and internal-point visits. Reason 2 means a forced first direction failed the nested test and 4 means viable first directions failed to span. Rank nine uses XII's counters in the first, second and last positions after the reason and zeros for the new index.

### Isolated quotient representatives

For each rank-nine survivor entering XVIII, project every distinct forced first direction and inspect every nine-dimensional cut with internal rank at least five. There are [894 such cuts](../artifacts/campaign18/internal.json). Call a nonzero label productive when the differences of its rank-one representatives add a dimension beyond the internal rank-one span $I$. Other occupied labels have just one useful representative modulo $I$.

| Result at budget twelve | Internal rank 5 | Internal rank 6 |
|---|---:|---:|
| Productive labels alone suffice | 4 | 194 |
| A cover exists and needs an isolated label | 70 | 23 |
| Excluded by the rank-three line test | 459 | 9 |
| Excluded by testing possible incident lines | 135 | 0 |

First span up to three independent productive keys, closing each under every productive key in its binary span. Add the within-class differences and the relations among the chosen representatives, testing whether they generate $W$. A rank-nine space so generated has a covering basis of at most twelve products. Also test a basis selected greedily by matrix rank, paying the sum of ranks to decompose its members. For the remaining cuts test each productive one-point extension at dimension ten and budget twelve by IX. Success after failure of productive-only closure certifies the need for an isolated representative. These are projected covers, with the original substitution still subject to the other necessary tests.

If these tests fail, a cover would have to use only isolated labels. Include a basis of $I$ and extend it to an independent covering basis. At rank five this requires all seven labels of a binary plane, at rank six exactly six. Indeed the deficit is four or three and a quotient of dimension two can contribute at most one relation. For seven labels the relations are generated by triples on lines, as seen by writing the four remaining points in terms of a three-point basis. Deleting any one label leaves four lines, any three of which span the three-dimensional relation space. Their sums in $W$ must span modulo $I$.

If the rank-at-most-two points do not span $W$, one line must sum to a rank-three matrix outside their span. In a three-term expansion both factor spaces are then the matrix's own column and row spaces. Try every rank-one summand there that leaves rank two, testing the corresponding ten-space exactly. In the remaining 135 rank-five cases each point lies on three independent lines. Their sums must be independent modulo $I$ since the four-dimensional relation space maps isomorphically to $W/I$. Enumerate active rank-one points $p$ and require the $w\in W$ with $\operatorname{rank}(w+p)\le2$ to supply at least three dimensions modulo $I$ before testing the extension. All fail. The internal archive records mask, projected leg, direction, cut, internal rank, productive count, minimum basis rank sum and decision codes 1, 3, 6, 8 in table order.

## A. Signed output pairs and triples

[Pricing](eighteen/compiler.py) · [Frontiers and programs](../artifacts/campaign18/compiler.json)

Keep the 41 hosts, the 97 length-three dot bases, joint inputs and merged live product slots from [XVII](campaign17.md). At output width $d$ add every signed pair and triple up to overall sign, a total of $2\binom d2+4\binom d3$ candidate forms before deduplication against subforms. Reverse each live transposed circuit and charge its forward gate count plus products minus requested outputs.

Of the 20,951 host and core requests, 17,415 already attain the lower bound given by distinct nonunit requests and the reversal adjustment. The remainder collapse to 1,300 distinct pricing problems. Exact signed closure visits 2,246 states with no core price gain. The XVII argument for dots sharing at most one product still holds since deleting a letter sends any new form to zero, a unit or another allowed form. Such dots still add exactly two output additions. Thus the previous single-hit envelope remains valid.

Reapply the exact threshold screen to all 15,568 multiple-hit patterns and 960,844 retained plans. The 875 output syntheses and 5,634 input evaluations preserve every price curve. Among those stages the savings relative to appending dots separately remain 374 of one, 32 of two and one of three. All 59 shared winning programs and the example pass liveness and the 81 ordered matrix-unit checks. This is a result for the specified library and alphabet.

## B. Seven-vertex overlaps

[Survey](eighteen/transport.py) · [Graph masks and replay seeds](../artifacts/campaign18/transport.json)

Use the original nine lifts and the induced vertex options. On seven equal-dimensional vertices take every connected cyclic proper edge subset. Separately remove three edges on the full vertex set subject to the same connectivity and cycle conditions. The two eligible lifts each give 11,922 graphs. Reduce section choices outside the incident span as in XIII and impose all overlap and section identifications in the direct sum. Lost injectivity proves impossibility. For an injective quotient, try up to thirty seeds for simultaneous binary frames and verify each returned basis and reading. A failed search is inconclusive.

| Lift | Vertices | Graphs | Frames verified | Lost injectivity |
|---|---:|---:|---:|---:|
| 107 | 7 | 11,106 | 56,112 | 536 |
| 107 | 9 | 816 | 32 | 0 |
| 364 | 7 | 11,106 | 71,651 | 3,412 |
| 364 | 9 | 816 | 32 | 0 |

Counts of frames and failures are per section representative. Some graphs have no admissible section. Across 131,775 representatives, 127,827 admit explicit frames, 3,948 lose injectivity and none remain inconclusive. The full-vertex cases include all $\binom{18}3$ deletions per lift. On these instances injection suffices. The [counterexample in XIV](campaign14.md) still prevents a general implication.

## D. Chaining early mixed Walsh gates

[Projected dependencies](eighteen/walsh.cpp) · [Replay](eighteen/walsh.py) · [Prices and circuits](../artifacts/campaign18/walsh.json)

Allow $g=u(X)+v(Y)$ and $g'=g+h(X)$ up to signs and exchange of sides. A crossing $w(X)\pm w(Y)$ may use either mixed value plus a signed raw correction or take a matching value directly. Charge each boundary crossing once, credit a directly supplied crossing against its early gate and leave the sixteen final scale restorations explicit. Use the same raw producer and boundary libraries as XVII. The two suffixes may differ.

**The optimum is 56 core gates.** On $X$ at most one name can be missing, namely $v$. It can be recovered as a signed sum of two or three live raw names. On $Y$ the only possible missing names are $u$ and $u+h$ up to sign, each obtainable with two raw parents on that side. A zero arm of $g'$ leaves just a raw value and cannot improve the single-gate model.

As in XVI, assign one suffix to each producer in either order. Charge the assigned tail, including its crossings, and that producer's entire live raw cost. With no missing name this is at least 28. With one it is at least 27 even allowing three parents. Across 242 producers and 350,457 boundaries the new scan tries 58,389 distinct dependency masks after screening by fixed cost at most 27. A one-name omission requiring both signs from the same raw mixed parent has score at least 30 by 7,203,362 checks. With two missing names supplied by two-parent sums, XVII gives at least 26 and excludes both signs from one parent at scores through 27.

If neither early gate is credited, a price of at most 55 leaves at most 53 for the two scores. Under both assignments $X$ must score 27 and $Y$ must score 26. Then both missing names occur on $Y$ in both suffixes. Each has only one mixed parent, so each needs both signs, a contradiction. If $g$ is matched then $v$ is available on both sides, leaving at most one omission on $Y$ and one extra gate to charge unless both match. If only $g'$ is matched then $u+h=\pm v$, leaving at most one omission per side. Both scores would have to be 27 under both assignments. The missing $u$ on $Y$ can only use $g$ and requires both signs, contradicting 30. When both match no omission is possible. The ordinary circuit attains 56 and a live chain replays at 59.

### Larger shapes and equivariance

[Graph search](eighteen/trees.cpp) · [Measurements](eighteen/trees.py) · [Cases](../artifacts/campaign18/trees.json)

Use sixteen new rooted binary shapes on sixteen leaves, four for fitting and twelve held out, with two distinct sampled first targets per shape. This larger test requests **two ordered Walsh outputs**. It does not price all sixteen simultaneously. Modulo global sign there are 32,768 sign words. Flip a proper clade only when its leaves agree. From a fixed first target $p$ take all 6,435 normalized second targets $q$ at Hamming distance eight. Every such pair is a signed column permutation of two Walsh rows. Group them by second distance and the complete labelled set of shortest first moves, since the first target is fixed. For each of the 32 configurations take the first 32 repeated groups of size two through eight in sorted signature order.

For root 0 the optimum in changes is $\min_x d(0,x)+d(p,x)+d(q,x)$ by the branch vertex of a three-terminal tree. A second target $q'$ can share an optimum of the same price exactly when it lies on a shortest branch for some minimizing $x$. If so choose that shortest path through it. Conversely pruning an optimal tree to the first three terminals cannot remove an edge, so the extra target lies on a branch. No pair in the sampled groups shares an optimum.

| Sample | Classes | Pairs | Unequal prices | Worst adaptive depth | Minimum fixed raw bits in sample |
|---|---:|---:|---:|---:|---:|
| Fit | 256 | 1,460 | 111 | 5 | 10 |
| Held out | 768 | 4,244 | 388 | 6 | 12 |

For adaptive sign reads relative to leaf 15, split a group on each useful bit and minimize one plus the larger recursive depth. With no common pair the decoder must identify the target. For a fixed rule exhaust subsets of the fifteen relative bits hitting every conflicting difference. Freezing the ten fitted positions misses 76 held-out pairs. The twelve-bit figure is a refit on the test set.

An equivariant alternative reports labelled sign parities for all leaf pairs at tree distance at most $d$. Permuting the leaves permutes the measurements. Only a spanning forest of the pair graph needs transmission, since differences along a path add modulo two. For $d=2,3,4,5$ the fit misses 399, 131, 15, 0 pairs. Freeze the first perfect cutoff, five. It misses zero held-out pairs, at the price of all fifteen independent bits on every held-out shape. Thus its transfer success here uses full relative-sign information. These message costs exclude measurement acquisition and tree search.

## E. Forward validation and prime yield

[Policy](eighteen/execution.py) · [Streams](../artifacts/campaign18/execution.json) · [Prime checks](../artifacts/campaign18/primes.json)

At each of 24 probe indices and each last probe outcome, choose the next index by backward induction on completed streams, minimizing their aggregate charged segment plus the continuation on those same streams. Resolve ties by the earlier next probe and use a gap of six on unseen outcomes. Each time and outcome shares a continuation across histories. This fitted policy has no global optimality guarantee for that restriction.

Fit on the 48 streams of XIV through XVII. Test seeds 18001 through 18012, adding a whole stream to training only after scoring it. The fixed period selected on the initial set is nine.

| Schedule | Charged nodes |
|---|---:|
| Probe every batch | 479,628 |
| Probe once | 459,504 |
| Frozen period nine | **439,590** |
| Frozen conditional rule | 442,033 |
| Refit after each stream | 444,141 |
| Period six selected in hindsight | 433,291 |

For each degree freeze XVII's union-selected shortlist from start 816. At each new start, price 16 constants over 32 inputs and verify by unscreened trial division against the independent segmented oracle.

| Degree | Start | Frozen | Singles | Pairs | Union | Spectral | Oracle |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 848 | 81 | 87 | 82 | 86 | 15 | 116 |
| 4 | 880 | 83 | 85 | 74 | 82 | 19 | 114 |
| 5 | 848 | 83 | 83 | 83 | 83 | 37 | 116 |
| 5 | 880 | 75 | 81 | 78 | 78 | 38 | 114 |

Singles tie or lead the shortlists in all four cases. The oracle ranks by realized hits over the entire candidate set.

## J. Smaller trades and the dimension of comparisons

[Construction](eighteen/schedules.py) · [Matched populations](../artifacts/campaign18/schedules.json) · [Comparison rank](eighteen/profiles.py) · [Rank certificate](../artifacts/campaign18/profiles.json)

### Reducing the common multiplicities

Keep the [degree-thirteen parity trade of XVII](campaign17.md#j-degree-thirteen-on-the-jones-graph). Each population contains one varying row for each of the 4,096 subsets of the twelve toggles. On the even subsets A fails test 5 and B fails 11. Reverse the pair on odd subsets. All other differences come from the selected toggles. Add the same rows to both populations with the following weights.

| Toggle | 8 | 1 | 2 | 3 | 12 | 13 | 14 | 7 | 9 | 10 | 6 | 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Weight | 183,089 | 60,859 | 20,201 | 6,262 | 2,924 | 535 | 173 | 55 | 17 | 5 | 1 | 1 |

For each toggle add its indicated weight with failure 5 and again with failure 11. For 4 use just the 4-only row. The total per batch drops from 157,073,093,768 to **552,339**, retaining 4,108 distinct tuples. Work backward along the specified prefix. Fix the later weights, take the earlier tests as done, then search the current common weight by doubling and bisection. Require the chosen next test to win strictly under both charge models and both parities, comparing optimal suffixes by subset dynamic programming. Earlier common rows are already rejected at this prefix. The final full-size calculation verifies every price independently of the search heuristic. No global minimality of the weights is claimed.

| Model | A | B | Best summed charge for one common order | Excess |
|---|---:|---:|---:|---:|
| Unit | 828,509 | 828,509 | 1,657,019 | 1 |
| Memoized nodes | 7,617,821 | 7,617,828 | 15,235,661 | 12 |
| Width | 229,649,182 | 229,648,863 | 459,298,045 | 0 |
| Calibrated | 1,293,545,456 | 1,293,548,744 | 2,587,097,912 | 3,712 |

The common rows cancel in the intersection differences. The check recomputes all labelled intersections, Walsh sums, weight histograms and marked Pascal coefficients. Only intersections containing every toggle and one of 5 or 11 differ. For unit and memoized node charges the unique optimal live prefixes consist of the displayed twelve toggles followed by 5 for A or 11 for B. Width and calibrated transition prices can already differ after eight and ten prior tests respectively.

### Exact dimension on a realized family

On the fourteen labelled residuals, **every failure set meeting $\{4,5,11\}$ is realizable**. XVII supplies all subsets of the other toggles together with exactly one of 5 and 11. On the small branch with 4 failing, set $e=0,o=1$ to make 5 pass while leaving 4 failed. To make both 5 and 11 fail on the original small branch, change $u=0$ to 2 when necessary and increase $c$ by $2^{20}$. The checker recomputes every residual and every graph charge for one representative per mask. This gives $2^{14}-2^{11}=14,336$ profiles.

For any failure mask $F$ let $U$ be the nonempty set of tests consuming one charged node. The node is used exactly when the first label in $T=F\cup U$ belongs to $U$, since execution includes the first failing test. Expand prices as linear combinations of indicators that a specified $i$ is first in $T$. For comparisons subtract the coefficient of the greatest label in each $T$ from all its entries. This changes every order price by the same constant.

These centred coordinates are independent as functions of orders modulo constants. For $i,j\in T$, put all tests outside $T$ first, then compare $i,j$ and $j,i$ with the same remaining suffix. The difference is the sum of coefficient differences for all $V$ with $\{i,j\}\subseteq V\subseteq T$. Invert by increasing $|T|$ to recover each difference. This also yields the full comparison dimension $\sum_{T\ne\emptyset}(|T|-1)=98,305$ from XVII.

Generate one sparse row in these coordinates per actual profile. Elimination modulo 1,000,000,007 finds **14,336 pivots in each of the memoized node, width and calibrated models**. This proves full row rank over the rationals. Thus for arbitrary multiplicities on this catalogue, recovering all comparisons linearly has exactly that dimension under each model. It is also a lower bound when all nonnegative tuples are allowed. Under unit charges the dimension here is 14,333. Indeed equal prices on all orders require the survivor sums to be constant on each cardinality layer, by adjacent swaps. Inversion then forces a symmetric histogram. Only the three layers of weights 12 through 14 are fully present in this catalogue, so its kernel has dimension three.

### Varying the prices while preserving failures

[Private variations](eighteen/variations.py) · [Elimination](eighteen/rank.cpp) · [Results](../artifacts/campaign18/variations.json)

**For all actual tuples whose failure masks meet $\{4,5,11\}$, the exact width comparison dimension is 89,088.** With freely variable group charges at these failure masks the comparison dimension would be $98,305-(11\cdot2^{10}-2^{11}+1)=89,088$. Only $T$ meeting the distinguished triple can occur, and choosing $F=T$ and singleton owners supplies every such contrast. The following calculation attains that upper bound with charges from actual arithmetic.

For each of tests $1,2,3,5,7,8,10,11,12,13,14$ use the respective private input $w,g,f,o,r,v,i,c,b,s,t$. When the test fails, increase this input by $2^{2048}$. Exactly one test consumes the input. All such changes on a tuple can therefore be checked together and then applied separately. The altered failure masks equal the originals. All 80,896 individual edits change their corresponding singleton price under both models, with no change to any other owner group.

Taking differences isolates the coordinate for that label in the vector of first-label coefficients on the original failure set $F$. For each $F$ these directions have dimension equal to the smaller of the number of edited labels and $|F|-1$. They sum to 79,360. Quotient them out by ignoring movable entries and subtracting one remaining entry from every other remaining entry in the same vector. There are 9,728 coordinates left. The base tuples span all 9,728 under width charges and give 8,608 independent directions under calibrated charges, checked by two modular elimination implementations. Hence the respective lower bounds are 89,088 and 87,968.

For the calibrated model add 12,032 further trials. On the original 11-failing branch increase $o$ by $2^{2048}$ so that 5 also fails. Separately increase one of $e,x,m$ by the same amount when all its consumers already fail. Check the resulting masks and recompute the actual charges. On these 26,368 base and additional trials the projected rank modulo the prime reaches 9,256. Including the independent private variations gives **at least 88,616** calibrated dimensions on the same mask family, within 472 of its upper bound.

The exact calibrated rank on this family and the ranks for the entire unbounded set of actual width or calibrated profiles, including masks that avoid all three distinguished tests, remain open. These rank certificates concern all price differences. They do not prove the same lower bound for selecting one optimum on the realized family.

### Sparse storage and online cost

[Codec and benchmark](eighteen/comparisons.py) · [Sizes](../artifacts/campaign18/comparisons.json) · [Measurements](../artifacts/campaign18/comparisons-seconds.json)

Reuse the nine fresh 48-row batches and the two weighted charge models of XVII. Store increasing nonzero indices with one sentinel and a parallel signed value stream for the non-tree edge differences. Both fields fit 32 bits on these batches. Reconstruct zeros while feeding the subset solver. All 18 results recover the full price, lexicographically first optimum and number of ties. The common base cost and working arrays are additional.

The dense vectors occupy 393,220 bytes each. Sparse wins only on the box and shift batches, under either model. Summed storage is 10,959,496 bytes sparse against 7,077,960 dense. On nine calibrated batches the summed median times of three runs were 0.100 seconds for greedy, 2.601 for transition construction, 0.842 for dense encoding, 0.248 for packing, 1.516 for dense planning and 1.674 for streaming sparse planning. Acquisition is shared and omitted.

Only perturbation 1 has a positive calibrated advantage over greedy. Dividing the extra sparse build and solve time above greedy by 3,976 model nanoseconds per use and rounding up gives **172,782 reuses** on this machine. The other eight batches have no positive saving to amortize. This experiment prices the dense-to-sparse conversion as implemented. Absolute break-even counts depend on machine load and the frozen calibration.

## Reproduction

Run at repository root with Python 3.11 or later, a C++17 compiler supporting 128-bit integers, the archived inputs through XVII and SageMath with PARI for the descent. The arithmetic certificate was run under SageMath 10.9. The driver prints the result on standard output and optionally records measurements separately. The population panel must precede matrix and internal. Use a fresh directory for comparisons.

```bash
out=$(mktemp -d)
for panel in compiler transport population matrix internal walsh execution primes digits rdic union fox wires trees schedules comparisons profiles variations
do
  python -B -m composition.campaign18 "$panel" --inputs "$out" \
    --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
  cmp "$out/$panel.json" "artifacts/campaign18/$panel.json" || exit 1
done
python -B -m unittest -v test_composition18
```

[Tests](../test_composition18.py) include a rejoin of the old strata, direct extension enumeration on generated spaces, a sample per host using the earlier unindexed projector, an independent shortest-path calculation and a second subset pricing algorithm. The descent test runs when Sage is on the path. All eighteen panels completed, with 21 new tests and 196 regression tests. Measurements are excluded from byte comparisons.

## Recommended next experiments

1. **Matrix and compiler.** Start a stratified fifteen-slot search on the same hosts. Use the incident-line test first where representative relations have little slack. Preserve exact checks on planted covers. On the compiler line try signed support-four output parents only where the pair and triple lower bound leaves room.
2. **Directions and Fox H.** Seek shorter mixed examples and characterize when a pair of free positions forces a nonrectangular ideal. For Fox H move to six modes, recompute the pencil and distinguish rational and positive-real splitting. Check transfer of the base-92 identity at the independent centre under deletions.
3. **Order recovery and unions.** Close the 472-dimensional calibrated gap on the current family. Search for failure sets avoiding 4, 5 and 11 and measure the additional comparison dimensions they realize. Price a directly built adaptive dense or sparse representation. For arriving unions compare exact downset caching with batches that share lifted states across panels.
4. **Transfer.** Increase the number of ordered sixteen-leaf Walsh targets and test equivariant measurements that transmit fewer than fifteen bits. Allow a third early correction. Try eight-vertex overlap deletions, fit validation periods with a held-out stopping rule and retain the independent prime check. Use minimal strict triple witnesses to screen four added digit bases.
