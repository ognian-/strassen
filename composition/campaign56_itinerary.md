# What a complete itinerary costs

[Forecast](fiftysix/itinerary.md) · [Integral model](campaign55_oddmotion.md) · [Sharp number of gates](campaign56_walls.md) · [Journey replay](fiftysix/itinerary.py) · [Candidate paths](fiftysix/_itinerary.json) · [Lower certificates](fiftysix/_itinerary.cpp) · [Data](../artifacts/campaign56/itinerary.json) · [Tests](../test_composition56_itinerary.py)

## What is measured

Start at the identity on $n=2m$ sites. Each step swaps positions $i,i+1$ on the line. The price is one per step, and the number of inversions must never exceed $r$. A free choice of clock origin lets us read any cyclic window of $m$ labels. One step changes just two complementary windows, whose rows differ by the sign $(-1)^m$. All rows initially vanish. Thus it suffices to offer the changed window starting at $i+1$ at each step. Acquiring every available row is legitimate in a movement lower bound. In the actual protocol a row must be observed when available, and stored.

Use the signed orbit coordinates of LV. Erase columns whose first radius exceeds $r$, leaving rank $d$. Open service can finish anywhere. Closed service must restore the identity. In the reset comparison, after each path we may return to the start at zero price, retaining all readings. This gives the cheapest sum of lengths among covers by paths. It need not agree with the cost of a physical trip. A second comparison branches after a common prefix and pays for each tree edge once. The archive gives the separate shortest-path sum and the size of one prefix tree from the LV pivots. A depth-first tour of this tree costs twice that size.

## Evidence for upper bounds and erasure

The explicit swaps are zero-based. The first independent dates in each listed witness have a signed determinant of magnitude one on the visible columns. The checker constructs the exact inverse, records its largest entry in absolute value and tests the radius again at every step. A closed witness includes its final sorting swaps. The reset witnesses specify the starting dates of all parts. Exactly $d$ readings are sufficient and necessary for these records in the absence of erasures.

Express all other rows in that fixed basis. If the $i$th pivot is lost, the quotient by the other pivots is $\mathbb Z$ on coordinate $i$. Thus the index left by retained extra readings is the gcd of their entries there, with zero denoting a missing rational dimension. The field `erase_gcd` takes **all** other dates. For a smaller purchase, permit also a separately paid repetition at any pivot date. A choice is good for one known erasure anywhere precisely when its coordinate gcds are all one. Losing an extra purchase alone leaves the basis intact.

The exact recurrence begins at all zeros. Choose any unfinished coordinate. Some extra vector must strictly improve its gcd in a successful plan. Try each such vector, take all coordinate gcds and charge one. The order of taking gcds is immaterial. Discard a vector if another divides it coordinatewise on every nonzero coordinate. The extra dates in the archive attain the least number of further purchases **given the stated pivots and route**. A joint optimization of the route, basis and redundancy would be a different experiment.

## Counting the necessary updates

Call swap indices congruent modulo $m$ one gate. Let $d_h$ count columns of first radius at least $h$ among those visible, and work in that projection. Let $a_h$ be the fewest gates that can ever have a nonzero projected reading on one full projected journey. At $h=0$ the convention is instead to count every touched gate, including entirely blind gates. The [wall theorem](campaign56_walls.md) gives a separate full-rank lower bound growing with $m$.

For $h\ge1$ a positive rank requires at least $h-1+d_h$ steps. With return, a stronger bound is
\[
           2(h-1)+d_h+a_h,
\]
rounded up to even. The first $h-1$ updates are blind. At the end of the last $h-1$ updates the levels are at most $h-2,\ldots,0$. In fact already just before this suffix every projected gate has gone to zero. Each gate ever active therefore had a final transition to zero earlier, after the blind start. Those $a_h$ dates contribute no projected rank. This argument counts disjoint dates within **one** projection. Take maxima over $h$. Adding the bounds across levels would spend some dates twice.

In the top layer $h=r$ each useful reading requires a visit to radius $r$. Two such visits are separated by at least two steps by parity. If $d_r>0$, this gives $r+2(d_r-1)$ open and $2r+2(d_r-1)$ closed.

