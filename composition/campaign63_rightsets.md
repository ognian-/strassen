# Paying for a lost decision

[Predictions](campaign63_rightsets_predictions.md) · [Actual appointments](campaign63_rightsets_marks.md) · [Rank of walk 19](campaign63_rightsets_rank.md) · [Writes and phase tables](campaign63_rightsets_round.md) · [Attendance and reserve](campaign63_rightsets_reserve.md) · [Receipt and grant](campaign63_rightsets_signal.md) · [Polygon faults](campaign63_rightsets_points.md) · [Physical inventory](campaign63_issued.md) · [Independent replays](../test_composition63_rightsets.py)

## How many dates to hide on an exchange?

[Two-ended paths](sixtythree/rightsets_crest.py) · [Intervals and actual crossing indices](../artifacts/campaign63/rightsets_crest.json) · [Earlier dates](campaign62_rightsets.md) · [Radius theorem](campaign61_rightsets_routes.md)

Keep the 496 exact peak fees, no purchases and no waiting. Choose one shortest whole-block path at the agreed fee. A random inspector sees the path only at the independently chosen date. Remove the two distinguished letters from its order. Success means detecting an inversion in the remaining letters. The mover knows the distribution but has to choose the path before learning the date.

For $(0,7)$ at fee 40 and length 15 the value is **exactly one half**. Dates 10 and 13 hit every shortest path. The ledger contains two physical shortest paths whose bad dates are 8 through 10 and 11 through 13 respectively. No singleton can hit both, and no distribution can put more than half on each. This also distinguishes a simultaneous budget of two dates from a single randomized one.

There is a general reason for the equality of packing and inspection prices on the following class. Let $m=2(b-a)-1$ be the number of required pair crossings and $K>0$ the least attainable peak number of background inversions. A path must spend $m$ moves on distinguished crossings and at least $2K$ on the background. Suppose the length reaches this sum. Then both distinguished letters move monotonically through exactly the required partners. The background inversion count rises by ones up to $K$ and falls by ones to zero, ignoring the distinguished moves. Every dirty set is a single interval. A split as in the [output experiment](campaign63_rightsets_round.md) requires slack here too.

For intervals take the least remaining right endpoint, keep its interval as a witness, and remove all intervals hit by that date. Iterate. The $r$ kept witnesses are disjoint, and the same $r$ dates hit everything. Uniform sampling among them has value $1/r$ and the disjoint witnesses prove optimality. For $s$ inspections sample distinct dates, attaining $\min(1,s/r)$ by the same averaging argument. With feedback from earlier inspections the all-negative branch still specifies a randomized list of at most $s$ dates. It must hit each witness to win on it, giving the same upper bound.

### Producing the decisive intervals

Start at the exchanged end. Follow the distinguished letters in their required directions, recording the three background sets before, between and after them, each internally sorted. As in LXI, allowing internal moves for free gives a relaxation. If the sorted intervals have $c$ background inversions, fetching a letter $d$ places from the required end costs at least $c+d$ at the crossing. Test the actual peak fee on that adjacent pair. It depends only on the prefix set and the pair. Resort after moving. At a mutual crossing require adjacency of the distinguished letters.

At least one crossing must require $c+d=K$ in this relaxation. Otherwise the projected path passes the lower-radius obstruction at $K-1$. For the earlier controls the code also tests this obstruction directly under monotone distinguished motion. At the **first** such event the order is uniquely specified. Every inversion outside the compulsory inter-interval ones and the fetched letter would violate $K$. A mutual crossing cannot be first, since on reaching it the sorted count already had to be below $K$.

In particular the omission of exterior moves from the test is exact. The two distinguished letters cannot encounter an exterior letter in $m$ moves. Neither inter-interval inversions nor the forced fetch involve an exterior letter. At the compulsory peak all $K$ background inversions are already accounted for. An exterior swap would therefore have to disappear before that peak or arise later, violating monotonicity on one of the halves.

At each candidate peak solve both sides again with literal permutations. In the direction toward its own end, each step must decrease ordinary inversion distance to that end by one. Test the actual fee at every step. Maximize the number of clean dates on each side independently. Gluing successful solutions preserves the shared adjacent pair and attains length $m+2K$. This gives a dirty interval **contained in** that of every solution with the same event, so the shortened list suffices for packing and hitting. The test replays the chosen disjoint paths on the original 32-letter board. As a weaker bound, growing clean-only frontiers from both ends excludes clean dates beyond both maximum depths. That bound remains valid when a search reaches its state allowance.

### New prices and current boundary

Among 55 old controls, 54 complete and nine of those rule out the elementary length $m+2K$. On the 45 complete sharp-length controls the counts at $r=1,2,3,4,5,6$ are $14,14,7,8,1,1$. For example $(7,29)$ has length 45, a hidden one-date value **exactly one sixth**, with six disjoint three-date witnesses tiling dates 23 through 40. These interval results agree with the older direct shortest-path date checks. The independent physical test replays the chosen witness permutations.

Of the former 36 open date tests, four now give **all** compulsory dates.

| Pair | Former length ceiling | Sharp length | Complete compulsory dates |
|---|---:|---:|---|
|0,10|29|29|12–26|
|12,23|35|29|17–23|
|15,23|29|23|11–20|
|18,25|27|21|9–19|

