# Twelve early decisions and a failed thirteenth

[Forecasts](sixtyone/issued.md) · [Earlier sphere](campaign60_sphere.md) · [Physical readings](campaign60_glue.md) · [Return to the 72 addresses](campaign61_issued.md)

**A single order of 17 walks attains the best possible worst length at each of its first twelve disclosure dates**, using a different completion after the pair is learned. The order can even be completed in advance for every pair at 656 steps. Yet hearing the pair immediately after the thirteenth does not suffice for the next length bound, if we keep these same first twelve. This is a distinction between extending a decision and extending it at the sharp price.

Keep the 113-site chart, 15 interior positions, old edge and triangle channel, binary fillings and 105 possible pairs of interior holes. First buy $k$ whole walks that must still exist whichever holes disappear. Learn the holes. Buy further walks in the surviving graph up to a total of 17. Then lose any one walk report at a disclosed position. Recover all surviving walk answers. A walk is bought even if its answer is later lost. Each traversal counts, including both directions of a connector. We also consider the separate question of buying a list entirely on the outer sphere.

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Exact worst bill | 106 | 124 | 146 | 168 | 190 | 212 | 234 | 256 | 278 | 300 | 322 | 344 | 366 |

The $k=0$ result is from LX. At $k=17$ the known interval tightens from $[476,1022]$ to $[476,656]$. No claim of optimality is made for 656. **An outer list of 106 steps cannot serve even one specified pair**, even allowing arbitrarily many walks and no loss. As an advance allowance rather than a total budget, 106 steps buy at most three whole indispensable walks. All three are usable together at the sharp total 168. That allowance has 22 steps left over. A fourth 28-step walk does not fit.

## Exact outer charges

[Rank filtration and literal paths](sixtyone/issued_outer.py) · [All 105 installations](../artifacts/campaign61/issued_outer.json)

