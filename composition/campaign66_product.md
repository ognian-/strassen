# The complete degree-21 test for alternating markings

[Forecast](campaign66_product_forecast.md) · [First map](sixtysix/product_first.py) · [Ranks](../artifacts/campaign66/product_first.json) · [Second map](sixtysix/product.py) · [Counts](../artifacts/campaign66/product.json) · [Complex degree ten](campaign66_product_grid.md)

Allow a rational Hodge witness mixed with arbitrary other summands. Assume that **on each of the four exceptional shapes** its raw coefficients alternate under slot permutations, with nonzero amplitude on the required orbit. The [symmetrized rational vector](campaign63_product.md#a-converse-before-the-second-observation) satisfies this. Under this hypothesis **no rational degree-21 equation works**. In fact for the exceptional part alone its first-order kernel in that degree is exactly
\[
 f=c h_7(x^3)+ h_6(x^3)L(x),
\]
with $L$ an arbitrary homogeneous cubic and $h_j$ the complete homogeneous polynomial. This gives 57 degrees of freedom before the second observation. We have not deduced alternation from an arbitrary degree-21 equation. The unrestricted rational lower bound remains 21, by [LXV](campaign65_product.md).

## First order

Keep the separated grades for rational equations from [LXIV](campaign64_product.md#which-part-of-the-tensor-is-changed). For an ordinary exponent residue $r\in\{0,1,2\}^6$ there are columns $x^{r+3u}$, $|u|=(21-|r|)/3=n$. On grade $d=1,2$ use compressed shapes $w$ of the [earlier table](campaign63_product.md#the-fifteen-coordinate-lines-must-all-be-filled). A compressed target $z$ with $3z+r+d\mathbf1\le32\mathbf1$ gives the row
\[
                 \sum_\pi\operatorname{sgn}(\pi)F_{z-\pi w}.
\]
Negative indices contribute zero. Use only targets with **no** term from the other shape of this grade, so the amplitude divides out. All shapes occur by unit transport and alternation. Sorting $r$ costs no information here.

The ranks below are lower bounds over the rationals by sparse elimination modulo 331. The program orders sorted targets by the number of terms and selects fourteen permutations per target by a fixed seed. This selects minors, with no inference from a random failure. Each nonzero pivot is checked directly. The interlacing argument of LXIII gives the converse since both $h_6$ and $h_7$ annihilate all first rows on each shape separately, and multiplication preserves the first-order ideal. The seven independent unshifted solutions are $h_7$ and the six $x_i^3h_6$. Independence follows already on the pure powers and two-site terms. All other surviving rows of the table have one solution, $x^rh_6$.

| Sorted residues | Columns | Rank |
|---|---:|---:|
|000000|792|785|
|000012, 000111|462|461|
|000222, 001122, 011112, 111111|252|252|
|012222, 111222|126|126|
|222222|56|56|

## The second observation on an arbitrary cubic

In the [square test](campaign63_product.md#the-geometric-obstruction) keep the same grade-one alternating coefficients. A term $x^\lambda h_a(x^3)h_b(x^3)$ of $f^2$ read with $h=31\mathbf1-3z-r$, $|h|=84$, requires $\lambda=r+3u$. On label $3\pi w+\mathbf1$ with reduction at $i$, take the coefficient of
$y^{z-u-\pi w+11e_i}$ in $h_a(y)h_b(y)$ and multiply by $32-3(\pi w)_i$, omitting the common denominator 99. A compact check uses $S_n=1+\cdots+q^n$, zero for $n<0$. Put $m=z-u$. Sum over $i$ the coefficient of $q^a$ in
\[
 \det\left[(32-3w_j)^{[t=i]} S_{m_t-w_j+11[t=i]}\right]_{t,j}.
\]
This simply counts the possible ordered splittings with the sign of each permutation. It also shows why the sum vanishes at repeated entries of $m$.

1. For $r$ of weight six, only $[x^r]L^2$ contributes. Use $z=(0,1,5,7,9,10)$, placing the 10 away from any 2 of $r$. The LXIII value is six on $D$, zero on $C$. Thus every such coefficient vanishes.
2. For $r$ of weight three put $P_i=[x^{r+3e_i}]L^2$ and $b=[x^r]L$. Use $z=(0,1,5,8,9,10)$, then $z=(0,1,6,7,9,10)$. The program gives respectively
   \[
                   6P_3+6cb=0,\qquad 6P_2+6P_4+24cb=0.
   \]
   Entries are indexed from zero. Again the other shape gives zero. The first equation can put the 8 on any axis while avoiding the possible 2 at the 10. Consequently $cb=0$ and all $P_i=0$.
3. Hence $L^2$ has only cube exponents. Each individual coordinate rotation by a cube root therefore acts on $L$ by a sign and has order three, so fixes $L$. Write $L=\sum_i b_i x_i^3$.
4. Use $r=0$ and $z=(1,1,5,7,10,10)$. Both equal pairs must be broken, leaving only $12(b_0-b_1)(b_4-b_5)$ from $D$, zero from $C$. The same holds for any two disjoint pairs, so all but at most one $b_i$ are equal. Write $L=b\sum x_i^3+e x_0^3$ after permuting. At $(8,0,1,7,8,10)$ the reading is $6e^2$. At $(6,0,1,8,9,10)$ with $e=0$ it is $6(c^2+5cb+3b^2)$. The other shape again contributes zero. The discriminant 13 excludes a nonzero rational solution.

In reverse, a putative survivor would have to violate the alternating slot law of the particular rational producer that made degree eighteen so difficult. The general propagation problem has changed. At degree 21 with this law, first order allows 56 coefficients on the old generator and one genuinely new generator. Testing only multiples of the old one would miss the last quadratic form.

## Adjacent cancellation with all power terms present

This experiment returns to a **single marked orbit**, with all twenty entries nonzero. Put $1\le d\le17$ and consider
\[
 f=\sum_i x_i^{33}Q_i+x_0^{32}x_4^2 L+x_4^{32}x_3^2 M,\qquad
 |Q_i|=d,\quad |L|=|M|=d-1.
\]
Use any complex coefficients. The first four tube tests are silent. In the fifth, *all* equations reduce exactly to
\[
                  L^2M^3=0\quad\text{in}\quad
 \mathbb C[x_1,x_2,x_3,x_5]/(x_1^{17},x_2^8,x_3^{23},x_5^{11}),
 \qquad x_0=x_4=0 .
\]
When the multiplier degree is negative this vanishing is automatic.

Indeed follow the [LXV floor budget](campaign65_scroll.md#which-cyclic-changes-are-jointly-silent) with $a,b$ occurrences of the two adjacent terms. The single-site rule prevents failure unless $v_0<a$. In this case $v_4=33-2v_0$ and to avoid a compensating carry at site four one needs $b\ge2(a-v_0)+1$. Hence $a+b\ge v_0+4$. Up to order five only $v_0=1$, $a=2,b=3$ work. This gives exactly the label $v_7$, no $Q_i$ factors, and after debiting five multiples of 33 the entries are $(-1,16,25,10,32,22)$ before the additional exponents. To remain below budget the added exponents must be zero on axes zero and four and within the displayed bounds elsewhere. Conversely on those terms the only negative entry is $-1$ and the floor sum is four. Each sum has its own complementary multiplier giving that reading, with common nonzero multinomial and pole factors for all decompositions of that sum. This proves the equivalence even with cancellations.

Thus in degree 35 actual cancellation cannot save two linear forms nonzero on the cut. In contrast at $d=10$ put
\[
 L=x_3^5 x_2^3(x_1+x_2),\qquad M=x_3^4 x_1^4(x_1-\tfrac23x_2).
\]
The only potentially surviving term has exponents $(16,7,22)$ on sites $1,2,3$ since their sum is 45. Its coefficient is $2-3\cdot 2/3=0$. Replacing $2/3$ by 1 revives it without any change in the monomial list. This answers the adjacent cancellation question for this family through order five, not geometric support.
