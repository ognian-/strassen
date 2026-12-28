# One lost reading moves the disclosure deadline

[Question](fiftyseven/journey.md) · [Lossless control](campaign56_highroute.md) · [Enumeration](fiftyseven/_calendar.cpp) · [Integer certificates](fiftyseven/warning.py) · [Repairs](fiftyseven/adaptive.py) · [Reading costs](fiftyseven/readprices.py) · [Tests](../test_composition57_warning.py)

Start on sixteen sites at cap thirteen. A crossing costs one swap, changes one eight-label window up to complement and supplies its row. Require integral recovery of the thirty visible coordinates. Dates here start at **one**, while stored array indices and crossing positions start at zero. Unless stated otherwise, purchase one reading per swap and lose at most one. A price includes all swaps on the branch that costs most. A branch may stop as soon as it has enough. An admissible response after date $j$ must share all its first $j$ swaps with the no-loss word. A response just before it shares only $j-1$.

| Information | Required dates | Exact swaps |
|---|---|---:|
| Public loss chosen at the outset | Each of 1 through 32 | 33 |
| Public loss chosen at the outset | 33 | 34 |
| Warn just before the crossing | Unknown, 1 through 32 | 33 |
| Notify just after the crossing | Unknown, 1 through 26 | 33 |
| Notify just after the crossing | Unknown, 1 through 27 or any larger initial interval | 34 |
| Tell only after 33 moves, then allow one tailored last move | Any, including the last move | 34 fails |
| No notice, or notice only after 33 | Any, including the last move | 35 |

The price for a public later loss beyond 33 is 33 if early stopping is allowed. At 33 losing the last reading forces a complete answer by 32 on any 33-move solution, impossible by [LVI](campaign56_highroute.md). A 34-move witness exists. For dates 1 and 32 the same entire 33-move word works, since the first answer is always zero. The public 32 and 33 words saved here agree through swap 32. The 33-move word ends by crossing 13. The 34-move one inserts crossing 4 just before that. This is a distinction between the last date in the old record and the last date of the improved record. At caps twelve and fourteen a common unit basis works for both lossless clients in 34 and 32 swaps respectively.

## Lower bounds using movable time labels

Use [the LVI search](fiftysix/_highroute.cpp) in binary mode 14. Full integer generation implies binary rank 30. There is no binary solution with 32 movements at this cap. Thus every binary solution of length 33 first succeeds at its final step. The search visits 136,906,319 nodes and emits 94,731 representatives, all with at least one unused crossing for the physical wall. It normalizes the first edge to zero. Recovered actions and words are always checked on the actual line. Rotation of the labels and positions preserves the model. The cap applies throughout.

An event in a word depends on all earlier uses of the same, adjacent or opposite edge. Otherwise the movements commute, preserve each other's readings and preserve each other's increment in height. Any admissible physical word occurs as a linear extension of one of these partial orders, followed by placement of the wall. The LVI traversal omits a word only by sliding an earlier tried edge through legal squares, checking every intermediate height. For the upper search on possible deadlines it suffices to admit **all** linear extensions that respect the cap. This also handles two legal orderings between which an illegal intermediate square prevents a direct slide.

Over a field, dropping event $j$ preserves full generation exactly when some linear relation has nonzero $j$-coordinate. The union of the supports of a relation basis suffices. For a second obstruction eliminate also over the field of three elements, keeping the intersection of droppable positions and requiring full rank in both fields. This leaves 89,946 representatives. Neither field by itself certifies integer success. The [data](../artifacts/campaign57/warning.json) distinguish the two filters.

Move forward through the no-loss prefix. Track each compatible representative with its consumed ideal, the allowed physical walls and the walls on which responses to **all earlier** losses already exist. At a next move, test whether the corresponding occurrence can be dropped on a compatible branch with a legal completion. Recursively peel minimal events there, suppressing ascents at the cap. With late notice restrict this test to the edge actually chosen. With early notice take the union over all next edges. Then intersect with the walls possible for the continuing no-loss prefix and descend. At the first position normalizing the response as well is safe because the first observation is zero in every case.

One compatible representative and its ideal suffice as a key for merging prefixes. Any two orderings of the ideal differ only by switches of independent letters as abstract words. In another representative every test of prefix compatibility depends just on the orders of the dependent letters and on their counts. Thus the compatible ideals coincide there as well. The height is the sum of the increments in the ideal, and the remaining extensions from that height coincide. Retain the union of walls already served. Previous obligations have each been discharged on their own response branch. This argument would fail if responses to different losses had to share a later decision.

