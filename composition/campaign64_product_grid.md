# All five remaining splits fail at degree ten

[Prediction](campaign64_product_forecast.md) · [Earlier rectangles](campaign63_product_grid.md) · [Finite geometry](sixtyfour/product_grid.py) · [Receipt](../artifacts/campaign64/product_grid.json)

**Every degree-ten detector on the Fermat fourfold would have all 81 distinct projective phase translates.** In particular its character support has full affine dimension four. This is a necessary condition on the actual divisor with complex equation and mixed rational primitive Hodge witness. Degree ten itself remains open.

The second test here is quadratic in the outputs of the fifteen product equations. It uses rank-one minors of those outputs. It precedes the second normal-tube test. On all five surviving splits it gives an exclusion already at first variation, so no putative equation remains there for a higher-order tube reading.

## Setup

Suppose a degree-ten detector has a surviving split into two triples. Use the [six coefficient conjugates](campaign62_product.md#all-fifteen-products) $f_1,\ldots,f_6$ of an irreducible equation. They have common monomial support and are pairwise nonproportional. On the projective phase orbit $G$ of order 27, read the six-vector of polynomials
\[
                  Y_h=(h^*f_1,\ldots,h^*f_6)^{\mathsf T}
\]
over $L=\mathbb C(x_0,\ldots,x_5)$. Choose phases by a linear section of the quotient of elementary abelian three-groups. Multiplying $Y_h$ by a scalar character lets us translate the product weights by any fixed character, since two is invertible modulo three. Two facts are essential.

* On **any two entries**, the 27 projected rays are pairwise distinct. Equality of a ratio would imply by coprimality that the phase difference preserves each irreducible factor up to scalar. This is the identity in the projective orbit.
* Every off-diagonal entry of $Y_hY_h^{\mathsf T}$ has Fourier support among the nine quadratic weights across the split. [LXIII](campaign63_product_grid.md#apply-the-exclusion-then-reverse-it) proves that each weight occurs on some off-diagonal entry. The five surviving splits all have this property. The additional assertion there about withholding any one conjugate is unnecessary here.

Index the two triples by $i,j\in\mathbb F_3$. The single-site weights on the first satisfy
\[
 e_i-e_0=i(e_2-e_1)-i^2(e_0+e_1+e_2)
\]
modulo three, and likewise on the second. The two triple sums are negatives as characters since the total sum is trivial. Affine dimension three makes the two linear directions and the triple sum a basis of differences. Hence after translating and taking $r=i+j,\ s=i-j$, the nine weights become
\[
                      Q=\{p=(r,s,rs)\}.
\]
This derivation works with either ordering within each triple. Write $\chi_p(h)=\omega^{p\cdot h}$.

## The second test

Suppose a rectangular matrix-valued function $M_h=\sum_{p\in Q}\chi_p(h)C_p$ has rank one everywhere. For $p=(r,s,rs)$ call $q=(u,v,uv)$ transverse when $u\ne r,v\ne s$. Then $p+q$ has just **one** unordered decomposition in $Q$. Indeed its first two coordinates fix the coordinate means, and its third fixes the product $(r-u)(s-v)$. For nonzero product the two possibilities for the ordered differences differ by simultaneous reversal. Thus in every two-row two-column minor,
\[
                     \det(C_p+C_q)-\det C_p-\det C_q=0                 \tag{1}
\]
on those rows and columns. This is the Fourier coefficient of the identically vanishing minor at $p+q$.

Two consequences of (1) will be used. Change row and column bases to write $C_p$ as an identity block of size $k$ with zeros elsewhere. This is allowed since transformed minors are linear combinations of the old ones. If $k\ge2$ then $C_q$ has its row and column spaces inside those of $C_p$. Indeed any entry outside the block may be paired with an identity entry in a different row and column, forcing zero. If $C_p=a b^{\mathsf T}$ has rank one, $C_q$ induces the zero matrix upon projecting the two factors modulo $a$ and $b$.

Set $n_p=(-s,-r,1)$. Then $n_p\cdot(q-p)=(u-r)(v-s)$. Consequently a projection retaining only nontransverse frequencies is multiplied by a **single scalar** upon advancing from $h$ to $h+n_p$.

## Exclude full rank of the six readings

First suppose the vectors $Y_h$ span dimension six over $L$. For any two-element set $I$ and its four-element complement $J$ take $M_h=Y_{I,h}Y_{J,h}^{\mathsf T}$. All these entries are off-diagonal. No $C_p$ can have rank two. Otherwise project the second factor modulo its two-dimensional row space. All transverse weights disappear by (1). The projected matrix is therefore proportional at $h$ and $h+n_p$. Since its first factors are distinct projective rays, it is zero everywhere. This would put all the $Y_{J,h}$ in a two-plane.

For any fixed $p$ pick a nonzero entry $ik$ of that off-diagonal Fourier coefficient. Choose $I$ containing $i$ and leaving $k$ in $J$. Then $C_p=a b^{\mathsf T}$ has rank one, where $b$ is its actual $i$-th row, transposed. Project the first factor modulo $a$ and the second modulo $b$. Only nontransverse weights can remain. Both factors are nonzero at every $h$. Indeed the ratios of the coordinates of $a$ and of $b$ are phase-invariant, since their source entries have identical weight. Alignment at any one phase would force alignment at all phases, contradicting distinct projected rays.

Thus $Y_{J,h}$ and $Y_{J,h+n_p}$ are proportional after reduction modulo $b$. Before reduction every two-coordinate projection of these vectors is independent. It follows that
\[
            b\in\operatorname{span}(Y_{J,h},Y_{J,h+n_p})
\]
and $b$ has at most one zero coordinate. In particular every index occurring at this frequency meets at least four others. To see the count, first obtain three nonzero entries on $J$, then place one of these neighbors beside $i$ in $I$, leaving another in $J$, and apply the same bound. At most one of the six indices can be absent.

Use the three weights with $(r,s)=(0,0),(1,0),(0,1)$, whose $n_p$ form a basis. Choose one index $i$ occurring at all three, possible by the preceding count. Delete just $i$ from $Y_h$ to get $Z_h$ with five entries. For each of these weights the entire five-entry row $b_p$ at index $i$ lies in the span of $Z_h,Z_{h+n_p}$. Indeed each four-entry restriction has this property by choosing the other omitted index in $I$. Fix two coordinates to solve for the two multipliers uniquely. Every other coordinate can be included along with these two.

The row $b_p$ cannot be proportional to $Z_h$, by the same phase-invariance argument. Therefore $Z_{h+n_p}$ is in the span of $Z_h,b_p$. Starting at zero and using the three generators now puts every $Z_h$ in the span of $Z_0$ and the three fixed rows. This has dimension at most four, contradicting dimension five. The proof uses repeated access to the **same row** at all three successive visits.

## Smaller rank forces the diagonal readings

Suppose the span has dimension $d<6$. Any Fourier coefficient of $Y_hY_h^{\mathsf T}$ outside $Q$ is diagonal. Its diagonal entries are coefficient conjugates of the same expression since the chosen automorphisms fix the third roots of unity. Thus it is zero or invertible. Its image lies in the common proper span, so it is zero. Now **all** entries are eligible for (1).

Work by congruence in coordinates of the $d$-space. Every $C_p$ is nonzero and symmetric. If any has rank $k\ge2$, projecting the second factor as before gives $d\le k$. If $k\ge3$, (1) forces every transverse $C_q$ to vanish. In the identity block pair each off-diagonal entry with a third index, and each two diagonal entries must add to zero. This contradicts compulsory occurrence. If all $C_p$ have rank one, transverse matrices are proportional since their sum also has rank one by (1). The transversality graph is connected, forcing just one ray. Thus the sole case left is $d=2$.

## The three-dimensional determinant form

In dimension two the determinant on symmetric matrices is a nondegenerate quadratic form in three coordinates. In the original $i,j$ array transversality means precisely different positions in the same row or column. Thus each row and column is a triple of pairwise orthogonal nonzero vectors for this form.

If a row is dependent, it has two entries on the same isotropic line. In fact three nonzero mutually orthogonal vectors cannot lie on a nonisotropic line, and in a plane a nontrivial dependence forces an isotropic entry whose orthogonal plane has one-dimensional radical. If every row is dependent, the repeated lines on two rows occur together in some column. Two isotropic lines in dimension three cannot be orthogonal unless they coincide. Thus the repeated line is common to all rows and every coefficient is in its orthogonal plane. Each $M_h$ is isotropic in that plane, forcing it onto that one line. This contradicts distinct rays.

Otherwise a row gives an orthogonal basis of three nonisotropic lines. Use these as coordinate axes. The next row has zero in its corresponding coordinate at each position. Any two vectors there have just one potentially shared coordinate, so orthogonality leaves at most one occurrence per coordinate. All three are nonzero. Thus this row permutes the same three lines, avoiding the first row at every position. The third row is forced by the columns. The resulting Latin square assigns its line according to $r=i+j$ alone or $s=i-j$ alone. Indeed after naming the first row in order, either derangement of three letters is a cyclic shift and the last row takes the remaining shift.

Take the first possibility and let $h=(a,b,c)$. Then for fixed $b,c$ the matrix is
\[
              M_h=\sum_{r=0}^2\omega^{ar} L_r(b,c)D_r ,
\]
where the $D_r$ are orthogonal with nonzero determinants. Taking the determinant for all three $a$ gives zero Fourier sums of the three scalars $L_r^2\det D_r$ with distinct frequencies $2r$. All vanish, contradicting nonzero $M_h$. The other possibility exchanges $r,s$.

## Reverse test and limit

These restrictions recover the entire projective orbit requirement from compulsory mode occurrence and legal recombination of two rows. Erase just the distinct-ray requirement and a single nonzero constant six-vector multiplied by one character passes the quadratic minors, though it also loses eight compulsory modes. A stronger control retaining **all nine** is obtained from two three-entry factors. Take the three individual site characters on each side as the entries, on the linear section used above. Their rectangular outer product realizes all nine modes and has rank one everywhere. Each two-site ratio takes at most three values. This demonstrates why accepting just one three-by-three block of pair tests and dropping the irreducible ratio law is too weak.

On the full affine alternative the 21 quadratic weights have **no** uniquely decomposable unordered sum. Of the 81 frequencies, 60 have two decompositions, 15 have five and six have six. The [small independent calculation](../test_composition64_product.py) compares literal site weights with the abstract split coordinates. The second test above cannot be transplanted one coefficient at a time to the full group. A next test must keep the coupled polar equations at the multiply represented sums.
