# Campaign XV · Unequal records and a five-mode collision

19 December 2026 · [Campaign and reproduction](campaign15.md) · [Direction-copying contribution](campaign14_wires.md) · [Previous results](campaign14_math.md) · [Tests](../test_composition15.py)

**The largest retained group controls the record-preserving problem.** For two copies, its size and degree-six evaluation rank alone determine the exact cost at every allowance. For repeated copies the same data suffice at allowance one. In a separate result, two Fox H observation orders admit distinct strictly positive real products, and one additional scalar suffices to restore uniqueness of the weights.

## G. Unequal direction records

[Schedules and profile calculation](fifteen/wires.py) · [Data](../artifacts/campaign15/wires.json)

Keep [XIV's conventions](campaign14_math.md#when-the-original-direction-must-survive). Work over $R=\mathbb Z_{(7)}$. Take $n$ copies with a single allowance $7^b$ on the whole target and an $XY$ identity wire of dimension $s$. Sites stay separate. A group mark is available at $X$. On direction word $K$ and label $\ell$, $Y$ may output only a multiple of $[K]$. Require correctness for arbitrary untouched records $e_K$. The size formulas measure the wire, with no restriction on the computational cost of a local map.

Let $G$ be a largest group of a fixed partition repeated across copies. Write
$$
 m=|G|,\quad r=R_6(G),\qquad g_G(t)=1+(r-1)t+(m-r)t^2.
$$
Here $R_6$ is the rank modulo seven of monomials $a^i d^j$ with $0\le i,j\le5$ and $i+j\le6$. Write $C_G(n,b)=\sum_{j=0}^b[t^j]g_G(t)^n$. The [grid classification](campaign14_math.md#all-bipartitions-and-five-balanced-profiles) gives the zero-level Smith counts. Every subset of size at most 17 is independent. A balanced pair has equal ranks. These facts also follow by enumerating the lower sets in the six-by-six exponent square.

### Exact costs

For every repeated partition the following formulas hold.

* At zero allowance $s=m^n$. At allowance one, for every $n\ge1$,
  $$
     \boxed{\displaystyle s=\left\lceil\frac{m^n}{1+n(r-1)}\right\rceil.}
  $$
* For **two copies and every allowance**,
  $$
     \boxed{\displaystyle s=\left\lceil\frac{m^2}{C_G(2,b)}\right\rceil.}
  $$
* For every $n,b$ the corresponding expression $\lceil m^n/C_G(n,b)\rceil$ is a lower bound. It is exact whenever the degree-six evaluation matroid on $G$ is uniformly dense, meaning $R_6(S)\ge r|S|/m$ for every $S\subseteq G$. It is also exact whenever the unmarked separate cost is at most two.

| Largest size, rank | Two-copy unrestricted, $b=0,1,2,3,4$ | With external records |
|---|---|---|
| 19, 18 | 324, 10, 2, 2, 1 | **361, 11, 2, 2, 1** |
| 19, 19 | 324, 10, 1, 1, 1 | **361, 10, 1, 1, 1** |
| 24, 21 | 324, 11, 2, 2, 1 | **576, 15, 2, 2, 1** |
| 32, 26 | 324, 12, 2, 2, 1 | **1,024, 21, 2, 2, 1** |
| 35, 26 | 324, 13, 2, 2, 1 | **1,225, 25, 2, 2, 1** |
| 36, 26 | 1,296, 26, 2, 2, 1 | **1,296, 26, 2, 2, 1** |

The first five examples are bipartitions. The last is the unmarked control. Unrestricted refers to the separate-site model with arbitrary direction mixing. The two 19–17 splits illustrate that the sizes alone are insufficient even at intermediate allowance.

### Reduction to a single group

The zero-level matrix $V_C$ for a group $C$ has Newton evaluation rows weighted by $7^{\lceil(i+j)/6\rceil}$. Its constant row is all ones and every other row is divisible by seven. If $|C|\le17$, its row module is precisely $R\mathbf1+7R^{|C|}$. To see this, multiply the constant row by seven and use the degree-six full column rank after removing the common factor. Thus $V_C$ can be sent by an integral-at-seven left map to any equally wide column restriction of $V_G$.

If the largest group is unique, every smaller group has size at most 17. If largest groups tie, all have size at most 17 except for a balanced bipartition, already handled by XIV. Consequently a decoder for $G^n$ can be restricted to the appropriate subset for each group word. At $X$ the group words occupy separate blocks. At $Y$ the original direction determines the appropriate coefficients on the same wire labels. All blocks may use the identity at $Z$, as shown below. The converse follows by turning off all records outside $G^n$. The generator bound on this block gives $sC_G(n,b)\ge m^n$.

There is also a finite exact criterion at all allowances. Write $V=V_G^{\otimes n}$. For a choice of $s$ scalars per direction word, form $W$ by replacing column $v_K$ with $v_K\otimes y_K$, where $y_K\in R^s$. Then the wire works exactly when some such $W$ admits $LW=7^b I$. Indeed, pulling back the zero-level contraction through an arbitrary level map gives a left multiple of $V$, by the [common factor argument](campaign14_wires.md#3-additional-consequence-for-every-retained-partition). Direction preservation appends $y_K$ at each column. For the converse use the same common factor by raising the exponents at $X$ so each level block becomes $7^{q(H)}V$. Use $L$ on the wire and direction rows separately at each level, then undo the level basis. This makes the total level map the identity.

One may test this equation modulo $7^{b+1}$. A modular solution lifts to $LW=7^b(I+7E)$, and the factor in parentheses is invertible over $R$. This gives a finite search even in cases where the coefficient formula is only a bound. It can be very large. The explicit independent-colour constructions below also admit the integer correction of XIV.

### Proof at allowance one

Use the evaluation rows of summed cost at most one modulo seven. Apart from the constant, these are single-coordinate functions. Denote the matrix by $E$. Each column in a group product is of the form
$$
 (1,v_{K_1},\ldots,v_{K_n}),
$$
where $v$ lists the nonconstant degree-six monomials. For any column subset $S$ the number of usable Smith factors through one is exactly $\operatorname{rank}E_S$. Pivot on the unit row and divide the rest by seven. Therefore every decoder must satisfy $|S|\le s\operatorname{rank}E_S$. Conversely the [independent-colour argument](campaign14_math.md#when-the-original-direction-must-survive) makes these inequalities sufficient. Each colour can be interpolated independently and the same directions serve every level word.

**The worst density is attained on a box.** This statement also applies to a product of different groups. Project a nonempty $S$ onto its first $i$ coordinates, using the $v$ coordinates. Let $d_i$ be the increase in affine dimension from projection $i-1$ to projection $i$. The affine hull of each fibre over an earlier prefix has dimension at most $d_i$, by taking the kernel on the projected affine hull. Choose a largest fibre of possible next letters and call that set $S_i$. Then
$$
 |S|\le \prod_i |S_i|,\qquad
 \operatorname{rank}E_S=1+\sum_i d_i
 \ge 1+\sum_i(R_6(S_i)-1).
$$
The monomials include both coordinates, so distinct letters stay distinct. On the box $\prod_i S_i$ the last bound is an equality for its own rank, by varying one coordinate at a time. This proves that maximizing size divided by rank reduces exactly to boxes.

For $n\ge2$ in $G^n$, enlarge a smallest side of a box one letter at a time. If its size is $k$, the current rank $D$ satisfies
$$
 D\ge 1+n(k-1)/2\ge k .
$$
Here $2R_6(T)\ge |T|+1$ for every nonempty grid subset. The archive checks every possible lower-set profile. Alternatively, averaging translates of a full-grid basis gives $R_6(T)\ge26|T|/36$, which suffices from size three, and sizes one and two are independent. Adding a letter raises the rank by at most one while increasing volume by the factor $(k+1)/k$. Density therefore never decreases. The full box proves the claimed formula. For $n=1$, the same subset bound gives a two-colouring whenever $r<m$, while full rank needs only one state.

### Higher allowances

If the unmarked cost is at most two, forget the group marks and apply XIV's record-preserving unmarked decoder. If the bound on $G^n$ is one, the full zero-level matrix of that group can already be interpolated at the available allowance. Thus the bound is sharp in either case. For $n=2$, the unmarked usable count at $b=2$ is 696, more than half of 1,296. Together with the zero- and one-allowance arguments this proves every two-copy value.

For uniform density, there is a distribution on degree-six column bases with inclusion probability $r/m$ per point. For a direct proof assign arbitrary real weights to the points, sort them decreasingly and take a greedy independent basis. Its intersection size with every prefix is the prefix rank, at least $r/m$ times the prefix length. Summation by parts shows its weight is at least the constant fractional assignment's weight. A separating linear functional would contradict this for some weights, so the constant vector lies in the convex hull of basis indicators. Choose a uniform member of the sampled basis as the initial pivot, and add every point at the final level. This gives nested bases with pointwise probabilities $1/m,r/m,1$. Tensoring as in XIV and averaging gives the required density at every allowance.

For a sufficient test depending only on $(m,r)$, check
$$
 m\max\{R_{\min}(k),r-m+k\}\ge rk\quad (1\le k<m).
$$
The second bound follows by deletion. Of the 44 attainable profiles with $18\le m\le36$, 19 pass this test. A failed test gives no converse. The archive includes small lower-set witnesses, unrestricted two-copy comparisons, allowance-one costs through selected powers up to twenty, and full tables for the certified profiles. Six two-copy colourings are constructed by shortest exchange paths, checking all affected classes after each exchange. The tests replay the assignments independently using Newton rows in place of monomials.

## F. New observation bases

[Observation subsets](fifteen/digits.py) · [Minimal supports](../artifacts/campaign15/digits.json)

Keep the two 44-loop lists at centre 3,085,553 and the same marked combinations as in [XIV](campaign14_math.md#f-moving-the-short-duals). Add charts with bases $43,44,46,47,48,49,50,51,52,53,54,55$. The invariant tested is membership of the old divided functional in the new preceding flag.

Both original lists have dimensions 23 and 24 at moduli eight and sixteen. Evaluate every one of the 4,096 subsets of the extra charts on each list. Every nonempty subset absorbs the old functional into the preceding flag. No new direction appears at modulus sixteen on these enlarged lists. With all twelve additions the two ranks are both 35. This differs from a route rebase, which merely changes coordinates and preserves the detection.

For each added base, enumerate subsets of its nonzero observations in increasing cardinality. A single added row suffices for each of the first eleven bases. Base 55 requires the pair with zero-based nonzero-row indices 1 and 2. Both lists have identical minimum supports. The archive gives all minimum choices per base.

## G. Transporting RDIC certificates by row combinations

[Calculator](fifteen/rdic.py) · [Repair witnesses](../artifacts/campaign15/rdic.json) · [XIV libraries](../artifacts/campaign14/rdic.json)

Freeze the four centres, levels two and three, original marked deletions and libraries of XIII and XIV. For the fresh split replace each extra observation base by the corresponding new base in the digit experiment. This holds out the added bases on the same loops. Check every answer against joint elimination.

Write $q=2^k$ for the current modulus. A certificate arriving at level $j\le k$ gives an integer combination of observations congruent to $2^{j-1}f$ modulo $2^j$. Multiply its coefficients by $2^{k-j}$. A combination giving $2^{k-1}f$ modulo $q$ still certifies a joint constraint if $f$ lies outside the current separate flag span. The following comparisons use the same library.

1. Match the needed integer rows by value anywhere in the current query, as in XIV.
2. Keep the matched terms, then repair the entire missing sum with at most two available rows with arbitrary coefficients modulo $q$. Index all multiples and look up a complement. The implementation uses four bits per coordinate with a guard bit to prevent borrow between lanes.
3. On still missed failures, compute the full joint flag and test every original functional for membership outside the separate span. Also test the intersection with the span of the whole library, tracking the binary dependencies. Lift a successful combination back to the original observations. Verify every coordinate of the modular identity.

| Added base family | Queries | Positive joint gap | Equal rows | After two-row repair | After general combinations |
|---|---:|---:|---:|---:|---:|
| XIV | 33,312 | 4,847 | 4,008 | 4,016 | **4,847** |
| Fresh | 33,312 | 4,699 | 4,070 | 4,072 | **4,555** |

There were no false positives. On the first split, 831 additional cases use general combinations after the eight short repairs. On the second, 483 such combinations follow two short repairs. In every successful general repair an individual library functional suffices. The 144 remaining misses are all at centre 3,070,663 with extra base 53, split evenly between the two levels. Even the span of the library lacks an appropriate functional on those queries.

The short repairs can be used as a sufficient test before full elimination. The general stage is an audit of which marked functionals can survive, using truth and full elimination to construct the evidence. Its coverage does not measure a speedup. In the archive `miss` counts undecided queries after the short test, including negatives. `single` counts additional positive certificates among those queries. `missed` lists the residual false negatives by base.

## H. A positive real collision on five modes

[Exact checker](fifteen/fox.py) · [Rational centre and contraction bounds](../artifacts/campaign15/fox.json) · [XIV observation matrix](../artifacts/campaign14/fox.json)

**Two observation orders fail for strictly positive real profiles. One additional real scalar suffices.** The collision concerns the fifteen product weights themselves, independent of the usual freedom to rescale or swap factors. It leaves open whether distinct rational or integer products can collide.

Use [XIV's normalization](campaign14_math.md#h-five-positive-modes). For $u,v\in\mathbb R^5$ let $P(u,v)$ be the ordered coefficients of $(u\cdot x)(v\cdot x)$. In each observation order $j$ the seven rows are the square-free radical coefficients of
$$
 (a+b)^j(\sqrt a+\sqrt b-\sqrt{a+b}),\qquad 1\le a\le b\le5.
$$
Write $k_1,\ldots,k_4$ for the verified kernel basis of orders zero and one together, in the archived order. The first three quadratics vanish with gradient zero at $z=(1,2,3,4,5)$. The last has value $-6$ there.

### A certified zero of fifteen equations

Solve
$$
 F=P(u,v)-P(w,y)-a k_1-b k_2-c k_3-k_4=0 .
$$
Fixing the coefficient of $k_4$ to one forces the two product values at $z$ to differ by exactly $-6$. A numerical least-squares search with positive coordinates supplied a starting point. The checker uses two rational Newton refinements with rounding to choose the centre. Approximate factor values are shown only to locate the example.

| Factor | Mode 1 | Mode 2 | Mode 3 | Mode 4 | Mode 5 |
|---|---:|---:|---:|---:|---:|
| $u$ | 6.76191 | 0.01317 | 0.93914 | 306.95734 | 8.53567 |
| $v$ | 0.02056 | 0.35854 | 0.31536 | 49.13316 | 3.38739 |
| $w$ | 1.58061 | 0.51845 | 0.83928 | 115.70176 | 3.22786 |
| $y$ | 1.12760 | 0.41899 | 0.26491 | 130.35484 | 8.95753 |

Concatenate $u,v,w,y,a,b,c$. Vary the fifteen zero-based coordinates $0,1,2,3,4,5,6,7,8,10,11,12,15,16,20$ and hold the other eight fixed at their archived rational values. At the exact centre $p$ let $J$ be the resulting square Jacobian and $B=J^{-1}$. The checker verifies $BJ=I$ over the rationals. With the vector maximum norm and corresponding maximum absolute row-sum norm it certifies
$$
 \|BF(p)\|_\infty<10^{-24},\qquad \|B\|_\infty<1624,\qquad
 \min_{i<20}p_i>0.013 .
$$

Take the closed box of radius $\rho=10^{-11}$ in the free coordinates. Each row has at most four signed bilinear terms, so the Taylor remainder at $p$ has maximum norm at most $4\rho^2$ and its derivative norm at most $8\rho$. The map $x\mapsto x-BF(x)$ sends the box to itself since
$$
 10^{-24}+4\cdot1624\,\rho^2<\rho .
$$
Its Lipschitz constant is bounded by $8\cdot1624\,\rho<1$. Iteration therefore converges in the box to a fixed point, which solves the equations because $B$ is invertible. Every factor is strictly positive there. This is an existence proof using rational inequalities. The printed decimals need not solve the equations exactly.

### A single additional observable

Let $L_d$ be the normalized row for radical $d$ at order two, the third observation order. Define
$$
 L=-2L_1+L_3-20L_5 .
$$
Exact multiplication gives $(Lk_1,Lk_2,Lk_3,Lk_4)=(0,0,0,36)$. Thus equality of this single scalar in addition to the first two orders removes the fourth ambiguity. By the [cubic-minor certificate](campaign14_math.md#h-five-positive-modes) of XIV any remaining nonzero kernel combination has Hessian rank at least three. Products with equal value and gradient at $z$ have difference of Hessian rank at most two by the normalized difference-of-squares calculation there. The weights must agree. In particular zero additional scalars fail and one specified scalar succeeds in the nonnegative real model.

## I. Sharing restricted union corrections

[Decision graph builder](fifteen/rdic.py) · [Tables and graph](../artifacts/campaign15/union.json)

Take the six original bases $2,4,8,10,12,16$, one extra base from XIV and the corresponding fresh base. The last two chart positions vary by panel. There are ten centres, twelve paired choices and two moduli. Retain labels throughout. For each chart subset $S$ let $D(S)$ count the excess of the intersection of separately liftable parity classes over classes with a common lift. Take $D(\varnothing)=0$. As in [XIV](campaign14_math.md#i-restricted-inclusionexclusion), the error from substituting common lifts in the inclusion–exclusion formula on query $M$ is
$$
 E(M)=\sum_{S\subseteq M}(-1)^{|S|}D(S).
$$
A neutral label leaves $D$ unchanged under toggling. If the query contains one, cancellation gives zero. Otherwise sum the remaining signed terms with support contained in the query. Verify every answer against the subset transform, using exact membership-pattern inversion to check the true union.

| Modulus | Panels | Nonzero restricted errors | Zero full error hiding a restricted error | Stored signed terms |
|---|---:|---:|---:|---:|
| 4 | 120 | 1,536 | 13 | 536 |
| 8 | 120 | 1,615 | 16 | 754 |

For fixed panel and query cardinality there can be 23 distinct answers. This requires at least five bits in the worst case if those two summaries are already known. The full-set answer alone hides restricted errors in 29 panels.

### Optimal common order for the decision graph

Use one reduced ordered decision graph with integer terminals and one root per panel. Whenever the two child functions coincide skip the decision. Share identical nodes and terminal values. Minimize the number of internal nodes over all common orders of the eight labels.

For remaining coordinate set $R$, collect every distinct cofactor of every table obtained by fixing all labels outside $R$. This collection is independent of the order in which the fixed labels were queried. For $i\in R$, let $c(R,i)$ count the distinct cofactors whose two restrictions at $i$ differ. They require exactly that many new nodes if $i$ is tested next. Equality of both child functions would imply equality of the original cofactor. Thus
$$
 T(\varnothing)=0,\qquad
 T(R)=\min_{i\in R}\{c(R,i)+T(R\setminus\{i\})\}.
$$
The 256-state calculation gives the order $3,6,7,5,1,2,0,4$. The natural order needs 774 internal nodes. The optimum uses **591 nodes**, 201 distinct signed terminal values and 240 roots. Replay from each root agrees on all 61,440 queries. The archive uses nonnegative node indices and encodes terminal $i$ by $-1-i$. The optimization counts shared decisions, with neither a byte-size claim nor a timing comparison against the sparse signed tables.
