# Campaign XXIV · The shortest separating future

20 December 2026 · [Campaign](campaign24.md) · [Unrestricted proof](campaign23_prices.md) · [Selection rules](twentyfour/protocol.md) · [Tests](../test_composition24.py)

**Adding one record to each of two fixed 532-record histories can force them to use different Jones orders under both pricing laws.** The signed moment contrasts through degree seven agree throughout. On a different problem with only nine possible positive edits, we can compute the entire distribution of shortest separating futures.

## One insertion for both laws

[Common pair](twentyfour/common_order.py) · [All bills](../artifacts/campaign24/common_order.json) · [Single-law rays](../artifacts/campaign24/representations.json)

Let $R_i$ start at `point(0,0,11)`. Increment the letters `gfvibstw` indicated by the eight bits of $i$, low bit first. Every row fails Q11. The additional failures are Q2, Q3, Q8, Q10, Q12, Q13, Q14 and Q1 respectively. Use each even-parity row once on the left and each odd-parity row once on the right. Their signed difference is exactly the [degree-eight difference](twentythree/representations.py) checked in XXIII. Keep these multiplicities unchanged.

### A fully expanded example

The smallest construction here uses Q13 as the final rival of Q11. The seven prefix tests can now be relatively cheap. For each of the two parity histories add the following 404 rows. The last row type is external to the cube.

| Row | 0 | 1 | 2 | 4 | 8 | 16 | 64 | 128 | Extra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Copies | 3 | 160 | 119 | 10 | 23 | 71 | 13 | 1 | 4 |

Use the extra tuple `(0,0,0,0,23,17,0,2,0,5,0,1,0,2,0,3,7,0,0,0,1,0,0,0,3,9)` in alphabet order. Add one $R_{32}$ to each history. Solve all fourteen tests on both histories and on their sum before and after the edit. The grouped solution was also priced by expanding the actual 532 and 533 rows.

| Price | Initially, either history | Even after | Odd after | Best common total after | Excess |
|---|---:|---:|---:|---:|---:|
| Width | 1,077,266 | 1,220,800 | 1,127,948 | 2,392,066 | 43,318 |
| Frozen IX | 3,784,949 | 3,810,561 | 3,810,042 | 7,621,122 | 519 |

Initially each law has the same first order and 720 minimizing orders on the two histories. Even after the edit the IX order need only evaluate seven tests on the even history before exhausting the batch. The full optimizer matters. Subtracting the two separate prices from the minimum on the sum is positive exactly when no optimum is common. This proves one insertion is shortest for this pair.

The histories use 704,661 value bits each with a one-bit minimum per letter. With addresses in a shared 257-type dictionary and count payloads they use 1,393 and 1,333 bits. The insertion uses 1,335 raw bits or nine address bits and a one-bit count, excluding dictionary and delimiters. This smaller witness came from moving the exposed comparison after the first experiment, then lowering the prefix multiplicities one at a time. There is no lower bound here on the size of the histories.

### Holding the last comparison fixed

For the original Q1 versus Q11 comparison add the following to **both initial histories**.

* Use 10,234 copies of $R_0$ and 3,620 copies of the extra tuple in alphabet order
  `(1,0,0,0,25,17,0,2,0,5,0,1,1,2,0,3,9,0,0,0,1,0,0,0,3,9)`.
* For $0\le i<7$ use $13{,}854\cdot 4^{7-i}$ copies of $R_{2^i}$.

After the first seven indicated tests consider Q1 then Q11 minus the reverse. Only $R_0$ and $R_{128}$ can contribute from the cube. The order of the preceding seven tests has no effect on this contrast. For the width optimum the last two of these seven occur in reverse order. For the IX optimum they occur as listed. The common edit is **one copy of $R_{128}$**.

| Law | $R_0$ | $R_{128}$ | Extra tuple | Even after | Odd after | Minimum joint excess |
|---|---:|---:|---:|---:|---:|---:|
| Width | 19 | −136,513 | −16 | 32 | −136,500 | 32 |
| Frozen IX | 1,200 | −5,441 | −3,390 | 4,759 | −1,882 | 1,882 |

