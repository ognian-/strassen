# Three paired twists recover four labels

[Lean use of two Hecke characters](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L404) · [Test program](twists.py) · [Exact data](../../../artifacts/campaign57_pilot/gln_twists.json) · [Overview](langlands.md)

The number-field argument indexes conjugates by two group elements, varies two Hecke characters, and extracts an addressed tensor product. Its proof uses induction, base change, multiplicity one at split places, control of ramification and twists of unbounded order. We can isolate the measurement at a fixed split place and solve a different question about it. How many character choices are needed when one knows there is a tensor product?

**Result.** With two conjugates of each of two rank-one inputs, three nonadaptive twists suffice to recover the four labelled products over $\mathbb C$. Every two fail. The construction uses actual finite order Hecke characters of $\mathbb Q(i)$ and the two primes above 5. The smallest common phase order allowing the three measurements to generate **all homogeneous polynomial observations of degree at least two**, integrally over the cyclotomic integers, is **28**. This last result has a stronger observation contract than recovery on points. The bound covers arbitrary choices of the three exponent pairs in this experiment.

## 1. The model and the elementary grid

Write
\[
  x=(A_0 B_0,A_1 B_0,A_0 B_1,A_1 B_1),\qquad
  q(x)=x_0x_3-x_1x_2=0 .
\]
The two independent phases are $s,t$. A test returns the local inverse Euler polynomial with roots in the Satake convention
\[
      P_{s,t}(X)=\prod_{r=0}^3(1-x_r l_r X),\qquad l=(1,s,t,st).
\]
Only the four products are sought. Scaling the input pairs inversely leaves them fixed. The phases are chosen before the unknowns.

For any two tests $(s_1,t_1),(s_2,t_2)$ take $A=(1,-s_1^{-1})$, $B=(1,-t_2^{-1})$. Replacing $B$ by $-B$ negates the four nonzero entries. The first reading contains opposite pairs through $A$ and the second through $B$. Thus both readings stay the same. In the $2\times2$ grid of phases $\{1,\zeta\}^2$ even three tests always have this obstruction. A row and a column cover any three corners. At the missing corner the first sum changes sign and is nonzero for $\zeta\ne1$.

The full grid also works for four *unrelated* polynomials of constant term one and degree at most $r$ in place of the four linear factors. At degree $j$, subtract the already known terms. The remaining matrix is
\[
  \begin{pmatrix}1&1\\1&\zeta^j\end{pmatrix}^{\otimes2}
       \sim \operatorname{diag}(1,d_j,d_j,d_j^2),\qquad d_j=\zeta^j-1.
\]
Use row and column subtraction, with no division by $j$. For any number of binary axes the multiplicities of $d_j^k$ are the binomial coefficients. In characteristic zero, phase order $h>r$ suffices. For $h\le r$ even genuine products can fail. Take singleton $A$ entries equal to one, and $B$ entries the multisets $\mu_h,c\mu_h$ with $c^h\ne1$. Swapping them preserves every order-$h$ reading. Append the same fillers to reach $r$. For equal rank-two inputs with $h=4$ use both $A$ entries $\{1,i\}$ and the two $B$ entries $\{1,-1\},c\{1,-1\}$. This gives the same obstruction. Over cyclotomic integers all degree stages are invertible exactly when every order $h/\gcd(h,j)$ for $1\le j\le r$ exceeds one and has at least two distinct prime divisors. Use the evaluation of the cyclotomic polynomial at one, or the argument below. For instance order 15 works integrally through degree two, and order four supports field recovery through that degree with two different nonunit stages.

## 2. A quadratic criterion for three tests

Let $R=\mathbb Z[\zeta_h]$, choose three pairs $s_i=\zeta_h^{u_i}$, $t_i=\zeta_h^{w_i}$ and work in $R[x_0,x_1,x_2,x_3]/(q)$. Write $L_i$ for the first elementary coefficient (with the sign removed) and $H_i$ for the second. Let $L$ be the three by four matrix of the $l_i$. Put $v_j=(-1)^{j+1}\det L_{\widehat j}$ for indices starting at zero. Let $M$ have the nine degree-two rows
\[
     L_iL_j\quad(i\le j),\qquad H_i\quad(1\le i\le3)
\]
in the basis $A_0^{2-a}A_1^aB_0^{2-b}B_1^b$, $0\le a,b\le2$. Signs and row order may change the determinant by a unit.

