# Eleven rational coordinates and an odd obstruction on both mixed rectangles

[Predictions](sixtyone/pivot.md#can-an-asymmetric-scalar-assignment-improve-nine) · [Five-vertex and eleven-outside purchases](campaign61_pivotorbits.md) · [Matrix obstruction](campaign61_pivotblocks.md) · [Code](sixtyone/pivotpacked.py) · [Orders and local supports](../artifacts/campaign61/pivotpacked.json)

Keep the known side golden on the first independent block and conjugate on the second. The earlier total was eight. The [first return](campaign61_pivotorbits.md) changed the eleven-square to reach nine. **Two more independent coordinates** come from changing both mixed rectangles. Each of the two mixed rectangles admits **exactly two** independent answers, even with arbitrary rational rank-one matrices on all 55 sites. In particular a successful second purchase there must break the old orbit rule even when the opposite factor on each orbit can vary freely.

This uses all the original sixteen addresses on each side per block and one rank-one matrix per ordered pair of addresses. Each occupied position in our construction serves a single output coordinate. The [quadratic obstruction](campaign61_pivotblocks.md#four-outputs-on-the-mixed-rectangle-are-impossible) first ruled out four. Below, three fail by a separate cubic argument that also improves the bounds on the full problem. The eleven-square unrestricted and the full sixteen-square unrestricted are still open.

## Recover the available readings first

Use the same sets $V,E,D,G$ as in the [orbit calculation](campaign61_pivotorbits.md#how-to-buy-nine). For the five rows name the vertices $V_i$ in the given order for known rows and **$V_{2i}$** for known columns. This changes their incidence coordinates exactly by a two-use slope. On the eleven columns keep $0,D_i,E_i$ in that order. Write $w,d_i,e_i$ for the five-vectors of coefficients at those columns, multiplied by five. The five-cycle adjacency matrix is $A$.

The full scalar equation on $V\times G$ is equivalent over the rationals to
\[
  \mathbf1^\top w=\mathbf1^\top d_i=1,\qquad
  e_i=w+A(w-d_i),\qquad \sum_i d_i=(3I+A)w.
\]
Thus one free column fixes an aggregate and the two readings of each date must agree with that same column. A candidate from this linear family still has to meet the support restrictions.

To check the law, form the 55 rational columns from both golden coefficients of the complete two-block equations. Rank modulo seven is 35. The displayed family has dimension 20. The checker verifies a spanning affine list. For each of the five coordinate choices of $w$ take three copies and the two neighbors as the $d_i$ list. At $w$ the first coordinate vector also add each difference with another coordinate separately at each of the first four $d_i$, subtracting the same change at the last. These are sixteen independent changes. All 21 base and variation tests give the identity. The code repeats the unmodified base when the difference vanishes. Together these checks and the rank bound prove necessity and sufficiency without any height assumption. Transpose the answers for $G\times V$, also checked directly.

## Two supports that share no position

Write $u_i$ for a coordinate vector, indices from zero. The rows below specify two answers. Their $E$ columns are then determined by the law.

| Column | First | Second |
|---|---|---|
| $0$ | $u_0$ | $u_2$ |
| $D_0$ | $u_0+u_1-u_3$ | $u_2$ |
| $D_1$ | $u_0+u_1-u_3$ | $u_4$ |
| $D_2$ | $u_0$ | $u_3$ |
| $D_3$ | $u_3$ | $u_1+u_2-u_4$ |
| $D_4$ | $-u_1+u_3+u_4$ | $u_2$ |

Every displayed column has sum one. For example $E_0$ gives $u_4$ and $u_2$, while $E_1$ gives $u_4$ and $-u_0+u_1+u_2$. Negative coefficients are deliberate. All eleven columns have disjoint supports between answers. The total on the four rectangles is $5+2+2+2=11$, retaining the actual matrix identity on both known blocks.

## Three scalar answers cannot fit

Every column of every answer has sum one. On three disjoint answers, at every column their three nonempty supports therefore have total size at most five. In particular at the origin some answer has singleton support. Rotate it to $w=u_0$. With a second singleton, reflect so that singleton is $u_1$ or $u_2$. The third support may be **any** nonempty subset of the remaining three. If both other supports have size two, use all three partitions of the remaining four positions. This gives seventeen cases with harmless repetitions.

Consider just one $D,E$ pair. For each possible support triple at the origin, the [local check](../artifacts/campaign61/pivotpacked.json) makes no assumption that the weights on the two other answers remain the same at different dates. Despite this relaxation, for the marked first answer it forces
\[
                               d_1+d_3\le0,
\]
where subscripts in this inequality refer to the **positions within this one column**. Indeed the only possible $d$ that need be retained are
\[
                 u_0,\ u_2,\ u_4,\ u_0+u_1-u_3,\ u_0-u_3+u_4.
\]
But adding the inequality on five dates gives at most zero, whereas $(3I+A)u_0$ gives **one**. This is a joint obstruction. Rechecking the local equation more accurately on a single date cannot restore the third answer.

For reproducibility, for each scalar answer at one date take every nonempty support of size at most three for $d$ and for $e$. In the five rows of $(I+A)w-Ad-e=0$ and the two sum constraints keep only the proposed columns. Use exact integer elimination. Drop inconsistent systems and those with a necessarily zero occupied coefficient. Retain even undetermined coefficients on the other two answers. Now join the three lists, requiring disjointness in **both** $D$ and $E$. Each surviving first answer has uniquely determined weights. The archive gives the actual compatible support tuples as five-bit masks and the resulting vectors. Every step uses only the five-cycle and the observed column sums after the independent Walsh verification.

## No three even with arbitrary rational rank-one answers

Assume three are possible. A larger purchase also gives three after taking a principal submatrix. Use the same linear equations now **entry by entry**, with sums of matrices equal to $I_3$. Write $W_j$ for the five rank-at-most-one origin matrices, and $D_{tj},E_{tj}$ for the others at date $t$, vertex $j$. For any vertex $i$ let
\[
  C_i=W_{i-1}+W_i+W_{i+1}
     =D_{t,i-1}+E_{t,i}+D_{t,i+1}.
\]
It is independent of date.

Whenever a matrix $C$ of size three is the sum of three rank-at-most-one matrices, **each** summand $H$ satisfies $\operatorname{tr}(\operatorname{adj}(C)H)=\det C$. Indeed in $\det(C+(u-1)H)$ each of the three column factors and each of the three row factors is needed once, giving $u\det C$. Differentiate at one. This identity is valid for a singular $C$ too.

Apply it to $D_{t,i+1}$ and sum over dates. The five-date equation gives
\[
 \operatorname{tr}\big(\operatorname{adj}(C_i)(W_i+3W_{i+1}+W_{i+2})\big)=5\det C_i.
\]
Subtract the first four contributions, now using the origin triple. Thus the same trace identity holds for $W_{i+2}$. The other neighbor gives it for $W_{i-2}$.

For a pair $a,b$ of omitted vertices write
\[
 x_{ab}=\det\left(\sum_{j\ne a,b}W_j\right).
\]
These ten numbers sum to one by expanding the determinant of $\sum W_j=I_3$. Whenever $a,b$ are adjacent, their complement is a consecutive triple with sum $C_i$. Inserting $W_a$ one position at a time gives
\[
  x_{ab}=\operatorname{tr}(\operatorname{adj}(C_i)W_a)
         =\sum_{j\ne a,b}x_{jb}.
\]
Thus at vertex $b$ the sum of all incident values equals $2x_{ab}$ for either adjacent $a$. All five edge values are equal. The two remaining incident values at each vertex must sum to zero. Since the five diagonals make an **odd cycle**, they must all vanish. The edge values are therefore $1/5$.

But write $W_i=u_i v_i^\top$. Each $x_{ab}$ is the product of the two remaining three-column determinants. Take the two-dimensional kernels of the $3\times5$ matrices of the $u_i$ and of the $v_i$. Represent each kernel by a two-row basis. A three-column determinant is nonzero exactly when the two complementary columns of this basis are independent. Indeed a dependence on the three original columns is precisely a nonzero kernel vector whose other two coordinates vanish. In either two-row basis every consecutive pair is independent. Thus all five columns give projective points, with equalities allowed only along diagonals. Equalities in one basis form a **matching** since among any three vertices two are adjacent. Each diagonal must be covered by at least one of the two matchings, for its volume is zero. Two matchings can cover at most four diagonals. This contradiction proves the assertion.

The [certificate](../artifacts/campaign61/pivotpacked.json) also records all ten homogeneous equations and the coverage counts for every pair of possible equality patterns. No positivity, nonzero weight assumption or division by a three-column determinant was needed.

## Back to the full grid

Use the [outside common kernel](campaign61_pivotblocks.md#the-marginal-equations) $X$ of dimension $h$, $D=(Q_*-I)|_X$, $d=\operatorname{rk}D$, and $Y=\ker D$. The earlier argument gives $h\le8$. We now prove **$h\le7$**, sharp for the eleven-coordinate example because the five vertex answers and the two answers on $V\times G$ all lie in $X$.

Suppose $h=8$. We have $3\le d\le5$. At $d=5$ the five terms in each vertex column vanish on $Y$ by saturation, leaving the impossible three on $V\times G$. At $d=4$ restrict to $Y$ and project modulo $\operatorname{im}D$. Each vertex column disappears by the [same product rank argument](campaign61_pivotblocks.md#the-return-to-arbitrary-supports). This time $\operatorname{im}D$ may meet $Q_*X$, but in dimension at most one since their sum contains $X$ and their dimensions add to at most nine. As $Y\subset Q_*X$ the surviving target still has rank at least three. This also fails.

At $d=3$ we have $X=\operatorname{im}D\oplus Q_*X$ and $Y=Q_*X$ has dimension five. Make the same restriction and choose an output projection to $Y$ identical on $Y$ and zero on $\operatorname{im}D$. In any vertex column the five restricted factors before this operation have left and right ranks at least three and sum of ranks at most eight. Each left span contains $\operatorname{im}D$ and each right span contains the row space of $D$. Thus if either dimension is three all five terms go to zero. Otherwise both dimensions are four and the projected terms are all multiples of one rank-one matrix $T_j$ for column $j$. Write these as $\alpha_{ij}T_j$. For each nonvanishing column its rational vector $\alpha_{\bullet j}$ is nonzero with sum zero.

We can detect all these columns at once. The [actual row-space checks](../artifacts/campaign61/pivotblocks.json) give ranks three on $V$, six on $G$, eight in total and five on $V$ after adjoining the conjugate rows. Both column spans on $V$ and $G$ contain the target identity by summing their columns. Hence their intersection is exactly the identity line. Functionals on the full span vanishing on the $G$ columns restrict on $V$ to all the readings there with sum zero. Every nonzero rational $\alpha$ with sum zero has a nonzero pairing with some such reading. Otherwise the combination $\sum_{i\in V}\alpha_i M_i$ is a multiple of the identity. Subtract an appropriate constant from $\alpha$ to obtain a kernel vector. The vertex-indicator functional has constant value one there and is nonzero on the identity, so that constant must be zero. Conjugate and use the stacked rank five, a contradiction. On the other block every vertex has some nonzero reading in this space by cyclic transitivity.

Choose one such functional on each block avoiding the finitely many vanishing conditions simultaneously. Their product kills the target and everything involving $G$, leaving
\[
                         \sum_j c_j T_j=0
\]
with every retained $c_j$ nonzero. The left and right ranks of these terms therefore add to at most the number of terms, at most five. One is at most two. The ranks are unchanged on extending the rational field. Project out that common left span or restrict to the common right kernel, as appropriate. This kills every vertex term, leaving an identity of rank at least three on $V\times G$ alone. The empty family would give the same contradiction immediately. This finishes the proof.

Consequently, if either outside marginal rank is $r$, the [previous estimate](campaign61_pivotblocks.md#the-return-to-arbitrary-supports) improves to $2N\le190-9r$. Thus the upper bounds at $r=16,15$ are **23, 27** respectively. With outputs required separately on the four rectangles the upper bound is now **19**, from $5+2+2+10$. The [saturation test](campaign61_pivotsaturated.md) subsequently treats the unrestricted case, including two outside ranks fourteen at target size thirty.

## Return to context discovery

The arithmetic support problem supplied an averaging rule, which forced a global price from local incidence. In the other direction the [two-use code](campaign60_lagcurve.md#recovering-the-walsh-labels-from-the-two-use-optimum) supplied the relabelling that gives the same rule on both golden placements. Holding the vertices in their original order is a negative control on the second placement. Each order then misses 75 of the 81 potentially nonzero block pairs. Applying the doubled order to the first placement misses 78 and 69 respectively. The determinant argument recovers the odd obstruction of [dated offers](campaign61_choicesexpiry.md) directly from a matrix request. The odd cycle first forbids signed cancellation, then forbids covering the surviving zeros by two matchings.

Try this in reverse by imposing on an odd offer ring the requirement that a witness losing a pair be certified by dependence of the remaining columns of one of two matrices, with consecutive omissions protected in both. On the five-cycle the obstruction above excludes that pair of readings even if every required dependence can be purchased separately. On the golden grid ask how the two forced vertex rank-sixteen decompositions can coexist when **both** outside ranks are fourteen. In that case every vertex row and column has an independently saturated basis. Their mutual compatibility is essential.