For a global check use all fourteen tests. Solve each history and their sum exactly, then directly price the minimizing orders. Initially both return the same first order with 720 ties under each law. After the insertion subtract the two separate minima from the minimum on the sum. A strictly positive answer excludes **every** common optimum, including ties. Zero insertions cannot work for this pair. No rescaling, fractional records or signed deletions enter the witness. Changing the geometric factor from four to two gives another 12 solves. It keeps the width gap of 32 and loses the IX gap. This extra two-law experiment followed the individual constructions below.

Each history contains 302,640,758 rows or 403,718,330,404 raw value bits. The 136 and 130 occupied addresses use 1,531 and 1,471 bits for nine-bit addresses plus count payloads. The continuation has the same payload lengths as above. These 24 grouped optimizer calls, the twelve on the smaller pair and the literal replay took 19.5 seconds together.

### Where fixed-price interpolation stops working

[Ray calculation](twentyfour/representations.py) · [Earlier histories](../artifacts/campaign23/representations.json)

Independently for each law, let $a$ and $-b$ be the first two data columns above. Add $\lfloor b/a\rfloor+1=c$ copies of $R_0$ to each parity class and $(c+256)64^{7-i}$ copies of each of the seven prefix rows. Move along the common ray $t R_{128}$. The final comparison has intercepts $(c+1)a,ca-b$ and slope $-b$. The two candidate prices per history interpolate from zero and one.

| Law | First crossing | Second crossing | Joint excess at one |
|---|---:|---:|---:|
| Width | $2/136513$ | $136534/136513$ | 21 |
| IX | $559/5441$ | $7200/5441$ | 1,759 |

Check zero, both crossings, one and two using exact denominators, 15 global optimizations per law. Within each interval between crossings a fixed order is optimal at both ends. Affinity of **every** order gives optimality throughout the interval. Any other order tying in its interior ties at both ends. Thus on $[0,2]$ the strict conflict is precisely the open interval between the crossings. The minimum bends at a crossing, so interpolation of a fixed bill cannot certify the optimized bill through that point. Clearing denominators is only used for the rational checks.

