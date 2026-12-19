# Campaign XIX · Six Fox H modes, direction ideals and lifted intersections

19 December 2026 · [Campaign and reproduction](campaign19.md) · [Results](../artifacts/campaign19) · [Independent checks](../test_composition19.py)

## H. Three orders are sharp for six nonnegative real modes

[Equations, minors and contraction](nineteen/fox.py) · [Integer box](nineteen/fox.cpp) · [Pairs of fixed factors](nineteen/pencil.cpp) · [Certificates](../artifacts/campaign19/fox.json)

For nonnegative real factors **three orders recover the quadratic product and two can fail even in the strictly positive interior**. For nonnegative rational factors three suffice. Two suffice on a bounded family with an arbitrary partner on each side. The unrestricted rational two-order question remains open here.

### Which mode operations preserve the data

Use the [formal clock of XII](twelve/fox.py). For a product of linear forms
$Q(X)=(u\cdot X)(v\cdot X)$ write $c_{ij}$ for the ordinary monomial coefficients, including both cross terms when $i<j$. Put $h(i,j)=\sqrt i+\sqrt j-\sqrt{i+j}$. In the basis of **formal** square-free radicals $1,2,3,5,6,7,10,11$ record the coefficient vectors
$$
 M_k=\sum_{1\le i\le j\le6} c_{ij}(i+j)^k h(i,j),\qquad k=0,1,\ldots
$$
after removing the common nonzero order factor. The first two powers in the checker and in the corrected [XVIII formula](campaign18_math.md) are zero and one. Over the reals the vector of radical coefficients is part of the observation. A single real scalar per order would be a different problem.

Form a table indexed by $s=i+j$ and add $c_{ij} h(i,j)$ in each bin. Reading $\sum_s s^k H_s$ recovers every order by distributivity. Splitting either factor into disjoint mode lists and adding all cross-list tables gives exactly the same table. Equivalently, if $U(t)=\sum_i u_i t^i$ and $U_*(t)=\sum_i u_i\sqrt i\,t^i$, then
$$
 H_s=[t^s](U_* V+ U V_*)-\sqrt s\,[t^s] UV.
$$
The six-mode test reconstructs all seven orders by adding the four tables from a split of both factors. Aggregating bare product masses by sum alone loses information already at $(1,3)$ and $(2,2)$. This calculation concerns formal coefficients. It makes no identification between the current bracket and an analytic pole of a Mellin kernel.

### Recovery

The successive cumulative ranks on 21 coefficients are $8,13,18,20,21,21,21$. Thus unrestricted coefficient recovery takes five orders. Even nonnegative unrestricted weights can be separated into two colliding lists from the positive and negative parts of a fourth-order kernel vector.

After three orders the three kernel Hessians all kill $z=(1,2,3,4,5,6)$. Write their linear combination as $G(a,b,c)$. Evaluate its three-row, three-column minors at the ten nonnegative integer triples of sum three. The archive gives ten independent vectors of evaluations, recomputed from all row and column choices up to transpose. The homogeneous cubic space has dimension ten. Consequently these minors span it, including each pure cube. No nonzero member of the pencil has rank below three.

Two colliding products have equal gradient at $z$ and hence equal value there by homogeneity. If that value is zero, nonnegativity forces both products to vanish identically. Otherwise normalize each factor to one at $z$ and keep the common scalar. The sums of the two normalized linear forms agree because they give the normalized gradients. Apply $4AB=(A+B)^2-(A-B)^2$. The Hessian of the difference has rank at most two, so the preceding minor certificate forces equality.

### Strictly positive collision for the first two orders

Take 13 independent rows of the 16 observation rows and evaluate them on the difference of products in 24 variables. Start from the [XV five-mode centre](../artifacts/campaign15/fox.json) with four extra coordinates initially $10^{-7}$. Select an invertible 13-column Jacobian minor at the zero-padded point. With the other variables fixed, five rounded Newton steps give the rational centre in the certificate. The following last step uses exact fractions.

Let $F$ denote those 13 equations, $B$ the verified inverse of their selected Jacobian at the centre, $r=10^{-18}$ and $L=644$, four times the largest absolute row sum of the 13 coefficient rows. In the maximum norm each product monomial in the difference has at most four signed terms. The quadratic remainder on the cube is bounded by $Lr^2$ and has Lipschitz bound $2Lr$. The code verifies
$$
 \|BF\|_\infty+\|B\|_\infty L r^2<r,\qquad 2\|B\|_\infty Lr<1
