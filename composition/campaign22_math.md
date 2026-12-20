# Campaign XXII · When a shared allowance changes the answer

20 December 2026 · [Campaign](campaign22.md) · [Register](campaign22_plan.md) · [Checks](../test_composition22_math.py)

**Fourteen copies suffice for a direction gap that requires all three free positions.** For three or four free positions the proof below rules out an essential gap at any length if even one cyclic nullity differs from the others, on the full XXI type list. A second experiment finds an explicit interval where the shared XI clock makes a union of boxes win. Reoptimizing at each of four positive readings changes the signed answer in all 64 tested configurations.

## Wires

[Enumeration](twentytwo/wires.py) · [Shorter search](twentytwo/wires.cpp) · [Inequalities and certificates](../artifacts/campaign22/wires.json) · [Record theorem](campaign17_math.md#g-direction-records)

Use the [XXI convention](campaign21_math.md#g-equal-nullities-and-a-three-position-obstruction) with one global scalar, one shared wire and separate sites. For a fixed background polynomial $P$ take three free positions $(c_i,r_i,k_i)$. A zero bit contributes $F_i=1+(r_i-1)z+d_i z^2$, where $d_i=c_i-r_i$ is cyclic nullity. A one bit contributes $G_i=k_i z$ with positive coloop count $k_i$. The cell polynomial is the product including $P$. Demand is evaluation at one and capacity is the sum of coefficients through $b$. For an ideal (downward closed set of cells), sum demands and capacities before taking the ceiling of the ratio. An essential gap means a larger price than every ideal in which at least one coordinate can be fixed off or switched freely.

### A shorter obstruction

Take $b=n=14$. Use background sizes $7,9,10,11,11,24,29,36,36,36,36$ with rank $\min(c,26)$ and no coloops. The last three types are $(18,17,1),(18,17,1),(18,17,7)$. Number bits from zero on these last positions. The only ideals where demand exceeds twice capacity are

| Cells | Excess |
|---|---:|
| $0,1,2,4$ | 22,909,656,060 |
| $0,1,2,3,4$ | 15,120,387,020 |

Each requires three states. Every factored ideal costs at most two. The archive (`extra[0].winners`) gives all 19 prices, the heights for every position and the cut. For each shape, take its actual grid points, then partition the lexicographic complement into blocks of size one less than the first, with the final remainder. Recompute the rank and coloop profile from those points. [XVII's flow](seventeen/wires.py) finds the positive cut at two and certifies sufficiency at three. Grouping equal types gives the same price.

Two searches have distinct coverage.

* **Full cubes.** Use the three XVIII backgrounds and the XXI triple background, with each possible one-position deletion, deduplicating equal lists. Add one independent draw with replacement of fixed types per length 3 through 14 (seed 22003). On all 52 backgrounds enumerate all 16,215 triples and all 19 nonempty ideals at $b=n$. The only essential gaps are the two historical controls.
* **Directed search.** Focus on an ideal consisting of zero and the three singletons, at price two and $b=n$. Use the common cyclic type $(18,17)$ with one through nine coloops independently. The initial 16-type background menu `star.types` gave zero hits through length 14 on 13,037,895 background multisets. A second search expands the independent sizes to 2 through 26. Adjoin sizes 29 through 36 with rank 26 in the first chain. In the second, adjoin $(29,26),(30,24)$ and sizes 33 through 36 with rank 26. Search all multisets of up to eleven factors in each chain. These menus overlap.

| Distinct nullities | Free triples per background in full cubes | Strict gains over boxes, summed | Essential |
|---:|---:|---:|---:|
| 1 | 1,478 | 2 | 2 |
| 2 | 9,149 | 34 | 0 |
| 3 | 5,588 | 0 | 0 |

| Directed chain | Multisets across lengths | Hits through 13 | Hits at 14 |
|---|---:|---:|---:|
| 33 types | 7,669,339,132 | 0 | 157 |
| 31 types | 4,280,561,376 | 0 | 125 |

A hit counts a background and a sorted triple of coloop counts. The directed result gives a shortest length for those tests only. For the second chain the first hit uses counts $1,1,6$ and a single violating ideal.

**Why branches can be omitted.** Let $e_j$ be demand minus twice capacity with $j$ coloop factors each replaced by $z$. A hit needs $e_0\le0$, $e_1>0$, $e_0+27e_1>0$. Along either chain the degree of a normalized background factor is stochastically increasing, since its tails $1-1/c$ and $(c-r)/c$ increase. Convolution preserves this ordering. Dividing by the same positive background demand makes both displayed combinations monotone. Test $e_0$ at the smallest suffix and $e_0+27e_1$ at the largest. Skipped suffixes contribute their full combinations-with-repetition counts. For survivors check the star against all factored ideals. Zero and its singletons follow from the two largest singletons together with zero, since $e_1>0$. The other cases are the three coordinate planes, three freely extended two-position stars and the whole cube. For each first hit the Python pass enumerates all ideals again. Maximum absolute sums fit in signed 128-bit arithmetic as three times $36^{14}$ bounds the terms of a whole cube.

### Why different nullities preclude an essential gap

This argument covers **every allowance** on every nonnegative log-concave background starting at degree zero with no internal zeros, using the 45 free types. The grid backgrounds meet these conditions by [XX](campaign20_math.md#g-unequal-cyclic-nullities-force-equality-with-the-box-bound). It also applies before rounding.

Suppose an ideal has positive excess at a price $s>0$ where every factored ideal has nonpositive excess. Cut along any coordinate $i$. Let $L\supset R$ be the two sections, with $R$ nonempty and proper. Use $A,B$ for additive excess on the zero and one layers. We have
$$
 A(L)+B(R)>0,\qquad A(L)\le0,\qquad
 A(R)+B(R)\le0,\qquad A(L)+B(L)\le0 .
$$
Thus $B(R)>0>A(R)$ and $A(L\setminus R)>0>B(L\setminus R)$. In particular the normalized difference $B/k_i-A/c_i$ must be positive somewhere in $R$ and negative somewhere in $L\setminus R$. The latter set excludes the all-zero remaining pair, and $R$ excludes the all-one pair.

For each choice of the other bits let $Q$ be $P$ times their two factors, ignoring positive coloop multipliers. The sign of this difference is that of
$$
 [z^b]Q(z)(1-d_i z),
$$
since $F_i-c_i z=(1-z)(1-d_i z)$. We now exclude a negative sign at a smallest nullity together with a positive sign at a largest, whenever those nullities differ.

Write $p_j=[z^j]P$ with zero extension. For each section the six multipliers of $p_b,p_{b-1},\ldots,p_{b-5}$ are $(A,B,C,D,E,G)$, the coefficients from the two other factors and $1-d_i z$. Here these letters denote numbers. Direct multiplication checks $A,B,C\ge0$ and $D,E,G\le0$. If $p_{b-2}=0$ only one sign is possible. If $p_{b-2}>0=p_{b-3}$ negative signs are impossible. Otherwise put
$$
 t=p_{b-2}/p_{b-3},\qquad x=p_{b-1}/p_{b-2}\in[0,t].
$$
After division by $p_{b-2}$ the coefficient lies in
$$
 \left[Bx+C+D/t+E/t^2+G/t^3,\quad Ax^2+Bx+C+D/t\right].
$$
This follows immediately from the decreasing successive ratios. Both endpoints increase weakly in $t$ and $x$.

The archive `signs` records all 327 multiset triples of the twelve pairs $(d,r-1)$ having at least two nullities. For 323 triples a single rational cut $t_*=k/4$ works. Check all three eligible lower endpoints at $(t_*,0)$ are nonnegative for the smallest type. Check all three eligible upper endpoints at $(t_*,t_*)$ are nonpositive for the largest. The former suffices for $t\ge t_*$, the latter for $t\le t_*$. For the other four triples, $t\ge12$ satisfies the lower test. Divide the remaining triangle $0\le x\le t\le12$ into closed eighth-unit squares clipped to the triangle. Test the lower endpoints at the lower left or the upper endpoints at the upper right for each of the 4,656 cells. At $t=0$ use the upper test after multiplying by $t$. All checks clear denominators and use integers. The two sign requirements can never hold together. In particular any strict excess with two nullities in the table above must already be visible after factoring off a coordinate.


### Four positions need a stronger sign test

The same conclusion holds with four free positions on the same backgrounds. The independent certificate is [`test_four_sections`](../test_composition22_math.py), added after the three-position runs. It covers the 1,307 mixed-nullity multisets among 1,365 choices of four cyclic pairs.

Use the preceding section argument with three remaining bits. For each of their eight settings form the coefficients $A,B,C,D,E,F,G,H$ of $(1-d_i z)$ times the three factors, taking $z$ for each coloop bit. Check $A,B,C\ge0$ and $E,F,G,H\le0$. When $p_{b-3}=0$, contiguous support again permits only one sign. Otherwise put
$$
t=p_{b-3}/p_{b-4},\quad x=p_{b-2}/p_{b-3},\quad y=p_{b-1}/p_{b-2}.
$$
Use $t=\infty$ when its denominator vanishes and $y=0$ when $p_{b-2}=0$. Then $0\le y\le x\le t$. After division by $p_{b-3}$ the coefficient lies in
$$
\left[(By+C)x+D+E/t+F/t^2+G/t^3+H/t^4,\quad
 ((Ay+B)y+C)x+D+E/t\right].
$$
Both endpoints increase weakly in all three arguments. Test the lower endpoint at $(64,0,0)$ for each eligible smallest-nullity section. All pass, covering the whole range $t\ge64$. For the rest subdivide the closed cube $[0,64]^3$ dyadically, retaining only children in the order $y\le x\le t$. A boundary shared by adjacent children is included in the ordered child. Accept a cube when all seven lower endpoints for the smallest type are nonnegative at the lower corner with $t>0$, or the upper test below passes at the upper corner. All cubes close by side length $1/256$.

For the largest type let $U_j$ denote the upper endpoint in section $j$. The zero section belongs to $R$ and the all-one section cannot. Since $B(R)/k_i-A(R)/c_i$ must be strictly positive, discard a cube if
$$
U_0+\sum_{j=1}^6 9^{\operatorname{popcount}(j)}\max(0,U_j)\le0 .
$$
Here nine bounds the coloop count of every type. This tests the **sum over required sections** before choosing the ideal.

Why strengthen the earlier test? For the three mixed multisets with nullities in $\{5,6\}$ the two individual signs can coexist. At $b=4$ take $P=20+157z$ for $(5,5,5,6)$ and $P=5+39z$ for the other two. The smallest type has a negative eligible section and the largest has a positive one. These are log-concave test polynomials. No claim is made that they are actual grid backgrounds. The compulsory zero section closes the remaining cases.

## Wire recovery

[Integer maps](twentytwo/recovery.py) · [Partitions and slot assignments](../artifacts/campaign22/recovery.json) · [Original basis](campaign14_wires.md)

Use two copies in $X,Y,Z$ order, one $XY$ wire and target $7^bU^{\otimes2}$. The source at $X$ retains the block of each direction. Divide each six-by-six grid into four three-by-three squares. In local coordinates starting at zero use this ordering
$$
 (0,0),(0,1),(1,0),(0,2),(1,1),(2,0).
$$
Take the first $a$ as one block. Take the reflected three-point triangle at the opposite corner as another. Leave the remaining points as singleton blocks. Use $a=4$ or 5 on the first grid and 6 on the second. When records are required, each direction pair also carries an arbitrary external vector untouched by all maps. After fusion the combined $YZ$ map may mix levels within each direction pair. All maps constructed below have integer entries. Lower bounds hold over $\mathbb Z_{(7)}$.

| Largest block pair | Separate with records | Fused with records | Separate pooled | Fused pooled |
|---|---|---|---|---|
| $4\times6$ | 24, 3, 1 | 24, 2, 1 | 11, 2, 1 | 11, 2, 1 |
| $5\times6$ | 30, 3, 1 | 30, 2, 1 | 14, 3, 1 | 14, 2, 1 |

Each cell lists $b=0,1,2$. Larger allowances multiply at $X$. To reproduce, `normalization` rechecks the full $343\times216$ integer matrix and corrected left inverse. Translate or reflect the Newton rows at $X$ within each known block. The finite-difference expansion of a local row $(i,j)$ uses only old rows $(u,v)\le(i,j)$ coordinatewise. Their weights $w_{uvh}=\lceil(u+v+h)/6\rceil$ are no larger, so the extra power of seven is integral. Small triangular blocks have a unitriangular Newton evaluation. Every local row has weight at most $1+[h=5]$.

Conversely expand each old row in local coordinates by finite differences. The coefficients are integers because the translated or reflected binomial polynomials take integer values on integers. Orders can only decrease coordinatewise. The local point sets are downward closed, so every term outside the local chart vanishes on the block. The extra global rows therefore factor integrally through the retained rows at each level, preserving the lower bounds.

With pooled letters invert each block's evaluation at $Y$. The zero slice uses the same inverse at every level. Count generators at the zero slice for separate maps, or at every cumulative exponent for fused maps. Assign usable directions by row number modulo capacity or match sorted level slots after fusion, as in [XIV](campaign14_math.md#g-direction-copying). The archive includes the first failing exponent cut with one fewer state. All 46,656 coefficients are checked for each of the twelve menu and allowance combinations, including the record calculations below.

**With records.** For $b=0$ the largest block word has one unit at the all-zero level. Generator count requires a different state per direction word in that block, attainable by the constant row. At $b=2$ full interpolation at the same levels works since each row contributes at most $1+[h>0]$.

At $b=1$ the separate zero slice on the largest block has $a+6-1$ usable dimensions. These are the constant and the nonconstant functions of one letter. Thus both examples require at least three states. Colour edges of the complete bipartite graph on the two letter sets into three forests. The archived assignments are checked for acyclicity. On a forest, arbitrary integral values on edges are sums of vertex values, by assigning zero at a root and solving successively. Hence each colour can be interpolated at budget one. The same choice at $Y$ works for every level. The verifier constructs and checks the actual scaled left inverses on all block pairs.

**Fusion needs exactly two states at that allowance.** To see why one fails, isolate a direction word with its record. Its $YZ$ level map would have to be invertible over the rationals, because the target level rank is 36. Thus $X$ must send that word's entire level space to the target space bearing that word. In a block with both sizes at least two, change each letter and form the alternating four-corner difference of the original columns at a fixed level. It is divisible by 49 in normalized source coordinates. Every row of valuation below two depends on at most one letter. Project to the original target word after applying $X$. Only the original corner remains, so all of its output entries are divisible by 49 even after the level map. The target zero level requires 7. The argument uses the external records.

For the matching upper bound write the two input level indices as $(h,l)$ in the reduced level basis. Within a block pair order the two letters starting at zero.

* State zero produces only the output level $(0,0)$. For first letter $i<4$ use source $(0,i+1)$ for every second letter. The second triangle can be interpolated in full for one power of seven there. For $i=4$ use $(0,5)$ for the first two second letters, separated by the linear row in the second coordinate. For each further second letter $j$ use its own slot $(j-1,0)$. Unassigned columns are suppressed by the fused map.
* State one takes the 35 source levels other than $(5,5)$, ordered by count of fives. Send them to the 35 remaining outputs ordered by count of nonzero entries. Within ties keep lexicographic order. The first 25 slots have all weights at most two and the other ten at most three. Only ten outputs have budget two, and the others have budget three. Interpolate the whole block pair in each slot.

All slot operations preserve the direction. `interpolate` reduces integer evaluation rows by unit pivots and multiplies each chosen row by the remaining power of seven. Every application checks the entire identity including off-diagonal zeros. This costs a single global scalar, even when both input levels change.

### Grafting and slopes

For all 1,035 unordered pairs of the 45 free types retain their ordered cell tables. Append each possible third type. At each allowance cap $B=0,1,2,3$ compare both binary graft orders with full recomputation. Store cell demands and truncate each polynomial modulo $z^{B+1}$. These are exact under all such extensions because omitted high degrees can never return to the prefix. A future signature contains the full price vector through $B$ under every addition.

| $B$ | Current price classes split by futures | Demand and total derivative classes split | Truncated table classes split | Different futures |
|---:|---:|---:|---:|---:|
| 0 | 0 / 103 | 0 / 322 | 0 / 831 | 103 |
| 1 | 81 / 157 | 0 / 322 | 0 / 1,031 | 268 |
| 2 | 81 / 157 | 1 / 322 | 0 / 1,035 | 285 |
| 3 | 81 / 157 | 1 / 322 | 0 / 1,035 | 285 |

For example $(18,17,9),(24,21,3)$ and two copies of $(23,21,4)$ both have total demand 729 and derivative 1,512 at one. Appending $(23,21,5)$ gives allowance-two prices 12 and 11. The derivative here is the first moment of the zero-slice degree polynomial. The separate packets in the two explicit decoder examples also record their full fused first-moment gaps, 13,824 and 15,552. A truncated table certifies a price. Rebuilding the maps requires the actual block charts and direction labels.

## Fox H

[Integer verifier](twentytwo/fox.py) · [Factor search](twentytwo/fox.cpp) · [Radii and rank exceptions](../artifacts/campaign22/fox.json) · [XXI convention and predictors](campaign21_math.md#h-no-real-scalar-in-the-two-reading-plane-suffices)

**The uniform obstruction radius can be raised from $10^{-14}$ to $1/5000$ in the same normalization.** Keep both formal vector readings $M_0,M_1$ on six modes. Use weights $(1,1,1,5,11)$ and $(3,5,6,5,3)$ in radicand order $1,2,3,5,6$ on $M_2$ to form $A,B$. Let $C$ be the radicand-one row of $M_2$, independent of the preceding 15 rows after discarding redundant observations. There are two different products of strictly positive real linear forms agreeing on both vector readings and on any one extra scalar of the form
$$
 (1-s)A\pm s B+\gamma C+E,\qquad
 0\le s\le1,\qquad 5000\|E\|_\infty+14000|\gamma|\le1.
$$
Here $E$ has 21 entries, one per ordinary monomial. In particular with $E=0$ this is a two-parameter patch around each sign of the original segment. No coverage outside these patches is claimed. Different readings may require different collisions.

### Certificate

Recheck all 5,092 intervals of the [two previous chains](twentyone/fox.py) over the integers. Retain the previous notation. The vector $F$ of 21 quadratics is the difference of products, the predictor is $u+zv$ with $|z|\le1$, and $L$ inserts a correction into the chosen 14 free coordinates. $W$ is the integer preconditioner with denominator $d$ and $P,Q$ are its products with the constant and varying observation rows. Recheck $P F'(u)L=dI$ exactly.

Write $m_i$ for the number of signed monomials of $F_i$ with **both** variables free. In the correction cube of radius $r$ the quadratic part contributes at most $m_i r^2$ and has derivative norm at most $2m_i r$. Keep XXI's unperturbed residual bound $\beta$ and linear error $\ell$ and replace the old curvature estimate by
$$
 K=\max_j\sum_i (|P_{ji}|+|Q_{ji}|)m_i.
$$
Use $r=(1+\lfloor 2\beta/d\rfloor)2^j$ for successive $j\ge0$, requiring positivity on the whole predictor cube, separation of the two first diagonal coefficients, and $\ell+2Kr<d$.

For a vector $w$ write $B(w)=\|w\|_1$ for an arbitrary row of unit maximum norm, or $B(w)=|Cw|$ for the specified third direction. Set
$$
 z_0=B(F(u))+B(F'(u)v)+B(F(v)),\quad
 z_1=\sum_{h=1}^{14}\left(B(F'(u)L_h)+B(F'(v)L_h)\right).
$$
Set $z_2=\sum_i m_i$ in the first case or $\sum_i|C_i|m_i$ in the second. With $G=2D\max_j|W_{j,14}|$, $D=65536$, a perturbation of size $\eta$ adds at most $G\eta(z_0+z_1 r+z_2 r^2)$ to the fixed-point numerator and $G\eta(z_1+2z_2 r)$ to its derivative. Compare these with the two strict margins
$$
 dr-\beta-\ell r-Kr^2,\qquad d-\ell-2Kr.
$$
The resulting map sends the cube into itself and contracts. Keep the radius maximizing the first certified perturbation limit and the second limit at that same radius. Convexity yields the combined inequality above. The archive stores the interval ends, both limits rounded down in units $10^{-22}$ with strict margins, correction radius, least coordinate and first diagonal gap. The correction coordinates are in units $1/(2\cdot10^{14})$. The minimum limits over both signs are $0.0002018129584229041034$ and $0.0000748446898489028845$. These certificates give existence over the positive reals.

### Bounded rational search

Use [XX's fixed-factor proof](campaign20_math.md#two-orders-with-a-bounded-factor) on a new rectangular family. On one side take all 951 primitive nonnegative six-vectors of support at most two and height at most ten, plus 1,000 strictly positive primitive vectors of height exactly six sampled without replacement with seed 22006. On the other take all 112,825 primitive nonnegative vectors of height at most six. For each fixed factor $u$, the map $A_u$ on arbitrary partners has rank six modulo 10007. For $[A_u,A_v]$ on distinct factors, the commutation relation gives an upper bound of eleven. Exactly two modular drops occur among 219,208,299 distinct unordered pairs. On the first three coordinates these are $(1,5,0)$ against $(6,1,6)$ and $(3,5,0)$ against $(1,6,6)$, extended by zeros. Both have exact rank eleven. Therefore equal readings force equal products in this family, even with arbitrary real partners. The unbounded rational six-mode problem remains open. The seven-mode control reruns [XX's minor check](campaign20_math.md), obtaining ranks 50, 125 and 252 in degrees three to five.


## Clocks

[Channels and compilation](twentytwo/clocks.py) · [Real-ball bounds](twentytwo/clocks.sage) · [Transition and inversion certificates](../artifacts/campaign22/clocks.json)

Use [XI's positive clock](campaign11_rdic_fox.md#4-fox-h-gives-a-representation-test-and-an-inverse) at $u=1$, and the [pilot's definition of capacity](campaign22_pilot.md#4-a-shared-clock-changes-which-direction-ideal-wins). Replace $q^j$ by $L_1(jt)$ once for the whole product for a shared draw. For independent draws apply that replacement within each factor first. For partial sharing use a fair coin to select the shared or independent experiment before drawing the clocks. The quantity compared is demand divided by expected capacity. An operational wire must instead meet a hard allowance.

### An interval where a union wins

Take two copies of $(28,24,1)$. Write $F=1+23q+4q^2$, $G=q$, $q=e^{-tT_1}$. The four distinct ideal polynomials are $O=F^2$, $A=F(F+G)$, $B=(F+G)^2$ and $U=2A-O$. The last is the union of two arms with the intersection subtracted. One arm and its transpose have the same polynomial.

The complete winner on $20\le t\le100$ is $O$, then $U$, then $B$, allowing ties at the transitions. The two transition parameters are enclosed by **[26.031338167, 26.031338168]** and **[92.121620977, 92.121620978]**. Within $[28,29]$ the four ratios cross 12 at

| Ideal | Lower endpoint | Upper endpoint |
|---|---:|---:|
| $O$ | 28.382824852 | 28.382824853 |
| $A$ | 28.381557175 | 28.381557176 |
| $B$ | 28.381165853 | 28.381165854 |
| $U$ | 28.380375243 | 28.380375244 |

In particular on the whole closed interval $[28.380375244,28.381165853]$ only $U$ rounds to 13. At the original $t=28.381$ on all 45 types, the independent and half-shared laws each select the full box 45 times. Sharing selects it 39 times, the origin four times and the union for $(28,24,1)$ and $(28,24,2)$. Only the first union changes the rounded result. The archive also tabulates all hard allowances through four.

**Proof of coverage.** Write $a=\mathbb E(F/28)^2$, $b=\mathbb E[(F/28)q]$, $d=\mathbb E q^2$, where the square in $a$ is inside the expectation. These are normalized capacities on the four individual cells, counting $b$ twice. If $b\ge a$ then $d\ge 2b-a$ by the nonnegative square. Otherwise the union has lower normalized capacity than the origin and either arm. Adding the last cell helps precisely when $d$ is less than the union average. Thus it suffices to isolate the signs of $784(a-b)$ and $840d-\mathbb E U$. Their coefficient vectors are $(1,18,-107,72,16)$ and $(-1,-48,257,-192,-16)$ in increasing powers of $q$.

Set $x=\sqrt{3jt/4}$ for $j>0$. Integration by parts in the log kernel gives the real part of $\log(ix)+\gamma+e^{ix}E_1(ix)$ for $-\log L_1(jt)$, or equivalently
$$
 \log L_1(jt)=\cos x\,\mathrm{Ci}(x)+\sin x\,(\mathrm{Si}(x)-\pi/2)-\log x-\gamma .
$$
For example this follows by integrating $e^{-y}\log(y+ix)$ on the positive ray and subtracting the integral of $e^{-y}\log y$. Differentiate the displayed expression using $x'=x/(2t)$. The $1/x$ terms cancel. The 320-bit Arb calculation encloses each value and derivative at a subinterval midpoint. For coefficients $p_j$ the second derivative in absolute value is bounded by $\sum_{j>0}|p_j|/t_{\min}^2$ since $v^2e^{-v}\le1$ for $v\ge0$. Taylor's inequality then proves either a strict sign throughout or a fixed derivative sign. Bisect any remaining interval. This yields 41 and 51 accepted pieces respectively. Each function has one monotone piece with opposite endpoint signs. Bisection there gives the enclosures above. For the individual price thresholds, nonnegative coefficients and strictly decreasing $L_1$ give monotonicity directly. A separate [rational quadrature](frontier_pilot.py) checks the first four moments at the pilot point.

### Signed inversion, inclusion–exclusion and live storage

Use the [actual XII defect](campaign12_math.md#i1-a-polynomial-for-the-error)
$$
 \Delta(q)=2^{26}q^2(1-q)^3(1-q/16).
$$
A common draw gives $\mathbb E\Delta(q)$, and one independent draw per label gives $\Delta(\mathbb E q)$. This uses the labelled multilinear polynomial before restricting it to one variable. At $t=28.381$ the independent, half-shared and shared errors are approximately 628,207.318, 415,700.943 and 203,194.568. These are expected errors in union cardinality. The exact full-set error vanishes. The common law that exposed the direction gap suppresses the expected union error here.

To recover every hard tail of a degree-six polynomial use seven readings at scales $it$, $i=0,\ldots,6$, with $K_{ij}=L_1(ijt)$. Compute $T=JK^{-1}$ for $J_{ij}=[j\le i]$. The ball product $TK$ encloses $J$ with entrywise errors below $10^{-35}$. The induced maximum norm of $T$ is bounded above by **2,120,021,887,186.934029**. Thus absolute input errors at most $10^{-13}$ give output error below $1/2$ with the exact operator on these integral polynomials. By comparison exact geometric values at $q=i/6$ have amplification $41477/5$. The large clock amplification is relevant before deciding to discard coefficients in a fold.

The archive supplies moment intervals at scale $10^{33}$, signed weights at scale $10^{14}$ and all observations. Applying even these rounded intervals recovers every prefix on the defect, all four direction ideals and four Pascal rows. Use seven accumulators, the current observation, a product and the 49 stored weights. The streamed matrix product takes 49 interval multiplications, 42 additions and at most 58 interval slots, excluding input acquisition and inverse construction. The clock readout alone has substantially poorer conditioning than the equispaced control on this panel.

For rows 35, 49, 60 and 65 recover the binary valuation histograms from moments, leading log coefficients of the clock and the two sampled inverses independently. Position swaps at 4, 2, 1 and 2 respectively with position zero show that these readings lose labels. For signed Gamma products use the eleven XI cases and three new cases with reciprocal factors. Preserve the signed occurrence list, pole order and fixed logarithm branch. Cancel equal-slope inverse pairs before building the shared prefixes. Check every regular coefficient through degree six against exponentiation of the signed log series. Only four Gamma inputs and one branch input are prebuilt. Send complete outputs directly to the sink and evict a parent after its last use.

| Schedule | Convolutions | Multiplies | Adds | Peak rational coefficient slots |
|---|---:|---:|---:|---:|
| Direct | 53 | 5,954 | 3,924 | 232 |
| Shared prefixes | 37 | 3,730 | 2,180 | 299 |
| Cancellation then sharing | 20 | 2,000 | 1,004 | 292 |

## Phase

[Signed replay](twentytwo/phase.py) · [All transports and corners](../artifacts/campaign22/phase.json) · [Reason for the positive restrictions](campaign22_research.md#3-recovering-a-signed-correlation-from-positive-restrictions)

This finite experiment uses the paired positive tests from the study of the elliptic RH manuscript. The input is the [sixteen-chart digit example](campaign22_pilot.md#a-degree-three-obstruction-on-sixteen-complete-charts) at centre 1,282,529. Independently rebuild all 65,536 subset errors from the original observations. After inserting $ABC$ in each block, preinsert the fourth slot in block $i$ and vary the four remaining insertion bits $S$. Divide by $2^{25}$. Each resulting table $u_i$ is the Walsh character on the other three bits. Each has zero mean. Both $2+u_i$ and $2-u_i$ are strictly positive with total 32. Testing all fifteen nonempty characters recovers exactly the expected signed table.

Let $P$ rotate the four labels one place. The second system keeps $P,P^3$ but conjugates $P^2$ by the swap of labels zero and one. Both systems have traces $(16,2,4,2)$ on subsets, and their inverse relations still hold. The second system fails the composition law. With the common clock at $t=28.381$, define a bilinear reading for ideal polynomial $H$ and permutation $R$ by
$$
 B_H(f,g;R)=\sum_{S\subseteq[4]}
 f(S)g(RS)\frac{[z^{|S|}]H}{\binom4{|S|}H(1)}L_1(|S|t).
$$
At constant inputs one, this is the normalized capacity, minimized by $U$. Freeze that ideal. For every $i,j$ and power $k$, use $R=P^k$ and evaluate all four sign choices. The average of the four readings is $4B_H(1,1;R)$. Weighting by the product of the signs before averaging gives $B_H(u_i,u_j;R)$ exactly. Check both identities as polynomials before evaluating the clock, plus $B_H(f,g;R)=B_H(g,f;R^{-1})$. Reassigning the transport changes eight of the 64 direct signed readings. All eight use power two.

If each positive reading chooses its own least normalized cost, **all 64** corner averages with sign weights differ from their direct signed value, in each system. For $i=j=k=0$ the four minimizing polynomials are $B,U,U,O$ in order $++,+-,-+,--$. The direct signed reading is about 0.083332464 and switching lowers it by about 0.000125428. The tests certify each switch with disjoint intervals. The archive's `observed` and `switched` vectors are unnormalized signed sums. Divide by four times the recorded common denominator before reading the clock.

Finally take the three positive-sign regions for $u_0,u_1,u_2$. Exactly $2,6,6,2$ masks belong to zero through three regions. The term missed by subtracting pair intersections alone is $(141288+6781824q^3)/118681920$ before clock evaluation. Direct union and signed inclusion–exclusion agree coefficient by coefficient after adding that one shared term. All conclusions concern this finite positive restriction model.


## Walsh

[Replays and score enumeration](twentytwo/walsh.py) · [Omission scan](twentytwo/walsh.cpp) · [Scores, controls and circuits](../artifacts/campaign22/walsh.json)

**The minimum stays 56 core operations with three raw roots and one optional dependent update or two-parent sum.** Use the [XXI library](campaign21.md#d-four-independent-early-walsh-gates) of 242 raw producers, 350,457 boundaries and two independent suffixes. Keep the [XIX signed crossing rules](campaign19_walsh.md). Each new root is a mixed gate with a nonzero signed raw name on each arm. Allow one further mixed gate to add a signed raw name to one root, or combine two roots by a signed sum or difference. Both components must remain nonzero. Keep the old alternatives through three gates and the independent four-root construction. This does not cover two successive dependent changes at four gates or a crossing with two mixed parents.

Both extensions have a live ordered replay. The update example spends 59 core operations. For the two-parent optimum take $X_1+Y_1$, $X_1-Y_1$, $X_2+Y_2$, then subtract the first from the third. The difference executes the first operation of producer 241 on the plus suffix. The live core uses 54 additions and two halvings. In both replays sixteen explicit final scales restore the ordered unnormalized transform. A second interpreter recomputes every coefficient over the rationals.

### Two suffixes share each mixed gate

Let the short tail have score $x$ on one producer and $y$ on the other, including **all** raw work on that arm. Its crossings are included at one gate each. If the long tail costs $\delta$ more, its scores are $x+\delta,y+\delta$. Let $M$ be the number of early gates earning a direct crossing credit. A program of price at most 55 requires
$$
 x+y+\delta\le51+M .
$$
A required name absent up to sign from a live raw arm is an omission on that arm. Its matching mixed gate has the name on the opposite component. On the missing arm the name is therefore a sum of at most two signed raw terms, except possibly one name per suffix that can use three via the dependent gate. On a given arm one mixed gate can serve at most one omitted name per suffix. If used in both, it must supply both signs of that same name from the same component.

The following bounds hold for each individual score $x$. For $k$ omissions, $x\ge28-k$. At score at most 26 no one gate can cover both signs of a short omission. Here are the checks.

* For zero, one and two omissions use [XIX](campaign19_walsh.md#finite-bounds), in particular the two-vs-three supply bound 26. The two-sign exclusions use XIX scans 3, 4 and 8. A single omission already costs 27.
* For three omissions, allow supplies of lengths 3, 2 and 2 in any order. The new minimum is 25. Both signs from one raw parent, from one two-term parent, or from a direct match and a live double all require at least 27.
* In the update case the unchanged component of the two related gates is duplicated. One arm can miss only three distinct names. On the other all supplies have length at most two, and [XXI](campaign21.md#d-four-independent-early-walsh-gates) gives 24 and 27 for four omissions without and with a two-sign requirement.
* In the sum case four distinct omissions must include a related triple $V,W,T$ with $V+W=T$ up to signs. The only possible three-term supply belongs to this triple. No score through 26 survives, even before imposing the two-sign condition.

Let $N$ count available mixed parents on one arm, including duplicates. If $x\le26$, the two suffixes together need at least $(28-x)+(28-x-\delta)$ different parents. A negative summand only weakens the bound. Therefore
$$
 x\ge28-N,\qquad 2x+\delta\ge56-N .
$$
For $x\ge27$ these inequalities hold automatically at the values $N\ge2$ used below.

A credit on a root unused by the dependent gate can be removed along with that gate's credit. The root's name is raw on both sides. Use ordinary crossings for all its uses and apply the [three-gate result](campaign20_walsh.md). Thus credits need only be considered on the dependent gate and its own parents.

**Update.** Write the related gates as $(A,v),(A+h,v)$. A credit on the first makes $v$ live on both arms and removes two candidates on the first arm. A credit on either makes that gate's first component live on the second arm. If the two credit indicators are $r,d$ then $N_X=4-2r$, $N_Y=4-r-d$ are upper bounds. Adding the two score inequalities excludes all four choices under the budget.

**Sum.** If $r$ of the two parents earn credits then $N_X,N_Y\le4-r$. Without a credit on the sum the budget fails immediately. With that credit the inequalities force equality, so $x=y$. The only possibilities for $(x,\delta)$ are $(24,4),(25,2),(26,0)$ when $r=0$, $(25,3),(26,1)$ when $r=1$, and $(26,2),(27,0)$ when $r=2$. The short score 24 has already been excluded for four omissions.

Both arms must use every remaining candidate once across the two tails. At $x\le26$ this follows from equality in the two-sign count. For $(27,0)$ there are only two candidates, the sum and the independent root. Each suffix must miss at least one of their names. Reusing the root requires both signs from a raw parent. Reusing the credited sum requires a live double of its name, which itself is a sum of two raws. Both are excluded even at 27 by the one-omission bounds and XIX scans 3 and 4 for two omissions. In particular the sum's name $T$ must be missing on both arms in every surviving case.

1. **No credited parent.** Normalize the sum's crossing sign to plus. Write the two roots as $(A,V),(B,W)$ with $A+B=V+W=T$. The three missed names $V,W,T$ are distinct up to sign. A repetition forces zero or leaves a name and a double. The repeated name must be required on both suffixes to consume both parents, and no suffix contains both a name and its double by [XX](campaign20_walsh.md). The same holds for $A,B,T$. In particular $A,B$ are distinct and live on the first arm. Some suffix contains two of the three omissions assigned to the related gates, and for unequal tails the short suffix does. All three in the same suffix are excluded by XX row 2. If the suffix contains $V,W$ its corrections require $A+V,B+W$ up to signs. If it contains $T,V$ they require $A-V,B+W$ with the other crossing on the opposite sign. Enumerate both relative signs and every possible signed raw $A$, then obtain $B$ by subtraction. A third omission in that suffix uses the independent root. New rows 12 and 13 exclude the needed scores 26 and 25.
2. **One credited parent.** Write $T=A+W$ with the credited root's second component $A$. Its first is $\pm A$. The other root's first component is $W$ or $T+A$. The first case would make $W$ live. In the second, correcting $W$ requires $2A$ or $2T$ up to sign. The degenerate $|W|=|T|$ in signed-name notation forces $A=0$ or $A=2T$. The latter makes the remaining raw component equal to $-T$ or $3T$, either live or outside the library. Therefore one of the omissions must have a two-term supply using a double of a library name. Rows 9 and 10 exclude the respective short scores 25 with three omissions and 26 with two. If $W$ is only on the long suffix it is a single omission at 27, excluded by XX row 5.
3. **Two credited parents.** Both must have the sum's sign because a mismatch of just one would force a zero component. Thus both raw parents are required on the same boundary as $T$. A single omission there at 27 fails XX row 3. Two at 26 fail row 11.

### Scan conventions and negative controls

Import the raw parser and signed supply tables from [XIX](nineteen/walsh.cpp). Twice the actual coefficient vector is packed in balanced radix 17. Magnitude at most two per coordinate of a name leaves all tested signed identities unambiguous. For each of 170,288 interfaces keep only its least tail price. A larger tail cannot lower a projected score at fixed required names. This leaves 168,736 at score cutoff 26. Charge the union of each producer's dependency masks. Reject an alleged omission already computed in that union. At a fixed supply type discard a strict superset of another dependency mask. Any future union still costs at least as much and cannot restore an omission. This reduces 600,361 distinct supply masks summed across lists to 98,008. With and without this pruning on producers 0, 160, 211 and 241 all score minima agree.

Each `scores` row gives minimum, surviving assignments, visits to the last filter, branch requests and a first witness. Sentinel 99 means none at the cutoff. The exposed counts measure the search, with multiple possible supplies for a single boundary.

| Index | Condition | Result |
|---|---|---|
| 0 | Three omissions, supplies 3, 2, 2 | 25 |
| 1–3 | As above with both signs by raw, sum, or direct plus double | At least 27 |
| 4–8 | Four omissions with a related triple, including sign controls | At least 27 |
| 9–10 | Three or two omissions, all two-term, one includes a live double | At least 26 or 27 respectively |
| 11 | Two omissions, one from two required live names | At least 27 |
| 12–13 | Two related omissions with shared signed parents, alone or with a third | At least 27 or 26 respectively |
| 14 | Uncoupled supplies of two related omissions and the third name | 26 |
| 15 | Three related omissions together, control for XX row 2 | None entered after earlier filters |

Rows 9 and 13 start only when fixed cost is at most 25. Rows 12 and 13 test 33,084 and 938,046 signed parent choices before the final correction check. Row 14 retains four relaxed assignments at cost 26. Thus the compatible signs of the actual parents matter even after the projected term counts and raw costs are supplied. The independent Python checks reconstruct a projected witness for rows 0 and 14 directly from the eight-coordinate raw vectors.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

* **Wires and inclusion–exclusion.** The two section inequalities isolate opposite changes of sign. The shared clock shows why testing only boxes can miss a union even after averaging. Next, try five free positions with unequal nullities and bound each section together with its compulsory lower faces. Seek a matching four-position example with common nullity. Conversely test whether three-band corrections on the actual chart tables change the optimal shape under the same signed combination.
* **Clocks and recovery.** The exact bounded-allowance graft rule fails to supply every clock reading because an unbounded draw can use omitted degrees. The signed clock inverse recovers the hard prefixes with large amplification. Next compare choices of the seven scales by a certified operator norm, then use the fourteen-copy gap as a decision test. Return a certified price from noisy readings or two admissible profiles with conflicting cuts. Continue the rational six-mode search outside the certified rectangle and try thicker third-row patches around the least stable predictors.
* **Phase, Jones and Walsh.** A separate best witness per sign changes all 64 tested readings. The Walsh search gives the reverse test of this principle. Enforcing a common signed parent rules out a price still permitted by independent supply counts. Next allow a second dependent update in the four-gate model. Compare a fixed signed schedule with sign-specific optimization on Jones batches and Walsh boundaries. Charge for the signs and parent identifiers needed to replay the same optimum.

## Reproduction

Run at repository root with the archived campaigns through XXI, Python 3.11 or later, a C++17 compiler and SageMath with Arb. The interval worker uses `sage -c` and was checked with SageMath 10.9. The phase replay reads the new clock panel. Each timing file is a local observation.

~~~sh
out=$(mktemp -d)
for panel in wires recovery fox clocks phase walsh
do
  python -B -m composition.campaign22 "$panel" --inputs "$out" \
    --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
  cmp "$out/$panel.json" "artifacts/campaign22/$panel.json" || exit 1
done
python -B -m unittest -v test_composition22_math
~~~
