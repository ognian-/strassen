# Campaign LV · The peak price along a shortest substitution path

[Endpoint and distance certificates](campaign54_owners.md) · [Short routes and first improvement](../artifacts/campaign55/peakdates.json) · [Complete peak bills](../artifacts/campaign55/longdates.json) · [Cross-checks](../test_composition55_peakdates.py)

Keep both 83-date plans, the original and alternate owner 73, and all 178 initially served owners. At date j count the set of owners newly served. If nonempty, its largest index receives the public action and every other member uses a private action. Therefore the service bill equals the number of served owners minus the number of nonempty dates. It starts at the lower bound 95. Require the number of new owners at date j to be at most 83−j, including new owners outside the original 178. At most three owners share any address, so dates 81 and 82 need the explicit deadline checks. Every substitution uses an unoccupied physical address. All helpers must be restored by the end.

**The first advantage already occurs at two edits.** Sort first by shortest distance, then by the changed dates and the final address numbers. A one-edit target has its own price as a floor. On both plans the first two-edit exception uses dates 7 and 60. The original owner sets there are {53,153,195} and {62,185}. Their final sets are {195} and {153}. Starting with 7 loses a required owner. Starting with 60 costs 96 since 153 already appeared on date 7. Instead use the address for {79,153} at 60, change 7, and install the final request at 60. All three bills are 95. The price advantage is exact. The archive gives the actual integer addresses for both paths.

On pure transpositions the first advantage occurs at distance three. On each plan swapping dates 19 and 65 needs peak 96 at three edits and peak 95 at four. The same holds for dates 20 and 60. There are no other cases at that length. For the first pair one four-edit solution first installs 18141941858304 at 65 and 40140766445568 at 19. Then move the original 19 to 65 and the original 65 to 19. Every intermediate bill equals 95.

| Shortest distance and type | One extra edit helps, original | Alternate |
|---|---:|---:|
| Two, both new | 45,649 | 46,429 |
| Two, one moved | 52 | 52 |
| Three, one moved | 17,263 | 17,211 |
| Three, pure swap | 2 | 2 |

This last test is exhaustive through distance three. The two objectives genuinely disagree even though the same named outputs are served at the end.

## Peak prices over all shortest paths

**Exactly 655,429 original and 665,100 alternate endpoints force a higher intermediate price than the price of their own final plan on every shortest path.** The largest forced surcharge is three.

| Minimum peak | Original endpoints | Alternate endpoints |
|---|---:|---:|
| 95 | 682,459 | 707,466 |
| 96 | 6,649,887 | 6,702,636 |
| 97 | 7,124,333 | 7,053,501 |
| 98 | 21,613 | 21,481 |
| 99 | 15 | 11 |
| Total | 14,478,307 | 14,485,095 |

On the original schedule seven one-moved endpoints finish at 96 and force peak 99 at length eight. Nevertheless six of the seven longest swaps, each requiring fourteen substitutions, have peak only 96. A count of required moves gives little information about the most expensive intermediate calendar. On the alternate schedule three one-moved endpoints force the same 96 to 99 jump. Summed over types the surcharge of three occurs 42 and 24 times respectively, counting physical multiplicities.

For lengths five and higher the search covers 11,037 and 11,819 compressed cases. It improves on the previously exhibited shortest route for 34,880 and 37,948 physical endpoints respectively. Totals include all initially disconnected endpoints. Physical witness verification and the proof of shortest distance are distinct from optimization of the peak.

For owner 73 the original 364 endpoints giving that owner a public action all finish at 95. The 252 requiring four edits split into 56 with peak 95 and 196 with peak 96. Of the 112 requiring six edits, 84 attain 96 and 28 require 97. On the alternate plan there are 112,740 such endpoints. Among the 150 at distance six the split between peaks 96 and 97 is 90 and 60. Eligibility here concerns the final calendar. In every saved trace read 73's first service date and public status after every substitution. No constraint requires public service at all intermediate calendars.

## Why this includes all temporary addresses

[Two-date search](fiftyfive/peakdates.py) · [Physical lift](fiftyfive/longdates.py) · [Search implementation](fiftyfive/longdates.cpp)

Use the exact minimum lengths from LIV, including its initial failures of 120,573 and 126,821 two-date endpoints. For fixed dates i and j, keep the full identity of each original request. Partition the unused addresses by exact owner mask, with multiplicity. An edge in the bipartite graph is the ordered pair of requests and a step changes one side. Equal masks can be relabeled freely between different physical unused names. Conditional on the final labels, lift a path backwards using any available member of each bucket. A change invisible in this quotient can always be deleted. At each price limit discard edges over budget and use ordinary breadth first search.

