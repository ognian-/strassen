# Fifteen pair equations and a missing rectangle

[Prediction](campaign63_product_forecast.md) · [LXII product lemma](campaign62_product.md) · [Phase tables](../artifacts/campaign63/product_grid.json) · [Checker](sixtythree/product_grid.py) · [Rational eighteen](campaign63_product.md)

At degree ten **all 45 hyperplanes of type $(2,2,2)$ are impossible**. Of the 70 originally surviving affine hyperplanes and 50 at the previous endpoint, just the five of type $(3,3)$ remain possible. In those five every one of the nine allowed quadratic weights is compulsory in the products, even if **any one** of the six conjugate equations is withheld. Full affine dimension is still possible. We have no degree-ten construction.

## What must be shared

Use the [normalization of the fifteen equations](campaign62_product.md#all-fifteen-products). For an irreducible degree-ten detector take the six coefficient conjugates $f_i$ over $K(\theta)$ with $K=\mathbb Q(\zeta_{33})$, acting on $b$ by the six sixth roots of unity. They are irreducible and pairwise nonproportional. Indeed normalize by a common term. The ratios of coefficients generate a field $L$ containing $b$ after adjoining $K$, by [the degree-seventeen argument](lxii_hodge/README.md#a-period-extension-is-forced-on-the-equation-itself). Equality of two normalized conjugates would give equality on $b$ too. There is no assumption of a finite cyclic action on all of $\mathbb C$.

Use the projective phase group $H$ from the product lemma, represented by phase exponents $h_i\in\mathbb F_3$ summing to zero. Scalar phases are immaterial. The six equations have identical monomial support with affine character dimension at least three. In a surviving hyperplane the affine dimension is exactly three. Every ordinary product $f_if_j$ for distinct indices has only quadratic weights in that doubled plane. This condition includes the transported coefficients of both exceptional grades. We need an additional compatibility that is lost on replacing the fifteen products by independent polynomial unknowns.

Work over $\mathbb C(x_0,\dots,x_5)$. At phase $h$ read a vector $y_h=(h^*f_i)_i$ for any subset of at least five indices. Two such vectors can give the same projective ray only for phases differing by a projective stabilizer of the equation. For if the ratio for two different entries agrees, unique factorization and coprimality of the two source polynomials imply the phase difference preserves each polynomial up to scalar. Conversely the common support gives the same scalar multiplier.

Choose two directions $h,k$ in the phase group independent modulo the common stabilizer. On the nine points $sh+tk$ with $s,t\in\mathbb F_3$ the nine rays are distinct. Suppose every product of two different chosen entries is additive in the two coordinates, meaning a sum of a function of $s$ and a function of $t$. This includes the case of multiplying each vector by a fixed scalar phase $\omega^{as+bt}$, with $\omega$ a primitive cube root, before imposing additivity.

For each rectangle take the alternating sum of the four matrices $y y^{\mathsf T}$. Its off-diagonal entries are zero by hypothesis. Its diagonal entries either all vanish or are all nonzero. They are images of the same polynomial calculation on the original equation under coefficient automorphisms fixing the third roots of unity. But its rank is at most four, so they all vanish. Five equations suffice. This is where the shared law enters.

## Why the resulting grid is impossible

Write $M_{st}=y_{st} y_{st}^{\mathsf T}$. For any two different $s$ the difference $M_{st}-M_{s't}$ has rank two with column space the span of those two rays. Since the difference is independent of $t$, those two rows lie in a fixed two-plane. The third row is in this plane as well, by applying the same argument to the first and third rows and using two rays in the first. Choose coordinates on the plane, using congruence to represent the matrices as symmetric two by two matrices. Each satisfies $\det M=0$.

Now $M_{st}=M_{00}+A_s+B_t$ with $A_0=B_0=0$. The polarization of determinant is a nondegenerate pairing on the three-dimensional space of symmetric two by two matrices. Taking rectangle differences of the determinants gives $\langle A_s,B_t\rangle=0$ for every $s,t$. But $A_1,A_2$ are independent. Otherwise three distinct points of the determinant cone lie on one affine line, although the leading quadratic coefficient on the line is the determinant of their invertible difference. Similarly $B_1,B_2$ are independent. Two planes cannot be orthogonal for this pairing in dimension three.

## Apply the exclusion, then reverse it

For type $(2,2,2)$ translate the three normal values so the allowed quadratics are the three pairs inside the first doublet, including the two loops, and the four crossing the other two doublets. Take $h=(1,-1)$ within the first doublet and $k=(1,-1)$ within the second, zero elsewhere. The two directions are independent modulo the scalar and normal directions, since each normal is constant within a doublet. Each quadratic weight depends on at most one of $s,t$. The contradiction excludes this whole type.

For $(3,3)$ the weights are the nine pairs across the split. Choose any one as the desired observation. Up to permutation the split is $(0,1,4)$ versus $(2,3,5)$. The [table](sixtythree/product_grid.py) supplies two normalized phase columns on the nine weights with exactly one position where both are nonzero. Specifically use
\[
 h=(0,1,0,0,0,2), \qquad k=(0,1,0,1,0,1).
\]
Subtract one from the second phase of every product by scaling the equation vectors by $\omega^t$. Both columns have three distinct values and all nine character slots together span two affine dimensions after projection. Only the pair $(1,3)$ has two nonzero phases. Thus if this pair disappears from the products among any five of the six equations the rectangle contradiction returns. Permuting either side gives every desired position. In the graph on six conjugates whose edges supply a given quadratic, at least two vertices are needed to meet every edge. One surviving occurrence somewhere in the fifteen products would be too little.

The reverse has a limit. Exhausting the two independent affine phase projections on the nine weights, the minimum number of mixed positions is one, with all weights available. Here individual rectangular additivity is no longer forced. The contrast is sharp for this inference. Whether the remaining coefficients can satisfy the full simultaneous cancellation systems on all nine modes is open, as is the four-dimensional alternative. The argument used the inherited all-row cancellation exclusion and exact polynomial identities. It did not enumerate the solutions of all fifteen polynomial systems.

## A literal coefficient cycle on a surviving split

In the displayed $(3,3)$ split, retain $x_0,x_3$ alone. The plane condition allows just powers $2,5,8$ of the first variable at degree ten. Let $a_i,b_i$ be the coefficients in $f_i$ of $x_0^8x_3^2$ and $x_0^2x_3^8$. The full cancellation row at
\[
                      (20,31,1,20,25,22)
\]
uses just two of the 2,880 possible exceptional labels. They are $v=(4,31,1,16,25,22)=28a\bmod33$ and its swap $v'$ on axes 0,3. Here $a$ denotes the original six-tuple. This is obtained by testing containment in the target box, independently in the [line check](../test_composition63_product.py). The two products have exponents $(16,4)$ and $(4,16)$ on the retained axes, each with a unique ordered decomposition. The labels are of the same grade. Thus the fifteen equations include
\[
                c_v a_i a_j+c_{v'}b_i b_j=0\quad(i\ne j).
\]
The first coefficient $c_v$ is mandatory. If $a_0\ne0$, all $a_i$ are nonzero and both $c_{v'}$ and every $b_i$ are forced. Assign $r_i=a_i/b_i$. Every edge prescribes the same product $r_i r_j=-c_{v'}/c_v$. A triangle forces all three entries equal, and overlapping triangles give a single ratio $r$ across all fifteen edges.

In fact $r\in K$ even for an equation initially over $\mathbb C$. Fix the identity at index zero. Every coefficient automorphism over $K(\theta)$ moving the sixth root $b$ can be used as one of the other five choices, so fixes $r$. Composing such an automorphism with any automorphism fixing $K(\theta,b)$ proves invariance also under the latter group. Hence $r$ lies in $K(\theta)$, since in characteristic zero the elements fixed by all automorphisms of $\mathbb C$ over this number field are precisely its elements. But $r^2\in K$ by equal shape and [the period ratio](lxii_hodge/grades.md), and $[K(\theta):K]$ is odd.

This points in both directions. If $c_{v'}=c_v$ the first term on the line must be absent, and the second must then be absent too. Indeed $\sqrt{-1}\notin\mathbb Q(\zeta_{33})$, by the degree of the field of 132nd roots. With $c_{v'}=-c_v$ the two ratios $1,-1$ pass this row. Both sign patterns occur on genuine rational Betti markings. Take a nonzero marked vector and subtract or add its pullback by the swap. The two character orbits are disjoint since the swap fixes a unit slot and changes two others, and the volume form changes sign. These controls are for the row alone. They give no detector. Erasing the triangle consistency loses a field obstruction even when each individual edge admits a scalar solution over the chosen field.
