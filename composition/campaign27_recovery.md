# Campaign XXVII · What does one more reading buy?

[Register](campaign27.md) · [Earlier panel proofs](campaign26_recovery.md) · [Conventions and two-probe obstruction](campaign26_knots.md)

## A suspected error in five knot determinants

[Decoder and finite refutations](twentyseven/knots.py) · [Words, minors and collisions](../artifacts/campaign27/knots.json)

Use the same integral action of pure three-strand braids, signed Artin suffixes and ordinary absolute knot determinants as in XXVI. The recovered object is the matrix, with the even central ambiguity in the braid still present. Count every crossing in each of five suffixes, even if a reading will be ignored. Fix a suspect set of size $s$. One arbitrary error may occur in that set, including replacing an odd answer by another plausible odd answer. A panel works exactly when deleting **any two suspects** leaves an injective triple. Indeed two transcripts can be confused precisely when they agree outside the set and differ on at most two positions inside it. In the converse direction assign one discrepancy to each hypothetical sender.

Here the suspect set is known **before choosing the suffixes**. The first $5-s$ entries of each row are trusted. Repetition is allowed.

| $s$ | Minimum total | Least maximum length | Attaining suffixes |
|---|---:|---:|---|
| 2 | 14 | 4 | `Ab aBAA aBBB ab ab` |
| 3 | 14 | 4 | `aBAA aBBB Ab Ab Ab` |
| 4 | 18 | 4 | `aaaB Ab abAA aBaa Abaa` |
| 5 | 22 | 6 | `aaab abAA Abbb ABaa AAbbAb` |

