# One more Jones record, one more edit and one more probe

20 December 2026 · [Campaign XXV](campaign25.md) · [Frozen choices](twentyfive/protocol.md)

## A shorter simultaneous Jones separation

[Prefix search](twentyfive/prefix.cpp) · [Full pricing](twentyfive/representations.py) · [Menu and witnesses](../artifacts/campaign25/representations.json)

**461 records suffice before the edit**, down from [532 in XXIV](campaign24_prices.md). The following lower bound concerns only the specified alphabet. Start with one copy of each even or odd parity row of the eight-letter cube, 128 rows on either side. Use the same common additions from the following nine types and the same final insertion $R_{32}$. Each $R_i$ adds one to the letters `gfvibstw` selected by $i$ starting at the low bit, at `point(0,0,11)`. The extra row is `(0,0,0,0,23,17,0,2,0,5,0,1,0,2,0,3,7,0,0,0,1,0,0,0,3,9)`.

| Common addition | 0 | 1 | 2 | 4 | 8 | 16 | 64 | 128 | Extra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Copies | 3 | 102 | 26 | 1 | 38 | 17 | 101 | 41 | 4 |

The common part cancels from every signed contrast. Degree at most seven cannot see all eight independent letters, so the two histories have equal moments there, including after the edit. The search tries each ordering of the seven other failures before Q13 and works backwards, raising a count until the designated first test is optimal on that suffix for both IX histories before and after the edit. That selection is heuristic. The full fourteen-test optimizer prices both candidates and their sum before and after, under each law. Prices also agree with literal uncompressed replay, including the XXIV control.

| Law | Initial, either | Edited even | Edited odd | Best simultaneous | Excess |
|---|---:|---:|---:|---:|---:|
| Width | 1,175,905 | 1,319,439 | 1,226,587 | 2,589,344 | 43,318 |
| IX | 3,273,091 | 3,299,575 | 3,298,184 | 6,599,150 | 1,391 |

Initially there are 720 optima each and a common first optimizer for each law. After the edit the two optimal sets have sizes 720 and 120. Positive excess rules out a common order including all ties.

### A necessary prefix bound

For the stated additions the first possible initial length lies in **[133,461]**. We use only IX for the lower bound. Every record fails Q11. The eight toggled tests are Q2, Q3, Q8, Q10, Q12, Q13, Q14 and Q1. The extra record fails Q5, Q6, Q11 and Q13. Delete any test that cannot reject a surviving row, placing it after Q11. This cannot increase work since every gate is charged once on each surviving input. An optimum remains optimal. Thus before Q11 at most one auxiliary test Q5 or Q6 need occur, before Q13.

Tabulate the price of each possible next action at every subset of these ten tests on each parity half and on the ten individual row types including the edit. The signed difference of a step is zero before seven toggles and after seven if the next test is auxiliary or Q11. Thus any order stopping before the eighth has equal total on both halves. If each side had such an optimum the least such price would give a common order. Hence one side must strictly beat **every** order stopping early.

There are $8!$ full orders without an auxiliary and $2\cdot8!\cdot(1+\dots+8)/8$ with one, or 403,200 total. Compare each to competitors dropping a toggle, delaying a test, moving a later test to the front of a suffix, or finishing that suffix with a parity-independent plan. For any competitor write $d$ for the candidate minus competitor bills by input type. For either chosen side the resulting necessary inequality is
$$
 \sum_j (-d_j) n_j \ge d_{\rm side}+d_{32}+\epsilon ,
$$
where $n_j$ are the nine common counts. Use $\epsilon=1$ when the competitor necessarily stops early and zero for weak inequalities. The shifted costs are integral.

For the deletion and delay comparisons, only rows first eliminated at the moved test can benefit from its earlier position. Work backwards bounding the minimum number in each such group using the cheapest later penalty and the largest current saving. Also combine inequalities with nonnegative multipliers. If the combined right side is $D>0$ and the largest combined coefficient at most $C>0$, then at least $\lceil D/C\rceil$ additions are necessary. A floating tableau merely proposes multipliers. Each credited bound uses rounded nonnegative integers, exact sums in wide integers and a denominator at least one. Early exit is allowed once a lower bound reaches the running minimum. The weakest bounds over all orders are 18 extra records on the even side and five on the odd, giving $128+5=133$. No optimality claim attaches to the 461 witness.

