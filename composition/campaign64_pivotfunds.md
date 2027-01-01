# Two parity failures on the complete spare board

[Forecast](campaign64_pivotforecast.md) · [Earlier rational contacts](campaign63_pivotpaired.md) · [Original multiplier theorem](campaign63_pivotmultiples.md) · [Binary tests](sixtyfour/pivotodd.py) and [all projected vectors](../artifacts/campaign64/pivotodd.json) · [Short integer cuts](sixtyfour/pivotcuts.py) and [addresses](../artifacts/campaign64/pivotcuts.json)

## The exact feasibility result

Keep both marked groups on each of the 28 two-pentagon boards. Each purchased address supplies a matrix of rank at most one with integer factors. All addresses of other groups remain reserved. Keep every original scalar calibration reading at the opposite endpoint, **including** the old marked reading, and require their joint tensor response on the actual Walsh matrix. Use the same separate two-dimensional outputs as [LXIII](campaign63_pivotmultiples.md). Require both $S=T=sI$, or the two sparse outputs
\[
 S=s\begin{pmatrix}0&1\\1&0\end{pmatrix},\qquad
 T=s\begin{pmatrix}1&1\\0&1\end{pmatrix}
\]
with positive integer $s$. Both versions have the same prices since left multiplication by the displayed integer unimodular matrices and their inverses is reversible on the output factors.

* On **19 and 23** the problem is feasible exactly when $s$ is even. For odd $s$ it fails even if the marked column may use **all 184 spares**, even dropping the crossing and the dyad restriction.
* On every other board it is feasible for every $s$. In particular **26** differs from 19 and 23 although their earlier rational minima were all seven and each needed the extra mixed reading to exclude six.
* This exact feasibility classification survives **one lost register on each side**. The reserve addresses are fixed before the loss. Recovery may reassign the surviving operations to the two outputs after the loss and use the declared output basis. A register denotes a physical address on its own side. The reference scalar readings are retained as tests, independently of whether that address is available to supply the return.

## Saturate the readings before reducing them

Write $C$ for the matrix of tests on the column wires. A row is the sign reading at every address against one actual old row group. The old numerator weights have denominator four. Divide the resulting readings by four as well as dividing their requested value by the old coefficient denominator. This gives entries $\pm1$ of $C$ and the calibrated target $y$ with entries $\pm1$. Keep the four old columns $I$ and the available columns $J$. A necessary condition for odd $s$ is an integral scalar solution of
\[
                           Cx=s y
\]
on $I\cup J$. Bare reduction would give a single row of ones and miss the obstruction.

Use elementary operations on the rows **including the target**. Whenever a row is even, halve it. If two rows have the same first odd column, subtract one from the other and repeat, dropping zero rows. The reported finite execution ends with different first odd columns. No division in this procedure changes integral solvability of the input equations. Reduce the resulting rows modulo two. For each column and the target, take the least binary vector in the coset modulo the span of the four old vectors. Calling these $v_j,b$, bitwise XOR on the representatives realizes addition in the quotient. Indeed the least vector is obtained by clearing pivot bits in descending order. Thus at odd $s$ the vectors on the indices with odd coefficient must XOR to $b$. The number of such indices need not be odd.

On 19 and 23, $b$ lies outside the span of **all** $v_j$. The archive retains all the vectors. On the other 26 boards, the minimum scalar count $d$ is attained in the binary quotient by zero through three distinct indices, checked by the single and pair sets and testing complements against the pair set. A binary solution is a necessary test only. The physical constructions below are separate proofs of attainability.

### Six scalar projections of a dyad

For a successful integer return with target $sI$, project every matrix $N_j$ to $a^\top N_j c$ for each of the **six** ordered pairs of nonzero binary vectors $a,c$ with $a^\top c=1$ over the binary field. Use their zero-one representatives in the integer equation. Each projection needs at least $d$ odd spare contributions. Any rank-one matrix modulo two contributes to at most three projections. Indeed for $N_j=uv^\top$ require $a^\top u=v^\top c=1$, and among four such pairs at most three have $a^\top c=1$. A zero reduction contributes nothing. Therefore every integer solution needs at least **$2d$ new columns**. This applies before assuming that both coordinates are served by disjoint scalar answers. On every board the [independent rational row minimum](campaign62_pivotspare.md) adds two.

