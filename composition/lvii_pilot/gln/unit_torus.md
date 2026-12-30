# A cubic constraint from fixing the multiplicative observations

[Integral price](strong.md) · [Local Galois representations](crystal.md) · [From the cubic to a Kummer surface](segre.md) · [The exact lattice test](stable.md)

The [seven examples](strong.md#1-statement) keep the same proper-face products across all seven. What happens if those products must be the **actual numbers** in the [original population experiment with unit tags](crystal.md#3-use-exactly-the-old-interaction)? A simple spectrum and residue separation do not recover the free optimum. Multiplicative constraints on the labelled triples impose a cubic equation on an **additive** reading. Its derivative removes directions from the integral reconstruction.

Throughout take $L=4,c=3,\pi^{16}=p$, and the matrix $B$ of [the integral calculation](strong.md#3-the-lower-bounds). Use the same slope assignment as either sign of the original example. The constraints here are imposed on the eigenvalues, with no restriction that a new unit be rational.

## 1. Five multiplicative coordinates

Divide every eigenvalue by its original tag $1+p b_T$, writing the result $\widehat\lambda_T=\pi^4 t_T$. Every proper face has product one in the $t_T$, because the original exponents differ from four by an interaction with all proper sums zero. The empty face is included. Multiplicative inclusion–exclusion gives
\[
 t_{T^c}=\prod_{J\subseteq T}
          \left(\prod_{S\supseteq J} t_S\right)^{(-1)^{|J|}}=t_T^{-1}.
\]
It is important that this obtains exact reciprocals, with no root of unity ambiguity.

Write $t_{ij}=t_{\{0,i,j\}}$ on the ten edges of the complete graph on $1,\ldots,5$. The vertex products and the total product are one. Conversely these equations with complementary reciprocals give all the required faces. For example, the product over triples containing $i,j$ is $t_{ij}$ divided by the product of edges avoiding both, which also equals $t_{ij}$. Solving the vertex and total equations gives the split torus
\[
          t_i=\prod_{j=1}^5 g_j^{B_{ij}},
          \qquad g=(t_{24},t_{25},t_{34},t_{35},t_{23}).                 \tag{1}
\]
Thus precisely the same *integral* basis that represented the additive kernel parametrizes the multiplicative one.

## 2. Add up the multiplicative entries

Use $[a]=t_a-t_a^{-1}$ for an edge, extended to products by evaluating the monomial first. Let $f_i$ be the sum of $[a]$ on edges through $i$. They satisfy
\[
        \left(\sum_i f_i\right)^3
         -6\left(\sum_i f_i\right)\left(\sum_i f_i^2\right)
         +8\sum_i f_i^3=0.                                             \tag{2}
\]
Here is a combinatorial proof. On expansion, repetitions and three-edge paths cancel. For three distinct edges the coefficient is 48 minus 24 per adjacent pair plus 48 if all three share a vertex. Dividing by 24 leaves the sum on stars minus the sum on triangles plus the sum on two adjacent edges together with the edge disjoint from both.

Use $[a][b][c]=[abc]-[ab/c]-[ac/b]-[bc/a]$. Write $U=\sum_a[a]$, $P=\sum[a^2 b]$ on ordered adjacent pairs, $Q=\sum[a^2/b]$ on ordered disjoint pairs. The three sums become $-2U+P,\ U+Q,\ 3U-P+Q$. For a star the product is the inverse of the omitted edge at its vertex. For a triangle it is the disjoint edge. In the last case let $a,b$ be adjacent, $d$ the third side of their triangle and $c$ the disjoint edge. Then $ab=c/d$ and the expansion is $[c^2/d]+[d]-[a^2d]-[b^2d]$. Each ordered disjoint pair occurs once, each $d$ three times and each ordered adjacent pair once. This proves (2). [The separate exact expansion](unit_torus.py) works with integer Laurent coefficients.

Put $x_0=\sum f_i/4$ and $x_i=f_i-x_0$ for $1\le i\le5$. Equivalently
\[
 x_i=\sum_{T\ni i}t_T-\frac12\sum_T t_T,\qquad
                   \sum_i x_i=\sum_i x_i^3=0 .
\]
This is the [Segre cubic](segre.md). In particular the distinguished vertex zero was a choice of chart.

Let $A_5$ denote unsigned vertex incidence. The logarithmic Jacobian is $A_5\operatorname{diag}(t_i+t_i^{-1})B$. It has determinant zero identically in characteristic zero. Indeed differentiating a nonzero relation of minimum degree gives this dependence, since some nonzero partial derivative has smaller degree. Since $\ker A_5=\operatorname{im}B$, we have
\[
         \det[B,\widehat S B]=0,\qquad
         \widehat S_i=\pi^4(t_i+t_i^{-1}).                              \tag{3}
\]
This is stronger than losing the leading coefficient in the [free construction](strong.md#4-make-the-lower-bounds-sharp). Direct expansion has 72 complementary bases, 2,304 signed terms and 552 exponent vectors. Of these, 360 have multiplicity two, 120 have multiplicity six and 72 have multiplicity twelve. Every signed coefficient vanishes. The [calculation](../../../artifacts/campaign57_pilot/gln_unit_torus.json) includes a control off this torus.

## 3. Two ways to try to keep the spectra equal

For this section demand **distinct residues within each valuation class** as well as equality of the spectra of the two signs. The bounds in §§4–5 will not need either condition.

*If the matching is the original $w$,* let the plus high-unit corrections on the four classes be $X,Y,Z,W$. The representative corrections are $(X,Y^{-1},Z^{-1},W)$. The minus to plus ratios are $((XW)^{-1},YZ,YZ,(XW)^{-1})$ and one on the six other pairs. Equation (1) on the four-cycle forces $XW=YZ$. Thus the product of the four corrections is one. Equation (1) makes the corrections at 23 and 45 reciprocal. The representative at 23 and the complement at 45 now have the same residual unit, a contradiction.

*With a changed matching at odd primes,* put $r_*=(1+8p)/(1+7p)$, the ratio of the two old unit tags at the complement of 025 and at 025. For the plus sign take the five parameters of (1) for the **unit correction alone** to be
\[
              (a,b,-b/r_*,r_*/(ab^2),d).
\]
For the minus sign multiply the first four by $(h,h^{-1},h^{-1},h)$ with $h=b^2/r_*$. Both satisfy the face conditions. Match 24 and 35 by $w$, use complementation on 25 and 34 and fix the other entries. This matches the eigenvalues exactly, using the old tag ratios $r_*$ and $r_*^{-1}$ on 25 and 34. On complementary classes this is just one transposition, which fails the [matching-support condition](crystal_arity.md). The residual high units are $a,b^{-1},-b^{-1},(ab^2)^{-1}$, the middle ones $\pm(abd)^{\pm1},\pm(ab/d)^{\pm1},\pm d^{\pm1}$. These can all be separated within their groups over an enlarged odd residue field. At $p=101$ take $a=b=2,d=3$. The [explicit permutation and separating support](../../../artifacts/campaign57_pilot/gln_unit_torus.json) were checked directly. The example is still weakly admissible by the unchanged slopes.

**At two** the three requirements are incompatible for this particular numbering of the old tags, even after enlarging the residue field. The unique inverse residual unit in the complementary group forces the matching to respect complements. The exact complementary tag products are $99,155,203,243,275,483$ in some order on the six middle pairs, 247 on $24,35$ and 255 on $25,34$. Each middle pair must be fixed or flipped. Their corrections $c_1,\ldots,c_6$ in the order of $B_R$ obey $c_1c_2c_3c_4=c_1c_2c_5/c_6=1$ by (1). Comparing the signs modulo $\pi$, each relation gives product one on the flipped factors with the indicated signs, since an element of square one is one in residue characteristic two. No nonempty proper subset can have product one by distinctness up to inversion. Hence all middle pairs flip or none do. All flipping violates the first exact relation since each of the first four complementary old tags is a strictly larger rational than its partner. With none flipped the four transversal corrections keep the same product by the singleton face at zero. Each transversal representative must match a complement within its own two-class group by the exact complementary products. In residues the product therefore equals its own inverse and is one. As before this forces a collision on 23 and 45.

## 4. A price from the left null vector

**For all systems with the original numerical products and these valuations, every lattice satisfying (1) of [the integral calculation](strong.md) has $d\ge18$ and length at least 108.** If $d\le24$ the length is at least 113. These bounds need no equality of spectra and are not asserted sharp on the torus.

Use the normalized $A,P$ in [equations (3) and (4)](strong.md#2-a-useful-lattice-test). On each complementary pair the rows of $A$ can be made equal to $c_i B_i g$ by removing the sign and making the same content normalization on both rows. Here $g$ is a common invertible change of source basis over $E$. Use $\lambda_i,\mu_i$ in this section for the **reciprocal** eigenvalues of $\widehat F$, with product $\rho=\pi^8$. Let $\ell$ be a nonzero left null row in (3). On each pair take covector entries
\[
             \frac{\ell_i}{c_i(\lambda_i-\mu_i)}
                     (\lambda_i^{-2},-\mu_i^{-2}).
\]
Scale the resulting row to a primitive integral $z$. If a middle pair coincides, take instead its row difference, which already gives $d\ge20$ by the perturbation estimate below.

One has $z\widehat F^k A=0$ at times 0 through 4. The paired divided differences of the powers $k-2$ are
$-\widehat S_i/\rho^2,-1/\rho,0,1,\widehat S_i$. For a transversal pair the low entry of $z$ has valuation twelve higher than its high partner when nonzero. Thus later moments have valuation at least $\min(7k,4k,12+k)$. Passing from $\widehat F$ to $F$ at each positive time adds an error of valuation at least $16+\min(7k,4k,12+k)\ge20$. We have shown $zP\subset\pi^{17}\mathcal O$. At the only remaining time five use
\[
           z\widehat F^5 A=-\rho^3 z\widehat F^{-1}A
                           =-\rho z p\widehat F^{-1}A .
\]
This is the divided difference of powers 3 and $-3$. Replacing $\widehat F$ by $F$ on both sides costs valuation at least 33, including $24+16-7$ for the inverse. The right side has valuation at least 25 by $pF^{-1}A\subset P$. So $zP\subset\pi^{18}\mathcal O$. Primitivity proves $d\ge18$.

## 5. A second price from the right null vector

First $D_{19}\ge83$, where $D_j$ denotes the sum of the $j$ smallest exponents. The [last weight bound](strong.md#3-the-lower-bounds) gives 78. Take an integral source basis ending with a primitive vector killing the middle rows. Their rank over $E$ is four. Scale rows and columns as in [the proof of that bound](strong.md#5-all-the-intermediate-exponents). After scaling, dimensionless changes from $\widehat F$ to $F$ are multiples of $\pi^{16}$. We need only five extra powers in a minor, including the cost of omitted columns, so we can work with $\widehat F$.

1. The first four blocks have rank at most eighteen by (3) and the two copies of $Q$ in the [determinant computation](strong.md#4-make-the-lower-bounds-sharp). This applies under row and source basis changes. At least one later column is needed. It has strictly positive slack in the weight bound and pays one extra power.
2. There is a relation on the first three blocks with coefficients $(\rho x,-y,x)$ before scaling. Indeed $A y=(\widehat F+\rho\widehat F^{-1})A x$ for some nonzero $x$ by (3). Column weights are twelve on time zero, $8,8,8,8,5$ on time one and $4,4,4,4,1$ on time two. Divide the relation coefficients by their column factors and rescale to be primitive. Its coefficient on the sole weight-one column has valuation at least three. Before primitive rescaling the minimum on time zero is $\nu(x)-4$, while this coefficient has valuation at least $\nu(x)-1$, writing $\nu(x)$ for the minimum entry valuation.
3. Omitting a column of weight at least four pays four extra. Omitting just the weight-one column among the positive weights pays one and leaves a relation modulo $\pi^3$ with a unit coefficient. That costs at least three more. Taking all positive columns gives a zero minor. The relation still holds after removing the factor from the late column because it uses only the first three times.

This proves $D_{19}\ge78+1+4$. Hence at $d\ge25$ the length is at least 108.

Suppose now $d\le24$. Choose integral $x,y$ in the same relation, at least one primitive, and put $a=\nu(x)$. Then
\[
        \rho F^{-1}A x=A y-F A x+O(\pi^{17+a}).
\]
Multiply by $\pi^\delta$ with $\delta=\max(0,d-17-a)$. The right side belongs to $P$. Thus $A(\pi^\delta\rho x)\in FP$ and the quotient isomorphism in (4) of [the lattice test](strong.md#2-a-useful-lattice-test) gives $8+\delta+a\ge16$. Since $d\le24$ we must have $a\ge8$, so $y$ is primitive.

Use $y$ as one of the source basis vectors. Its column at time zero has valuation at least nine on transversal rows and twelve on the middle rows. For $k\ge1$ its column belongs to $\pi P$, since
\[
             F^k A y=F^{k+1}Ax+\rho F^{k-1}Ax+O(\pi^{25+k})
\]
and $\pi^{25}\mathcal O^{20}\subset\pi P$. By reduction modulo $\pi P$, the one special time-zero column and four ordinary columns per time suffice. Give high and middle rows weight 13, low rows four. Ordinary columns of times $0,1,2,3$ have offsets $13,9,5,1$ respectively, with zero at all later times. The special column needs offset at most four. The length bound is $16\cdot13+4\cdot4-4(13+9+5+1)-4=108$. On nineteen rows the same estimate loses at most thirteen. Hence $D_{19}\ge95$ and $d\ge18$ gives length at least 113.

A [different restriction](balanced.md#why-the-old-tags-matter), namely keeping every individual old tag, forces still larger costs. The two restrictions test how much a measurement remembers about its possible lifts.
