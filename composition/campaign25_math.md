# Campaign XXV · One choice for several labels

[Protocol](twentyfive/protocol_math.md) · [Register](campaign25_plan.md) · [Independent checks](../test_composition25_math.py)

Two of the three Fox comparisons separate **every nonnegative choice of first factors**, even allowing arbitrary real partners. The other comparison admits strictly positive collisions. Adding a bit to the clock observations exposes a related distinction. At positive gain $g$, the bit distinguishes a flip precisely below error radius $g/2$. Yet even all eight readings together fail to identify products on the resulting four-dimensional span.

| ID | Result | Replay or limiting hypothesis |
|---|---|---|
| `wires` | Six free positions give 2,020 examples at length 17. A strict seven-position gap requires equal nullities. | 521 earlier examples, 81,769 new failing ideals, every mixed seven-position type |
| `wire-recovery` | Twelve compatibility sets need a 66-letter interpolation domain. Six states suffice at allowance one. | All 63 subsets, both associations, 216 levels, separate and fused maps |
| `clocks` | Orientation changes the observation and erasure ranks from 3 and 4 to 4 and 5. The common-map penalty at allowance one first appears at radius half the gain. | Determinant intervals, physical maps, both unrestricted tails |
| `fox` | Distinct real products agree on all three plane pairs. Strict positivity is possible on exactly one pair. | Three self-plane eliminations, 871,764 modular comparisons, both real chains and seven modes |
| `phase` | The pooled Jones optimum has regret 57,321. Enlarging the Walsh menu lowers pooled regret despite more incompatible pairs. | All seven times, all signs, exact tie graphs and deterministic endpoints |
| `walsh` | The three new mixed templates reject price 55. The 56 optimum and both charges survive. | All eleven earlier templates, signed corrections on both arms, sixteen final scales |

## Wires

[Enumeration](twentyfive/wires.cpp) · [Ideal and flow replay](twentyfive/wires.py) · [Seven-position verifier](twentyfive/sections.cpp) · [Results](../artifacts/campaign25/wires.json)

### Overlapping principal ideals