**Criterion.** The coefficients of the three polynomials generate every homogeneous observation of degrees at least two over $R$ if and only if both $q(v)$ and $\det M$ are units. The same test applies over a field with “unit” meaning nonzero.

Necessity for $\det M$ follows by looking at degree two. For $q(v)$ reduce at a maximal ideal at which it vanishes. If $L$ has rank three, its line of zeros then contains a nonzero point of the rank-one cone. If its rank is smaller the same assertion holds over the algebraic closure, by restricting the quadratic to a plane. Every observable of degree three vanishes there. Indeed the third elementary coefficient is
\[
   x_0x_3 s_i t_i L_i
\]
on the cone. Some individual coordinate cube is nonzero.

For sufficiency choose a linear coordinate $\lambda$ taking value one on $v$, possible since $q(v)$ is a unit. The matrix with rows $L$ followed by $\lambda$ has determinant one. Thus $x=y+\lambda v$ with $y$ linear in the three $L_i$. Inverting $M$ yields every quadratic, in particular $\lambda^2$ and $\lambda L_i$. Use
\[
     q(v)\lambda^3=-\lambda q(y)-\lambda^2 B_q(y,v),
       \qquad B_q(y,v)=q(y+v)-q(y)-q(v).
\]
This covers the only missing cubic. Products give every higher degree. The proof uses no division by two.

**Information retained.** Over a field, a nonzero point has some $L_i\ne0$. Divide the recovered $x_jL_i$ by that value. The all-zero first sums give the origin. On the nonzero torus a uniform inverse is available by allowing the inverse of the fourth coefficient, recovering $x_j$ times that coefficient in degree five. Yet the homogeneous subalgebra misses exactly one degree-one direction. The map on the affine cone is finite, is an isomorphism away from its vertex, and identifies the zero tangent with the nonzero dual-number point $\epsilon v$ at the vertex. Here $\epsilon^2=0$. This last point is on the determinantal scheme. It need not factor into a pair of free vectors over the dual numbers. This identifies the first missing jet precisely and puts a limit on transferring field-level recovery to arithmetic deformation problems.

### A short determinant certificate

The nine-row check has a four-row shortcut. With columns indexed by $j=0,\ldots,3$ set
\[
 P=\begin{pmatrix}
    v_3&-v_2&-v_1&v_0\\
    (-v_j l_{1j}^2)_j\\
    (-v_j l_{2j}^2)_j\\
    (-v_j l_{3j}^2)_j
 \end{pmatrix}.
\]
Then $2\det M=\pm\det P$. To see this, work first over the rational function field in the phases. Adjoin the row $q$ to the nine forms in all ten quadratics. This changes the determinant at most by sign since $q$ identifies two monomials with coefficients $1,-1$. Change to the linear coordinates $(L,\lambda)$ of determinant one. Expand on the six products of $L$'s. The four remaining rows are $q,H_1,H_2,H_3$. The columns of the residual determinant are their polarizations at $v$ in the three $L$ directions, then their values at $v$. Doubling the last column gives the fourth polarization, along $v$. In the original coordinates these polarizations are $P$ because $L_i(v)=0$. This polynomial identity descends to integer coefficients. The code halves the **integer coefficients** before any reduction and checks the full nine by nine determinant independently at the reported designs. Also, by expansion
\[
   q(v)=\pm\prod_{i<j}(s_i-s_j)(t_i-t_j).
\]

## 3. Exact phase choices and arithmetic cost

