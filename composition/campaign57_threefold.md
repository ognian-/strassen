# Seventy-four sites per menu at eighteen steps

[Prediction](fiftyseven/menuwidth.md) · [Count classes](fiftyseven/allfaces.py) · [Native face solver](fiftyseven/_allfaces.cpp) · [Census](../artifacts/campaign57/allfaces.json) · [Rotating panel](fiftyseven/threefold.py) · [Direct check](fiftyseven/_threefold.cpp) · [Assignment counts](../artifacts/campaign57/threefold.json) · [Tests](../test_composition57_threefold.py)

**Three early messages remain necessary and sufficient.** The three menus are rotations of one list of 74 sites, one below the 75-site allowance. The installer learns the index from the directed counts alone, before learning whether the target is the based walk or the spatial necklace. Each mode receives its own ray reading. The prior [two-message obstruction](campaign55_motionsummary.md#why-one-bit-cannot-suffice) applies to each mode. With one reported copy erasure, duplicating the chosen sites uses 148 copies per panel against the doubled allowance 150. Every compulsory singleton still requires its own surviving representative. No optimum among site counts below 74 is asserted.

## All bounded faces

Generate every balanced word in the steps $(1,0),(0,1),(-1,-1)$. Two words belong to one table exactly when their sorted **spatial directed edges with multiplicities** agree. An additive 32-bit key only locates possible ties. Sort the edges inside every tied bucket and separate distinct tables again. At eighteen steps 2,519 buckets contained accidental ties.

On an ambiguous table, remove the occupied edges from the dual adjacency of elementary triangles and the exterior. Each component other than the one containing the exterior is a bounded face. Pick a representative in each. For the based mode compare the freely reduced signed ray words. For the free mode first cancel opposite ends, then take the least cyclic rotation. Compare only pairs with different target necklaces. The placement inside a face does not affect the separation test by the [face criterion](campaign55_motionsummary.md#an-exact-test-for-any-size).

First test deleting each face alone. For the remaining faces, if deleting all of them is harmless every subset is harmless. Otherwise enumerate nonempty submasks in increasing integer order, skipping supersets of earlier failures. This finds every minimal deletion causing confusion. For each such deletion its union of cells must be hit. One menu succeeds exactly when it meets all these obligations. A single deleted face can contain many sites.

| $n$ | Walks | Tables | Based ambiguous | Based without a required single site | Free ambiguous | Free without a required single site |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 1,680 | 1,076 | 416 | 0 | 128 | 0 |
| 4 | 34,650 | 16,641 | 8,223 | 657 | 4,494 | 0 |
| 5 | 756,756 | 269,364 | 153,318 | 15,534 | 102,216 | 0 |
| 6 | 17,153,136 | 4,498,216 | 2,821,108 | 280,245 | 2,107,075 | **19,710** |

The census summary fields are number of ambiguous tables, walks in them, target classes in them, tables with a singleton requirement, with any larger requirement, with only larger requirements, largest table, most faces and subset tests. The singleton histogram also records zero for based-ambiguous tables with no free ambiguity. The two remaining histograms count faces and cells in each minimal obligation.

## The full replay

The search first merged the required single sites across the two modes at each table. It tried individual site exchanges with extra weight on repeatedly unserved demands, starting with three rotated panels. A rotation carries $(x,y)$ to $(-y,x-y)$. The resulting trial at 74 cleared every larger obligation too. Searches at 73 left unresolved demands. That search outcome supplies no negative certificate.

To verify the positive claim the second program [rebuilds the whole population](fiftyseven/_threefold.cpp) and filters the actual signed ray data at each listed panel directly. It does not call the face test. For each table it stops at the first panel where every collision in either mode has equal targets in that mode. With the [numbering by centroids](liv_pilot/punctures.py), the complete installation and counts are in the [archive](../artifacts/campaign57/threefold.json).

| Disclosure | First menu | Second | Third | Unserved |
| --- | ---: | ---: | ---: | ---: |
| Based, walks | 12,759,084 | 3,015,804 | 1,378,248 | 0 |
| Free, walks | 12,766,920 | 3,008,184 | 1,378,032 | 0 |
| Joint, walks | 12,759,084 | 3,015,804 | 1,378,248 | 0 |
| Joint, tables | 3,726,270 | 503,000 | 268,946 | 0 |

The first based success also works for the free mode on every table here. The first free success precedes the joint choice on 3,742 tables. The direct computation tried 3,862,000 menu indices on the ambiguous classes. Its longest inspected reduced word had 111 letters.

[Three large returns](campaign57_scaledlag.md) explain how the new class without compulsory sites can persist for every larger size. Their orientation and mark prices can be solved at once by geometry and by a calibrated clock.
