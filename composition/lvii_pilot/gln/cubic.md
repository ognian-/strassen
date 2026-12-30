# How many axes recover an integer polynomial?

[Monomial geometry](monomials.md) · [Square-free probes](box.md) · [A complementary metric](fisher.md) · [Program](monomials.py) · [Smith factors and exclusions](../../../artifacts/campaign57_pilot/gln_monomials.json)

Recover all the coefficients of a form of degree $d$ in $k$ variables. In the [normalized box](box.md#1-square-free-coordinates-and-a-metric-chart) choose $m$ active axes and use
\[
  x_j\mapsto \sum_{i=1}^m A_{ij} h_i,\qquad A\in\mathbb Z^{m\times k}.
\]
Test against each complementary product. The price $\lambda(k,d,m)$ is the least positive multiplier allowing an integral **linear** recovery of every coefficient, optimizing over $A$. Take $\infty$ when impossible. The source of integrality is this chosen lattice. We assign no canonical lattice to the real completed intersection space. The box may have additional inactive axes, which are always included in the complementary test.

| Form | Active axes | Best multiplier | Product of local minima |
|---|---:|---:|---:|
| Ternary cubic | 5 | 36 | 36 |
| Ternary cubic | 6 | 6 | 6 |
| Ternary quartic | 6 | 288 | 144 |
| Ternary quartic | 7 | 24 | 24 |
| Binary quintic | 6 | 2,160 | 720 |

The quartic lower bound uses a small exhaustive exclusion after normalization. The other rows have direct proofs. With at least $k+d$ axes there is **always** a common optimal encoder at all primes. The two failures occur at the first possible rational size.

## 1. Deleting rows

Write $\ell_i(z)=\sum_j A_{ij}z_j$. On a $d$-set $S$ of axes the column for $x^\alpha$ is
\[
  \alpha!\,[z^\alpha]\prod_{i\in S}\ell_i(z),\qquad \alpha!=\prod_j\alpha_j!.
\]
Indeed each occurrence needs a distinct axis, with $\alpha!$ orderings for each assignment of variables to axes. For fixed $A$ the multiplier is the last Smith factor at full column rank. This is equivalent to asking when the row lattice contains a multiple of the entire coefficient lattice.

Rational recovery holds exactly when every deletion of $d-1$ rows leaves a spanning family, assuming $m\ge d$. Expand one factor of a monomial at a time, using on each branch only rows unused on that branch. Conversely a common annihilator of the survivors kills every stripped product by evaluation. Thus $m\ge k+d-1$, with equality attainable by a rational Vandermonde matrix. For $m<d$ all tests vanish.

A primitive vector $v$ gives the primitive input $(v\cdot x)^d$ and outputs $d!\prod_{i\in S}\ell_i(v)$. Hence $d!$ always divides the price. A bad deletion over a residue field forces another factor $p$ by lifting such an annihilator with one unit coordinate. Conversely passing the deletion test over every residue field gives integral spanning of every surviving family, by Smith reduction. Expand as before and use $\alpha!\mid d!$. The same test applies over a single local ring. In particular **exactly $d!$** is equivalent to the deletion test at every prime.

At the square boundary $m=k+d-1$ and full rational rank, write $v_J$ for a primitive annihilator of the $k-1$ rows indexed by $J$. Then
\[
             \lambda(A)=d!\operatorname{lcm}_J
               \prod_{i\notin J}|\ell_i(v_J)|.                 \tag{1}
\]
Only the complementary product survives evaluation at $v_J$. This proves necessity, and gives each inverse column of the stripped matrix by evaluating the monomials at $v_J$ and dividing by the surviving signed product. The factorials are restored as above.

## 2. First examples

For $k=d=3$ each of $p=2,3$ forces a dependent triple among five rows. In full rank a two-row basis of the relations has five columns, so two are dependent by the projective point count. A nonzero relation then vanishes at those columns. Smaller rank is immediate. Thus $6\cdot2\cdot3$ divides the price. In (1) the three basis rows with $111,123$ attain it, as the ten products are $3,2,1,6,1,2,6,1,2,2$.

With six axes use the basis and $110,101,011$. Four distinct nonzero binary triples span over the binary field. Every independent binary triple of zero-one vectors has determinant $\pm1$ over the integers. In fact bordering the matrix by ones and replacing the original entries $a$ by $1-2a$ gives a signed matrix of order four with determinant magnitude eight times the original. The determinant bound by row norms gives at most two for the original. Hence the six-axis frame meets the deletion test integrally. [The historical example](../../pascal.md#L70) has the rows $(1,2,3),(2,1,4),(3,5,1)$. The coefficient sum is 378. The readings on $123,125,134,145$ are $88,138,152,238$. The difference $238-138-152+88=36$ equals six times the pure first coefficient. Adding $111$ as a seventh row also gives distance four and hence the quartic optimum $24$.

## 3. Absolute optimum as the number of axes varies

Let $M(k,d)$ be the minimum length attaining $d!$. Set
\[
             G(k,d)=\sum_{j=0}^{k-1}\lceil d/2^j\rceil .
\]
Then $M\ge G$. Modulo two the column image has dimension $k$ and minimum weight at least $d$. Delete the support of a minimum word of weight $w$. Dimension drops by exactly one, since another supported word would have smaller weight. Comparing each word with its translate by the minimum word gives outside weight at least $\lceil w/2\rceil$ for every nonzero surviving word. Iterate.

For **$k\le4$ we attain $G$ at every degree**. One block of all $2^k-1$ nonzero binary rows, lifted as zeros and ones, gives minimum weight at least $2^{k-1}$ against every nonzero vector in every field. Pair cube vertices along a nonzero coordinate. Concatenation adds guarantees. It remains to construct the remainder $0\le t<2^{k-1}$ after full blocks, using $G(k,t)$ rows.

* Zero requires nothing, one the basis, two the basis together with its sum. These last two apply in every dimension.
* For $k=3,t=3$ take the six rows above.
* For $k=4,t=4$ take the eight rows $(1,b)$ for binary triples $b$. Pair along a nonzero coordinate of the last three, or use the constant first coordinate. Delete one row for $t=3$. For $t=7$ delete one from the full block. For $t=6$ remove $e_1,e_2,e_1+e_2$ from the full block. In characteristic two this loses at most two. The same holds for one nonzero entry or two opposite entries. For exactly two nonzero entries which are not opposite the original weight in odd characteristic is twelve. For three or more, freeze all but three nonzero coefficients. At most three of their eight subsums can hit a given target. Equality at four would force the subsums of the first two to have at most two values, impossible in odd characteristic. Thus the original weight is at least ten, sufficient after three deletions. Delete one more for $t=5$.

For arbitrary $k$ let $s$ be least with $k+s\le2^s-1$. Then $M(k,3)=k+s$ and $M(k,4)=k+s+1$. A binary parity check of rank $s$ needs distinct nonzero columns for distance three. Conversely choose these columns including the basis and write the check as $[B\ I_s]$. Its integral kernel has parametrization $[I_k;-B]$. Each pair of check columns has a unit minor, giving distance three in every residue field. For distance four append a zero check column and an all-ones check row. Any three columns are independent over the binary field and admit a unit minor by the three-row determinant argument. The new constraint determines the added coordinate integrally. Deleting one coordinate in any distance-four solution retains dimension and distance at least three, proving optimality.

## 4. One spare axis suffices to realize all local minima

For each prime $p$ let $b_p$ be the least extra valuation beyond $d!$ over local encoders. It is zero for $p>m$ by distinct Vandermonde rows. If $m\ge k+d$ then
\[
                     \lambda(k,d,m)=d!\prod_p p^{b_p}.            \tag{2}
\]
Indeed local success with exponent $a=\nu_p(d!)+b_p$ persists under perturbation by $p^{a+1}$. Applying the previous decoder gives $p^a$ times a matrix congruent to the identity modulo $p$.

Prescribe a successful residue class at every prime up to $2^m$. Set $R=m-d+1$ and $h=R-k>0$. Construct rows successively respecting these classes. Maintain rational independence for every set of at most $k$ rows and, at larger primes, rank at least $|S|-h$ for $|S|\le R$. When extending a previous set $T$ of size below $R$, only primes of equality for $T$ can cause a failure. Their number is finite since $\min(|T|,k)>|T|-h$. At each such prime the forbidden spans are proper and fewer than $p$ in number, so their union misses a residue vector. Impose these congruences as well. A full integral coset is never contained in finitely many proper rational subspaces, so all rational independence conditions remain attainable. At size $R$ this gives spanning for all remaining primes. Smith form now gives (2).

## 5. Sharp failure for the ternary quartic

At six axes a factor two beyond $24$ is compulsory by §3. A factor three is also compulsory. In the projective plane over three elements five points cannot have no three collinear. All four lines through any of the five would meet exactly two of them. Counting on the lines through an outside point gives an even total, impossible. Zero and proportional rows only make dependence easier.

At two, the three basis vectors and cyclic permutations of $(2,1,-1)$ have the required extra valuation one by (1). At three take the cyclic permutations of $(3,1,1)$ instead. For larger primes use six points of $(1,t,t^2)$ including the point at infinity if needed. The product of local minima is $144$. The basis together with the cyclic permutations of $(2,1,1)$ gives $288$ by (1). The only smaller possible value is $144$.

Assume all pair products in (1) divide six. Display vectors now as columns. At $p=2,3$ a two-dimensional subspace contains at most three columns with multiplicities. Four would force the primitive annihilator of a pair to kill both others modulo $p$. Take an independent pair when the four have rank two. At rank at most one any pair works, including the case of two zero reductions by choosing the pair to include a nonzero column if possible. This would give $p^2$ in its product. A zero column is therefore impossible, since the other five include a dependent triple in either field. Modulo two the six points are distinct, since a repeated point leaves four others on just three lines. Modulo three at most one parallel pair is possible. At $p\ge5$ every triple spans by §1.

Every triple thus contains a pair with primitive integral cross product. Its determinant divides six in absolute value by (1). For such a pair at least two of the other four evaluations are integer units. Use one of the resulting unimodular bases, writing the remaining three columns as $Q$. Every row of $Q$ has nonzero entries whose product divides six, using (1) on the other two basis vectors. Row and column signs make the first row and first column positive.

This leaves only $16\cdot64^2=65,536$ matrices. [The complete exclusion](monomials.py) enumerates positive triples with product dividing six in the first row, and adds all sign choices on the last two entries in each of the other rows. Distinct nonzero binary columns including the basis leave 24,576. The nonzero triple determinants dividing six leave 36. **None** pass all fifteen primitive pair products. This proves the claimed lower bound with a finite calculation.

## 6. A second failure on two variables

For $k=2,d=5,m=6$ the three binary and four ternary projective directions force extra factors two and three by the deletion test. These are locally sufficient. For two, take the three directions with their two distinct lifts modulo four. For three, take two lifts in each of two directions and one in each other direction, distinct modulo nine within a direction. The only possible excesses in (1) are from pairs sharing a first-level direction. For $p\ge5$ use six distinct directions. Globally $e_1,(0,1),(1,1),(2,1),(3,1),(3,2)$ have products $2,18,2,2,18,18$ and hence multiplier $18\cdot5!$.

The only cheaper candidates have every product dividing twelve. Make rows primitive by removing content. Then the product for one row is the product of its five absolute determinants. Each binary direction holds at most two rows. With three, two would coincide projectively modulo four, so one product would be divisible by eight. Normalize one row to $e_1$ by a unimodular change. Among the five other rows, exactly one has even second coordinate and at most one has second coordinate divisible by three. Make them positive. Thus three or four ordinary slopes $(j,1)$ occur.

* With four such slopes, write the remaining row as $(a,y)$ with $y$ even. The four determinants $|a-yj|$ are odd divisors of twelve, hence at most three. This forces $y=2$ and four consecutive slopes, with absolute determinant three at both extremes. The resulting factor nine is impossible.
* With three, the other odd second coordinate is three. For that row $(b,3)$ each $|b-3j|$ divides four since the determinant with $e_1$ already uses three. Hence the ordinary slopes span two. Translate them to $0,1,2$ by an integral shear. Then $2\le b\le4$ and primitivity forces $b$ even. This makes three rows in the same binary direction.

Thus the global cost is three times the local product. Both counterexamples warn against choosing separate encoders prime by prime when every available axis is needed for rational recovery.
