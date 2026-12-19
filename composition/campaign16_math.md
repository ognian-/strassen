# Campaign XVI · When a subset fixes the price of a direction record

19 December 2026 · [Campaign and reproduction](campaign16.md) · [XV](campaign15_math.md) · [Tests](../test_composition16.py)

The whole-group bound in XV is sharp through six copies. **At seven copies it can underestimate the wire dimension.** The missing constraint is visible on the directions participating in linear dependencies. This gives exact costs for every partition through twelve copies and the exponential rate for arbitrary powers. The last sections study the digit functionals, RDIC, five-mode observations and restricted set unions.

## G. Direction records

[Finite calculation](sixteen/wires.py) · [Tables](../artifacts/campaign16/wires.json) · [Rate calculation](sixteen/rates.py) · [Rate tables](../artifacts/campaign16/rates.json)

### A seven-copy obstruction

Use [XV's separate-site problem](campaign15_math.md#g-unequal-direction-records) on Theory 150. The same partition of the 36 directions is used in each copy. The point site has the group label. The direction site retains each direction word, even with arbitrary attached external records. There is one shared identity wire between those two sites and a single factor $7^b$ on the target. Maps are linear over $\mathbb Z_{(7)}$.

Take the directions $(a,d)$ with $1\le a\le4$ and $1\le d\le6$. Call this set $C$. Add the single direction $(5,1)$ to form $G$. Put the remaining eleven directions in the other group. The degree-six evaluation ranks of $C,G$ modulo seven are 21 and 22. In particular removing the extra point drops the rank. Such a point is called a **coloop**.

At $n=b=7$ the number of usable zero-level directions is the sum of coefficients through degree seven of the indicated power.

| Set | Polynomial before taking powers | Words | Usable | Required states |
|---|---|---:|---:|---:|
| $G$ | $1+21z+3z^2$ | 6,103,515,625 | 3,092,684,470 | 2 |
| $C$ | $1+20z+3z^2$ | 4,586,471,424 | 2,274,148,716 | **3** |

Turn off all records containing a coloop. The remaining words have to be decoded entirely from the second row of the table. Two states fall short by 38,173,992 slots. The upper bound below gives a three-state decoder via independent colours.

### Finite theorem

Fix a largest group $G$, of size $m$ and degree-six rank $R$. By [the reduction in XV](campaign15_math.md#reduction-to-a-single-group) it suffices to treat $G^n$. Use the evaluation matrix on the monomials $a^i d^j$ with $0\le i,j\le5$ and $i+j\le6$. The **cyclic part** $C$ of the column matroid is the union of its minimal dependent sets. Its complement $L$ is the set of coloops. Write
$$
 c=|C|,\quad \ell=|L|,\quad r=R-\ell,\quad D=c-r=m-R.
$$
For a nonempty group of size $k$ and rank $t$ set
$$
 g_{k,t}(z)=1+(t-1)z+(k-t)z^2,\qquad
 s_{k,t}(n,b)=\left\lceil\frac{k^n}{\sum_{j=0}^b [z^j]g_{k,t}(z)^n}\right\rceil .
$$

**For every partition and every allowance at $1\le n\le12$ the exact cost is**
$$
 s(n,b)=\max\{s_{m,R}(n,b),s_{c,r}(n,b)\},
$$
omitting the second term for an empty cyclic part. For arbitrary $n$ the right side is a lower bound. If $C$ is empty or $C=G$ the formula holds for all $n$. For a proper nonempty cyclic part we give a finite recursion producing lower and upper bounds at any length. We do not infer equality at untested lengths from the finite results.

**Why only two kinds of letters occur.** If a subset of size $k<m$ and rank $t$ is denser than $G$, so $kR>mt$, then $k-t=m-R$. To verify this implication, enumerate the [degree-six profiles from XIV](campaign14_math.md#all-bipartitions-and-five-balanced-profiles) of the grid. For each of the 924 lower sets in the six-by-six square, its size counts boxes and its rank counts boxes of degree at most six. For each pair of nonempty profiles check the implication under $R-t\le m-k$, which holds by deletion. This includes pairs that need not occur as nested subsets. The same implication applied inside $C$ proves $C$ uniformly dense. Indeed, deleting even one point of $C$ reduces its nullity because it belongs to a dependence supported there. If $C$ is empty the group is independent. Otherwise $R=r+\ell$ because the remaining points are coloops. The check gives 84 possible parameter triples $(c,r,\ell)$ with $c\ell D>0$, allowing extra cases for safety.

### From arbitrary subsets to layers

Let $E_b$ be the evaluation rows of total cost at most $b$ over $\mathbb F_7$. The one-coordinate row filtration is the constant space at zero, the degree-six space at one, and all functions at two. For column set $S$ write $R_b(S)$ for its restricted rank. By [independent colouring](campaign14_math.md#when-the-original-direction-must-survive) it suffices that $|S|\le sR_b(S)$ for every $S\subseteq G^n$. This supplies selectors at the direction site and an identity level map. For necessity we use the zero-slice generator counts on the particular Cartesian powers $G^n,C^n$. We need no identification of these two rank tests on general restrictions.

Fix $s$ and maximize $|S|-sR_b(S)$, breaking ties by largest cardinality. The maximizer is unique. Submodularity of rank makes unions and intersections of maximizers maximizers. It follows that the chosen set is invariant under permutation of copies and under arbitrary permutations of $L$ in each coordinate. The degree-six row space is the direct sum of its restriction on $C$ and all functions on $L$.

**The fibres above letters of $C$ also coincide.** Fix one coordinate, holding the columns above $L$ fixed. For each $x\in C$ let $S_x$ be the set of suffixes above it. Let $H_j(A)$ denote the span of the cost-through-$j$ suffix columns indexed by $A$, with negative cutoffs giving zero. Choose the following one-coordinate rows.

* Use the global constant at zero.
* At one add $r-1$ complementary degree-six functions on $C$, zero on $L$, and the $\ell$ indicators of $L$.
* At two complete to all functions with $D$ further rows supported on $C$.

Tensor each row of cost $i$ with suffix rows through $b-i$. In these coordinates the span of the fixed columns can meet the ambient space for the $C$ columns only in the global constant block. Denote that intersection by $U$ in the suffix coordinates. Quotient out the fixed columns. The constant block for the remaining columns is now taken modulo $U$.

Choose a degree-six column basis $B$ of $C$ with uniform inclusion probabilities $r/c$, possible by [uniform density](campaign15_math.md#higher-allowances). Choose a uniform pivot $p\in B$. Adapt the row basis to this flag. At cost one use the duals on $B$ for $B\setminus\{p\}$, extended by zero on $L$. At cost two use the point indicators outside $B$ in $C$. These changes can be made after quotienting since subtracting the constant on $C$ amounts to using the global constant minus the $L$ indicators. Equivalently, on the full tensor coordinates the change leaves vectors of $U$ unchanged because they have zero restriction to suffix cost $b-1$, as follows from the vanishing $L$ indicator blocks.

Read the blocks in order of increasing cost. The pivot columns have only a constant block. Each new basis letter provides a distinct block beyond the pivot, and each remaining letter has its own cost-two block. Thus the incremental rank is at least
$$
 \dim((H_b(S_p)+U)/U)
 +\sum_{x\in B\setminus\{p\}} R_{b-1}(S_x)
 +\sum_{x\in C\setminus B} R_{b-2}(S_x).
$$
For equal fibres this is exact. Each block is contained in the indicated suffix space. By averaging, the rank of the original set is at least the mean rank obtained by replacing **all** the $C$ fibres with a uniformly chosen single fibre. The mean cardinality is unchanged. Therefore every such replacement is again a maximizer, and each is contained in the largest maximizer. This forces equality of the original fibres.

Apply this argument in each coordinate. A largest maximizer is specified by the set $T\subseteq\{0,\ldots,n\}$ of allowed numbers of coloop positions. This reduces the sufficient test from arbitrary subsets of $m^n$ columns to just $2^{n+1}$ layer selections.

### A recursion with two pivot choices

Let $A$ be the layers of $T$ through $n-1$ and $B=\{j-1:j\in T,\ j>0\}$. Write $a_i,b_i$ for the lower ranks computed for those suffix sets at cutoff $i$, taking zero below zero and the full set size at or above $2(n-1)$. At length zero use the number of selected empty words. Then a lower bound at cutoff $j$ is
$$
 (r-1)a_{j-1}+D a_{j-2}+(\ell-1)b_{j-1}
 +\max\{a_j+b_{j-1},b_j+a_{j-1}\}.
$$
With a first pivot in $C$ the degree-six basis has $r-1$ further letters there and all $\ell$ coloops. With a first pivot in $L$ it has all $r$ basis letters from $C$ and $\ell-1$ further coloops. Triangular evaluation as above gives the two bounds.

For each layer set divide its size by this lower rank and round up. The maximum is a **sufficient** wire size. As a check on the recursion, for a prefix $T=\{0,\ldots,h\}$ the ranks match the cumulative coefficients of
$$
 \sum_{j=0}^h\binom nj (\ell z)^j g_{c,r}(z)^{n-j}.
$$
This follows also by taking a pivot in $C$, the indicators of $L$, and the complementary rows supported on $C$. Any row tensor with more than $h$ coloop indicators vanishes on the selected set. The remaining adapted rows have independent evaluations by triangularity.

These prefix counts also give the usable Smith counts. Over $\mathbb Z_{(7)}$ the zero-level row module contains 49 times the entire coordinate space. It is generated by the constant, seven times lifts of the degree-six rows, and this full multiple of 49. Thus the lifts at degree six can be changed by arbitrary multiples of seven. Choose the supported rows and indicators just described, lifting their zeros literally. The unweighted adapted rows form an invertible matrix modulo seven. After tensoring and restricting to a prefix, the surviving rows still form a square matrix invertible modulo seven, by the same triangularity. Restoring their powers of seven gives the claimed valuations. Hence each prefix ratio rounded up is a necessary bound, even with arbitrary local maps.

For each of 84 triples, each length through twelve and all $0\le b\le2n$, the sufficient bound equals the larger of the two necessary endpoint bounds. This gives **14,112 exact comparisons**. At larger allowances the cost stays one. The whole-group bound alone is smaller in 38 parameter entries. Some parameter triples may be redundant. The 25-point construction explicitly realizes a discrepancy. The test suite also checks the recurrence against direct modular ranks on a small alphabet with one dependent triple and one coloop.

### Two exact regimes without a length cutoff

For a proper nonempty cyclic part we can go further at finite length. In the following proofs, use the probability polynomials $A_\theta,B_\theta$ defined in the rate argument below.

* If $bD\le(n-b)(r-1)$, **the whole-group bound is exact**.
* If $b\ge n$, **the cyclic-part bound is exact**. This includes the central allowance for every number of copies.

For the first assertion the case $b=0$ is immediate. Otherwise $0<b<n$. We may choose a new adapted basis for each possible prefix of letters, independently of previous random choices, with its distribution specified by those letters. Retain the words whose total first-entry cost is at most $b$. They are still independent. Order all words lexicographically by the adapted local orders in the prefix tree. A retained word has a tensor of dual rows of its entry costs. Its value is one on that word and zero on any earlier word by the first differing letter. This proves triangularity even when the subsequent bases differ.

For a fixed prefix let $Q$ be the product of the probability polynomials already assigned on its path, times one copy of $g_{m,R}/m$ for each position **after** the next letter. There are $n-1$ factors in all. Write $q_i=[z^i]Q$. Choose
$$
 \theta=\frac{c+\ell D q_{b-1}/q_b}{m}.
$$
We maintain the inequality that the linear coefficient of each factor is at least $r-1$ times its constant coefficient. This holds initially for $g_{m,R}/m$. From any choice contributing at degree $b-1$ at least $n-b$ factors have degree zero. Raising any such factor from zero to one multiplies its weight by at least $r-1$. A term of degree $b$ is reached at most $b$ times. Thus $bq_b\ge(n-b)(r-1)q_{b-1}$. When $q_b>0$ the proposed choice lies in $[c/m,1]$. For $A_\theta$ the coefficient inequality is $r-\theta\ge (r-1)\theta$. For $B_\theta$ it follows from $(1-\theta)/\ell\le1/m$. If $q_b=0$ the counting inequality gives $q_{b-1}=0$ as well, so take $\theta=c/m$.

The difference $A_\theta-B_\theta$ equals $(1-z)[\theta/c-(1-\theta)/\ell-Dz/c]$. By construction the cumulative coefficients of $QA_\theta$ and $QB_\theta$ through $b$ coincide. Their size-weighted average uses the unchanged whole-group factor. Iteration makes every word equally likely to be retained. This yields the whole-group bound by colouring.

For the second assertion take $\theta=1$ everywhere. A coloop has deterministic cost one. A word with $k$ cyclic letters at allowance $b=n+h$ is admitted with probability
$$
 P_k=\Pr(X_1+\cdots+X_k\le k+h),\qquad
 \mathbb E[z^{X_i}]=g_{c,r}(z)/c
$$
for independent costs. Put $a_j=[z^j]g_{c,r}^k$. Then
$$
 c^{k+1}(P_{k+1}-P_k)=a_{k+h+1}-D a_{k+h}\le0 .
$$
Indeed, the coefficients $a_jD^{-j/2}$ are symmetric unimodal about $k$. They are a convolution power of $(1,(r-1)/\sqrt D,1)$ with middle entry at least one, as the grid profiles verify. Symmetric unimodality is preserved by convolution, by decomposing each sequence into nonnegative sums of centred interval indicators. Hence $a_{k+h+1}\le\sqrt D\,a_{k+h}\le D a_{k+h}$. All words have admission probability at least $P_n$. This proves the matching upper bound by colouring.

### The exact rate at every allowance slope

The following argument avoids the finite cutoff. Define
$$
 I_{k,t}(\beta)=\sup_{0<z\le1}
 \left(\beta\log_2 z-\log_2\frac{g_{k,t}(z)}{k}\right).
$$
For $\beta\ge0$ the record-preserving rate in bits per copy is
$$
 \boxed{\displaystyle
 \lim_{n\to\infty}\frac{\log_2 s(n,\lfloor n\beta\rfloor)}n
 =\max\{I_{m,R}(\beta),I_{c,r}(\beta)\}.}
$$
Use only the first term for empty $C$. The two Cartesian restrictions prove the lower bound by evaluating their generating polynomials at any $0<z\le1$. The independent or uniformly dense cases follow from XV. At $\beta=0$ the exact cost is $m^n$. Assume $c,\ell,D,\beta>0$.

Choose a uniform-marginal degree-six basis of $C$ and adjoin all coloops. With probability $\theta$ take a uniform pivot in the sampled basis of $C$, otherwise take one uniformly in $L$. Extend to the full alphabet at cost two. The first cost at which a given letter enters has probability polynomial
$$
 A_\theta(z)=\frac{\theta+(r-\theta)z+Dz^2}{c}
 \quad\text{on } C,\qquad
 B_\theta(z)=\frac{1-\theta+(\ell-1+\theta)z}{\ell}
 \quad\text{on }L .
$$
Tensor independent choices and retain all words of total cost at most $b$. They are independent columns by the [triangular tensor argument](campaign14_math.md#when-the-original-direction-must-survive). If every column is included with probability at least $p$, every restriction has rank at least $p$ times its size. Independent colouring then uses at most $\lceil1/p\rceil$ labels.

At each $z$ take
$$
 \theta(z)=\min\left(1,\frac{c+\ell Dz}{m}\right).
$$
When $Dz\le1$ both polynomials equal $g_{m,R}(z)/m$. Otherwise the smaller is $A_1(z)=g_{c,r}(z)/c$, since $g_{c,r}(z)-cz=(1-z)(1-Dz)$. Thus the smaller value always equals the smaller of the two normalized endpoint polynomials.

To make this pointwise observation operational, fix a word with fraction $u$ of its letters in $C$. Use natural logarithms temporarily and put
$$
 H(\theta,x)=\beta x-u\log A_\theta(e^x)-(1-u)\log B_\theta(e^x),\qquad x\le0.
$$
This is convex in $\theta$ because the polynomials are affine in it. It is concave in $x$ because the second derivatives of the log polynomials are variances under exponential tilting. Restrict $\theta$ to $[\epsilon/2,1-\epsilon/2]$ with $0<\epsilon<1$. Moving the pointwise choice above a fraction $\epsilon$ toward $1/2$ keeps each polynomial at least $1-\epsilon$ times its old value by affinity and nonnegativity. Therefore
$$
 \sup_{x\le0}\min_\theta H(\theta,x)
 \le (\log 2)\max(I_{m,R},I_{c,r})-\log(1-\epsilon).
$$

For clarity, one $\theta$ works for every $x$ at this fixed word fraction. Both constant coefficients are bounded below uniformly, so the maximum of the lower envelope occurs at finite $x_*$. At an interior maximum the derivatives in $x$ of the minimizing choices straddle zero. Otherwise a small step in the common increasing direction would increase the minimum, by compactness and continuity. The minimizing choices form an interval by convexity, so some minimizer has zero derivative. At $x_*=0$ choose a minimizer with nonnegative derivative. Concavity makes this same $x_*$ maximize the chosen branch.

For that choice, the probability of admission is at least $\exp(-n\sup_x H(\theta,x)-O(\log(n+1)))$. Here are details accounting for the integer cutoff. Tilt both cost distributions by $e^{x_*}$ and normalize. The combined expected total is $n\beta$ at an interior optimum and at most that at zero. In each of the two letter groups round the expected counts at positive costs down to integers and put the remainder at cost zero. Total cost is now at most $\lfloor n\beta\rfloor$. Each count differs from its tilted expectation by at most two. The multinomial probability of these counts under the tilted law is bounded below by an inverse polynomial in $n+1$, by the factorial bounds in Stirling's formula. This is uniform in $u$ because for fixed $\epsilon,\beta$ the maximizing $x_*$ lies in a common compact interval and every supported probability is bounded away from zero. Undoing the tilt gives the stated estimate, with bounded rounding loss. This also applies when one group is empty.

Finally mix the $n+1$ distributions for the possible word fractions with equal weights. Every word inherits the bound for its own fraction divided by $n+1$. This costs a vanishing rate. Apply the colouring bound and let $\epsilon$ decrease to zero.

In the 25-direction example at $\beta=1$ the two exponential prices are
$$
 \log_2\frac{25}{21+2\sqrt3}=0.031261790624\ldots,\qquad
 \log_2\frac{24}{20+2\sqrt3}=0.032579181785\ldots .
$$
The second governs. The [numerical tables](../artifacts/campaign16/rates.json) store the full, cyclic and final rates on a grid of 25 slopes. The proof applies between grid points as well.

## F. Adding any one observation base

[Interval sweep](sixteen/digits.py) · [Inclusive intervals](../artifacts/campaign16/digits.json)

Keep the two [marked loop lists from XV](campaign15_math.md#f-new-observation-bases), with the original bases $2,4,8,10,12,16$. For each additional integer base $b\ge2$ find the first flag containing the old functional. A result of four means the old functional first appears at modulus sixteen, so it remains detectable. Its original identity still holds after enlarging the row set.

For a signed step of absolute length $h$ the level-$j$ observation contributes $\pm\lfloor h/b^j\rfloor$. The largest step is $M=13{,}631{,}488$. Test each base through $\lfloor\sqrt M\rfloor$ directly. Above that only the first level can contribute. Every change of its quotient occurs at a boundary $\lfloor h/i\rfloor+1$ with $1\le i\le\lfloor\sqrt h\rfloor$ in this range. Merge the cuts from all steps. Test both endpoints of each interval and cache repeated observation arrays. Above $M$ all added rows are zero.

| First modulus | Bases from 2 through $M$ |
|---|---:|
| 2 | 158,840 |
| 4 | 3,552,153 |
| 8 | 98,678 |
| 16 | 9,821,816 |

Both lists give exactly the same 4,042 maximal runs. For example base 25 preserves the functional while bases 24 and 26 absorb it earlier. The last interval $12{,}582{,}913\le b\le13{,}631{,}488$ gives modulus four. Every larger base preserves the original arrival. This resolves single-base additions for these two lists. A simultaneous addition of several bases can create extra combinations.

## G. The missing RDIC functionals

[Calculator](sixteen/rdic.py) · [Identities, covers and affine solutions](../artifacts/campaign16/rdic.json)

Focus on centre 3,070,663, the only centre with [residual misses in XV](campaign15_math.md#g-transporting-rdic-certificates-by-row-combinations). There are 334 marked queries per added base and level. Write $S,J,F$ for the separate constraint space, joint constraint space and old library span in the 34 binary loop coordinates. A positive gap means $S\subsetneq J$. The library detects it by arbitrary row combinations exactly when
$$
 \dim(J+F)-\dim(S+F)<\dim J-\dim S,
$$
by subtracting intersection dimensions. All 72 misses per level at base 53 have a one-dimensional gap that remains one after adjoining $F$. At each level 50 have dimensions $(26,27)$ for $(S,J)$ and 22 have $(28,29)$. In each case adjoining $F$ raises both dimensions by two. This explains why additional combinations of old functionals failed.

### Two identities, or one new generator

Learn short identities on these failures by marked row deletion in both orders. Eight sufficient identities are found. Check the original integer rows up to equality of observations, preserving the dual coefficients. The same two identities, numbered 5 and 6 from zero in the archive, cover 58 and 14 cases respectively at each level. Their functional masks are 647369 and 54793322. Both identities arrive at modulus four and scale to modulus eight. Thus **all 144 archived misses are covered** by two direct identities.

To prove minimality in the fixed-functional model, pick $f_i\in J_i\setminus S_i$. The admissible fixed functionals for query $i$ form the affine space $f_i+S_i$ because the gap is one. Intersect these spaces by solving the orthogonal equations over $\mathbb F_2$. The intersection is empty at each level. Even a single arbitrary fixed functional with freely reconstructed row coefficients would fail.

With old library combinations permitted, a new generator $z$ works precisely when $z\in f_i+S_i+F$ for each miss. In this case $z$ plus a query-dependent old library vector supplies a valid joint functional. At base 53 these affine spaces meet in dimension 28 at each level. The same mask 75497472 works at both levels. The old library alone fails, so one new generator is optimal in this model.

### Transfer to bases 56 through 67

Run the same masks and deletions at those twelve previously unused bases, keeping the centre fixed. Each level gives 4,008 queries with 953 positive gaps. The old span captures 880, leaving 73, all at base 58. None of the eight individual base-53 identities supplies the missing functional there, even allowing general row reconstruction. The new affine system for base 58 has a 28-dimensional solution space containing 276824064. Its intersection with the base-53 system is empty. Therefore **two additional generators are necessary and sufficient jointly** when reusing the old span. This conclusion is about dimension and coverage. Computing the affine systems uses joint elimination. Only the two direct identities above were checked as stand-alone row tests.

## H. A projective search for rational Fox H collisions

[Exact arithmetic](sixteen/fox.py) · [Integer sieve](sixteen/fox.cpp) · [Root and minor certificates](../artifacts/campaign16/fox.json)

**Two observation orders determine all five-mode product weights for nonnegative integer profiles with entries at most 32.** The proof below also excludes a family of rational candidates with no bound on one kernel parameter. The [strictly positive real collision in XV](campaign15_math.md#h-a-positive-real-collision-on-five-modes) still applies over the reals. Existence for unrestricted rational profiles remains open. A rational example could be cleared to an integer one by scaling all four factors equally.

Let the difference of the quadratic products be $a k_1+b k_2+c k_3+d k_4$ in the [kernel basis of XIV](campaign14_math.md#h-five-positive-modes), recomputed from the observation rows. A nontrivial collision of nonnegative products has $d\ne0$ by the value and gradient argument there. Swap products if necessary and scale the difference to make $(b,c,d)$ a primitive integer triple with $d>0$. Allow any rational $a$.

A difference of products has Hessian
$$
 H=uv^\top+vu^\top-wy^\top-yw^\top.
$$
It is singular in five variables. On any four coordinates its determinant is the square of the determinant of the restricted factor matrix $[u,v,w,y]$, since the two exchange blocks with signs have determinant one together. Thus **a single nonsquare principal minor of order four rules out a rational collision**. Rescaling the whole Hessian changes each such determinant by a fourth power.

For the kernel pencil,
$$
 \det H=-12d(Aa^2+Ba+C),\qquad A=8bd+c^2+14cd+d^2.
$$
The checker gives all coefficients and verifies the identity by evaluation at all nonnegative integer quadruples of sum at most five. These points determine every polynomial of total degree at most five by triangular forward differences. For a rational root the integer $B^2-4AC$ must be a nonnegative square. When $A=0$ the checker solves the linear equation or discards a nonzero constant. No identically zero polynomial occurs in the searched range.

| Stage | Count |
|---|---:|
| $\lvert b\rvert,\lvert c\rvert\le2048,\quad 1\le d\le2048$ | 34,376,517,632 |
| Pass all twelve square-residue tests | 66,356,213 |
| Exact nonnegative square discriminant | 20,096 |
| Primitive triples among these | 1,704 |
| Distinct rational roots summed over primitive triples | 2,042 |
| Negative first nonzero principal minor | 696 |
| Positive nonsquare first nonzero principal minor | 1,346 |
| Remaining candidates | **0** |

The sieve intersects precomputed bit sets in the $b$ coordinate for each $(c,d)$. It includes zero in every residue test. The coefficient sums give $|A|\le24M^2, |B|\le358M^3, |C|\le3000M^4$ at $M=2048$. These fit signed 64-bit arithmetic. The discriminant fits signed 128-bit arithmetic and any square root is below $2^{46}$. Every survivor is retested with unbounded integers. The archive stores $(a_{\rm num},a_{\rm den},b,c,d,i,\det H_{\hat i})$ after multiplying the pencil by $a_{\rm den}$ for the determinant. The tests recompute the determinants by elimination and independently enumerate the smaller cube through 32 without the residue sieve.

For integer profiles let $\delta_{ij}$ denote the difference of the coefficients at positions $i,j$ in one-based mode order, before normalization. Reading the kernel columns gives
$$
 b=\delta_{34},\qquad c=\delta_{44},\qquad
 2d=\delta_{45},\qquad -c-3d=\delta_{35}.
$$
Thus both $2d$ and $3d$ are integral, so $d$ is integral. Entries through 32 imply $|b|\le2048, |c|\le1024, |d|\le1024$. Taking the primitive triple can only reduce the bounds. All such candidates are excluded.

## I. Few restricted union queries

[Benchmark](sixteen/rdic.py) · [Exact counts](../artifacts/campaign16/union.json) · [Separate timing measurements](../artifacts/campaign16/union-seconds.json)

Use the [240 archived labelled correction tables](campaign15_math.md#i-sharing-restricted-union-corrections). Generate a seeded permutation of the 256 masks per panel and ask for prefixes. Charge one bit test per visited internal node of the shared decision graph. For sparse evaluation charge a neutral-mask test, then one subset test per stored signed term whenever that guard passes. Verify both values on every mask. Neither test count includes the arithmetic of accumulating signed terms.

| Queries per panel | Total queries | Graph tests | Sparse tests | Fewer tests with graph |
|---:|---:|---:|---:|---:|
| 1 | 240 | 251 | 1,456 | 206 |
| 2 | 480 | 474 | 2,908 | 415 |
| 4 | 960 | 991 | 5,798 | 822 |
| 8 | 1,920 | 1,928 | 11,600 | 1,643 |
| 16 | 3,840 | 3,912 | 23,252 | 3,290 |
| 64 | 15,360 | 15,265 | 92,889 | 13,232 |
| 256 | 61,440 | 61,506 | 371,392 | 52,832 |

With one query per panel the measured medians for the 240 answers were about 89 microseconds for the graph, 132 for sparse evaluation and 35 for direct indexing of all materialized tables. The timing file gives those three columns in that order. These are warm evaluations excluding construction. For repeated lookups with the full table already available, indexing was fastest in this run. The graph lets a receiver answer sparse requests using 591 shared decisions and 201 terminals. The corrections still require the chart-based union estimate to obtain an absolute union count.