For an edge assign the vectors of [the original binary filling](campaign60_glue.md#remove-the-sites-themselves). Each triangle has sum its own coordinate unit. The signature of a closed walk is the sum of its edge vectors. Restrict it to triangles meeting at least one of the two holes. This is exactly its class modulo all surviving triangles by uniqueness. The required rank is 16 for 70 separated pairs and 14 for 35 adjacent pairs. A list is insured precisely when it spans at that rank and every position lies in some dependence. Equivalently a basis of the kernel of the column list, written on the original positions, covers all positions. There is no assumption of a unique dependence on adjacent pairs.

On the 98 outer vertices take a breadth-first tree at every root. Record the tree paths to the ends of each edge, closed along that edge. Any closed walk of length $l$ splits into elementary loops. Root at one point of such a loop and sum the records along it. Each record costs at most the loop length by the two distances around it, and all tree paths cancel. Conversely each record is itself legal. Thus increasing-length elimination of these 56, 336 and 1,162 distinct records at their first prices 6, 8 and 12 gives the exact cumulative rank. This is a basis computation and does not assume that these records exhaust all physical cycles.

| Holes | Number | Increments at lengths 6, 8, 12 | Ordinary | Insured |
|---|---:|---|---:|---:|
| Center and one other | 14 | 3, 3, 8 | 138 | 150 |
| Two other adjacent | 21 | 6, 5, 3 | 112 | 124 |
| Separated | 70 | 6, 6, 4 | 132 | 144 |

To insure, delete a longest walk. It must cost at least twelve by the last rank jump. What remains costs at least the ordinary optimum. To attain each sum use all actual six-, eight- and twelve-cycles in the outer graph as candidates. Take independent shortest increments up to the last one. Find two twelve-step cycles summing to the current XOR with the first raising the rank. This gives one spare by parity, irrespective of how those shortest increments were found. The archive identifies each walk, including the two final ones, for every pair. On a single noncentral hole the increments are 3, 3, 2 at the same prices. At the center all eight cost twelve.

## A chronology that attains the lower bound

[First eight](sixtyone/issued_walks.py) · [All early tails](../artifacts/campaign61/issued_walks.json) · [Ninth to eleventh](sixtyone/issued_nine.py) · [Those continuations](../artifacts/campaign61/issued_nine.json) · [Twelfth](sixtyone/issued_twelve.py) · [Final revealed tails](../artifacts/campaign61/issued_twelve.json)

On a separated pair, rank sixteen with a spare and at most seventeen measurements requires seventeen nonzero classes, every sixteen independent. Every early walk must consequently be nonzero on **all** 70 pairs. The [outer projection argument](campaign60_sphere.md#a-sharp-minimum-for-a-single-candidate-walk) costs at least 28 for each. After disclosure a nonzero class on this pair costs at least six. Therefore the lower bound is
\[
                        28k+6(17-k)=102+22k .
\]
This need not be the best lower bound when no walk has yet been bought. In that case at least one mixed class costs ten.

On the link of the center take the 24 Hamilton cycles on vertices 1 through 14. Order by starting at 1, lesser neighbor first, then lexicographically. An edge has two possible outer ports in increasing site order. A word of fourteen bits chooses these ports, low bit on the first edge. Connect consecutive ports via their common outer representative. On cycles 0 and 14 use in turn the all-zero, all-one, alternating starting at zero, and complementary bit strings. In the first cycle this is the [earlier shortest walk](sixty/ports.py) and its three companions. At every noncentral interior site these first eight projections are a basis. For purchases nine through eleven use cycle and integer pairs $(1,702),(2,3873),(6,12683)$.

The twelfth must go outside the Hamilton construction if this prefix is retained. Use the projected word
\[
             (1,10,6,11,2,8,3,14,7,13,2,11,4,12)
\]
and port number 5002. This goes twice through the edge between 2 and 11. The actual 28 outer vertices are distinct. Its legal lifts and the exclusion of Hamilton choices are checked below.

**Revealed continuation.** At separated holes $i,j$, use hexagons in the two surviving links. The early XOR on each side prescribes the total of its new hexagons, since the one binary dependence must contain every position. Search subsets of the prescribed size by choosing all but the last and looking up the final value. Check the joint rank. At an adjacent pair each pure side has 16 available hexagons. Also join two of the three shared endpoints by four steps on each side for an eight-step bridge. Use the full kernel test when there is more than one dependence.

This last candidate set was insufficient for my construction of a twelfth date. Every remaining trial got stuck on at least one incident pair. Allowing longer boundary circuits solved it. Use the union of the two links after removing both holes. Enumerate simple circuits there, testing actual perimeters and additions of complementary signatures. For example, on holes 0 and 2, the successful additional lengths are 6, 10 and 10. The entire cost is 362. Each compiled list is checked for its surviving vertices, literal edges, length, rank and protection of every report. The constructions for finding a list need no completeness assumption. The price lower bound and independent replay certify their optimal worst costs.

## When can the next shortest walk be supplied?

[Single Hamilton choices](sixtyone/issued_last.py) · [Counts](../artifacts/campaign61/issued_last.json) · [Compatibility](sixtyone/issued_lastcheck.py) · [Rank and residual counts](../artifacts/campaign61/issued_lastcheck.json) · [Shortest circuits](sixtyone/issued_hex.py) · [Hamilton failures](../artifacts/campaign61/issued_hex.json)

Use the first eight projections as a basis separately at each noncentral hole. Thus a new walk has labels $\ell_i\in\mathbb F_2^8$. On a separated pair the first eight span the diagonal. Quotient by them by taking $\ell_i+\ell_j$. All further early rows must stay independent there, because erasing a **later** record still has to work with exactly sixteen measurements. For the chosen prefixes the numbers of eligible Hamilton continuations at positions 9 to 12 are respectively 6,148, 3,006, 1,072 and 194. These counts use rank on separated pairs only. Requiring all fourteen labels to differ at the ninth already excludes every candidate, a false obstruction if applied to this calendar.

Above each site exactly twelve local six-labels occur among Hamilton lifts. Their binary dependencies are generated by four disjoint triples, as checked by the rank eight, the four zero triple sums and their disjoint supports. For an independent continuation beyond eleven, after projecting the 194 choices modulo the three previous differences, two additional labels must be distinct at every separated pair. Intersect these pair tests as a graph on the choices. When adding more choices check actual higher rank on each of the 70 pairs. Increasing-index enumeration leaves 774 pairs, 18 triples, and no fours. All eighteen triples would already fail at some incident pair. Rank there is at most eleven and only three later positions remain, one of which might be erased. This stops the proposed two-bit completion even before its simultaneous assignment.

To test a **sharp duration** one needs more. A nonzero signature in six steps has no repeated vertex and no chord because either would split it into shorter walks whose signatures vanish. The [short-cycle verifier](sixtyone/issued_hex.py) enumerates all chordless six-cycles of the original graph. A chord between surviving vertices would survive. For a minimal vertex $i$ and unordered neighbors $j,k$, take one step out on each side, then their common neighbor, excluding all chords. There are exactly 420 cycles, each with a nonzero projection at exactly one absent site among the interior sites outside its vertices. The sets at each site are precisely the 28 link hexagons. Thus six-step repairs on a separated pair must be pure.

For each local XOR compute shortest length in this 28-element generating set by successive additions. On each of the 194 candidate twelfth walks, the worst sum over separated pairs is 4, 5 or 6 hexagons with respective multiplicities 2, 16 and 176. Five must suffice for sharpness. For each of the remaining 18 candidates try every split of five between the two sites. A successful tail must have the prescribed XOR on each side and joint rank sixteen. No repeated signature can occur in an insured seventeen on a separated pair. The [archived failing pairs](../artifacts/campaign61/issued_hex.json) exclude all eighteen. Thus rank alone can admit continuations that the sharp duration forbids.

## The full 28-step alphabet and the thirteenth failure

[All other projections](sixtyone/issued_bridges.py) · [Port counts](../artifacts/campaign61/issued_bridges.json) · [Exact residual test](sixtyone/issued_trial.py) · [Surviving choices](../artifacts/campaign61/issued_trial.json) · [Five mandatory hexagons](sixtyone/issued_spare.py) · [Eight survivors](../artifacts/campaign61/issued_spare.json)

For length 28 there are fourteen two-step transitions in the projected walk. A stay would leave at most twelve transitions after removing stays by bipartiteness, and a twelve-cycle with adjacent omitted labels was already excluded in LX. An immediate projected reversal via the same port would shorten the actual walk by cancelling two opposite traversals. Reversing via the other port is impossible because the two ports over one edge have disjoint outer representatives. Both checks are cyclic. Enumerate the remaining fourteen-transition words with at most an adjacent pair of omitted sites, modulo cyclic shift and reversal. Besides the 24 Hamilton words there are **336** further words.

The bit field over the $2^{14}$ port assignments is computed locally. At site $i$ a visit from $a$ to $b$ contributes just the two incident port triangles, the two representative triangles and the two triangles at the center on those inner edges, restricted to the site. This follows by the same triangulation of the projected path as in LX. Hence only $a,i,b$ and the two port bits matter. The Hamilton lifts supply and cross-check all $14\cdot6\cdot4$ ordered local entries. Contributions of repeated visits add by XOR. Filtering by pair differences is then a Boolean intersection of position masks. The counts concern port assignments, without identifying equivalent signatures.

After the chosen eleven, 16,650 non-Hamilton choices pass separated rank. The necessary five-hexagon distance test leaves 673. For two projections of a candidate use the quotient by the first eight, followed by reduction modulo the four later differences. This leaves dimension four. Generate all local hexagon sets with required count and sum. For their residual spans $U,V$, require
\[
                   |U|\,|V|=16\,|U\cap V|.
\]
Together with the total XOR this is exactly the separated insurance test. Seventy-six candidates pass it on all separated pairs.

All 76 leave rank ten on some adjacent pair. At such a pair the five original remaining positions are compulsory and the sharp price permits only hexagons. Modulo the earlier span the five labels must be one circuit of rank four. Every earlier coloop, meaning a column independent of all the others, must occur in the unique lift of this relation modulo earlier dependencies. Thus the new XOR equals the old XOR modulo the span of earlier noncoloops. Test a pair against the complementary triple in this quotient, requiring five distinct legal hexagons and verifying all dependencies. The preceding 420-cycle check ensures the list of pure hexagons avoiding the other hole is complete. A repeated tail signature cannot be part of a circuit of size five. Sixty-eight fail. The first of the remaining eight gives the successful twelfth above. We do not claim all eight succeed.

**After actually buying that twelfth**, reopen *all 360 words* rather than requiring the new walk to have been a good twelfth. The same [port test](sixtyone/issued_extra.py) gives [812 choices](../artifacts/campaign61/issued_extra.json) at separated rank. Four hexagons must now suffice, leaving sixteen candidates after the distance filter. Replacing the last span factor 16 by 8 in the [exact quotient test](sixtyone/issued_obstruction.py) gives [a failed pair for every one](../artifacts/campaign61/issued_obstruction.json). Every early walk would have to cost 28 to attain $102+22\cdot13=388$. Hence the bound is impossible **for this issued history**. Nothing in that argument rules out replacing earlier decisions and trying 388 again.

## One order even when all disclosures are late

[Eight and eleven fixed](sixtyone/issued_full.py) · [Controls](../artifacts/campaign61/issued_full.json) · [Twelfth fixed](sixtyone/issued_final.py) · [Proposal search](sixtyone/issued_final.cpp) · [Universal 656-step witness](../artifacts/campaign61/issued_final.json)

Keep the 71 fundamental outer cycles of LX. Let $V_i$ be the subspace of their dual spanned by triangle coordinates at $i$. We need a map to sixteen bits injective on each $V_i+V_j$. Its transpose supplies sixteen cycles whose projections meet every demand. Fix the first $k$ coordinates of this map to be the evaluation on the actual $k$ installed walks. Restrict each sum to the kernel of those coordinates. Now it suffices to find a further $16-k$ bits killing **no nonzero vector** of any of the residual spaces. This also explains why a successful separate rank check is far from sufficient.

For each residual space reduce in the old basis. At coordinate $t$ exclude each value obtained by mapping the part below the pivot of every vector with leading position $t$. These forbidden sets are translates of images of earlier subspaces. Backtracking through the choices gives simultaneous completions at $k=8,11$. The original direct enumeration stalled with four bits left at $k=12$, even after raising its trial limit. For the new order form the Boolean union of the nonzero residual vectors. Select a coordinate form from the units and sums of two units hitting a smallest **positive** number of remaining vectors. Delete those vectors, repeat and assign bits in reverse selection order. Each vector has a final active position guaranteed by the form that deleted it. Passing these incidence tests needs no assumption that the coordinate forms span the full original dual. Verify the composed map on the original residual vectors. This succeeded with seed 617, including all 105 pairs.

Keep the early cycles. Select remaining basis elements by their numbers of odd edges or a heuristic adding a charge for disconnected components. Exchange representatives modulo the prefix to improve the joint price with the seventeenth XOR. Physical lengths use actual Euler tours with both directions of every required connector counted. The extra parity need not be a new independent measurement. As in LX, any sixteen of these seventeen span the same subspace.

| Fixed prefix | Greedy basis and parity, realized | Improved realized |
|---|---:|---:|
| Eight | 772 | 764 |
| Eleven, chronological | 714 | 696 |
| Alternate eleventh | 688 | 688 |
| Twelve, chronological | 668 | **656** |

On the last list the lengths after twelve are 62, 60, 64, 66 and 68. The odd-edge sum is 652. The four remaining traversals are paid, and the archive contains every visited vertex. The alternate eleventh above did not yield an equal-cost known-hole continuation in my first search, so it was not used for the chronological claim. These are constructive upper bounds. The prices and exclusion use the old edge and triangular side information and one announced lost walk. Substitutions, aborted walks, mid-walk disclosure and a shortest unconditional installation are separate problems.