$$
at the centre, with residual below $4.63\cdot10^{-39}$ and inverse norm below 119. The fixed-Jacobian iteration contracts the closed cube into itself. All coordinates remain positive and the coefficient of $X_1^2$ in the second product exceeds the first by more than 1.64 throughout the cube. This proves existence of distinct products with all 16 rows equal. The rational centre is an approximation to that real solution.

### A rational exclusion with unbounded partners

For a fixed factor $u$ let $A_u$ be the $13\times6$ matrix of the independent observations on $u\cdot X$ times a variable form. For all **14,833** nonzero primitive vectors in $\{0,\ldots,4\}^6$ the rank is six modulo 10007. For all **110,001,528** distinct unordered pairs, $[A_u,A_v]$ reaches rank eleven modulo the same prime. This proves the corresponding lower bounds over the rationals and reals. Commutativity supplies the remaining relation $(v,-u)$, hence the kernel is exactly that line. If $A_u x=A_v y$ then $x=av, y=au$. For coincident fixed factors injectivity suffices. Scaling a fixed factor can be absorbed in its partner. Thus collisions on this family always give the same quadratic, even allowing **arbitrary real partners**.

A separate check enumerates 8,386,560 unordered pairs with coordinates 0 through 3, omitting zero factors. A 64-bit linear combination groups the observations. Equality of observations implies equality of words. Within every group the program checks all product coefficients exactly, so a word collision could only cause a failed check. The scan has 8,380,701 distinct words.

## G. Shortest example in a two-position family

