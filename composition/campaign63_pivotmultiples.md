# LXIII · A complete multiplier law at two simultaneous returns

[Forecast](campaign63_pivotforecast.md) · [Rational boards](campaign61_pivotrect.md) · [Endpoint prices](campaign62_pivotspare.md) · [Simultaneous groups](sixtythree/pivotpaired.py) and [all cuts](../artifacts/campaign63/pivotpaired.json) · [Integral verifier](sixtythree/pivotmultiples.py) and [sparse requests](../artifacts/campaign63/pivotmultiples.json)

## Simultaneous calibration

Use the actual sign matrix $H_{ij}=(-1)^{\langle i,j\rangle}$ on 16 rows and columns. Keep the two [partial rectangles](../artifacts/campaign60/batchdistance.json) with their fixed three row and three column groups. All nine scalar contacts are one. Name a row group and a column group. One may replace the weights of each by matrices of rank at most one at its own addresses plus the newly purchased, previously unoccupied addresses on that side. The two sides have separate wires. Retain all original opposite scalar tests, **including** the scalar reading at the marked opposite group. If the desired responses are $S,T$ also require
\[
             \sum_{i,j} H_{ij}\,M_i\otimes N_j=S\otimes T .
\]
This measures both local returns on one common board. It keeps the old list available for calibration. It does not demand that both matrices inhabit one two-dimensional factor.

At $S=T=I$ over the rationals, every one of the eighteen choices costs **two row plus two column addresses**, by the previous independent minima and these common witnesses. Use the original weights for the first coordinate in each group. The second may use the following two new addresses alone, **independently of which row and which column will be called**.

| Board | New row weights | New column weights |
|---|---|---|
| First | $-e_3/2+3e_5/2$ | $e_1/3-2e_3/3$ |
| Second | $-10e_5+12e_{15}$ | $(21e_8+23e_{12})/44$ |

The old first-coordinate weights are always retained here. The archive tests the other diagonal cuts too. Of the independent minimum cuts listed for the first board exactly three combinations per marked cell are compatible. On the second board there are three at the first column and one each at the other two. Thus the [denominator change at fixed support](campaign62_pivotspare.md#a-paid-change-of-basis-at-fixed-support) at column $(0,4)$ still works with a simultaneous row return. In particular one may retain height 23 instead of 44 on that column alone even after testing the additional incident row.

## The exact integral tariff

On the first rectangle fix **any** of its three row groups, and column $(0,8)$ with weights $(-1,2)$. Keep the other groups rational at their original values. Require all returning matrices to have integer factors and take $S=T=sI$, $s$ a positive integer. The least total number of new addresses is
\[
             \boxed{6-[2\mid s]-[3\mid s]} .
\]
The same result holds for two different sparse targets
\[
      S=s\begin{pmatrix}0&1\\1&0\end{pmatrix},
      \qquad T=s\begin{pmatrix}1&1\\0&1\end{pmatrix}.
\]
In fact either side can be multiplied on the left by any integer unimodular matrix, preserving rank, integral factors and the common contact in both directions. The table gives fixed extra inputs before the row name or the choice of these output transformations is announced. Integer postcomposition applies to the corresponding output vectors.

| Base multiplier | Extra row vector $A$ | Extra column vector $B$ |
|---:|---|---|
|1|$e_5-e_{10}+e_{15}$|$e_3+3e_{10}+e_{14}$|
|2|$5e_5+e_{13}$|$-3e_1+2e_9-2e_{10}$|
|3|$-6e_4+9e_8-12e_{12}$|$e_1-2e_3$|
|6|$-3e_3+9e_5$|$2e_1-4e_3$|

Take the row indexed by $\gcd(s,6)$ and scale both extras by the remaining quotient. Use the old marked lists scaled by $s$ on the first coordinate. Those lists are integral here. Each displayed vector supplies the same scalar response on every old test. The additional equation is $A^\top H B=s^2$. The [check](sixtythree/pivotmultiples.py) includes every entry for the two sparse requests.

### Why changing basis cannot make a smaller integer witness

Divide the target by $s$ for rational analysis. The old incident columns on either marked side are independent. By [the residual test](campaign62_pivotspare.md#exact-small-support-tests), on these four particular groups every successful **two**-addition support uses two proportional nonzero residuals and no direct columns. Thus the enlarged scalar system has exactly one null direction $r$. Write $w$ for the original scalar solution padded by zeros. Every matrix solution has the form
\[
                       M_i=w_i I + r_i U .
\]
All nonzero $r_i$ require $-w_i/r_i$ to be an eigenvalue of $U$. The added positions force zero as one eigenvalue and at least one original position forces a distinct nonzero one. Hence all terms share a rational diagonalization. Their two diagonal vectors are precisely the old answer and a disjoint second scalar solution. The verifier obtains candidates by retaining every proportional residual pair and solving the eigenvalue constraints. Projected coordinates use adjugates verified by exact matrix identities.

The extra row vector must be one of
\[
 (-e_3+3e_5)/2,\quad (-5e_3-3e_{13})/4,\quad(5e_5+e_{13})/2.
\]
At the column there are just $(e_1-2e_3)/3$ and $(e_{10}-e_{13})/4$. The second column choice fails the mixed test against **every** two-addition row. The three surviving row-column pairs all use the first column choice. The eigenvalues after scaling back by $s$ must be integers since they are rational roots of monic integral characteristic polynomials. Thus a two-addition row forces $2\mid s$, and a simultaneous two-plus-two solution further forces $3\mid s$. When $s$ is relatively prime to six even the column alone cannot use two. Each endpoint costs at least two by the rational lower bound. These facts give all four cases.

The multiple four is a useful failure of transferring independent local solutions. Both marked groups can use two addresses integrally in isolation, but **five** are necessary together. The odd multiplier three also costs five, for a different reason. On the second rectangle, column responses at odd $s$ are impossible with integer factors at **any** number of spares because the unchanged row $-10e_4+12e_{12}$ reads only even entries. Thus unrestricted height does not remove the obstruction.

This supplies a reverse experiment for [the mixed pentagons](campaign63_pivotpaired.md). Local diagonalizability predicts an extra scalar reading for the opposite side. There this single reading forces three exceptions even after allowing arbitrary rational dyads. Conversely, testing all scalar cuts on this board identifies exactly which prime's denominator the common crossing forces.