Two further lengths decrease by six. At $(8,23)$ the new length is 37 with at least date 25 compulsory. At $(10,23)$ it is 33 with at least dates 21 through 23 compulsory. The clean-only test also forces dates 26–37, 28–39, 31–37 and 26–33 respectively for $(1,18),(1,20),(8,29),(12,29)$. At ten further pairs the elementary length is impossible. In particular $(0,25)$ now has sharp length 53 by parity and the earlier upper witness.

Together this gives 464 exact date sets, 28 of those with at least one compulsory date. Another six incomplete sets have a certified nonempty subset. Of the 36, ten with radius above five and slack in the upper length are left out of the scan. The rest contain fourteen completed tests of the elementary length and twelve partial tests with the 5,000-state stopping threshold. In incomplete records the archive field `inner` is the lower certificate where a sharp-length route exists. The field `forced` is only an intersection for the *found* witnesses in that case, an upper bound if populated. Empty searches ending at a cap never certify an exclusion. The next step is to cut at both sides of a single excess pair, keeping track of an exterior letter if one participates in it.

## Can releasing a private exit actually help?

[Rebuilt conflicts](sixtythree/rightsets_exit.py) · [Changing sets](../artifacts/campaign63/rightsets_exit.json) · [Earlier pressure witness](campaign62_rightsets.md) · [Original palette comparison](campaign61_rightsets_eml.md)

Keep the 14,027 assignments, all 4,129 states and 17,679 outgoing requests. For each of the 81 offered physical ranks we may serve all its outgoing requests privately, as in LXII. It keeps its incoming name and all report obligations. The test releases a physical row **before** identifying the equal commissioned names. With unrestricted colors a fresh search does find new transfers.

| Extra alias | Old minimum omissions | Exits improving by one | New optima there | Other exits with new optima | New optima there |
|---|---:|---|---:|---|---:|
| bdel=ek |62|3753|1|3621,3565,3407|21|
| behl=ek |60|3621,3753|4|3565,3407|9|
| None |58|3621,3753|11|3565,3407,3295|33|

Each optimum in the last two count columns is a new pair of exit and retained offer list. Counts include the same list at distinct exits if it occurs. There are sixteen strict gains, sixty-three new ties. For example release 3753 lifts the singleton prohibitions on offer numbers 26 and 80 (zero based), even though it is offer number 34. Release 3407 produces three, six and twenty-seven new ties. Focusing on the lost source alone misses these histories.

For the proof recheck every earlier singleton and conflict on the modified graph. The surviving prohibitions remain necessary. Hit them with a minimum omission set by branching on an offer inside the shortest surviving conflict. If the surviving list forces two different colors together under successor closure, shrink the list to a conflicting sublist and repeat with this additional constraint. It excludes the current trial, so the process terminates. A consistent trial attains the lower bound. Enumerate all minimum covers of these constraints and close them separately. With no color limit, consistency suffices by assigning a fresh name to each uncolored class. In the no-change cases the old conflict bound and old optimal candidates remain valid. LXII tested every old candidate on every release and its counts of consistent ones equal the number already consistent without any release, multiplied by 81. Dropping equations preserves consistency. Thus this reuse loses no additional solution.

Rebuilding with no release also recovers the old 10,2,43 candidates and 1,2,6 consistent lists. The earlier 2,556 one-extra-omission comparisons concern a different face. The 14,035 reference is rechecked on the unmodified graph with 128 names and peak 19. Each of the sixteen strict gains contains one of the old optima. Every old optimum at that same release already required a 129th color by LXII. This immediately rules out **every strict gain** at seven bits. Ties need their own tests.

[Finite palette recheck](sixtythree/rightsets_pressure.py) · [All 79 pressure certificates](../artifacts/campaign63/rightsets_pressure.json)

**None of the 79 new optimal transfers fits seven bits.** Independently rebuild each private exit, close the paid colors, then the retained offers. For any boundary state first try each existing color with its full equality and successor consequences. If every choice forces a color collision, the state must take a fresh name. The choice of an unused label does not matter since all prescriptions have already been assigned. Continue, forcing single choices if necessary at saturation. In fact all 79 reach a 129th mandatory name before needing this last step. The corresponding records give the initial count and ordered list of physical ranks forcing new names. Thus releasing one of these 81 exits still fails to reach the new unrestricted optimum at seven bits. Nothing here excludes every transfer after **further** omissions.

The smaller witnesses at 3407 remain separate. The first takes 123 names and forces two more at 3621 and 3873. The second takes 123 and forces one at 3795. These are lower bounds 125 and 124 with feasibility unresolved. The third starts at 124 and forces five, failing. These tests hold the name assignment fixed on commissioned histories and charge no bits for the extra exterior service.

The connection with [fourth-call menus](campaign63_rightsets_marks.md) is that a coarse optimum can be attained while its required names exceed a physical alphabet. The converse test was to try adding one missing name by releasing a physical transition instead. This improved the unrestricted optimum on five assignment-exit pairs, but never removed the finite-name obstruction at that optimum. Next try releasing 3407 together with one improving exit. In the address problem try waiving the last 256 requirement only at an announced sibling, keeping the same physical bits. These are changes to legal continuation, distinct from disclosing more of the prior history as in the [quote experiment](campaign63_rightsets_signal.md).
