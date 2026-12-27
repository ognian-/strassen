# Campaign LV · The first failure of four exchanges

[Prior layer census](campaign54_rival.md) · [Frozen tests](fiftyfive/incoming_protocol.md) · [Driver](fiftyfive/debt.py) · [Distances and schedules](../artifacts/campaign55/debt.json) · [Independent checks](../test_composition55_debt.py)

**Sixteen starts are necessary and sufficient for a finite distance above four swaps**, both when a legal initial filling exists and when a blocked filling has to be fixed on the first move. For the latter task the position of the first legal step matters. The distance between the endpoint permutations alone is four. With an earlier quota required on every intermediate layer, twelve starts already suffice if a legal filling exists.

## The path test

Use the [LIV contract](campaign54_rival.md#three-exchanges-can-already-fail-on-twelve-starts). Each side has $n$ distinct physical starts, of which $e$ arrive early. Each of the $d$ layers requires $e/d$ pairs at first, then $n/d$ at completion, positive integers with $e<n$. An edge has layer $i$ if the two names agree on exactly $i$ low ternary digits, $0\le i<d$. Agreement through $d$ blocks the edge.

Start from *any* early optimum extended by a permutation of the remaining destinations. Strict initiation requires every edge to work already. Provisional initiation allows an invalid first filling. Every transposition must finish on a legal assignment, including the first one. A separate floor test also keeps at least $e/d$ edges in every layer after each transposition.

Take $n=8,e=d=4$. The table lists residue vectors. At position $i$ starting at one, add $81i$ on the left and $81(8+i)$ on the right. All sixteen names are positive and distinct. The additions leave the full layer matrix unchanged.

| Case | Left | Right | Legal sources of 48 | Targets | Strict | Provisional |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| A | 26,51,23,64,45,72,0,0 | 36,66,14,37,24,45,0,0 | 8 | 4 | 5 | 4 |
| B | 73,63,72,78,45,5,0,0 | 78,45,63,24,18,0,64,0 | 8 | 8 | 6 | 5 |
| C | 73,63,72,78,45,4,0,0 | 78,45,63,24,18,0,0,0 | 0 | 48 | unavailable | 5 |

All five finite distances are unchanged by the extra floors on **these** examples. The cases came from exploratory trials with repeated late residues, followed by local changes. No frequency inference uses those trials.

**Certification.** Enumerate the $8!$ permutations and the 28 possible swaps at each. A frontier contains every vertex at its minimum distance from the source set. Forward addition from one frontier to the next counts every shortest route with its initial permutation. At the first target depth the strict/provisional counts are 3,920/192, 76,680/5,628 and unavailable/11,580. Each row of the archive's frontier gives vertex count, route count and the two counts restricted to targets. The [separate reverse search](fiftyfour/fillings.py) starts at every target, admits terminal exploration of an invalid predecessor without expanding it, and returns labelled routes with and without floors.

Ignore legality during the path and use the minimum transposition metric between source and target permutations. A permutation cycle of length $k$ takes $k-1$ swaps since a swap changes the cycle count by one and each correction can split off one fixed point. The strict/provisional results become 5/4, 6/4 and unavailable/4. The extra step in the last two provisional cases is entirely due to intermediate legality. Allow just one blocked edge temporarily after each swap, still demanding an exact legal final assignment. All five unrestricted distances are then attained. In particular no amount of such borrowing reduces B's strict six. The obstruction there is already in the endpoint permutations.

**Minimality.** When $d>1$ and $n<8$, divisibility leaves only $(n,e,d)=(4,2,2),(6,2,2),(6,4,2),(6,3,3)$. The [complete canonical-tree census](../artifacts/campaign54/fillings.json) of all four cases bounds the maxima of finite strict/provisional distances without floors by 3/2, 4/3, 3/2 and 4/4. Restricting to instances with no legal late filling, the finite provisional maxima are 2, 3, 2 and 4 even with floors. With a legal filling and floors, the six-pair three-layer case reaches 6/6. These deductions reuse the prior exhaustive bins, including impossible cases separately. For $d=1$ any fully legal permutation is already optimal. A finite provisional path therefore reaches its goal on the first legal step. The [earlier all-cross-edge example](campaign54_rival.md) on sixteen starts remains at four. Invalid intermediate images and infeasible targets are distinct issues.

## Borrowing a place on the four release dates

Use the same [six directed charts](../artifacts/campaign53/releases.json) and date-wise commitments as LIV. We generated the ordinary visits afresh, including both target roles and all four populations, and ran all four orders in every chart. Each new date first proposes a role order, sorting actual visits from earliest or latest. On shortage the cell discards its provisional new assignments and minimizes the number of earlier endpoint places changed. The earlier index in each such place may be needed for new service. Its replacement must already have been eligible **at the original date**. Slot identity, the original cell, the role, the layer and distinct use of each start are retained.

Let $m_j$ be the certified minimum earlier replacements at date $j$ given the preceding commitments. The sum of the two deficits after using every eligible free index in each role is a lower bound. The [augmentation and reduced-price check](fiftyfour/visits.py) attains it in every case here. Price peak **installation work per release**. In the borrowing variant one earlier place may remain open across a boundary. Its replacement is reserved now and written before any new work on the next release. A reserved index cannot serve another slot. This relaxation changes the physical due date of one write and leaves the assignment and eligibility deadlines intact.

For $b_j$ deferred writes, $b_0=b_4=0$ and $0\le b_j\le\min(1,m_j)$. Release $j$ pays
$$
                  m_j-b_j+b_{j-1}.
$$
Every such schedule is feasible by reserving a selected changed endpoint. The next release begins with repayment and the entire prescribed assignment restored. Conversely one deferred place saves at most one write now. Enumerating all eight boundary vectors is exact. The computation chooses minimum peak then least total deferrals.

| Plus depth 12 | Initially unfilled | Earlier replacements | Peak | Peak with one place |
| --- | ---: | --- | ---: | ---: |
| 1 first, earliest | 8,907 | 0,3,4,0 | 4 | 3 |
| 1 first, latest | 11,397 | 0,3,4,0 | 4 | 3 |
| 5 first, earliest | 32,081 | 0,0,0,0 | 0 | 0 |
| 5 first, latest | 4 | 0,0,4,0 | 4 | 3 |

In each positive case the unique optimal borrowing pattern defers one write from release three to four in cell 53. Three writes are forced even granting the deferral. In the first two orders cell 23 also costs three on release two. All five other charts have zero old changes. The largest initial shortage still predicts the wrong peak. With advance knowledge and permission to replace the earlier commitments, the original four-date charts already allow zero changes. With every old place due by the end of each update the unrelaxed peak applies, even if a temporary vacancy is allowed inside the update.

## A corrupted reply still matters

The driver reruns all 49 qualifying trit observers from [the fault experiment](campaign54_rival.md#one-corrupted-answer) with one changed answer at one lifted event, preserving multiplicity. On the two lifts at least 110 and 326 trit positions respectively remain vulnerable, rising to 248 and 716 when clock comparisons can also be hit. For trit faults the minimum uniform fixed triplication prices on vulnerable positions remain 4,902 and 13,434 total answers. Reserving one extra read for a disagreement on a protected pair reduces the two prices to 4,792 and 13,108. This assumes independent readback and a public position mask. The extra read cannot simultaneously repay a missing physical assignment.

## Return tests

The cases separate the two questions in the [campaign's order experiment](campaign55_plan.md). B under strict initiation needs six moves even in the complete permutation graph. Under provisional initiation the same endpoints can be brought four moves apart, yet the legal graph forces five. Test other proposed peak barriers first against the unrestricted endpoint distance, then replay each proposed path with a single borrowed resource. Conversely use the compiler's distinction between reservation and installation to measure actual due-date writes on the four-date charts. If a promise is charged at reservation time the apparent one-unit reduction disappears. A next question is the growth of the largest finite difference between legal distance and the cycle lower bound as the number of layers grows.
