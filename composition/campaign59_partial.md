# LIX · What a subspace of outputs costs

[Question](fiftynine/participants.md) · [Earlier angular argument](context/harmonics/rotations.md#5-sharp-rectangular-consequences) · [Counts and controls](fiftynine/partial.py) · [Record](../artifacts/campaign59/partial.json) · [Return to the 49](campaign59_directions.md)

The [previous calculation](campaign58_exterior.md) paid two products for each missing coordinate. This is safe even if the remaining space is tilted. It can miss a strict lower bound on the part already bought. An initial approach deleted one whole output column. It worked only when the missing directions could be chosen in the same column. Here is a bound which works before choosing any such coordinates.

## A sharp lower envelope

Take ordinary real $A B$, with $A$ two-by-two and $B$ two-by-$c$. Request a specified real $r$-dimensional space $F$ of linear combinations of its entries. Identify it with its $2\times c$ matrices of output weights. Let $h$ be the dimension of the span of **all rows of all those matrices**, or the least number of columns after a change of basis. Slots may be any real linear form on $A$ times any real linear form on $B$, with unrestricted linear readout. Then
\[
  \boxed{\quad q(F)\ \ge\ \max\{2h,\ r+\lceil (r+h)/2\rceil\}
       \ \ge\ \lceil 7r/4\rceil .\quad}
\]
The first bound is the minimum over spaces with those values of $r,h$. The second is the minimum with only $r$ given. Both are attained, including the roundings. The first is exact for every list of individual entries.

**The two input rows.** On fixing arbitrary $A$ and varying the requested combination, the resulting forms on $B$ span two copies of the row space. Each product supplies at most one right form. This gives $2h$.

**The angular reading.** Use the [two harmonics](context/harmonics/rotations.md#2-a-real-product-contains-two-angular-responses). On angular coordinates $x_i=A_{i1}+iA_{i2}$, $y_j=B_{1j}-iB_{2j}$ each scalar product has a pair
\[
             D=u\bar w^T,\qquad E=uw^T
\]
up to a common harmless factor. Ordinary answers have $E=0$ and real $D$. Thus the real dimension of the $E$ span costs products **in addition to** $r$. The complex dimension $d$ of the $D$ span is at least $r$, since independent real matrices are complex independent. Select a basis of $d$ actual products on that projection.

Change left coordinates over the complex numbers so that the first entry never vanishes among those products. Normalize each left vector to $(1,z_j)^T$ by transferring the scale to the right, keeping $E$ fixed after the coordinate change. The $D$ columns are only rescaled by nonzero complex numbers after that change. Let $V$ be the row span in $\mathbb C^d$ of the resulting right vectors collected as columns. Write $a=\dim V$, $b=\dim(V\cap\bar V)$ and $Z=\operatorname{diag}(z_j)$. The right vectors must support the rows of all $D$ matrices after conjugation, so $a\ge h$. The two dimension tests are
\[
     \dim(V+\bar Z V)=d,\qquad
     e=\dim(V+ZV+\bar V+\bar Z\bar V),
\]
where $e$ is the **real** rank on $E$ of the chosen products. The latter follows by stacking a complex matrix with its conjugate, equivalent to stacking real and imaginary parts.

First $e\ge2a-b$. The map $V\to\mathbb C^d/V$ by $\bar Z$ has rank $d-a$, with kernel of dimension $2a-d$. Its restriction to $V\cap\bar V$ supplies at least $b-(2a-d)$ additional directions in the second test. Thus
\[
                 e\ge d-a+b,\qquad 2e\ge a+d\ge h+r .
\]
This is the step needed for an incomplete span. The full-basis argument would have put zero in the kernel without justification. Since $2h\ge r$, both claims follow.

**Attainment.** For $h\le r\le 2h$, take $r-h$ complete columns and one entry of every remaining column. Pair complete columns at seven products per pair, paying four on any last unmatched one. Single entries cost two each. This gives
\[
      \lceil 7(r-h)/2\rceil+2(2h-r)=r+\lceil (r+h)/2\rceil .
\]
Any individual-entry list has precisely this profile after unused columns are dropped. For $r<h\le2r$ choose $h-r$ sums of two entries on distinct rows and disjoint pairs of columns, and $2r-h$ singles on the remaining columns. Direct evaluation costs $2h$. Finally minimize over $h$ by taking $\lceil r/2\rceil$. For example, thirteen entries can cost 23 at width seven and must cost 24 or more at width eight.

The [replay](../artifacts/campaign59/partial.json) counts all nonempty column patterns through width eight with no unused column. It checks the coefficient identities for a representative at every double-column count, including odd leftovers. Reordering active columns and choosing either position for each single accounts for the other lists. No enumeration of arbitrary real subspaces is used for the proof.

## What width does not determine

For two independent readings of a two-by-two answer the full price is **four or six**. Four is possible precisely when the plane of output weights has two independent real matrices of rank one. This includes a plane consisting entirely of singular matrices. Check the homogeneous determinant of a pencil $sP+tQ$. Two distinct real roots suffice. A repeated root and no real roots both cost six.

Indeed two rank-one requests need two ordinary dot products. For a common right column ($h=1$) the angular bound also gives four. For the other cases take one nonsingular weight as the first, normalize it to $I$, and write the other as $C$. With a basis change on the right inputs the right flattening of the requested tensor is a four-space of pairs
\[
                    \{(x,Rx):x\in\mathbb R^4\},
\]
where $R$ has two copies of $C$ in inner-index order. This follows by fixing a right input and writing the two resulting linear forms on the left input. A scalar product contributes a rank-one pair, meaning the two columns are proportional or the first vanishes.

If five such pairs suffice, select four with independent first columns. Their span is the graph of some real diagonalizable $D$ in that basis. Quotient by this graph to get $\operatorname{rank}(R-D)\le1$. In the nonreal case a nonreal eigenvalue of $R$ has a complex eigenspace of dimension two, meeting the complexified kernel of $R-D$ nontrivially. This is impossible for $D$. At a repeated root subtract the shared real eigenvalue $\lambda$. Now $N=R-\lambda I$ has $\ker N=\operatorname{im} N$ of dimension two, since $C$ was nonscalar. Put $K=\ker(R-D)$. The spaces $K\cap\ker N$ and $N K$ lie in $\ker N$, and lie respectively in the kernel and image of $D-\lambda I$. They are disjoint by diagonalizability. Their dimensions sum to $\dim K\ge3$, impossible.

For six products, at each inner position take three rank-one matrices spanning the two weights. In the repeated-root case use the two diagonal units and the off-diagonal Jordan unit after a change of coordinates. In the nonreal case reduce to $I,J$ by a real basis change and replacing the second reading by a linear combination. Use the same two diagonal units and $(1,1)^T(1,-1)$. The latter supplies the missing skew part. This gives both the upper bound and the promised identity and quarter-turn control.

There is a sharp discrete–smooth test here. With $C=\left(\begin{smallmatrix}0&1\\t&0\end{smallmatrix}\right)$ the full price changes from six to four on crossing from $t\le0$ to $t>0$. Arbitrarily small positive $t$ still admits exact four-product evaluation. If the receiver knows only that both readings lie in a public pair of possible planes with $t=\pm\eta$, $\eta>0$, buying before the sign is available costs six. The union spans three independent weights and the bound at $(r,h)=(3,2)$ is six. The diagonal and off-diagonal construction for those three weights uses the real eigenbasis of the positive member or simply the three rank-one generators $E_{12}, E_{21}, (1,1)^T(1,1)$. One sign bit before choosing the installation earns two products on the positive branch. Late disclosure can still select the readout. This is a fixed real arithmetic count. The coefficients of the economical basis become ill-conditioned near zero.

Among the 3,120 independent unordered pairs with entries in $\{-1,0,1\}$, 192 have identically zero determinant, 2,176 have two distinct real roots, 480 a double root and 272 none. The census counts pairs, with multiple bases per plane. A full description of the higher-width tilted spaces is open here.
