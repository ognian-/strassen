# Campaign LIV · A fourth pair defeats the sign parity test

[LIV scope](campaign54_plan.md) · [Integral classification](campaign54_integral.md) · [Height through three pairs](campaign54_height.md) · [Forecast](fiftyfour/prospective.md#the-first-square-using-all-four-corner-types) · [Eight-case certificate](../artifacts/campaign54/signgap.json)

Consider four pairs with corner types $0,1,2,3$ in order. Fix every binary product. The ternary sign equations modulo four are linear. Through three pairs, consistency always guarantees some integral solution of height one. **Here the linear test has 332,424 false positives. Checking modulo eight suffices, even for the specific signed candidate.** Every class can still be lifted and reached at height two. The common basis can always be installed first at the minimum height in this four-type family.

Count unordered products and unordered intact blocks as in the [preceding calculation](campaign54_height.md). Edited blocks keep their names.

| Decision | Classes |
| --- | ---: |
| Height one, reached in the ordered model | 4,235,177,988 |
| Parity passes, minimum height two | 332,424 |
| Parity fails on joint labels with a viable intact frame | 349,841,268 |
| Even the intact frame fails modulo four | 44,089,920 |
| Total | 4,629,441,600 |

There are $840$ binary row bases for the intact blocks and $840$ column bases for the full label. Each of four sides and four singletons has three basis choices. The four triples are individual products. This gives $840^2 3^8$ classes. The [counts](../artifacts/campaign54/foursquare.json) include the number of labels changed and the sum over common frames, keeping a single shared choice throughout.

## A counterexample on only one changed label

Fix the common intact binary basis by rows $1,6,10,15$ and the label-15 basis by columns $2,11,13,14$, placing bit zero first. Leave every other label basis at identity. Each triple is a single product. Consequently the intact matrices $X,Y=X^{-1}$ are exposed up to signs, since the four triple bases are scalar units. By [sign removal](campaign54_height.md#removing-the-short-signs-when-minimizing-a-maximum) it suffices to use canonical short vectors.

At height one, choose row and column signs on a spanning tree of the support of $X$. This leaves

$$
 X=\begin{pmatrix}
 1&0&0&0\\
 0&1&1&0\\
 0&1&0&1\\
 1&1&b&c
 \end{pmatrix}.
$$

With both signs negative the determinant is three. With unlike signs an inverse entry has magnitude two. This forces $b=c=1$. The long factors of the full label now act as follows. On an output basis column the measured quantities, up to repeats and signs, are the four coordinates and the sums of coordinates $0,1$ and $2,3$. On a dual input row $r$ they are

$$
 r_1,\quad r_2,\quad r_1+r_3,\quad r_0+r_2.
$$

These follow by multiplying the canonical factors by $X$ and $Y$ on the intact blocks. With the prescribed binary columns the output bound leaves only

$$
 T=\begin{pmatrix}
 0&1&1&0\\
 1&-1&0&1\\
 0&0&y&z\\
 0&x&-y&-z
 \end{pmatrix},\qquad x,y,z\in\{-1,1\}
$$

after choosing a sign for each column. Every such $T$ is unimodular. In lexicographic sign order starting with $-1$, the maxima of the input quantities on $T^{-1}$ are

$$
                   3,\quad4,\quad2,\quad2,\quad2,\quad3,\quad3,\quad2 .
$$

So an integer lift at height one is impossible. The sixth case has only residues $0,\pm1$ in the actual factors modulo four. Replace the magnitude-three entries by the corresponding signed units. This gives a ternary solution modulo four with the **same binary products**. The resulting integer defect has 36 nonzero cells of magnitude four. The [checker](fiftyfour/signgap.py) builds both lists and tests every cell. Fifty-six false positives already occur on the one-label trials.

## Why the next bit suffices here

Let a ternary signing of the supplied binary factors solve the tensor equation modulo eight. The [linear calculation and parameter extraction](campaign54_integral.md) apply through this precision. Each triple has one term. Its normalized short entries at the three occupied bits are signs. Its central edited coordinates are units, so the extracted $P,Q$ are diagonal signs. Every column of $X$ and row of $Y$ is exposed up to a sign on the intact coordinates of that product. Take their ternary representatives. The entries of $XY$ have magnitude at most four, so $XY=I$ modulo eight forces integer equality.

Now use these integer matrices and signs in equation (1) of the classification. They produce an exact integer solution. Every entry of every short-bit group of that solution has magnitude at most two. This is immediate for groups of sizes one and two. For label 15 each long bit uses only two of the four corner types, even after applying the intact basis. The corresponding measured group in the proposed signing has magnitude at most four, simply by the number of terms. The difference is divisible by eight and has magnitude at most six. It vanishes. Summing proves exact equality of the proposed signing. This proof uses the types and the individual height constraint.

## Exhausting the common choices

The [frame enumeration](fiftyfour/fourbases.py) tests $\binom{40}4=91,390$ unordered quadruples of ternary projective columns by integer adjugates. There are 7,313 with ternary integer inverses. A further 104 have ternary inverses only modulo four, including eight with determinant of magnitude nine. In both tests the same eight binary row bases are missing out of 840. Normalize intact and edited coordinate signs along a spanning forest of the nonzero pattern. Retain all 985 resulting modular frames with their integer feasibility flags. Changing the signs of edited coordinates is harmless here. It corresponds to the same sign on a canonical pair line and changes none of the binary data.

For each frame and label write $W,B$ for the long factors before group mixing. Enumerate candidate columns $t$ with $Wt$ ternary and candidate rows $u$ with $uB$ ternary. For an exact lift each coordinate of either candidate has magnitude at most two. The [wrapper](fiftyfour/fourcolumns.py) checks for two-coordinate unimodular minors on disjoint pieces with entries of size at most one. For a modular lift use all four residues. Only columns with an odd entry can participate. Orient the first odd entry positively. At most 40 projective possibilities remain on either side since the long maps have independent binary columns or rows.

A tuple of columns works if and only if each column has a dual candidate annihilating the other columns and pairing to a unit sign with this column. Negate the corresponding row if needed. The resulting left inverse is a two-sided inverse. The same test modulo four uses zero residues and odd residues. The [enumerator](fiftyfour/fourcolumns.cpp) maintains the permissible dual rows while appending columns, pruning immediately at an empty intersection. It also checks connectivity under unit column additions for every exact option set. The [stored masks](../artifacts/campaign54/fourcolumns.json) retain the sets of feasible binary bases. For each binary intact frame, take the union of the Cartesian products of label choices across its integer signings. The [two counts](fiftyfour/foursquare.py) again use inclusion–exclusion and intersections of the surviving frame masks. Dropping the extra 104 modular signings of the common frame does not reduce the parity count. The additional choices come from local tests.

## Paths at heights one and two

The [7,313 bases](../artifacts/campaign54/fourbases.json) give a connected graph of 40,500 unit-addition edges with maximum distance six from identity. Transposing supplies the common row moves. At height one all viable solutions permit installing the common frame first, by this connectivity and the separate checks of the local graphs.

For height two include, for each of the eight missing binary bases, all first exits to it by a single signed addition from the connected graph. Up to column signs and order there are 80 per missing basis. Every exit and its inverse has height at most two. For each of the 832 other binary frames retain one height-one representative. For any one of these, label 15 admits all 7,313 vertices at height two, since each tested coefficient is a signed sum of at most two entries. Check the eight exits needed to cover the missing binary cases. For the other eight intact frames try transposes of the exits as common frames. Keep only the reachable component of the local graph at height two and test exits from that component. A suitable common choice works for all 840 local requests in each case.

On each of the eight smaller nonsingleton groups test the two nonidentity binary bases directly by a signed elementary addition. The [construction](fiftyfour/doubleheight.py) records the first feasible common choice, the number of reachable ordinary vertices, one exit per missing request and all sixteen signs in the [certificate](../artifacts/campaign54/doubleheight.json). Every exit includes its actual predecessor in the generating graph. There is no assumption that a final pair of bounded matrices automatically yields a bounded sequence of updates.
