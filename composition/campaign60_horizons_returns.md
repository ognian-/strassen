# LX · Which return histories can still be exchanged?

[Horizon report](campaign60_horizons.md) · [Prediction and controls](sixty/horizons.md) · [Calculations](sixty/horizons_polygon.py) · [Archive](../artifacts/campaign60/horizons.json) · [Tests](../test_composition60_horizons.py)

## Closing the next two anonymous intervals

Use exactly the [anonymous additions and simultaneous nonzero conditions](campaign58_orients.md#back-to-actual-layers). Each axis is supplied. The observer tests feasibility with a budget of cycles and no labelled walk to the first return. The following lists are complete **above the indicated cutoffs**, within that incidence model.

| Budget | Strictly above | Detectable prime axes |
|---:|---:|---|
|10|277|281, 283, 293, 317, 383|
|11|561|571, 577, 641, 643, 769|

At ten the [LIX cutoff](campaign59_spiralreturns.md#a-second-gap-for-anonymous-addition) was 297. The only intervening primes are all attainable, ending respectively in
\[
 16,17,33,66,132,264,281;\qquad
 5,9,18,36,72,144,288,283;\qquad
 32,33,65,130,260,293 .
\]
Use straight doubling to reach 16 and 32. For the middle row use $1,2,4,5$. At eleven, start with $1,2,4,5,9$ and double to 576, then subtract 5. For 577 double to 512 and add 64 and 1. Double 5 in $1,2,3,5$ to 640 then add 1 or 3. Double 6 in $1,2,3,6$ to 768 and add 1. The archive retains all parent pairs, signs and the old witnesses at 179,181,317,383. At nine the [complete earlier census](campaign58_orients.md) still gives exactly 89,101,103,107,109,113,131,137,139,149,157,163,191,193,257 as new marks. In particular 179 and 181 remain interchangeable at nine, then separable at ten.

The new negative results are **563 and 569 at eleven cycles**. Here is why the cutoff can be lowered. The [connected matching reduction](campaign57_gap.md#from-ranks-to-prescriptions) is used for every minor. At lower cycle dimension the odd bound is 513 and the absolute bound 1,024 excludes larger even multiples of either candidate. At dimension eleven take a largest direct family of $t$ forbidden planes. The intersecting case $t=1$ allows only signed sums of two powers, or a power times a small constant, as in LIX. Neither candidate occurs. For $t\ge2$ write $d=11-2t$. The permitted seeds are products of $t$ three-point subsets of binary squares. Each complete or restricted seed fibre contributes zero or a signed power of two by the affine fibre lemma. Absolute sums at $t\ge3$ are at most $27\cdot32=864$. At $t=2$ the bound is $9\cdot128=1152$. Reaching either doubled candidate would require all nine summands of the same sign and magnitude 128, since losing even half a fibre costs 64. That yields 1,152 itself. Thus the absolute sum must equal the candidate and must be odd.

Select $d$ independent exterior equations forced by a singleton fibre. Each is inactive on a hyperplane of the seed variables. At each seed $2^k$ bounds its contribution for $k$ inactive selected equations. Any additional exterior equations can only decrease this bound. The LIX chord bound excludes $t\ge4$ with at most 459. We use two extra facts.

* A full fibre requires **every** exterior equation inactive at its seed. A further restriction using only seed coordinates deletes all seeds meeting one affine condition of codimension at most two.
* On any complete affine rectangle of surviving seeds with an affine section of their fibres, determinant signs along that section multiply to one. Indeed on a binary affine plane of assignments the varying edges form disjoint alternating cycles and the signed matching value is a sign character times a constant. This is the character statement inside the [fibre lemma](campaign59_spiralreturns.md#a-second-gap-for-anonymous-addition). A nonzero sum on a full affine fibre requires its sign to be constant. Consequently on a whole three-by-three grid with a section the signs factor into row and column signs.

**Three independent planes.** Here $d=5$. The largest inactive hyperplane contains 18 seeds. It uses just one square, since a test on two or more nonconstant squares selects strictly less than two thirds of the seeds. Two distinct hyperplanes share at most 12. If the five selected hyperplanes are not identical, the largest possible bound comes from multiplicities 4 and 1 by convexity, giving at most $12\cdot32+6\cdot16+6\cdot2+3=495$. A smaller common hyperplane also falls short. Thus we need 18 full fibres of size 32 on one common hyperplane. A different additional exterior equation would at least halve six of them. Killing or canceling even one drops the bound from 585 to at most 553. All 18 must have the same sign.

The other nine seeds form a three-by-three grid. The five selected equations are active there and determine an affine section. Additional restrictions on the section are affine equations or prohibitions of two-bit values. An additional exterior equation must be inactive on the full eighteen, so its inactive hyperplane, when proper, is the same one as before. On the other nine it gives an ordinary affine equation. A seed-only prohibition has to miss the full eighteen. Its projection on the three pairs of bits may use two equations, but it can remove either no seed or at least three from the twenty-seven. Indeed its intersection with the three punctured squares has minimum positive size three by the [finite test](../test_composition60_horizons.py) of all 126 half-space masks and their pairwise intersections. Thus a further condition removes either no seed or at least three of the other nine. To reach 569 from 576 would require at least seven, so all nine must remain. The sum of row-times-column signs can have magnitude only 1, 3 or 9. This excludes 569, and 563 is already below the reach of nine terms.

**Two independent planes.** Here $d=7$. If each inactive hyperplane occurs at most four times, convexity gives the extreme multiplicities 4 and 3. Each hyperplane contains at most six seeds and two share at most four. The bound is $4\cdot128+2\cdot16+2\cdot8+1=561$. Thus some $H$ occurs at least five times, with each seed outside it worth at most four. Inside, five or six seeds must be present in $H$. A full fibre is worth 128. A smaller one is at most 64.

With five or more full fibres all exterior conditions are inactive throughout $H$ because no other hyperplane shares five seeds with it. The sum is then too far from 563 and 569. With three or fewer full fibres one needs precisely three, and all other three inside $H$ of size 64 with common sign. In this case the three full seeds span an affine plane. Every non-$H$ inactive hyperplane contains that plane and intersects $H$ in exactly that plane. Therefore each of the three smaller seeds activates every selected non-$H$ equation. At most one selected equation can be non-$H$ and the three exterior seeds contribute at most six. Neither required displacement from 576 is that small.

With four full fibres, their four seeds again constitute that common affine plane. Any remaining inside seed activates the same set of exterior equations, so the consistent nonzero contributions have equal magnitudes. To get near either candidate the four full contributions must be positive after fixing the global sign. The only possibilities for the smaller contributions are one 64 or two 32s. In the first case at most one selected equation differs. With three exterior seeds their total is at most six. With four exterior seeds, at most two can lie on that different hyperplane, giving at most six again.

For two 32s the three exterior seeds contribute at most nine. A displacement of 13 is impossible. To attain seven we require two selected equations different from $H$. If their inactive hyperplanes differ from each other as well, every exterior seed activates at least one, so the bound is six. If the same hyperplane $K$ occurs twice, at least two exterior seeds must lie on $K$, since the others contribute at most one. Hence $H,K$ each contain six seeds and select two rows and two columns of the three-by-three grid. The two exterior seeds on $K$ satisfy identical sets of exterior equations because every inactive hyperplane contains $H\cap K$. To reach seven, both must contribute four and the third one. This requires all nine seeds to contribute. Their fibre signs on this grid obey the rectangle rule. For the selected seven equations one can choose an affine section by solving all seven right sides, even those inactive, in the independent exterior coordinates. A further equation must also respect that section where active if it does not shrink the expected fibre size. Thus the six positive signs on the two full rows force the remaining row to have constant sign. Its contribution is $\pm9$, excluding seven. This proves both exclusions and completes the interval.

These arguments concern the ranks needed for anonymous feasibility, before logarithmic aggregation. They do not identify a shortest straight program with a shortest simultaneous diagram in general.

## Travel and joint histograms under two column erasures

Use every permutation of the $n-1$ moving slots on the same first-return polygon, with fixed initial edge. Retain the complete distribution of integer cumulative turns, including the terminal lift. The three protocols are unmarked, positive half of the first edge marked, and the same mark with unknown orientation. In the last, sign reversal sends the count of rises in each prefix of length $j$ after the first edge to $j$ minus that count. Keep the two signs as separate histories. Each purchase groups at most two or at most three dates at **one** visited layout. Damage erases columns and hence projects histograms, even when several erasures hit one purchase. Every schedule is fixed before the losses.

The [computation](sixty/horizons_polygon.py) first accumulates the histogram of binary increases in integer lift. Its integer projections give every joint law. A mask at an away layout is obtained by the corresponding permutation of histories. For each pair of histories, a group that presently separates them costs one plus the least further deletions on any single-column projection to lose the distinction. An agreeing group costs zero to defeat. Sum these costs across purchases and require at least three for every pair. Remove dominated obligations and duplicate purchase profiles, keeping a cheapest representative. The search chooses any outstanding obligation and recursively tries each helping group, allowing repetitions. This exact recursion preserves all lower budgets. Every winner is independently checked by physically projecting its histograms on each of the possible two-column deletions.

At home exchanging the last two moving names preserves all readings, since the terminal lift is already fixed. Any path separating all histories must use the adjacent crossing immediately before that final pair. In particular there is just one possible single-crossing layout change. A closed two-crossing schedule undoes it by its inverse. Costs below are in paid columns, with crossings and mark installation additional.

The open walks are priced by **maximum** travel. Permuting every initial assignment gives the same problem, so one may start anywhere on a route with the same set of layouts. Immediate reversals need not be enumerated in the following small budgets. An initial or final reversal through a neighbor may start or end at the neighbor, saving a move. An interior reversal first occurs with four moves, tested in this initial search only at five vertices. It visits at most three neighbors of one layout. One can tour two in two steps. If all three are present, one swaps only the final pair, adding no new reading. These reductions rely on the full permutation population, repeated purchases at a visited layout and no compulsory return home.

| Vertices | Crossings | Unmarked | Marked | Marked, hidden sign |
|---:|---:|---:|---:|---:|
|5|2|Impossible|Impossible|Impossible|
|5|3|18|12|12|
|5|4|15|10|10|
|6|1 or 2|12|12|12|
|6|3|9|8|8|
|7|1|15|12|12|

Both group sizes give **the same price on every individual walk tested**, even with the sign hidden. At six the three crossings 212 improve the cost before accounting for travel, with one further column saved by the mark. Thus positive travel can resolve otherwise perpetual ambiguities while the anticipated grouping advantage still fails here. The least positive budget with a grouping advantage on the full permutation problem remains open.

There are also conclusions with no small bound imposed on the permitted travel.

* At four, even the concatenated full laws over every layout give just 1,3,6 answers on populations of 6,6,12. No walk solves the full task.
* At five, every comparison has exactly the same deletion distance on the only full triple $(2,3,4)$ as on $(2,4)$ together with date 3 separately. This identity holds on all 276 pairs of the 24 unsigned histories in either orientation protocol and all 1,128 pairs of the 48 signed histories. Permuting layouts only permutes these constraints. Thus **no travel budget can give a triple saving at five**. The first successful open walks require three crossings, either 010 or 101 with moving slots numbered from zero. They cost 18 unmarked columns or 12 with the mark including unknown sign. At four crossings the respective optima fall to 15 and 10.
* At six a date-4 reading distinguishes exactly the ten possible three-slot sets, and all twenty signed sets under the hidden-sign protocol. With ample travel, choose the six complements of the edges of a complete bipartite graph on parts of sizes two and three. The slot membership words have pairwise distance at least three. After any two erasures they remain distinct and the surviving date-4 laws also identify sign when requested. Thus **six singletons** suffice. This matches the lower bound for all joint purchases. Five binary columns cannot give five membership words at distance three. Appending a parity coordinate would require ten pair distances at least four, exceeding the column bound $6\cdot6=36$. Swapping two slots with indistinguishable membership survives every retained joint law. The least travel for the six specified singleton cuts, optimizing the bipartition, is thirteen by breadth-first search on layouts and acquired cuts. One route for part $\{0,4\}$ is 2102123210212. This optimizes the travel of this construction only.

The [earlier home-board gap](campaign59_spiralreturns.md#the-first-home-board-where-a-triple-buys-a-saving) at six still holds on the coarser observable home quotient. The [unmarked six-vertex closed price](campaign58_horizons.md#five-links-on-the-unmarked-six-step-turn) fourteen includes movement. Dropping every correlation except the marginal laws in the new comparison would change the observer again.

### The complete six-vertex travel price

Use the [extra walk calculation](sixty/horizons_travel.py) and [finite certificates](../artifacts/campaign60/horizons_travel.json). The two group-size rules have **the same minimum at every open travel budget**. This concerns the full permutation population.

| Largest allowed crossings | Unmarked | Marked | Marked, hidden sign |
|---:|---:|---:|---:|
|0|Impossible|Impossible|Impossible|
|1 or 2|12|12|12|
|3 or 4|9|8|8|
|5|8|8|8|
|6 through 8|7|7|7|
|9 or more|6|6|6|

**From geometry to codes.** Assign each moving slot the binary word of membership in the purchased prefix cuts at the corresponding layouts. Ignore every date 5. The terminal count is independent of the order for each phase tuple. The remaining columns have cut sizes one, two and three at dates 2,3,4. Every two of the five words must have distance at least three, since swapping the two slots preserves all other readings pointwise. At total price six no terminal purchase is possible by the five-bit bound above. Complement each cut of size three and enumerate all $\binom{20}{6}=38,760$ six-multisets of the fifteen possible cuts of size one or two. The complete filter at distance three gives only 105 multisets.

* All six cuts are distinct. Each separates some pair at distance **exactly** three, a tight pair.
* Seventy-five use only two-slot cuts. Thirty use one singleton and five two-slot cuts, all avoiding its slot.

**Returning the code to a histogram.** Each cut must distinguish its tight swap for *every* assignment after erasing the other two separating columns. A date 3 cannot meet that test. If a date 2 is present it cannot share a purchase with date 3 since the corresponding two-slot cut would contain the singleton. Thus only date 4 can help. Alone date 3 has only eight distinct two-slot answers. With a surviving date 4 in that group the tight swap is inside its three-slot set. Every choice of the nested sets gives one of thirty possible comparisons of inputs to the instrument. The measured joint law has only **28** values on these thirty choices, whereas date 4 by itself always identifies the three-slot set. So a tied pair lies inside one three-slot set, exchanging one of the first two names with the third. Place the tied pair at the slots of the required tight swap. Any other retained columns see exactly the same sets, and no histogram of a different purchase resolves the tie. The same argument excludes a date 2. Alone it has at most two answers, together with date 4 at most 28 of thirty. In the hidden case hold sign fixed throughout this lower bound.

It follows that any six-column solution uses **only date 4**, with six of the two-slot cuts interpreted as complements. Now optimize the walk. Use breadth-first search on the five-slot layout and the subset of its ten complementary pairs already visited. A repeated purchase at a visited cut costs no extra crossings. Store in each subset the least price among date-4 multisets of six to eight columns supported there and meeting the distance bound. These are sufficient by the direct reading of date 4 above. Three literal walks attaining the price decreases use slot numbers from zero and name each purchased complement by its two slots.

| Walk | Complementary pairs, with repetitions |
|---|---|
|21232|12, 12, 14, 14, 24, 34, 34, 34|
|210212|04, 04, 14, 14, 24, 24, 34|
|212321232|12, 13, 23, 14, 24, 34|

In particular the six-cut threshold is nine instead of the thirteen needed for a complete bipartition. The first six-cut winner uses a graph on just **four** of the five names. Its fifth name is determined by remaining absent from every complementary pair.

**The two intervening exclusions.** At four and five crossings keep only the 600 unordered pairs of histories differing by one transposition and hold sign fixed. Even these prevent strict improvements to the table. The calculation enumerates all crossing strings through the budget containing crossing 2. The layout observer is specified by its ordered first three names. Equal sets of such layouts up to an initial permutation give equivalent obligations. Retain inclusion-maximal sets up to that equivalence, using any member as the reference layout with either naming of the last two positions. This leaves 13 and 31 tests respectively. For each, allow all singles, doubles and triples at any of its layouts. Compute the deletion distance of each group on each comparison by projecting all subgroups as before. Track the comparisons still needing three, two or one units of that distance as three bit sets. At a positive need branch on every purchase supplying at least one unit there. Reject a branch if the remaining price is less than that comparison's remaining need since no column supplies more than one. The recursion rejects 8 and 7 unmarked columns at four and five crossings, and 7 marked columns at each. A plan for either sign-hidden service would also work on the marked subpopulation, giving its matching lower bound.

Thus a grouping advantage at fixed home can disappear upon requiring a **finer** target with movement. The result leaves the first possible full-permutation example at seven or more vertices and two or more crossings at seven.

## An intermediate observation on the damaged tree

On the [four-point overwrite experiment](campaign59_spiralreturns.md#repeating-an-overwrite) retain the first damaged coefficient record modulo two immediately after the first write, then the second damaged record modulo four after the second write. Both writes put zero at their address and may repeat an address. Each address is either named at its own date or hidden. The desired answers are the **original** coefficients at those two precisions. The first repair message depends only on the first observation and the original low coefficients. Keep one common translation action on the alphabet and over both precisions.

| Named addresses | Coarse, fine, successive | With translation | Ordinary child capacities |
|---|---:|---:|---:|
|Neither|2,5,9|3,9,13|5,4|
|Second only|2,4,8|3,8,12|4,4|
|First only|1,4,4|1,8,8|4|
|Both|1,4,4|1,8,8|4|

The hidden case formerly required 4,9,17 under translation when **both** observations followed the writes. With both addresses named it required 2,8,12. Knowing just the first address now suffices for the full named saving. The second alone saves only one successive name. In the anonymous case the transported optimum has one fixed first color with five children and a first color pair with four children per parent.

To check the joint requirement enumerate the 32 legal coefficient tuples modulo four times the 16 ordered address pairs, coalescing identical observations and desired responses. For each first observation, count the maximum multiplicity of each low response at any one refining observation. Sorting the counts and taking coordinatewise maxima gives the ordinary child capacities. Under translation enumerate first alphabets with 1-, 2- and 4-cycles of total size equal to the exact first optimum from [the orbit calculation](fiftyeight/_rightsets_chain.py). At a representative of observation period $r$ assign distinct parent colors commuting with the $r$th power of translation. For each fine observation with a fixed desired low response take the period $s$ of that pair. Demand as many distinct cycles under shift by $s$ as occur among the matching fine responses. Combine the maximum demands for each parent orbit and $(s,\text{cycle size})$ over the whole observation family, retaining all simultaneous choices of parent assignments. A child cycle of length $t$ under return to a parent of period $l$ supplies $\gcd(t,s/l)$ cycles of length $t/\gcd(t,s/l)$ there. Minimize the corresponding integer bills. The finite loops in the archive have no truncation by number of assignments. This computation constrains one translation of the message set throughout.

The old paired increment tree on 60 retains 300 separate tree classes versus 350 common-unit orbits. With a trusted opening aperture and two lost reports on the two-position machine, the replay again reaches all common-unit decisions with ordinary advances followed by exchange in three calls. This preserves the 300/350 distinction rather than identifying a tree translation with a free relabelling of both inputs.

## Returning the damaged labels to an actual Niven calendar

On the [three physical clients](campaign57_nivenwalk.md#physical-receiver) keep odd multiplicity, one call per tick through 24 and no restart. Use the actual 15,33,55 cells and prices. Calibrate to the prescribed binary rows $A=x,B=y,C=x+y,D=x+y+u$ before the reports are labelled. Apply an optional unknown transposition of two **report labels** followed by one erasure or one false bit. Compare disclosure before or after the decision. There is no freedom to choose an extra pattern of per-date complements as a code. The instrument is carrying calibrated bits.

| Request | One erasure, disclosed / hidden | One false report, disclosed / hidden |
|---|---|---|
|Point|9 / 14|14 / 17|
|Action|16 / 16|24 / 24|
|Both|17 / 27|26 / 32|

For two possible true bit strings count $a$ discrepancies of type 10 and $b$ of type 01. Unknown transpositions independently on the two histories reduce distance to exactly
\[
                 a+b-2\min(2,a,b).
\]
No permitted transposition changes weight and each repairs at most two discrepancies. Disjoint opposite pairs attain this lower bound. Require distance two for one erasure, three for one wrong report. Propagate the cheapest literal schedule to each four-row count at every tick, allowing waits. These conditions depend only on counts so the recursion is exact. The [record](../artifacts/campaign60/horizons_sensors.json) gives every improvement and its dated purchases. For the action only, the repeated $C,D$ design has distinct total-weight bands even after either fault, explaining the unchanged optimum. But first feasibility moves from tick 7 to 9 or 11 to 13. For both, the hidden-swap price 27 with an erasure first occurs at 17 and the price 32 with a wrong bit at 23. The two loss models should not be charged as two independent erased dates plus a pair of arbitrary wrong reports.