To find $a_h$ use all masks in increasing cardinality. Search actual line orders from home, disallowing a swap whose output has nonzero high projection outside the mask. Only that gate can change its own projection. Thus every other gate remains zero there, and a permitted path can be retraced under exactly the same rule. The reachable rows span the target if and only if a single itinerary can collect a basis, since paths can be joined through home. At threshold zero forbid every swap off the mask. In `layers` the entries are threshold, rank and first successful bit mask. The popcount of the mask gives the price in gates. This test computes rational support. It does not certify integral attainability with that particular mask.

## Certifying lower bounds on physical movement

The native verifier has two representations of the search. For the gate masks it keeps the actual wall of the line. To exclude a price even with more freedom it also permits crossing that wall. Extend the line permutation periodically by $p(i+n)=p(i)+n$. A simple swap exchanges each translate of two consecutive positions, including the pair across the seam. Every line path embeds with exactly its inversion costs.

Use displacement coordinates $v_i=p(i)-i$. An adjacent swap sends $(v_i,v_{i+1})$ to $(v_{i+1}+1,v_i-1)$. Count inversion orbits under simultaneous translation by $n$. There are finitely many, since the displacement is bounded. An adjacent periodic swap only reverses the order of its own pairs, so this length changes by one, down precisely when $v_i>v_{i+1}+1$. On embedded line orders it is the ordinary inversion count. The adjacency graph is generated from the identity through the cap. A breadth-first search records a representative of each orbit under rotation and reflection, taking displacements in reversed order with reversed sign on reflection. These changes multiply readings by a global sign or interchange complementary windows. Rank, absolute indices, prices and the identity are preserved. For actual gate masks carry also the image $z$ of position zero and the sign $s$. Read the physical edge as $z+si-[s<0]$ modulo $n$ and suppress edge $n-1$. Transition to a new canonical chart by composing frames.

The proof search tracks current vertex, spent price and the span of acquired rows by primitive integer elimination. It uses rational independence for exclusion. The new pivot is taken in order of descending first radius. Entries are checked before narrowing, keeping products and differences within signed 64-bit arithmetic. Each step may add at most one pivot. Three further bounds limit the search.

1. **Travel.** Project onto selected high columns. Each potential nonzero reading in this projection is located at its destination vertex. Allow its acquisition for free on visiting that vertex, regardless of the incoming edge. Precompute distances from every vertex to every such location. For resets take the smaller of the ordinary distance and that from the origin. A flat is the set of projected letters in the current span. For each flat and location, compute the least remaining cost by trying every next letter outside the flat, paying the distance and continuing at the enlarged flat. For a full flat the remaining cost is zero or the inversion length home. The recursion strictly raises rank. Each actual completion traces a legal relaxed sequence. Consequently the minimum over these sequences is a lower bound. After a step we apply it to the **actual** new flat.
2. **Last updates.** For each threshold $k$, count a return edge as one if its emitted row is supported only through level $k$ and zero otherwise. Compute the cheapest return in this weight by a reversed zero-one shortest path search. The emission upon reversal is the window at the other end, so the two swapped bits must be toggled. This is done before any elimination of duplicate traversal choices. Suppose $s$ spare movements remain beyond the number of missing pivots and $u$ missing pivot slots are at levels at most $k$. At most $u$ of these charged steps can increase rank by descending pivot order. A bound above $s+u$ excludes the branch. Once full, the inversion length itself prices the return.
3. **Redundant orders.** Equivalent outgoing choices with the same destination and signed row up to global reversal can be merged. Swaps at disjoint positions with distinct gate residues commute in the acquired row set. Keep a list of earlier explored choices that may slide to the front of the current suffix. Transport each through the new chart, dropping it whenever it fails either commutation or availability at the intermediate order. A surviving suppressed move could have been taken earlier through a sequence of legal interchanges. An earliest successful word in traversal order cannot need that branch. Free resets clear the list. The bounded cache tests exact equality of vertex and seen row set before using a record with at least as much remaining price and no more disabled moves. Eviction can only repeat work.

The availability qualification is essential. On fourteen sites after $0,12,8$ at cap four, the extension $9,9,1$ has levels $4,3,4$. Moving the commuting swap first gives $1,9,9$ with levels $4,5,4$. The previous trial reduction permitted this invalid exchange. The archived proof uses the corrected reduction, and the example is a regression test.

