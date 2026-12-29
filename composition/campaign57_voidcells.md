# Why an unmarked rectangle needs four invertible sign cells

[Question](fiftyseven/freecells.md) · [Common pivot](campaign57_scalarcells.md) · [Channel census](fiftyseven/_singular.cpp) · [Equations](fiftyseven/_magnitudes.py) · [Elimination](fiftyseven/voidcells.py) · [All cases](../artifacts/campaign57/voidcells.json) · [Independent cell checks](../test_composition57_voidcells.py)

In a minimal rational solution at dimension sum sixteen **with no marks**, choose any five pure row pairs and three pure column pairs for $7+9$, or any four on each side for $8+8$. Use the transposed convention for $9+7$. At least **four** of the resulting $2\times2$ sign matrices have determinant $\pm2$. Equivalently, at least four selected direction pairs have odd binary inner product. The common pivot can be chosen in any of these cells.

This is a finite proof of a necessary condition, with rational elimination only on the small surviving list. Existence above this floor stays open. A three-by-three control has 1,397,760 all-singular placements still alive at the end of the fast tests. The larger rectangular questions use all the required pairs.

## Two equations at each cell

Use the [component decomposition](campaign56_fullspan.md). For a pure row pair $(x,x+D)$ with weights $p=(p_0,p_1)$ let $X_i=p_0+(-1)^ip_1$. Similarly take $(y,y+E)$ with weights $q$ and projections $Y_j$. Put
\[
 h=x\cdot y,\quad i=D\cdot y,\quad j=x\cdot E,\quad t=D\cdot E
 \qquad\text{in }\mathbb F_2 .
\]
Write $F=p^\top H q$ on this cell and $U=(p_1,-p_0)H(q_1,-q_0)^\top$. Each $F=1$ since both components are scalar. Direct multiplication gives
\[
 \begin{array}{c|cc}
     &F&U\\ \hline
 t=0 &(-1)^h X_iY_j &(-1)^{h+i+j}X_{1-i}Y_{1-j}\\
 t=1 &(-1)^h(X_i q_0+(-1)^jX_{1-i}q_1)&(-1)^{1+i+j}F .
 \end{array}
\]
Thus on a singular cell $U=(-1)^{i+j}X_0X_1Y_0Y_1$, even with a zero projection. The whole matrix of $U$ has rank at most one by the kernel pairing. We test every sign and zero with this one requirement.

