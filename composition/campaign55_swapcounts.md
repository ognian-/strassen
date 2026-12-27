# Campaign LV · The first changed service requiring three swaps

[Physical service rules](campaign54_swaps.md) · [Prediction](fiftyfive/order_forecasts.md) · [Census](../artifacts/campaign55/swapcounts.json) · [All-length metric](fiftyfive/swapmetric.py) · [Priced stopping](campaign55_stopaddress.md)

The first such change already occurs on **seven acquisitions with counts $(4,3)$**. Under four writes every one of the 35 starting graphs has this property. Under three writes 31 do. At exactly eight positions no multiplicity requires three swaps to the nearest changed optimum set, even though several require three to make the sets disjoint. Thus the predicted direction of the length comparison fails. Whole-set change and disjointness put different conditions on the target.

## Equality metric for arbitrary multiplicities

Sort the positive counts into $a_1\le\dots\le a_k$. Exclude one class and all singletons, where there is only one equality graph. The least positive equality distance is twice
$$
\min(R,t),\qquad
R=\min_{i<j,\ a_i+a_j>2}(a_i+a_j-2),\qquad
t=\min\{b\ge2:\ b,b+1\text{ both occur}\},
$$
where a missing $t$ is infinite. At that distance **the fewest named swaps is $t$ if $t<R$, one otherwise**. In particular three swaps are forced at the absolute nearest change exactly when the smallest count is three and four occurs.

Tabulate intersections of old and new classes. The same number of equalities is lost as gained. One interchange between two classes of sizes $a,b$ loses $a+b-2$. If two or more old classes split, each loses at least its size minus one, so the loss is at least $R$.

If just one old class splits into $j\ge2$ pieces, all others stay whole. A singleton in the original multiset already gives $R$ no larger than the split size minus one. Otherwise every count is at least two. Write $r$ for the split size. Each piece occupies a different target column. Only $k-1$ intact classes remain for $k$ columns, so at least one piece stands alone. Its size $b$ occurs among the original counts and $b<r$. The loss is at least $b(r-b)$, strictly more if the remainder itself splits. For $r-b\ge2$,
$$
 b(r-b)-(b+r-2)=(b-1)(r-b-2)\ge0 .
$$
Thus the only possible improvement on $R$ splits a class $b+1$ into $b$ and one. The unit must join an intact class of size $b$. Indeed the first piece stands alone, and every other target class must then receive exactly one intact class. This operation loses $b$ equalities. It takes $b$ swaps by interchanging the $b$-piece with the former $b$-class. At least $2b$ positions change name since the $b$-piece cannot keep its old name and the whole old $b$-class enters a larger class. This proves sharpness and the criterion.

For service one must still test the minimizing dates. If $t<R$ the operational test at the metric floor is short. Move any one point of a $(t+1)$-class to any $t$-class, then relabel by their sizes. There is a changed optimizer at that distance exactly if at least one such reassignment is serviceable and changes the optimizer set. Otherwise farther strata matter.

## Complete operational census

Use the identical per-key tables from the four physical runs. Re-evaluate the [service function](fiftyfour/_equal.py) on every restricted-growth word from length five through ten and every $(4,4,3)$ graph, **148,169 graphs in 128 profiles**. Shorter words cannot need three swaps by inspecting the partitions of at most four. The [new scan](fiftyfive/swapcounts.py) retains all ties. At each feasible base point minimize the Hamming distance of pairwise equalities over feasible endpoints with a different set of optimal dates. Then take the fewest transpositions to any such endpoint, both freely and through serviceable intermediate words. The graph of equivalence relations suffices since the per-key tables agree. A position interchange lifts from any representative. At eight positions all changed-set counts reproduce the earlier scan, including all 280 graphs on $(3,3,2)$.

The following are **all** shapes in the census with a nearest changed optimum requiring at least three swaps. Each count is a number of starting graphs. The stated distances are unchanged by requiring serviceable intermediates.

| Counts | Graphs | Equality distance | Swaps required | Three writes | Four writes |
|---|---:|---:|---:|---:|---:|
| 4,3 | 35 | 6 | 3 | 31 | 35 |
| 4,3,2 | 1,260 | 6 | 3 | 850 | 1,109 |
| 5,4 | 126 | 8 | 4 | 110 | 126 |
| 4,3,3 | 2,100 | 6 | 3 | 2,100 | 2,100 |
| 4,4,3 | 5,775 | 6 | 3 | 5,759 | 5,775 |

The shape $(4,3,2)$ shows why the metric test cannot replace the physical one. Its absolute distance four requires two swaps. That reassignment can leave every minimizing date intact. At the next distance six a one-swap change exists on some words and three are necessary on others. For a test beyond the census, enumerate feasible target partitions in increasing lost equalities and stop at the first differing optimum set. For each target allow every matching of equally sized class names. A named intersection table gives a balanced directed multigraph after dropping its diagonal. The swap distance is the number of off-diagonal entries counted with multiplicity minus the largest number of cycles in an edge partition. Indeed each cycle can be corrected in its length minus one transpositions. Conversely tracking individual positions in any correction gives a permutation of the misplaced labels, with each permutation cycle giving such a closed walk, which may be split further. Already correct positions can be fixed in an optimal permutation by separating them from their cycles. This criterion applies to unrestricted intermediates. Requiring service along the way uses the separate breadth-first search.

## Physical witnesses of unbounded length

For any positive numbers of fourfold and triple names, arrange them in solid blocks beginning $0000111$. Exchange positions 1 through 3 with 5 through 7 in order, giving $1110000$. Every intermediate has legal service. By the [single-label maxima](campaign54_swaps.md#a-theorem-for-arbitrary-length) the savings are 2,195 and 3,485 at the two caps, respectively. All fourfold blocks realize their cap's maximum on the first two positions, adding the next purchase when available. Any split or purchase confined to a triple is strictly worse. Date one therefore leaves both optimum sets. The absolute metric theorem certifies three swaps. The [replay](../artifacts/campaign55/swapmetric.json) covers all 16 choices with one through four blocks of each kind. It allows extra names to carry the same physical catalogue. No conclusion for unequal catalogues is implied.