Through three substitutions no outside date can be changed and restored along with both target changes. At four, just one outside date is possible. Its temporary request must precede both direct changes and remain until both are made. Otherwise a direct two-edit ordering is already legal. Enumerate both orders, all masks covering the lost exclusive owners and all outside dates whose own exclusive demand they can maintain. Replay on full calendars, removing unavailable target names from the pool. This covers the comparison with one extra edit through distance three as well. A pure swap already needs at least three edits of the two dates, so no borrowing is possible through four.

For a longer itinerary give distinct identities to **all** originals and each requested new final name. Split those final names out of their mask buckets. Continue to retain the remaining counts. A path in this quotient lifts forward, choosing any free nondesignated identity in the requested bucket. A step within one such bucket has no effect on future possibilities and cannot occur on a shortest path. Conversely dropping physical identities inside only these buckets preserves every legal state and price.

A useful necessary test follows from forgetting helper labels.

1. Delete the two endpoint dates in the original calendar and mark the owners now missing. Take only the projections onto these at most six owners. Keep the two endpoint slots ordered and retain the multiset of nonzero labels in all helper slots. The two endpoint originals and the new final names have distinct labels, even if they project to zero. Other helper originals project to zero. Give unlimited copies of every other projected request. Everyone marked must stay covered. A 14-edit route changes at most six outside dates, since each costs at least two edits besides the two endpoint changes.
2. Memoize whether this smaller configuration can reach the projected goal with the remaining budget. A replacement changes one endpoint or one entry of the helper multiset, possibly from or to zero. Allow invisible steps. The number of wrong endpoint labels plus occupied helper entries is a lower bound. Every physical completion projects to a walk in this finite graph. Thus rejecting an edge with no projected completion is safe.
3. For each permitted projected step try every actual date with the requested source and every matching available address. A request at that date must replace each required owner whose **only current** supplier is being lost. Intersect the candidate list with the shortest of these owner lists. For all 224 owners maintain the set of dates serving them. The least such date determines the exact bill, including changes to later first services. Recheck both deadlines. Among histories with identical physical assignment, remaining length and branch obligations keep the least peak so far. The previously certified shortest witness supplies an initial upper bound. Stop a branch when it cannot improve that bound. Arrival at the price of the final calendar is conclusive.

### A stronger filter for the hardest swaps

LIV already supplies [deletion certificates](fiftyfour/swaptime.py) on swaps with projected distance strictly below the physical distance d. A gap is a calendar missing both moving names. A handover directly replaces one moving name by the other. With r initially unused requests present, a gap requires at least 2r edits, since each must arrive and leave. At a handover the step itself raises the lower bound to 2r+1.

For the main branch keep a separate projected label for an initially unused request even when its marked projection vanishes. Thus r is known exactly. Exclude every gap or handover of charge below d. Entirely indirect histories still qualify. For each cheaper charge LIV listed every possible set H of missing helper originals in the deletion test, allowing supersets of the possibilities. Each listed set gets another search. Every date in H must be touched. Any further helper outside H costs two extra substitutions above the crossing charge. Indeed each absent original forces its own position to differ from both ends, and at a handover the shared endpoint transition accounts for the extra odd step. If an additional position also differs at the crossing its original survives elsewhere and its own two differences are extra. If it already agrees there, its excursion still costs at least two. Thus at most the integer part of (d−charge)/2 additional outside dates may be changed simultaneously. The search applies this necessary bound and tracks the unseen mandatory dates exactly. It allows unrelated crossings in this secondary search, which can only contribute legal paths. Either a real route passes the main filter or one of its cheaper crossings supplies a tested set H.

The long search also runs on one physical short case in every short price category with a loose bound of 224. It reproduces all 82 independent short prices across the two plans. The Python checks reconstruct first service sets directly from the physical schedules. For the long archive read the letters of `codes` as A for 95, B for 96 and so on. The order is LIV swap records above length four followed by the `long` records in the short archive. The latter encode nonnegative owner classes by zero-based rank of their mask and use −1 and −2 for the original requests at the two affected dates. Multiply by each recorded physical count. The summaries give length, final charge and optimal peak for every type.

The repeated connection with [priced tree recovery](campaign55_cachegroups.md) and [program choice](campaign55_tiechoice.md) is operational. A small projected state gives a strong necessary test, but relaxing the physical names can certify a cheaper path that cannot be lifted. A successful lift must also preserve the first times at which service is received. In reverse a single extra date can change what must be paid even on a fixed endpoint. Next minimize the full distance versus peak frontier, including all longer endpoints, and require continuous public service of an owner from its first eligible calendar. Compare the resulting forced branches with [counting optimal replacement dates](campaign55_cachegroups.md#choosing-a-checkpoint-by-counting-all-minimizing-continuations).
