# What needs a permanent address?

[Movement](campaign60_movement.md) · [Predictions](sixty/movement.md) · [Earlier lower bound](campaign59_coded.md#closing-the-unrestricted-stock-problem) · [Replay tests](../test_composition60_movement_stock.py)

## A stock of nineteen without 1423

[Builder](sixty/movement_stock.py) · [All trees and projected inputs](../artifacts/campaign60/movement_stock.json)

Address **1423 is avoidable** at the optimum. Start from LVII, remove 296 and 1423, then install 310 and 1131. The complete stock is

    310 460 487 629 652 764 777 813 894 1061 1131 1137 1223 1242 1325 1341 1419 1424 1425

The 18-address argument used the fact that the exceptional 408 units of 1423 were necessary under a budget leaving sixteen placements besides 1341 and 1425. One more position breaks the implication. To find the exchange, freeze seventeen of the old addresses and subtract their contribution from each distance requirement. A remaining demand two must contain both new addresses. Branch on all unused addresses in a smallest positive mask and require the second to meet every positive residual. Keep the two hard-receipt set hits as extra constraints. **Distances and hits are only filters.**

Regenerate all 4,214 signatures of the 492 original source and answer cells and the 26,395 distance masks. For each of 650 ambiguous tickets use a depth-five tree on the installed addresses, forbidding reuse along a path. An unchanged original answer leaves one possible later lie. A one-bit error in it spends that lie. Follow every legal branch. For the new stock 299, 128, 55, 85 and 83 trees have maximum depths one through five respectively in this construction. The archive keeps all trees and the projections of the raw roots on this stock, so a separate verifier can reconstruct tickets from the joint panel and follow each path without the search.

The two earlier successes pass again. The failed control still passes the hard pilot yet fails exactly at 36 and 2,147,483,684. The two distinct LIX hard trees still attain 2,273 on the original dual charge. The fractional total $5813/325$ covers the distances and dominates a $234,65,13,13$ mixture of valid hard policies over denominator 325. None of these pilot checks substitutes for full integral coverage.

Extra witnesses narrow the universal-address question further.

| From | Remove | Insert |
|---|---|---|
| LIX | 460 | 506 |
| LIX | 487 | 320 |
| LVII | 629 and 1061 | 1075 and 1240 |

Each passes all tickets. Intersecting these six successful stocks leaves **1341, 1424, 1425**. The first and last are forced by the exact demand of two on their pair. This prompts two separate questions. Can 1424 disappear? Can it disappear *together with 1423*?

## A compulsory alternative at nineteen

[Conditional games](sixty/movement_double.cpp) · [Proof and witnesses](sixty/movement_double.py) · [Game ledger](../artifacts/campaign60/movement_double_games.json) · [Prices and branch counts](../artifacts/campaign60/movement_double_prices.json) · [Both sets of 650 trees](../artifacts/campaign60/movement_double_policies.json) · [Tests](../test_composition60_movement_double.py)

**Exactly 1341 and 1425 are individually compulsory at the minimum. Every minimum stock also contains 1423 or 1424. Excluding both costs exactly one additional address.** The larger stock still uses only five supplemental questions per ticket. All three possibilities for the two indicated addresses occur at nineteen, subject to the disjunction.

First delete 1424. Consider the [earlier compulsory hits](campaign59_coded.md#closing-the-unrestricted-stock-problem) $A=\{281,462,629,1046,1171,1184,1198,1212,1226,1240,1254,1268\}$ and $B=\{1418,1419,1420,1421,1426,1427,1428,1429\}$. The single loss has silently increased a demand on a *different* collection.

> Without 1424 the hard ticket 4,294,983,684 needs **at least two hits on $B$**. With all other addresses available, **every** pair in $B$ works.

To check the lower bound offer one named member and all 1,660 addresses outside $B$ and 1424. Record the clean and spent histories as two disjoint masks on 52 rows. A reply retains the consistent histories, adds inconsistent clean histories to the spent set and discards inconsistent spent histories. At depth $d$ remaining, a label with any clean history needs at least $d+1$ leaves, one with only spent histories needs at least one. Indeed for a fixed clean history either keep all answers truthful or spend the lie at any one of the $d$ questions after padding shorter paths to full depth. Distinct labels cannot share the resulting leaves. Prune when the sum exceeds $2^d$.

Each of the eight problems fails at depth five after 5,857 expanded calls. The search branches on an unused representative of each current nonconstant truth partition up to reversal. Equal partitions can exchange physical names in all later questions and reverse reply polarities where needed, since the current row set can only shrink. A constant question can be omitted by keeping its truthful branch. These reductions preserve feasibility. The final check kept all physical copies, dropping the earlier three-copy limit. The pair witnesses are explicit policy trees with the terminal labels checked on every possible remaining lie.

### Finding a working stock

Fix 1341 and 1425, remove 1424 and impose the updated demands on $A,B$. Subtract the fixed hits from each requirement, delete fixed and forbidden addresses, keep positive requirements and take the largest demand per equal mask. This gives 15,777 rows. Thirty integer weights on these rows give weighted demand 5,920 and maximum contribution 360 per remaining address. Fractional weights in units of $1/36$ attain $5920/360=148/9$ positions on the residual rows. Thus seventeen integral positions have a margin of 200 in these prices. These fractional optima concern just distances and the two demand rows.

A first integral completion again failed *precisely* at the LIX control tickets 36 and 2,147,483,684. Exchanging 925 and 1209 for 938 and 1265 repairs both and keeps all other tickets. The resulting stock omits 1424 and has the two $B$ positions 1428 and 1429.

    460 487 647 756 778 894 938 1061 1243 1265 1268 1341 1367 1423 1425 1428 1429 1451 1647

Its maximum depths one through five occur on 221, 174, 107, 83 and 65 tickets. Intersecting this stock with the six earlier ones leaves just the two individually compulsory addresses. In the reverse direction, the 1423-free example above retains 1424 and uses only one $B$ member, 1419.

### Excluding both

Delete 1423 as well and rebuild the residual rows. The twenty new weights give demand 200 with a per-position cap of twelve. A fractional cover in units of $1/24$ attains $50/3$. With seventeen positions, four units of slack remain. For an exact integral test include five more residual rows at zero price, numbered 46, 1069, 1217, 1262 and 1541 from zero in order of increasing mask size, decreasing demand and then increasing mask integer. The [ledger](../artifacts/campaign60/movement_double_prices.json) gives all 25 masks directly. The five extra rows impose genuine requirements.

When $k$ slots remain with unsatisfied demands $d_i$ and prices $w_i$, let $h=12k-\sum_i w_i d_i$. A candidate with charge $c$ on rows still needing at least one hit would change $h$ to $h-12+c$. Discard it when this is negative. The slack and the charge can only fall as new positions are taken, making the discard permanent. Initially this leaves 465 addresses in 99 different patterns on the chosen 25 rows. Keep their multiplicities.

Take a positive row having fewest available patterns. If too few copies remain for any row or fewer positions than required remain, reject. Otherwise branch on the first pattern used to serve the chosen row. Remove earlier contributing patterns and consume one copy of this one. Update every demand it serves. This covers all possible sets because the selected positions can be chosen in any order. The search rejects all branches in 17,355 calls. The forecast of a fractional margin was correct, but it does not produce an integral cover. The earlier global size bound and this conditional obstruction give at least twenty when excluding both positions.

For attainment exchange **1423 for 294 and 1065** in the displayed 1424-free stock. The resulting twenty positions give maximum depths one through five on 187, 188, 124, 78 and 73 tickets. Every path still obeys the no-repeat rule. Thus the price of removing this pair is paid in installation alone.

The search guidance used floating-point prices followed by exact subset tests. Only the integer inequalities, game recursion and replays enter the claims. Earlier cut attempts used more unpriced rows. The final five suffice for this proof. Their minimality is open.

The next deletion test is to forbid a member of $B$ *after* learning whether the installed stock used 1424. A single fixed certificate for every such outage is stronger than one stock per outage. Compare with [early swap advice](campaign60_movement_search.md) by demanding a common prefix of questions before the unavailable address is known. In return, apply the proof above to a failed repair, increasing the required hits on remaining moves before rerunning a price calculation.

## Paying to change the grouping

[Implementation](sixty/movement_tape.py) · [Charges](../artifacts/campaign60/movement_tape.json) · [Labelled control](campaign59_coded.md#3-paying-for-the-next-tape)

On the 11-tip tape keep all 126 labelled partitions of the receiver and probe sides with sizes six and five, tips zero and one on the receiver. Store the complete topologies in their recursive split order. The score of a join depends only on the two profiles, each consisting of the six possible-root-state sets and the accumulated cost. Write the two binary indicators of each set as two six-bit masks. On joining take intersections and, wherever empty, supply both states and add one to the cost. The grouped table is indexed by the **current** probe and receiver profiles in the partition. Each has a list of *all* original addresses. A tie expands into the Cartesian product of both lists.

For a changed tip in a partition invalidate each subtree whose mask contains it. Rebuild only this side in the same topology order, grouping it anew. Look up the two current profiles together in the previous score table. On a miss perform the full join. Copy the score into the next table regardless of origin. A profile represented by new addresses may still hit. No old-and-new profile pairs survive as permanent keys.

| Edit | Grouped cells | Hits | Labelled ties | Full maintained bill | Cold grouped | Catalog with deletion | Catalog in place |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initial | 316,772 | 0 | 405,164 | 2,955,203 | 2,638,431 | 2,638,431 | 2,638,431 |
| 0,0 | 259,980 | 162,582 | 276,739 | 3,110,790 | 2,255,165 | 2,436,640 | 2,108,914 |
| 1,1 | 226,368 | 119,961 | 356,183 | 2,974,889 | 2,202,323 | 2,382,134 | 2,054,408 |
| 0,2 | 294,043 | 168,037 | 195,205 | 3,128,211 | 2,303,219 | 2,481,794 | 2,154,068 |
| 2,3 | 337,509 | 133,265 | 356,821 | 3,166,971 | 2,654,122 | 2,331,175 | 2,165,009 |

The fourth flip is a prospective transfer. It edits the receiver in 56 partitions and the probe in 70, changing 8,942 of 13,230 minima. The first three reproduce the original changes and tied label counts. The middle flip had cost 96,801 above 12,502,350 fresh labelled joins in the old scan contract. Even keeping all grouped scores wins against those joins alone.

**It is cheaper still to forget the scores.** Here are the precise operation units. Dictionary operations have unit tariff, with no machine timing interpretation.

* For topology construction count each split, internal join, stored profile including leaves, invalidation test and deleted profile. Each partition has its own memoized subtrees. Each side pays one grouping lookup and address insertion per top-level topology, one creation per distinct group and removal of every obsolete group header and list member.
* For scores count every old lookup when installed, fallback join, new score write and old score removal. Charge two comparisons and one scratch write per candidate, enough even for ties. Add one visit per expanded tied list per probe label, one write per output pair and one minimum per probe label.
* Retaining just the catalogs removes the old score reads, writes and removals and adds one join per former hit. A cold grouped answer rebuilds both catalogs and charges no deletions. The number of subtrees, splits and joins depends only on the sizes. The number of created headers is the actual current count.
* With fixed topology addresses one can overwrite the changed profiles and membership links. Store one next-address cell per labelled topology and a head per profile. Reset the old heads and relink every changed-side address in the new groups. Charge every new profile write and membership insertion as before. No separate deletion touches those same cells. This removes exactly 208,656 plus 119,070 extra touches from each of the first three catalog bills. The last two columns are implementation cost deductions on the same recorded operations. The Python verifier uses disposable containers.

The cold grouped alternative beats the catalog with explicit deletion three times, reversing the comparison with the labelled baseline. In place, the catalog wins on every edit. This experiment separates three reusable objects, the split order, the current groups and the cached values. It prices no updates to external topology numbering and assumes an answer is requested after each edit.

Return to the [smooth controller](campaign60_movement_walk.md) with the same test. A label change preserving the entire pilot trace may also preserve intermediate trials. Pay to remap the addresses before keeping the trial outcomes. In the reverse direction use the new stock witnesses to target a maintained service where several legal replacements yield the same minimum and customer names can change. Try charging the announced edit, two-side invalidation and retaining just one representative before requiring every tied answer on a later date.
