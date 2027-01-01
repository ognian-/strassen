# LXII · Unoccupied Walsh addresses on the two pentagons and rational rectangles

[Prediction](campaign62_pivotforecast.md) · [LXI reverse marks](campaign61_pivotmixed.md) · [LXI partial boards](campaign61_pivotrect.md) · [Verifier](sixtytwo/pivotspare.py) · [Physical addresses and factors](../artifacts/campaign62/pivotspare.json)

## The charge

Keep the opposite list of scalar probes fixed. Restore one marked group, replacing each of its scalar responses $y$ on the opposite list by $yI_2$. Each physical address of the marked group supplies one rational matrix of rank at most one. Every address allocated to any original group stays reserved, even when its weight happens to vanish. Buy new addresses from the unused positions on the **same** Walsh board, one distinct slot per dyad. Their signs against every opposite group are fixed by their actual positions. Charge the number added, with no reallocations from other groups. Compare endpoints separately.

| Marked group | Zero | One | Two | Three | Four | Five |
|---|---:|---:|---:|---:|---:|---:|
| Rows of the 28 reverse marks | 0 | 0 | 28 | 0 | 0 | 0 |
| Columns of the 28 reverse marks | 9 | 1 | 0 | 14 | 3 | 1 |
| Either side on the two rational partial boards, twelve groups | 0 | 0 | 12 | 0 | 0 | 0 |

All are exact for unrestricted rational dyads in this contract. The previous nine zero-price splits are retained. The single-spare case is board 10, column position 56. Four slots are necessary on boards 19, 23 and 26. The five-slot column of board 21 uses
\[
                   -C_0-C_9+C_{36}+C_{56}-C_{249}=y.
\]
Use the original scalar solution on the first coordinate, this one on the second. On the first board the restored row previously forced address 175. It now pairs that answer with $C_{63}+C_{15}-C_{159}$. Position 63 already belongs to that row. The [506 and 538 return](campaign62_choicesrelay.md) tests what changing the orientation of the same kind of comparison does at the actual repayment and quotation dates. Buying more addresses at a fixed calibration and redistributing those comparison dates are different rights.

## Exact small-support tests

After omitting the nine old successes, let $C$ denote the independent original scalar columns at the marked group, $w$ the unique weights there and $y=Cw$. Each column includes **all** opposite readings, including every mixed one. Split any candidate column as $Cx+r$ by selecting independent rows of $C$, solving there and retaining the residual on the entire list.

One extra dyad $U$ is forced to vanish if $r\ne0$. For $r=0$ the original matrices must be $w_i I-x_i U$. Zero determinant is equivalent to
\[
                  x_i\operatorname{tr}U=w_i
                  \qquad(w_i\ne0).
\]
Use a diagonal dyad of that trace. For two extras with independent residuals both vanish. With proportional nonzero residuals their matrices must be proportional in a fixed ratio, so combine the cancelling columns and apply the one-dyad test. If only one residual vanishes it is the only one available.

When both residuals vanish, let the column coordinates be $x,z$. Put $p=\operatorname{tr}U,\ q=\operatorname{tr}V,\ r=\det(U+V)$. The necessary equations for the old matrices are
\[
           w_i x_i p+w_i z_i q-x_i z_i r=w_i^2
\]
including zero weights. They are sufficient with no square-root test. For any rational solution take
\[
          U=\begin{pmatrix}p&1\\0&0\end{pmatrix},
          \quad V=\begin{pmatrix}0&0\\pq-r&q\end{pmatrix},
          \quad M_i=w_iI-x_iU-z_iV .
\]
This covers all the one- and two-price entries. The checker factors each witness into actual operands and tests all four matrix entries against every incident group.

## When a scalar partition becomes necessary

In each remaining column test all $w_i$ are nonzero and **every** spare column has nonzero residual. For up to three active spare matrices choose a functional nonzero on each residual, possible over the rationals. Applying it gives a relation with every coefficient nonzero among these rank-one matrices. They must have a common image or common row space. Indeed a sum of two independent dyads can have rank one only when a factor direction is shared. Thus every linear combination has determinant zero. At each old position the determinant condition now forces the sum of the spare traces weighted by the corresponding projected coordinates to equal $w_i$. The traces also cancel the residual. In other words, the spare columns by themselves represent $y$. This is sufficient too by splitting the diagonal entries.

On board 21 even **four** spares must provide such a scalar answer. Among 184 eligible columns the nonzero residual directions comprise 140 singles and 22 pairs. Four distinct residuals have rank at least two. At rank at least three every solution uses proportional matrices. At rank two they live in a matrix space of dimension at most two. If the determinant vanishes identically there the trace argument still applies. Otherwise the projective line has at most two rank-one directions. Each used direction needs a vanishing residual combination of its own. Excluding a single common direction and solutions using at most three spares, this requires two proportional pairs. Combine each pair at the ratio cancelling its residual and apply the two-dyad linear criterion. All $\binom{22}{2}=231$ choices fail.

Here $y$ and all candidate columns have entries $\pm4$. Divide row by row by $y$. A minimum scalar representation with $m$ columns has independent columns and all coefficients nonzero. Restrict to $m$ independent rows and flip column signs to make the first row positive. Cramer's rule on the remaining $m-1$ distinct sign rows gives absolute coefficients
\[
        m=3:\ (1,1,1),\qquad
        m=4:\ (1/2,1/2,1/2,1/2)\ \text{or}\ (1,1,1,2).
\]
The verifier enumerates the seven or fifteen possible further rows and all such square systems. Orient each column by its coefficient. The mismatches against $y$ must partition the rows for the first two patterns. For the last pattern, a row mismatched by the heavy column has no other mismatch and each remaining row has exactly two. Given two light masks the third is their symmetric difference and the heavy mask is the complement of their union. The exhaustive tests cover both orientations of every unused column. They yield fourteen triples and three minimum quadruples by board count, with neither pattern possible at four on board 21. The displayed five-term identity closes the last lower bound. On these scalar splits the spare coefficients have height at most two, measured as the larger of absolute numerator and positive denominator.

## A paid change of basis at fixed support

On the second [rational board](../artifacts/campaign60/batchdistance.json) for the column at $(0,4)$ the only successful pair of spares is $(8,12)$. In this order the four scalar columns have the form $(1,1,t)$ with
$t=2,-2,-22,22$. All must return $(1,1,1)$ collectively on each diagonal and zero on both off-diagonals. The generic determinant construction above gives operands of height 2415. The three ways to split the four slots between two disjoint scalar answers do much better.

| Pairs | Coefficients in order | Maximum height | Common denominator |
|---|---|---:|---:|
| $(0,4),(8,12)$ | $(3/4,1/4),(21/44,23/44)$ | 44 | 44 |
| $(0,8),(4,12)$ | $(23/24,1/24),(7/8,1/8)$ | 24 | 24 |
| $(0,12),(4,8)$ | $(21/20,-1/20),(23/20,-3/20)$ | 23 | 20 |

The last cut is integral at both 3 and 11. Transporting a fixed scalar answer by a reciprocal scaling of its two factors cannot remove a denominator at 11 from their product. A different choice of which slots jointly supply one reading does remove it. The exact height comparison is restricted to these three diagonal splits. The stored witnesses on the other eleven groups have maximum operand heights $3,3,3,3,3,8$ and $12,12,12,44,44$, with the opposite list unchanged. On the mixed boards the returning row operands have height one and added column solutions use height at most two. These local prices give neither a simultaneous two-sided rectangle completion nor a good-reduction claim for the full old complementary table.