## Bringing 71 more localized rows into explicit arithmetic

[Frame search](twentyfive/variations.py) · [Integer expansion](twentyfive/pell.cpp) · [Both minors](../artifacts/campaign25/variations.json)

Rebuild the 1,592 ordinary rows and both modular ranks first. Insert the ordinary space before projecting the localized charges. Replay the 360 previous pivots. Search $0\le p\le3$, $0\le q\le16$, $0\le z\le9$ in increasing $p+q+z$, with $n=2$, $k=0$ and $e=4+p+q+z\le32$. When Q13 is to hold take $q=(p+1)^2$. When both Q9 and Q14 hold restrict to $z=p^2$. Vary $h,j,w,g$, the choice of $\ell$, $b$ and the integral quotient for $t$. Try the first two available exponents per failure mask and single-letter increments $2^{16}$ and $2^{256}$ on ten coordinates. These are selection rules. Every admitted tuple must give the requested residual pattern.

Use the [XXIII completion](campaign23_prices.md) at power $16a$. The four altered coordinates $c,d,r,u$ do not enter any retained charge, checked on the actual graph. The proxy also fails Q7, which the full completion repairs. For every selected exponent, exact modular powering leaves only $16a$ among $a,2a,\ldots,16a$ satisfying both congruences. The [divisibility argument](campaign24_prices.md#four-more-literal-locality-rows) rules out intervening exponents in this construction. An odd power has second coefficient $\pm1\bmod a$ and for $2h$ it is $(-1)^{h-1}2ha\bmod a^2$.

Among 2,156 additional candidates the common selection retains four literal zero-level rows and 86, 168 and 45 rows with $e=4,5,6$. Together these give **303 literal and 57 symbolic rows**, compared with 232 and 128 previously. For each of these three frames compute the entire Pell pair by repeated squaring, verify its norm, and check $16a^2r=Y$, $4ad+1=E$, $uc=2E^2-2a^2$. The last two equalities give Q11 identically by $(E^2-1)(2E)^2+1=(2E^2-1)^2$. The two smaller frames also have independent Python expansions.

| $e$ | $a$ | Bits of $c$ | $d$ | $r$ | $u$ |
|---|---:|---:|---:|---:|---:|
| 4 | 244 | 244,054 | 139,449 | 34,837 | 34,865 |
| 5 | 4,060 | 5,905,563 | 3,374,593 | 843,612 | 843,652 |
| 6 | 87,814 | 171,349,898 | 97,914,209 | 24,478,504 | 24,478,557 |

The remaining exponents use the exact symbolic completion. Both new localized ranks equal 360 modulo 1,000,000,007 and both ordinary ranks equal 1,592. Thus both 98,305-dimensional certificates stand with the same number of addresses.

## How long may the request remain hidden?

[Disclosure choices](../artifacts/campaign25/dispatch.json) · [Complete state layers](../artifacts/campaign25/fold.json) · [Disclosure solver](twentyfive/dispatch.py) · [State solver](twentyfive/fold.py)

Use the XXIV 250-host optimum sets on all 25 price cells, retaining exact breakpoint ties. Reveal an original nine-bit request. After the first threshold answer disclose its positive single insertion, including an unchanged request. A fixed disclosure scheme must allow a common optimum on each leaf for each possible edit. Intersect the answer masks, extending an interval as far as possible. Each failed extension forces a cut. This greedy count is exact by hereditary feasibility. After a given first threshold, each branch and disclosed edit instead gets its own optimal interval partition. Balanced threshold searches realize the ceiling binary logarithm of each count.

| Fixed depth | Adaptive depth | Requests |
|---:|---:|---:|
| 0 | 0 | 103 |
| 1 | 1 | 333 |
| 2 | 2 | 71 |
| 3 | 2 | 5 |

The five masks are 254, 375, 471, 477 and 502. Even a universal first split before cell 7, 8, 9 or 10 (zero-based indexing) allows two questions in total if the edited request becomes known. XXIV's eleven global intervals require four questions while the request is hidden throughout.

For a public remaining horizon $h$, two initial masks can share a state only if for every common insertion mask of size at most $h$ they share an answer in each price cell. At one insertion this leaves 6,080 pairs. At two it leaves 103. Enumerate maximal cliques by pivoted recursion, then intersect **all** answer sets on each clique. At depth one four size-four and two size-three cliques fail. Replace those by all feasible subsets and keep inclusion-maximal groups. At depth two none fail. The synthetic four-way control still gives 60 joint failures despite pairwise compatibility.

At depth one 273 of the 277 maximal groups have private masks, each belonging to only one group. They cover every mask. At depth two all 482 groups have private masks. A state can contain at most one such private representative per distinct mandatory group. Assign each mask to its first selected group. After each possible labelled edit, merge successor sets only when the full future intersection survives. The resulting explicit deterministic layers have sizes **273, 22** and **482, 273, 21**. Thus 273 and 482 are exact peak widths with public horizon. Both require nine bits even though three insertions are needed to distinguish every pair. The old complete restoration table, including reappearances after failure, is independently reproduced. The optimum for time-independent transitions with hidden remaining horizon is a different question.
## Ordering overlapping signed blocks

[Compiler](twentyfive/compiler.py) · [Every assignment](../artifacts/campaign25/compiler.json) · [Steering scores](../artifacts/campaign25/steering.json)

Reconstruct all 41,472 ordered pairs and overlap assignments. Check literal product intersections, common signed input forms, additions, transpose lower bounds and original live peaks. For each fixed assignment also emit dependencies recursively, once in forward output and input order, once reversing both. Signed references receive their new absolute gate number while preserving the ordered operands. Every selected plan is evaluated on all input monomial coefficients. Count live values backwards, removing the produced name and inserting both parents. Choosing the minimum peak of the three schedules **repairs all 192 previous cap failures**. The highest selected peak is 22. These are constructive upper bounds on storage.

Every assignment therefore competes at cap 32. For each of six masks the minimum of products plus additions is 46. The minimum at product price 32 is 575, unchanged and five above the [570 control](../artifacts/campaign24/compiler.json). Within-menu arithmetic optimality follows from pricing every assignment and attaining the selected arithmetic under the cap. The three-schedule comparison does not minimize live storage over all permutations.

[Steering](twentyfive/steering.py) compares literal first, maximum shared products then forms, the same with a preference for lower scheduled peak then larger peak reduction, and putting the peak first. Keep both rate splits, all misses and every tie. A separate 2,952 programs use one further output of each of the 41 hosts, with the last fourteen held out. The following numbers are summed excess price at rate 32.

| Held group | Menus | First | Incidence | Peak as tie break | Peak first |
|---|---:|---:|---:|---:|---:|
| Last two masks, both blocks fixed | 3,456 | 3,456 | 33,184 | 63,424 | 44,128 |
| Left block and assignment fixed | 528 | 17,272 | 0 | 0 | 720 |
| Column attachment, both blocks fixed | 126 | 42 | 1,386 | 1,914 | 1,916 |
| Row attachment, both blocks fixed | 126 | 0 | 0 | 2,772 | 2,772 |
| Column attachment, assignment fixed | 168 | 0 | 0 | 0 | 445 |

Extra storage information can actively hurt when choosing the owner of the overlap, even though it helps establish feasibility. The scores never prune an assignment. The signed seed schedules have their own [lifetime tests](campaign25_history.md#eml-signed-seed-lifetimes-and-edited-state).

## Incremental forecasts after eviction

[Packed index](twentyfive/comparisons.py) · [Counters](../artifacts/campaign25/comparisons.json) · [Measurements](../artifacts/campaign25/comparisons-seconds.json)

Use three seeds starting at 25023, both price models, 48 records and four successive windows at offsets $0,h,2h+3,2h+4$ with $h=1+((\mathrm{seed}+n)\bmod4)$. Across the held-out shapes $n=1,2,4,6$, the state and edge counts are $(4097,32768),(6145,48128),(7681,58624),(8065,60864)$. Match the support hashes across windows, seeds and pricing laws for each shape. Retain the old edge budget 32,768 and require a dense second window. A dense selection drops the optimizer and index before the next request.

Pack the set of live masks in a 16,384-bit integer. Starting from the empty mask, for each support take the union with its image under adding that support. To force a bit $i$, retain the states containing it and shift the rest by $2^i$. For a warm edit only states containing a changed support are invalidated. Their bit set is the union of cached supersets. Intersect it with each of fourteen fixed coordinate sets and sum the populations for the exact number of outgoing edges. The full forecast, explicit index and packed version agree with the optimizer's counters, including rebuilds. The direct full-order charge, optimizer, dense planner and tie counts agree throughout. There are 84 cold arrivals and 12 warm ones.

The first version enumerating the index cost 40.02 seconds across 96 cases in the final comparison. The packed version cost 0.356 seconds and the full forecast 10.27. Cutoffs 256, 4,097 and 7,681 cost 0.19, 3.13 and 5.13 seconds. The cheapest cutoff always selects dense here. A full dense solve over all cases cost 59.77 seconds and the fold solves 102.62. These are measurements on a shared machine, with construction and verification distinct. Faster forecasting alone does not establish faster solving.

## Probing unequal dwells

[Schedule learner](twentyfive/execution.py) · [Stream bills](../artifacts/campaign25/execution.json)

Train only on XXIV. Hold out 24 streams at seeds 25001–25024, changing the two switch times and retaining all six group pairs and both widths. Charge the complete probe on four examples and subsequent execution on 64 different examples at each step. For each switched interval missed in its entirety, charge its full frozen execution cost as an additional penalty. A gap of more than one batch between successive probes evicts the warm table and the next probe incurs the training charge 5,952. Initial training is already billed. These are explicit loss conventions.

Use a shortest path from an initial inactive sentinel through the chosen probe times to 24. An edge from $i$ to $j$ pays for probe $i$ when present, the resulting decisions through $j-1$, every full switched interval after $i$ ending by $j$, and any rebuild at $j$. Sum over training streams, minimizing lexicographically on ties. Verify each selected loss with a separate forward replay.

| Rule | Work including training and probes | Probe share | Misses | Rebuilds | Work with both penalties |
|---|---:|---:|---:|---:|---:|
| Old lag nine | 980,751 | 62,522 | 8 | 168 | 2,004,068 |
| Old lag zero | 1,014,033 | 102,197 | 8 | 48 | 1,323,110 |
| Every batch | 1,038,574 | 145,449 | 0 | 0 | **1,038,574** |
| Every six | 990,739 | 25,281 | 17 | 72 | 1,504,879 |
| Every nine | 1,037,593 | 19,229 | 17 | 48 | 1,408,885 |
| First only | 1,112,459 | 5,276 | 48 | 0 | 2,022,393 |
| Fixed | 1,372,186 | 0 | 48 | 0 | 2,282,120 |
| Learned on work | 1,064,530 | 22,355 | 19 | 72 | 1,608,955 |
| Learned with misses | 993,041 | 56,108 | 5 | 144 | 1,858,406 |
| Learned with both | 1,036,314 | 140,245 | 3 | 0 | 1,042,543 |

The joint learner and the fourfold rebuild-price control select probes 0 through 22. Skipping the last batch costs three missed returns and loses by 3,969 to probing every batch. Keep both the work-only and fully priced comparisons.

## Stopping within a division budget

[Selection and replay](twentyfive/primes.py) · [Individual bills](../artifacts/campaign25/primes.json) · [Ranking and checking times](../artifacts/campaign25/primes-seconds.json)

Preserve the [226 versus 227 loss](campaign24_prices.md#prospective-streams-and-division-budgets) in training. Choose among fifteen list and loop combinations by the largest deficit to the best at each XXIV stop, breaking ties by total deficit then menu order. Take fractions $3/4,7/8,1$ of 9,000,000 or 200,000,000 divisions. The degree-four choice visits the single list in reverse within each base. The degree-five choice visits the frozen list in forward base-major order. Recompute the price and hit indicator independently for every distinct value. Reconstruct the untruncated totals and charge all partial work through each stopping point. Ranking is separately timed.

| Degree and start | Selected | Frozen constant-major | Best of 15 at each stop |
|---|---|---|---|
| 4 at 1296 | 40, 49, 57 | 41, 48, 56 | 44, 51, 58 |
| 4 at 1328 | 44, 50, 57 | 40, 48, 55 | 45, 52, 58 |
| 5 at 1296 | 36, 42, 47 | 35, 40, 46 | 36, 42, 48 |
| 5 at 1328 | 33, 39, 45 | 36, 41, 46 | 36, 41, 46 |

At full budget this gives 206 versus 203 and a hindsight 210. The largest held-out single deficit is four, at the earliest stop of the first window. The selection rule remains a forecast.
