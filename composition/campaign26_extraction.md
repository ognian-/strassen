# Four copies of CZ and the seven by nine target

[Campaign XXVI](campaign26.md) · [Proof checker](twentysix/square.py) · [Finite certificate](../artifacts/campaign26/square.json)

**Over the rationals four unassisted copies cannot give $X_{7,9}$ exactly.** Together with the [sum-17 exclusions and the construction of size 44](campaign24_square.md#four-copies) and [the eight by eight proof](campaign25_extraction.md), the maximum product now lies in **[44,60]**. The next candidate is $(6,10)$. The proof concerns the original four sites with unrestricted local linear maps. Neither shared assistance nor a limit of maps is considered.

## Reduction to singleton readings

Write $H_{xy}=(-1)^{x\cdot y}$ for the Walsh matrix on the four-dimensional binary space. On the two sides the rank-one evaluations must span the target identities. Their span dimensions are at least 7 and 9 and sum to at most 17. Apply the [one extra dimension argument](campaign25_extraction.md#reducing-the-one-extra-dimension) with the appropriate target sizes. It uses only one relation on either list of factors of a rank-one basis, the determinant conic on a triple and the elementary partition for at most four projective points. Thus there are three possibilities, with nonzero scalar weights on all group addresses.

* Seven ordinary row groups and nine ordinary column groups.
* Seven ordinary row groups and seven isolated column groups in at most eleven addresses, plus a disjoint exceptional region.
* Five isolated row groups in at most eleven addresses, the exceptional region on the row side and nine ordinary column groups.

Every ordinary or isolated group on one side paired against any such group on the other has weighted sum one. For an exceptional region its matrix sum against any opposite group is the same rank-two matrix $h_0$. At least five different projective evaluations occur there. Unused addresses can only decrease the space available.

In every case at least two columns are singleton groups. Translate one to zero, absorbing the character in row signs. Normalize total row weights to one. Write $t\ne0$ for the common evaluation on the second singleton character. On an exceptional row region the corresponding totals are $h_0,t h_0$.

## Two singleton columns cannot require equal magnitudes

Suppose $t=\pm1$. Absorb the sign into the definition of the positive half. Every scalar row group uses at least one of eight positive addresses. The negative part sums to zero, so a group meeting it needs at least two negative addresses. For seven scalar groups at most one group takes extra positives and at most four groups use negatives. This leaves two singleton rows.

For five isolated groups the exceptional region uses at least two positives by rank. With two positives it consumes at least three negatives, leaving at most two scalar groups using negatives and at most one using extra positives. With three positives it consumes at least two negatives and leaves no spare positives. Again there are two singleton rows.

Translate one singleton row to zero too. The other imposes a second half-space restriction, now on the columns. Every column group of size one or two lies inside its positive half since it needs positive weight and its negative weights must sum to zero. With $k$ scalar groups using at most $N$ addresses, $s$ singles and $d$ pairs, we have
$$
 d\ge\max(0,3k-N-2s),\qquad s+2d\le8.
$$
This forces at least five singles for $(k,N)=(9,16)$ and at least four for $(7,11)$.

The singleton column evaluations after normalization all equal one. If four of the columns form an affine plane, translate a point of that plane to zero. Invert the four characters on its linear span. Every scalar row group must meet the same four-address coset, impossible even for five groups. Five points with no such plane span affine dimension four, since their ten pair sums cannot all be distinct in a three-dimensional binary space. Two singleton rows preclude dimension four. In the remaining case of four affinely independent singleton columns, the row side has seven ordinary groups. A group of size at most two must lie in the common positive coset of the three independent characters, containing two addresses. At most two groups are small. The others consume at least fifteen addresses, again impossible. This reasoning applies to **any** two singleton columns with equal absolute requirements.

## The unequal case

Now each scalar row group uses both halves. At least five of the seven groups, or four of five isolated groups, are pairs. Their two weights are $(1+t)/2,(1-t)/2$. Every character on one such pair has evaluation in $\{1,-1,t,-t\}$. A third singleton would therefore give two equal magnitudes. Exactly two singletons remain, forcing nine ordinary columns with seven pairs using every remaining address.

Restrict to four row pairs. Within the two parallel halves identified with $\mathbb F_2^3$ translate the two members of the first pair to their respective origins. This is an affine transformation of the ambient space, a translation plus a shear. Its column signs can be absorbed in the column weights. Reordering the other pairs leaves $\binom73\cdot7\cdot6\cdot5=7350$ cases. Write the two ordered lists as $L,R$. For $a\ne0$ and $b=0,1$ the four-vector of evaluations has entries
$$
 (-1)^{a\cdot L_i}\,t^{b\mathbin{\oplus}(a\cdot(L_i+R_i))}.
$$
The four symbols are distinct. If a pair of vectors can give the constant one by a linear combination with both coefficients nonzero, they induce identical equality partitions. No two coordinates can be simultaneous negatives. These are necessary tests for an affine relation with nonzero slope, valid for every allowed $t$.

**7,336 cases** have an isolated column under these two tests. In each remaining case twelve of fourteen columns sum to zero separately on each magnitude. Two such columns cannot pair to give constant one. Seven pairs would require at most seven such columns. This exhausts the possibilities. The checker retains all fourteen exceptional configurations, the bit masks of possible partners and the balanced columns, and rechecks the thirteen rational certificates and positive controls from XXV. This is a finite computer-assisted deduction.
