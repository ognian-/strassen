# Campaign XXIV · Recovering a common map

20 December 2026 · [Protocol](twentyfour/protocol_math.md) · [Register](campaign24_plan.md) · [Independent checks](../test_composition24_math.py)

Two fine block charts give **identical readings at every clock and equal individual prices**. At allowance one each chart needs four states. One separate decoder for both needs six or seven, depending on the last axis. The question of a common choice also changes the interpretation of the signed Jones and Walsh measurements. A fixed reference can have nonzero signed error even when the new four corners have a common optimum.

## Wires

[Search](twentyfour/wires.cpp) · [Verification](twentyfour/wires.py) · [Shapes, flow and interval counts](../artifacts/campaign24/wires.json) · [Previous conventions](campaign23_math.md#wires)

### An obstruction involving five coordinates

Use $n=b=15$. The fixed sizes are $7,8,11,16,23,23,36,36,36,36$, with ranks $\min(c,26)$ and no coloops. The other five types are all $(c,r,k)=(18,17,1)$. Write $P$ for the product of the fixed factors $1+(r-1)z+(c-r)z^2$ and $F=1+16z+z^2$. The downward closed set of masks $0,1,2,4,8,16$ has polynomial $P(F^5+5zF^4)$. Its value at one is 21,143,857,654,314,565,632. The prefix through degree fifteen is 10,571,927,897,831,438,087. **The excess at price two is 1,858,651,689,458.**

Of 7,580 nonempty ideals, 56 exceed the price. None of the 1,182 factoring off a coordinate does. Here a factor either forces its bit off or extends a smaller ideal freely in that bit. A separate flow on the actual direction partitions verifies price three. The first example is unique at its length within the directed search. The earlier three- and four-position controls at fourteen copies still pass.

Take five cyclic parts $(18,17)$ with all 1,287 sorted positive coloop vectors through nine per part. Take up to eleven fixed parts from the same 33 types as XXIII. Put
$$
 e_j=P(1)18^{5-j}-2\sum_{d=0}^{n}[z^d]PF^{5-j}z^j .
$$
For a positive excess on the specified ideal with every factored comparison passing, require $e_0\le0$, $e_1>0$, $e_0+45e_1>0$. Also $e_2<0$ because the free extension of a four-singleton ideal adds just pairs. After normalizing by fixed demand, degrees on a fixed factor increase in stochastic order along the size list. Convolution preserves the order. The smallest remaining suffix bounds $e_0$ from below and the largest bounds $e_0+45e_1$ from above after the same normalization. This permits skipping entire branches, retaining their binomial multiplicities. At a leaf test the four largest singleton weights first, then all factored ideals. The full cube has mass at most $36^{16}$, well within signed 128-bit arithmetic.

Of 7,669,339,132 fixed multisets, the search visits 38,477,702 leaves. Seventeen fixed multisets at length fifteen and 670 at sixteen pass the first three scalar checks. No shorter one passes. There are 1 and 520 successes including coloop choices. For **each** success Python checks every ideal and runs the flow. The archive gives full cell counts, masks with positive excess, shapes and flow for the first at each length. Other rows give search index, number of violating ideals, displayed ideal excess and price. Minimality is restricted to this price, ideal template, allowance and size menu.

### Six mixed positions

For arbitrary nonnegative log-concave $P$ supported on a contiguous interval beginning at zero and the 45 free types of XXI, **strict improvement over every factored ideal at six free positions requires equal cyclic nullities**. This applies before and after rounding up.

Suppose demand less $s$ times capacity is positive on the chosen ideal and nonpositive on all factored ideals. For any cut coordinate the sections $L\supset R$ have $R$ nonempty and proper. Write $A_0,B_0$ for the two additive excesses. Comparing with the fixed-off $L$, freely extended $R$ and freely extended $L$ yields
$$
 B_0(R)>0>A_0(R),\qquad A_0(L\setminus R)>0>B_0(L\setminus R).
$$
For the five other positions write $Q$ for the product of their cyclic factors, replacing each chosen coloop factor by $z$ with its multiplier kept separately. Up to that multiplier and $s>0$, the difference $B_0/k_i-A_0/c_i$ at a mask is $[z^b]P Q(1-d_i z)$, by the identity $F_i-c_i z=(1-z)(1-d_i z)$ for nullity $d_i=c_i-r_i$. Thus at the smallest nullity a nonzero mask has negative sign. At the largest, the sum on $R$ has positive sign.

There are 12 distinct pairs $(d,r-1)$ and 12,254 mixed multisets of six. In each, write the coefficients of $Q(1-d_i z)$ as $A,B,\ldots,L'$ in increasing order ($L'$ denotes the coefficient at eleven). For the smallest nullity exclude mask zero, for the largest exclude mask 31. Direct multiplication checks $A,\ldots,E\ge0$ and $G,\ldots,L'\le0$ on these lists. With $p_j=[z^j]P$ extended by zeros, $p_{b-5}=0$ would permit only one sign. Otherwise let $t,x,y,z,w$ denote successive ratios $p_j/p_{j-1}$ for $j=b-5,\ldots,b-1$. Use $+\infty$ at the left endpoint and zeros beyond the right. Then $t\ge x\ge y\ge z\ge w\ge0$. After dividing by $p_{b-5}$, log concavity gives the bounds
$$
\begin{aligned}
 L_*&=(Dy+E)x+F+G/t+H/t^2+I/t^3+J/t^4+K/t^5+L'/t^6,\\
 U_*&=((((Aw+B)w+C)z+D)y+E)x+F+G/t .