If the starting batches in XXIII are kept literally, even making the smaller of those two particular comparison differences strictly negative needs 13,445,220,805 and 35,396,881,119 cube insertions respectively. Only $R_{128}$ reduces it. Divide the old positive difference by $b$, round down and add one. The earlier centring batches used 13,445,357,336 and 35,396,887,759 such rows before the other forcing rows. This lower bound concerns that comparison and alphabet. The [unrestricted continuation theorem](campaign23_prices.md#an-exact-continuation-theorem) remains a separate statement.

## Four more literal locality rows

[Selector](twentyfour/variations.py) · [Rows and pivots](../artifacts/campaign24/variations.json)

Try $y=0$ at failure masks 128, 129 and 130 with $x=u=1$. Keep the Pell pair at $e=17$, set $m=a$, vary $d,w$ and allow the free letter $v$ to be 0, 1 or $2^{256}$. Check every constraint, both charge tables and the independence of all affected tests from the proxy coordinates. Place these 18 candidates after the 228 already expanded rows and before the 132 remaining symbolic ones.

Four new literal tuples totalling 1,340 magnitude bits enter both bases. The locality count is now **232 expanded and 128 symbolic**. The remaining symbolic frames have multiplicities 87 and 41. The 1,592 ordinary rows and 360 common localized pivots still give both 98,305-dimensional certificates, meeting the same 1,952-address lower bound for these two stages. The selection uses 378 candidates, 67,662 graph instructions per law and 238,592 and 235,590 modular coefficient updates. Independent rank checks include the old minors.

Trying only to shorten the original powers stalls. Write $Y_k$ for the second coefficient of $(a+\sqrt{a^2-1})^k$. An odd power has $Y_k\equiv\pm1\bmod a$. For $k=2h$ the binomial expansion gives $Y_k\equiv(-1)^{h-1}2ha\bmod a^2$. Thus the required divisibility forces $a\mid k$. In each of the three families exact modular powering at $a,2a,\ldots,16a$ retains only $16a$ under both original congruences. This leaves changes of the underlying tuple open.


## Price disclosure and future edits

[All breakpoint ties](../artifacts/campaign24/dispatch.json) · [Insertion paths](../artifacts/campaign24/fold.json) · [Distance and transition code](twentyfour/fold.py)

Rebuild the 250 programs and all 512 requests from XXIII. Retain the exact 25 prices and samples, all breakpoint ties and the original edit stream. Sweep the sorted price cells. Extend an interval as long as every request has a nonempty intersection of minimizing programs in it. The first failing request certifies that a longer interval is impossible. Removing a prefix preserves feasibility of the remaining piece, so moving the first cut of any shortest interval partition to the greedy cut never increases its size. Induct. This applies to one-winner disclosure by contiguous intervals.

* Before knowing the request we need **11 intervals**, or four binary threshold questions in the worst case. The right endpoints, assigning a breakpoint to the left, are $12,14,29/2,15,23,24,26,30,31,32$ and infinity.
* After the request, 334 masks require one interval, 166 require two and 12 require three. This resolves all 178 earlier conflicts in at most two binary questions. Keep the singleton breakpoint readings for a decoder required to report all ties.

A common positive edit is insertion of one of nine outputs, $x\mapsto x\lor 2^i$. For a pair of request masks define distance zero if some price cell has disjoint answer sets. Otherwise take one plus the least distance of a changed pair after a common insertion. Identical masks and unseparable pairs have infinite distance. Strictly changed ordered pairs increase lexicographically after sorting, so a descending pass is exact. Do this once with complete prices and once with the 11 global intervals, requiring one answer over the interval.

| Shortest separating length | 0 | 1 | 2 | 3 | Infinite |
|---|---:|---:|---:|---:|---:|
| Each experiment | 65,352 | 59,384 | 5,977 | 103 | 0 |

For example, masks 433 and 440 need three edits. Insert bits 0, 2 and 6, then use the last global interval. Check every shorter mask independently. **After three allowed insertions all 512 histories require distinct states**, even for a decoder returning just one optimum. This gives a sharp nine-bit bound when the initial request must be represented before disclosure and later additions. Storing the request suffices.

For a separate whole-group check use first fit in mask order with full intersections. Of the 22 groups in each experiment, eleven first fail after one edit and eleven always survive. The latter are necessarily singletons by the pair result. Keep the group identifier and cumulative edit mask $z$. Each group has a feasibility bitmap indexed by $z$ and all $512\cdot9$ transitions were checked directly on the member sets. For each disclosure rule there are 54,969 good-to-good transitions, 1,353 losses, **985 restorations** and 44,069 bad-to-bad transitions. The archive uses 10 as the infinity marker. An edit restoring feasibility cannot rescue a decoder that already owed an earlier answer. The 60 old examples with all pairwise intersections and empty joint intersection remain a separate control.

## Adjacent crossing blocks

[Code](twentyfour/compiler.py) · [Programs](../artifacts/campaign24/compiler.json) · [All steering misses](../artifacts/campaign24/steering.json)

Take pairs of four-output blocks sharing a row or column of two outputs. Give each common dot to exactly one producer, retaining the non-overlapping dots of both. Combine equal signed products, remove dead terms and compile the six answers. The 41,472 records contain overlap mask, block addresses, assignment, product and input-form intersections, products, additions, transposed bound and live-slot peak. Verify all coefficients after scheduling. Up to two products and six non-unit forms coincide. All additions meet the recorded transpose bound for the chosen plans and the largest peak is 33.

At price 32 per product the direct bill is 588. The best joined bill is 575 on each of six masks. It beats between 76 and 80 of the 100 retained single-block controls completed and restricted to the same requests. The best single-block bill remains **570**. The overlap count alone gives no replacement rule.

Choose by largest product intersection then largest signed form intersection, with the original enumeration breaking ties. Hold out the last two masks. On the full menus both this rule and the first choice hit every optimum in the sense of attaining the best price. Repeat on conditional submenus to test the effect of a partially fixed implementation.

| Constraints | Menus | First misses | First regret | Incidence misses | Incidence regret |
|---|---:|---:|---:|---:|---:|
| First block and assignment fixed | 1,584 | 1,452 | 51,816 | 0 | 0 |
| Both blocks fixed | 10,368 | 3,840 | 10,368 | 3,552 | 99,552 |
| Both fixed, last two masks only | 3,456 | 1,280 | 3,456 | 1,184 | 33,184 |

Attach one more output from each of 41 hosts to 12 choices per mask. Keep 27 hosts for development and 14 for testing. Both rules attain the minimum with all choices available. Fixing the relative inner order leaves four assignments. On the held-out column attachment both miss 42 of 126, with total regret 42 for first choice and 1,386 for incidence. Neither misses on the corresponding rows. These conditioned tests are supplementary. No search branch was removed.

## Choosing the Jones solver

[Forecast](twentyfour/comparisons.py) · [Answers](../artifacts/campaign24/comparisons.json) · [Timings](../artifacts/campaign24/comparisons-seconds.json)

Use seeds 24023–24025, 48 records, one or nine replacements, and one, two, four or six of `wgfvib` as second failures beside Q11. Match support hashes across seeds and both laws. Close the distinct support masks under union. Sum their resulting state degrees to predict cold edges. After edits sum only over states containing a changed support. All predicted counts agree with the optimizer. Compare the 32,768 edge cutoff inherited from the old cold winner against three state cutoffs. The dense and both folded methods return identical costs, orders and tie counts. Direct evaluation verifies the returned order.

| Rule | Folded of 96 cold | Solve s | Select s | Folded of 48 warm | Solve s | Select s |
|---|---:|---:|---:|---:|---:|---:|
| 256 | 0 | 44.890 | 0.128 | 0 | 22.504 | 0.064 |
| 4,097 | 24 | 41.318 | 2.197 | 12 | 19.551 | 1.097 |
| 7,681 | 72 | 55.134 | 3.560 | 36 | 19.523 | 1.789 |
| Edges | 24 | 41.318 | 6.059 | 30 | 14.467 | 3.137 |
| Dense only | 0 | 44.890 | 0 | 0 | 22.504 | 0 |
| Fold only | 96 | 69.429 | 0 | 48 | 21.711 | 0 |

Building the records adds 0.744 s across cold cases. Updating them adds 0.081 s across warm cases assuming the previous table is resident. The expensive forecast helps on warm cases here. Cold solves favor the cheaper 4,097 cutoff. The timing file separates tuple evaluation, acquisition, forecasts, cutoff probes and solves under concurrent load. A mixed policy that discards its memo table must also pay for rebuilding it.

## Prospective streams and division budgets

[Schedule replay](../artifacts/campaign24/execution.json) · [Primes](../artifacts/campaign24/primes.json) · [Ranking and verification times](../artifacts/campaign24/primes-seconds.json)

Use 24 streams from seeds 24001–24024, alternating pairs of short and long middle dwells. The 39,552 distinct tuples include training, probes and production. For each schedule charge both probe orders, sixteen training records per stream and the selected production bill. Lag counts batches until the next probe or the horizon. A miss means there was no probe in a new regime before the next change or horizon. The names of the fitted schedules describe their **training** lag.

| Schedule | Total | Probes | Lag | Misses out of 48 |
|---|---:|---:|---:|---:|
| Fitted lag nine | 975,440 | 58,316 | 53 | 5 |
| Fitted zero lag | 992,488 | 98,506 | 28 | 5 |
| Every batch | 1,025,846 | 144,136 | 0 | 0 |
| Every six | 1,003,271 | 22,726 | 112 | 15 |
| Every nine | 1,054,909 | 17,310 | 199 | 13 |
| First only | 1,061,459 | 5,241 | 610 | 48 |
| Fixed | 1,387,621 | 0 | 610 | 48 |

For degrees four and five respectively allow 9,000,000 and 200,000,000 divisions per 32-base window. Pick list and loop order jointly by XXIII totals with stable ties. The degree-four choice is the union list in forward base-major order. The degree-five choice is the frozen list in constant-major order. Recompute the price of every distinct value independently. Sum every schedule back to the full counts and charge even an incomplete last candidate. Ranking work is timed separately from the division cap.

| Degree | Start | Chosen hits | Frozen constant-major | Best single list order | Best pair list order | Best of all 15 |
|---|---:|---:|---:|---:|---:|---:|
| 4 | 1,232 | 63 | 63 | 64 | 64 | 64 |
| 4 | 1,264 | 58 | 59 | 60 | 59 | 61 |
| 5 | 1,232 | 54 | 54 | 55 | 56 | 56 |
| 5 | 1,264 | 51 | 51 | 51 | 52 | 52 |

The chosen rule earns 226 hits against 227 for always using the older constant-major control. Choosing each window in hindsight gives 233. Retain the control.
