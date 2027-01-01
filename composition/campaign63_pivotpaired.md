# LXIII · When one further incident reading changes the minimum

[Forecast](campaign63_pivotforecast.md) · [28 boards](campaign61_pivotmixed.md) · [One-sided minima](campaign62_pivotspare.md) · [Simultaneous convention](campaign63_pivotmultiples.md#simultaneous-calibration)

[First pass](sixtythree/pivotpaired.py) and [cuts](../artifacts/campaign63/pivotpaired.json) · [Repartition](sixtythree/pivotmeet.py) and [revised bills](../artifacts/campaign63/pivotmeet.json) · [Rank certificates](sixtythree/pivotextra.py) and [replacement rows](../artifacts/campaign63/pivotextra.json)

On the $256\times256$ sign board of the two pentagons keep all old groups, including the calibrated tests at both marked groups. Return both marked groups as matrices of rank at most one per position, over the rationals. A scalar contact $y$ with a marked group must now be $yI_2$. At the common cell it must be $y I_2\otimes I_2$. Buy only unoccupied Walsh addresses, one per additional dyad. The row and column selections are made together. Heights are unrestricted.

**Twenty-five of the 28 simultaneous prices are the sums of the separate minima. Three cost exactly one more.** The extra reading on boards 19, 23 and 26 forces the change from six to seven even with arbitrary rational factors.

| Earlier individual row + column | Boards | Joint minimum |
|---|---:|---:|
| $2+0$ | 9 | 2 |
| $2+1$ | 1 | 3 |
| $2+3$ | 14 | 5 |
| $2+4$ | 3 | 7 |
| $2+5$ | 1 | 7 |

## Test an alternative against the whole opposite board

Write $F_0,F_1$ for disjoint scalar answers supplying the diagonal of the row and $G_0,G_1$ for the column. Check all four values $F_i^\top H G_j$. Every opposite group stays in the test. The first pass finds 24 successes, using the previously exhibited column partitions on all groups with price at least three. Where a single scalar null direction remains, the [two eigenvalues](campaign63_pivotmultiples.md#why-changing-basis-cannot-make-a-smaller-integer-witness) determine the corresponding two cuts. The paired archive retains all of those answers at the applicable prices. It does not purport to count every minimum support on the higher-price columns.

On the other four boards the two-price row has exactly two possible supports. Each uses one pair of nonzero proportional residuals. Its old weights select the first address alone, while the disjoint other answer uses one reserved address and two spares. For example on 19, 21 and 23 the first is $e_{175}$, and the second must be either
\[
           e_{63}+e_{15}-e_{159}
              \quad\text{or}\quad
           e_{164}+e_{160}-e_{171}.
\]
Thus **every** rational row solution at this price is simultaneously diagonalizable with these entries, up to exchanging the two answers. This follows by the one-null-direction argument independently of the column, and conjugation preserves the target identity. Consequently the opposite matrix problem now has one extra scalar test with coefficient row $F_1^\top H$. This conclusion does not assume the column diagonalizes.

The mixed contact must be $-1$. Old answers give three correct cells of the four. The fourth equals $+1$ on 19 and 23 for either row, $+1$ or $+3$ on 26, and $-5$ on 21. **Board 21 can be repaired at the old price** by a new five-term column. Orient each candidate column by its proposed sign. A signed sum of five answers the original tests precisely when each row has two mismatches against its prescribed sign. Index pairs by the union and intersection of their mismatch masks, which determine their count at each row. After fixing one column and a pair, seek a second pair with the complementary counts and with the required remaining value at the extra test. The [witnesses](../artifacts/campaign63/pivotmeet.json) supply the actual five terms for both row choices. The separate lower bound still enforces five.

## Four spare matrices would force a scalar answer

Consider any of the six extended systems on 19, 23 and 26. Let $C$ be its four independent old columns, $w=(1,-1,1,1)/2$ the old weights, and $y=Cw$. The extended system includes the row just obtained. Each spare column splits as $Cx_j+r_j$ by solving on the four independent old readings. No $r_j$ vanishes. For spare matrices $U_j$ the residuals must cancel, and at each old coordinate $i$ we must have
\[
       D_i=\sum_j x_{ij}U_j ,\qquad \det(w_iI-D_i)=0 .
\]
If all $D_i$ have rank at most one, then $\operatorname{tr}D_i=w_i$ since $w_i\ne0$. Taking the traces of the residual equations gives an actual scalar solution on the spare addresses alone.

Here is why four active spares force that situation.

* If the four residuals have rank at least two, their relation space has dimension at most two. The four matrices therefore span at most a plane. If the determinant vanishes identically there, all $D_i$ have the required rank. Otherwise the plane has at most two projective rank-one directions, by the quadratic determinant. With a single direction the conclusion is immediate. With two, each direction separately requires cancellation of nonzero residuals, hence two distinct pairs of proportional residuals. For **every** such pair the projected correction has support at most two, checked on the actual columns. The supports have to cover all four indices since $w_i I$ has rank two. They are consequently disjoint. Each $D_i$ uses only one direction.
* If the four residuals have rank one, the four addresses belong to a single proportionality class. For each of the two row choices the class sizes counted by multiplicity $1,2,4$ are given below. Size four only occurs for the second choices on 19 and 23. Writing the relation as $\sum \lambda_j U_j=0$, in each old coordinate at least three of the four ratios $x_{ij}/\lambda_j$ agree. Subtract that common multiple of the relation. At most one dyad remains in $D_i$.

| Board | First row answer | Second row answer |
|---|---|---|
| 19 | 124, 30, 0 | 112, 28, 4 |
| 23 | 124, 30, 0 | 114, 27, 4 |
| 26 | 160, 12, 0 | 152, 16, 0 |

All counts cover 184 spare addresses. The verifier retains the projected pair directions and each four-class ratio table. Fewer than four active spares were already excluded by the separate lower bound.

## The scalar test and its reverse

On the original sign readings alone no three spare columns represent $y$. Thus a scalar solution on four has independent columns and all coefficients nonzero on the original readings. The [Cramer test](campaign62_pivotspare.md#when-a-scalar-partition-becomes-necessary) leaves just two absolute coefficient patterns, four halves or one two and three ones. Keep both signs for every candidate. Append its signed value on the extra reading, one of $\pm1,\pm3$. The original readings are normalized by their prescribed signs.

* For four halves each row has one mismatch. Two disjoint pairs must have complementary union masks and their extra readings must add to twice the prescribed one.
* For one coefficient two and three singles, the heavy mismatch mask is the complement of the union of any two light masks. The remaining light mask is their symmetric difference. Try every heavy reading and require the remaining exact signed sum.

No such list survives on these six tests. Together with the preceding argument this excludes a total bill of six, even allowing coupled nondiagonal column responses. An exploratory search also tried five-term continuations after four failed. It was stopped during the longer search. The final exclusion needs only the complete four-term test and retains five-term search solely for board 21.

Conversely, keep each old four-term column and change **the row**. Use $F_0$ as before and the following $F_1$.

| Board | New row answer |
|---|---|
| 19 | $-e_{82}+e_{111}+e_{146}$ |
| 23 | $-e_{46}-e_{70}-e_{199}$ |
| 26 | $-e_{46}+e_{79}+e_{198}$ |

All positions are unoccupied. Every old test is retained and all four cells now give $-1$. The row now costs three. This proves sharpness of seven without imposing a height bound in the exclusion. The numerical seven on 21 arises from a different obstruction, already present on a single side. In reverse, the [integer multiplier law](campaign63_pivotmultiples.md) shows that the same additional reading on a much smaller board can rule out a simultaneous solution solely at specified multipliers.
