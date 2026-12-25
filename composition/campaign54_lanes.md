# Campaign LIV · When do reservations have to move?

[Scope](campaign54_plan.md) · [LIII installation](campaign53_decisions.md#relay-reservations-through-time) · [Named cuts](campaign54_hall.md) · [Tests](../test_composition54_lanes.py)

Use one square reservation per job, with a choice held on its positive half-open time interval. Write $a,b$ for dedicated lanes on the two flips, $c$ for flexible lanes **including** the reusable wait, and $L=a+b+c$. An installation buys $f=c-1$ physical flexible lanes. A move changes the actual lane of a surviving reservation. Service is deterministic, all dates and jobs are public, and the outage is disclosed when it occurs.

## From dates to cuts in time

Let $X_i,Y_i$ be the two loads in each elementary time interval, splitting time at all endpoints. Instantaneous feasibility is
$$
X_i\le a+c,\quad Y_i\le b+c,\quad X_i+Y_i\le L.
$$
This suffices when reassignment at every date is free. Before moving, test the actual residual names after keeping the proposed fixed jobs on distinct available lanes. The A names, B names and whole remaining set are enough. Every mixed subset can access the union of both pools. This is the two-neighborhood specialization of [the interval list](campaign54_hall.md).

Here is a necessary and sufficient refinement for a **fixed** mix and arbitrary staggering. Split each date's flexible allowance by integers
$$
(X_i-a)_+\le z_i\le c-(Y_i-b)_+.
$$
On one side, with private capacity $k$ and flexible allowance $v_i$, put $d_i=(X_i-v_i)_+$, using $Y$ instead for the other side. Put the time boundaries on a line. Each forward edge $i\to i+1$ has flow bounds $[d_i,k]$. Each job $[l,r)$ contributes a backward edge $r\to l$ of capacity one. For each subset $U$ of boundaries require
$$
\sum_{i\notin U,\ i+1\in U}d_i
\le
k\#\{i\in U:i+1\notin U,\ i\text{ a forward edge index}\}
+\#\{[l,r): r\in U,\ l\notin U\}.
$$
The trace is feasible precisely if a common split passes all these cuts on both sides with $(k,v)=(a,z),(b,c-z)$.

Indeed an integral circulation selects the private jobs on its backward edges. Conservation across each time cut makes the forward flow the private load. The displayed inequalities are sufficient by subtracting lower bounds and routing the resulting supplies to deficits along remaining capacities. A failed augmenting search exposes a set with insufficient outgoing capacity, and integral increments suffice. The selected private jobs and the combined flexible jobs can each be assigned to actual lanes in release order, taking any free lane. Conversely any whole assignment gives the split and both circulations. This test can use exponentially many split choices. The two sides are individually integral. We do not assume integrality after coupling them.

**One-sided characterization.** Fix the A intervals satisfying $X_i\le a+c$. Every B trace confined to elementary dates and passing the instantaneous tests works with this A family if and only if the A cuts hold for $d_i=\min(a,X_i)$. For necessity fill each elementary date with $b+c-(X_i-a)_+$ short B jobs. This leaves precisely the unavoidable A spill. Conversely attaining all those private maxima leaves the largest possible shared capacity for B, but B can itself have a whole-interval obstruction. Consequently the universal statement with arbitrary B holds for **date-local B**, or for B families also attaining their private maxima. For an unrestricted given B one still has to test its cuts at that largest allowance.

If intervals of each type are laminar, even with arbitrary overlap across types, assign the first private levels of each containment forest to the private pool, ordering duplicates in a chain. This realizes the simultaneous maxima. On [the six-job failure](../artifacts/campaign54/pressure.json), the A loads are $(1,1,2,1,1)$ and the B loads $(2,0,0,0,2)$. With $(a,b,c)=(1,1,1)$ the A private lower bounds at dates zero and four must sum to at least two. The boundary set encoded by 38, namely $\{1,2,5\}$, gives upper bound one. The census includes both a failed date and a failed whole assignment as distinct outcomes. On 61,345 comparisons surviving the total load screen, the split-and-cut rule agrees with a separate calendar search. It includes a case where neither side attains its private maximum everywhere and the second split works.

## Exactly when can a mix fail for the first time?

For all-shared or all-dedicated lanes the instantaneous tests suffice universally by greedy interval coloring. For **every** other mix the first possible failure takes $L+2$ jobs. Up to exchanging A and B, these are exactly the following failures among traces passing all dates.

* There are $a+c+1$ A jobs with just one disjoint pair $u,v$. The $b+1$ B jobs form a clique of overlapping intervals.
* Only $u,v$ have disjoint B neighbors. Each has at least one, and their sets of disjoint B neighbors do not intersect.

For the proof write $\alpha,\beta$ for the excess of each type's job count over its own peak. Whenever the sum of peaks is at most $L$, color each separately on disjoint pools. At $L+1$ jobs the remaining possibility is two cliques. Some cross pair must be disjoint, and the two type counts exceed their private capacities. Reusing one flexible lane for this pair suffices. At $L+2$, if neither count exceeds its type's total supported lanes, take an untyped interval coloring on $L$ lanes. Assign each color chain to an actual lane by the three named tests. Each type meets no more chains than its count.

Otherwise suppose A exceeds $a+c$. Unless the separate peaks already fit, $\alpha=1,\beta=0$ and the counts are as claimed. Every solution needs a disjoint A pair and a cross reuse. These can be on different lanes if the pairs have no common job, or on one flexible lane if a B job misses both A members. In each case form those chains, leave the rest as singletons and apply the three tests. An obstruction therefore forces every disjoint A pair to meet every disjoint cross pair but forbids such a triple. If two disjointness edges within A existed, they would share a vertex by $\alpha=1$. Every cross edge would use that vertex. All internal A edges also use it, since a triangle would allow two savings. There must be a cross edge since the peak is at most $L$. Removing the common vertex now leaves a clique of size $L+1$. The same clique argument forces both ends of a unique A pair to have cross edges. This proves necessity and sufficiency.

Choose the orientation with $b>0$. Equal duration three already attains the bound. Give A the intervals $[0,3),[4,7)$, B the intervals $[1,4),[3,6)$, and add $a+c-1$ A and $b-1$ B copies of $[2,5)$. For the old three-lane mix this is `ABABA`. [Enumeration](../artifacts/campaign54/stagger.json) checks every order presentation through six jobs at the first possible length. In start order record the first later index no longer overlapping each job, or the end. Each list has a realization, and the first letter can be fixed by swapping types. On five jobs with $(1,1,1)$ there are 1,228 passing presentations, six of which fail globally.

**No finite maximum size of a minimal failure.** Orient with $a>0$. Keep $a-1$ A and $b+c-1$ B jobs alive throughout. Add an overlap path of odd length at least three, with the two ends B and all internal jobs A, using $[i,i+2)$ in sequence. Both ends force all permanent A jobs onto private lanes and the permanent B jobs occupy all but one shared-or-B lane. For the path there remain one private A and one flexible lane, with both ends forced onto the latter. An odd path cannot be so colored. Deleting any path job breaks the conflict. Removing a permanent A frees enough private capacity for all internal jobs. Removing a permanent B allows both ends and a second lane for the internal jobs when required, by leaving a B and a flexible lane if $b>0$, or two flexible lanes otherwise. This gives arbitrarily large deletion-minimal failures even for a fixed mix. The replay removes every job through 63-job examples.

## A site disappears during service

From now on $c=f+1$. At the common endpoint 16,319, channel $j$ and flip $t=4,7$ with $j\ne t$ use the two positions given by toggling $j$, then $t$ as well. The two special choices share the double flip and act as one lane. Ordinary flexible lanes share the single flip across arms. Each physical lane can therefore be completely removed by a single site loss. Losing one arm only is weakly easier. The wait is protected. With $r=a+b+f$ physical lanes, positions cost $2r+f$. Channels cost $r$ except when the special lane is flexible, in which case add one. Put a dedicated lane there if required and possible.

Keep a whole prearranged schedule until one permanent loss, chosen adversarially just after a release. This includes all harder cases for a failure in a gap. Apply the earlier repair restricted to the remaining jobs, omitting any moves before the actual failure and first changing every survivor to its current repaired lane. A failure before service allows a fresh assignment. Charge one per changed surviving job at every adjustment. New jobs enter free. Jobs may change simultaneously. We compare one immediate reset with further paid adjustments at later releases. Releases suffice since within a gap one can postpone moves until the next arrivals and omit expired jobs.

**A single reset.** With at least one physical lane, feasibility requires a schedule for the whole trace after loss of each represented physical class, by considering failure at the first release. This is sufficient with at most **one move**. With a physical flexible lane, schedule as if it were already gone and leave it unused. It can replace any failed lane and carry all its later reservations. Without a physical flexible lane, if both private classes occur, the two loss tests force each private count to cover its own peak. Leave the wait unused and apply the same proof. With one private class leave a spare lane in that class. Peak above one forces some physical booking and the adversary can hit it. Peak one needs only the wait.

**Further paid moves.** Require a whole nominal schedule and the three instantaneous tests after every class loss. This is necessary and sufficient without a bound on the number of moves. At the single loss date, ignoring future work, at most two moves suffice. Only one job can be displaced. If it has no compatible vacancy, every vacancy belongs to the opposite private pool. The instantaneous tests force a shared occupant of that opposite type to be movable there. Assign that one first. A shared-lane loss with a displaced A and another B on the wait, a vacant B lane and no A vacancy attains two.

For the total bill, each active set has a private-use mask $K$. With unchanged stock, the minimum movement between two prescribed class masks on survivors equals their Hamming distance. Keep every still-compatible physical assignment and fill remaining vacancies by class. After a lane loss add the lost resident to the set of changed bits even when retaining its class. Let $V_t(Z)$ be the minimum further bill starting from a feasible repaired mask $Z$ after the loss and compute
$$
M_t(K)=\min_Z(V_t(Z)+|Z\mathbin{\triangle} K|).
$$
A lost unoccupied lane costs $M_t(K)$. For lost occupant $i$ the bill is $1+\min(M_t(K),M_t(K\triangle\{i\}))$. Both expressions use the reduced stock. [The price solver](fiftyfour/laneprices.cpp) obtains all $M$ by relaxing each cube coordinate in turn. Work backwards over releases, deleting expired bits and trying each new job's bit for free. Use the unrelaxed future for the one-reset case. Before loss, minimize the largest of the past and present adversarial bills while carrying the current mask and the wait occupant. Nominal transitions preserve every continuing class and wait assignment. By lane symmetry this retains all possible costs and yields a physical prearrangement.

**The price can grow without bound.** For `ABABA` at duration three install one private lane of each type, one physical flexible lane and the wait. [Literal permutations](../artifacts/campaign54/lanenames.json) force two moves in the first block even restricting the adversary to loss of A or the physical flexible lane. After either such loss, each further independent block needs and attains one additional move. After a B loss an untouched block needs none. Thus $s$ disjoint repeats with a single loss have exact worst bill $s+1$, although the peak is three throughout service. The same panel checks 752 six-letter cases by actual lane permutations, the two homogeneous bursts and the old periodic formula $2(h-1)+\max(0,m_h-1)$ for $h-1$ physical lanes and $m_h$ mixed residue classes. The duration-14 formula is a hypothetical lane count beyond the old known-ban limit.

### Prices on the 32 releases

[The frontier](../artifacts/campaign54/laneprices.json) uses the actual word $(BBBB\,AAAA)^4$. For peak $h>1$ one must buy at least $h$ physical lanes to survive loss at the peak. With all $h$ flexible, one move suffices, so more than $3h$ positions cannot improve the frontier. The two individual load tests after loss prune further. This leaves 580 mixes across the durations, including the free duration-one case. Of these 343 work with one reset and another 181 work with further moves. The other 56 have no whole nominal schedule. Fourteen is impossible after a loss. The earlier purchase before an ordinary ban could protect the special lane. Here its shared site is exposed too.

| Duration | Fewest positions with one reset | Fewest positions allowing more moves | Channels and worst moves at that choice |
| ---: | ---: | ---: | --- |
| 5 | 15 | 13 | 5 and 7 |
| 6 | 16 | 14 | 6 and 14 |
| 7 | 16 | 15 | 7 and 7 |
| 8 | 16 | 16 | 8 and 1 |
| 9 | 20 | 19 | 9 and 5 |
| 10 | 24 | 23 | 11 and 5 |
| 11 | 29 | 26 | 12 and 11 |
| 12 | 35 | 31 | 13 and 11 |
| 13 | 37 | 31 | 13 and 11 |

[Independent replay](../artifacts/campaign54/repairs.json) takes each of the 141 displayed purchases and schedules, including ties and both rules. It computes the suffix prices by all pairs on surviving jobs, probes the named sets, and carries out the moves on literal channels and bit positions. The price distribution uses 108,736 site and date cases. A flexible lane downgraded to private can keep a compatible occupant even though its class bit changes. Pretend that bit already changed when charging the initial distance. Otherwise the resident must move. In 35,077 of 45,952 downgrades the best suffix is cheaper than complete loss, by up to eleven. For $(a,b,f)=(2,2,2)$ at duration six, losing site 16,287 after the sixth release costs fourteen moves. Two are immediate. The archive retains a worst path for each schedule.

[Movement fee $x$ and channel fee $y$](../artifacts/campaign54/lanefees.json) give total $p+mx+cy$ on a triple of positions, **channels** and moves $(p,c,m)$ in this last price table. The closed regions are given by their vertices and recession rays with coordinate sum one. At duration six and $y=0$, the successive winners are $(14,6,14)$, $(15,7,7)$ and $(16,8,1)$, crossing at $1/7$ and $1/6$. The point $(16,7,4)$ is optimal only at $(1/3,1)$. Among 76 duration-specific nondominated triples only $(15,6,11)$ never wins. Its neighbors $(14,6,14)$ and $(16,6,7)$ have the same channels and average to fewer moves for the same positions. At zero movement price the first neighbor is strictly cheaper.
