# One hidden suffix, three extra coordinates and a moving component

[Prediction](fiftysix/decision_plan.md) · [LV receiver](campaign55_blindsuffix.md) · [Generator](fiftysix/threebanks.py) · [Full column assignments](../artifacts/campaign56/threebanks.json) · [Signed replay](../test_composition56_threebanks.py)

With two writes per suffix column and one known loss, a single encoder still serves **all 21 receiver menus** of a given suffix length at dimension $k+3$, with worst reading **exactly $\lceil k/3\rceil$**. There are also optimal encoders whose components cannot fit fixed banks of that size. At one letter even the vertex partitions on *largest* lists can vary.

| Length | Columns | Distinct lists | Largest $k$ | Rows | Sharp reads | Coefficient and loss pairs | Total reads fixed | Total reads changed |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 32 | 703 | 16 | 19 | 6 | 2,611,056 | 2,918,213 | 2,917,433 |
| 2 | 528 | 5,207 | 156 | 159 | 52 | 21,743,568 | 33,813,527 | 33,813,527 |
| 3 | 5,984 | 3,119 | 1,092 | 1,095 | 364 | 137,602,080 | 543,811,697 | 543,817,188 |

The last three columns use all occurrences of receiver lists, including repeats. They price one demanded coefficient with arbitrary integral input supported on the receiver list. In each case take the smaller signed cut when the lost vertex lies outside the tree. Repeated reads across separate demands are charged separately. No optimality claim concerns those totals.

## Lower bound and simultaneous construction

On any list the integral inverse must survive every one-row deletion. Thus both writes on each column have odd weight. Modulo two they give independent two-endpoint edges, hence a forest. On a largest list there are three components including isolated vertices. A largest tree has at least $\lceil k/3\rceil$ edges. Erase a leaf and request its one incident edge. Every binary functional zero at the erased location must then be one on the rest of that tree, by the edge equations. This is also a lower bound for integer read support.

First allocate each suffix to one of three banks with edge limits $(6,5,5)$, $(52,52,52)$ or $(364,364,364)$ respectively. Greedily insert the most constrained suffixes first. For each affected list charge the excess of current load over its proportional share, weighted by the inverse fourth power of one plus that list's unused room in a largest list. Then move a suffix out of an overloaded bank on a violated list, minimizing total remaining overload. This found the first split in 31 repairs and the other two directly. A trial at the alternative split $(6,6,4)$ gave no witness in the initial seed search. No infeasibility conclusion follows.

For each bank choose one more vertex than its limit and apply the [LV simultaneous forest construction](campaign55_blindsuffix.md#finding-and-checking-the-simultaneous-forests). Edge $(a,b)$ writes $-1,+1$ on those vertices. In each actual receiver list each edge must be the sole crossing of its subtree cut. If one side contains the lost vertex take the other. The signed sum on that side recovers exactly the desired coefficient. The verifier checks the crossing identity and integer sign on every such cut and counts every loss. The independent replay erases actual vertices and solves by leaf removal. Either decoding rule survives deleting additional columns from a list.

## A bank partition need not survive the union of lists

Now change one edge in the complete encoder and repeat the entire check.

| Length | Packed suffix | New edge | Distinct affected lists | Largest affected list | Component sizes on the union of all lists |
| ---: | ---: | --- | ---: | ---: | --- |
| 1 | 1 | $(7,16)$ | 10 | 16 | $7,12$ |
| 2 | 66 | $(0,108)$ | 28 | 36 | $106,53$ |
| 3 | 29,761 | $(50,365)$ | 17 | 351 | $730,365$ |

If there were any fixed partition with each bank containing at most $1+\lceil k/3\rceil$ vertices and both ends of each edge in one bank, every component on this union would fit one bank. All three rows violate that condition. Yet every single receiver's tree sizes remain affordable. At length one the independent replay also checks that the 16-column lists give at least two distinct partitions of the 19 vertices. At the other lengths the exhibited change occurs only on shorter lists. A conflict at one placement may therefore be a constraint on an attempted fixed layout. A lower bound against all encoders needs a conflict in the simultaneous list equations themselves.

Archive fields are suffix length, $k$, total and distinct list counts, number of columns, number of repair moves, two sets of [LV cut statistics](campaign55_blindsuffix.md), both component partitions by size, the change in the table above and the compressed fixed encoder. Each packed little-endian five-byte column uses bits 0–14 for suffix, 15–25 and 26–36 for endpoints. The packed assignments are independent of heuristic tie breaking.
