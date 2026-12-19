# Campaign XVII · Which labels recover an optimal computation?

19 December 2026 · [Plan and starting examples](campaign17_plan.md) · [Campaign XVI](campaign16.md) · [Mathematics](campaign17_math.md) · [Driver](campaign17.py) · [Evidence](../artifacts/campaign17) · [Checks](../test_composition17.py)

**On the fourteen Jones residuals, degree thirteen is sharp for choosing an optimal unit-cost or shared-node order.** Two actual batches match every labelled intersection through twelve and all unlabelled moments. One extra bit resolves the decision. For the extended Hadamard survey, two adaptive measurements suffice and every fixed pair of binary parities fails. On Theory 150, [the endpoint formula](campaign17_math.md#g-direction-records) now holds at every block length.

This executes the recurring research lines and the four extensions motivated by Ognian Milanov's *From phylogenetic parsimony to arithmetic composition*. Across the experiments the common test is whether one executable solution is optimal for all instances with a given summary. A shared minimum value can still leave this question open.

| Line | Outcome |
|---|---|
| A and J · Compiler | Joint output synthesis saves up to three additions locally. No change to the 511 best price curves. Smirnov walk 2 improves from 75 to 73 in the separate forest comparison |
| B · Transport | 4,578 larger deletion graphs, 25,939 frames and 608 collapses |
| C · Matrix | 199,704 additional exclusions. 24,182 windows remain open |
| D · Walsh | 56 remains sharp with two independent early mixed gates. Two frozen parities fail on two of 23,390 matched pairs |
| E · Execution | The fitted cap is six. The fitted intervals lose to a simple six-batch cadence on new streams. Two more forward windows checked per degree |
| [F · Digits](campaign17_math.md#f-adding-two-digit-bases-together) | 1,658,998,858 pairs achieve earlier detection than either base alone |
| [G · Directions](campaign17_math.md#g-direction-records) | Exact formula for repeated partitions and an exact algorithm for mixed partitions |
| [G · RDIC](campaign17_math.md#g-rdic-identities-and-generator-selection) | Two base-58 identities cover both levels and are minimal for fixed row values |
| [H · Fox H](campaign17_math.md#h-a-binary-block-for-rational-fox-h-collisions) | Binary splitting criterion and integer uniqueness through height 64. The global rational case is open |
| [I · Unions](campaign17_math.md#i-one-restricted-union-panel-at-a-time) | All 61,440 queries agree. Isolated graphs save peak storage. Flat lookup has the lowest measured query cost |
| J · Plan recovery | A sharp degree result on actual tuples, a separation between adaptive and fixed measurements, and a comparison of five weighted planning methods |

## A. Rebuilding the output stage

[Search and programs](seventeen/compiler.py) · [Curves and witnesses](../artifacts/campaign17/compiler.json) · [Forest analysis](seventeen/forest.py) · [Live forms](../artifacts/campaign17/forest.json)

Keep [XVI's 41 hosts, 97 bases and joint input alphabet](campaign16.md#a-rebuilding-the-hybrid-inputs-together). A nonempty output core uses its live products. Each added output uses a length-three dot. Merge equal products up to sign and give each distinct product one coordinate. Synthesize the complete transposed output stage on the signed subforms of its requested rows. Reverse the circuit and charge all additions. All host and slot indices in the archive start at zero.

**A dot sharing zero or one product still adds exactly two output additions.** To see this in the transpose, set the new output variable to zero and propagate zeros. Surviving vectors are signed subforms for the smaller problem. A private dot adds three product outputs and one input in the transpose, hence two additions from the reversal count alone. With one shared product it adds two product outputs and one input. At least one addition also disappears on restriction, since the new input must meet an old variable to supply the shared row. At the first such addition one parent becomes zero. The separate two-addition implementation attains both bounds. Different added dots cannot share a product because at least one of their input supports is disjoint. The argument can be applied successively.

Only slots 4 and 6 can share two or more products in this library. Each such slot has at most one qualifying basis per host. For each core enumerate all nonempty subsets of these choices. Within each case use XVI's dominance test on additional input requests and single-product savings for the other dots. Use the same exact envelope threshold for each product count. Bound transposed additions below by the number of distinct nonunit requests up to sign and include the reversal adjustment. Synthesize the output stage only if the bound permits improvement. Solve the joint inputs only if improvement remains possible.

| Search step | Count |
|---|---:|
| Core and multiple-sharing choices | 15,568 |
| Retained plans | 960,844 |
| Output syntheses requested after screening | 875 |
| Joint input evaluations after output pricing | 5,634 |
| Strict changes to best prices | 0 |

Among the 875 evaluated stages, 374 save one addition, 32 save two and one saves three relative to appending the indicated dots separately. Host 14, core mask 431 and bases 57 and 20 on slots 4 and 6 attain the three-addition saving. This recovers 23 products and 66 additions at full output. The archive includes that complete program and all 59 shared programs on the winning curves. Each passes liveness and all 81 ordered matrix-unit tests. The result concerns the stated alphabets and decompositions.

### What the forest forgot

Rebuild the same thirteen product lists as IX. For each linear stage take the union of the signed subform alphabet and all forms used by its original signed forest. Minimize over signed sums in this alphabet, preserving product order, reverse the third stage and verify each complete circuit. Twelve lists improve. Laderman stays at 62 additions.

For Smirnov walk 2 the stage costs change from $(24,19,32)$ to $(24,18,31)$. The first stage retains every shared form. In the second, wire 14 computing $x_1-x_7$ has two uses and disappears from the reused set. Wire 13 computing $x_4-x_8$ in the rebuild has three uses. The transposed output stage also loses a twice-used $x_1-x_7$ at wire 10. Indices of forms here start at one in each local stage. Rebuilding each old shared gate independently at its $k$ uses, while retaining its parents, costs exactly $k-1$ additional gates. The checker replays these changes and both orientations. Comparing the complete programs permits several replacements at once, so the two savings cannot be attributed to deleting a particular gate in isolation.

## B. Larger overlap deletions

[Survey](seventeen/transport.py) · [Original edge masks, section indices and replay seeds](../artifacts/campaign17/transport.json)

For each of the nine original lifts, take connected cyclic proper edge subsets on every six-vertex set of equal dimensions. Separately take the full vertices with two edges removed under the same connectivity and cycle conditions. The qualifying lifts each give 2,136 six-vertex graphs and 153 full deletions. Use [XIII's section reduction](thirteen/transport.py) and identify both overlap vectors and marked witnesses in the direct sum. Zero in the archive certifies a fibre that fails to inject. Positive seeds recover checked compatible binary frames. A negative code would be unresolved.

| Lift | Graphs with local sections | Frames | Collapses | Unresolved |
|---|---:|---:|---:|---:|
| 107 | 1,235 | 11,638 | 96 | 0 |
| 364 | 1,232 | 14,301 | 512 | 0 |

Every injective quotient in these classes admits compatible frames. The abstract obstruction in XIV still has no instance here.

## C. Testing the remaining rank-nine windows

[Projection and extension checks](seventeen/matrix.cpp) · [Population join](seventeen/matrix.py) · [Mask lists](../artifacts/campaign17/matrix.json)

Start with the 200,868 rank-nine windows left by XVI on thirteen binary hosts. Each window selects fourteen of 23 product slots. The test seeks an obstruction to replacing the selected tensor by at most thirteen products. For a rank-nine slice space project out a nonzero vector on either companion factor. If thirteen products suffice, the active factor space has a spanning set of product factors whose removal leaves at most twelve products. The products may be restricted to the active spaces by linear retractions. Thus the directions passing the twelve-product test must span on each side. A rank drop is passed conservatively.

For projected dimension nine let $W$ be the resulting space. A cover by twelve products has at most three quotient dimensions modulo $W$. At most seven nonzero binary labels can occur. A choice of one representative per label contributes at most four independent relations in $W$. The internal products and differences of products with equal nonzero labels must therefore span **at least five** dimensions. The same lower bound holds with fewer quotient dimensions. When the internal span already reaches five we pass conservatively. Otherwise some productive label must occur.

For each productive label take one product $x$ and test $W+\langle x\rangle$ against the twelve-product budget. Any successful cover using this label spans that extension, regardless of the representative. Visit labels in descending order of difference span and stop when the untried labels together with the internal products cannot reach five. This removes XVI's cap of 21 labels and its bypass at internal ranks three and four.

In the ten-space at most two quotient dimensions remain. Three nonzero classes can give at most one independent relation. Consequently the span of rank-at-most-two points must reach nine, and the internal rank plus the three largest class gains must reach nine too. Check both before exact completion. For the shifted half $x+w$ only $w$ of rank at most three can matter. A projection lowers matrix rank by at most one and only along the column span, so indexing the original rank-three and rank-four matrices by their column spaces supplies all additional candidates. The final [two-coordinate solver](nine/windows.cpp) is cached by the ten reduced binary matrix rows. Hash collisions are checked by full equality. The independent tests compare the screens with explicit enumeration of the productive extensions using [VIII's solver](eight/planes.cpp).

### Coverage

The sweep tests 61,331,610 directions and reaches 60,313,770 projected catalogues. It closes 60,207,550 of these. Among 26,866,691 catalogues over the old size cap, 26,799,606 close. Among 5,141,022 with internal rank three or four, 5,076,289 close. The categories overlap.

| Ten-space checks | Count |
|---|---:|
| Productive representatives tried | 997,727,035 |
| Rejected by the low-rank span bound | 575,606,521 |
| Rejected by the sum of the three largest gains | 375,686,622 |
| Cached results | 67,372 |
| Exact solver calls | 46,366,520 |

The two inexpensive bounds account for almost all the work avoided. Repeated ten-spaces are uncommon after screening. In archive order the statistics are window count, directions, catalogues, over-cap, internal three or four, representatives, low-rank failures, cache hits, closed catalogues, closed over-cap, closed internal three or four, gain failures and exact calls. Each host stores the original excluded masks.

| Stage | Rank nine open | Rank eight open | Total open | Cumulative exclusions |
|---|---:|---:|---:|---:|
| Through XVI | 200,868 | 23,018 | 223,886 | 10,399,584 |
| Through XVII | **1,164** | 23,018 | **24,182** | **10,599,288** |

This excludes **199,704 additional windows**, bringing coverage to 99.772% of 10,623,470. Laderman retains 48 of its 17,100 rank-nine windows. The rank-eight set is unchanged. Passing projections leaves the original substitution problem open. No replacement was obtained here.

The tests include planted twelve-product examples and altered representatives, plus ten full-support examples on which all 63 directions are re-enumerated, forming each projected space directly. The archive test checks the join to XVI and reruns masks from both sides of the decision on every host.

## D. Two early mixed Walsh gates

[Producer enumeration](seventeen/walsh.cpp) · [Replay](seventeen/walsh.py) · [Circuits](../artifacts/campaign17/walsh.json)

Extend [XVI's 16-point Walsh model](campaign16.md) to two independent values $g_i=u_i(X)+v_i(Y)$ from signed raw forms. A boundary crossing may use either mixed gate plus one pure raw correction. The two suffixes may differ. There are no chains of mixed corrections. Charge the core and retain the sixteen final scale restorations explicitly. A matched early value can supply only its own crossing and is covered by ordinary pricing. With at most one unmatched gate XVI already proves 56.

With two unmatched gates project each suffix onto either raw producer. Its score is the tail including crossings plus the live gates of that producer. Zero missing names cost at least 28 and one costs at least 27 by XVI. Two missing names cost at least **26**. To verify the last bound, enumerate all 350,457 suffix boundaries on the 242 raw arms. For each missing name one raw mixed parent plus a signed correction must supply it on this side. Union both dependency masks with all other required gates. Dropping cases where the fixed part alone exceeds 27 leaves 685,485 pairs of dependency masks. None permits one of the missing names to take both signs with the same mixed parent, even before pricing those additional dependencies. The empty minimum is recorded as null.

A total at most 55 leaves at most 53 for the sum of the two projected scores in either assignment. The smaller tail then has score at most 27 on each producer and exactly 26 on at least one. On that producer the larger tail also has score at most 27 by the reverse assignment. The smaller tail must lack two names there and the larger must lack at least one. Only the two opposite mixed parents can be missing. Each thus has a unique mixed gate and at least one must be corrected for both signs. The enumeration excludes this. The ordinary 56-gate circuit attains the lower bound. A second replay uses both early gates and costs 60.

### Two adaptive bits or three fixed bits

[Legal graphs](seventeen/trees.cpp) · [Frozen tests](seventeen/trees.py) · [Conflicts and replay](../artifacts/campaign17/trees.json)

Use the [pilot's decoder contract](campaign17_plan.md#4-equal-prices-and-incompatible-hadamard-trees). The planner receives the labelled configuration and each ordered output's distance and shortest-path first moves. It must return a common tree of relative moves. The executor supplies the signed input wiring and selects output taps. On each shape rebuild the legal graph at all 480 canonical placements. Contract the two available centres when applicable. In addition to VIII's cases sample eight pairs of distinct extra signed sums per shape with seed 1707. These 184 combinations are new configurations. Together the three panels cover **2,758,560** placements.

| Configuration | Configurations | Matched pairs | Price disagreements | Common optima | Frozen parity misses | Frozen raw misses |
|---|---:|---:|---:|---:|---:|---:|
| One extra sum | 2,642 | 20,640 | 0 | 0 | 2 | 0 |
| Second centre | 2,921 | 1,954 | 0 | 0 | 0 | 0 |
| Two extra sums | 184 | 796 | 0 | 0 | 0 | 0 |

For every match solve the individual prices, then ask whether the union of the targets and the contracted root fits a connected set of at most the price in changes plus one vertices. This is equivalent to common-tree feasibility by the pilot's spanning-tree proof. The 304 pairs also covered by VIII's saved sample prices agree. On shape 19 with extra sum $(1,32,+)$, placements 48 and 128 each cost 15 changes. The two stored programs have 24 core operations, 32 including scales, and no dead gates. The frozen two parities agree on these incompatible placements.

The expanded set of conflicting XOR differences, including the pilot, has 23 elements. Compute the separation pattern of each of the 56 raw bits across these differences and take their binary span. All **256** possible parity patterns are represented. Even the best pair misses one difference. Three fixed raw bits, the pilot's $x_{11},x_{18},x_{39}$, separate every conflict. Thus the fixed binary linear minimum is **three**.

Given the configuration and summary, one can instead select the next bit after the previous answer. For each nontrivial class try all splitting coordinates, minimize one plus the larger recursive depth and stop at singletons. All 19,256 two-element classes need one bit and all 689 four-element classes need two. The four-element classes are pairwise incompatible, so **two adaptive bits are optimal**. This counts transmitted bits conditional on a shared decision rule. Rebuilding the rule or evaluating a parity can require more work.

As a separate robustness test cyclically relabel the eight input bits of the original pilot differences, restoring the global sign convention each time. The frozen parity misses in shift order are $0,120,56,208,88,118,40,208$ among 278 pairs. This only tests the measurement rule under a change of coordinates.

## E. Validation delays and forward yield

[Training](seventeen/execution.py) · [Validation and streams](../artifacts/campaign17/execution.json) · [Forward checks](../artifacts/campaign17/primes.json)

For each maximum gap from one to 24 fit the optimal probe positions on two of XIV, XV and XVI and evaluate the third, rotating the held-out panel. Minimize total held-out node charges, breaking ties by smaller maximum gap. Refit on all three. The resulting cap is **six** and the probe indices are **0, 6, 9, 14, 18**. Separately fit a constant period on all three panels. The choice is nine. Freeze both before the 12 new streams at seeds 17001 through 17012. The archive records the switch indices, training costs, probe costs and ordinary batch costs. As in XVI, probes price both orders on four inputs before choosing which one to run.

| Policy | New node charges |
|---|---:|
| Frozen order without training | 667,359 |
| Probe only at zero | 485,904 |
| Probe every batch | 533,117 |
| Fitted schedule | 479,666 |
| Fitted period nine | 477,722 |
| XVI outcome rule with gaps four and five | 477,372 |
| Fixed period six | 473,069 |
| Hindsight best fixed period, fifteen | 467,223 |

The fitted schedule loses by 6,597 to a constant gap equal to its cap. The hindsight winner is descriptive. These are replayed node charges, with timing separate.

Freeze the constant list selected by the union score at start 752 for each polynomial degree. For each new 32-input window compare that list to four new shortlists of sixteen constants. Every entry receives the same unscreened trial-division verification and an independent segmented-sieve check. The oracle uses the sixteen highest realized hit totals over the full candidate range.

| Degree | Start | Frozen | Singles | Pairs | Union | Spectral | Oracle |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 784 | 90 | 92 | 92 | 94 | 16 | 119 |
| 4 | 816 | 93 | 96 | 71 | 92 | 18 | 118 |
| 5 | 784 | 79 | 84 | 82 | 82 | 47 | 121 |
| 5 | 816 | 84 | 77 | 76 | 76 | 49 | 113 |

No shortlist wins all four windows. These experiments measure yield under a fixed verification budget.

## J. Degree thirteen on the Jones graph

[Tuple construction, planning and checks](seventeen/schedules.py) · [Results](../artifacts/campaign17/schedules.json) · [Reference model](campaign17_plan.md#1-what-the-four-descriptions-preserve)

Let $b_i$ indicate failure of the $i$th signed [residual](residuals.py). All tuples below have 26 nonnegative integer entries. We use batches with positive integer multiplicities. Only rejection of supplied tuples is at issue.

**Every prescribed subset of the twelve labels other than 5 and 11 can fail together with exactly one chosen member of that pair.** Here is an explicit construction. Start with the [pilot's corresponding branch](campaign17_plan.md#2-a-one-bit-distinction-on-actual-jones-tuples), initially toggling 4 and 8 as requested. The symbols $b$ and $t$ in coordinate assignments denote tuple entries. Use $\ell$ for the letter l. Hold $n=2,k=0,r=0$ throughout.

* **Branch failing 11.** Keep the pilot's large solution. To fail 9 increase $m$ by $6a-10$ and set $b=1,t=3$. To fail 10 put $i=1$. To fail 6 increase $x$ by $8a-17$ and set $s=2$. To fail 7 put $u=0$.
* **Branch failing 5, with 6 passing.** Start with the small pilot solution $a=x=1$. If either 9 or 10 is requested put $\ell=1+b_{10}$, $m=1+b_9$, $p=2\ell+m$, $y=m+\ell(p-1)-1$, $z=p(y+1)$, $q=1+py$, $h=z-q$, $j=2q-z$, $w=0$. Otherwise retain the small values. To fail 7 put $u=0$.
* **Branch failing 5 and 6.** Set $a=2,x=1,p=3,y=8,q=17$. For 10 passing use $(\ell,m,b,t,h,j,w,z)=(1,2,0,0,1,7,1,9)$. For 10 failing use $(4,7,4,8,0,17,0,17)$. To fail 9 further increase $(m,b,t)$ by $(2,1,3)$. For 7 passing keep $u=1,c=d=0$. For 7 failing set $u=3,c=2816,d=4$. Then $a+u^2(u^2-a)=65$, $n+4dy=130$ and $x+cu=8449$. The identity $8449^2-(65^2-1)130^2=1$ keeps 11 satisfied.
* On either small branch finish with $e=4+p+q+z+b_4$ and $v=y-2-\ell+b_8$. On all branches independently add one to the entries $w,g,f,b,s,t$ for requested failures $1,2,3,12,13,14$ respectively.

The checker evaluates every signed residual for all $2\cdot 2^{12}$ choices. These constructions use the fixed order of the equations in the repository.

### Matched populations and exact decisions

For $t$ selected toggle labels take all $2^t$ subsets once. In population A choose failure 5 for even subset size and 11 for odd. Reverse the choice in B. For each toggle at position $i$ starting at one, add to both populations $8^{t-i+1}$ copies of its singleton combined with 5 and the same number combined with 11. For label 4 use just that multiplicity of the pilot's 4-only row. These common rows affect ordering incentives but cancel from every difference. For $t=12$ the toggle order is
$$
 (8,1,2,3,12,13,14,7,9,10,6,4).
$$
Each batch has **4,108 distinct tuples** and total multiplicity **157,073,093,768**. The solver uses exact integer weights without expanding the rows. For the unit and node results one can also make repeated tuples distinct. On rows failing 5 choose distinct sufficiently large $o$ values, on rows failing 11 choose distinct larger $c$ values, and on the 4-only row vary $i$ freely since $a=1$. These edits preserve each failure set. The archived width results use the original repetitions.

Each varying row has exactly one of 5 and 11. Hence the weight histograms agree. All intersections missing a toggle have equal counts by switching that bit, and an intersection containing both 5 and 11 has zero varying rows. The only unequal counts are for all toggles together with either 5 or 11. The same degree threshold follows for Walsh sums by expanding the product of $1-2b_i$, and for marked Pascal coefficients by summing the ordered, distinct slots over the integers. The checker uses a last-slot recurrence to verify the factorial multiplier. For thirteen labels the differing count with 5 is 1 versus 0 and the marked coefficient is $13!$ versus zero.

Every live charge in a fixed order depends on survival after at most thirteen tests. For unit charges and graph-node charges with memoization, inclusion–exclusion through thirteen therefore suffices to compute every price. Conversely, for our two batches the exact optimal live prefixes consist of all twelve toggles in the displayed order followed by 5 for A or 11 for B. A separate backwards dynamic program directly adds each mask's multiplicity to every prefix disjoint from it. Both methods give the same optima and best common charges.

| Model | A | B | Best common order, summed | Excess |
|---|---:|---:|---:|---:|
| Unit | 179,512,110,559 | 179,512,110,559 | 359,024,221,119 | 1 |
| Shared nodes | 1,492,743,803,756 | 1,492,743,803,763 | 2,985,487,607,531 | 12 |
| Operand width | 58,649,676,227,445 | 58,649,676,227,102 | 117,299,352,454,547 | 0 |
| IX calibration | 241,733,877,787,538 | 241,733,877,790,826 | 483,467,755,582,076 | 3,712 |

A positive excess rules out a common optimum including ties. Thus **degree twelve can fail and thirteen is sufficient** for unit and shared-node orders on the actual fourteen-test graph. For this two-case family, one additional bit indicating which of the two intersections with 5 occurs is necessary and sufficient. The bit counts communication given the family. Acquiring it by reading the population costs work.

### When the price changes the message

The Walsh sums on the thirteen labels ending in 5 are $-4104$ and $4088$. The old pilot triple cannot see the change. The width model has a common optimal order despite different optimum prices. The calibrated model has no common optimum. Weighted charges can reveal the difference before unweighted intersections do, so the sharp unweighted lower bound does not carry over to weighted observations.

Repeat the construction with $t=1,\ldots,12$. For $t<8$ use the first $t$ toggles above. Otherwise use the first $t-1$ and append 4. Each trial is a separate two-case family. The column $d=t+1$ gives the first differing unweighted intersection degree. In that family at every smaller degree there is one ambiguous summary class, even given every unlabelled moment. At degree $d$ the two summaries are singletons and the excess vanishes. At smaller degrees the table gives the best common excess. A positive entry requires exactly one additional binary measurement given the family, and zero requires none. The two last columns report the minimum prefix size where a **weighted transition price** differs, allowing a test-specific group charge.

| $d$ | Unit | Nodes | Width | Calibrated | Width prefix | Calibrated prefix |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 14 | 34 | 3,924 | 1 | 1 |
| 3 | 1 | 14 | 34 | 3,924 | 2 | 2 |
| 4 | 1 | 13 | 34 | 3,818 | 3 | 3 |
| 5 | 1 | 13 | 34 | 3,818 | 4 | 4 |
| 6 | 1 | 13 | 34 | 3,818 | 4 | 4 |
| 7 | 1 | 13 | 33 | 3,818 | 5 | 5 |
| 8 | 1 | 13 | 33 | 3,818 | 6 | 6 |
| 9 | 1 | 12 | 33 | 3,712 | 6 | 7 |
| 10 | 1 | 12 | 0 | 3,712 | 7 | 8 |
| 11 | 1 | 12 | 0 | 3,712 | 7 | 8 |
| 12 | 1 | 12 | 0 | 3,712 | 8 | 9 |
| 13 | 1 | 12 | 0 | 3,712 | 8 | 10 |

No synthetic passes enter this experiment. For the shorter families a test that always passes can be moved to the end. On each tuple this only defers checks and dependencies, so active-label optimization is exact. The archive counts optimal permutations of the active tests including free suffixes. Its signed traces can be regenerated from the construction and seeds. Each record includes masks, a digest of tuples, signed residuals and full graph node widths, and the peak magnitude width. Owners are keyed by consumer mask and include the singleton test charges.

### Acquisition, planning and replay

On nine new batches of 48 rows use seeds 17190 through 17198. The first four use XI's box, late, shift and mixed generators at widths 4, 32 or 128. The remaining five independently perturb the pilot branches at up to three coordinates among $w,g,f,b,s,t$. Fit one calibrated order on the fourteen pilot rows before this evaluation. Compare it with fresh greedy and optimal orders. Equal prices use the lexicographically first optimum for replay. Here are the calibrated charges and the losses of greedy ordering in two different units. Peak bits include the entire reference graph, including its polynomial output.

| Batch | Failure masks | Peak bits | Exact | Fitted | Greedy excess | Width greedy excess |
|---|---:|---:|---:|---:|---:|---:|
| Box | 2 | 3,199 | 62,632 | 62,632 | 0 | 0 |
| Late | 3 | 1,464 | 344,208 | 664,704 | 0 | 4,822 |
| Shift | 1 | 3,208 | 86,582 | 358,191 | 0 | 0 |
| Mixed | 5 | 3,189 | 198,610 | 349,928 | 0 | 0 |
| Perturb 0 | 40 | 1,523 | 166,489 | 181,971 | 0 | 780 |
| Perturb 1 | 39 | 1,523 | 246,013 | 270,789 | 3,976 | 0 |
| Perturb 2 | 43 | 1,523 | 196,677 | 205,559 | 0 | 81,404 |
| Perturb 3 | 41 | 1,523 | 196,666 | 222,410 | 0 | 90 |
| Perturb 4 | 40 | 1,523 | 210,387 | 221,987 | 0 | 7,157 |

For both width and calibrated prices compute each of the 159,400 legal group sums five ways. For a node consumer mask $U$ project failures to the complement of $U$, then use [the pilot's survivor identity](campaign17_plan.md#3-a-smaller-exact-representation-for-weighted-planning). Compare against full zeta, Walsh inversion, sparse failure masks and explicit survivors. All group sums agree. Expand them by 226,040 additions into the 114,688 legal transitions. A subset dynamic program recovers the same price and order as the direct dependency calculation. Replay uses lazy evaluation of the signed arithmetic graph. The name lookup in the timing file measures repricing a saved order on the transition table.

| Method | Representation per batch | Source reads or incidence tests | Calibrated construction, nine batches |
|---|---:|---:|---:|
| Consumer projection | 159,400 entries | 18,912 bit reads | 2.551 s |
| Full zeta | 573,440 entries | 1,680 mask reads | 8.056 s |
| Walsh | 573,440 entries | 1,680 mask reads | 21.347 s |
| Sparse, $k$ distinct masks | $70k$ scalars | $159400k$ disjointness tests | 5.832 s |
| Explicit survivors | 1,680 group charges | 7,651,200 incidence tests | 18.791 s |

These counts describe the inputs to the transforms or scans. They exclude indexing, common output buffers and dynamic programming storage. The checks deliberately retain all legal prices for comparison. Across the nine batches the reference acquisition took 0.392 s and calibration 0.462 s. Group aggregation, expansion and planning added 0.021, 0.275 and 1.336 s to projection. Direct optimal planning took 4.899 s and greedy planning 0.090 s. Repricing saved orders took 0.0005 s and lazy replay 0.022 s. Pilot fitting took 0.386 s once. The fitted order scores 2,538,171 against 1,708,264 for the exact plans.

For Perturb 1 the projected planner's extra build and planning time over greedy, divided by its 3,976 calibrated nanoseconds saved per reuse, gives **113,356** reuses rounded up. Both start from the same acquired prices. There is no positive calibrated saving to amortize in the other eight batches. This comparison combines the local timings with IX's frozen model. It is an estimate, sensitive to machine load and the cost of obtaining new observations. The repeated unit-check and node savings for the matched families are also conditional on already knowing the summary.

### How small can an exact linear summary be?

[Comparison coordinates](seventeen/comparisons.py) · [Results](../artifacts/campaign17/comparisons.json)

If only order comparisons matter, there is a further reduction. For $m$ tests let $\Delta_i(S)$ be the price of adding $i$ to prefix set $S$, and let $P(S)$ be the price of visiting $S$ in increasing order. Store
$$
 D_i(S)=P(S)+\Delta_i(S)-P(S\cup\{i\})
$$
only when $i$ is **not** the largest element of $S\cup\{i\}$. Every omitted value is zero. Summing along an order telescopes to its cost minus the cost of the increasing order. Negative entries are harmless on the acyclic subset graph. Thus **98,305** signed values suffice on fourteen tests, plus one scalar for absolute costs. The count is $m2^{m-1}-2^m+1$ because exactly one incoming edge is omitted per nonempty set.

All 18 width and calibrated instances recover the optimum, lexicographic winner and all ties by count. Between 16,489 and 95,032 coordinates were nonzero. The largest magnitude used 25 bits. Across these cases acquisition of transition prices from group charges took 5.33 s, conversion 1.44 s and planning 2.96 s in a separate run. This reduces the persistent comparison table. The implementation uses full transition arrays while constructing it.

**Linear lower bound in the unrestricted weighted model.** Assume every group histogram on its complement can have arbitrary nonnegative integer entries, with a singleton group for each test. Count rational linear measurements. Each singleton histogram maps invertibly by subset zeta and reversal to the prices of that test on all its legal prefixes. The full map to edge prices therefore has full row rank. The map from edges to $D$ is onto as well, by setting all increasing-tree edges to zero and the remaining edges freely. Two price assignments have identical order differences exactly when their $D$ agree. To recover a particular $D_i(S)$ from order differences, compare the two paths to $S\cup\{i\}$ in its definition and append the same suffix.

Even to choose **one** optimal order, fewer linear measurements would leave a rational kernel vector with nonzero $D$. Scale it to integers. There is a strictly positive integer histogram assignment tying every order. Begin with all singleton entries equal to a large constant, giving charges depending only on prefix length. Give the other groups unit histograms and cancel their extra edge prices by inverse zeta in the singleton tables. This integral adjustment is independent of the large constant. Scale the tie assignment until adding or subtracting the kernel vector keeps all entries nonnegative. The two results have identical measurements. Their optimal orders minimize and maximize a nonconstant order function, hence have no common optimum. This proves sharpness for the unrestricted histogram model. Actual signed tuples, fixed calibration tables, nonlinear messages and finite catalogues impose different constraints.

## Reproduction

All fifteen panels completed. The 17 new tests and 179 regression tests passed. Separate clean runs reproduced the pilot, compiler, paired digits, order comparisons, direction records, Hadamard survey and RDIC results byte for byte. The matrix test uses the full population join and a sample replay on each host. Machine timings are excluded from byte comparisons.

Run at repository root with Python 3.11 or later and a C++17 compiler supporting 128-bit integers. Retain the checked-in archives of earlier campaigns. The tree panel also reads the XVII pilot. The matrix sweep uses thirteen workers. Timing files hold local measurements separately from reproducible outputs.

```sh
d=$(mktemp -d)
python -B -m composition.schedule_pilot > "$d/schedule_pilot.json"
cmp "$d/schedule_pilot.json" artifacts/campaign17/schedule_pilot.json || exit 1
for p in compiler transport matrix walsh execution primes digits rdic union fox wires trees schedules comparisons forest
do
  python -B -m composition.campaign17 "$p" --inputs "$d" \
    --seconds "$d/$p-seconds.json" > "$d/$p.json" || exit 1
  cmp "$d/$p.json" "artifacts/campaign17/$p.json" || exit 1
done
python -B -m unittest -v test_composition17 test_schedule_pilot test_composition16 \
  test_composition15 test_composition14 test_wire_powers test_composition13 \
  test_label_pilot test_composition12 test_composition11 test_rdic_fox_pilot \
  test_composition10 test_composition9 test_digit_pilot test_composition8 \
  test_composition7 test_parsimony test_composition6
```

For the direction-record calculator use one partition per copy. The following example mixes two different partitions.

```python
from itertools import product
from composition.seventeen.wires import price

grid = set(product(range(1, 7), repeat=2))
first = {(a, d) for a, d in grid if a <= 4} | {(5, 1)}
second = {(a, d) for a, d in grid if a <= 5 or d <= 2}
assert price([[first, grid - first]] * 7, 7) == 3
assert price([[first, grid - first], [second, grid - second]] * 7, 12) == 68
```

## Recommended next experiments

1. **Matrix and compiler.** Prioritize the 1,164 remaining rank-nine windows and the larger 23,018-window rank-eight set. For internal spans of rank at least five, distinguish easy success from a need for isolated quotient representatives. Look for actual substitutions among survivors. On the compiler line extend the output alphabet to signed pairs and triples beyond subforms, keeping the live products and explicit reversal costs.
2. **Directions and Fox H.** Determine whether a nonrectangular ideal can beat all endpoint boxes with different partitions. Seek a global obstruction or an explicit rational point of the binary square system. Check nonnegativity separately for any split. Continue the base-58 style identity search on independent centres with genuine misses.
3. **Order recovery.** Reduce the multiplicities of the degree-thirteen example and determine the dimension of order comparisons restricted to realizable weighted Jones profiles. Try a sparse representation of the nonzero comparison coordinates and measure its online break-even point. For restricted unions acquire only the intersections needed by the arriving queries.
4. **Transfer.** Hold out larger Hadamard shapes and compare adaptive measurements with a rule equivariant under leaf permutations. Test mixed corrections that may feed each other. Survey seven-vertex overlap deletions, and compare the fixed validation period with a policy that learns the next gap on past streams alone. Retain the independent prime-yield check and extend the digit quotient method to triples.
