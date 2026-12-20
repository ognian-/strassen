# Campaign XXIII · When a common choice is compulsory

20 December 2026 · [Campaign](campaign23.md) · [Frozen choices](twentythree/protocol_math.md) · [Direct checks](../test_composition23_math.py)

**Fourteen copies suffice for a gap requiring four free positions.** All other 166 ideals in the first example fit in two wire states. The remaining one needs three. At five free positions, the equal-nullity condition still follows from the required lower faces of the ideal. The same issue of compatibility occurs in program selection. Four positive Walsh readings can have no common minimizer yet return exactly the correct signed answer.

## Wires

[Search](twentythree/wires.cpp) · [Certificate](twentythree/wires.py) · [All cuts and bounds](../artifacts/campaign23/wires.json) · [XXII conventions](campaign22_math.md#wires)

### Four free positions at fourteen copies

At $n=b=14$ use ten fixed sizes $8,10,10,15,17,17,36,36,36,36$ of ranks $\min(c,26)$ without coloops. Use four free types $(c,r,k)=(18,17,1),(18,17,1),(18,17,1),(18,17,7)$. A zero bit contributes $F=1+16z+z^2$ and a one bit contributes $kz$. The fixed polynomial $P$ is the product of $1+(r-1)z+(c-r)z^2$ for the ten fixed positions. For a downward closed collection of masks, sum its cell polynomials, then divide evaluation at one by the coefficient prefix through the allowance. Round up once.

For the ideal $0,1,2,4,8$ the sum is $P(F^4+10zF^3)$. Its demand is 951,184,223,797,248,000 and its capacity is 475,592,101,110,821,985. **The deficit at price two is 21,575,604,030.** This is the unique failing cut among 167 nonempty ideals. The independent [flow implementation](seventeen/wires.py) reconstructs the original direction partitions, gives a deficient cut at two and confirms sufficiency at three. The archive retains all shapes and actual demands and capacities, plus the old 14-copy three-position control.

Take every multiset of up to eleven fixed positions from sizes 2 through 26 at full rank and sizes 29 through 36 at rank 26. At central allowance seek this shape of price-two failure with four free cyclic parts $(18,17)$ and all 495 sorted quadruples of coloop counts 1 through 9. Use the same monotone suffix bounds as [XXII](campaign22_math.md#a-shorter-obstruction), now on
$$
e_0,\qquad e_0+36 e_1,\qquad
e_j=P(1)18^{4-j}-2\sum_{d=0}^{n}[z^d]P F^{4-j}z^j .
$$
Normalize by fixed demand before comparing suffixes. The probability of a positive degree and the probability of degree two both increase weakly along the size list. Convolution preserves stochastic order. If even the smallest suffix has $e_0>0$ the origin alone fails. If the largest suffix has $e_0+36 e_1\le0$, no eligible star can fail while the origin fits. For each surviving leaf require $e_0\le0$, $e_1>0$, $e_0+36 e_1>0$ and $e_2<0$. The last condition is necessary since a free extension of a three-arm star adds pairs to the four-arm star. Check each positive star against all 80 ideals factoring off a coordinate, using the three largest singleton weights first. All arithmetic fits signed 128-bit integers since the mass of a whole cube is at most $36^{15}$.

Of 7,669,339,132 fixed multisets the search visits 38,370,890 leaves and 463 pass the first three scalar checks. There are zero successes through length 13, 32 at 14 and 146 at 15. A success counts a fixed multiset together with its sorted quadruple. The first 15-copy success has 23 violating ideals. Shortest length here is relative to this menu and test.

### A necessary condition at five positions

Take all 45 free types from XXI, with arbitrary nonnegative contiguous log-concave $P$ starting at degree zero. **At every allowance a strict gain over all factored ideals requires five equal cyclic nullities.** The conclusion holds for unrounded and rounded prices.

Suppose demand less $s$ times capacity is positive on an ideal and nonpositive on all factored ideals. Here $s>0$. Cut along coordinate $i$ into sections $L\supset R$ with $R$ nonempty and proper. Write $A,B$ for the two additive excesses in the zero and one layers. Comparing with $L$ fixed off and with $R$ and $L$ freely extended gives
$$
 B(R)>0>A(R),\qquad A(L\setminus R)>0>B(L\setminus R).
$$
For each remaining mask let $Q$ denote its four factors, replacing every coloop factor by $z$ and retaining its positive multiplier separately. The sign of $B/k_i-A/c_i$ on that mask is the sign of $[z^b]P Q(1-d_i z)$ where $d_i=c_i-r_i$. Indeed $F_i-c_i z=(1-z)(1-d_i z)$. Thus for a smallest nullity some nonzero mask has negative sign. For a largest nullity the sum on $R$, with multipliers, must have positive sign.

Write $p_j=[z^j]P$ with zero extension. For each of the 4,282 unordered mixed multisets among 12 pairs $(d,r-1)$, form
$$
Q(1-d_i z)=A+Bz+Cz^2+Dz^3+Ez^4+Fz^5+Gz^6+Hz^7+Iz^8+Jz^9.
$$
In this formula the letters denote scalar coefficients. Direct multiplication checks $A,B,C,D\ge0$ and $F,G,H,I,J\le0$ on the relevant masks. These are all except zero at the smallest type and all except fifteen at the largest. If $p_{b-4}=0$ only one sign is possible. Otherwise let $t,x,y,v$ be the four successive ratios $p_j/p_{j-1}$ for $j=b-4,\ldots,b-1$. Use $t=\infty$ at the left endpoint of the support and zero for ratios after its right endpoint. Then $0\le v\le y\le x\le t$. Dividing the desired coefficient by $p_{b-4}$ gives the following lower and upper bounds by log concavity
$$
\begin{aligned}
 L_*&=(Cy+D)x+E+F/t+G/t^2+H/t^3+I/t^4+J/t^5,\\
 U_*&=(((Av+B)v+C)y+D)x+E+F/t .
\end{aligned}
$$
Both increase weakly in all four ratios. All smallest-type lower bounds pass at $(64,0,0,0)$, covering $t\ge64$. Subdivide the remaining ordered simplex by bisecting the closed cube and keeping the children with ordered lower corners. Shared boundary points stay in an ordered child. Accept a cube when all fifteen smallest-type lower bounds at the lower corner are nonnegative with $t>0$, or at the upper corner when
$$
 U_*(0)+\sum_{j=1}^{14} m_j\max(0,U_*(j))\le0 .
$$
Here $m_j$ is the product of the largest allowed coloop counts of the types in mask $j$. The zero mask is mandatory in $R$ and the top mask is excluded. Thus this upper test dominates every possible positive contribution while retaining the compulsory zero term. Integer arithmetic after clearing denominators closes all cubes by side $1/64$, with 106,868 lower tests and 17,259 upper tests accepted. A separate direct check uses 7,580 nonempty five-position ideals on one mixed instance at allowances 13, 14 and 15.


## Wire recovery

[Map constructor](twentythree/recovery.py) · [Charts, schedules and integral inverses](../artifacts/campaign23/recovery.json)

Use the [XXII labelled problem](campaign22_math.md#wire-recovery), with a single $XY$ wire, scalar $7^b$ on the whole target and an arbitrary external record per direction word. Keep the sites in $X,Y,Z$ order, or fuse $Y,Z$ as indicated. Start with blocks of size at most two and graft sizes three and $n$, with $n=5,6$. In a three-by-three square take the initial segment of the Newton triangle, the reflected triangle of size three and the remaining singletons. In the first axis split a reflected triangle into its first two points and a singleton. The archive gives the actual points and chart orientations.

| Largest block word | Separate for $b=0,1,2,3$ | Fused | Prefix capacities |
|---|---|---|---|
| $2\times3\times5$ | 30, 4, 2, 1 | 30, 2, 2, 1 | 1, 8, 22, 30 |
| $2\times3\times6$ | 36, 4, 2, 1 | 36, 2, 2, 1 | 1, 9, 26, 36 |

Use zero-based indices for each letter. In a block with largest sizes use row labels $a=(a_1,a_2,a_3)$ and level $h$. The evaluation entry at point $j$ is the product of the three two-variable Newton entries $\binom{j_x}{a_x}\binom{j_y}{a_y}$ in local triangle coordinates. Multiply by $7^{w(a,h)}$ for
$$
 w(a,h)=\sum_i\left\lceil(\deg a_i+h_i)/6\right\rceil .
$$
Translation and reflection within each retained block use integral difference maps as in XXII. Changes at the level site are independent of these chart choices. For positive allowances beyond three, multiply the last decoder at $X$.

**Separate maps.** Contract the all-zero target level and reduce modulo $7^{b+1}$. On one fixed block word any pullback through $Z$ can use at most the rows of degree cost at most $b$ at level zero. The other rows vanish at every level. Count generators in the contracted image as in [XIV](campaign14_math.md#g-direction-copying). Capacity is the prefix of
$$
 (1+z)(1+2z)(1+(n-1)z).
$$
It is unchanged by either graft order and by truncating after every product. Dividing $6n$ by this capacity and rounding up gives the lower bounds. The colour assignment at $Y$ uses exactly this many states. On each colour choose independent Newton rows by unit pivots and recover the identity on those columns. For every $h$, $w(a,h)\le w(a,0)+\#\{i:h_i>0\}$, so these rows suffice for all levels. The exact checks include the off-diagonal zeros.

**Fused lower bounds.** At zero allowance only one source slot per block word survives modulo seven. At $b=1,2$ suppose a single state works. Isolate a word by its external record. Since the required level rank over the rationals is 216, the fused level map on that word must have full rank. Thus $X$ sends that word's whole source level space to the target space marked with this same word. Form an alternating difference over two choices at each of the three letters, at fixed level. It is divisible by $7^3$ since every row of smaller weight depends on at most two letters. Project after $X$ to one corner's mark. Only that corner survives. All its entries still have the divisibility after the fused map, contradicting the target zero-level entry $7^b$. This argument uses the external records.

**Two states attain the fused middle values.** Use level triples in lexicographic order within a fixed number of nonzero entries. For allowance one use the following slots.

* For output zero, the six pairs of the first two letters, numbered $j=0,\ldots,5$, use state $\lfloor j/5\rfloor$ at source $(0,0,j\bmod5)$. The last triangle interpolates at cost at most one.
* Of fifteen outputs with one active level, use state zero for all. Split each of the first twelve by first letter, consuming 24 distinct sources $(0,i,k)$ with $1\le i\le5$, $0\le k\le4$. Split each remaining output by second letter, consuming nine distinct sources $(i,0,k)$ in the same ranges. Two active letters can be interpolated at cost two.
* Assign the remaining 200 outputs to state one, excluding the already used zero source. Sort sources with third level five last. There are 179 sources of maximum weight three for the 75 outputs with budget three. Every other source has weight at most four.

At allowance two use state zero for output zero, separated by the first letter $i$ at source $(0,i,0)$. Assign every other output to state one in the same sorted order. The three arrays `slots`, `bank` and `colour` encode the actual maps. Each slot names the wire state, input and output level indices, and a bank entry. Each bank entry gives the retained records, affordable row indices and the sparse integral left inverse. At $X$ replace coefficient $c$ of row $a$ by $c\,7^{b+\#\{i:y_i>0\}-w(a,h)}$, with $y$ the output level. The fused map keeps only the listed records. All other slots are zero.

Smaller blocks are initial segments, so rows outside them vanish. Restriction therefore preserves every required identity. The verifier checks the three possible intermediate pairs, swaps both grafted axes on the row, column and level labels, and accounts for $216^3=10,077,696$ outputs per procedure after block multiplicities. At $2\times3\times6$ and allowance one, the largest separate block uses 864 slots and 24,666 nonzero coefficients at $X$. The fused map uses 239 slots and 47,295 coefficients. The wire saving increases local arithmetic in this construction. These counts exclude the common basis changes.

## Fox H

[Verifier](twentythree/fox.py) · [Projective scan](twentythree/fox.cpp) · [Interval margins and rank lifts](../artifacts/campaign23/fox.json)

### A larger simultaneous perturbation

Keep [XXII's three scalar rows and normalization](campaign22_math.md#fox-h). With the same two vector readings, every single extra scalar
$$
 (1-s)A\pm sB+\gamma C+E,\qquad
 0\le s\le1,\quad 3000\|E\|_\infty+1800|\gamma|\le1
$$
admits two distinct products of strictly positive real linear forms with equal readings. $C$ is the radicand-one channel of $M_2$, and $E$ acts on the 21 ordinary quadratic coefficients. The old constants were 5000 and 14000. This is a sufficient region. The products may vary with the scalar.

Use the same predictors and integer preconditioner on all 5,092 intervals. Keep the XXII residual, linear and curvature bounds $\beta_a,\ell_a,K_a$ separately in each of the fourteen output rows $a$ of the correction map. Check the preconditioned Jacobian equals $dI$ at the midpoint. With $G_a=2D|W_{a,14}|$, for each perturbation direction of size $\eta$ and XXII's corresponding $z_0,z_1,z_2$, require
$$
\begin{aligned}
 G_a\eta(z_0+z_1 r+z_2r^2)&<(d-\ell_a-K_a r)r-\beta_a,\\
 G_a\eta(z_1+2z_2r)&<d-\ell_a-2K_a r .
\end{aligned}
$$
This avoids combining a large derivative on one row with a large perturbation on another. Check strict positivity and separation of the two first diagonal coefficients on the same cube. Starting from $r_0=1+\lfloor2\max_a\beta_a/d\rfloor$, try floors of $2^j r_0(1+h/8)$ for $0\le h<8$ until a monotone necessary test fails. Use both perturbation limits at the same radius. Select by the larger minimum improvement relative to the old constants. Convexity yields the displayed simultaneous bound. The integer checks accept 646,659 candidate radii. Across both paths the separate minimum limits are $0.0003438470439506278693$ and $0.0005560021536508538261$.

### Rational factors of unbounded height

Take the 24 specified lines spanned by pairs of six-vectors from seed 23013. In each product choose one nonzero factor on any of these rational projective lines. The other factor can be an arbitrary real vector. **On this family equality of $M_0,M_1$ implies equality of the products.** This includes all positive rational combinations on each line. It leaves unrestricted rational factors open.

Let $A_u$ be the 13-by-6 linear map on partners from the independent observation rows. For two distinct projective points $u,v$ the concatenation $[A_u,A_v]$ has the commutation relation $(v,-u)$. Rank eleven suffices. For two distinct points on the same line an invertible linear change between the two bases preserves rank. All 24 generating pairs have exact rank eleven. This also establishes rank six for any individual $A_u$ on them, by extending its argument to a basis. For distinct lines the four generating vectors are independent in all 276 pairs.

For each pair of lines and each of eleven primes through 47, check every pair of projective points $(1,a)$ and $(0,1)$ on the two parameter lines. Each rational parameter pair has primitive integer representatives and reduces to a tested pair at every prime. One prime with no drop certifies the whole rational family for that line pair. All pairs have at least seven successful primes. The 3,039,312 tested pairs give 321 modular drops. The explicit integer lifts using least nonnegative residues all have rational rank eleven. Their ranks only verify those lifts. The uniform conclusion uses the other primes. The seven-mode minor control gives 50, 125 and 252 in degrees three to five.


## Clocks

[Sampling and decisions](twentythree/clocks.py) · [Arb calculations](twentythree/clocks.sage) · [All grid scores and inverses](../artifacts/campaign23/clocks.json)

Use the [XXII fourteen-copy three-position control](campaign22_math.md#a-shorter-obstruction), with the fixed eleven-factor polynomial $P$ known and each of the eight free cell polynomials $H$ unknown of degree at most six. For each cell sample seven times. In the first model observe the free polynomial before the fixed graft. In the second observe the whole product under a shared draw, divided by $P(1)$. For $Q=1$ and $Q=P$ respectively the observation matrix is
$$
 K_{ij}=\sum_d [z^d]Q\,L_1((d+j)t_i)/Q(1),\qquad 0\le i,j\le6.
$$
This distinguishes sampling the free part from reading a product with known background. Both use the XI clock at $u=1$.

For $J_{ij}=[j\le i]$ minimize $\|T\|_\infty$ with $T=JK^{-1}$ over 126 specified grids. Include zero in every grid. The positive samples are the old six multiples of 28.381, or $2^h$ times the integers from one to six, their reciprocals, or the first six powers starting at zero of 2, 4 or 16. Use every integer $-16\le h\le8$. Each winner is separated from every other candidate by certified intervals at 384 bits. This comparison uses the inverse alone.

| Observation | Six positive times | Old prefix gain | New prefix gain | New $\kappa_\infty(K)$ | Absolute error per reading allowed |
|---|---|---:|---:|---:|---:|
| Before graft | $1/1024,1/64,1/4,4,64,1024$ | $2.1201\,10^{12}$ | $<1,686,199$ | $<20,748,574$ | $10^{-7}$ |
| Whole product | $1/16384,1/1024,1/64,1/4,4,64$ | $3.2838\,10^{18}$ | $<64,389,939,744$ | $<809,645,254,702$ | $10^{-12}$ |

The old gains are rounded upwards. All residual norms $\|TK-J\|_\infty$ are below $10^{-45}$. At the quoted errors every recovered prefix differs from its true integer by less than half. A separate integer replay widens the archived readings by the full error, multiplies by the outward-rounded weight intervals and verifies the rounding on every cell. Each cell needs 49 multiplications and 42 additions with seven accumulators. Differencing the prefixes supplies the original histogram. After multiplication by $P$, all 19 cuts agree with the original 14-copy prices.

The archive also gives a direct linear decision certificate. For candidate price $s$ apply the row
$$
 P(1)T_6-s\sum_{d=0}^{14}[z^d]P\,T_{\min(6,14-d)}
$$
per cell, using zero-based row indices. Sum over each ideal and allow adversarial errors bounded by the row one-norm times the number of cells times the error per reading. To certify three states require one positive excess at two and all negative excesses at three. The first test limits the direct certificate to about $6.02\,10^{-10}$ before graft and $2.51\,10^{-14}$ on the product. Rounding the integral prefixes permits larger errors here. These are sufficient tolerances for the stated procedures.

**Unresolved observations at higher noise.** Keep all seven nonzero masks unchanged and change the origin histogram by a signed $z^a(1-z)^k$ of degree at most six, retaining nonnegative coefficients and equal total demand. This is a control on the larger class of integral cell histograms. Its realizability by a direction partition is open. Among the 21 tested changes taking the price from three to two, the following suffice.

| Model | Change to the origin | Half maximum separation of observations | Ambiguous at error |
|---|---|---:|---:|
| Before graft | $+z^3(1-z)^3$ | $<0.001526$ | $0.002$ |
| Whole product | $-(1-z)^6$ | $<0.000001117$ | $0.000002$ |

In both cases the midpoint is an admissible observation at either true price. The interval between certified recovery and certified ambiguity remains open.

## Phase

[Four corners](twentythree/phase.py) · [Jones order optimizer](twentythree/phase.cpp) · [All orders, ties and responses](../artifacts/campaign23/phase.json)

Use the actual Jones and Walsh programs as cost functions. For an address $m$ in the four-bit cube let $\chi_i(m)=(-1)^{\langle i,m\rangle}$. For any fixed program with nonnegative cost vector $c$ take the four readings
$$
 B_{s,t}(c)=\sum_m c_m(2+s\chi_i(m))(2+t\chi_j(m)),\qquad s,t\in\{1,-1\}.
$$
Each weighting is strictly positive and integral. Choose the canonical program minimizing $\sum c_m$ before applying signs. The signed average of the four readings is $\sum_m c_m\chi_{i\oplus j}(m)$. For each of 225 pairs of nonempty characters compare to choosing a new minimum at each corner.

**A complete compatibility test.** Let $p$ be the minimum cost at constant unit weight and $p_{s,t}$ the four minima. Define $g=16p-\sum p_{s,t}$. Since the sum of the four vectors of weights is constant 16, $g\ge0$. If it vanishes, every optimal constant program attains all four minima and every common minimum is constant-optimal. If it is positive the intersection is empty. This gives the entire intersection size even for highly tied Jones orders. The four signed deficits may cancel while $g$ remains positive.

| Program and intervention | Unit price | Empty intersection | Wrong signed reading | Maximum $g$ |
|---|---:|---:|---:|---:|
| Jones width, original | 357,639 | 225 | 225 | 101,698 |
| Jones width, shift four records | 449,966 | 225 | 225 | 207,380 |
| Jones calibrated, original | 230,204 | 225 | 225 | 148,978 |
| Jones calibrated, shift four | 218,371 | 216 | 216 | 126,197 |
| Walsh changed registers | 806 | 176 | 120 | 32 |
| Walsh all operations | 1,200 | 0 | 0 | 0 |

For Jones use the [XXII batch generator](twentytwo/comparisons.py) at seed 23023 with parameter 16 and positions modulo sixteen within each 48-record window. Compile the 14-test order lattice separately for the sixteen classes. Transform the 16 costs of each of 114,688 edges by the Walsh transform. Each corner uses the four coefficients at $0,i,j,i\oplus j$. Compute minimum, lexicographic first order and number of ties by backward dynamic programming on the 16,384 prefixes. Each panel solves 901 such programs including the constant control, visiting 103,333,888 edges. Recompute the cost of each distinct returned order directly on the original rows. The order banks contain 26, 42, 17 and 17 entries. For example $i=j=1$ gives 357,639 for the first signed reading and 343,359 after optimization at each sign.

For Walsh use the three new circuits below and their conjugates exchanging the two input arms and reversing the minus outputs. Count registers changing from zero on each of sixteen input impulses, including scales. Every circuit has 75 operations. On $i=1,j=8$ the four frozen readings are 3,222, 3,226, 3,226 and 3,222. The separate minima are 3,216, 3,216, 3,222 and 3,222. The signed average changes from $-2$ to zero. On 56 more pairs the intersection is empty yet the signed answer stays correct.

Finally transport the second character by each power of a four-cycle. Compare with conjugating only the second power by the interchange of bits zero and one as in [XXII](campaign22_math.md#phase). Both systems have traces $(16,2,4,2)$ and inverse symmetry. The archive maps every character under both systems to a replayable corner table. Changing the second power changes 180 of the 225 fixed Jones readings on each panel, and 180 after optimization. For moving Walsh these counts are 150 and 122 respectively. Even the uniform charge changes 24 readings because transport can change whether the two characters coincide.


## Walsh

[Programs and bounds](twentythree/walsh.py) · [Signed supply scan](twentythree/walsh.cpp) · [Circuits, scores and witnesses](../artifacts/campaign23/walsh.json)

**The enlarged library still has minimum 56 core operations plus 16 output scales.** Include all [XXII alternatives](campaign22_math.md#walsh). In the new case take two raw mixed roots, then two additions of signed raw names to any earlier mixed parent on either arm. Both components must stay nonzero. Retain the old ordinary crossing, one raw correction or direct match. Sums of mixed parents in the new two-update topology and larger raw libraries are outside the bound.

The old 56 replays in full. Three new live programs cost 59 each, including two halvings and excluding the final sixteen scales. For example take $X_1+Y_1$, $X_1-Y_1$, add $X_2-X_1$ to the first, then add $Y_2-Y_1$ to its result. The last gate gives the second plus crossing. The fork uses $X_1+Y_2$ as the common parent, with increments $X_2-X_1$ and $-Y_1-Y_2$ on the two branches. The third program updates $X_1\pm Y_2$ separately by the same $X_2-X_1$. All ordered outputs and scales are checked independently. The best cost conditional on using exactly the new topology is left open between 56 and 59.

### Charge the same parent on both suffixes

Use the [XXII scores](campaign22_math.md#two-suffixes-share-each-mixed-gate). The shorter suffix has scores $x,y$ on the two arms. Each includes its crossings and every live raw dependency on that arm, even if needed only on the other suffix. The longer scores are $x+\delta,y+\delta$. Let $M$ be the number of early gates replacing a crossing directly. Price at most 55 requires $x+y+\delta\le51+M$. Equivalently the two savings
$$
 S_X=56-2x-\delta,\qquad S_Y=56-2y-\delta
$$
must sum to at least $10-2M$.

An omitted name is required on a suffix and absent from the live raw calculation on the arm in question. To serve it, a mixed gate must carry it on its opposite component. If its local component has $k$ terms, the omitted name has a supply of at most $k+1$ raw terms. If the same gate serves it on both suffixes the gate must supply both signs of that name with the same component. Direct supply of one sign requires a live double for the other. Thus a gate supplies at most one omission per suffix. On a given arm count the candidate gates, including repetitions, after removing any whose opposite name is already raw on this arm.

Use the following consequences of [XIX](campaign19_walsh.md#finite-bounds), [XX](campaign20_walsh.md#single-arm-bounds), [XXI](campaign21.md#d-four-independent-early-walsh-gates) and [XXII](campaign22_math.md#scan-conventions-and-negative-controls).

* For zero and one omissions the scores are at least 28 and 27 respectively. For two, three or four omissions supplied in two terms each the score is at least 28 less the omission count. This still holds with one three-term supply among two or three omissions.
* In the latter cases no single parent can cover both signs at a short score through 26. With only one candidate, using it twice at 27 also fails, by the one-omission tests for a raw parent, a two-term parent or a direct supply with live double.
* Consequently in these cases saving is at most the number of candidate gates. At short score through 26 add the lower bounds on the two omission counts, namely $28-x$ and $28-x-\delta$. Even a negative summand is valid. For short score 27 the claim follows from $S_X\le2$ and the single-candidate test. With no candidate both scores are at least 28.
* A useful extra restriction concerns the pair $(A,v),(A+h,v)$ when the updated gate has a direct credit. If both gates are used on the first arm for omissions, they must supply opposite signs of $v$. The correction from the root for the matching sign is already available as $h$, so the root could supply both signs. The two-sign exclusions therefore apply even with two different gates. If saving equals the candidate count, the shorter score is at most 26 and the preceding counting bound applies, every candidate must be used. In particular a duplicated pair of this kind prevents equality.

A credit on a root unused by either update reduces to [the three-gate case](campaign20_walsh.md). Its name is raw on both arms so ordinary crossings can replace its other uses at no extra price. In the following shared-root cases take the other root uncredited.

### Additional projections

The scanner uses the same 242 producers and 350,457 boundaries as XXII. The 170,288 distinct sets of required names reduce to 168,736 at tail cutoff 26. For every set retain the minimum tail. Enumerate omitted subsets and require every other name live. Charge the union of the dependency masks. Reject an alleged omission made live by that union. Construct four-term supplies from pairs of signed pair sums. For fixed purpose delete dependency supersets. This leaves 143,526 of 2,143,589 distinct masks summed across lists. Four independent producer controls agree with and without pruning. Direct signed tests requiring a shared parent use the original decompositions.

| Row | Full omission list and additional restrictions | Minimum through cutoff 26 |
|---|---|---:|
| 0 | 4, 2 | 26 |
| 1 | 4, 2 with both signs from the independent raw parent | None |
| 2 | 3, 3, 2 | 24 |
| 3 | As row 2 with both signs on the two-term supply from a raw parent | 26 |
| 4 | As row 2 with both signs from one two-term component | None |
| 5 | As row 2 with one direct two-term supply and a live double | None |
| 6 | Two three-term supplies sharing one signed pair sum, both corrections nonzero | 25 |
| 7 | As row 6 plus an independent two-term supply | 24 |
| 8 | As row 7 with both signs from the independent raw parent | None |

For rows 6 to 8, write the common component as the first omitted name plus a signed correction. Match this sum to every raw pair and check both relative signs for the second correction. A zero correction is already covered by the earlier bounds involving a shorter supply. The relaxed three-omission minimum 24 actually survives this common-parent test. Row 7 has 6,464 surviving assignments. The independent Python check recovers the first minimum using unpacked eight-dimensional coordinates. Producer 241 scores 24 and [XXII row 0](../artifacts/campaign22/walsh.json) gives producer 160 a score 25 at the same tail eight and required addresses, even with the same three projected omissions. Pricing both suffixes separately at these scores would suggest 53. They are projections. The signed reuse tests below preclude that price.

### Exhaustion by topology and credits

The table gives upper bounds on $S_X+S_Y$ at each possible number of credits after removing a credited unused root.

| Topology | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Both updates on one arm | 9 | 7 | 5 | 3 | 0 |
| Opposite arms, separate pairs or a fork | 8 | 7 | 5 | 3 | 0 |
| Alternating chain | 9 | 7 | 5 | 2 | — |
| Required for cost at most 55 | 10 | 8 | 6 | 4 | 2 |

**One arm.** Put both updates on $X$. Every local component on $Y$ is raw and each credit removes that gate as a candidate there, hence $S_Y\le4-M$. Only two distinct names can be absent on $X$. A shared root gives supplies 4 and 2 or shorter, so $x\ge26$ by row 0. For separate updates the supplies can both have length three, giving $x\ge25$ by XIX. At 25 both must actually use three terms. Equality $S_X=6$ would require two scores of 25, hence both signs through each updated parent, excluded by XIX scan 8. This suffices at zero credits.

With at least one credit in the separate case, either one name is already live or one supply shortens to two, so $x\ge26$ again. At two credits, saving four on $X$ requires both scores to equal 26 and both suffixes to omit both names. For a shared root the independent raw parent cannot supply both signs by row 1. For separate updates any credited root removes its name, and a credited update triggers the duplicated-pair exclusion. At three credits only one distinct omission can remain. In the shared case this is the independent root. In separate pairs it must come from an uncredited root with a credited child, because both credited roots would leave no omissions. Two scores of 27 would require both signs by the root or by the matching child with a live double, excluded in either case. Four credits leave no omissions.

**Opposite arms without a chain.** Each projection has at most three distinct omissions and at most one three-term supply. For separate pairs a credited root removes three candidates across both arms, counting also its child on the unchanged side. A credited child removes one more on the other side. For a fork, the root would remove four, and each child removes one on the side where its own component is raw. These removed slots are distinct. At two credits with neither root credited both children must match. Equality in the remaining six slots requires three savings per arm, hence a short score through 26 and every slot used. On each arm this requires both signs from a duplicated root and matching child, already excluded.

**Alternating chain.** Write the gates
$$
 (A,v),\quad (P=A+h,v),\quad (P,W=v+k),\quad (C,u).
$$
On $Y$ the candidates concern $A,P,C$, with at most one three-term supply, so $S_Y\le4$. On $X$ the possible omissions are $v,W,u$ with supplies 3, 3, 2. At zero credits, a single parent cannot cover both signs at scores through 25. For two omissions use XIX scans 3 and 8. For three use rows 3 to 5 above when the middle and last gates supply the two three-term slots. If $v$ uses the raw root there is at most one three-term slot and the XXII exclusions apply. Thus $S_X\le4$ unless a score 24 occurs. A 24 requires all three omissions and three different parents. The longer suffix has at most one parent left and costs at least 27. This gives $S_X\le5$ even in this case.

With any credit the ordinary counting bound applies again. A root credit makes $v$ live. A middle or final credit expresses $v$ or $W$ by the two raws in $P$. For a middle credit $P$ is live on $Y$, removing two slots. A root credit removes two on $X$ and one on $Y$. With just the final credit $P=\pm W$, saving four on $Y$ would require both the middle and final gates for $P$. Their local components there are $v$ and $v+k$. The duplicated-pair exclusion applies. This handles one credit. With two credits including the root at most five slots remain. With the middle and final credited, $P=\pm v=\pm W$. Only two names can be absent on $X$ and $S_Y\le2$. Saving four on $X$ would require the independent raw parent to handle both signs at 26. With all three credits only the independent root remains a candidate on either arm. These alternatives exhaust the two-update model.


## Clock weights expose all 56 hidden Walsh changes

The six panels suggested a further [joint control](../test_composition23_math.py) on the existing archives. Freeze the first chain program as the reference. Give impulse $m$ the additional weight $\mathbb E[q^{|m|}]$ for any random variable $0\le q\le1$, before minimizing at each positive corner. Here $|m|$ counts the set bits. Let $D$ be the resulting signed average with separate minimization minus that of the reference. **For every one of the 56 incompatible pairs with zero original signed error,**
$$
 D\le -(1-\mathbb E q).
$$
Hence every such clock with positive probability below one exposes all 56 changes. The conclusion depends on the specified six programs, impulse charges and choice of fixed reference.

To verify this, take the difference of each charge vector from the reference. Only addresses $0,1,8,9$ can differ. The distinct differences on those four addresses are
$$
 (0,0,0,0),\quad (1,-1,-1,1),\quad (2,-1,-2,1),\quad(-1,0,1,0).
$$
Only bits zero and three of the two characters matter. Restricting to these bits, 24 ordered pairs give $(0,8)$ or its reverse and 32 give $(1,9)$ or its reverse. Exchanging the characters leaves $D$ unchanged. For each of these two cases multiply the four charge differences by the four positive weights at one corner. A resulting vector $(d_0,d_1,d_8,d_9)$ has price
$$
 d_0+(d_1+d_8)x+d_9 y,\qquad x=\mathbb E q,\quad y=\mathbb E q^2 .
$$
At each corner take the minimum over the four vectors. The signed sum of the four minima is $4D$. The inequalities $0\le y\le x\le1$ and $y\ge2x-1$ hold because $(1-q)^2\ge0$. Inside this polygon, intersect every pair of price equality lines from the four corners, including the boundary lines. On each resulting polygon $4D+4(1-x)$ is affine, so its vertex values suffice. The rational check `test_every_clock` finds 11 and 17 distinct intersection points respectively and no positive value. Equality is attained when $q=0$.

The independent `test_clock_switch` takes the before-graft scales above. For every one of the 56 examples the six nonzero readings differ in disjoint intervals. Applying the same inverse to the reoptimized signed samples and rounding gives a wrong prefix at **every cutoff zero through five**. The total at cutoff six is recovered. This failure occurs with the certified clock intervals alone, before adding measurement noise. The inverse expects one polynomial to have supplied all observations.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

* **Wires and set unions.** Four singleton faces can force an extra state even when every other ideal fits. Conversely, the compulsory origin excludes mixed nullities at five positions. For six positions bound positive sections together with every compulsory lower face. Seek the first equal-nullity five-position excess against all factored ideals. Feed the first excess to the editable union model as an adversarial set of faces. Feed actual edited lower sections back to the sign bound. A strict excess on mixed nullities or a change invisible to the stored face set separates the two rules.
* **Record recovery and clock accuracy.** Seven readings can certify a hard price, while replay of a decoder uses the labelled interpolation rows. Use the two graft orders as a controlled ambiguity test under bounded clock errors. Require either a common attaining map on every compatible labelled instance or a pair with equal admissible readings and disjoint feasible maps at the same price. In reverse, constrain the noisy histogram search to the actual block charts and test if this removes the two unresolved tails.
* **Fox H and projection.** A modular test on projective lines now covers infinitely many rational factors. A real interval proof covers a different set of observation directions. Next intersect those questions by continuing positive real collisions with a factor restricted to a rational plane and testing every projective parameter over small prime fields. Try a pair of projective planes or two lines with a shared point. A modular rank loss needs a rational lift or another prime to resolve the whole family. A positive real witness can select which directions deserve the more expensive arithmetic checks.
* **Phase, Jones and Walsh.** The 56 invisible changes give a signed test for clock-dependent optimization. Transfer the polygon test to Jones optimizer ties, first with two labelled degrees and a common calibration. In reverse, impose the Jones intersection test on schedules of Walsh corrections and ask whether a single signed ordering works across scales. Extend the fourth mixed operation to a sum involving an already updated parent and determine whether exactly two raw updates can attain 56. Require either a common program with ordered replay or a certificate that the remaining independent optima cannot be combined. Track unchanged signed averages separately from actual compatible assignments.

## Reproduction

Run at repository root with the archived campaigns through XXII, Python 3.11 or later, a C++17 compiler and SageMath with Arb. The interval calculation was checked under SageMath 10.9. The six drivers use the shared campaign interface. The joint control reads `phase.json` and `clocks.json` in the checked-in archive. The separate timing files are host observations.

~~~sh
out=$(mktemp -d)
for panel in wires recovery fox clocks phase walsh
do
  python -B -m composition.campaign23 "$panel" --inputs "$out" \
    --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
  cmp "$out/$panel.json" "artifacts/campaign23/$panel.json" || exit 1
done
python -B -m unittest -v test_composition23_math
~~~