\end{aligned}
$$
For the lower bound discard the first three nonnegative terms and bound every earlier inverse ratio by $1/t$. For the upper bound replace the next ratio by $w$ and discard nonpositive terms beyond $G$.

Both bounds increase weakly with each variable. The smallest-nullity lower tests all pass at $(64,0,0,0,0)$ and above. Recursively bisect the ordered part of the closed cube of side 64. Keep children with ordered lower corners, including shared boundaries. At a lower corner with $t>0$ accept if all 31 lower tests are nonnegative. At an upper corner accept if
$$
 U_*(0)+\sum_{j=1}^{30}m_j\max(0,U_*(j))\le0 .
$$
Here $m_j$ is the product of the largest allowed multipliers for that mask. The origin belongs to $R$ and the top mask cannot. This upper test therefore excludes every positive sum on $R$. Exact integers after clearing denominators close all boxes by side $1/64$, with 412,674 lower and 64,104 upper acceptances. The independent test also convolves binomial examples directly. The six-position equal-nullity case remains open.


## Wire recovery

[Constructor](twentyfour/recovery.py) · [Address charts and map coefficients](../artifacts/campaign24/recovery.json) · [Labelled convention](campaign23_math.md#wire-recovery)

Keep one $XY$ wire, a single scalar $7^b$ and arbitrary untouched external records, one per direction word. A chart assigns a physical block label to each direction at $X$. The output is marked by the actual direction. For a common decoder the same local maps must hold for every admissible chart. Retain the equations separately by external record. This hypothesis is essential.

On the first six-by-six grid use nine two-by-two tiles. The two fine slots are the two horizontal pairs of a tile, with their order either fixed or all swapped. In a coarse chart slot zero contains the tile and slot one is empty. Use the XXIII three-point middle blocks and either five- or six-point last triangles. The additional point at six previously occupied its own singleton slot. Keep empty slots so all charts use the same physical address spaces. The archive retains all six assignments. The earlier, differently tiled two-point XXIII grafts are rerun as controls.

| Largest word | Histogram of zero-level row costs | Separate prices at $b=0,1,2,3$ | Fused prices |
|---|---|---|---|
| $2\times3\times5$ | 1, 7, 14, 8 | 30, 4, 2, 1 | 30, 2, 2, 1 |
| $2\times3\times6$ | 1, 8, 17, 10 | 36, 4, 2, 1 | 36, 2, 2, 1 |
| $4\times3\times5$ | 1, 9, 26, 24 | 60, 6, 2, 1 | 60, 2, 2, 1 |
| $4\times3\times6$ | 1, 10, 31, 30 | 72, 7, 2, 1 | 72, 2, 2, 1 |

**A common minimum for every observation class.** Every class contains both orientations of any compatible fine chart. If $n$ is its largest last size, take the coarse $4\times3\times n$ row. This is the exact common cost, also for every union of classes. To attain it, send each first physical slot to the tile's even address. At six, send the old last singleton into the enlarged triangle. The untouched record and direction determine the desired mark. The block projection depends only on the address and the chosen coarse size. The archive lists the induced inclusions at each address for all 15 nonempty unions. For a lower bound use the single physical address triple $(0,0,0)$. Across the admissible charts it receives every one of the $12n$ direction words in the coarse block, including both halves even when no coarse chart is present. Select each record separately. A common map satisfies all the corresponding equations together by linearity.

In local coordinates the first rectangular row indices are $(0,0),(0,1),(1,0),(1,1)$, truncated at two or four. Use XXIII's triangles on the other axes. Newton evaluation at a point $u$ is the product of $\binom{u_j}{a_j}$ over all six coordinates of the three letters. Translations and reflections in either direction lower orders coordinatewise. Integral finite differences preserve the weighted row maps, with out-of-chart rows vanishing on downward closed point sets. The rectangular expansion is checked on the actual tiles. As in [XXII](campaign22_math.md#wire-recovery), a row $a$ at level $h$ has exponent $w(a,h)=\sum_i\lceil(\deg a_i+h_i)/6\rceil$.

Contract the all-zero target level and reduce modulo $7^{b+1}$. On one address an arbitrary pullback through $Z$ has at most the prefix through $b$ of
$$
 (1+(m-1)z)(1+2z)(1+(n-1)z)
$$
generators per state. Indeed every source row costs at least its level-zero weight. The contracted target requires $3mn$ generators, and subgroups and quotients cannot increase this generator count for finite abelian 7-groups. Rounding up gives the separate prices. The constructor partitions the columns into independent colour classes, chooses integral row inverses by unit pivots and uses the same classes at all levels. The inequality $w(a,h)\le w(a,0)+|\mathrm{supp}(h)|$ ensures every required power is integral. Matrix products are checked under both associations and swapping the last two axes.

At fusion and $b=0$ the single surviving source slot still gives the lower bound. One state cannot suffice for $b=1,2$. On one fixed chart isolate each record. Rank 216 on its rational level space forces $X$ to send that space entirely to its own marked target. Alternate the source at any fixed level over two choices at each of the three letters. The result is divisible by $7^3$, since every row of cost below three omits at least one letter. Project after $X$ to a corner mark. Only one term survives, and applying its integral fused map still gives a multiple of $7^3$. The target zero level contradicts this. At $b=2,3$ use the separate construction.

At $b=1$ the fused decoder uses two states. For output zero, independently partition the direction words among the sixteen input levels having at most one nonzero entry, using state zero. Each level has its own cost-one row set. Use the exchange graph for these column matroids and check integral row inverses. At size 72 the assigned group sizes in level order are
$$
 11,6,6,6,6,3,3,3,3,3,3,4,4,4,4,3 .
$$
For the fifteen outputs with one positive index, split the first ten by middle letter and the last five by first letter. Use distinct slots with input level zero on the split axis, the other two positive, and indices on the first and last axes below five. Interpolation on the two unsplit axes then costs at most two. The remaining 200 outputs each use a fresh slot with first and last indices below five. Full interpolation costs at most three. For every inverse entry $c$ the multiplier at $X$ is $c\,7^{b+|\mathrm{supp}(y)|-w(a,h)}$ for output level $y$. This covers all 15,552 coefficients of the largest block once. At that size the fused decoder uses 266 slots and 140,736 nonzero coefficients versus 78,624 coefficients in the separate construction at one. These counts exclude basis changes. The independent test checks every bank entry and every active level.

## Clocks

[Verifier](twentyfour/clocks.py) · [Events and certified minors](../artifacts/campaign24/clocks.json)

Use the [XXIII before-graft grid](campaign23_math.md#clocks) at $0,1/1024,1/64,1/4,4,64,1024$. Read the histogram $h$ of the distinguished block as $Kh/\sum h_j$ with the certified seven-column kernel, zero-padding after degree three. For any proposed subset of the four observation classes the least common error radius in maximum norm is half the largest coordinate spread. The midpoint of the extreme readings works coordinatewise. Evaluate all endpoints outwards and all 15 subsets. A map ambiguity here means that a common map costs more than the maximum individual optimum. When individual prices differ the common map can still attain the maximum.

* At radius **zero**, the two orientations at last size five both cost four at separate allowance one. The common optimum is six. At size six it is seven. Likewise at allowance zero the separate and fused minima double. No more clock times of this same histogram can distinguish the flip.
* The first histogram change and first price changes, separate and fused at zero and separate at one, all occur between the two coarse sizes. The radius is approximately **0.0017442034092345446**, with archive interval width $3\cdot10^{-54}$. Other individual prices are constant over the menu. Fused allowance one admits one common two-state decoder even with no chart information.
* The two XXIII unrestricted histogram examples still switch price three to two inside their original error boxes. Each keeps total mass. Their membership in the six-chart menu is not assumed.

### Entrywise reciprocal test

For the seven-letter control use the constant matrix and $A_{ij}=1+ij$ with indices zero through six. Clearing denominators by one common multiple, the ranks of the constant matrix, $A$ and its entrywise reciprocal are $1,2,7$. At a single split, matrix rank is exactly the least number of separated summands over the chosen field. The [Eto assessment](campaign24_eto.md) motivates checking this cost on actual observations.

The kernel and its entrywise reciprocal both have rank seven. The seven-by-four observed matrix has rank three and **its reciprocal has rank four**. Every observation polynomial contains $1+2z$, giving the rank-three upper bound even after normalization. For all four lower bounds the archive gives minors with interval determinants separated from zero. The verifier expands every signed permutation product after outward reciprocal division. These are ranks at this split. They do not give general circuit lower bounds.


## Fox H

[Predictors, lines and elimination](twentyfour/fox.py) · [Pencils and modular certificates](../artifacts/campaign24/fox.json)

Select the intervals attaining the least certified perturbation limit of each kind on each [XXIII real chain](campaign23_math.md#fox-h). This gives two left endpoints on the positive chain, 58221 and 60027, and one on the opposite chain, 22498, selected twice. Use primitive integer versions of factors one, three and two at each starting predictor. They span a three-dimensional space $H\subset V$ with $\dim V=6$. Treat each plane separately.

**Within any one of these three projective planes, equality of $M_0,M_1$ implies equality of the products over the complex numbers.** Each compared product has at least one factor in $H$. The other factor is unrestricted. This covers the two intersecting parameter lines through the first basis point and all irrational projective parameters on the plane. Comparing points on distinct planes remains open. The conclusion is consistent with the earlier real collisions because the third factor in the plane construction comes from a rational predictor and the corrected real factors may leave the plane.

### A finite certificate for all lines

Write $HV\subset\operatorname{Sym}^2 V$ for the span of products of a vector of $H$ and any vector of $V$. Extend the three basis vectors of $H$ by three standard unit vectors to a basis of $V$. The 15 monomials with first index below three and second at least the first form a basis for $HV$ (zero-based). The 13 observations restricted here have rank 13. Their two-dimensional kernel gives a pencil of quadrics with homogeneous parameters $(s,t)$. Write its coefficients as $A_{ij}$ on $H^2$ for $i\le j$ and a three-by-three matrix $B$ of coefficients on the mixed monomials.

A nonzero difference of products with equal readings must belong to $LV$ for the at most two-dimensional span of the chosen first factors, extended if necessary to a two-dimensional $L\subset H$. Passing to the symmetric square of $V/L$ annihilates this quadric. Hence for a nonzero normal $n$ of $L$,
$$
 n^\top B=0,\qquad \sum_{i\le j} A_{ij}n_i n_j=0 .
$$
Let $u$ be the cross product of the first two columns of $B$. The cubic $\det B$ and the quintic $\sum A_{ij}u_i u_j$ then both vanish. This remains necessary if $u=0$. The ordinary monomial coefficients already include both cross terms.

For the three planes in order, primes **11, 11, 13** give basis and pivot minors invertible modulo the prime and an invertible eight-by-eight Sylvester matrix for the cubic and quintic. Fix the same unit extensions and pivots over the rationals. All divisions have denominators prime to the indicated prime, so the Sylvester determinant is nonzero over the rationals. A common homogeneous zero would annihilate every degree-seven multiple used in its rows, contradicting invertibility even over the complex numbers. This also handles the parameter at infinity. The direct test recovers both forms by evaluation and checks the Euclidean gcd plus the point at infinity.

### Separate controls

For distinct projective points $u,v$ the concatenated measurement on partners has the commutation relation $(v,-u)$. The theorem gives rank eleven, and rank six for the single partner map when the points coincide. The archived same-point and three basis-line controls agree. Rank on a line is unchanged by replacing its generating pair by any other basis. Over each prime field from 11 through 47, enumerate all $p^2+p+1$ two-row echelon bases. Across 32,103 lines there are five rank-ten reductions at primes 47, 19, 29, 23 and 31. Every recorded integer lift has rank eleven. These isolated lifts check the modular anomalies. The Sylvester certificate supplies the full-family result. The seven-mode minor control still gives 50, 125 and 252 in degrees three to five.

## Phase

[Parameter sweep](twentyfour/phase.py) · [Order oracle](twentyfour/phase.cpp) · [All faces, minimizing schedules and roots](../artifacts/campaign24/phase.json)

Use the [XXIII calibration](campaign23_math.md#phase) at seed 23023 and intervention 3 on 48 records. Record $j$ has impulse label $m=j\bmod16$. Take the initial window and retain the first compatible pair $(2,2)$ in the shifted window as a positive control. Use XXIII's 56 hidden Walsh changes and the original six programs for that comparison. For a clock draw $0\le q\le1$ put $x=\mathbb E q$, $y=\mathbb E q^2$. The impulse multiplier is 1, $x$ or $y$ according as its Hamming weight is 0, 1 or at least 2. Thus only these two moments enter. Use the enclosing triangle $0\le y\le x\le1$, $y\ge2x-1$. Its part below $y=x^2$ is a relaxation. Deterministic clocks lie on the parabola.

Let $p$ be the minimum base cost. At each pair $(a,b)$ of nonzero characters multiply the impulses also by $(2+s\chi_a)(2+t\chi_b)$ for the four signs $s,t=\pm1$ and minimize, obtaining $p_{st}$. Define
$$
 g=16p-\sum_{s,t}p_{st},\qquad 4D=\sum_{s,t}st\,(p_{st}-p_{st}^{\rm ref}) .
$$
The reference is the first base optimum at $(1,1)$ in the given window or the first Walsh chain. Since the four multipliers sum to sixteen, $g\ge0$. At equality **every** current base optimizer works at all four corners, by summing four nonnegative losses. Any common optimizer conversely has to attain the base price. $D$ tests the signed response against the original fixed choice. It can differ from zero at a common optimum.

### All schedules and boundary ties

At each of the $2^{14}$ subset states form the 16 label charges for every unused Jones test, using the original group costs. Backward dynamic programming at a rational point gives the optimal cost, the number of schedules and the mask of **all** optimal next indices at every reachable state. The direction of each edge strictly increases subset size. A second recursion checks the counts and direct record execution verifies every returned canonical order. Numerators of homogeneous query coordinates are below $2^{85}$. Individual edge charges per class are below $2^{26}$. With 14 tests, 16 labels and corner weights at most nine, signed 128-bit comparisons suffice. Counts never exceed $14!$.

Each schedule has affine price. Start with minimizers at the triangle vertices. For each known plane clip its cell by every competing affine inequality and ask the oracle at all resulting vertices. Insert newly found planes and repeat. When no vertex is lower, no undiscovered affine price can be lower on any cell, by convex combination. Refine the base and four corner decompositions together. On each face query an interior point obtained by adding positive homogeneous coordinates of its vertices. If another affine price ties there, its nonnegative difference on that face vanishes everywhere on the face. Thus the optimizer sets recovered at these points are exact on each relative interior, including edges and vertices. The tests independently intersect all five path graphs at every face.

| Window and pair | Vertices | All relatively open faces | Faces admitting a common order | Deterministic events including endpoints |
|---|---:|---:|---:|---:|
| Initial 1,9 | 211 | 777 | 1 | 27 |
| Initial 2,8 | 218 | 797 | 1 | 28 |
| Initial 1,1 | 113 | 399 | 1 | 16 |
| Initial 2,2 | 103 | 361 | 10 | 17 |
| Shifted 2,2 | 20 | 69 | 18 | 8 |

The three single common faces are just the origin. For $(2,2)$ in the initial window the deterministic clocks admit a common order at zero and throughout one closed interval. Its endpoints are the larger roots of $86318q^2-21341q-14544$ and $13347q^2-10778q+386$ respectively. **All seven sampled clocks miss this interval and the origin.** In the shifted window the common set on the parabola is zero and the interval from the larger root of $44444q^2+21001q-34389$ through one. All sampled clocks except time four admit a common order. For each nonzero sample the certified rectangle for columns one and two of $K$ lies strictly inside one cell. Time zero is the exact vertex $(1,1)$.

For Walsh only impulse labels $0,1,8,9$ can change after subtracting the first chain. For 24 pairs the restricted character indices are $(0,8)$ or the reverse. All share a deterministic optimizer precisely for $0\le q\le1/3$. For the other 32 the indices are $(1,9)$ or the reverse, and the threshold is the smaller root of $3q^2-15q+2$. Both thresholds include ties. On the sampled clocks the former group has a common optimizer at times 4, 64 and 1024, the latter at 64 and 1024. Yet $D\le -(1-x)$ on the whole triangle for all 56 pairs, checked at every cell vertex. At $(1,1)$ all 56 give $D=0$ and have no common optimizer. The new common intervals and the old signed-error condition answer different questions.

In the archive a vertex is $(d,dx,dy)$. Each face lists vertex indices, five tie identifiers, a common-choice flag and the three coefficients of each of $g,4D$ in order $1,x,y$. A Jones tie entry gives count, canonical order index and alternating subset and outgoing masks. A Walsh tie is a six-bit mask. Curve entries list a root as constant, linear, quadratic and branch sign, then face and signed-error sign there, followed when present by the face and sign up to the next root. Rational roots have zero quadratic and branch. All intersections with face boundaries and all interior signed zeros on the parabola are included. Roots use exact integer discriminants and disjoint rational intervals of precision 200 binary places.


## Walsh

[Programs and model list](twentyfour/walsh.py) · [Two-suffix exhaustion](twentyfour/walsh.cpp) · [Counts and ordered circuits](../artifacts/campaign24/walsh.json)

### Two updates attain 56

Keep [XII's producer library](twelve/walsh.py), free signs, two independently chosen suffixes and sixteen explicit final scale restorations. Write $X_i,Y_i$ for the eight inputs on each arm. Form in this order
$$
 A=X_1+Y_1,\qquad B=X_1-Y_1,\qquad P=A-X_2,\qquad Q=P-Y_2 .
$$
Use producer 241 on both suffixes. On the plus side $-Q$ is its first difference and $A$ is the first raw crossing. Use the other six ordinary crossings for indices three through eight. On the minus side use $B$ and the remaining seven ordinary crossings. There are four early mixed additions, thirteen ordinary crossings and $19+20$ remaining producer operations. This is **56 core operations with exactly two updates**, including two internal halvings. Sixteen doubles restore the unnormalized ordered outputs. The independent replay checks every input coefficient and every output order. Two further live examples combine an updated parent with the other root or its own root and cost 59 and 63 respectively.

### Correcting an earlier projection

The [XIX one-correction rule](campaign19_walsh.md) allows a crossing to use one mixed result and one signed raw value. In projecting the rule to one arm, XIX and several later arguments required a missing name to occur on the opposite mixed component. This implication can fail once a component is itself a sum.

In the same 56 program, charge the fourth operation as a crossing. The name $X_1-X_2$ is absent on the raw first arm. The gate $P$ has this name on its **first** component, while the other component is $Y_1$. Correcting by $-Y_2$ produces the crossing. Thus two roots and just one early update also give an optimum when the last operation is charged at the crossing. The issue concerns a real minimizing schedule. The search below includes both choices of correction arm and reruns the inherited templates. It supersedes the earlier one-sided projection as a justification of the lower bound.

### Library and budget

Use at most four early mixed gates with both components nonzero. A root is one signed raw form from each live producer. A raw update adds a signed live form to one component. A mixed sum uses the signed sum or difference of the two indicated gates. At a boundary use the ordinary pair, one mixed result with a single raw correction on either side, or a direct matching mixed result. A direct match saves one crossing. Each early gate can earn at most one such credit. The table covers the union below up to swapping arms, ordering roots and freely choosing signs. Letters in the components denote signed raw forms. For the first eight rows start with $(A,v),(B,w),(P=A+h,v)$.

| Index | Fourth gate or independent template |
|---|---|
| 0 | $(P+k,v)$ |
| 1 | $(A+k,v)$ |
| 2 | $(B+k,w)$ |
| 3 | $(B,w+k)$ |
| 4 | $(A,v+k)$ |
| 5 | $(P,v+k)$ |
| 6 | $(P,v)\pm(B,w)$ |
| 7 | $(P,v)+(A,v)$, with subtraction giving a forbidden zero component |
| 8 | Four independent roots |
| 9 | Three roots and a raw update on the first |
| 10 | Three roots and a signed sum of the first two |

Retain the smaller cases by allowing an unrelated independent root to be absent, charging it a formal gate and cancelling it with a credit. It then supplies no boundary. This covers the earlier three-gate sums, including the parent after an update. It excludes general four-gate dependency graphs, two mixed corrections at a crossing and new raw producers.

For a fixed choice of direct and cancelling credits write $M$ for their count. A tail counts every requested crossing once. A price through 55 requires
$$
 r_X+r_Y+t_++t_-\le51+M ,
$$
where $r_X,r_Y$ count every live raw dependency on each arm and $t_+,t_-$ are the two tails. One may interchange signs by negating all raw $Y$ inputs. For a fixed set of requested unsigned names, keep only the least tail price. Larger prices leave exactly the same crossing possibilities. There are 350,457 boundaries and 170,288 such sets on the 242 producers. Enumerating all downward closed raw states gives 348,332 distinct sets of live names among 173 possible names. Every state has exactly eight more names than operations.

### Complete projected search

1. **Supplies.** Use twice the eight coefficients of each raw form. Each coordinate has magnitude at most two. Packing with balanced radix 41 preserves the tested signed identities, all involving at most ten raw terms. Compute live sums of two, three and four signed raw terms, with repetitions. For a fixed target and supply limit keep only inclusion-minimal dependency masks. A raw state contains a suitable mask exactly when it contains a minimal one. Each missing name gets its minimum arity from these lists.
2. **Both components.** On arm $X$, if the correction acts at $Y$, the missing name equals the local component up to sign. If the correction acts at $X$, it equals the opposite component up to sign. A component with $p$ local terms provides capacities $p$ and $p+1$ for these two roles. Merge repeated symbols. A credited pair identifies the two symbols up to sign. A symbol already forced to one live local name cannot be a missing name. Sorted capacity lists in the archive have at most five digits. Compare demands with capacities from the largest down. Five distinct missing names force at least one gate to cover two distinct names, so some signed sum or difference of those two names is a local live form.
3. **Finite cutoff.** For each arm and one tail, enumerate all raw states with $r+t\le29$. The shortest tail is eight. Check the arities and the five-name condition, and minimize $r+t$ separately under every template and credit capacity. These minima are verified before using the paired results. In each case $51+M$ less the opposite minimum is at most 29. This independently covers the longer tail too, by pairing it with the other arm and the shorter tail. The provisional minima in the driver only shorten subsequent joins and are compared for equality with the full enumeration.
4. **Two tails on one arm.** At least one arm has raw price at most the other's. On that arm require $2r+t_++t_-\le51+M$. Enumerate both suffixes, allowing repeats. Apply the same arity and five-name tests to their union, since component names remain fixed. On the opposite arm keep the full index of eligible states at each suffix. For a proposed pair, intersect its two lists of raw states. The two orientations of the cheaper arm and all credit masks are retained.
5. **Repeated signs.** For each arm assign every missing signed request to a gate and one of its two roles. A symbol can receive only one unsigned name. A local correction to the opposite symbol when both labels have been assigned requires their signed sum or difference live locally. To serve both signs in the same role the two possible corrections differ by twice the name up to signs. Require this double as a sum of two signed live forms on the correcting arm or as a live double when one sign is direct. On an as yet unspecified opposite arm use the union over all producers. Two equal summands both equal to the name would force a zero mixed component and are excluded there. When a credit identifies the roles, either arm can give the double. These are necessary tests. The memoization key retains arity, multiplicity, the two double flags and all pair relations.
6. **Actual signed values.** For each surviving pair of arms generate all direct matches $(n,\sigma n)$ and all corrected matches $(n+h,\sigma n)$ or $(n,\sigma n+k)$ for requested signs $\sigma$, with $h,k$ live signed forms on their respective arms. Normalize the first component's sign. Each option records every signed request it can also meet. A search over the four slots covers all missing requests together, requires distinct credited crossings, and checks the signed parent equations wherever the components have been assigned. A gate used solely as a parent may remain unspecified. Relaxing its equations can only enlarge the search. If both same-arm updates are present, test the signed difference with the appropriate unchanged component. For an alternating chain with hidden intermediate, test both relative signs. For a mixed sum test all signs on the assigned parents. A noncredit gate need only be assigned when it meets a still uncovered request. Any completion with additional assigned gates remains possible in this relaxation.


The table of supply lists shrinks from 2,143,589 distinct masks summed across lists to 143,526. The cheaper-arm test considers 45,351,726 tail pairs after scalar screening. Of these 5,788,408 pass the union arity and price filters, and 5,112,510 also pass the five-name test. The sign and role filters leave **2,214 cheaper-arm assignments over 363 suffix pairs**. On the other arm 6,767,273 state intersections give 51,087 compatible with some projected mask. There are 10,022 pairings after the combined price test.

| Topology | Oriented checks | Credit masks entering the last recursion | Survivors |
|---|---:|---:|---:|
| Same chain | 102 | 179 | 0 |
| Same fork | 80 | 160 | 0 |
| Same direction on separate roots | 432 | 400 | 0 |
| Opposite directions on separate roots | 868 | 854 | 0 |
| Opposite fork | 1,212 | 1,098 | 0 |
| Alternating chain | 2,614 | 2,646 | 0 |
| Updated with partner | 13,129 | 18,986 | 0 |
| Updated with own parent | 13,129 | 8,205 | 0 |
| Independent roots | 0 | 0 | 0 |
| One update and independent roots | 0 | 0 | 0 |
| One sum and independent root | 5,650 | 7,210 | 0 |

The first count sums to 37,216. A single pairing may pass several template, orientation and credit choices. Conversely some credit choices fail before the recursion because their attainable signed requests do not cover the missing ones. The test allows **both** correction arms throughout. It excludes every cost through 55 within the stated union. At 56 the same signed filters admit the known program both with an alternating update and with the last gate charged to the crossing. Thus 56 is exact for the library and also conditional on using two raw updates. Conditional optimality specifically for each updated-parent sum remains open.

The Walsh archive lists credits as a bit mask in gate order. Each capacity row gives template, mask, budget, the two ordered arity lists packed as decimal digits, and the certified projected minima. The first eight projection rows tabulate single-arm states by score 22 through 29 and number of omissions zero through five. The next twelve use both tails on the cheaper arm, scored together from 44 through 55. The final row gives cheaper assignments, distinct suffix pairs, state intersections, compatible states, combined price pairings, oriented checks and number of projection keys. The first three live programs include ordered local gates, scales and output labels for the moving-box test.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Clocks, direction labels and the assisting edge.** On the same seven-by-four table, three separated terms suffice to *read* the values, while four are necessary to *erase* them on the Eto edge over the reals. The hidden flip survives even the full continuum of unlabelled readings. In XXV lift the reciprocal factorization into actual local maps and check the marked addresses. In the reverse direction add one labelled reading at the first tile, recompute its sharp error radius, and see whether distinguishing the flip increases the rank required to erase the enlarged table.
2. **Jones phase, recovery and Walsh.** The optimum at a moment and the optimum of the reference can disagree in either direction of the signed test. At one extreme all 56 Walsh examples give the expected signed value without a common program. In the late samples all 56 have a common optimum and a nonzero signed error. Apply the face intersection test to the exact set of compatible calibrations across all seven times. In reverse, use the decoder's one-map condition to ask for a single order or circuit at **all** selected times and signs together. Report the first incompatible subset and the least additive loss restoring compatibility, with an explicit schedule. Keep the 56 examples as controls when adding the three new programs.
3. **Mixed-gate schedules, moving boxes and order costs.** The same ordered 56 circuit has two distinct assignments of its final update. Deduplicate by actual operations before interpreting tie counts as implementation choices. Transfer the two-role search to a fourth gate that combines a mixed sum with one parent or an independent root, keeping the 55 and 56 controls. In reverse, feed the cheapest schedules through the address reuse and incidence updates and optimize the worst live footprint at fixed arithmetic cost. Reversing the sign and wrap order tests whether either accounting convention changes the charged moves.
4. **Wire ideals and set-union geometry.** The first five-position gap has 56 failing cuts although all 1,182 factored ideals pass. Express each minimal failing ideal by its maximal masks. Use the existing union and inclusion/exclusion machinery on the corresponding overlapping principal ideals to search at six equal nullities. In reverse, use an exact wire flow to separate missing cuts in that enumeration. Check every mask union and every background multiplicity on the 521 retained examples before moving to the larger cube. For seven mixed positions test the compulsory origin bound and, where it is too weak, retain a compulsory pair of masks in the upper estimate.
5. **Fox H, incidence and reciprocal measurements.** A two-dimensional product kernel on each selected plane permits a uniform elimination proof over all complex parameters while several finite-field lines still drop. For distinct planes use the two separate incidence conditions on a factor from each, with the three self-plane Sylvester certificates as controls. In the other direction, test whether the same calculation certifies a compressed set of clock-product channels on the observed rank-three column span. If it fails, seek explicit different products before drawing conclusions about positive inputs.

## Reproduction

From the repository root, using the existing Python and C++17 environment, keep the XXIII source archives in place. The common-map archive precedes the sample test, which precedes the phase sweep.

~~~sh
for panel in wires recovery fox clocks phase walsh
do
  python -B -m composition.campaign24 "$panel" \
    --seconds "artifacts/campaign24/$panel-seconds.json" \
    > "artifacts/campaign24/$panel.json"
done
python -B -m unittest test_composition24_math
python -B -m composition.frontier
~~~

Elapsed times are separate from logical counts. The unit tests reconstruct all five-cube ideals by antichains, verify integral decoder banks including off-diagonal zeros, evaluate the two projective forms independently, intersect order graphs, reprice actual schedules and replay every Walsh coefficient. The counts and interval certificates are computational evidence in the stated finite models.
