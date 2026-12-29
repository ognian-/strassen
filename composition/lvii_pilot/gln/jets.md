# Local measurements can recover a deformation while losing its starting point

[Parameter count](parity.md) · [Unramified curve](unramified.md) · [Lifting](lifting.md) · [Computation](jets.py) · [Certificate](../../../artifacts/campaign57_pilot/gln_jets.json)

For the Arthur specializations of size $m\ge2$ set $h=\lfloor m/2\rfloor$. The experiment here is to vary the arithmetic Frobenius of a fixed geometric parameter and keep the **same** variation at all places. The underlying Arthur group need not survive the variation. The coefficient field $K$ is algebraically closed of characteristic zero. We use formal series at one in $2h$ variables.

* One specified degree-two place detects all $2h$ tangent directions at every starting class. All odd-degree places together see only $h$ directions.
* In the rotated diagram range and the four-class column, two different families pass through the same spherical system. Quadratic observations see their difference to order two. A quadratic and a quartic place together see it to order one. These are sharp thresholds.
* The two resulting orders of observation are the two ideals $I^2$ and $I$ in §3. They give an exact count of missing coefficients in all finite jets. We also obtain all the 2-adic Smith exponents for the quadratic **contrast** in §4.

## 1. Two groups of planes

For the eight-dimensional input the two rotation operators $Z,R$ in [the parity calculation](parity.md#3-one-common-four-leg-operator) have four distinct reciprocal pairs of weights. The geometric reflection exchanges the two lines in each pair. The Frobenius $r$ permutes the four planes in **two cycles of length two**. In fact it rotates the weight labels by $(a,b)\mapsto(b,-a)$ up to simultaneous negation, with the lift signs fixed by nonzero trace. No plane is fixed, as is seen on either of the weight lists. Write $U,V$ for the two four-dimensional sums.

On the copy of the Arthur diagonal of positive weight $j$ in $U$ multiply the Frobenius by $u_j$, and on weight $-j$ by $u_j^{-1}$. Do the same on $V$ using $v_j$. Here $j=1+(m\bmod 2),3+(m\bmod2),\ldots,m-1$. Leave the neutral weight alone. These changes preserve the form, commute with the finite part and define Weil parameters. At a point of degree $a$ the additional factors are raised to $a$.

An equivalent local parametrization uses $s_j=u_j^2,t_j=v_j^2$ and changes Frobenius on only **one** plane of each two-cycle. Diagonal rescaling on the two planes conjugates this to the equal distribution above. The involutions $u_j\mapsto-u_j$ or $v_j\mapsto-v_j$ are realized by changing signs on the corresponding weight and its opposite on one plane. The two coordinate systems agree formally in characteristic zero and have different integral costs at two.

## 2. A place and its differential

For odd degree the return on each two-plane cycle exchanges the planes and its square is a reflection on each. Both four-dimensional finite parts therefore have spectrum $1,-1,i,-i$ up to an overall sign. Exchanging $U,V$ is invisible. This remains true for all regular class functions. On opposite nonzero weights conjugators can be paired with their inverse transposes, and on a neutral weight one may use identity. At the equal point the common kernel contains all $h$ antisymmetric directions. Powers divisible by four recover the symmetric directions by a Vandermonde calculation on the distinct positive and negative weight scales, already at one rational point.

For an even-degree place the finite matrix either reflects on each plane or rotates on each plane. A reflection contributes one positive and one negative eigenvalue per plane. Write the rotation angles in units of $\pi/4$. For an element $\delta(i,j)\tau^e r^a$ the rotation case has $e=a/2\bmod 2$. The angles are
\[
            i X+j Z_2+(a/2\bmod2)b,
\]
where $X,Z_2,b$ are the torus coordinates of $Z,R,B$ respectively in [the table calculation](parity.md#3-one-common-four-leg-operator). The extra factor is $c\alpha(c)$ from $r^2$. Record absolute angles from 0 to 4, sorted within each cycle, up to simultaneous $x\mapsto4-x$ and resorting. Retain the two cycles separately.

Take the [quadratic point](unramified.md#3-exact-small-places-on-the-new-curve) over $T=3+2D$. It has $(i,j,a/2\bmod2)=(0,1,1)$. Choose the order of the cycles by taking the lexicographically smaller profile under exchange after sign normalization. The profile is
\[
      (0,2\mid 2,2)\quad(k=0),\qquad (1,1\mid 1,3)\quad(k=1,2).
\]
There is a different eigenvalue multiplicity list in each cycle. Neither list is proportional to the other, since both have total multiplicity four. The total lift trace is nonzero. Its square and the products of the $i$-th characteristic coefficient with the $i$-th power of the trace descend to the projective group. A formal square root with the chosen constant term therefore recovers the characteristic coefficients.

At a fixed positive weight the logarithmic derivative of the characteristic polynomial has residues proportional to the multiplicities times the relative eigenvalue velocities. More precisely, for $\det(z-F)$ the variation divided by the original polynomial is $-\sum_\lambda\sum_{\lambda_i=\lambda} d\lambda_i/(z-\lambda)$. Different weights stay separate by absolute value. Thus the two independent lists of multiplicities recover both variations at each positive weight. This gives rank $2h$. By formal inversion, completed class observations at this one place generate the entire power series ring at the selected starting class. It is the least possible place degree.

## 3. Comparing two entire families

The comparison here allows a change of formal coordinates before comparing the readings. The quadratic point above fixes coordinates for the comparison, since it is invertible onto its image. In each spherical system its map is identical on all the candidates using the indicated order of cycles. For odd $m$, equality of the paired weight spectra gives conjugators of determinant one on the nonzero weights, and on the neutral piece use the original inner conjugacy at that place. For even $m$ the form instead pairs opposite blocks symplectically. This is why the ordered profiles suffice, without an extra local orientation bit.

The [finite calculation](jets.py) enumerates four choices of each of $i,j$ and two of $a/2\bmod2$. In each spherical system all ordered profiles agree with one exception. In the rotated diagram range and column two the four starting classes split in two. In the notation $(e,c)$ the two groups are
\[
        \{(0,J),(1,E_1J)\},\qquad \{(0,E_1J),(1,J)\}.
\]
This holds for either rotated row, with the rows identified by the prescribed reflection at even length. Thus the numbers of distinct images as formal families are 11 for odd lengths $m>1$ and 7 for even lengths. These counts concern the given branches with their places fixed.

Here is the complete difference rule. Each entry describes two profiles up to interchanging the families.

| degree modulo four | $(i,j)$ | profiles |
|---|---|---|
| 2 | $(0,0),(2,2)$ | $(0,4\mid0,4)$ and $(0,0\mid4,4)$ |
| 0 | opposite parity | $(1,1\mid1,3)$ and $(1,3\mid1,1)$ |
| any | all remaining cases including reflections | equal |

Write $R=K[[u_j-1,v_j-1]]$, $I=(u_j-v_j)_j$, with all $h$ positive weights understood. In $R\times R$ form the closed algebra generated by the pairs of spherical readings at the same places. The result is
\[
 \boxed{
 \begin{array}{ll}
 R\times_{R/I^2}R &\text{for all places of degree at most three},\\
 R\times_{R/I}R &\text{for all places}.
 \end{array}}
\]
The quadratic coordinate point supplies the whole diagonal copy of $R$. Hence it suffices to determine the ideal of reading differences.

**Degree two.** For the first row of the difference rule take the point over $T=3D$. Call the two profiles mixed and pure. Both are symmetric under exchanging the cycles, allowing a simultaneous central sign. For odd length the neutral part has equal multiplicities of both real signs and permits an orientation correction. The two profiles agree on the diagonal, so every difference lies in $I^2$ by symmetry. For odd $n$ the trace of the $n$-th power vanishes identically in the mixed case. In the pure case it is, up to sign,
\[
  L_n=4\sum_{j>0}
     \left(17^{nj}(u_j^{2n}-v_j^{2n})
            +17^{-nj}(u_j^{-2n}-v_j^{-2n})\right).
\]
Although a single odd trace depends on a lift, every product $L_nL_r$ is an admissible reading. The first $h$ odd indices have independent differentials on the contrast coordinates. After dividing a column by $17^j-17^{-j}$ and a row by $8n$, one gets the monic polynomials of degrees $0,\ldots,h-1$ in the distinct values $17^{2j}+17^{-2j}$. Thus the $L_n$ generate $I$ in the formal ring by Nakayama's lemma. Their products generate $I^2$.

**Degree four.** In $\mathbf F_{17^4}$ put $\lambda^4=3$ and write four coordinates in ascending powers of $\lambda$. An explicit point and a square root are
\[
    T=(10,8,5,0),\qquad y=(12,9,16,1),\qquad s=(0,0,3,8).
\]
Here $T^{289}\ne T$, $s^2=T$ and $y^4=f(T)$. The $(17^4-1)/4$ powers of the ratios $(s-a)/(s+a)$ for $a=\lambda,13\lambda$ are $4,1$. This gives the second row with $(i,j)=(1,0)$. There the two readings are exchanged by swapping $u,v$. The same independent-multiplicity argument as in §2 shows that their differences span $I$ modulo the maximal ideal times $I$, hence generate $I$. This finishes the proof of the two ring formulas.

The second-order distinction already occurs at **one** quadratic place, by the square of the first odd trace. For a first-order distinction of the families as unlabelled images one needs both kinds of even degree. For degrees divisible by four alone, one global exchange of cycles aligns the two families to first order. To see the uniformity of that exchange including the places at which there was no difference, inspect the rotation table for $a=0\bmod4$. In that range, in the two rotated rows, entries of equal parity are symmetric under cycle exchange up to the lift sign. For degrees two modulo four alone no exchange is needed to first order. Odd degrees are symmetric. Thus the first-order minimum is two places and total degree six.

For $n$-jets the codimension inside two independently specifiable series is the length of the common quotient truncated at order $n$. In the all-place case this is $\binom{n+h}h$. The restricted case adds $h\binom{n-1+h}h$ for $n\ge1$, the dimension of terms linear in one contrast times a series on the diagonal. This is a count of **jointly lost** directions even though each single branch was already parametrized at one point.

## 4. Integral cost in the first nonzero quadratic contrast

At the common starting point take the degree-two part of the difference of the two series in the exceptional comparison. Equivalently set $v=1$ and record the ordinary monomial coefficients in $u_i-1$ of total degree two. Use the ring generated by **all integral regular class functions** at places of degrees at most three in the split adjoint model, with the displayed normalization. Localize at two. No identification with a lattice of automorphic functions is needed.

Set $\epsilon=m\bmod2$. In the equal-distribution coordinates define
\[
 e_k=8+\epsilon+12(k-1)+v_2((2k-2+\epsilon)!),\qquad 1\le k\le h .
\]
In the one-plane coordinates subtract one from each $e_k$. The 2-adic Smith exponents in the quadratic coefficient lattice, sorted after forming them, are exactly
\[
          \boxed{e_i+e_j\ (i<j),\quad 2e_i-1\ (1\le i\le h)} .
\]
Odd trace products alone give $2e_i$ on the diagonal. Thus at $m=2$ the full multiplier is $2^{15}$ in equal-distribution coordinates or $2^{13}$ in one-plane coordinates.

### The linear lattice upstairs

In the two coordinate systems the odd trace matrix is respectively
\[
       8n(17^{nj}-17^{-nj})
       \quad\text{or}\quad 4n(17^{nj}-17^{-nj}),
       \qquad n=1,3,\ldots,2h-1.
\]
We can divide rows by $n$ locally at two. The monic polynomial reduction in §3 shows that all further odd indices add no rows to the lattice. Set $x_j=17^{2j}+17^{-2j}$. Order the exponents $j_k=2k-1+\epsilon$ and use the Newton polynomials $\prod_{i<k}(x-x_{j_i})$. In equal-distribution coordinates row $k$ at column $l\ge k$ has valuation
\[
  8+v_2(j_l)+\sum_{i<k}\big(10+v_2(j_l-j_i)+v_2(j_l+j_i)\big).
\]
Indeed $v_2(17^{2a}-1)=5+v_2(a)$ by repeated squaring, and $x_j-x_i=(17^{2j}-17^{2i})(1-17^{-2j-2i})$. For $\epsilon=0$ the variable factorial product is $\prod_{i<k}(l-i)(l+i-1)=(l+k-2)!/(l-k)!$. For $\epsilon=1$ it is $l\prod_{i<k}(l-i)(l+i)=(l+k-1)!/(l-k)!$. Each is divisible by its value at $l=k$. Thus dividing rows by the stated powers of two leaves an invertible triangular matrix. This proves the exponents of the linear lattice upstairs.

### All class functions downstairs

Only the two profiles over the first row of the difference rule matter. In the torus of the vector lift write the eigenvalue pairs as $x,x^{-1}$. In symplectic type an integral Weyl-invariant Laurent polynomial is an integral symmetric polynomial in $x+x^{-1}$ for the different pairs. This follows by the reciprocal-power recursion in each variable and then the symmetric polynomial theorem. Equivalently use the coefficients of $\det(1+z F)$ up to the middle, since the elementary symmetric functions in the sums and these coefficients differ by a triangular integral transformation with diagonal one. Descent through the common sign imposes even parity of the total degree.

In even orthogonal type permutations and even inversions replace the full signed Weyl group. An orbit of exponents with a zero entry still gives a full signed orbit. With no zero entry it gives one of two halves. At the relevant quadratic places the neutral coordinates consist of two $1$ and two $-1$ on the torus. An inversion there changes the parity of the inversion set without changing the value. Each half therefore evaluates to half the full sum. For any assignment of absolute exponents to coordinates the full sign sum at the neutral coordinates contributes a factor $2^4$. Thus even these halves restrict to **integral** symmetric polynomials in the moving sums. The neutral multiset is stable under negation, so only even parity survives on moving coordinates. One may remove the neutral factor $(1-z^2)^4$ from the characteristic series by integral series division. Conversely the even coefficients and products of odd coefficients on the lift descend to the adjoint model, since they are invariant under the central group scheme of order two. This proves that the following calculation with the characteristic series is exhaustive for the specified contract.

Write $F_{\rm p}(z),F_{\rm m}(z)$ for the pure and mixed $\det(1+zF)$ respectively. Their logarithmic ratio is odd in $z$ because every even power trace agrees. The power trace expansion is
\[
 \log(F_{\rm p}/F_{\rm m})=\sum_{n\ {\rm odd}>0} L_n\,z^n/n .
\]
The mixed series is even with constant term one, and all $L_n$ vanish on the diagonal. Divide both characteristic series by the mixed series for the calculation of the leading differences. At degree one the odd coefficients span the linear lattice above. At degree two the even difference is the coefficient series of **one half** the square of this linear series. Multiplication and division by the common even unit at the starting point are triangular operations. Products of odd coefficients already give all pair products of the linear lattice. In the coefficient of $z^{2n}$ we can therefore subtract all cross terms and keep exactly half the square of the $n$-th linear coefficient for odd $n$. These halves together with all pair products are unchanged as a lattice under any integral basis change of the linear lattice, by expanding a square. Diagonalizing the latter proves the formula. Multiplying readings from more places cannot improve this leading degree, since every difference already vanishes to order two.

The [independent tests](../../../test_composition57_gln_jets.py) multiply the $8m$ individual characteristic factors in truncated series, retaining all even differences and all pairs of odd coefficients. They use 215 binary digits through $m=9$, with pivots strictly below that precision. The linear matrix has a separate exact integer Smith check through $m=14$. The proof above applies at all lengths. Nothing in this lattice calculation asserts that integral excursion operators on integral cusp functions have the same prices.