[Ideal formula of XVII](campaign17_math.md#g-direction-records) · [Screen](nineteen/wires.cpp) · [Partition and cut checks](nineteen/wires.py) · [Counts and shapes](../artifacts/campaign19/wires.json)

Keep separate sites, one shared wire and one global exponent $b$. Allow two free positions with cyclic size 18, rank 17 and $x,y$ coloops respectively, $1\le x,y\le9$. All other positions come from the 35 archived zero-coloop profiles in the data file. This is the family for the minimality claim. The first gap between the rounded endpoint price and the exact ideal price occurs at **thirteen copies**.

Let $P=\prod(1+(r-1)z+(c-r)z^2)$ over the fixed positions, $L=P(1)$ and $g=1+16z+z^2$. Write $A,B,C$ for coefficient sums through $b$ of $Pg^2,zPg,z^2P$. The four cells, indexed by which free positions supply a coloop, have the following demands and available dimensions.

| Cell | Demand | Dimension |
|---|---:|---:|
| 00 | $324L$ | $A$ |
| 10 | $18xL$ | $xB$ |
| 01 | $18yL$ | $yB$ |
| 11 | $xyL$ | $xyC$ |

Let $s$ be the maximum ceiling of demand over dimension for each of the four nonempty endpoint boxes. At that price set $e=$ demand minus $s$ times dimension per cell. There is only one other nonempty downset. **It forces a higher integer price exactly when**
$$
 e_{00}+e_{10}+e_{01}>0.
$$
Comparing to each box gives $e_{00}\le0$, $e_{10},e_{01}>0$, $e_{11}<0$. In particular $A>18B$ and $B<18C$. For $b<2$ the last cell has zero dimension. For $b\ge 2n$ every cell is full. For all intervening allowances put $p_i=[z^i]P$, extending by zero. The two necessary signs become
$$
 B-18C=p_{b-1}-p_{b-2}<0,
$$
$$
 A-18B=p_b-p_{b-1}+16(p_{b-1}-p_{b-2})+p_{b-2}-p_{b-3}>0.
$$
These follow by dividing the differences of the generating polynomials by $1-z$. If either fails, skip all 45 unordered free pairs. Otherwise also require $\lceil324L/A\rceil B<18L$ and evaluate the exact rounded criterion on survivors.

Enumerating the fixed profiles with replacement through ten fixed positions gives $\sum_{j=0}^{10}\binom{34+j}{j}=3,190,187,286$ multisets. All failed. Counts fit signed 64 bits since even $36^{10}27^2<2^{63}$. The final cross-products use 128 bits. The [XVIII example](campaign18_math.md#g-a-nonrectangular-ideal-beats-every-endpoint-box) at $n=b=13$, $x=4,y=9$, has box price two. Its three-cell excess is $5,426,667,462$ and the whole has nonpositive excess. The independent ideal algorithm gives price three.

**Composition with retained labels.** Split the thirteen positions at each of the twelve proper cuts. Keep the two cell labels on their own sides, including the empty side of a label split. The coefficient polynomial for a concatenated label word factors as the product of its two polynomials because degrees add and choices are independent before truncation. All 48 products agree term by term. Apply the single allowance after this multiplication. This rule does not compose independently rounded wire dimensions or apply after forgetting the split.

## F. Four added bases and RDIC

[Quotient and replays](nineteen/digits.py) · [Enumeration](nineteen/digits.cpp) · [Transitions](../artifacts/campaign19/digits.json)

For the [two loop witnesses of XVII](campaign17_math.md) take four distinct added bases in $2,\ldots,13,631,488$. Compare their first recovery level to the earliest of their four constituent triples. Level 4 means absent through depth three. Exactly **338,030,971** choices strictly improve.

| Best triple | Four | Original base sets | Example |
|---:|---:|---:|---|
| 2 | 1 | 327,235,327 | 20, 21, 45, 46 |
| 3 | 1 | 2,068,541 | 31, 68, 84, 201 |
| 3 | 2 | 1,422,119 | 78, 79, 181, 190 |
| 4 | 1 | 2,212,308 | 178, 190, 201, 208 |
| 4 | 2 | 3,287,644 | 178, 190, 201, 207 |
| 4 | 3 | 1,805,032 | 180, 190, 202, 207 |

Precompute all distinct-class triple levels on the 428 classes, retaining 68,045 triples that strictly improve on every pair. A repeated class is redundant and cannot give a strict gain. For the $\binom{428}{4}=1,378,665,575$ distinct-class sets, a best triple at level one settles the query. At level two only a binary span test is needed. The remaining 8,019,187 cases use full elimination on the 21-column quotient modulo eight. Keep unit pivots as the level increases, divide even residual rows by two and test the target again. Each class set carries the product of its four multiplicities in 128-bit arithmetic. Check their sum by the fourth elementary symmetric polynomial and replay each strict transition on both original loop systems.

### Transfer of the base-92 identity

[Deletions](nineteen/rdic.py) · [Counts and witnesses](../artifacts/campaign19/rdic.json)

At centre 3,085,553 the [XVIII certificate](campaign18_math.md#rdic-on-independent-centres) reads $-R_{8,4}+R_{92,1}=2f\pmod4$, where $f$ is the binary vector encoded by 35,184,372,088,835. Row numbers start at zero among retained nonzero observations. Through base 256 the second row has aliases $(7,4),(26,2),(92,1),(93,1)$. For each of those axes test all 63 nonempty subsets of the six old axes, then every single retained-row deletion. Recompute the separate and simultaneous spaces at each depth. Classify first by separate recovery, then by literal row equality in the retained observations, finally by membership in the simultaneous span.

| Added base | Intact separate / literal / lost | One deletion separate / literal / lost |
|---|---:|---:|
| 7 | 48 / 12 / 3 | 1,496 / 374 / 75 |
| 26 | 0 / 56 / 7 | 0 / 1,596 / 160 |
| 92 | 0 / 56 / 7 | 0 / 1,540 / 153 |
| 93 | 0 / 56 / 7 | 0 / 1,540 / 153 |

Depths two and three agree in every category count. There is no instance of simultaneous recovery outside the separate span without both literal row values present. In particular deleting the unique second row can lose the functional. This concerns this functional and these deletions.

## I. Sharing lifted states across arriving unions

[Cache and deletion replay](nineteen/union.py) · [Counts](../artifacts/campaign19/union.json) · [Original downsets](campaign18_math.md#i-acquiring-restricted-unions-on-demand)

Replay all 240 arriving panels in the same seeded order within each panel. Use a common round number. Cache by centre and ordered list of actual selected bases. For each key store the simultaneous lifted pivots through depth three, each separate span and the three signed corrections
$$
 (-1)^{|S|}\left(2^{w-\dim V_{\rm sep}}-2^{w-\dim V_{\rm joint}}\right).
$$
Here $w$ is the number of loops. Restriction to an earlier depth reads the corresponding flag. Child insertions require the lifted rows, since equality of the current dimensions alone says nothing about a later extension. Insert observations lazily. Preserve the list of consuming panels and each first request. Sum the applicable depth over the requested downset for each panel separately.

| Arrivals per panel | Separate states | Shared states |
|---:|---:|---:|
| 1 | 5,292 | 3,373 |
| 4 | 18,083 | 9,710 |
| 16 | 38,551 | 17,813 |
| 64 | 56,130 | 22,840 |
| 256 | 61,200 | 23,670 |

All **61,440** evaluations agree with the archived inclusion–exclusion corrections, including neutral masks. This counts nonempty keys. A depth-three key can take more work and space than a depth-two key. At centre 294,001 and axes $(8,12,16,41,53)$ the three corrections are $(0,-536870912,-536870912)$. Removing the first panel using this entry moves its first charge from (round 2, panel 18) to (round 70, panel 19), verified by scanning the remaining requests. Direct simultaneous elimination reproduces the dimensions. Sharing the algebraic state preserves the other consumers' charges only if ownership is updated.