This is a transfer from the [calendar's obligation counts](campaign64_choicesfour.md). There a single physical reply may cover several incomplete assignments, so count how many of a carefully chosen family one reply can serve. Here the six selected scalar projections certify the dyad rate. Returning this count to the [compiler](campaign64_choicestriple.md), nominally independent coordinates can share a purchased observation precisely when the physical polarity and the allowed tags support all its charged obligations.

## Disjoint answers and later loss

[Integral arrays](sixtyfour/pivotfunds.py) and [three choices per side](../artifacts/campaign64/pivotfunds.json) · [Sparse outputs and losses](sixtyfour/pivotloss.py) and [joint values](../artifacts/campaign64/pivotloss.json)

For every board install three row answers and three column answers. On each side the supports are disjoint, including their old addresses. Use the first feasible multiplier $s_0=1$ or $2$ above. The row answers are the old singleton and two compatible triples from the [actual row list](../artifacts/campaign63/pivotpaired.json), each triple charging two spares. For the columns append the sign readings against **all three chosen rows**. Require the previous scalar responses times $s_0$, including the mixed entries. Try a signed singleton or triple. If necessary use exact integer elementary column operations to solve on the remaining addresses, keeping the operations on an identity matrix as a reconstruction record. Remove the support used by each solution before solving again. The resulting integer columns and all nine crossings are retained separately from the sign search.

Scale each selected row by $s$ and each selected column by $s/s_0$. After the two losses select any two intact answers on each side. Place one on each diagonal coordinate, then apply the corresponding output matrices. At any address the resulting matrix still uses only one input coordinate and is an integer dyad. On every old reading the required response follows by linearity. On the crossing all four scalar cells equal the prescribed calibration times $s^2$. The verifier reconstructs each entry of the resulting four-by-four sparse target for every pair of omitted answers. A single missing register costs at most one whole answer on that side. The addresses were already reserved. This scheme allows reassigning output coordinates after failure. Irrevocably wiring a specific pair in advance would lose a coordinate if only that pair were installed.

Each reserve uses exactly four new row addresses. On 19 the column reservation uses $16+17+18=51$ addresses at scale two. On 23 it uses $17+18+15=50$. The largest absolute column coefficients at that scale are 26 and 68 respectively. On 26 all three integer packets together use 50 column addresses at scale one, with coefficient height 31. These are conservative upper bounds under loss. The parity obstruction is unaffected by adding or deleting registers or allowing arbitrary integer heights.

## The two smaller rectangles

[All independent short cuts](sixtyfour/pivotloss.py) · [Five readings](sixtyfour/pivotextend.py) and [second reserve](../artifacts/campaign64/pivotextend.json)

On the first 16 by 16 board the old joint price for its indicated column and any row remains $6-[2\mid s]-[3\mid s]$ before losses. For a reserve on **every** marked group, use each own marked original list plus two disjoint additional scalar answers on each side. Keep all old tests. Ask first for the two new answers to have independent support of size at most three, and require all four extra crossings. Enumeration of the 3-row systems gives 95 row and 103 column options on board one, 112 and 109 on board two. Each independent pair extends to a nonsingular triple since the whole available matrix has rank three. The linear solves use rounded candidates only with an exact integer check of each equation.

On the first, the only nondominated cost and common denominator pair in this menu is **10 and 12**, ordered by cost and divisibility. Use
\[
\begin{array}{ll}
(-e_3+3e_5)/2,&-2e_4+3e_8-4e_{12},\\
(e_1-2e_3)/3,&e_4/2-13e_9/12+11e_{15}/12 .
\end{array}
\]
The two rows of the table give row and column additions respectively. Thus twelve suffices as multiplier with the original first column and any original row. To cover **every** original column too use 24, including the old eighths.

On the second rectangle **no** such four independent short lists work together. Keep two short row lists and solve five equations for each new column list, the original three plus the two additional row tests. This gives a 14-address reserve with denominator 1,960. It uses row additions on $\{5,15\}$ and $\{6,8,10\}$, and column additions on $\{2,7,9,11,13\}$ and $\{6,8,10,12\}$. Including all original denominators, 5,880 suffices for arbitrary marks and both sparse targets. In both rectangles the reserve survives loss of a chosen register on each side by the same selection proof. These are upper bounds for adaptive returns. The short-list exclusion assumes independently supported scalar answers, and no global minimum of the reserve price is claimed.

## A sharp reserve on the nine old splits

[Pair graphs and revised columns](sixtyfour/pivottriangles.py) · [Physical witnesses](../artifacts/campaign64/pivottriangles.json) · [Minimum prices without loss](campaign64_pivotten.md)

Four new **row** positions are necessary on all 28 boards under this loss contract. Recall the [complete list through price two](sixtythree/pivotpaired.py) for the row. The original columns of its scalar equation are independent. There cannot be two spares with zero residual, as checked on the actual rows. One such spare by itself cannot suffice by the earlier price bound. Thus any feasible pair has proportional nonzero residuals and one free matrix. The [one-direction test](campaign63_pivotmultiples.md#why-changing-basis-cannot-make-a-smaller-integer-witness) characterizes precisely the returned pairs over the rationals. On each board draw their edges on the unused positions. The list has **no triangle**. To survive any single deletion with three purchased positions, all three pairs would be needed. Smaller reservations already fail by the single-side minimum.

On 12, 13, 14, 15, 16, 20, 22, 24 and 27 the exact simultaneous reserve price at every $s$ is **seven**. In the first eight of these use the two original column answers $e_{239}+e_{207}+e_{203}$ and $-e_{235}$. On 27 use $e_{238}+e_{206}+e_{204}$ and $-e_{236}$. Each answer already works against all three installed rows. Take a third disjoint signed triple wholly on spare columns from the preceding construction. The new archive checks every crossing.

For necessity erase the original negative singleton on the column side. The three remaining old columns are independent and every spare has nonzero residual modulo their span, as certified by rank modulo 101. If two spare matrices sufficed, their residuals would be proportional since independent residuals force both matrices to vanish. The two matrices would themselves be proportional to a common dyad $U$. In the three original coordinates the remaining matrices must be $sI_2-x_iU$ with determinant zero, hence $x_i\operatorname{tr}U=s$ for each. Taking traces of the two spare matrices therefore gives a scalar answer to $sy$ using those two spares alone. This is impossible. All three columns here, the two spares and $y$, have entries $\pm1$. A nontrivial combination of two nonproportional sign vectors taking values $\pm s$ has to give both $|a+b|=s$ and $|a-b|=s$, forcing $ab=0$. A single spare cannot represent $y$ because its residual is nonzero. Thus the loss requires three new column positions even over the rationals.

Both the lower and upper tests work with original readings kept after the loss. On the other 19 boards the displayed reserves are upper bounds whenever feasible. Minimizing the column part there remains open.
