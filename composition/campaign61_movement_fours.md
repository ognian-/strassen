# What can two oriented starts rule out at 572?

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Search](sixtyone/movement_fours.cpp) · [Physical checks](sixtyone/movement_fours.py) · [Inventory](../artifacts/campaign61/movement_fours.json) · [Tests](../test_composition61_movement_fours.py)

The [earlier four-letter calculation](campaign60_movement_forest.md#what-the-long-path-remembers) asked which short paths had reserved which distances. This question asks if the locally distinguished possibilities can be realized. Keep the 572 sites, the eleven paths, the single ordered measurement panel and saving 33. At the $3,4,18$ shape, 36,033 short path pairs occur on palettes zero through five, including the 129 previously rejected by partial searches. Each pair fixes the full unpaid distance problem for the long path.

## From oriented starts to complete paths

For each remaining endpoint $e$, try every start $e,x,y,z$ with three different residual internal gaps. Its three adjacent sums must be distinct unpaid members of the prescribed set $D$ of 22 adjacent payments. Its two longer triples and total span must be fresh. Enumerate starts from each end, then ask for some pair disjoint in internal gaps, payments and long distances. The 18 gaps allow no overlap. This is a necessary condition, since every actual long path can be read from either end. Testing both directions does not commit the eventual search to either orientation.

| Palette | Pairs | Starts at smaller end | Starts at larger end | Search nodes | Largest root |
|---:|---:|---:|---:|---:|---:|
| 0 | 5,844 | 1,013,576 | 1,416,287 | 22,698,702 | 23,656 |
| 1 | 5,675 | 1,018,521 | 1,411,235 | 20,744,584 | 25,947 |
| 2 | 6,148 | 1,058,280 | 1,507,642 | 19,573,398 | 20,188 |
| 3 | 6,646 | 1,128,181 | 1,645,982 | 19,503,518 | 18,058 |
| 4 | 7,169 | 1,222,887 | 1,814,766 | 19,796,044 | 16,946 |
| 5 | 4,551 | 712,820 | 1,089,036 | 15,962,048 | 24,358 |

During the actual search retain the [disjoint path representation](campaign60_movement_forest.md). Any completion contains a required edge at every degree-one end and realizes every unpaid adjacent sum. For each vertex list its possible partners, forbidding closure of an existing component or premature connection of the two ends that must ultimately terminate the entire path. An endpoint with one existing edge also knows its second predecessor whenever present. Exclude an extension that would collide either after that one edge or after both. Length four is safe in a 128-bit reservation word because the largest four distinct gaps sum to 126.

Two more tests use the same local information.

* At an isolated internal gap with a short list, a partner must have another distinct partner on this list with whom it creates a fresh triple around that gap. Require two surviving possibilities. If there are exactly two the smaller edge is compulsory.
* For every unpaid sum with few representations require the partners to remain possible in **both** directed lists. Apply that test on every actual merge regardless of representation count.

Then join two components and test **all** new cross distances, including those above 127. The joining edge itself spends the designated payment. Every other cross distance must be new among all reservations, prior paid distances and other new distances. The full Boolean table covers the whole span 561. Continue from a forced or smallest remaining choice, restoring each distance on return. A cycle cannot survive and all final degrees are prescribed, so the final word is forced up to reversal. Each actual completion has a surviving branch at every step. A root counts as complete only if the traversal ended within its call allowance.

## Turning distance into a measurement

Each successful distance word enters a second check. Rebuild all positive distances from the partial sums of the three paths and require no repetition. Count 286 once wherever it occurs, and count each end incident to a run of 285. More than one such compulsory contact excludes physical service. Otherwise keep one orientation of the longest path by reflection, try both orders and each orientation of the other two, and split all eight singleton paths over three seams. Test the resulting full common placement on every pair. The [placement theorem](campaign60_movement_lift.md) guarantees a successful order under this contact bound.

Every one of the **36,033** short pairs survives both four-letter windows jointly. None survives the whole path. This includes **35,904 new exclusions**. The search finishes all 118,278,294 nodes, with the largest root requiring 25,947 calls. The four-letter test removes some proposed neighbor on 45,629,559 occasions further down these trees. The small-list triple guard rejects 4,544,547 nodes. These count local events within the search, not extra distinct roots. No root calls the physical lift on a surviving core.

Together with [the LX searches on 6 and 7](campaign60_movement_forest.md#completing-the-distance-search) and the earlier exclusion on 8, this rules out **all 48,699** short pairs on the $3,4,18$ shape at saving 33. The [three-three control](campaign59_jacobiforest.md) had already excluded its 115 pairs. This leaves the other shapes, including the 199,825 unrejected two-four cases from LX. The local language can identify different reservations on these cases even when the ultimate completion price is unknown. The [common payment test](campaign61_movement_transfer.md) prices this distinction separately.

As positive and negative controls retain the eight literal paths of four through ten gaps. Compare every recovered short order to direct permutation, then reserve either the span or the first triple and require failure. The [same marked controls](campaign59_jacobiforest.md) include a two-antipode failure and literal successful split orders at 540 and 572. The first marked saving-32 placement at 572 records 162,403 position hits and 903 remaining replies, totaling exactly 163,306 pairs. Neither a change of orientation nor a shift of the cycle permits choosing a new arrangement separately for each pair.

A return to [the third omissions](campaign61_movement_moments.md) is to forget the actual legal starts and give only the number of partners of each prefix. That line worked because every contraction admitted at most two nonsingleton classes. The test here is whether the least and greatest positive continuation counts and their sum can still distinguish all the previously doubled reservations.