| Filter | Last date for notice afterwards | Last date for warning before |
|---|---:|---:|
| Binary | 29 | 32 |
| Binary and ternary | 26 | 32 |
| Verified integer policies | 26 | 32 |

The binary policy fails on date 27. The [suffix checker](fiftyseven/_crossing.cpp) finds only two representative binary repairs after that prefix, and both leave the same index-three defect. The [certificate](../artifacts/campaign57/adaptive.json) gives an explicit annihilator on each. Arithmetic here changes a **time** by three swaps.

## A constructive adaptive policy and the limit of late repairs

For 33 moves the archive supplies the entire no-loss history and all 26 or 32 forks in the table, checked with an integer unit minor or a column Hermite calculation. For the 34-move upper bound change the no-loss continuation after move 23 to

$$14,\ 13,\ 5,\ 4,\ 5,\ 6,\ 5,\ 4,\ 12,\ 5.$$

Reuse the first 23 responses. For each of the ten remaining dates there is now a valid response by 34 with no prior departure. If nothing fails, stop after 33. A possible date 34 never threatens a response since the one loss has already occurred. The exploratory [reverse traversal](fiftyseven/_adapt.cpp) found the candidate by peeling maximal occurrences and asking if an erased occurrence admitted an affordable suffix. Its candidate list is only a way to find the witness. The proof checks each branch directly.

For comparison suppose nothing can change until all first 33 actions are over. A 34-move policy that works even if date 34 fails must already have full rank at 33 on the no-warning path. Test each such representative, all eligible walls and each possible last query. A new row has an expression in the old basis. Its support can be joined to the old relation supports to give the positions protected by this query. Even taking the union over all legal last queries at a **fixed** wall protects at most 32 of 33 positions modulo two. Hence delaying disclosure to this point costs a further swap.

If the final query must itself be fixed, zero of 527,271 representative extensions protects all positions. Trying ordered pairs yields 28 binary hits in 8,436,336 trials. These are counts of representatives and edge choices, with seams tested for existence. Two extra moves from a full basis always protect the two new dates themselves. For the old dates use both new supports. One passing word gives the identity Hermite form on deletion of **each of 35** dates. Its 33-move prefix is itself an integral solution. This proves 35 and gives a common schedule with at most one excess swap for all three clients at every disclosure time through 32.

## Trading swaps for paid readings

Now allow repeating the measurement at a visited date for a second fee. Only one **reading** can be lost. Two readings at one date would not protect against erasing the entire date. At a fixed support pay once for each active date and once more for every date whose deletion fails. Necessity follows by losing that singleton, sufficiency by checking all single losses. There is no gain in a third copy.

On any minimum 33-move word at most 32 rows are nonzero. A 30-element support costs 60 if it works at all. For supports of size 31 or 32 enumerate the full live set and every possibly dispensable one-element omission. Filter by counting relations supported there. In a field of $q$ elements a set of size $j$ has rank 30 exactly when the count is $q^{j-30}$. The complete words have just 8 and 27 relations over the two fields. Any row that needs a duplicate over either field also needs one over the integers. This proves a lower bound of **48 readings**. An actual 31-date plan with 17 repeats attains it. The binary filter has sixteen minimum representative purchases. Its first candidate costs 49 integrally. The ternary refinement leaves eight candidate purchases at the bound.

For a fixed full integer matrix $H$ with rows at the live dates, let $K$ be a basis of the integral relations. The rows outside a set $R$ still generate exactly when $K$ projects onto $\mathbb Z^R$. Indeed, eliminating a coefficient on $R$ from any expression requires a relation with that prescribed coordinate vector. Conversely eliminating the standard unit vectors suffices. Compute $K$ from a unit basis or a Smith transformation, test the gcd of maximal minors of the projection, and enumerate all successful omissions by increasing size. This works even if no individual minor is a unit. The [complete sublists](../artifacts/campaign57/readprices.json) compare preserving the first unit basis with unrestricted selection.

| Physical path | Nonzero dates | Number of unit bases | Least readings with repeats | Without repeats |
|---|---:|---:|---:|---:|
| Earlier cap-thirteen integral word | 31 | 2 | 60 | impossible |
| New 33-move word | 31 | 14 | 48 | impossible |
| Protected 35-move word | 33 | 617 | 32 | 32 |
| Control at twelve | 31 | 2 | 60 | impossible |
| Control at fourteen | 30 | 1 | 60 | impossible |

Keeping the indicated unit basis *on each of these words* costs no extra. Keeping the original route instead of selecting the new one costs twelve readings at equal travel. On the protected word all 33 single omissions still generate. A best 31-date generating subset needs seven repeats. The 32 reading result prices this particular word. Other 35-move words would need separate exclusions to rule out 31 readings.
