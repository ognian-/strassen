# The output weight can force gain above a hundred

[Forecast](campaign62_displaced.md) · [Why six are necessary](campaign62_calibrations49.md) · [The actual lists](campaign61_displaced49.md) · [Price check](sixtytwo/displacedcost.py) · [Receipts](../artifacts/campaign62/displacedcost.json)

For the thirteenth marked answer of LXI the purchase minimum after one announced loss is now six over each fixed 70. There is a second obstruction. **Any** such six with the same outer row and column restrictions as the witnesses fail gain 100, even allowing arbitrary mixing over inner coordinates, unbounded scales and multiple possible readouts. We give bounds for every list under those restrictions. The unrestricted minimum gain over six additions remains open.

## A rank bound from the doubled representation

Use the [seven-cycle coordinates and four conics](campaign62_calibrations49.md). Every new left factor is allowed to see the outer combination of rows $(1,1)$, every right factor the combination of columns $(1,2)$. This leaves eight independent scalar coordinates on each side including the inner indices. In the outer coordinates alone, intersecting the resulting four-dimensional matrix space with the old seven-space $M$ leaves just the line $O$ of the ordinary product at those combined output weights. The combined dimension is ten by [direct elimination](sixtytwo/displacedcost.py). Write
$$ C=(3,-1,4,2,1,2,1) $$
for the coefficients of $O$. Let $H$ be the installed inner ten-space and $K$ the inner eleven-space. Let $T\subseteq K$ consist of inner matrices $Z$ such that $O\otimes Z$ is in the span of the six additions. A relation with old products enters $T\cap H$ by the intersection just computed, and every element of $T\cap H$ occurs. The thirteenth answer requires some $Z$ outside $H$.

Each new slot is needed somewhere by minimality, and each old slot occurs in some old answer given in its original basis. Subtracting a reading after losing that slot from a reading using it yields a relation using it. Thus some single relation uses every position by taking a generic linear combination. In particular there is an $A\in T\cap H$ with all ten coefficients nonzero which uses all six purchases.

On the combined row and column supports $O\otimes Z$ has matrix $Z\oplus Z$. Consequently the dimension of the combined column span of $T$ is at most three, and likewise on the row side. This puts a second restriction on $T$.

1. If both dimensions are at most two and $\dim T\ge3$, restrict to a three-plane of two-by-two matrices. Its rank-one locus contains a real projective line or is a smooth conic. Indeed determinant has signature $(2,2)$, so on the plane it has both signs. The line is impossible in $K$, since its rank-one locus consists of the four nondegenerate phase conics. The smooth conic would have to be one of them, since otherwise each intersection is finite. For dimension four there is already a line. For dimension three the whole plane would be the span of one phase conic, whose image in the four weights modulo the old inner seven lies in the $I,J$ plane or a single exceptional direction. No such space contains **both** a vector outside $H$ and a vector in $H$ with all three installed extra coordinates nonzero. This also holds for the changed second bank, where the $I,J$ plane lies in $H$.
2. Suppose instead that the combined column span has dimension three, transposing the argument for the row case. The six new left factors then span the full doubled column space of dimension six and form a basis. For each covector of its dual basis, applying it to $Z\oplus Z$ gives a multiple of the corresponding fixed right vector. Restrict that output to the first block. The six restrictions of the covectors to the first input block span its dual three-space. Select a basis of three among them. In this basis every matrix $Z$ has three rows, each in a fixed line, because the combined column span is full on this block. In particular $\dim T\le3$. At equality $T$ is spanned by three inner products, each rank one, with their three coefficients individually proportional to three of the six physical purchase coefficients. All three are nonzero at $A$.

Hence the dimension of $L=T\cap H$ is one or two. In the second case the last three inner products have at least two outside $H$, since an all-nonzero combination lies in $H$ but their whole span does not.

## What two independent corrections can cover

