# LX · Which Walsh readings force the forgotten side?

[Joint question 3](campaign60_plan.md) · [Predictions, including the failures](sixty/batch.md) · [Checks](../test_composition60_batch.py)

There is **no** $X_{7,7}$ over $\mathbb F_3$, even with arbitrary independent maps on the four sites. There is one over $\mathbb F_9$. The distinction gives a basis-independent obstruction to rational solutions with good reduction. It does **not** exclude all rational solutions.

With either half of the [golden example](campaign59_pentagon.md) fixed, its missing half is forced up to simultaneous change of matrix basis. This holds both in characteristic zero and over the field of nine elements. The labelled conic itself recovers the quadratic generator, even if its five scalar companions and every individual weight are hidden.

* [The arithmetic proof](campaign60_batchdistance.md) uses two responses at a time, eliminates both the scalar and the first nonscalar cases and returns to a trace test on rational site maps.
* [The inverse problem](campaign60_batchreturn.md) proves the rigidity assertion. In the rational span-eight case it reduces the non-scalar completion at five or six addresses to a uniquely testable conic. At seven there is at most one more projection to find. A small moment-curve control proves that distinction can be necessary.
* [Two conjugate copies](campaign60_batchreturn.md#two-copies-with-a-rational-opposite-side) with the golden matrices fixed on one side admit at least eight rational output coordinates on the other and at most thirty.
* The argument below concerns the **surviving** complementary ranks two and three. The new local rule at rank three constrains the *invertible* cells around a singular pivot. Its proof needs the unused addresses.

## A different rectangle at the surviving ranks

The equation on the sixteen binary addresses on each side is
\[
  \sum_{x,y}(-1)^{x\cdot y} P_x\otimes Q_y=I_7\otimes I_7,
  \qquad \operatorname{rk}P_x,\operatorname{rk}Q_y\le1.
\]
We write $H$ for the sign matrix and $P,Q$ also for the maps taking coefficient lists to matrix sums. The sites are independent. There is no auxiliary wire. In a minimal rational solution, minimizing span sum first and occupied slots second, [LIX](campaign59_gridend.md) has already eliminated sum sixteen. By [the singleton test](campaign59_twomarks.md) and [the component census](campaign56_fullspan.md) one is left with two possibilities up to transpose.

| Spans | Components | Rank on $\ker P\times\ker Q$ |
|---|---|---:|
| $7,7$ | Seven scalar groups on each side | 3 |
| $7,8$ | Seven scalars against five and a conic | 2 |

A pure pair is a scalar group with two nonzero weights $p_0,p_1$ at $x,x+D$. Use $q_0,q_1$ at $y,y+E$ opposite. Write $X_i=p_0+(-1)^ip_1$, $Y_j=q_0+(-1)^jq_1$, $Jp=(p_1,-p_0)$. Every direct reading $p^\top Hq$ is one. The complementary readings $U=(Jp)^\top HJq$ on **selected** pairs have rank at most the last column. Use only pairs with both channels nonzero for the following rule. Put
\[
   S_{pq}=U_{pq}/(X_0X_1Y_0Y_1).
\]
On singular sign cells ($D\cdot E=0$) this is $(-1)^{D\cdot y+x\cdot E}$ by the [two equations](campaign57_voidcells.md#two-equations-at-each-cell). On invertible cells it is never a sign by the [single-cell rational descent](campaign60_calibrationscells.md#a-single-forbidden-equality). This last statement uses neither global rank nor a rank-one hypothesis.

**Rule.** Every all-singular subrectangle has sign rank at most two. Choose a nonsingular two-by-two minor of those signs. Consider all rows singular on its two columns and all columns singular on its two rows. In this neighborhood the invertible cells are

* absent at $(7,8)$,
* the product of a row set and a column set, possibly empty, at $(7,7)$.

Indeed, take the Schur complement of the chosen pivot in the neighborhood. Its predicted entry is the product of a sign row, the inverse pivot and a sign column. The inverse takes any sign column to a signed coordinate vector, so the prediction is a sign. Every invertible cell disagrees. Every singular cell agrees by the all-singular rank assertion, proved below. Thus the support of the residual is exactly the invertible set. Its rank is at most zero or one respectively.

The [two rational controls](../artifacts/campaign60/batchdistance.json) satisfy every selected direct equality on actual disjoint Walsh pairs. They are partial boards. At rank two the normalized complementary readings are
\[
 \begin{pmatrix}1&1&-8/3\\1&3/5&-8/5\\1/9&-1&8/3\end{pmatrix}.
\]
The three sign corners in the upper left do not force the fourth. At rank three one can even have
\[
 \begin{pmatrix}1&-1&-1\\1&1&1\\-1&1&3/22\end{pmatrix}.
\]
The first two rows and columns form a pivot, but the lower right can be invertible. This explains the need for the new question in addition to the [rank-one calculation](campaign60_calibrationscells.md).

## An all-singular pivot of rank three

[Program](sixty/batchpivot.py) · [Every representative and calculated basis](../artifacts/campaign60/batchpivot.json)

Assume such a three-by-three pivot. Only $(7,7)$ needs consideration. The binary row and column difference spaces are orthogonal. Neither has dimension one. To see this suppose the row differences are all $D$. In column $j$ all rows use the same channel index $a=D\cdot y_j$. Direct equality forces
\[
            |X_{i,a}|=1/|Y_{j,x_i\cdot E_j}|.
\]
The two magnitudes at a pair differ since its two weights are nonzero. Thus for each fixed $a$, the partition of the three rows by $|X_{i,a}|$ determines the entire sign column up to global reversal, even if the partition is trivial. There are at most two projective sign columns. The opposite argument is identical.

Both spaces therefore have dimension two. The three row base points are distinct modulo their difference plane. Two pairs in one coset would have to be parallel by disjointness and would give identical sign rows. Likewise for columns. By affine changes with contragredient opposite linear part and the associated changes of weight signs, write $x=(u,v)$ and $y=(r,s)$ in two-bit pieces, with the three row $u$ and column $s$ values each $0,1,2$ in binary notation. The row differences are $(0,D_i)$ and the column differences $(E_j,0)$. Here the symbols $D_i,E_j$ denote two-bit words. Each line sees both channels on the three opposite labels.

### The two channel patterns

Color two cells the same when linked through repeated use of a channel, taking transitive closure. The channels of any pair must have different colors. The repeated positions in each row or column are determined by choosing its minority cell. The sign at a cell, up to reversing entire rows and columns, is negative precisely when the cell is a minority in just one of its lines. The `colors` routine tests the $3^6$ choices. Of 264 with nonzero sign determinant, 48 respect channel separation. Up to independent row and column permutations the two connected patterns, occurring 36 and 12 times, are
\[
  \begin{pmatrix}0&0&1\\0&0&2\\1&3&1\end{pmatrix},
  \qquad
  \begin{pmatrix}0&0&1\\0&2&2\\1&2&1\end{pmatrix}.
\]
This imposes no inequality between colors that never meet. In particular 2 and 3 in the first table may acquire equal magnitudes. One earlier prediction failed precisely because a fourth point in the quotient can select just two distinct minority magnitudes.

Here are the lift details. Shear $v$ by a linear function of $u$ and translate to put the first endpoint of every row at $v=0$. Three points in the two-bit quotient determine an affine function. A column's remaining lift is $r_j$ modulo its direction $E_j$. For the first table the direct product of signs around the top left square must be positive, giving equal lift bits for columns zero and one ($E_0=E_1=2$). No other alternatives need to be retained. Indeed keep each row pair fixed as a set, switching its endpoints by $\ell_iD_i$ with $\ell_i\in\{0,1\}$. This determines a further shear $v\mapsto v+Lu+\ell_0D_0$ with columns of $L$ equal to $\ell_iD_i+\ell_0D_0$ for $i=1,2$. On columns it shifts the lifts by $L^\top s+z$ for arbitrary two-bit $z$. The `lifts` routine gives masks $0,3,4,7$ for the first table and all eight for the second. Thus each feasible lift reduces to zero.

With these representatives all base dot products vanish. Consequently a color has one signed row channel and its reciprocal on columns. Use $1,a,b,c$ or $1,a,b$ after common scaling. Each variable is nonzero and the values in one row or column cannot agree up to sign. This is a genuine local family, for instance $1,2,3,4$ gives nonzero pair weights by taking half-sums and half-differences.

### The missing two pairs on each side

On every unused column address $y$, let $g_i(y)$ be its reading against the $i$th row pair. Then $g_0(y)\ne g_1(y)$. In the first table these two magnitudes either differ or are both one. In the latter case the unused positions in either of the first two column cosets have odd low bit and the signs differ. In the second table a common color of these rows occurs only at the first coset, where again the two signs differ on unused positions. The fourth coset selects different colors. The same holds on the other side. There are no singletons left. Four groups on ten available addresses need at least two pure pairs on each side.

For a proposed extra pair $y,z$, put $l=g(y),r=g(z)$ and
\[
   (w,v)=(r_1-r_0,l_0-l_1),\qquad m=l_0w+r_0v.
\]
Its only possible weights are $(w,v)/m$. Require $m\ne0$ and $l_2w+r_2v=m$. Test one extra pair on each side. At their crossing require direct equality and a zero Schur complement on the old sign pivot. In computing the latter, divide the old complementary rows and columns by their old channel products only. For example the normalized old row contrast at address $y$ is $-H(x+D,y)/X_{D\cdot y}$. The new pair can have a zero channel.

Apply all affine symmetries preserving the distinguished three pairs on each side as sets. The six old row positions span the affine space, so their pair permutations and flips determine the only possible linear parts and row translations. Test inverse transposes with every possible image of the first column endpoint. Use Laurent monomials to clear denominators and the [LIX elimination routine](fiftynine/projective.py) over the rationals. For each required nonzero polynomial $h$ adjoin $zh-1$ and eliminate $z$, rejecting a unit ideal. Keep any nonempty algebraic branch, without imposing rationality.

| Pattern | Crossings after removing identically zero denominators | Representatives | Surviving crossings without Schur | With Schur | Disjoint rectangles before / after |
|---|---:|---:|---:|---:|---:|
| First | 1,089 | 156 | 134 | 38 | 48 / 0 |
| Second | 1,764 | 175 | 96 | 0 | 0 / 0 |

A rectangle here requires all four crossings for two disjoint additional pairs on each side. Even allowing **different parameter values at every crossing** there is no such rectangle. The 48 weaker survivors carry no claim of simultaneous realizability. This proves the rank assertion and hence the rule.

## Replay and next test

Use Python with SymPy, mpmath, a C++20 compiler and Singular as in LIX. The three modules each take `--out FILE`. From the repository root run

- `python -B -m composition.sixty.batchpivot --out /tmp/pivot.json`
- `python -B -m composition.sixty.batchdistance --out /tmp/distance.json`
- `python -B -m composition.sixty.batchreturn --out /tmp/return.json`
- `python -B -m unittest -v test_composition60_batch`

For a larger test, use the neighborhood rule to select local pivots on the actual five-by-five pair grids. Return each candidate to the [one-sided inverse](campaign60_batchreturn.md). Reverse the test by imposing the [trace denominator](campaign60_batchdistance.md) on any rational reconstruction *before* attempting simultaneous lifting. None of these one-block restrictions excludes the [eight-copy rational batch](campaign60_bridgewalk.md).
