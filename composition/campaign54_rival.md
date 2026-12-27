# Reassigning earlier arrivals

[Two exchanges and four releases](campaign53_collatz.md#a-smallest-release-obstruction-surviving-two-exchanges) · [Swap witnesses](../artifacts/campaign54/fillings.json) · [Reservations](../artifacts/campaign54/visits.json) · [Single faulty answers](../artifacts/campaign54/readflags.json)

## Three exchanges can already fail on twelve starts

There are $n$ positions and $n$ destinations on two disjoint lists. The first $e$ of each arrive early. An edge has layer $j<d$ if the indices agree modulo $3^j$ and differ modulo $3^{j+1}$. Equality modulo $3^d$ blocks the edge. Require exactly $e/d$ per layer early, and $n/d$ at the final date. Both integers are positive and the latter is larger. Assume each date separately has an optimum.

Take any early optimum and fill the remaining positions. Every swap transposes two destinations. **Every edge must be legal after each swap.** Under strict initiation the initial late filling must also be legal. Under provisional initiation the first swap may fix a blocked filling. Separately test a floor requiring at least $e/d$ pairs in every layer after every swap. The endpoints of early pairs may change. The final goal is exact in all four tests.

**Sharp sizes.** A finite distance above three first occurs with twelve starts, both when a legal initial filling exists and when only a provisional filling exists. Here are constructive certificates using actual distinct positive starts. Each row has six pairs. Distances use all possible early optima and late permutations. In the first row $e=d=2$, in the others $e=d=3$.

| Positions | Destinations | Strict / provisional | With floor |
| --- | --- | --- | --- |
| Residues 8,8,7,7,2,2 modulo 9 | Residues 7,5,0,0,2,2 | 4 / 3 | 4 / 3 |
| 52,80,107,124,149,176 | 189,239,260,286,313,338 | 4 / 4 | 4 / 4 |
| 50,80,107,133,149,176 | 214,239,260,270,311,338 | No start / 4 | No start / 4 |
| 52,77,107,130,149,176 | 189,232,260,292,319,338 | 4 / 4 | 6 / 6 |

In the residue row add successive positive multiples of nine across the twelve places. A legal initial filling and legal target need not even be connected under the floor. For instance take the three-layer residues $(25,23,26,16,23,23)$ and $(4,25,17,16,16,23)$, lifted similarly modulo 27. Either initiation has distance three without floors and no route with floors.

**Infeasibility is earlier.** With four pairs, two layers, $e=2$, take residues $(1,8,2,2)$ and $(0,5,2,2)$. Both late edges are forced blocked in every completion. One swap cannot fix both. The [LIII two-layer blocked example](campaign53_collatz.md#a-smallest-release-obstruction-surviving-two-exchanges) with six pairs has the same problem. Its former distance three allowed blocked intermediate fillings. The LIII three-layer example still needs three with every check.

For a single layer, a legal initial filling already meets the goal. In the late lists of length $m$ the minimum number of blocked pairs is $\max(0,\max_c(a_c+b_c-m))$ for colour counts $a_c,b_c$. This follows by matching as many unlike colours as possible, since a set containing two colours has the entire opposite list as neighbors. If the deficiency is one, swap that leftover with an early edge avoiding the overfull colour on both ends. Such an edge exists by global feasibility. A larger deficiency precludes a valid first swap, since transposing two forced same-colour conflicts cannot help. This also proves impossibility cannot arise with fewer than four pairs under provisional initiation. With $n<6$ and at least two layers only $(n,e,d)=(4,2,2)$ is possible. Its finite maximum is three, including with floors.

**Exhaustion.** The [forward census](fiftyfour/fillings.cpp) partitions the four endpoint lists into ternary children by successive low digits. Order children by the four counts, then by subtree index when counts agree. If a node has endpoints of just one side, their remaining digits cannot affect any edge, so take a single representative there. Induction on the digits covers all layer matrices up to list permutations. Multiplicity of the original labels is deliberately discarded. Each position in the representative is a separate physical start. Compute edge counts as base-eight digits with one additional digit for blocked pairs, safe since $n\le6$. Form all early permutations, every possible late arrangement and every final optimum. Run breadth-first search in the graph of transpositions with the appropriate vertex test. A [reverse search](fiftyfour/fillings.py) independently verifies all four distances for one example of every nonempty bin and stores actual paths. The census uses no horizon cutoff.

| $n,e,d$ | Trees | Early optimum | Both dates feasible | Strict distance four, no floor | No legal late filling and finite distance four |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4,2,2 | 8,786 | 3,475 | 2,286 | 0 | 0 |
| 6,2,2 | 616,709 | 254,556 | 192,028 | 4 | 0 |
| 6,4,2 | 616,709 | 308,552 | 264,705 | 0 | 0 |
| 6,3,3 | 48,542,122 | 12,611,535 | 7,863,374 | 2,224 | 240 |

With **every cross-edge legal**, the first obstruction without floors instead needs sixteen starts. For six pairs and $e\le3$ prescribe the first $e$ images of a target using at most $e$ transpositions. The unassigned late permutation can be chosen by reversing this procedure, equivalently by completing the partial relative permutation with the maximum possible number of cycles. The remaining six-pair case $e=4$ is covered above. Seven pairs allow only one layer. At eight pairs use four layers and the four-prefix lists of residues $(24,2,42,22,60,37,24,43)$ and $(15,65,49,64,66,72,72,51)$ modulo 81. Lift by successive multiples of 81. All 24 late fillings are legal. The 30 final optima have minimum distance four.

## Which service order keeps the previous dates?

Fix the [six LIII four-date charts](../artifacts/campaign53/releases.json) with their exact directed cell pairs, counts, layers and deadlines. A named endpoint assigned to a chart slot can be replaced only by an index of the same residue and role available **by the original date**. One index may be spent only once in the entire plan. The price counts changed earlier endpoint slots. Changing both endpoints of an edge costs two. Proposals on the new date are still provisional.

[Replay](fiftyfour/visits.py) regenerates actual first visits from $6i+3$ under the ordinary maps with signs minus and plus. At depth 12 on plus, 243,871 indices reach both 5 and 1 by the last date. Every such visit reaches 5 exactly five ordinary steps before 1. The corresponding depth-11 count is 81,399. On minus neither cycle visits the other target. Repeat the affine index-release control. Try one role first, taking indices in order of its actual visit time then index, or the reverse. If a cell fails, discard its current-date proposals and solve its two new demands in the prescribed role order by minimum-cost augmentations. Ties use the released date classes then the index ordering in the code.

| Plus policy | Depth 11 unfilled / old changes | Depth 12 unfilled / old changes | Old changes by date at 12 |
| --- | ---: | ---: | --- |
| 1 first, earliest | 3,012 / 0 | 8,907 / 7 | 0,3,4,0 |
| 1 first, latest | 3,913 / 0 | 11,397 / 7 | 0,3,4,0 |
| 5 first, earliest | 11,048 / 0 | 32,081 / 0 | 0,0,0,0 |
| 5 first, latest | 0 / 0 | 4 / 4 | 0,0,4,0 |

All minus and affine prices and shortfalls vanish. The apparent winner by immediate shortfall at depth 12 spends four earlier endpoints. The policy with the greatest shortfall spends none. This is a witness against estimating the cost of retaining earlier information by the size of the new unsatisfied demand.

**Optimality at each update.** Group slots by cell, date and role, adding a free group. If an endpoint stays in the same group, keep its exact slot. All other replacements within a group are interchangeable. An assignment of an endpoint originally in group $h$ to $g$ costs $[h\ne\mathrm{free}, h\ne g]$. On the final assignment draw arcs from each current group to every eligible group for that endpoint at the difference in prices. The recorded potential makes all reduced prices nonnegative. Every alternate assignment decomposes into cycles on these groups, proving optimality. Independently, for each demanding role count its deficit after using every free eligible start. The summed lower bound equals the price on **every** update here. This prices a new release given the preceding commitments. Full future information already allows zero changes on every chart by the LIII schedule.

## One corrupted answer

[Fault experiment](fiftyfour/readflags.py) · [LIII exhaustive catalogue](../artifacts/campaign53/addresses.json)

Retain the base residues on each side and a named trit-value indicator per side. The two sign graphs must each have an isolated edge with both endpoints present but disconnected in the other graph. One corruption flips one answer on one distinct lifted event in one graph. Preserve the other copies when the projected edge had multiplicity. First allow faults only in the trit predicates, then also in any selected clock test. In the latter test keep the whole comparison vector, so an inconsistent pattern remains a distinct report. The address and catalogue index are public and reliable.

Of the 100 address pairs and every subset of up to four of the 31 cuts, only the previous 49 winners can qualify because zero faults are permitted. **None survives all single trit faults.** The exact counts below are answer positions where that one flip destroys the requested property. A later choice of the isolated edge is allowed.

| Lift | Distinct events | Three-cut trit / all | Minimum trit / all across winners | Minimum all, shared trit |
| --- | ---: | ---: | ---: | ---: |
| 81,243 | 936 | 111 / 268 | 110 / 248 | 303 |
| 243,729 | 2,556 | 327 / 772 | 326 / 716 | 843 |

The trit and all-answer minima in a column may use different rules. The unique three-cut rule uses left trit 1, right trit 2 at the first available places, cuts 22 and 23 on the left and 22 on the right. Adding 24 on the left attains the all-answer minima. The two clean projected edge sets persist under the lift while their physical risk counts change.

To price restoration, fix the event catalogue and allow independent per-position repetition. A vulnerable answer requires protection. Triplicate each such answer with majority readback. With a single global fault, an unprotected flip cannot cause failure by definition. For independent decoders required to recover each protected Boolean value for either input, three fixed copies are necessary. Querying the third copy only on a disagreement costs one additional answer per protected position plus at most one overall. This uses a public risk mask compiled on the fixed catalogue. Its storage and generation are separate. No distribution or optimality across arbitrary joint encoders is assumed.

At unit cost per base predicate or selected clock comparison and per extra answer, the unique independent three-cut rule still wins. On the first lift the fixed prices are $4,680+222=4,902$ for trit faults and $4,680+536=5,216$ for all faults. The best shared trit costs 5,836 and 6,222. A free additional cut changes the risk ranking. If the surcharge per vulnerable position is $p$ and each ordinary answer costs one, the extra left cut wins for all faults precisely above $936/20$ on the first lift or $2556/56$ on the second, with equality giving a tie. This is a change in measurement choice at fixed clean separability.