Use the [table of exterior directions](campaign59_filters.md#the-two-lists), with the installed weight coordinates in [the original archive](../artifacts/campaign61/displaced49.json).

* In banks 1 and 3 any combination of the exterior products that lands in $H$ projects to the line of $J$. Indeed the exterior projections are in the $I,J$ plane for bank 1, and in the off-diagonal plane for bank 3. Their intersections with the respective hyperplanes are that line. To use the last installed extra coordinate at all would require the one remaining inner product to project along $D$, the only available direction having unequal diagonals. Then the second installed extra coordinate still vanishes. Thus $\dim L=1$.
* In bank 2 and its replacement the only exterior direction is $D$, so any combination returning to $H$ has zero projected weight. For bank 2 a single remaining inner product cannot reach all three installed extra coordinates. In the changed bank this is possible. But combinations of exterior products returning to $H$ use only positions 5 and 6 of the inner seven, numbered from zero. Indeed the phase through slot 5 has pure quadratic terms at 5 and 6 and the cross term solely along $D$, as one verifies at parameters $0,1,-1$. Thus after removing these two positions the projection of $L$ has dimension at most one also in the changed bank.
* In banks 4 and 5 keep the two-dimensional bound.

Take the seven inner answers $d$ (four ordinary and three installed turn readings) as coefficient rows of length ten. For $J_0$ all ten positions, or all except 5 and 6 in the changed bank, put
$$
 v_j=\max_d |d_j|,\qquad B=\max_d\|d\|_1,\qquad
 s_j=\max_{a\in L,\ \|a\|_1\le1}|a_j| .
$$
If the projection to $J_0$ has dimension $r$ then $\sum_{j\in J_0}s_j\le r$. Indeed in the projected unit ball take a basis maximizing absolute determinant. Every projected point has each coordinate at most one in absolute value in that basis by replacing one column. Sum the resulting coordinate bounds in the physical positions and use the absolute-sum bounds on each chosen basis vector.

Use the outer answer with coefficient vector $b=(0,0,1,0,1,0,0)$. For every $j$ lose position $(4,j)$ and request $b\otimes d$ with $|d_j|=v_j$. Any repair changes the old coefficients by $C\otimes a$ with $a\in L$ and $|a_j|=v_j$ since $C_4=1$. The old positions alone therefore require absolute sum at least $14v_j/s_j-2B$. Taking a maximum implies gain at least $14\sum_{j\in J_0}v_j/r-2B$. This argument allows the buyer to choose a different correction after each loss.

| Bank | Sum | $B$ | Bound on $r$ | Gain lower bound |
|---|---:|---:|---:|---:|
| 1 | 11 | 8 | 1 | 138 |
| 2 | 12 | 8 | 1 | 152 |
| 3 | 12 | 8 | 1 | 152 |
| 4 | 65 | 63 | 2 | 329 |
| 5 | 65 | 63 | 2 | 329 |
| Changed 2 | 16 | 14 | 1 | 196 |

## Exact scale prices of the original directions

For the twelve named lists the 76 products have one relation. After a loss there is only one possible decoder. Hence to minimize the maximum absolute sum with fixed directions and height at most six, scale each new factor up to its own maximum before installation. This is feasible over the rationals. For integer factors first reduce to primitive entries then use the maximum integer scale. Increasing any magnitude can only decrease each charge. The zero-price limit for new coefficients is the infimum under unbounded magnitudes. It still charges the old 70. Entries are **mixed / separated**, using [the original physical products](campaign61_displaced49.md#protecting-the-thirteenth-too).

| Bank | As installed | Integer optimum | Rational optimum | Infimum with no height cap |
|---|---:|---:|---:|---:|
| 1 | 290 / 296 | 2578/9 · 2587/9 | 2578/9 · 287 | 286 |
| 2 | 294 / 300 | 2614/9 · 2623/9 | 2614/9 · 291 | 290 |
| 3 | 320 / 326 | 2830/9 · 2836/9 | 2830/9 · 2836/9 | 314 |
| 4 | 3126 / 3162 | 3070 · 3074 | 3070 · 3074 | 3066 |
| 5 | 2988 / 3024 | 2922 · 8774/3 | 2922 · 8774/3 | 2916 |
| Changed 2 | 655 / 664 | 1940/3 · 1943/3 | 1940/3 · 1943/3 | 646 |

The [receipts](../artifacts/campaign62/displacedcost.json) include a maximizing demand and loss in every column. Mixtures improve prices under the two finite caps, then tie in the limit. The universal obstruction instead points to a different degree of freedom. To reach gain 100 with six purchases one must let the operands see more outer information. In reverse test the two-dimensional bound on corrections when one operand has a second row available but the other still has just one combined column.

