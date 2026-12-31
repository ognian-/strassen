# A detour through a shared cut and a question forced by two client types

[Overview](campaign60_rightsets.md) · [Predictions](sixty/rightsets.md) · [Calculation](sixty/rightsets_matrix.py) · [Order search](sixty/rightsets_rail.cpp) · [Records](../artifacts/campaign60/rightsets_matrix.json) · [Independent replay](../test_composition60_rightsets_matrix.py)

## Exchanging 0 and 18 costs 44

Use the [32 physical blocks](campaign59_gocstep.md#matrix), including their prescribed endpoint scripts and zero purchased addresses. Swap the blocks at positions 0 and 18, restoring every intervening block. The LIX lower bound of 44 survives arbitrary allowed instruction paths. The original shortest block route cost 45. **A longer legal exchange attains 44.** With zero-based indices of the left position in each adjacent exchange, use

~~~text
17 down to 0, 1 up to 10, 12,11,12,13,14,15,16,17,11
~~~

First bring 6 to the front. During the return of 15, move right block 27 behind left block 8 one step early. At dates 28 through 30 the pairs in their incoming orders are $(27,8),(15,8),(15,27)$, at charges 42,44,44. At the middle exchange the full right marker labels are precisely $12,13,14,15,8$ in right coordinates. The earlier left labels are $6,12,14,13,11,10$. At the next exchange the **same right labels** remain ahead of the crossing. The last exchange repairs the relative order of 8 and 27. The attempted extra obstruction from synchronization fails. These labels give an actual common cut on which both expensive crossings can run.

For a pair $x,y$ after a prefix with boundary $S$ in the actual 48 incidences, use one of the local choices $u,v$ in [Board](fiftysix/toruslocks.py). Each right block contributes its entire incidence star or the empty set. Each left block contributes a private incidence and optionally its singleton. The crossing charge is

\[
 32+2([x<16]+[y<16])+|S\triangle u\triangle v|.
\]

Switch local scripts at the outer boundaries under the conservative charge $24+\max(|S|,|S\triangle S_x\triangle S_y|)$. This is dominated by the crossing because the two stars together have at most six incidences. Use the incoming and outgoing scripts in the original root order and its specified transposition. The archived replay records both choices, the full mismatch mask, both types of predecessor, every boundary charge and all intermediate blocks. The old seven-crossing control at $(20,23)$ stays at 40.

### Longer routes

For each of the 92 nonadjacent pairs still open after LIX, distinguish the two exchanged letters. Remove them when measuring inversions **in the remaining thirty** relative to the original order. Impose at every date a maximum $k$ of zero, one or two such inversions. The two distinguished letters have unrestricted positions. Both the number of moves and the number of visits to a positive inversion count are unlimited. First test the old lower bound, then each larger integer below the inherited upper bound.

The program builds the radius-two ball by adjacent swaps in the thirty-letter order. A state consists of this order and two distinct distinguished positions. Every transition either moves one or both distinguished letters at fixed remaining order or exchanges two adjacent background letters at fixed distinguished positions. Generate exactly these transitions, retaining the crossing test. Breadth-first search gives the shortest witness under the specified cap and inversion limit. Closure without a witness only excludes this restricted family of block paths. The lower bounds used for exact **prices** are the earlier unrestricted ones.

**The detours close 56 more cases, bringing the unrestricted ledger to 460 of 496 exact prices.** Across all attempted balls the search records 11,727,616 reached states, summed over attempts. At the old lower bound, a single pair $(25,27)$ succeeds with $k=0$ in seven moves, 48 more first succeed with $k=1$, and seven first succeed with $k=2$. The seven are $(4,10),(7,10),(12,16),(16,23),(18,23),(19,23),(25,29)$. In particular both old two-unit gaps at $(16,23)$ and $(18,23)$ disappear, with prices 43 and 41 after seventeen and thirteen crossings. The remaining 36 have one-unit gaps. Distinguish the simultaneous constraint from a lifetime one. A pilot allowing only a single move away from the destination in inversion distance attained the lower price on 40 pairs. The ball search supplies the final bounds independently of that pilot.

## Which partial populations force the fifth leg?

Use frame 27 of 000, both column conventions, all six fixed marginals on 51,768 clients. Charge the bit after instruction three, full disclosure after five and one final split. At **2,645,120**, [LIX](campaign59_gocstep.md#the-unique-universal-bit-on-000) showed the fifth-leg question works for every coupling. This time prescribe positivity only on a set $P$ of tuples. The rest of the coupling can be chosen adversarially with the original exact marginals.

There are **240 inclusion-minimal prescriptions forcing the same bit on every completion**, up to reversing its two values. Six use two tuples, 138 use three and 96 use four. All six pairs consist of tuple 12 and one of 1,5,17,21,25 or 29. Conversely a population with 28 of 32 tuple types can still choose leg two. Number a tuple by $8r+4j+2k+f$ with the four nonconstant legs in order 1,2,3,5. Their starts are respectively $8,9,10,18$ and $9,19$ and $2,3$ and $10,27$. The two certified types thus need only one client each. The sizes of the cells containing those clients play no role once positivity and all the marginals are fixed.

The old proof forces split index 2 and zero excess at every positive client. Both the common prefix and the admissible starts before the bit depend only on the marginals. A suffix fits its assigned block if every tuple in that block belongs to its zero-excess mask. For **each** allowed prefix and either addressing convention, taking the inclusion maxima among the 30 or 28 masks leaves the same eight, numbered from zero in this order.

~~~text
0000ff00 0f0f0f0f 55555555 aaaaaaaa c0c0c0c0 cccc00cc f0f000f0 ffff0000
~~~

Only masks 2 and 3 cover the full product together and they are disjoint, forcing $f$. Replacement of a suffix by a superset is harmless for any partition already working. To test a different partition, pair two maximal masks. Bound the total capacity of each by the smallest, over the four coordinates, of the sum of the marginal counts at all its projected values. No single mask covers the required mass. Discard pairs of insufficient total capacity. Pair 4,6 cannot serve $j=0$. Every remaining competing union is contained in one of

\[
 (0,5),\ (1,3),\ (1,4),\ (1,6),\ (2,5),\ (3,4),\ (3,5),\ (3,6).
\]

Each displayed union actually admits positive integer masses on **every** included tuple with the prescribed marginals. The record gives all eight fillings and the test checks them by summation. Each supports an alternative partition. Pair 1,6 is exactly the leg-two split on the 28 types outside the missing slice $r=j=1$. Thus a prescription forces $f$ precisely when it meets all eight complements. Starting from the empty set, adjoin any one point of each successive complement, removing supersets after every step. This yields all 240 minima. On an already fixed support use the masks directly. A covering pair admits another split if it overlaps there or its restriction differs from the fifth-leg partition. This second test need not agree with the completion test for a subset of a support.

### Seven types are necessary, regardless of which question works

Each of the four $r$ groups must be occupied. At six or fewer types there are at most two differences of binary triples $(j,k,f)$ from a chosen triple in each group. They admit a common nonzero normal obtained by crossing two vectors with entries in $\{-1,0,1\}$, extending a lower-dimensional span if needed. Project the required totals $(26720,40077,30764)$ onto each such normal. If constant within each group the result must be a weighted sum of four projected cube corners with weights $14118,18667,9059,9924$. The integer gaps in the archive are all strictly positive. Seven types suffice in **both** regimes.

| Bit forced on this population | Tuple numbers | Corresponding counts |
|---|---|---|
| No | 2,13,15,16,23,25,31 | 14118,761,17906,6886,2173,4044,5880 |
| Yes | 3,10,12,14,21,30,31 | 14118,10930,2632,5105,9059,2337,7587 |

For the experimental return to the [witness selector](campaign60_rightsets_witness.md), a protected first count can be judged by the support of the obligations surviving later disclosure. Price the smallest prescribed set forcing an encoder there, then bring back the distinction between fixing a support and requiring an arbitrary positive completion here. In the block problem, separately price permission to leave one right marker displaced over an interval and give that price back to the [temporary output test](campaign60_rightsets_rank.md). A single extra temporary defect already changes a true optimum on this board.