| $h$ | Exponents $(u_i,w_i)$ | Absolute norm of $\det M$ | Elementary orders at $1-\zeta_7$ |
|---|---|---:|---|
| 7 | $(0,0),(1,2),(3,6)$ | $7^{18}$ | $0,0,1,1,2,2,3,4,5$ |
| 7 | $(0,0),(1,1),(2,3)$ | $7^{10}$ | $0,0,1,1,1,1,2,2,2$ |
| 28 | $(0,0),(1,9),(2,19)$ | $1$ | invertible everywhere |
| 56 | $(0,0),(1,2),(3,6)$ | $1$ | invertible everywhere |

At order seven both designs work away from seven and both have smallest positive **integer** quadratic multiplier seven, since $7$ has uniformizer order six. The second saves three steps of local precision. Its profile is best possible at seven. All phases specialize to one, so only two quadratic directions are present at order zero. Modulo the square of the uniformizer, the six product rows lie in the span of $L^2,L\partial_s L,L\partial_t L$ and the three other rows lie in the span of $H,\partial_sH,\partial_tH$ at $(1,1)$. Thus at most six elementary orders can be below two. This gives the displayed componentwise lower bound. The improved design attains it.

One way to find the first design is to take $t_i=s_i^2$. Writing $S_1,S_2,S_3$ for the elementary functions of the three $s_i$ and $V$ for their Vandermonde product, the kernel vector is $V(-S_3,S_2,-S_1,1)$. The polar calculation gives, up to sign,
\[
 \det M=V^4\prod_{i<j}(s_j^2-s_i^2)\ S_3(S_2^3-S_1^3 S_3).
\]
The last difference is $\prod_i(s_js_k-s_i^2)$ where $\{i,j,k\}=\{1,2,3\}$. The three exponents must in particular avoid a three-term progression modulo the phase order. Restricting the search to this curve would miss the best integral design.

### Why 28 is minimal for this contract

A difference of two order-$h$ phases is a unit precisely when their ratio has order neither one nor a prime power. Indeed the norm for a primitive root of order $m>1$ is a power of $\Phi_m(1)$. Factoring $m=\prod_{d\mid m,\ d>1}\Phi_d(1)$ and inducting gives value $p$ for powers of $p$ and one otherwise. Thus the exponents on each axis must be distinct modulo $h/p^{v_p(h)}$ for every $p\mid h$.

When any such quotient is below three this is impossible. At quotient three reduce at the prime above $p$. Both lists are precisely the three cube roots. One list is either a constant times the other or a constant times its reciprocal. In the first case $v$ is supported on the middle two coordinates, in the second on the outside two. The three polars of $H_i$ at $v$ are then all proportional. In the residual determinant before doubling its last column, adjoining the values $H_i(v)$ to these three rows gives rank at most two, also in characteristic two. Hence the quadratic criterion fails. This also covers all common orders below 28 except 20. Order one has repeated tests.

At 20 the projections must be distinct modulo both four and five. Scale the columns by moving the first pair to $(1,1)$, corresponding to exponents $(0,0)$. Some two first exponents have odd difference, and that difference is also prime to five. Choose them first and apply a cyclotomic automorphism to give $(0,0),(1,j),(k,l)$. There are **432** lists remaining. Enumerate them, form the signed cofactor polar determinant, halve as an integer polynomial, and compute the norm via the multiplication matrix modulo $\Phi_{20}$. The smallest nonzero norm is **256**. The [finite exhaustion](twists.py) gives no unit. At 28 the displayed lists satisfy the axis test and the norm is one. The calculation proves minimality for this polynomial criterion. It leaves open smaller integral solutions if denominators from the input are allowed and only the torus matters.

## 4. Realizing the phases at a split place

Use the ordinary ideal convention for unramified characters. In $\mathbb Z[i]$ take $w=(2+i)$ and $\bar w=(2-i)$. For an auxiliary rational prime $p$ choose the indicated residue $i_0$ of $i$, and put $a=2+i_0$, $b=2-i_0$, $e=(p-1)/h$. In each row $e$ is a multiple of four, $i_0^2=-1$ and $g=(a/b)^e$ has exact order $h$ modulo $p$.