Build a graph whose vertices are the two channels of each pair. A singular cell requires an edge with $X_i Y_j=(-1)^h$. Check signs round every cycle. In a connected component containing an edge the absolute row values all agree and the column values are reciprocal. Two channels of the same pair in that component force a zero weight. Parallel pairs with both channels tied respectively have identical weights up to exchange and an overall sign, forbidden by the [translation argument](campaign57_scalarcells.md#a-further-prohibition-from-the-half-argument). For an overall negative sign interchange the two halves in that argument.

Mark the row and column of every invertible cell. Their subrectangle in $U$ must be entirely nonzero. When there are a row and a column both of whose channels have edges, their $U$ entry is also nonzero. Include all such rows and columns as well. On this forced nonzero rectangle the signs in the table must split into a row sign and a column sign. Solve over $\mathbb F_2$, retaining the direct edge equations. Outside it the test does not require nonzero entries.

## Counting and reduction

Use the full affine group on row addresses with the inverse transpose linear part on columns. Translations in either address multiply the opposite weights by characters. All sum, rank and nonvanishing assertions transport. Bring one distinguished pair to $(0,1)$, remove affine orbits of normalized matchings and account for $120/n$ choices per normalized row matching when $n$ pairs were selected. The row orbit counts are 6, 22 and 57 at $n=3,4,5$. Iterate through every column matching. Both sides include the full
\[
 \binom{16}{2n}(2n)!/(2^n n!)
\]
placements in the weighted totals. In the last column below we retain row representatives and the lexicographically first translate of each column set. Further isomorphisms are allowed.

| Pairs | Invertible | Placements | Direct signs | Magnitude ties removed | Common signs | Lists to lift |
|---|---:|---:|---:|---:|---:|---:|
|5 by 3|0|261,428,160|0|0|0|0|
|5 by 3|1|549,158,400|129,024,000|3,870,720|2,580,480|1|
|5 by 3|2|2,558,384,640|990,904,320|42,577,920|16,773,120|9|
|5 by 3|3|8,052,925,440|4,127,692,800|418,897,920|106,659,840|53|
|4 by 4|0|349,621,860|45,380,160|483,840|161,280|2|
|4 by 4|1|787,046,400|74,833,920|0|0|0|
|4 by 4|2|3,773,306,880|974,776,320|34,836,480|19,353,600|43|
|4 by 4|3|9,207,152,640|4,216,504,320|270,950,400|69,672,960|40|

For each remaining list, propagate signed variables through the edge graph. A component with edges uses one rational nonzero value on rows and its reciprocal on columns, with the forced signs. Rescale reciprocally to set one such variable to one. Use an arbitrary variable, **including zero**, on each isolated vertex. At most four variables remain. Multiply all column channels by the product $D'$ of the nonzero component variables. Recover the weights from sums and differences, omitting the half on both sides. Now demand $F=4D'$ and the vanishing of every minor of $U$ using a nonzero pivot. The pivot for an all-singular list has all four of its channels on graph edges. The determinant test uses $U/4$.

Factor each polynomial, remove multiplicity and factors known to be units by the nonzero component and weight requirements. For the product $B$ of the distinct factors required nonzero, include $HB-1$ with a fresh variable $H$. Exact rational Gröbner reduction gives 135 systems containing one, 11 with the required equation $a^2\pm4a-1=0$ on some coordinate, and two families. The discriminant 20 excludes the eleven over $\mathbb Q$. In the sole five by three list with one invertible cell the distinction between the two fields is attained. In the ordering of the archive the pairs are encoded by $16x+(x+D)$ and the list is
\[
                  (1,35,72,92,106\,;\,2,31,87).
\]
The tests reconstruct all pair equations and every complementary minor modulo $a^2+4a-1$. They hold with all weights nonzero. This gives a pair-level solution over $\mathbb Q(\sqrt5)$ and explains why an argument using only real magnitudes would miss this exclusion.

## Why the two families fail

Both lists have four pairs on each side, all singular. Use the same encoding. The row list is $(1,35,72,106)$ and the column lists are $(2,31,74,87)$ and $(2,31,104,155)$. All pair equations hold identically in a ratio $a\notin\{0,\pm1\}$. In span eight there are five scalar components and one conic of at least five slots. Hence each side needs **one more scalar of size two or three**.

Form the readings $g_i$ by transforming the selected weights and $f_i$ by transforming their relations. For the first pivot $(i_0,j_0)$ the corrected readings are
\[
      U_{i_0j_0} f_i-U_{ij_0} f_{i_0}.
\]
On a proposed extra scalar support $Y$ they must all be parallel to its weight vector $q$. The differences $g_i-g_{i_0}$ must be orthogonal to it, and $g_{i_0}\cdot q$ must be nonzero. Every coordinate of $q$ must be nonzero. A nonzero corrected restriction determines $q$ projectively. Otherwise use a perpendicular in two slots or a cross product in three. With no determination, retain ambiguous cases unless a single nonzero coefficient or zero response already forbids them.

For each family test all $\binom82+\binom83=84$ supports on each side. Record every rational zero of each nontrivial polynomial used for a symbolic branch. The extra values to check are $\pm2,\pm3,\pm5$ and their reciprocals. All lists are empty generically and at every exceptional value. This last return to component size is essential. Even complete agreement of all pure pair equations and a common pivot would have accepted these two families.
