# Campaign LV · The product fifty needs coupled rows

[LV plan](campaign55_plan.md) · [LIV span and pairing lemmas](campaign54_wires.md) · [Six by nine replay](campaign55_wirecheck.md) · [Program](fiftyfive/fiveaxes.py) · [Finite record](../artifacts/campaign55/fiveaxes.json)

For the $16\times16$ Walsh matrix, a rational solution of
$$
 \sum_{x,y}(-1)^{x\cdot y} P_x\otimes Q_y=I_5\otimes I_{10}
$$
with all sixteen matrices on each side of rank at most one **must have $\dim\langle P_x\rangle>5$**. In particular no diagonal grouping of the row side works, even allowing coupled columns. This rules out the entire architecture of [the 44 construction](campaign55_wirecheck.md) at 50. This step alone left the four-copy rational interval at 44–50. The [completed exclusion](campaign55_lastmarks.md) reduces it to **44–49**.

## Four or more singleton columns

Minimize the total span and then the number of used positions. If there is a solution with row dimension five, minimize within those solutions. The [LIV reductions](campaign54_wires.md#a-minimal-solution-and-its-complementary-pairing) apply on each side since all the operations preserve the minimum row dimension in that case. There are at most two spare dimensions. Each component of rank $r$, dimension $d$ and size $n$ has $(r,d)$ in
$$
 (1,1),(2,3),(2,4),(3,5).
$$
A nonscalar component uses $n\ge d+2$. Scalar components have disjoint supports. Each gives a row of weights $a_x$ evaluating to one on the identity. Its Walsh readings $F(y)$ must supply $I_{10}$ on the column side, hence at least ten are nonzero. Two singletons, or a balanced row pair, would violate this by a linear combination of characters. All pairs here use nonzero weights.

Since $n\ge2r$ except for singletons, there are at least four singleton columns, called marks. They cannot contain an affine plane. Inverting its Walsh minor would express a nonzero multiple of $I_5$ on at most four addresses. Counting distinct differences gives at most six marks. Normalize four to $0,1,2,4$, a fifth to $8$ if present. The only possible sixth is $15$ since other choices repeat differences. Normalize the first reading to one. All row groups must give the **same** nonzero readings at every mark, since a single coefficient is shared between sites.

On four marks the sign vectors are $(1,\pm1,\pm1,\pm1)$ on the eight projected addresses $x\bmod8$. Each has two lifts. No two scalar groups can be translates by eight with the same weights. Their readings would have opposite signs at the eight odd frequencies (bit 8 set), so their sum would violate rank ten. A line through two sign vectors contains no third. A mark vector on such a chord with both coefficients nonzero has two magnitudes unless both endpoints project to the same vertex. Its two endpoint patterns are fixed by which signs agree, up to simultaneous change of coordinates. Two disjoint pairs lifting that chord would therefore be translates. At a vertex only its two lifts can form a pair, and a singleton prevents that. Thus at most one scalar group has size at most two.

Suppose now that all five row components are scalar. With no small group, at least four triples are needed. With a pair, at least two triples are needed. With a singleton, at least one triple is needed.

### At most two magnitudes

Any three distinct projected vertices are linearly independent. Their planes have normal with either two or four coefficients $\pm1$ and the rest zero. This follows by subtracting one vertex from the others or by the [56-triple check](../test_composition55_fiveaxes.py). The plane contains four or three vertices respectively. With three or more reading magnitudes there is no singleton or pair or repeated projection on a triple. There is at most one plane of each type through the marked vector. Indeed two different signed sums of all four vanishing would partition the four nonzero entries into equal-magnitude pairs. The four-vertex plane supplies at most two disjoint triples. The three-vertex plane supplies at most one by the translate argument. This contradicts the required four. The proof applies to every choice of four marks.

### Unequal magnitudes on four marks

Translate rows to normalize signs and permute marks. The two forms are $(1,1,1,t)$ and $(1,1,t,t)$ with $t\ne0,\pm1$. Their chord endpoints are $0,d$ for $d=4,6$ respectively. For any triple with three different projections, consider the three signed weights at a mark up to common negation. At least three sign patterns occur by independence. Two must give the same absolute sum. Hence two weights agree up to sign, say the absolute magnitudes are $p,p,q$. The sums up to sign are $q,q,2p+q,2p-q$ with $p,q>0$. Unless $p=q$, the third address has sign fixed by the magnitude class after normalizing the mark readings positive. Indeed both $q$ patterns must occur and only one of the two remaining patterns occurs. This address is a chord endpoint.

When $p=q$, one magnitude is three times the other. The large marks have identical sign patterns after normalization. With three distinct patterns at least two marks are small. In the two-against-two case only two small patterns are needed. Directly solving the three-column equations shows that all such supports again contain an endpoint. In the one-against-three case the only extra projected support is $\{1,2,7\}$ at $t=3$. The [triple generator](fiftyfive/fiveaxes.py) solves both the symbolic and exceptional systems. At most one extra triple fits by the translate argument. A triple using a repeated projection would consume three endpoint slots. With a pair, or even with two further ordinary triples, this exceeds the four available. Thus the triples are covered by the preceding list.

With exactly four marks all other columns are six scalar pairs. Check all lifts of the required triples. With a row pair a translation by eight and a shear of its bit put the pair at $0,d$. For the column pair $i,j$ write $A,B$ for its two vectors of readings across the chosen row groups. We need
$$
                 uA+vB=\mathbf 1,\qquad uv\ne0 .
$$
If either column is constant both must be constant. Otherwise they must be independent and their differences from their first entries must be proportional. Take a nonzero two-row minor of these differences, a polynomial of degree at most two in $t$, and check its rational roots. If all vanish identically, a generically compatible edge can safely be kept unconditionally. When generically incompatible, a column must become constant, so a nonzero linear difference gives the only possible specialization. Intersect the permissible sets on a perfect matching of the twelve columns. This test relaxes constraints only in the direction of admitting too many edges.

| Four marks | Pair and two triples | Four triples | Surviving lists |
|---|---:|---:|---:|
| $1,1,1,t$ | 108 | 2,592 | 0 |
| $1,1,t,t$ | 40 | 96 | 0 |
| Additional supports at $1,1,1,3$ | 100 | 1,536 | 0 |
| Equal, excluding a singleton | 504 | 3,488 | 0 |

### Equal magnitudes on four marks

Normalize to all ones. The ordinary triples on three different projections have weights $1,1,-1$ in some order. A remaining type has a unit at $0$ or $8$ and weights $w,-w$ on another lifted pair. For a row pair the free parameter is its weight difference. For four triples there are zero, one or two moving parameters on 192, 2,048 and 1,248 lists respectively. Test the same minors, allowing any nonzero $w$. When there are two parameters drop either moving row in turn. At least one of the two necessary tests always fails.

With a singleton translate it to zero. Then every column pair has weights adding to one. On an ordinary triple whose three positions xor to zero, readings are one or $-3$. A bad reading cannot be paired. If the xor is eight, the eight even frequencies have two bad readings $-3$, while the odd frequencies have six $-1$ and two $3$. Each of the six $-1$ requires a different partner among just four possible columns. Thus the required triple must be the moving type with unit at eight. Its odd readings are $-1\pm2w$, four of each, both different from one unless $w=\pm1$, which leaves unpairable $-3$ values. Thus all odd frequencies are paired across the two signs with common weights. Averaging the four equations gives a functional supported on the odd frequencies, constant on each of the two sign classes. Its inverse Walsh transform is supported on just $0,8,h,h+8$, where $h,h+8$ are the moving pair. It must evaluate to one on every row group, impossible on a third disjoint group.

## Five and six marks

Take five affinely independent marks. Their sixteen patterns now occur only once. If magnitudes differ, a pair and an ordinary triple again require two and one endpoint slots respectively, with only two available in total. Thus a triple with all three absolute weights equal is necessary. It uses magnitudes in ratio three.
The [support tests](../test_composition55_fiveaxes.py) enumerate each of the cases with two, three or four large marks. Neither a pair and two disjoint triples nor four disjoint triples fit the marks. This leaves $(1,1,1,1,3)$. For equal magnitudes normalize the first five readings to one. The triples then have weights $1,1,-1$ with negative address the xor of the other two. Indeed the sign patterns at the marks must give one. Three different patterns fix the weights, and the negative bits on the first two positions are disjoint at these marks. A sixth mark of magnitude one must also read one since such a triple only reads one or $-3$. If some magnitudes differ choose five marks exhibiting the difference first.

Here is the column test, using all the selected rows simultaneously. For each of the remaining components, let $V$ be the matrix with one column of readings per slot, and $e$ the all-ones vector. Require
$$
 \operatorname{rank} V + d\le n+1,\qquad
 e\in \operatorname{span}(V\setminus T)\quad (|T|<r).
$$
All $d$ independent column evaluations map into the line through $e$, proving the first condition. For the second, a separating functional would represent the rank-$r$ target on fewer than $r$ slots. For a scalar also require a solution of $Vu=e$ with every coordinate nonzero. A coordinate can be nonzero exactly when dropping its column but adjoining $e$ preserves the rank of $V$. Over the rationals these conditions can hold simultaneously. Enumerate disjoint choices over all allowed profiles. Repeated vectors are tracked with multiplicity.

* At ratio three there are three pair-plus-triples lists and six lists of four triples for five marks. All fail. No list passes a sixth mark.
* For five equal marks there are 50 four-triple lists, none surviving, and 25 singleton-plus-triple lists. Each latter list leaves only two pairs and one $(r,d,n)=(3,5,7)$ component. This makes the complementary pairing zero. A balanced pair would give a contrast vanishing on all scalar positions and unused positions, impossible. An unbalanced contrast must be proportional to the triple weights there. Since these have equal magnitude, the pair's characters must agree or be opposite throughout the triple. They cannot be opposite on a binary line. To be proportional to the weights they must each give reading $-3$, while the singleton requires pair weights adding to one.
* With six equal marks a scalar on four nonzero addresses is impossible by all 1,365 augmented systems. Hence a singleton forces at least three triples alongside it. None of the 80 such choices survives. With four triples 30 lists remain, each admitting three possible column profiles, all requiring a pair. Solve the six mark equations on the four remaining row addresses, permitting zeros. For every potential pair both of its readings on this last group are identically one. Adding this last row kills that pair. The [archive](../artifacts/campaign55/fiveaxes.json) counts all 90 cases.

## What is left at fifty?

**Update within LV.** The following was the intermediate frontier after the scalar test. The [conic reductions](campaign55_sevenaxes.md) and [common projective centre](campaign55_lastmarks.md) subsequently excluded all remaining profiles at fifty. The resulting rational interval is 44–49.

A row component of rank two and dimension three needs at least **six** addresses. For five, LIV gives five distinct points, any three independent. Let $V$ now consist of the signs on four marks, one column per address. The same rank bound gives $\operatorname{rank} V\le3$, so at most four projected addresses occur. They span dimension at least three since each has at most two lifts. In the two-dimensional relation space on the five points we therefore have all vectors obtained by applying forms vanishing at the mark target to $V$. Two positions give identical columns. Some nonzero relation then vanishes at both positions, contradicting independence of three points.

With exactly four marks and $d_P=7$ only **two** rank-two, dimension-three components and one scalar can remain. Indeed with two or more scalars, balanced column pairs must vanish in contrast on the union of their supports. With at least three positions, at most three such halves fit, by the distinct-half argument of [LIV](campaign54_wires.md#a-minimal-solution-and-its-complementary-pairing). The six column pairs therefore include an unbalanced one, precluding even a single scalar row pair. If at least five positions are scalar, at most one balanced half fits. Five distinct dominant characters then force each scalar support into a coset of size at most two, impossible. With fewer positions the only option is a singleton with a triple, already excluded above by the column equations and the existence of another row evaluation on disjoint positions.

The first open case $d_P=6$ has three scalars and one rank-two component of dimension three on six through eight addresses. At most one small group and the four-mark singleton obstruction give the upper bound. With five or six marks a singleton requires separate treatment for this bound, since $1+3+3$ could leave nine positions. In that case three-scalar supports $1,3,3$ have equal readings and both triples are binary lines. Their bad columns have union seven. No bad column can be used in a pure pair. At five marks, $d_Q\le11$ requires at least three pairs, exceeding the four good nonmarks. At six marks, all but three nonmarks are bad, permitting at most one pair. This leaves the profile of one pair, one triple and a five-position conic. Each line's bad indicator gives a relation on this conic, which must either be zero or have full weight at least four. Both lines cannot use four positions there since their bad sets overlap only once. The line absent there would need four bad positions in the triple. This is impossible.

Five or six marks at $d_P=7$ still require checking the other nonscalar profiles as well. A direct next test is to project the mark signs modulo the common target and impose their inclusion in the actual relation space of each proposed conic, then check the remaining paired columns against that same space. The scalar exclusion shows why checking only the total number of available slots or only the projected mark readings would lose the decisive information.