| $h$ | $p$ | $i_0$ | $e$ | $g$ |
|---:|---:|---:|---:|---:|
| 7 | 29 | 12 | 4 | 25 |
| 15 | 61 | 11 | 4 | 56 |
| 28 | 113 | 15 | 4 | 56 |
| 56 | 673 | 58 | 12 | 219 |

All ideals are principal by Euclidean division in the Gaussian integers. On ideals prime to the indicated prime above $p$ send $(\alpha)$ to $\zeta_h^j$ where the residue of $\alpha^e$ is $g^j$. The units disappear and the assignment is multiplicative and trivial on the principal ray. This is a finite-order Hecke character $\chi$ with $\chi(w)/\chi(\bar w)=\zeta_h$. For the general convention see [Molin and Page on finite order Hecke characters](https://www.normalesup.org/~page/Recherche/Documents/exposes/bristol-08-08-22.pdf#page=4). One may construct the idele character directly by using the unramified local values at other primes, at the distinguished prime using the inverse residue character on units and value one on a fixed global generator of that prime. The product is one on global elements. Complex infinity is trivial.

Twist the two inputs separately by $\chi^u,\chi^w$ (here $w$ in an exponent denotes the second integer). Normalize by the known common value on the conjugate prime. If the opposite reciprocity convention is used, take the inverse characters. The lower-bound signs are also realizable. At 17 take $i_0=4$ and the quadratic residue character. The eighth powers of $6,-2$ are $-1,1$. This gives ratio $-1$. The quadratic character modulo three of the ideal norm is $-1$ on both primes. Products of these characters with inverse powers of $\chi$ realize the ratios and simultaneous negation used in §1, up to a common nonzero factor. More generally the same construction works for the ratios of **any two permitted unramified Hecke twists at this split prime** by using their inverse characters. Section 5 shows how adaptive disclosure can do better.

## 5. Adaptive disclosure reduces three tests to two

Allow the second pair of characters to depend on the first polynomial. For nonzero complex entries run the untwisted measurement first. If **every** ratio of its four roots belongs to $\mu_{14}$, use an order-five phase $s$ for the second test. Otherwise use order seven. In each case $t=s^2$. The fifth-order character can be taken as the cube of the order-fifteen character. Each test is among three available globally. The choice uses only the first unordered multiset. The worst-case number of measurements is exactly two, since the one-test obstruction remains.

To prove this, fix odd order $h\ge5$ and consider the four distinct weights $1,s,s^2,s^3$. Partition the roots by equality modulo $\mu_h$. This partition of values is unchanged by the twist. For any compatible arrangement, the product of the twisted values in each class divided by its original product gives the product of the weights at its assigned positions. A singleton therefore fixes its position. A class of size at least three forces all four entries into that class by the rank-one identity. If every class retains its positions and has size at most two, the assignment within a two-element class is unique. Swapping two distinct values changes its twisted sum by their difference times a nonzero weight difference.

Only two classes of size two can still pose a problem. The only disjoint pairs of weights with equal product are positions $03$ and $12$, since the order is odd and exceeds three. To change the assigned positions, both classes would have to move between these diagonals. The product identity then makes the square of the ratio of their representatives an element of $\mu_h$. In every ambiguous case all original ratios therefore belong to $\mu_{2h}$. Joint ambiguity for orders five and seven would require ratios in $\mu_{10}\cap\mu_{14}=\mu_2$. With these ratios, even one of the two twists fixes each label because its four weights belong to distinct cosets modulo sign.

The [replay](twists.py) enumerates 2,450 untwisted multisets with entries in $\mu_{70}$ and containing one after normalization, testing all compatible labelled permutations. Order seven alone still leaves 20 ambiguous multisets, and order five alone leaves 12. None is common. This adaptive argument assumes an exact test of an algebraic relation on the returned roots. It does not impose an integral polynomial decoder.

The test addresses conjugate labels at one split place. It supplies no infinite family of simultaneous identities across places. That distinction matters for the actual proof of tensor products. In return the argument gives the measurement search a domain with genuine arithmetic characters, a sharp three-test result, a price of changing phase order, and a missing tangent direction at the boundary.