Use the [XXIV model](campaign24_math.md#wires). A mask selects one coloop at each set bit, contributing $k_i z$ there in place of its cyclic polynomial $F_i=1+(r_i-1)z+(c_i-r_i)z^2$. For the cell polynomial $Q$, demand is $Q(1)$ and capacity is the prefix through degree $b$. A factored ideal fixes a bit off or extends an ideal freely along one bit. It suffices to test all those extensions, since each more restrictive factorization has such a coordinate.

Represent a downward closed set by the union of principal ideals below its maximal masks. To insert $j$, retain existing terms, add $[j]$ and subtract the old terms intersected with $[j]$. Intersection replaces an index $i$ by $i\mathbin{\&}j$. Collect coefficients at each step. On the five-dimensional cube all 7,580 nonempty ideals give the exact indicator by this rule, using 78,390 nonzero terms altogether. The replay compares all 521 earlier examples with the recorded violations and with exact maximum-weight ideal computations at prices two and three.

For six free positions all with $(c,r)=(18,17)$ take $b=n=17$, coloop counts
$$
 (1,2,9,9,9,9)
$$
and eleven fixed sizes
$$
 (4,6,11,18,19,22,32,36,36,36,36)
$$
of ranks $\min(c,26)$ without coloops. The ideal containing zero and all six singletons has demand minus twice capacity **31,214,006,798,874**. Equivalently sum the six principal values and subtract five times the origin. The largest factored excess is **−307,137,285,552,300**. Every other ideal passes at two. The actual price is three.

Let $P$ multiply the fixed polynomials and $F=1+16z+z^2$. Write
$$
 e_j=P(1)18^{6-j}-2\sum_{d=0}^{n}[z^d]PF^{6-j}z^j .
$$
A mask of size $j$ contributes $e_j$ times the product of its coloop counts. Enumerate sorted $k_i$ from one through nine, giving 3,003 possibilities. Take zero through eleven fixed positions from the 33 types of sizes 2 through 26 and 29 through 36, ordered by size. At every successful background $e_0\le0$, $e_1>0$, $e_0+54e_1>0$ and $e_2<0$. Otherwise a singleton comparison or the free extension adding all pairs containing one specified coordinate contradicts success. For each fixed factor the normalized tails above zero and above one are increasing in size. After convolution, replacing all remaining fixed terms by their minimum therefore bounds normalized $e_0$ below. Their maximum bounds normalized $e_0+54e_1$ above. The search uses both tests to skip entire branches and retains the binomial multiplicities. At each surviving leaf test removal of the cheapest singleton and the six free extensions of the five-singleton ideal, then all $12\cdot7580$ labelled factored tests. Integer masses are bounded by $36^{17}$, well within signed 128 bits.

Of 7,669,339,132 fixed multisets, the verifier visits 38,581,013 leaves. Lengths 15, 16 and 17 have 1, 55 and 991 backgrounds passing the first three scalar checks. No shorter one passes. There are **2,020** successes, all at 17, within this menu and specified ideal. The verifier applies the ideal flow at two and three to every success, recovering the displayed ideal as the unique maximum at two. Two detailed cases also reconstruct the original point partitions and check the direct price.

For each success every cell of size at least two has strictly negative excess. Every violating ideal contains every singleton, as omission of one would give a factored ideal. Start from the singleton union and add higher cells in numerical order, requiring every immediate predecessor. Stop when the margin becomes nonpositive. This enumerates each violation once, with an independent inclusion/exclusion check on the maximal masks of every accepted set. Counts across the 2,020 examples, from cardinality seven through eighteen, are
$$
 2020,\ 9812,\ 18089,\ 24086,\ 20605,\ 5400,\ 1416,\ 294,\ 29,\ 16,\ 1,\ 1 .
$$
The 81,769 violations count pairs of an example and a labelled ideal. For 726 examples only the minimal ideal fails. For 140, each possible pair can separately be added. In the archive each `families` entry gives the cardinality histogram, least strictly positive margin and maximal masks of one largest violation.

### Seven mixed positions

**For a nonnegative log-concave background $P$ supported on a contiguous interval beginning at zero, strict improvement over all factored ideals at seven free positions from the XXI menu requires equal cyclic nullities.** The conclusion applies to both the ratio and the rounded wire price. The following finite sign certificate covers arbitrary such $P$ and arbitrary allowance.

Compare demand minus $s$ times capacity for $s>0$. If an ideal violates a price met by all factored ideals, write its sections on a coordinate as $L\supset R$. Here $R$ is nonempty and proper. Denote the two additive excesses by $A_0,B_0$. Comparison with $L$ fixed off and $R,L$ each freely extended gives
$$
 B_0(R)>0>A_0(R),\qquad A_0(L\setminus R)>0>B_0(L\setminus R).
$$
For each of the 64 masks on the remaining coordinates let $Q$ multiply their six factors, using $z$ in a coloop position and keeping the positive multiplicities outside. Set $d_i=c_i-r_i$. Since $F_i-c_i z=(1-z)(1-d_i z)$, the difference $B_0/k_i-A_0/c_i$ is $s$ times these multiplicities times $[z^b]P Q(1-d_i z)$. Thus on a minimum-nullity coordinate one nonzero mask has negative sign. On a maximum-nullity coordinate the sum over $R$ has positive sign.

There are 12 distinct $(d_i,r_i-1)$ pairs and **31,657** unordered seven-position choices with mixed nullities. Write $A,\ldots,N$ for the coefficients of $Q(1-d_i z)$ through degree 13. At minimum nullity use masks 1 through 63. At maximum use masks 0 through 62. Direct multiplication checks $A,\ldots,F\ge0$ and $H,\ldots,N\le0$, with a possible positive $H$ only on the minimum side. Replace this $H$ by $\min(H,0)$ in lower tests. If $p_{b-6}=[z^{b-6}]P=0$, contiguity allows only the nonnegative part on the minimum side or only the nonpositive part on the maximum side. Otherwise write $t,x,y,z,w,v$ for successive ratios $p_j/p_{j-1}$ at $j=b-6,\ldots,b-1$. They decrease weakly, taking infinity at the left endpoint and zeros beyond the right. After division by $p_{b-6}$ the needed bounds are
$$
\begin{aligned}
 L_*&=(Ey+F)x+G+\min(H,0)/t+I/t^2+\cdots+N/t^7,\\
 U_*&=(((((Av+B)v+C)w+D)z+E)y+F)x+G+H/t .
\end{aligned}
$$
The first drops earlier nonnegative terms and uses $1/t$ for all inverse ratios to the left. The second discards terms beyond $H$ and uses $v$ for the next ratio. Both increase weakly in the six variables.

All lower tests pass already for $t\ge128$ with $x=y=0$. On the ordered cube of side 128, bisect until either all 63 lower bounds at a lower corner with $t>0$ are nonnegative or the upper corner satisfies
$$
 U_*(0)+\sum_{j=1}^{62}m_j\max(0,U_*(j))\le0 ,
$$
where $m_j$ is the product of the maximum allowed coloop multiplicities. The origin belongs to $R$ while the top mask cannot. Either result contradicts the required signs. There are **1,557,897** lower and **210,000** upper acceptances, none unresolved at side $1/64$. Endpoints are included. After clearing denominators the upper sums are bounded in magnitude by $7\cdot37^6\cdot8192^7<2^{127}$. In the lower Horner recurrence a partial integer at least $2^{110}$ stays positive, since the remaining negative terms cost at most $7\cdot2^{35}\cdot64^9$ and each subsequent integer multiplier is at least one. Smaller partial integers can be multiplied by 8192 safely. The equal-nullity seven-position case is open.


## Wire recovery

[Constructor](twentyfive/recovery.py) · [Charts, restrictions and inverse rows](../artifacts/campaign25/recovery.json)

Use the [XXIV labelled grafts](campaign24_math.md#wire-recovery), with a separate untouched external record per direction word, the single target scalar $7^b$ and one shared $XY$ wire. A decoder must satisfy all records on every compatible chart. Number the charts 0 through 5 in order fine five and six, flipped five and six, coarse five and six. In a first-axis tile the even slot holds the first half, the second half or both, respectively. A last size six adds to the first triangle the point previously in a singleton slot. Keep empty slots throughout.

At the physical triple $(0,0,0)$ take the union of possible direction words. For the two halves let $a\ge b'$ be the greatest available last size per half, after a possible reflection, with zero for an absent half. This gives
$$
 I(a,b')=\{(i,j,k):0\le i<4,\ 0\le j<3,\ 0\le k<(a\text{ if }i<2\text{ else }b')\}.
$$
Every other address embeds in the same set. Reflect the first tile coordinate when the chosen larger half is second, toggling that decision at odd slots. Middle and last slots embed by their positions in the largest available block at the address. In a residual singleton its only point has local position zero. These rules use only the subset, physical address and actual letter. Each address is checked by explicit restriction. All $36^3$ records per chart appear exactly once. The archive stores masks of the occupied subsets of $I$, with address multiplicities.

| Half widths | Compatible subsets | Histogram of zero-level costs | Separate prices at $0,1,2,3$ | Fused prices |
|---|---:|---|---|---|
| 5,0 | 2 | 1,7,14,8 | 30,4,2,1 | 30,2,2,1 |
| 6,0 | 4 | 1,8,17,10 | 36,4,2,1 | 36,2,2,1 |
| 5,5 | 5 | 1,9,26,24 | 60,6,2,1 | 60,2,2,1 |
| **6,5** | **12** | **1,10,29,26** | **66,6,2,1** | **66,2,2,1** |
| 6,6 | 40 | 1,10,31,30 | 72,7,2,1 | 72,2,2,1 |

**Why the irregular row works.** The 66-point set deletes one last point over the second half of a 72-point domain. Its points form a downward closed set in the six Newton coordinates. Every excluded row therefore vanishes on all retained columns, checked by direct evaluation of products of binomial coefficients. Translations and reflections in either physical tile preserve the weighted row maps by integral lower-order expansion. Both graft associations, including interchange of the last axes, give identical products and costs after relabelling. The row exponent at level $h$ is $w(u,h)=\sum_j\lceil(\deg u_j+h_j)/6\rceil$.

Contract the target level zero. Modulo $7^{b+1}$, the input supplies at most the histogram prefix through $b$ generators per state, even with arbitrary level pullback. This follows from $w(u,h)\ge w(u,0)$ and the subgroup and quotient bounds for finite abelian 7-groups. The target needs $|I|$ generators by the simultaneous record equations at $(0,0,0)$. At 66 the prefixes are $1,11,40,66$. To attain every rounded ratio, partition the evaluation columns among states and use unit-pivot integral left inverses on the eligible rows. Use the same inverses at all levels, multiplying each entry by $7^{b+|\mathrm{supp}(h)|-w(u,h)}$. The exponent is nonnegative. Every inverse and every output slot is checked. The irregular separate search used seed 25012. The fused exchange graph reused the XXIV routine and its seed 24012.

Under fusion $b=0$ still has only one surviving slot per state. One state fails at $b=1,2$ already on a single compatible chart. At a fixed record the 216 target level columns have full rational rank. Thus with one state the $X$ image of that record's entire level space lies at its own mark. Alternate at a fixed level over two choices at each of the three letters in one block. The alternating sum is divisible by $7^3$ because each cheaper row omits a letter. Project after $X$ to a corner mark and apply the integral fused map for its record. This contradicts the target zero-level exponent $b<3$.

Use the separate map at $b=2,3$. For $b=1$, assign output zero by independent-set exchange on the sixteen levels with at most one nonzero entry. Split the fifteen outputs of support one by middle or first letter, with input zero there and positive levels on the two remaining axes. Use the remaining 200 outputs on distinct slots with first and last levels below five. In each bank choose integral inverses on rows affordable at the specified input and output levels, exactly as in the [XXIV construction](campaign24_math.md#wire-recovery). The irregular block uses 266 slots and 122,012 nonzero coefficients before physical basis changes. Its 14,256 target entries occur once each.

## Clocks

[Verifier](twentyfive/clocks.py) · [Events, minors and map coefficients](../artifacts/campaign25/clocks.json)

Retain the XXIII pre-graft kernel $K$ at times $0,1/1024,1/64,1/4,4,64,1024$. Each chart has seven readings $Kh/\sum h_i$, for its own histogram padded to length seven. Add the positive reading $1+g\cdot\mathbf1[(1,1)\text{ in slot zero}]$, $g\ge0$. The six bits in chart order are $(1,1,0,0,1,1)$. Both orientations of a given fine size give the same unmarked readings. At gain zero the added row duplicates the reading at time zero.

For a subset $A$ let $r(A)$ be half the maximum coordinate spread of its seven readings. The smallest common closed error radius is
$$
 \max\{r(A),\ (g/2)\mathbf1[\text{both bit values occur in }A]\}.
$$
Each coordinate midpoint realizes the simultaneous bound. Enumerate all 63 subsets with outward intervals at scale $10^{54}$, including the four unmarked observation classes. Let $\rho\simeq0.0017442034092345446$ be the unmarked radius between the two coarse sizes and $\eta\simeq0.008899131713508368$ the one between fine six and coarse five. For each event the archive records all contenders minimizing the raw threshold with one bit value or with both.

| Ambiguity | First radius |
|---|---|
| Distinct histograms, different individual prices at zero or different individual separate prices at one | $\rho$ |
| Both orientation readings | $g/2$ |
| Common price above maximum individual price at allowance zero, separate or fused | $\min\{\eta,g/2\}$ |
| Common separate price above maximum at allowance one | $g/2$ |
| Common fused price above maximum at one, or common price above maximum at higher allowance | Never |

Thus the flip threshold coincides with the first allowance-one map penalty for **all** gains. At allowance zero an ambiguity remains even at large gain. Fine six and coarse five can have the same bit. Together they need 66 states instead of the individual maximum 60. The two XXIII unrestricted histogram perturbations still change the price from three to two within their error boxes. The six-chart menu is a separate restriction.

### Physical erasure and product observations

For the single table $C$ and the table with the 21 unordered column products (including squares), use the [four-site unit-edge problem](campaign24_eto.md) over the reals. The source is $\sum C_{xy}e_x e_x e_y e_y$ in tensor notation. Keep the unassisted legs unchanged. At the two assisted legs use $e_x e_j\mapsto L_{xj}e_x$ and $e_y e_j\mapsto M_{yj}e_y$. A rank factorization of the entrywise reciprocal attains the all-ones target. Necessity follows by undoing the two full-rank unassisted maps over the field and contracting against their corresponding columns, as in the edge criterion.

| Table | Rank at zero gain | Reciprocal rank | Rank at positive gain | Reciprocal rank |
|---|---:|---:|---:|---:|
| Single | 3 | 4 | 4 | 5 |
| Product | 6 | 7 | 7 | 8 |

Before marking, every histogram polynomial contains $1+2z$, giving rank at most three. Pairwise products then span at most six dimensions. The entrywise reciprocal of the unmarked table has at most four distinct columns. The reciprocal product rank cannot exceed the seven rows. The archive certifies all matching lower bounds by full signed determinant expansion with outward endpoint choices. For positive gain add the marked row and one duplicate unmarked column. Subtract the original column. The sole remaining entry in the difference is nonzero for every $g>0$, also after reciprocation. The product test uses columns $(0,0),(0,2)$ in this argument. Determinants at unit gain are independently checked. The kernel and reciprocal each keep rank seven. The constant, linear $1+ij$ and reciprocal-linear seven-letter controls give $1,2,7$.

For a single table choose $L$ as the reciprocal columns 0,1,4,5 and let $M$ select each chart's unmarked class. At positive gain add the unit vector on the marked row and use coefficient $g/(1+g)$ for charts 2 and 3. For product tables use $L=I$ and $M=(1/C)^t$, taking entrywise reciprocals. The support sizes of the four maps are respectively $(7,28,6,6)$ and $(8,33,6,8)$ on the single tables, $(7,7,21,147)$ and $(8,8,21,168)$ on the products. Supports describe these rank-optimal maps. Their minimality by entry count is open. The archive gives triples of row, wire index and multiplier, with null for one, `half` for the unit-gain correction and coordinate pairs for exact reciprocal references. Each physical coefficient and the absence of off-diagonal outputs follow from the checked diagonal maps. The unmarked implementation omits the duplicate gain-zero row.

### A sharp distinction for positive products

On the original span take the independent columns 0,1,4 as coordinates $x,y,z$. **Any six of the seven readings determine a quadratic on this span. Any five fail even for products of strictly positive coefficient vectors.** All seven six-row determinants on the six quadratic monomials exclude zero. For each of the 21 five-row choices, alternating fifth minors give an exact nonzero kernel quadric $Q$. Set $P=x+(y+z)/100$ and substitute $x=P-(y+z)/100$. On $P=0$ the binary form has nonzero leading coefficient and strictly positive discriminant by interval arithmetic. The archive multiplies these three coefficients by 10,000 before testing. Hence
$$
 Q=P A+E(y-rz)(y-sz).
$$
Choose $l$ large enough that $W=lP+y-rz$ has strictly positive coefficients. Then for sufficiently large $t$, both $Z=tP-E(y-sz)$ and $V=A-lE(y-sz)+tW$ have strictly positive coefficients. Expanding gives $PV-WZ=Q$. This supplies distinct products. If time zero belongs to the five readings, the products of the coefficient sums also agree, so each factor can be normalized to a probability vector.

With the bit present, the independent columns 0,1,4,2 span four dimensions. Put $B=C_2-C_0$ and $D'=C_1-C_4$. The first vanishes on all seven clock channels, the second on the marked channel. Thus the product $BD'$ vanishes everywhere observed but is nonzero in the abstract symmetric square. Let $P$ average the four independent columns. Then
$$
 (P+B/8)(P+D'/8),\qquad P(P+B/8+D'/8)
$$
are distinct products of strictly positive, normalized coefficient vectors agreeing on **all eight** readings. This explains why the rise in product rank can coincide with a loss of product identifiability. The factors here are mixtures in the column span. Individual realizable grafts from the six-chart list form a smaller menu.


## Fox H

[Exact verifier](twentyfive/fox.py) · [Starting points and separating functionals](twentyfive/fox_data.txt) · [Projective scan](twentyfive/fox.cpp) · [Certificates](../artifacts/campaign25/fox.json)

Let $V$ be the six-mode space and $M:\operatorname{Sym}^2 V\to\mathbb R^{13}$ the independent rows of the two measurements $M_0,M_1$ in the [XXIII calibration](campaign23_math.md#fox-h). Use the three [XXIV planes](campaign24_math.md#fox-h) $H_0,H_1,H_2$ with starting indices 58221, 60027 and 22498. The first factors $u,w$ must belong to their own specified planes. The partners $v,z$ are free. We seek $M(uv)=M(wz)$ with **different products** in the symmetric square.

| Planes | Real products with equal readings | Strictly positive factors | Certified discrepancy on one product coordinate |
|---|---|---|---:|
| 0,1 | Yes | Yes | $>0.325$ |
| 0,2 | Yes | Impossible | $>0.169$ |
| 1,2 | Yes | Impossible | $>0.110$ |

The impossibility in the last two rows holds for nonzero nonnegative $u,w$ with arbitrary real partners. On any one of the three planes the stronger XXIV complex uniqueness statement still holds. Each distinct pair of planes spans $V$.

### Real witnesses

Write $u=\sum a_i H_{ji}$, $w=\sum c_i H_{ki}$ using the primitive integer basis rows. The unknowns are the 18 coordinates of $(a,v,c,z)$ with partner coordinates in units of $10^{15}$. Form the 13 integral bilinear equations by contracting each basis image against its partner and subtracting the second measurement. Fix a scale on each first factor, two coordinates of $v$ for overall scale and the commuting shift, and one additional plane coordinate. This leaves 13 unknowns. These gauges suffice for the exhibited solutions.

The numerical search used chain vectors as the two ordered plane bases and seed 25013 for starts in their coordinates. This refines the protocol's proposed direct starts from a chain quadruple. The second marked factor would generally lie outside its assigned plane. The first three pairs of starting records in `fox_data.txt` give free coordinate indices and rounded candidate numerators at scale $10^{13}$. No floating-point convergence test enters the certificate. Lift to scale $10^{65}$ and perform four Newton corrections rounded to integer coordinates. The following bounds verify the resulting centres exactly.

Write $F$ for the equations in numerator coordinates, $J$ for their derivative on the free coordinates, and $B J=dI$ with $d>0$, checked by integer elimination. At centre $a_0$ let $\beta=\|BF(a_0)\|_\infty$. Bound each row's sum of absolute quadratic coefficients in the free variables by $m_i$. Put $C=\||B|m\|_\infty$. At each centre a radius of two numerator units satisfies
$$
 \beta+C r^2<dr,\qquad 2Cr<d .
$$
Thus $a\mapsto a-BF(a)/d$ is a contraction of the closed box into itself. The physical coefficient denominator is $10^{80}$. Pushing the box through the plane bases gives a common numerator error $e$. For a product-coordinate difference with centre value $q$ and gradient $g$, the certified absolute lower bound is $|q|-e\|g\|_1-4e^2$. The archive gives the maximizing coordinate and its lower bound for each pair.

For planes 0,1 replace $(v,z)$ by $(v+5w,z+5u)$. The entire product difference is unchanged by commutativity. All 24 entries are then **greater than 0.012**, including the propagated errors. Thus the product collision survives a strict positivity constraint.

### A cone certificate for both opposite comparisons

Let $A(u)$ have six rows $M(ue_j)$, and stack $A(u),A(w)$ into a $12\times13$ matrix $T$. The row relation $(w,-u)$ gives rank at most eleven. Since distinct selected planes are complementary, nonzero $u,w$ are independent. The unmeasured stack in the symmetric square has rank eleven, as $uV\cap wV$ is just the line $uw$. A different-product collision therefore requires rank at most ten after measurement.

For each deleted column pair $a<b$ define
$$
 D_{ab}(u,w)=\frac{(-1)^{a+b+j}}{u_j}
 \det T_{\widehat{6+j},\widehat{a,b}},
$$
using zero-based indices and any $j$ with $u_j\ne0$. The signed row cofactors of this eleven-column matrix are proportional to $(w,-u)$ whenever its rank is eleven and all vanish otherwise. Hence the cross-multiplied identities hold as polynomials. Because the $u_j$ are relatively prime as independent indeterminates, each cofactor is divisible by its corresponding coordinate before plane restriction. This gives 78 well-defined forms of bidegree $(5,5)$, including at the boundary. Their joint vanishing detects rank loss. The verifier computes them by fraction-free elimination followed by complementary two-by-two minors of the right kernel, dividing by the signed pivot determinant and omitted coordinate. The independent test omits another row and separately takes all 78 eleventh minors on each triangular pair.

Intersect each plane with the nonnegative orthant. The strictly positive basis vectors give a relative interior. Every extreme ray lies on at least two independent coordinate facets. Taking cross products for every pair of active coordinates, retaining nonnegative signs and dividing by the common integer factor gives **six, five and three rays**. In the compact section obtained by fixing the coordinate sum, consecutive rays in each archived cycle share one facet. Triangulate by a fan. For the two comparisons to the third cone this gives four and three triangle pairs respectively.

On each of these seven pairs take the supplied integer vector $c$ with 78 entries. The scalar $\sum c_{ab}D_{ab}$ is strictly positive on all nonzero pairs in that cone. Here is a finite check. In each triangle express the first factor in the three ray coordinates. Evaluate on all triples of nonnegative integers summing to five, 21 choices per triangle. The homogeneous degree-five monomial evaluation matrix has an exact inverse up to a common positive scalar, checked by multiplication. Interpolate in the two sets of variables. **All 441 ordinary monomial coefficients per triangle pair are positive**, even the pure powers at the corners. The archive reports the smallest and largest scaled coefficients. Linear programming helped choose the seven functionals. Their signs follow solely from the integer interpolation and the listed vectors. No rank conclusion outside the tested cones is needed.

### Finite fields and regression controls

Enumerate the two projective triples independently over each prime field. At every measured rank below eleven, reconstruct the full kernel and test the actual product difference. For each nontrivial case the archive gives partner vectors after a commuting shift if necessary to avoid zero factors. Points are ordered $(1,a,b)$, then $(0,1,b)$, then $(0,0,1)$, with residues in increasing order.

| Prime | Pairs per comparison | Genuine collisions on 0,1 | On 0,2 | On 1,2 |
|---|---:|---:|---:|---:|
| 11 | 17,689 | 24 | 28 | 35 |
| 13 | 33,489 | 37 | 34 | 29 |
| 17 | 94,249 | 29 | 38 | 35 |
| 19 | 145,161 | 34 | 49 | 35 |

There are 408 drops below eleven in 871,764 comparisons. Exactly one just reparametrizes products. At 13, planes 0 and 2 meet in a projective point after reduction and the corresponding stack has rank six. These finite-field tests do not imply the real assertions. The real witnesses and cone certificates are separate. The full XXIV self-plane scans and cubic/quintic Sylvester witnesses at primes 11,11,13 are reproduced, as are 1,299 and 3,793 certified intervals of the two real chains and the seven-mode counts 50,125,252.


## Phase

[Schedules and ties](twentyfive/phase.py) · [Integer search](twentyfive/phase.cpp) · [Results and controls](../artifacts/campaign25/phase.json)

A scenario is one window, character pair, clock sample and sign choice. Index the 28 scenarios of one family by $4t+s$, samples in time order and signs in order $++,+-,-+,--$. Use the [XXIV charges](campaign24_math.md#phase) in their original units. The label $i$ has multiplier
$$
 (2+u(-1)^{\langle i,a\rangle})(2+v(-1)^{\langle i,b\rangle})
 \begin{cases}
 1&i=0,\\
 x_t&|i|=1,\\
 y_t&|i|\ge2 ,
 \end{cases}
$$
where the pairing is on four bits, $|i|$ is Hamming weight and $x_t,y_t$ are clock moments one and two. Regret is the largest additive excess over any single-scenario minimum, after selecting one fixed order or program. Exact compatibility means zero regret. Report all inclusion-minimal conflicts as classes of identical optimizer sets and lists of incompatible classes, taking one scenario per listed class. All minimal conflicts here have two members. “Keep” counts the maximum scenarios simultaneously attaining their optima.

### Jones

Retain intervention 3 at seed 23023 and all 48 original records. Exact intersections of all optimal order graphs reveal a useful simplification at the samples. Every tie set requires a single prefix and permits **every** permutation of the remaining tests. The prefix is read until the first branch. The count equals the factorial of the remaining length and each reachable suffix node offers every unused test. Distinct sampled prefixes are incomparable. Thus two scenarios conflict exactly when their prefixes differ.

| Window and pair | First conflict | Conflicts | Keep | Minimax prefix | Regret |
|---|---|---:|---:|---|---:|
| Initial 1,9 | 0 and 2 | 315 | 9 | 7,0,3,10,4 | 52,528 |
| Initial 2,8 | 0 and 1 | 331 | 6 | 7,0,3,10,4 | 48,138.848134 |
| Initial 1,1 | 0 and 3 | 282 | 13 | 0,3,7,10,4 | 54,997 |
| Initial 2,2 | 0 and 3 | 287 | 12 | 0,3,7,10,4 | 39,882.986557 |
| Shifted 2,2 | 0 and 16 | 187 | 17 | 0,7,3,10,4 | 31,056 |
| Initial pooled, 112 scenarios | 0 and 2 | 5,097 | 40 | 0,3,7,10,4 | 57,321 |
| Both windows, 140 scenarios | 0 and 2 | 7,740 | 57 | 0,3,7,10,4 | 57,321 |

Every minimax prefix in the table is unique and admits all $9!$ suffixes. The two nonintegral entries are respectively $53811-131235x_6-210718y_6$ and $46863-226648x_6-167223y_6$, with $t=6$ at physical time 1024. The pooled maximum occurs at scenario 30, the initial $(2,8)$ pair with time zero and signs $-+$. The shifted $(2,2)$ pair alone shows why pooling matters. Six sampled times each admit a common choice across signs, yet a single fixed order fails across times.

**Certificate over every order.** For each scenario precompute minimum suffix price $D(S)$ over the subsets of fourteen tests, with $S$ already run. A transition $j$ contributes the nonnegative difference
$$
 E(S,j)=\mathrm{price}(S,j)+D(S\cup\{j\})-D(S).
$$
The sum on a complete order is exactly its excess for that scenario. A partial maximum of these accumulated sums is a lower bound. Stop early when every record that can be removed has been removed in all relevant windows. The remaining records see the same union of unpaid work in every continuation. Otherwise enumerate unused tests in order of increasing lower bound.

For speed multiply by $10^{10}$ and floor the lower clock bounds, keeping exact one at time zero. An edge series cannot charge any record-work entry twice. A whole order's cost in scaled units moves down by at most $B=18\max\sum z_{ij}=50,526,234$, using corner multiplier at most nine and outward moment error below two scaled units. The minimum moves in the same one-sided interval, so each regret changes by at most $B$. The first search obtains the rounded optimum. The second keeps **all** prefixes within $2B$ of it, which covers every true minimizer. Each family has one surviving prefix. Exact repricing uses direct record execution and 54-decimal outward intervals. The archive gives every loss as sample index followed by coefficients of $1,x_t,y_t$, and every maximizing scenario. Distinct contenders are separated by interval inequalities or have identical expressions. This argument uses no approximate tie-breaking.

**A three-scenario certificate.** The independent test gets the exact pooled lower bound with integer costs at time zero alone. On initial $(2,8)$ with signs $-+$, enumerate all prefixes with regret at most 57,321 using an exact suffix bound and stopping when all removable records are gone. Only 19 prefixes remain. Requiring that same bound on initial $(1,9)$ with signs $++$ and $(1,1)$ with signs $--$ leaves the single prefix $0,3,7,10,4$. Its regret on the first scenario is exactly 57,321. The direct full-table upper bound completes the argument.

The deterministic controls reconstruct every XXIV boundary and signed zero on the parabola, including the 27,28,16,17,8 event lists. At each event and intervening open arc the archive gives the intersection count. Initial $(2,2)$ still has the isolated origin and the closed interval between the larger roots of $86318q^2-21341q-14544$ and $13347q^2-10778q+386$. All seven samples miss both components.

### Walsh

For the 56 hidden pairs use the six XXIII programs then add the three distinct XXIV programs with both input orientations. Charge one unit per nonzero intermediate, including the final scales. The physical swap exchanges the input halves with the corresponding free output signs. The two accounting descriptions of the 56-operation core enter only once per orientation. Program indices are chain 0,1, fork 2,3, pair 4,5, partner 6,7, parent 8,9 and the 56 core 10,11, with the original orientation first. The comparison uses the frozen XXIV additions. The four newly constructed XXV examples below remain separate for a future expansion.

| Restricted pair group | Pairs | Earlier conflicts per pair | New conflicts per pair | Keep before and after | Earlier minimax | New minimax |
|---|---:|---:|---:|---|---|---|
| 1,9 in either order | 32 | 179 | 259 | 19 to 11 | 0 or 3 at 14 | 10 at $9-8x_6-6y_6$ |
| 0,8 in either order | 24 | 160 | 260 | 20 to 10 | 0 or 3 at $9-3x_6$ | 11 at $9-33x_6-3y_6$ |

Here restricted means retaining bits zero and three. The first conflicting scenarios are 0 and 1 for both groups. The old pooled regret over 1,568 scenarios was **14**, achieved by 0 and 3. Neither program is individually optimal in any of those scenarios. The new minimum is **approximately 8.752230055**, achieved by program 10 alone. Yet incompatible pairs increase from **536,576 to 815,872**. At the same time the most scenarios any program can satisfy exactly drop from 1,088 to 592. Lower worst loss and more exact agreements are distinct objectives.

Only two scenarios are needed to certify the extended pooled lower bound. On $(1,9)$ at time 1024 with signs $++$ and at time zero with signs $+-$, the masks of programs strictly exceeding the claimed loss are 3039 and 1007. Their union excludes every program except 10. Its first-scenario regret attains the claimed value.

Each deterministic envelope uses the XXIV face procedure with all ties. The parent is strictly dominated even at zero, checked by coefficient comparison. Among the others only impulses 0,1,8,9 vary after subtracting the first chain. Independent full sixteen-label evaluations at the seven samples reproduce the optimizer masks for all 56 pairs. The old common intervals end at $1/3$ for group 0,8 and at the smaller root of $3q^2-15q+2$ for group 1,9. The extended group 1,9 admits a common program from zero through the positive root of $3q^2+33q-1$. For group 0,8 there are now **two** closed intervals, from zero through the positive root of $3q^2+9q-1$, and from the positive root of $q^2+11q-3$ through $1/3$. The interval between them fails. All original and extended endpoints are retained.

## Walsh

[Live programs](twentyfive/walsh.py) · [Signed search](twentyfive/walsh.cpp) · [Archive](../artifacts/campaign25/walsh.json)

**The minimum core price in the union of the specified libraries is 56.** Keep the [XXIV gate conventions](campaign24_math.md#walsh). Each raw arm uses a downward closed state of one of the 242 producers. Each boundary label asks for $(n,\sigma n)$ with $\sigma=\pm1$ up to overall sign. Supply it by ordinary raw crossing, a direct mixed result, or one mixed result corrected by a single signed live raw value on either arm. Both components of every early mixed gate must be nonzero. A direct match saves one unit and each gate earns at most one such credit. Output restorations are charged separately. This statement concerns this gated library, with the eleven XXIV templates fully rerun. General circuits, arbitrary producers and two successive raw corrections at one boundary remain open.

Start with roots $A,B$ made of one raw component on each arm. Form $S=A+B$ after free sign choices, then take one of the following $T$.

| Rule for $T$ | Gates | Oriented checks | Masks reaching signed recursion | Survivors through 55 | Live control cost before restorations |
|---|---:|---:|---:|---:|---:|
| $S+h$ for a raw value on one arm | 4 | 35,861 | 46,908 | 0 | 58 |
| $S\pm A$ or $S\pm B$ | 4 | 95,610 | 124,128 | 0 | 62 |
| $S\pm C$ for a third root | 5 | 176,464 | 432,148 | 0 | 57,57 |

The second row includes cancellation back to a parent. The third uses gate order $A,B,S,T,C$ for masks, with $C$ computed before $T$. Signs, exchange of the two parents and exchange of arms are allowed. The positive controls use direct-credit masks 4,13,31,31 respectively. Both the projected and signed searches accept them at their stated budgets. The pre-existing 56 core still admits the two XXIV descriptions with mask 11, as an alternating pair of updates or as just one early update with the other charged at a crossing.

### Exhaustion

The 350,457 suffix boundaries give 170,288 distinct label sets. Keep the smallest tail price at identical requested labels. This cannot hurt a cheaper circuit because all future crossing choices depend only on those labels. Enumerating all downward closed producer states and identifying equal live signed name sets gives 348,332 states. The price is the number of live names less eight. A sum of at most four signed live forms is tested by unions of raw dependency masks, discarding strict supersets for identical requirements. The integer coordinates are encoded in radix 41 for these tests and the signed identities. Each original coordinate has magnitude at most two and the comparisons stay inside the balanced range.

For $G$ early gates with $M$ direct credits the two raw prices and two tail prices must obey
$$
 r_X+r_Y+t_++t_-\le55-G+M .
$$
Project to one arm, say $X$, and consider each requested unsigned name missing in its raw state. A signed request can match the $X$ component, correcting $Y$, or match $Y$, correcting $X$. If the $X$ component takes $p$ raw terms, the two roles allow arity at most $p$ and $p+1$ respectively. A credited gate identifies its two components up to sign. A root can cover only its opposite-component role for a local omission and, when credited, none. The sum and its update can each cover two distinct omitted names only when the two names have a signed sum or difference live on this arm. Call such a pair adjacent.

Count a missing name requested with both signs twice, allowing a reduction to one when an eligible doubling is possible. Indeed one component serving both signs requires corrections whose signed combination gives twice the name, or a direct match and a single raw double. The solver tests actual live sums locally and permits all producers on the other arm. Two identical raw corrections alone could supply that double only with a zero component, excluded here. A direct match can always be credited instead of charging a zero correction. These relaxations can undercount demand and are safe for rejection. Denote the effective count by $D$.

* $D+M\le G+2$. Without an adjacent pair the additional bound $D\le G$ holds. A credited sum may itself be an omitted name. At most three distinct missing names can require arity at least three, and at most one can require four.
* Seven distinct omissions force both extended gates to carry two names each. The two exact local labels of $S,T$ must themselves be adjacent since $T$ differs by one raw component on each changed arm. On an unchanged arm they would coincide. Thus the adjacency graph must contain a simple path of length three.
* Apply the same restrictions to each suffix separately. Swap the raw arms to put the cheaper state first, and interchange the two suffixes by negating the second arm when required. For the shorter tail, $r_X+t_{\rm short}\le27$ since twice this quantity is at most 55. Each tail costs at least eight, so $r_X\le19$. The longer tail stops at the bound from the first tail's effective count. All possible opposite raw prices are then retained through the combined budget.

**A regression case for the credit rule.** During review I removed a stronger shortcut that subtracted the credits even for an isolated missing sum. On each raw arm take the first three operations of producer 114. They form $e_2+e_3,e_7+e_8,e_6+e_7+e_8$. Take the positive boundary 2047 of producer 122 and negative boundary 1535 of producer 114. The only omitted local name is $e_6+e_7$. Yet the five gates with roots on $6,7,8$, first sum on $6,7$ and second on $6,7,8$ can all receive direct credits. Here $D=1$ and $M=G=5$. The independent test emits and checks this live 67-core circuit as an auxiliary projection control outside the seven-program transfer bank. The reported exhaustive runs use the corrected bound.

There are 1,571,382,553 cheaper-arm and suffix-pair checks, 612,072 after the effective count test and 198,552 after the remaining union tests. For each of 128 combinations of template, credit mask and orientation, recursively assign the signed omissions to component roles. Identify repeated symbols, including the unchanged arm for the raw update, and enforce the available arities, repeated signs and necessary adjacencies. The cache uses a leading bit, up to seven six-bit records and 21 triangular adjacency bits, within 64 bits. Other algebraic dependencies are relaxed here. The resulting 5,594 cheaper-arm assignments involve 1,097 pairs of suffixes. Joining opposite states under a common credit mask leaves 88,232 raw-state pairings and 307,935 oriented tests.

Finally enumerate exact signed targets and their one-raw perturbations on both arms. Record all other requests each candidate can serve. Root components must be live. Both components of $S$ must be sums of two signed live values. Check the actual signed parent and update relations whenever both operands are known, or require the implied other root to be raw. Hidden values of unused gates may be relaxed. Every direct credit is assigned to a distinct request, and every required omission is covered. No sign-consistent survivor remains, even with those relaxations. A positive hit of this rejection test alone would still require an explicit live program.

All seven supplied programs are distinct under the key consisting of ordered live instructions and signed outputs, including every final multiplication by two. They cost 59,63,56,58,62,57,57 before the sixteen restorations, with peak live counts 28,27,28,27,28,29,29. Exact column evaluation and a backward liveness traversal test every operation. This deduplication concerns the emitted witnesses, with both cost labels preserved for the optimum. The rejection search does not enumerate every minimizing serialization.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Fox H and clock products.** Three independent unmarked columns require exactly six product readings for uniqueness on the span, with strictly positive examples at five. A fourth, marked direction creates a product invisible on every channel, even while increasing reciprocal rank. In XXVI add observations coupling the label to the clock time. Test the three missing dimensions of $\operatorname{Sym}^2\mathbb R^4$ by exact minors, then ask whether fewer channels suffice on positive mixtures. In reverse apply the clock construction of positive products from a kernel quadric to the five-channel restrictions of the Fox planes. Use positivity of the actual factors as the acceptance condition.
2. **Fox H and the unassisted square.** The [four-copy exclusion](campaign25_extraction.md) leaves the asymmetric $(7,9)$ question. The Fox proof replaces a family of rank-loss conditions by signed normalized minors, dividing out a compulsory relation before interpolation. Test the same division on the complementary spans of asymmetric candidates, first identifying parameter cells where all relevant coordinate signs are fixed. In reverse use the square's support and grouping tests to restrict which two first factors can occur on a Fox collision. Keep the strictly positive 0,1 example and both opposite-plane exclusions. Any sign restriction on square maps needs its own justification.
3. **Wire ideals, unions and harmonics.** The [five-position harmonic test](campaign25_digits.md) only needs degree one for insertion price. In all 2,020 new examples, deleting any singleton and all its supersets repairs the violation. Adding higher cells can also repair it, at different prices. Use the complete list of 81,769 failures to test deletion, aliasing and undo on six labels. Compute the least harmonic order distinguishing the remaining actions on the same histories. In reverse let an indistinguishable edit pair nominate a missing principal intersection for the flow search. Extend the equal-nullity test to seven free coordinates using all size-one faces first. On eight mixed coordinates test whether the minimum-nullity coefficient bound needs one more positive term and whether the compulsory origin still suffices on the maximum side.
4. **Common maps, histories and phase.** In the marked chart family the first separate map penalty at one is exactly the bit threshold, although at zero it can occur without any orientation ambiguity. On sampled Jones choices every minimal incompatibility is a pair, whereas a single deterministic calibration can sit on an optimizer boundary. Give one observation of time or sign to a scheduler before fixing the first test, then minimize the remaining worst additive loss with an explicit continuation for every observation. In reverse pool chart records along a sequence of partial readings. Test whether the first irreconcilable physical maps still have pair witnesses after allowing threshold ties and requiring one prefix to support all future gains.
5. **Walsh, phase and live storage.** The 56 core lowers worst regret despite reducing exact simultaneous agreements. The library exclusion already accounts for both possible correction arms. The [history experiments](campaign25_history.md) give the same maximum occupied coefficient count of 1,600 for all seven programs at all nine initial offsets. Add the four new live controls to the phase calculation, retain both orientations and require legal consumption times and common output restorations. In reverse use the scenarios attaining worst regret to price early gate sharing. Try a mixed sum followed by one raw update on each arm, retaining all direct credits and testing whether either intermediate update can be consumed before a reset. Rerun the three XXV rejections and the shared 56 optimum.

## Reproduction

From the repository root, keep the XXIII and XXIV archives and the two real-chain point files. Use the campaign Python environment and C++17. The core verifier needs no numerical optimization packages. The two prerequisite edges are `recovery` before `clocks` and `clocks` before `phase`.

```sh
for panel in wires recovery clocks fox phase walsh
do
  python -B -m composition.campaign25 "$panel" \
    --seconds "/tmp/xxv-$panel-seconds.json" > "/tmp/xxv-$panel.json"
  cmp "/tmp/xxv-$panel.json" "artifacts/campaign25/$panel.json"
done
python -B -m unittest test_composition25_math
python -B -m composition.frontier
```

The commands use the archived prerequisites by default. To run a fully fresh dependency chain, place all outputs in one directory and supply that directory with `--inputs`. Elapsed times are separate. The tests independently reprice orders, rebuild evaluation matrices and all Walsh output columns, check cone minors by a different omitted row and verify product differences in the modular and real certificates. These are finite reproducible calculations, without a proof-assistant formalization.
