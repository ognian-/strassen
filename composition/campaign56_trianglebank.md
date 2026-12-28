# Three menus at fifteen steps and the limit of compulsory triangles

[Prior prediction](fiftysix/sensor_plan.md) · [General bounds](campaign56_sectorgap.md) · [Panels](fiftysix/trianglebank.py) · [Native checker](fiftysix/_trianglebank.c) · [Counts and witnesses](../artifacts/campaign56/trianglebank.json) · [Direct reconstructions](../test_composition56_trianglebank.py)

At fifteen steps **three early messages suffice for marked recovery**. This disproves the forecast. They are necessary by the [connected triangle argument](campaign55_motionsummary.md#why-one-bit-cannot-suffice). The very same menus meet **every simultaneous compulsory triangle demand** on both marked and free walks, yet fail to recover the cycle on count classes containing **4,368 walks**. Thus even the full hypergraph of forced single cells misses a genuine obstruction.

## Deleting a cell becomes deleting three letters

Use the full triangular lattice inside $H_n$ with every triangular face punctured except $F$. This space retracts onto the edge graph together with the filled triangular disk $F$. Retract each punctured triangle towards its boundary, fixing that boundary, and retract the exterior onto the outside boundary. Contracting the remaining disk to one vertex gives a homotopy-equivalent graph, since the disk is a contractible subcomplex. If the origin was in the disk the quotient takes it to that vertex and the induced map on based loops still gives an isomorphism.

Each original walk has a word in **spatial edge names**. Delete all uses of the three edges bounding $F$. All remaining edges keep distinct names, including those now parallel. The result is already reduced in the quotient graph because each edge is used only in its assigned direction. Equality of based words, or equality of their cyclic rotations for free loops, is therefore equivalent to equality after forgetting exactly this cell. The empty word is allowed. Check this only where the three edges of $F$ are present. Otherwise $F$ is joined through an unused edge to another punctured face or to the exterior, and its own puncture adds nothing. [LV's bounded-face argument](campaign55_motionsummary.md#an-exact-test-for-any-size) justifies the latter step. No cell outside the inner hexagon is compulsory because the entire inner panel suffices.

This calculation gives a cheap exact test of **each single-cell demand**. For several omitted cells with shared edges the quotient can change. In particular a selector still has to meet every larger face obligation. We replay the actual projected signed rays jointly on each chosen menu, with cyclic cancellation and rotation normalization for the free test. No equality of low-order coefficients is used.

## Replays

An input has $n$ copies of each of $E,N,D$ from the origin. Group by the sorted spatial edge list, preserving multiplicities. Assign a whole group to the first public menu that separates its targets. The selector may use the counts alone. The following entries are frequencies over marked histories in the order of the stored menus.

| Steps | Histories | Count classes | Ambiguous based / free classes | Classes forcing a cell based / free |
| ---: | ---: | ---: | ---: | ---: |
| 9 | 1,680 | 1,076 | 416 / 128 | 416 / 128 |
| 12 | 34,650 | 16,641 | 8,223 / 4,494 | 7,566 / 4,494 |
| 15 | 756,756 | 269,364 | 153,318 / 102,216 | 137,784 / 102,216 |

The old [nine-step](campaign55_motionsummary.md) and [twelve-step](campaign55_motionlarger.md) menus give the same assignments in the new native enumeration. The twelve-step free graph rebuilt by triangle deletion still eliminates all 15,987 residual triples in the private-neighborhood lower bound. Three messages fail first at nine steps in the $n\ge3$ regime, work at twelve for marked readings, and fail there for cycles. Consequently the three-message test cannot be extrapolated monotonically from the smallest size.

At fifteen steps the new based panels contain 48 sites each. They serve 477,815, 25,355 and 253,586 histories. Under cyclic observation the same panels serve 482,111, 9,018 and 261,259, with 4,368 histories still ambiguous. To construct the marked witness, start with wide sector panels and a central panel, then trade one site for another, scoring each exchange by the newly satisfied and newly violated simultaneous sets of compulsory sites. Occasional exchanges away from the best score helped leave local minima. The resulting three panels are stored in the [original one-based numbering](liv_pilot/punctures.py). Only their direct replay, independent of the search trajectory, is used as evidence.

A constrained fourth-menu experiment also reverses the apparent ordering. Retain the three broad sector menus of [LV](campaign55_motionlarger.md#twelve-steps), rescaled to radius four. The remaining based requests force 54 different sites, exceeding the cap of 48 for any single fourth menu. The remaining cyclic requests can in fact be served. Add the entire radius-three core except the two end triangles of its third strip in each sector. The four cyclic assignments are 360,402, 123,617, 108,538 and 164,199. The 54-site obstruction fixes the first three sector menus, so it is fully compatible with the new three-message marked solution.

## The first hidden face

Among the 1,457 failed cyclic count tables for the three marked menus, the first in the checker's edge order has exactly two walks,
$$
 \texttt{DDDDNNEEDNENNEE},\qquad\texttt{DDDNEDDNNEENNEE}.
$$
The three bounded faces, in site numbers, are
$$
 A=\{126,127,128,129\},\qquad B=\{130\},\qquad C=\{135,136,137\}.
$$
Direct rays distinguish the two cycles exactly when **all three faces** are punctured. In particular 130 is the only compulsory individual site. The three marked menus hit $A$, $B,C$ and $A,B$ respectively. Even knowing both whole-face alternatives and their intersections with the individual menus fails if they are checked separately. No one menu supplies all three here. The test reconstructs the edge table, enumerates its Euler paths and rechecks every single deletion in the full 150-site panel. It also checks the stored obstruction to keeping the three old sector menus. The native enumeration uses the system C99 compiler, with temporary files outside the checkout.

The follow-up search on the [shared installation](campaign56_jointreader.md) was prompted by this failure. A first successful triple on the marked instance imposes no restriction on the other possible choices of all three menus.