Each required triple has the [XXVI integral uniqueness certificate](campaign26_recovery.md#four-short-suffixes). Its primitive signed-minor kernel has odd trace and an augmented minor violates divisibility by the gcd of the three-row minors. Thus equal signed readings and simultaneous sign reversal are covered separately. The prior 1,288 cheap collisions rule out any triple of total at most eight. Every other suffix costs at least two by endpoint permutation. These facts give the first two lower bounds and forbid maximum two. With one known bad position only, the same total 14 works by ignoring it and putting the cheapest good triple on three trusted positions.

For four suspects let the trusted length be $a$ and the remaining lengths $b_1\le\cdots\le b_4$. Every pair of suspects must work with the trusted suffix, so all actions are distinct by the two-reading obstruction. We need $a+b_1+b_2\ge10$. For $a=2,4$ even lengths force total at least 18. With total at most 16 the only other possibilities have $a=6$ and at least three length-two suspects, or $a=8$ and four length-two suspects. Enumerate shortest actions, testing just the required pairs with the long suffix. There are $196\binom83+768\binom84=64,736$ cores. Use actual collisions on 322 short histories and then determinant-one matrices with odd diagonal and even off-diagonal entries in boxes of height 20 and 50. Only eight cores remain after height 20 and none after 50. The archive gives colliding pure words. An unsuccessful minor test by itself never rules out a triple.

**Timing matters.** If the five suffixes must be fixed in advance and *any* suspect subset of the specified size at least two can be announced before decoding, every pair may be suspect. The price is then 22 throughout, by the XXVI five-probe exhaustion. A literal subset address has $\binom5s$ possible values. The worst-case optimal fixed panel needs no address. This statement concerns fixed panels, with no adaptive choice of the next suffix.

## A deletion and a wrong answer together

A six-reading panel of total length **28**, maximum length **six**, is

$$
 \mathtt{aaab},\ \mathtt{abAA},\ \mathtt{Abbb},\ \mathtt{ABaa},\
 \mathtt{AAbbAb},\ \mathtt{ABBaaB}.
$$

All 20 triples certify, giving distance at least four. After any one known erasure run the five-reading decoder, which tries the possible triples and checks each decoded matrix against the five remaining positions. Every deletion must leave a distance-three code. Delete a longest suffix. The other five cost at least 22 and contain a length of at least six. This proves both six-reading minima, without a cap on the allowed suffix lengths in the lower bound. On 322 histories, replay all six deletions with a clean word and **9,660** errors obtained by increasing a surviving answer by two. The proof covers other corruptions. The run first reproduces both earlier archives, including their marked conjugation, stabilization, integral derivative and collision controls.

### Additional test with seven readings

Append `bAAAAAba` to the six suffixes. All 35 triples certify. Thus two errors, or one error and two known erasures, or four known erasures are correctable. **The minimum total is 36** for seven readings with these distance requirements. The witness has maximum eight. Whether maximum six can work at a larger total than 34 remains separate.

To see the total lower bound, discard a longest word. The other six must cost at least 28, so at total at most 34 every length is at most six. Five readings of lengths at most four are impossible by XXVI. The maximum is therefore six and the total exactly 34. Relative to seven sixes the saving is eight, so the counts of lengths $(2,4,6)$ must be $(0,4,3),(1,2,4),(2,0,5)$. No repeats are possible.

[Enumerate](twentyseven/reliable.py) the 148 permitted all-four cores, each length-two action with each pair of fours, and each pair of twos. Check the triples already present and filter candidate sixes by a single extension, then an extension pair, then every remaining triple while growing the panel in increasing order. Reject only on a [recorded collision](../artifacts/campaign27/reliable.json). The short histories leave 96,880 seven-sets. The two boxes of heights 20 and 50 leave 684 and then zero. A later round can reintroduce a previously rejected combination of surviving vertices, which is safe since the final round alone rejects every remaining extension. This is a finite exhaustion of the cheaper length patterns. No literature priority is inferred.

## Odd connected-meander covers

[Program](twentyseven/odd.py) · [Panels, flow duals and branch counts](../artifacts/campaign27/odd.json)

Two Catalan matchings are adjacent here if their union is one alternating loop. As in the [even proof](campaign26_recovery.md), a panel preserving every loop-distance bound must include an endpoint of each such diameter. The finite checker also extends each shorter pair to a dominating diameter by finding a matching with loop counts $1$ and $1+d$. For any cover, either that matching or the endpoint at distance $n-1$ from it is observed. Both witness the shorter distance. Prices are one per reading or one plus distance from matching zero in the **shared** rotation and Temperley–Lieb graph.

| Pairs | States | Diameter edges | Middle states | Unit minimum | Travel minimum | Triangle in the middle |
|---:|---:|---:|---:|---:|---:|---|
| 3 | 5 | 4 | 3 | 3 | 5 | 1, 2, 4 |
| 5 | 42 | 131 | 20 | 25 | 103 | 3, 19, 41 |
| 7 | 429 | 6,910 | 175 | 252 | 1,950 | 9, 202, 428 |

Give a matching rank $n-\ell(0,i)$. The program checks complementary ranks on every diameter. Outside the middle this gives a bipartition. The flow dual and primal agree, with unit costs 1, 11 and 127. Within the middle even a single displayed triangle precludes the bipartite argument. Maximize the weight of the omitted independent set there. Greedily group candidates into cliques and bound every prefix by the sum of the largest weights in its cliques. Branch from the end, considering each possible last selected vertex and excluding its neighbours. The largest case visits 117 nodes with unit weights and 2,247 with travel weights. These are exact finite results. A candidate for the general unit construction is the family of middle matchings containing a fixed adjacent pair. The three omitted cardinalities are 1, 6, 50. An upper proof for that family at every odd size remains open here.

## What must a search preserve?

[Obligations and replay](twentyseven/probes.py) · [New prices](../artifacts/campaign27/probes.json) · [XXVI controls](../artifacts/campaign26/probes.json)

Keep the archived graphs, absolute loop differences divided by the largest change on a legal edge and rounded up, and the maximum over the purchased coordinates. Constant coordinates contribute zero. Each such heuristic is consistent. With unit steps the first live pop of each vertex has the exact distance. Break ties by $(f,g,\mathrm{vertex})$. From start $s$ to goal $t$ put $D=d(s,t)$.

A reachable vertex $v$ is popped precisely when
$$
 (d(s,v)+h(v,t), d(s,v),v)\le(D,D,t).
$$
For sufficiency every shortest predecessor has a smaller key by consistency and its strictly smaller second component, so the vertex must enter the queue in time. Necessity follows from the same argument on a shortest path to the goal. The same proof accounts for **all** minimum predecessors of every vertex on a shortest path.

Removing probes only lowers the heuristic. For each vertex missed by the full search, whenever $d(s,v)<D$ or $d(s,v)=D$ and $v<t$, keep at least one coordinate strictly above $D-d(s,v)$. Otherwise even zero leaves it unpopped. Take the largest such threshold across the starts. To preserve numerical keys as well, each reachable pair must attain its original value because each vertex itself starts a search. These are finite covering problems. Remove supersets of required sets. Pay mandatory singletons and solve bipartite pairs by flow. When a larger or same-side requirement remains, branch on which of its coordinates to buy, remove covered rows and repeat. The separate rotation-only calculation has 525 terminal branches and the joint one has three.

| Task family | Ordered tasks | No probes, live pops | Preserved live pops | Minimum unit, visits / keys | Travel, visits / keys | XXVI travel on all pairs |
|---|---:|---:|---:|---:|---:|---:|
| Shared | 17,292 | 1,158,564 | 846,936 | 66 / 66 | 413 / 413 | 413 |
| Rotation only | 2,218 | 41,222 | 30,315 | 46 / 46 | 253 / 253 | 577 |
| TL only | 17,292 | 1,158,564 | 591,764 | 66 / 66 | 413 / 413 | 413 |
| One panel for all three | 36,802 | 2,358,350 | 1,469,015 | **84 / 85** | **534 / 534** | 684 |

The pop-set lower bound is attained even for the **ordered live-pop sequence**. For the individual families the keyed optima attain it. For the joint unit optimum replay finds just two changed directed heuristic values, rotation-only 68 to 128 and its reverse, both falling from two to one. Neither changes the ordered pops. The joint travel optimum buys 85 probes. The replay compares the distances and all minimum predecessor sets. With only distances and all minimum witnesses requested, zero probes suffice. The queue may expand more vertices. We do not require the same stale heap entries or insertion order. [Timings](../artifacts/campaign27/probes-seconds.json) separate panel selection from replay. No sampled start-goal tasks determine the prices.

## From edges to whole families

[Path generator](twentyseven/search.py) · [Packing search](twentyseven/packing_paths.cpp) · [Bounds per representative](../artifacts/campaign27/search.json) · [Basis exchanges](campaign27_matrix.md)

The closure problem has a two-element obligation at each diameter. A failed matrix pair on different legs instead forces equality of the products carrying those directions. A shortest conflict path has endpoints of the same leg, and no repeated leg in its interior or between an endpoint and an interior vertex. There are only three legs. Thus the minimal obstructions on the unforced graphs have three or four vertices. Enumerate common neighbours and chordless paths with two internal vertices. On a forced single leg a failed pair is itself an obstruction.

The 103,968 old edges yield **50 pairs, 636,679 triples and 9,502 four-sets**. A disjoint packing assigns one unit of dual weight to each chosen obligation. Branch on a vertex with fewest available incident sets, skipping it or taking one such set, and memoize the remaining mask. This gives exact disjoint-packing sizes. On all 649 graphs of order 24 the packing is seven or eight while the required deletions are 12 through 16. Even *fractional* weights cannot certify more than eight there since each obligation consumes at least three vertex units. The same method is sharp on all 31 failed seven-direction bases and 14 of the 15 graphs of order 23. Thus the success of the edge dual on the shared graph has a specific limit.

In the opposite direction replay the six physical restoration groups, their duplicate addresses, all partitions and the original wrong-bit check with a trusted group code. There are 23 minimal pairs **and ten triples**. A common response must survive all members of each received class, including when a single error has several possible origins. The [insertion controller](campaign27_geometry.md) tests successor requirements separately.
