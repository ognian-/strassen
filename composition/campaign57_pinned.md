# An arbitrary second mark buys exactly one loop

[Forecast](fiftyseven/pinned.md) · [Blinded diagrams](fiftyseven/pinned.py) · [Certificates](../artifacts/campaign57/pinned.json) · [Tests](../test_composition57_pinned.py) · [No marks](campaign57_gap.md) · [Full tables](campaign57_names.md)

The diagram interface of the [cycle theorem](lvii_pilot/loops.md) gives one Boolean answer. A point variable has a prescribed first-return layer and each gate expresses $u+v=w$. Count independent cycles of the variable-gate graph, keeping all repeated incidences. Use fresh interior variables at different tests. **All** prescribed layers are transported by the axis exchange. We compare only the paired hypotheses stated here. For a panel charge the maximum component size in cycles, then price the sum of cycles separately. A purchased pin holds a point across the tests, with no numerical coordinates or equality certificate supplied.

| Exchanged axes | Checked clock | Exponent | No pin or one pin | Two opposite pins | Two arbitrary pins |
|---|---:|---|---:|---:|---:|
| 5, 7 | 70 | 1 | 3 | 2 | 2 |
| 5, 7 | 1,225 | 1 and 2 | 3 | 2 | 2 |
| 7, 11 | 308 | 1 | 4 | 3 | 3 |
| 29, 37 | 1,073 | 1 | 7 | 6 | 6 |

These **minimum peak** prices cover arbitrary lengths and all permitted Boolean panels, including adaptive ones with retained pins. In the last column the same strategy must work for every ordered pair, including equal and opposite. A numeric date or a supplied count could distinguish the axes even without a cycle.

## Necessity and attainment

On any one layer, common multiplication by units of the grid acts transitively. One pinned variable therefore imposes no extra restriction for existence. Given one solution, carry its mark to the required point and transport every variable with it. Many tests can be transported independently to the same point. With one mark refreshed privately inside each test as the *second* input we have exactly the one-pin interface again. The unmarked lower bounds are the [axis exchange theorem](lvii_pilot/loops.md) and the [gap at 29](campaign57_gap.md). They apply to the entire grid, including prescribed lower and mixed layers.

Consider the hardest special case $y=-x$. Adding $x+y=0$ with one new zero leaf turns any test into one with at most **one more cycle** and no pinned point, by the same transitivity. If the pins were in separate components, joining those components adds no cycle. If a smaller peak worked, the unmarked lower bound would fail. Induct along any adaptive path. The same lower bound holds with an arbitrary second mark, even one guaranteed distinct.

At the smaller candidate prime $p$, its positive chain for $p-1$ has length $2,3,6$ respectively. Testing whether $(p-1)x=y$ on the leading residue, with $y=-x$, attains the lower bound. On a primary layer of order $p^h$, compare by asking whether $(p-1)x-y$ stays on that layer. A drop in exponent is equality of the leading residues. This uses a single Boolean gate after the chain. For the unmarked test instead use $x$ again at the end and ask that $px$ drop **exactly one** exponent. At the other candidate $q$ the result stays on its original layer. This extra use costs one loop. All earlier prescribed nonzero multiples are less than $p$ and stay on the original layer at either axis. Thus even the top-layer tests at height two use the correct projection on all variables.

For arbitrary pins compare $y$ with $\pm ax$ for $1\le a<p$. On the smaller axis write the ratio as $i$ in $1,\ldots,p-1$. There are simultaneous hits at $i$ and $-(p-i)$, impossible on the larger axis since their difference is $p$. The positive chains through $p-1$ all fit the stated peak, as checked by exact addition-chain search. Equality is a drop on the leading residue as before. This proves sufficiency without first selecting a special second generator. Reversing either pin permutes the ratios. Erasing one mark removes the guarantee. The verifier evaluated every ordered pair, including 400 on the 25-layer and 1,764 on the 49-layer. Each of the $p-1$ profiles on the former has frequency 100, each of six on the latter 294.

## Total cost when tests are bought separately

Now restrict the menu. A question compares one input with a signed multiple of the other, in either order. The positive multiplier $a<p$ uses an ordinary minimum positive addition chain. A final subtraction or addition gate asks for a drop, with subtraction written as a sum in reverse. No sharing of internal multiples across questions. The cycle price is the length of the chain. A repeated operand is copied using one fresh zero and an equality gate. The reported gate counts pay for these in the displayed construction.

| Axes | Distinct tests | Fewest fixed questions | Minimum fixed cycle sum | Gates on that panel | Minimum adaptive worst cycle sum | Adaptive questions at that cost |
|---|---:|---:|---:|---:|---:|---:|
| 5, 7 | 14 | 4 | 6 | 16 | 3 | 4 |
| 7, 11 | 22 | 6 | 12 | 27 | 6 | 6 |
| 29, 37 | 110 | 28 | 94 | 180 | 68 | 28 |

A question hits exactly one ratio $i$ on the left and one $j$ on the right, so it is an edge $(i,j)$ of a bipartite graph. Merge identical tests at minimum price. This graph has a different meaning from the incidence graph inside each diagram. A possible hidden ratio reports the set of purchased edges incident to it. Two opposite hypotheses can agree only on an empty set or a common singleton edge. Hence a fixed panel works exactly when it covers every vertex on at least one side and has **no isolated selected edge**. It needs at least $p-1$ questions. The panels in the archive attain that count and the minimum total cycle bill together.

To minimize the total for a covered side, form a set cover. A star of at least two edges centered on the other side covers its neighbors. A singleton vertex on the covered side can instead buy two edges incident to it. Every such purchase is safe and the union of safe purchases is safe. Conversely take all the stars of degree at least two centered on the opposite side in a successful panel. Each still uncovered vertex must have at least two private edges, or some selected edge is isolated. These purchases do not overlap in edge charges. This proves equality of the optima. The program branches on one uncovered vertex for the small cases. On the largest, an exact doubled price on the 28 vertices is
\[
 (12,3,9,4,3,11,4,9,8,11,7,3,8,3,5,8,1,9,9,8,7,4,9,1,4,11,5,12).
\]
Every purchase costs at least half the sum over its covered vertices, checked in integers. Their total is 188. Covering the other side by even its cheapest individual edges costs at least 102. The 94-cycle panel attains the lower bound. An exploratory linear program supplied the numbers. The proof uses the inequalities and the displayed panel.

For an adaptive strategy follow negative answers. They remove at most one candidate per side per question, so the lower bound of $p-1$ still holds. A positive answer leaves at most the two endpoints. If both were possible, one cheapest test incident to exactly one of them is necessary and sufficient. This gives an exact recursion on the two surviving sets, used on the first two comparisons. At 29 the all-negative branch must pay at least the cheaper of the two sums of minimum incident charges, 68 and 102. A list attaining 68 with the positive continuations is stored and checked. In particular its last two edges are $(6,6),(24,6)$, so after a negative penultimate answer the last positive answer leaves just one candidate.

The extra mark has a genuine peak advantage. At fixed total cycles the minimum fixed panels exceed the unmarked prices, and even with adaptation they tie or exceed those prices. These total-price statements apply only to this menu. With counts, a tree measuring the origin column separates the axis atom by $p-1$ versus $q-1$ witnesses. With an external counter, one chosen step and a retained home suffice. Under the two hypotheses the first separation is exactly $p^h$ forward calls on an axis at height $h$, since earlier flags are zero on both. Finishing the lap costs $p^h$ or $q^h$. This charges a cut, an active position and a date. The unmarked Boolean panel has none of these instruments.