Each `exclusions` entry lists mode (open 0, closed 1, reset 2), tested price, projected dimension, projected letter count, location count, flat count including the full flat and initial travel bound. The verifier must reject the entire tested budget. Closure requires even length, so the tested price is two below the offered return. Search misses at an exploratory node limit have no force.

## Prices on the physical line

Each interval has an excluded lower budget and an attained upper price. Exact movement prices in this table hold for both rational and integral reconstruction. They concern only the rank visible under the indicated cap, so successive rows can have different targets. Rank zero at four pairs and below the first listed cap costs zero. For sixteen sites the last two rows use [a separate exclusion run](fiftysix/outercaps.py) with [its own receipt](../artifacts/campaign56/outercaps.json). The main archive gives the gate counts and the initial physical schedules. The separate receipt records the improved 60-step route.

| $m$ | Cap | Rank | Gates touched / active | Separate / tree | Free resets | Open | Closed | Inverse | Fragile | Extra |
|---:|---:|---:|:---:|:---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 1 | 1 / 1 | 1 / 1 | 1 | 1 | 2 | 1 | 1 | 1 |
| 5 | 1 | 1 | 1 / 1 | 1 / 1 | 1 | 1 | 2 | 1 | 1 | 1 |
| 5 | 2 | 2 | 2 / 2 | 3 / 3 | 2 | 2 | 4 | 1 | 2 | 2 |
| 5 | 3 | 3 | 2 / 2 | 6 / 5 | 3 | 3 | 6 | 1 | 3 | 3 |
| 5 | 4 | 4 | 3 / 3 | 10 / 8 | 6 | 6 | 10 | 4 | 3 | 4 |
| 5 | 5 | 4 | 3 / 3 | 10 / 8 | 5 | 5 | 10 | 4 | 3 | 4 |
| 6 | 2 | 1 | 2 / 1 | 2 / 2 | 2 | 2 | 4 | 1 | 1 | 1 |
| 6 | 3 | 2 | 2 / 1 | 5 / 5 | 3 | 3 | 6 | 1 | 2 | 2 |
| 7 | 1 | 1 | 1 / 1 | 1 / 1 | 1 | 1 | 2 | 1 | 1 | 1 |
| 7 | 2 | 2 | 2 / 2 | 3 / 3 | 2 | 2 | 4 | 1 | 2 | 2 |
| 7 | 3 | 5 | 3 / 3 | 12 / 10 | 8 | 9 | 12 | 2 | 3 | 5 |
| 7 | 4 | 8 | 3 / 3 | 24 / 17 | 14 | 14 | 18 | 2 | 4 | 8 |
| 7 | 5 | 13 | 4 / 4 | 49 / 32 | 24 | 25 | 30 | 3 | 10 | 13 |
| 7 | 6 | 17 | 4 / 4 | 73 / 51 | — | 30 | 36 | 4 | 13 | 17 |
| 7 | 7 | 20 | 4 / 4 | 94 / 64 | — | 31 | 38 | 5 | 16 | 20 |
| 7 | 8 | 21 | 4 / 4 | 102 / 67 | — | 28 | 36 | 4 | 15 | 21 |
| 7 | 9 | 22 | 5 / 5 | 111 / 73 | — | 28 | 36 | 41 | 18 | 22 |
| 7 | 10 | 22 | 5 / 5 | 111 / 73 | — | 23 | 32 | 9 | 21 | 22 |
| 8 | 2 | 1 | 2 / 1 | 2 / 2 | 2 | 2 | 4 | 1 | 1 | 1 |
| 8 | 3 | 3 | 3 / 2 | 8 / 8 | 5 | 5 | 8 | 1 | 3 | 3 |
| 8 | 4 | 6 | 4 / 2 | 20 / 16 | 14 | 14 | 18 | 2 | 4 | 6 |
| 8 | 5 | 11 | 4 / 2 | 45 / 31 | 26 | 27 | 32 | 2 | 9 | 11 |
| 8 | 6 | 16 | 4 / 3 | 75 / 47 | — | 34 | 40 | 3 | 12 | 16 |
| 8 | 7 | 23 | 5 / 4 | 124 / 83 | — | 53 | 60 | 3 | 19 | 23 |
| 8 | 8 | 28 | 5 / 3 | 164 / 105 | — | 60 | 68 | 3 | 20 | 28 |
| 8 | 9 | 30 | 5 / 3 | 182 / 117 | — | 48–53 | 56–62 | 6 | 19 | 23 |

