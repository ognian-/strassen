# LVII · The equality that comes back to the wrong class

[Question](fiftyseven/turncolour.md) · [LV finite spiral](campaign55_turnboard.md) · [LVI distant turns](campaign56_turnrepair.md) · [Independent pairs](campaign57_aheadsplit.md)

Consider gluing the four actual turns of the finite board by transporting an optimal 38-colour local partition. Require equal labels inside each inherited class. A **release** buys permission to change the label at one site, across every window containing that site. The site stays present and every original conflict stays in force. Across classes any assignment is allowed.

| Allowed releases | Minimum number of names on the four windows |
|---:|---:|
| 0 or 1 | Infeasible at every width |
| 2 | 39 |
| 3 | 39 |

There are two different mechanisms. One pair of classes meeting at the southeast seam contains a conflicting pair. The other obstruction takes a round trip through **all four** partitions.

## The physical windows

Use the zero-based indices of the [625-site board](fiftyfive/_turnboard.json). Two destinations conflict if there is a strictly earlier common centre for a jump of four. Keep all physical centres. Take the 78 positive entries of `dual` on `joint_sites` and restrict `support_names` to them. Rotate by zero, one, two or three positive quarter-turns, numbering the windows $0,1,2,3$.

The first three preserve all the original edges. On the fourth, rigid rotation loses 45. Translating that window by $(0,1)$ leaves just three lost edges, from local index 17 to 36, 56 and 68. Drop the unit of weight at 17 from this window's test. Every retained conflict in the source is now present. The original names are proper on each resulting window, **including any new edges**. Their weights are $189,189,189,188$ with independent allowance five, proving each local price exactly 38. The four successive overlaps have sizes $6,6,4,7$. Their union has 288 sites and 11,439 edges. The fourth-window change is local to this test. Site 178 at that shifted index still appears in window zero.

## The two failures of descent

All numbers below are physical board indices. Write $\sim_i$ for equality required by the inherited name in window $i$. First,
$$
 454\sim_3 177\sim_0 466,
$$
but 454 and 466 conflict. At least one release must meet $L=\{454,177,466\}$. Now follow
$$
 178\sim_0 192\sim_1 206\sim_2 220\sim_3 234\sim_0 393.
$$
Also $192\sim_0 560$ and $234\sim_0 467$. The resulting class has four internal conflicts,
$$
 (178,234),\quad (192,393),\quad(393,560),\quad(467,560).
$$
The [replay](fiftyseven/turnglue.py) computes the complete equality closure and finds exactly these five conflicts in two disjoint classes.

With a budget of at most three, a release must meet $C=\{192,206,220,234\}$. Otherwise the four middle sites stay equal, requiring release of 178, 393 and one of 467 and 560 in addition to the earlier expense on $L$. This proves that two are necessary for feasibility and restricts every two- or three-site repair to one of twelve starting pairs.

## Why an extra name is compulsory even after three releases

Contract each connected component of the remaining equalities. Put an edge between two blocks whenever any original edge joins their members. Every clique in this graph forces distinct names. At all twelve pairs there is a clique of 39. The choice $\{454,234\}$ even has one of 40. Releasing $\{177,206\}$ and using the supplied 39-colour table on the 133 resulting blocks attains the best two-release price. The [test](../test_composition57_turnglue.py) rebuilds the components as an independent graph search and checks the table on the original lists of centres.

For a third site there are $12\cdot286=3432$ indexed cases, with possible repetition of triples. A release refines just its previous block. The [archive](../artifacts/campaign57/turnglue.json) accounts for every case.

| Proof of the obstruction | Cases |
|---|---:|
| Chosen clique remains intact | 2,313 |
| A part of the split block still meets all other blocks of the clique | 1,067 |
| A fresh clique of at least 39 | 48 |
| Reimposition by both palettes | 4 |

For the last four the releases are 177, one of 206 and 220 and one of 165 and 179. In each of windows 0 and 3 the remainders of the 38 original classes still form a clique of blocks. Site 177 is adjacent to 37 of them. At width 38 it must therefore take the name of the remaining block, containing 466 in window zero and 454 in window three. This would identify two adjacent sites. No failure of a search for a colouring is needed in this argument.

This also gives a way to strengthen memory lower bounds. A released equality in a cover problem can be forced again by the scarcity of names. A detector that reports only the existence of two individually compatible repairs misses this obstruction. Conversely the four-window calculation can use the same test as a search reduction, identifying an orbit that is forced at the requested width before branching on any of its labels.

## Wider searches

The original 42-name assignment still supplies the finite single-letter ceiling. A search deleting an ordinary colour and making temporary prohibitions on undoing a reassignment left six conflicting edges. Recombining partitions lowered that to five. A separate partial-colouring search left six unassigned sites. Trying to pay for 41-colour partial solutions jointly produced no verified improvement. The best two-, three- and four-fold attempts with $42k-1$ labels left six, six and eight conflicting pairs. These are exploratory search outcomes. The gluing lower bound applies only with the stated inherited equalities and release budget.

For an independent check on the whole spiral I fixed the LV exterior and recomputed admissible names for each interior destination from every physical later list meeting the patch. The lists include exterior destinations when their centre is inside. Every centre capable of seeing an interior destination is earlier, so lies in the patch. At jump three, trials at 27 names still left conflicts. At jump four the target 43 remained open, and even with 44 names the best recombined assignments on patch radii 10 and 14 had two conflicting pairs. The unrestricted whole-spiral intervals are still 26–28 and 40–45. The two-jump increasing code was [replayed separately](campaign57_signedcover.md).
