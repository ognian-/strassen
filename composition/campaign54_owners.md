# Campaign LIV · The route to a legal replacement calendar

[Endpoint counts](campaign53_decisions.md#who-can-move-to-the-end-of-a-date) · [Executable checks](../test_composition54_stages.py) · [Simultaneous RDIC patches](campaign54_rdic.md)

Take the two fixed LIII plans with 83 distinct addresses, the original 224 owner sets or the alternate set for owner 73. Keep all 178 originally served owners. At date $j$ the set $R_j$ served for the first time has to satisfy $j+|R_j|\le83$ with zero-based dates. An owner other than the highest index of a new set uses a private action. Every owner has such an address. Each request can serve at most three owners, so only dates 81 and 82 can violate the deadline. We check both, including first encounters of owners added during a move. One edit replaces the request at **one** date by an unused physical identity. The replacement can use an address vacated at an earlier edit. Keep the within-date rule fixed.

**Every legal LIII two-change endpoint is reachable.** If changes are allowed only at the two affected dates, 120,573 legal endpoints on the actual plan and 126,821 on the alternate plan become unreachable. The full problem allows temporary changes elsewhere but makes the mover restore those dates. The table gives counts at the **shortest legal length**, including those restorations.

| Steps | Two new, actual | Alternate | One old moved, actual | Alternate | Swap, actual | Alternate |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 13,882,057 | 13,888,697 | 7,600 | 7,602 | 0 | 0 |
| 3 | 0 | 0 | 195,600 | 195,602 | 63 | 63 |
| 4 | 53,547 | 53,547 | 282,370 | 276,268 | 88 | 86 |
| 5 | 259 | 259 | 6,847 | 6,939 | 472 | 472 |
| 6 | 0 | 0 | 45,151 | 50,996 | 1,333 | 1,305 |
| 7 | 0 | 0 | 39 | 40 | 48 | 47 |
| 8 | 0 | 0 | 1,408 | 1,669 | 1,074 | 1,059 |
| 9 | 0 | 0 | 92 | 140 | 0 | 0 |
| 10 | 0 | 0 | 0 | 0 | 192 | 176 |
| 11 | 0 | 0 | 0 | 0 | 0 | 1 |
| 12 | 0 | 0 | 0 | 0 | 60 | 114 |
| 14 | 0 | 0 | 0 | 0 | 7 | 13 |

[All non-swap counts](../artifacts/campaign54/loan.json) · [All 6,673 physical swaps](../artifacts/campaign54/swaptime.json). The total is 14,478,307 and 14,485,095 respectively. The other lengths have zero count. Every displayed route retains both deadlines throughout. The number of edits and the service bill are separate objectives.

## The advantage at owner 73

On the original schedule exactly 364 two-change endpoints excuse this owner. All use one vacated identity. Exactly 252 need four edits and 112 need six. On the alternate schedule the 110,640 endpoints using two new identities take two edits. With one old identity moved, counts at lengths two through six are $30,750,1140,30,150$. No pure swap works.

**An example with all 83 addresses present throughout.** To exchange the request at date 2 into date 60, first request a private address for 190 at 60. At 2 use the address serving 22 and 162. Now put the original date-2 request at 60, then switch 2 to a private 73 request. The service bills are $96,95,95,95$. The originally shared owner 22 remains covered. The [archive](../artifacts/campaign54/stages.json) includes the integer address identities and transition traces.

For the longer paths, the displaced original at date $i$ has a set of owners with no other supplier on the original schedule. At some stage that address is absent everywhere, since it moves by single substitutions. On the original 364 endpoints the new request carries just 73 and does not cover these owners. The shortest unused cover of those exclusive owners needs either two or three requests. Any such temporary cover must enter and leave. Those $r$ arrivals occur by the time the original address is absent, and the $r$ departures occur later. Thus at least $2r$ edits are necessary. The [construction](fiftyfour/ownerpaths.py) attains four by distributing the cover between $i$ and the receiving date 60 or 65. For six it borrows the other date from this pair and restores it last. All private alternatives for 73 are interchangeable.

On the alternate plan this also explains the 150 paths of length six. For 30 others the cover needs only two, but both must be present before moving the original. The two-date graph disconnects the goal. In four moves with another date, the two affected dates would change just once each. At the forced gap, only the one borrowed address could cover the lost owners. Five suffice. The original, alternate and free-endpoint [witnesses](../artifacts/campaign54/ownerpaths.json) record their actual peak bills.

With freedom to choose **any** endpoint, the original minimum time to excuse 73 is three. A single substitution never works, and all favorable two-change endpoints have distance at least four. Two moves at just one date cannot improve on a single substitution. Use dates 60 and 65 to arrange cover, then put the private 73 request at date 7. The alternate minimum is already one. On the original no path can give 73 the free place immediately after every edit. On the alternate, 103,170 of the two-new endpoints keep it free from the first edit along a two-step route, 450 others do so in three with the two relevant dates, and 7,020 cannot do so within those dates. We make no persistence claim under arbitrary extra borrowing for this last distinction.

## Certificates within two dates

For each $i<j$ freeze the rest. Make a bipartite graph whose edges are pairs of legal installed requests. Neighbors for one step are edges sharing one endpoint. Separate the two original names from the other 392 classes of unused addresses, grouped by the entire owner mask. Count a repeated class of size $m$ with multiplicity $m(m-1)$. Edges incident to a common class lift through a specified physical address at the fixed date. The new date can always choose a distinct representative. Equivalently lift backward from any desired physical endpoint. Thus [breadth first search](fiftyfour/_dates.py) is exact after grouping. Remove all charged-73 edges other than the start to test uninterrupted relief. For a second comparison keep only edges with service bill at most 95.

The graphs have 403,233 and 403,213 edges summed over all date pairs, including baselines and changes of one date. At one change they recover 6,585 and 6,587 legal replacements, with zero and thirty favorable at 73. Even among reachable endpoints with final service bill 95, enforcing that cap throughout disconnects 480,124 and 485,651 more endpoints in this two-date graph.

## Swapping through other dates

[Verifier](fiftyfour/swaptime.py) · [Routes and relaxations](fiftyfour/_swap.py) · [Counting missing requests](fiftyfour/_crossing.py)

Keep first just the owners that would become unserved on removing both old addresses $X,Y$. Retain the two target slots and an unordered collection of other slots carrying a relevant name. Represent each new request by its mask on the retained owners. Give unlimited copies of maximal masks. Other original addresses contribute nothing on these owners. An auxiliary slot without a marked token can be suppressed. One physical edit maps to an insertion, removal, relabelling or equality, with $X,Y$ still unique. This gives a lower bound. On this undirected graph exchanging the target slots reflects the starting vertex to the goal. Search by layers until a layer meets its reflection or an edge crosses between them. The real routes meeting this first bound settle 3,232 and 3,168 cases respectively.

The upper search tries replacements in both orders, with fixed temporary helpers. It also searches the actual target dates together with 60 and 65, and tests inserting and removing a temporary set in different orders by dynamic programming. Every proposed route is replayed with original addresses. A path can keep at least one of the two requests present by first moving the other to a temporary date.

For the remaining lower bounds, consider any purported path shorter than the replay.
1. If every successive pair of calendars keeps at least one common member of $\{X,Y\}$, apply the first lower bound with exactly that restriction on edges.
2. Otherwise there is a calendar missing both, or a step replaces one directly by the other. In the first case let $r$ be the number of addresses present that are absent from the original list. At least $2r$ edits are required. The missing original names are $X,Y$ and $r-2$ helpers. In the second case the two adjacent calendars share $r$ new addresses and miss the same $r-1$ other original names. One contains $X$, the other $Y$. At least $2r+1$ edits are required. In this case only the owners common to both $X,Y$ can be credited to that slot on both sides.
3. For each such cost below the replayed length enumerate possible missing helpers. Ignoring the helper losses at first, find the minimum unused cover of the mandatory owners by branching on an uncovered bit. In every relevant call at most one spare above this minimum is available. All but that possible spare must touch the mandatory list. The exclusive owners of every absent helper must consequently fit in the union of those incident masks and at most one other. For each eligible set of helpers test the full uncovered mask again. This retains a superset of every feasible deletion set.
4. Any other date touched costs at least two more edits. Indeed the absent original names already force the counted differences from the initial and final lists on their own dates. Each additional date has the same original at both ends and must change and return. This also handles a displaced original still present elsewhere. Pad the additional helper set to the largest affordable size and try every such set. Freeze its complement together with all dates outside the candidate change set. Forget deadlines, grant unlimited copies of fresh maximal masks, retain the original identities and quotient the helper positions by permutation. None of these relaxations increases distance. The resulting [finite lower certificates](../artifacts/campaign54/swaptime.json) for all these sets and the separate restricted-edge bound rule out every shorter path.

## Connecting the other endpoints

[Complete calculation](fiftyfour/loan.py) · [Physical and relaxed graphs](fiftyfour/_borrow.py)

A two-date distance at most four is already globally exact. Borrowing one more date costs at least two extra changes. For each disconnected non-swap endpoint first try length four. Only one date can be borrowed and both endpoint requests must change directly. If one direct change were legal on its own and could be followed by the other, the two-date graph would already connect them. Hence a temporary request must be in place before either change and remain through both. The checker enumerates both orders, requiring coverage of all exclusive owners at the borrowed location. It also checks the lost owners of the first date, which must be served by its replacement or by that temporary request. This gives a complete test. For two-new endpoints all remaining distances are five by physical witnesses.

For a proposed physical distance $d>5$ with one old request moved, a shorter path can borrow at most $r=\lfloor(d-3)/2\rfloor$ dates. Give it $r$ free positions with dummy initial and final names. Keep the two endpoint dates and the owners they must supply when every other original remains available. Retain the identity of each endpoint name. Allow unlimited reuse of other maximal new masks on these owners. A real path projects to a path of at most the same length, mapping original borrowed names to the distinct dummies. A repeated projected state can be dropped.

Where this bound leaves a gap, let $X$ be the moving name. Its old date receives a new name $Z$. Consider the exclusive owners of $X$ outside the mask of $Z$. They need **exactly $r$** distinct fresh requests in the remaining instances, verified by enumeration of the incident masks. $X$ is absent at least once. If $d=6$, try every single helper. For $d=7,9$ the only shorter distance still possible is $2r+2$. With all $r$ helpers touched there is room for exactly two changes per helper and one per target date. The new $Z$ is installed before $X$ reappears. In that gap every helper has to supply one of the $r$ incident requests. Before installing $Z$ they are already in place, so their own exclusive owners must fit in the union of incident masks. This gives a short list of eligible dates.

For fewer helpers, pad to $r-1$. Even if $X$ is absent while both target dates hold temporary requests, the two dates and these helpers have only $r+1$ positions. At most one other request in them can serve any owners missed by the incident union. This rules out 32,700 and 45,660 candidate helper sets in the two runs. For every set still needed use the actual original names and their full owner requirements, retaining the relaxed new masks and dropping deadlines for the lower bound. If a shorter path remains possible we find a matching physical witness at the lower bound. This final search reduces the length on 44 and 34 compressed endpoint classes. Each new schedule is verified from its 83 original names. The checker handles 11,762 and 12,543 disconnected non-swap classes in total, before applying multiplicities.

The results establish minimum edit length. The archive's peak service bills describe particular routes. Optimizing the peak over all shortest paths with borrowing remains open.