* **Gates touched / active** gives the separate minima for the full visible rank. **Separate / tree** prices the prescribed individual paths and their common prefix tree. These two prices are constructive comparisons. The free-reset column is minimized through cap five. A dash means no certification at that cap.
* **Inverse** is the largest absolute coefficient for the first independent basis of the displayed open word. **Fragile** counts its dates for which even retaining every other answer on the walk fails after that date is erased. All positive gcds in this open column are one. **Extra** is the minimum additional paid readings for the same basis when repetitions are allowed. The open witnesses used here are chosen for movement. In particular a smaller coefficient or better erasure protection may be available at the same movement price.
* On ten sites, the first fully visible radius costs six, one more than the uncapped price. The elementary closed lower bound $4+3$ rounded to eight falls short of ten. On fourteen sites and at cap three, separate measurements cost twelve, the prefix tree ten, paid resets at zero return charge eight and a single journey nine. A return home on that journey costs twelve in total. Free resets improve the price also at both five-cap examples on fourteen and sixteen sites.
* On fourteen sites the ninth radius costs 28 even though every one of the 22 coordinates can be individually measured at or below nine. Relaxing to ten removes five movements and lowers the recorded inverse height from 41 to nine. The schedule now has **more** fragile pivots, 21 instead of 18. On sixteen sites the final two columns of first radius nine require just one gate in the projection. Three active gates and five touched gates are required overall. Summing projected gate counts would double-charge the same positions.

### Correcting an upper bound at radius eight

The initial open route in the main archive used 61 steps. The attempt to exclude 60 **found** a 60-step path instead. The verifier now returns each such path in the moving chart and tests successively smaller budgets until the first exclusion. At radius eight the new path has unused seams. Cut at the first one, rotate the swap indices back to the physical line, and replay every step. The first 28 independent dates give a unit determinant. The final height is eight, so returning home by sorting costs eight more. Both minima can be served by the **same prefix**. The search excludes 59 open and 66 closed even with the extra periodic generator. The [line test](../test_composition56_outercaps.py) rechecks the inverse, every loss, the return and the price of further answers. The earlier word has 21 fragile pivots and inverse height three. The new word saves one move and has one fewer fragile pivot at the same inverse height.

## Beyond the first full radius

Once no columns remain hidden, a larger cap can only reduce the price. A cap at least the incumbent length cannot exclude a cheaper open solution. For closed service half that cap suffices. At three, five and six pairs the last rows already give the unrestricted prices. For five and six the [earlier open control](campaign55_oddmotion.md) and the [paid return bounds](campaign56_walls.md) apply. At five a closed journey of length eight never goes beyond radius four, which was excluded above.

| Sites | Cap | Open rational | Open integral | Closed, either |
|---:|---:|---:|---:|---:|
| 14 | 11–12 | 23 | 23 | 30–32 |
| 14 | at least 13 | 23 | 23 | 30 |
| 16 | 10 | 34–44 | 34–44 | 38–54 |
| 16 | 11 | 34–37 | 34–37 | 38–48 |
| 16 | 12 | 34 | 34 | 38–46 |
| 16 | 13 | 32 | 33 | 38–42 |
| 16 | at least 14 | 32 | 32 | 38–42 |

Use the [short open census](campaign56_highroute.md) for the 13-cap gap and the [run and disturbed-mask bound](campaign56_homeward.md) for the return. In both tables an interval containing two even integers denotes exactly those candidate return prices. The earlier rank-increasing prefix exclusion rules out 22 at fourteen sites. On sixteen sites one wasted move beyond the first compulsory blank does suffice at cap fourteen. It fails integrally at thirteen. A [change of the start date](campaign56_rebase.md) tests whether the last price can also be bought from another vertex of a closed route.
