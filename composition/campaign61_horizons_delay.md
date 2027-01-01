# How far can one more column move the delivery price?

> **Correction in LXIII, 1 January 2027.** The three-menu parity term below is false in general. At distance ten with delay two the optimum is four. See the [corrected formula and proof](campaign63_horizons_delay.md#three-menus-at-every-later-delay). The original argument assumed balanced cuts where a one-to-three split was possible.

[Earliest-date calculation](campaign61_horizons_cyclic.md#the-earliest-menu-deadline) · [Predictions](sixtyone/horizons.md) · [Small exceptions](sixtyone/horizons_delay.py) · [Evidence](../artifacts/campaign61/horizons_delay.json) · [Array checks](../test_composition61_horizons.py)

There are three or four installed menu indices and four chart values at each index. Damage requires distance $d$ between indices at the **prefix** and distance $d$ between charts inside each index on the **whole** record. Give the index deadline $h$ columns beyond its earliest possibility. Write
\[
 m=\lfloor d/2\rfloor,\qquad u=\lceil d/2\rceil,\qquad N=m+2u,\qquad n=N+h .
\]
Here $n$ is the prefix length. Write $s_g$ for the least further length with $g$ indices. These formulas hold throughout the displayed ranges.
\[
\begin{aligned}
 s_4&=N-4h
 &&\left(0\le h\le\lfloor m/4\rfloor+2\lfloor u/4\rfloor\right),\\
 s_3&=N-m-3h+[d\text{ even and }m-h\text{ odd}]
 &&\left(0\le h\le\lfloor m/4\rfloor+\lfloor u/4\rfloor\right).
\end{aligned}
\]
In particular a single extra column is covered for every $d\ge7$. At **distance six**, four indices need six more columns and three indices need **four**. The first deadline has moved from nine to ten. The suffixes at the previous deadline cost nine and seven respectively. Both prices decrease by three although the lower bound on variation alone would have predicted four fewer in each case.

## Lower bounds by variation

Choose one representative independently and uniformly from each group. In any triple, its three distances sum to at least $3d$, and exactly two per nonconstant column, so there are at most $h$ monochrome columns. Write $p_i$ for the proportion of ones in a column in group $i$. Its contribution to the six distances inside that group divided by four is $I_i=4p_i(1-p_i)$. A whole word must contribute at least $N$ to that group. For odd $d$ at least two of the six pair distances are even by weight parity, giving the required extra two distance units before dividing by four.

For three groups the probability of a monochrome triple at this column is $P=\prod p_i+\prod(1-p_i)$. For four let $P'$ be the sum of those probabilities over the four triples. Direct expansion gives
\[
 \sum_{i=1}^3 I_i=1+8P-4\left(\sum p_i-3/2\right)^2,\qquad
 \sum_{i=1}^4 I_i=4P'-4\left(\sum p_i-2\right)^2 .
\]
Summing over the prefix bounds total variation by $n+8h=N+9h$ and $16h$, respectively. Since each suffix column contributes at most one per group, the lower bounds are $N-m-3h$ and $N-4h$.

**At equality for four groups, or equality at even distance for three**, every triple of representatives must have exactly $h$ monochrome positions. Every group must attain internal variation $N$ exactly, so each varying column splits its four chart rows two against two, and each other column is constant within that group. At even distance all cross distances are $d$. At odd distance for four groups, every triple has just one edge of length $d+1$ and the other two of length $d$. The long edges form a perfect matching of the four groups. Changing one representative cannot change that matching since it leaves the opposite triple fixed. Hence **each cross distance is independent of the two representatives**.

Use signed columns $\pm1$ and write each varying column in a group as one of the three balanced chart partitions with a sign. They are the three nonconstant Walsh columns on two bits. The vector of orientation signs over positions for any one partition, zero at other positions, is orthogonal to every row of every other group. Indeed it is a linear combination of that group's four rows with coefficients summing to zero, and cross inner products are constant. Consequently each such support has even size. For three groups at even distance each group would have $m+3h$ varying columns. This proves the parity correction.

## Matching constructions

Use $h$ blocks of four columns. Give each index a different row of the order-four Walsh matrix. Within each index either keep that row or negate it by the value of one chosen balanced chart function. Each block thus gives distance two across any two indices for every chart choice, and four varying columns of the chosen type inside each group. The chosen type can vary from block to block and across indices.

There are $N-3h$ more prefix columns. For four groups put in the plain four-index code at distance $d-2h$. Complete the $4h$ chart columns of every group to a four-chart code of multiplicities $(m,u,u)$ on the three partition types. The first range says exactly that all $h$ blocks can be allocated without exceeding these capacities. For three groups use the [three-index earliest construction](campaign61_horizons_cyclic.md#the-earliest-menu-deadline) at distance $d-2h$. Assign all its varying positions of each group to one common type of capacity $u$. This fits even when the smaller distance is odd. The minimum varying count supplied is $m-h-[d\text{ even and }m-h\text{ odd}]$. Use the other two types of capacities $m,u$ for the four-column blocks, permitted by the second range. Complete each group's chart code and pad shorter suffixes. These constructions attain both formulas.

When the chart is due first and distinguishes four categories, each with **three** indices, the same four-group identity applies to proportions in thirds. A varying position contributes $8/9$, so the prefix can have at most $18h$ varying positions counted with multiplicity across groups. At $h=1$ some group has at most four. By the three-row distance sum it needs at least $N$ useful columns for its three menu words. For $d\ge7$ the reversed answer is therefore $N-4$, attained by restricting the four-group construction. The four-index reversal already has four members per group. This large-distance comparison does not assume equality for the reversed three-index task below seven.

## Short distances with one extra prefix column

**Four groups need exactly $d$ suffix columns for $1\le d\le6$.** At one, use the two-bit index, then put the two chart bits in the last prefix column and suffix. For $2\le d\le6$ take one four-column block and the ordinary index code at distance $d-2$, then split the other two chart types into $m,u$ suffix columns. This suffices since the first type already has four columns.

At five and six a shorter suffix would attain equality $N-4$. In each group the four varying prefix columns have even multiplicity by type. No type can occur more than $N-d\le3$ times, since a pair agreeing there needs distance $d$ elsewhere in the $N$ usable columns. Thus each group has two supports of size two. Supports in different groups must be disjoint or coincide, by orthogonality. If two coincided, their signed vectors would span those two coordinates, impossible since a row from a third group is nonzero there and must be orthogonal to both. Thus 16 distinct prefix coordinates would be needed.

For $1\le d\le4$, a suffix shorter than $d$ requires four distinct prefixes inside every index. At one there is insufficient space for sixteen. At two all vertices of the four-cube would be used. No edge could join distinct groups, contradicting connectedness. At three, take the closed radius-one neighborhoods of the four groups in the six-cube. Distinct groups have disjoint neighborhoods. A set of four points has at least 19 neighbors including itself. The four balls contain seven each, with intersections of size two on pairs at distance one or two and zero otherwise. If five or six pairs intersect, add back respectively two or four triangle terms. For any triangle the coordinatewise majority is in all three balls since each vertex is a minority at most once. It is the only common neighbor since two distinct balls intersect in at most two points. The fourfold intersection costs at most one. These counts give the bound, and $4\cdot19>64$. At four puncture one prefix coordinate to reach the six-cube with cross distance at least three. In any four-point group at most three coordinates can carry an internal unit edge. Indeed all represented unit directions lie in the affine difference span, of dimension at most three. Some coordinate therefore affects at most one group. In that group at least two points remain, contributing at least twelve neighbors. Even $3\cdot19+12>64$.

**Three groups at six need four suffix columns.** A suffix of three would force equality, so each group uses six varying columns. Each chart type has even multiplicity and at most three, giving two each. Every column has total proportion $3/2$. Thus one or three groups vary there, and some column must carry all three. This contradicts the preceding orthogonality of size-two supports. For attainment take one four-column block varying type A in each group and the earlier distance-four three-group prefix with two varying positions per group of type B. Append one B and three C columns. The three types now have counts 4,3,3 within each group.

**Three groups at five need three suffix columns.** This attains the variation lower bound. In four columns use signed rows
\[
              (a,-a,b,-b),\qquad(a,a,a,a),\qquad(a,a,-a,-a),
\]
where $a,b$ are the signs of independent chart types A,B in the respective groups. Rows from different groups always have distance two. Follow with the earliest distance-three prefix, varying counts 1,2,2 and types A,B,B respectively. Append three C columns, where C is the sum of A and B over the binary field. Internal type counts are 3,2,3 in the first group and 4,2,3 elsewhere. All cross distances reach five already in the prefix.

**Three groups below five.** At distances 1,2,3,4 the exact suffixes are **1,2,2,3** respectively. At one the prefix has only three bits for twelve messages, and the two index bits followed by the two chart bits attain total length four. At two use the same four-column block and two complementary chart types as in the four-group construction. The remaining exclusions and attainments use the following small [finite test](sixtyone/horizons_delay.py).

In the tested cases $s<d$, so all twelve prefix words must be distinct. Translate and reorder prefix coordinates to put one word of the first group at zero and the remaining three words in sorted column order. For each possible group of four prefix words, check completion by a suffix independently. Translate the suffix of its first word to zero and sort the columns again, now within that group. For each of the six pair distances, precompute the suffix choices which fill the deficit. Intersect these six sets. Given a completable first group, try every four-subset of the words at distance at least $d$ from it for the second group. Repeat for the third, always clearing all words too near any previous group.

For $(d,s)=(2,1),(3,1),(4,2)$ the respective numbers of completable first representatives are 169,444,1,377. The numbers of completable second groups still leaving room for four more words are 0,12,120. None of the 0,12,120 third candidates works. At $(3,2),(4,3)$ the [archive](../artifacts/campaign61/horizons_delay.json) gives the actual prefix and suffix words and the tests check all pair distances. This prices the two short-distance exceptions as well as the longer families above.
