# LX · Three singular corners force the fourth

[Prediction](sixty/calibrations.md#before-the-seven-cell-graph-test) · [Earlier six-cell result](campaign59_seventh.md) · [Address computation](sixty/calibrationscells.py) · [New cut](sixty/calibrationscell.cpp)

**Scope of the new cut.** This is an independent local test when the complementary reading has rank one. The [LIX elimination](campaign59_gridend.md) already excludes all minimal rational solutions at span sum sixteen. For the surviving sums fourteen and fifteen, use the [rank-three and rank-two tests](campaign60_batch.md). The rectangle law here also applies to restrictions where the complementary rank drops to one. No such drop is assumed in the full surviving problem.

In the unmarked four-site Walsh problem a restriction to rational weights forces the **singular cells inside the support of the complementary pairing to form disjoint complete rectangles**. This criterion applies at any size. It uses both the direct scalar and the complementary relation. Dropping either loses the obstruction.

Use the [pair conventions](campaign57_voidcells.md#two-equations-at-each-cell). On a singular cell with weights $p,q$, define the two channels $X_0=p_0+p_1,\ X_1=p_0-p_1$ and likewise $Y_0,Y_1$. The direct reading is one and
\[
 |U_{ij}|=|X_0X_1Y_0Y_1|
\]
for the complementary reading. On an invertible cell $|U_{ij}|=1$. Assume $U$ is nonzero and of rank one. On its supporting rectangle three singular corners force the same product identity at the fourth by cancelling the common row and column factors. We show that an invertible cell with that identity is impossible over the rationals. A path of singular cells then fills its whole rectangle by induction.

## A single forbidden equality

Reorder channels within each pair so the direct reading on an invertible cell is $\pm X_1Y_1(xy+x+y-1)/2$ where $x=X_0/X_1,\ y=Y_0/Y_1$. All channels are nonzero if their product has magnitude one. Neither ratio can be $\pm1$ since both address weights of each pair are nonzero. Unit magnitude would give
\[
  (xy+x+y-1)^2=4|xy|.
\]
Write $2z=xy+x+y-1$. We produce a rational $t$ with $t(t-2)$ and $t^2+1$ both squares.

* For $xy=z^2$, put $t=(z^2-1)/(2z)$. Then $t(t-2)=(x-y)^2/(4z^2)$ and $t^2+1=(z^2+1)^2/(4z^2)$.
* For $xy=-z^2$, put $t=(1+z)^2/(2z)$. Then $t(t-2)=(z^2-1)^2/(4z^2)$ and $t^2+1=(x-y)^2/(4z^2)$.

At $t=0$ both cases give $x=\pm1$. Otherwise $1-2/t=w^2$ for some rational $w$, so $w^2\ne1$, and $(w^2-1)^2+4$ is a square. The case $w=0$ would require a square root of five.

## A short rational descent

Let $v=w^2>0$ with $v^2-2v+5$ square. We show $v=1$. Take
\[
 u=2(v-1+\sqrt{v^2-2v+5}),\qquad f(u)=(u^2+4u-16)/(4u).
\]
Then $v=f(u)$, so $u(u^2+4u-16)$ is a square. In lowest terms the denominator of $u$ is a square since it occurs cubed and there is no cancellation. The numerator and the homogeneous quadratic share no odd prime. Thus $u$ is a signed square or twice a signed square. The latter is impossible. Substituting $\pm2m^2/n^2$ with coprime $m,n$ requires
\[
  \pm2m^4+4m^2n^2\mp8n^4
\]
to be an integer square. This is 2 modulo 4 for odd $m$ and 8 modulo 16 otherwise. Replace $u$ by $-16/u$ if necessary, preserving $f$ and making $u$ a positive square.

Now take $r=(u+2+\sqrt{u^2+4u-16})/2$, which is rational because $u^2+4u-16=4uv$. Then $u=r-2+5/r$ and $r(r^2-2r+5)$ is a square. The same coprimality test leaves a square or five times a square. Replace $r$ by $5/r$ if necessary, preserving $u$. This supplies another positive square solution and
\[
 v=\frac{(r^2-5)^2}{4r(r^2-2r+5)}.
\]

For $r=a/b$ reduced, let $H=\max(a,b)$. The unreduced numerator $(a^2-5b^2)^2$ and denominator $4ab(a^2-2ab+5b^2)$ have common divisor at most $400$. Any common odd prime divides $a$ or divides $2b(5b-a)$, hence must be five. At five the unsquared difference has valuation at most one. At two it has valuation at most two by reduction modulo eight. At least one of the numerator and denominator is $\ge 16H^4/81$. Use the numerator if either $a$ or $b$ is below $H/3$, and otherwise use $a^2-2ab+5b^2\ge4b^2$. Thus the reduced height of $v$ is at least $H^4/2025$, strictly greater than $H$ if $H\ge13$. The possible positive reduced square ratios of height at most twelve have numerator and denominator drawn from $1,4,9$. Only one passes, namely $1$, and its image is again one. This proves the assertion by descent.

## From the graph to addresses

Take exactly seven invertible cells among the five by three or four by four pairs of the [dimension sixteen problem](campaign59_sixcells.md). Rows and columns incident to invertible cells are active. Their rectangle contains at least one singular cell, since neither dimension can be seven. A further active row with no invertible cell would reach every active column by singular cells. Together with that earlier singular cell the closure rule would force a row incident to an invertible cell to be entirely singular. Thus every row without an invertible cell is inactive, and likewise on the column side.

On an inactive row some channel must vanish. Indeed the existing active singular cell has a column with both channels nonzero. The inactive row's direct reading must therefore select the same nonzero channel at every opposite address. Those addresses lie in a single affine hyperplane with normal the row pair's binary difference. There are at least six opposite addresses, too many for two independent hyperplanes. A second inactive pair with the same normal is retained. Equal channels up to sign would be excluded by translation, but the selected opposite channel can change. If a column is inactive there can be at most eight row addresses.

## Count before solving any remaining weights

Keep the same minimal unmarked hypotheses as the [six-cell test](campaign59_seventh.md). Work with the actual address populations, two disjoint addresses on each paired vertex on the relevant side, and include the inherited multiplicities of translations, linear changes and pair reorderings. Transpose the five-by-three orientation if needed. The first count is compared directly to the earlier uncut population. Apply the new rectangle and inactive-axis restrictions before the old direct sign, magnitude and common pivot sign tests. On invertible cells both endpoint pairs necessarily occur in the support of $U$. On singular cells of that support the same endpoint signs must serve all the complementary readings. Rows on separate cells cannot select unrelated pivots.

| Shape | Seven invertible | Rectangle and inactive tests | Direct signs | Magnitude ties removed | Common pivot |
|---|---:|---:|---:|---:|---:|
|5 by 3|154,182,389,760|7,763,374,080|6,380,236,800|2,332,753,920|388,362,240|
|4 by 4|246,790,225,920|3,124,101,120|1,718,599,680|139,345,920|0|

There are [351 address lists](../artifacts/campaign60/calibrationscells.json) after symmetry in the former case. The [inherited full channel check](fiftyseven/_magnitudes.py) removes 152 for a forbidden zero and 8 for a forced copy. The 191 left contain **three** shapes.

| Row degrees on invertible cells | Column degrees | Lists |
|---|---|---:|
| $1,1,1,2,2$ | $2,2,3$ | 176 |
| $1,1,1,1,3$ | $1,1,5$ | 9 |
| $0,0,2,2,3$ | $1,3,3$ | 6 |

The final shape is why an inactive pair cannot just be suppressed. The full signed equations on these lists reduce to 32 classes under the [same allowed transformations](fiftyeight/calibrations_classes.py). Each has eight channel groups, with one common rescaling to fix. Use [exact elimination](sixty/calibrationslift.py) on the seven remaining parameters. The direct and complementary equations must hold together. Divide out only those factors known nonzero by the channel, actual-support and pivot requirements. A unit, the unit ideal or a forced vanishing of one of these factors is a contradiction.

The unassisted Walsh problem retains the [44 construction](campaign57_scalarcells.md), the [50](campaign55_fiveaxes.md) and [54](campaign54_wires.md) exclusions, and the [real six-cell completions](campaign59_seventh.md#closing-the-conic). Neither the [additive branch price](campaign60_calibrationssupport.md) nor a [real purchased-address count](campaign60_calibrationspolar.md) is a construction in the smaller category.


## Closing the last 32 classes

[Elimination results](../artifacts/campaign60/calibrationslift.json) · [Independent checks](../test_composition60_calibrationswires.py)

The [earlier elimination procedure](fiftynine/sixlift.py) works here without an added ranking heuristic. Of the 32 classes, ten give the unit ideal immediately (38 lists). Seventeen force the vanishing of a forbidden factor (132 lists). Four of these force $a=0$, thirteen force $b=0$ in the ordered channel coordinates. The last five survive sequential inversion of the compulsory factors. Their elimination ideals, in zero-based archive order, contain the following equations.

| Class | Lists | Necessary equation |
|---:|---:|---|
|2|8|$g^2+1=0$|
|17|4|$d^2+1=0$|
|24|4|$f^2+1=0$|
|28|4|$g^2+1=0$|
|30|1|$2g^4-8g^3+7g^2+2g+1=0$|

For the last equation set $z=g-1$. Four times the left side becomes $(2z^2-5/2)^2\cdot2+7/2$, strictly positive. Thus even over the reals none of the **remaining** scalar systems works. The singular-rectangle cut that led to them required rational coefficients throughout. It would be invalid to conclude a real seven-cell exclusion for lists discarded by that cut.

**The local test rules out exactly seven invertible cells on these rank-one complementary rectangles over the rationals.** With the earlier exclusions for counts zero through six, this gives a conditional lower bound of eight using only the listed tests. Whether this *test* alone excludes the next shell, including an entirely invertible active rectangle, is separate from the previously settled sum-sixteen question. Primality of the count seven was used to rule out such a rectangle. A useful reverse test is to mark one pair on the same address lists and locate precisely which common complementary equation is then lost.
