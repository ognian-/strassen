# Why board 26 needs ten at every odd multiplier

[Prediction](campaign64_pivotforecast.md) · [Integral model and losses](campaign64_pivotfunds.md) · [Rational minima](campaign63_pivotpaired.md) · [First cuts](sixtyfour/pivotcuts.py) and [witnesses](../artifacts/campaign64/pivotcuts.json)

With no lost address, all 28 integer prices are exact. Both sparse targets and the identity have the same prices by the given reversible output change. Prices count newly occupied physical Walsh addresses across the two sides. There is no height restriction on the two integer factors of a dyad.

| Boards | Even $s$ | Odd $s$ |
|---|---:|---:|
|12, 13, 14, 15, 16, 20, 22, 24, 27|2|2|
|10|3|4|
|0 through 9, 18, 25|5|6|
|11, 17|5|8|
|21|7|8|
|19, 23|7|impossible|
|26|7|10|

For even $s$ use the previous rational lower bounds and scale both sides. The previous witnesses use coefficients with denominators dividing two, including the revised five-term cut on 21 and three-price rows on 19, 23, 26. The nine old price-two witnesses are already integral. The [full saturated test](campaign64_pivotfunds.md#saturate-the-readings-before-reducing-them) excludes any odd solution on 19 and 23. On the other boards with positive projected cost $d$ it forces two new row addresses and at least $2d$ column addresses. Except on 26 this bound is attained. The witness file pairs a two-price row with two disjoint signed answers to the old column tests and the extra row test. To find the column answers choose one to three signed spares by their required parities. Solve for the four old coefficients on an invertible subpanel and check the whole response. Each retained pair uses exactly $2d$ distinct spares. One answer on each diagonal realizes the target at $s=1$, then scale by $s$.

## Eight column addresses suffice on 26

[Triple ranks and four-term cuts](sixtyfour/pivot26.py) · [All rank profiles and both pairs](../artifacts/campaign64/pivot26.json)

The row answers can be $e_{167}$ and $e_{55}+e_7-e_{151}$. The old four column addresses are $I=(175,171,63,59)$. Use
\[
 -e_1+e_{59}+e_{63}-e_{64}-e_{171}+e_{178}-e_{247},
 \qquad e_4+e_{69}+e_{175}-e_{183}+e_{242}.
\]
Each uses four spares, and the supports are disjoint. Both answer every old row and both new rows. These were found by summing signed pairs of residual vectors and retaining the congruence of the old coefficients modulo their denominator. The [test](../test_composition64_pivot.py) checks the addresses directly on the original sign board. The other price-two row also has a pair.

## Why seven columns fail even if the row is free to change

Use only the original scalar tests. Write $C_I$ for the four old columns, $y=C_Iw$ for the requested scalar response, $w=(1,-1,1,1)^\top/2$. Suppose a matrix solution used an active set $S$ of at most seven spares with target $sI_2$, $s$ odd. Here $N_j$ denotes the integer matrix supplied by address $j$ and $\operatorname{rank}N_j\le1$.

The [six projections](campaign64_pivotfunds.md#six-scalar-projections-of-a-dyad) each need at least three odd spares. Every dyad can contribute to at most three projections, so $6\le |S|\le7$. At least one projection has **exactly three** odd spares since $6\cdot4>7\cdot3$. Call their set $T$. After a simultaneous integral conjugation we may take the projection to be the first diagonal entry. Indeed for any tested pair $a,c$ with $a^\top c=1$ the zero-one representatives have integer dot product one. Take $c$ as first basis vector and $(-a_2,a_1)$ as second. This unimodular basis has first dual vector $a^\top$.

The test on the full board has exactly **68** possible parity triples. For every one, $C_{I\cup T}$ has rank seven modulo 101. Hence there is **no** integer scalar response to any odd multiple of $y$ using at most three spares, regardless of height. It would have to use a listed triple and their columns are independent even over the rationals modulo the old ones.

Let $r$ be the rational rank added by $C_S$ to $C_I$. Then $3\le r\le4$. To see the upper bound, suppose $r\ge5$. Projecting away the four original columns shows that the four vectors of matrix entries on $S$ all belong to a common kernel of dimension $|S|-r\le2$. Thus the spare matrices span at most a plane. Resolve $C_j=C_I x_j+R_j$ along any chosen complement, and write $D_i=\sum_{j\in S}x_{ij}N_j$. If the old matrix at $i$ is $M_i$ then
\[
 D_i=s w_i I_2-M_i,\qquad
 \det D_i=s w_i(s w_i-\operatorname{tr}M_i)\ne0
\]
since $s w_i$ is a strict half-integer. Thus the span is a plane with nonzero determinant polynomial, containing at most two projective dyad directions. Both are needed to span an invertible matrix. One uses at most three spares.

Kill the other direction by an integer linear form taking an odd value on the identity. Its primitive integer generator $B$ has nonzero reduction of rank one, independent of the identity over the binary field. Take an integer linear form $\psi$ with $\psi(B)$ even and $\psi(I_2)$ odd. For an odd entry $B_{ij}$ use
\[
                  X\longmapsto B_{ij}\psi(X)-\psi(B)X_{ij}.
\]
This would give the forbidden odd scalar response on at most three spares. This proves the claimed rank bound.

## How to check every low-rank possibility

[Residual classes](sixtyfour/pivotclass.py) and [records](../artifacts/campaign64/pivotclass.json) · [Spare test](sixtyfour/pivotlift.py) and [60 survivors](../artifacts/campaign64/pivotlift.json) · [All addresses](sixtyfour/pivotwhole.py) and [last moduli](../artifacts/campaign64/pivotwhole.json)

1. Modulo 101 the rank added beyond $I\cup T$ is at most one. Indeed the full rational rank is at most eight, and the seven columns already have rank seven in this field. Quotient by those columns and group the remaining spares by their projective residual, adding the zero residuals to every class. Every $S\setminus T$ is contained in such a class. There are nonzero classes at every triple. Keep classes of size at least three. Across the 68 triples there are 2,666 choices.
2. With $U$ the union of a class and $T$, test
   \[
                   C_I x+2C_U z=y-\sum_{j\in T}C_j .
   \]
   This requires the prescribed parity on every spare and frees the old addresses. Subtracting $(s-1)y$ changes only old integral coefficients. Eliminate rows using odd pivots, clearing a pivot by cross multiplication and dividing out common powers of two. An odd target with all coefficients even excludes the class. **2,042** classes survive. Enlarge any candidate to four extras beyond $T$ if possible, otherwise keep three. Unused addresses may carry zero matrices. After duplicate removal this leaves **14,962** marked choices.
3. On a given choice let $t$ be the indicator of $T$, and $K$ the binary kernel of the projected spare tests. The spare matrix entries, reduced to vectors over these addresses, must be
   \[
                 \begin{pmatrix}t&h\\g&t+k\end{pmatrix},
                 \qquad g,h,k\in K.
   \]
   Test the entrywise identity $t(t+k)=gh$. This rejects **14,902**. Repeating the scalar elimination with the exact selected support and testing each homogeneous parity vector separately leaves the same 60. Thus separate lift tests miss the final obstruction.
4. Restore the original four columns. For each of the 60 choices, the eleven positions give eight independent scalar equations after clearing pivots and common powers of two as above. The three free coordinates parametrize every possible scalar answer modulo $m=2,4$ by back substitution, since the pivots are odd. For a necessary test normalize $s$ to one by its inverse modulo $m$. Let $H$ denote the list for right hand side zero and $V$ the list for $y$. Enumerate the products $hg$ entry by entry with $h,g\in H$. Ask whether some $v,w\in V$ have $vw$ in that list, requiring the first diagonal $v$ to have exactly the prescribed spare parity. This tests the determinant **at all eleven addresses at once**. For 24 choices it fails modulo two. For the other 36 it fails modulo four.

Every elimination above only imposes consequences of the integer equations. The last step permits even matrices that may fail to have a dyad factorization over the residue ring. Exclusion remains valid for actual integral factors. This proves eight column spares necessary independently of the partner row, completing the table.

In reverse, the support calculation identifies why a parity-only [compiler obligation](campaign64_choicestriple.md) can miss a cost when two outputs share one operation. Keep the signs and count the six input-output projections first, then require simultaneous product identities at the original addresses too. Releasing just the modulus-four test admits 36 marked choices on 26. Releasing the old determinant tests admits all 60 at the spare-only binary test. On boards 11 and 17 the same initial count is already attained by disjoint actual operations. This is a distinction between the visibility of one input at a time and the cost of serving a common physical installation.
