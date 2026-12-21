# Campaign XXVIII · Arithmetic, information and continuous costs

[Registered tests](twentyeight/protocol_math.md) · [Scope](campaign28_plan.md) · [Previous arithmetic results](campaign27_math.md) · [Independent checks](../test_composition28_math.py)

These results concern the labelled finite models and the specified continuous clock. A product in the identification tests is a point in a symmetric square, with its overall scale. The factors may still be exchanged or rescaled inversely. No unrestricted circuit exclusion is asserted.

## Wires

[Verifier](twentyeight/wires.py) · [Background scan](twentyeight/wires.cpp) · [Section bounds](twentyeight/sections.cpp) · [Archive](../artifacts/campaign28/wires.json)

### Nine equal-nullity positions

At allowance $b=n$ there are **six successes at length 19**, none at 9 through 18. Each has factored integer cost two and full cost three. Across these six examples there are **2,826,217** violating ideals. The archive also regenerates all 185 eight-position examples with their 7,558 violations and the eight-position mixed exclusion. The pure CZ conversion is a separate question.

Use the [XXV labelled ideal criterion](campaign25_math.md#wires) and [XXVII star search](campaign27_math.md#eight-equal-nullity-positions). The free cyclic factor is $F=1+16z+z^2$ and the nine sorted coloop multiplicities $k_i$ run from one to nine, giving 24,310 tuples. Each of the remaining $n-9$ factors has size $c=2,\ldots,26,29,\ldots,36$, rank $r=\min(c,26)$ and polynomial $1+(r-1)z+(c-r)z^2$. Write $P$ for their product. A mask $J$ selecting $j$ coloop terms contributes to demand minus twice capacity
$$
 \left(\prod_{i\in J} k_i\right)e_j,\qquad
 e_j=P(1)18^{9-j}-2\sum_{d\le n}[z^d]P F^{9-j}z^j .
$$
Let $S=\sum k_i$. Require the origin and all singletons together to violate, and every factored ideal to pass. In particular $e_0\le0$, $e_1>0$, $e_0+81e_1>0$. Also $e_2<0$ since a free extension can contain the star and the pairs through one coordinate. The coefficient distribution of each fixed factor moves weakly upward as its size increases, by its tails at 1 and 2. Hence filling a prefix by the smallest or largest possible remainder gives the respective lower and upper bounds on normalized excess. Degrees already over $n$ contribute demand even when they lose all capacity. Count each skipped multiset once. Signed sums bounded by $100\cdot36^{19}$ fit signed 128 bits.

| Length | Fixed multisets | Visited leaves | Pass first three scalar tests | Pass cheapest omission | Successes |
|---|---:|---:|---:|---:|---:|
| 9 through 17 | 95,548,245 | 564,415 | 0 | 0 | 0 |
| 18 | 350,343,565 | 1,960,249 | 8 | 0 | 0 |
| 19 | 1,471,442,973 | 7,764,484 | 164 | 6 | 6 |

The final two columns count joint choices with the free tuple. Require positive star margin $e_0+Se_1$ and nonpositive margin after dropping the cheapest singleton. For every survivor all larger faces have strictly negative weight. Thus each nonempty factored maximum comes from the origin and eligible singletons. Dropping coordinate $i$ and extending freely through $i$ give respectively
$$
 e_0+(S-k_i)e_1,\qquad
 e_0+k_i e_1+(S-k_i)\max(0,e_1+k_i e_2).
$$
All eighteen are negative. Actual integral point partitions and maximum closure on all 512 cells confirm the box cost two, the star as unique maximizer at two and no violation at three. The latter supplies the matching at price three.

| Nonunit $k_i$ | Fixed sizes | Star margin | Largest nonempty factored excess |
|---|---|---:|---:|
| $2$ | $9,12,13,13,16,19,35,35,36,36$ | 14,788,968,518,541,418 | −179,612,449,698,776,082 |
| $4$ or $2,3$ or $2,2,2$ | $10,11,11,14,15,23,35,35,36,36$ | 84,120,232,358,373,558 | −75,270,281,048,332,042 |
| $3$ or $2,2$ | $10,12,12,14,15,17,35,35,36,36$ | 246,753,031,457,114,458 | −92,957,998,538,914,562 |

Every violation contains the entire star. Extend by faces in increasing mask order only if every immediate predecessor has appeared. Stop at nonpositive margin. By size 10 through 19 the resulting counts are
$$
 (6,136,1260,14133,99505,491057,746865,1458310,14525,420).
$$
For each instance one largest ideal is also verified by inclusion/exclusion from its principal sums. An independent counting argument uses graphs on nine vertices. Let $p,t$ be the cheapest edge and triangle charges in a given instance. Even in the last two cases eight edges overspend, as do six edges and four triangles. Any three different triangles require at least six edges, so at most three triangles can occur and no 4-face is possible. Enumerate the chosen triangles and pay for their union of edges. For each cost $w$ with $h$ remaining edges, multiply the bivariate count by $(1+x y^w)^h$, keeping terms strictly below remaining margin in $y$. This second method reproduces all ten counts. In the last two examples the same margin and factored bound allow 1,313,260 versus 145,050 violations of size seventeen.

### Reciprocal insertion test

Compare the last two instances above in order $k_9=3$ then $k_8=k_9=2$. Use the [positive harmonic insertion rule](twentyeight/harmonics.py). In a violating ideal adjoin all submasks of one requested mask, charging one for each new face. Seek the cheapest way to stop violating. At the star both prices are four, with 28 versus seven minimizing masks. After a common single-edge insertion there are 36 possible histories. In 21 the prices differ and the minimizing sets are disjoint. In seven the prices agree and the sets overlap unequally. The other eight have the same prices and identical ties.

**Even that complete tie information can become insufficient after one further insertion.** Start both at the star plus edge mask 129. The common optimum is three with the unique request 385. Insert 384 in both. The first model now has fee two, still uniquely at 385. The second has fee one with thirteen alternatives, all different from 385. Both remain violating before that repair. The independent test computes missing submasks and charges directly from the 512-cell tables. The distinction here is between physical multiplicities with identical recorded price and decision, using the same two edit labels.

### Nine mixed positions

**No ratio gap is possible** across the 167,672 mixed multisets from the twelve registered types and any contiguous log-concave background. Totals of 9,166,157 lower and 1,031,783 upper accepted boxes close all cases. These bounds cover all positive prices and hence the rounded problem.

For completeness use the [XXVII section argument](campaign27_math.md#eight-mixed-positions). If every factored test passes at a common price but an ideal violates, its off and on sections $L\supset R$ at any axis have $R$ nonempty and proper. For off and on additive excesses $A,B$, the factored tests give
$$
 B(R)>0>A(R),\qquad A(L\setminus R)>0>B(L\setminus R).
$$
At axis $i$ let $d_i=c_i-r_i$ be the nullity. For a mask on the other eight axes form $Q$ by multiplying their cyclic factors or a bare $z$ for each selected coloop. The multiplicities of selected coloops are positive and can be restored separately. By $F_i-c_i z=(1-z)(1-d_i z)$ the sign of $B/k_i-A/c_i$ is that of $[z^b]P Q(1-d_i z)$. At minimum nullity some nonzero mask has negative sign. At maximum nullity the weighted sum on $R$ must be positive.

Set $p_j=[z^j]P$ and $r_j=[z^j]Q(1-d_i z)$ through index 17. Use masks 1 through 255 at minimum nullity for the lower test and 0 through 254 at maximum nullity for the upper test. Replace a positive lower $r_9$ or negative upper $r_7$ by zero. The verifier checks $r_j\ge0$ for $j<8$ and $r_j\le0$ for $j>8$. If $p_{b-8}=0$, contiguous support leaves either only nonnegative terms for the lower test or only nonpositive terms for the upper test. Otherwise write $t,x,y,z,w,v,u$ for successive ratios $p_j/p_{j-1}$ at $j=b-8,\ldots,b-2$, decreasing weakly with zeros beyond the right edge and infinity at the left. Divide by $p_{b-8}$ and bound by
$$
\begin{aligned}
 L_* &= ((r_5 z+r_6)y+r_7)x+r_8+\sum_{j=9}^{17}r_j/t^{j-8},\\
 U_* &= (((((((r_0 u+r_1)u+r_2)u+r_3)v+r_4)w+r_5)z+r_6)y+r_7)x+r_8+r_9/t .
\end{aligned}
$$
The lower bound drops nonnegative terms and uses $1/t$ for all inverse ratios to the left. The upper drops later nonpositive terms and repeats $u$ for the final two ratios. Both are increasing weakly. All lower tests pass at $t=x=128,y=z=0$. Cover $x\le128$ by bisecting the ordered cube, representing $t\ge128$ by 128 and dropping $r_9/t$ for an upper test touching this boundary. In each box either every $L_*$ is nonnegative at the low corner with $t>0$, or at the high corner
$$
 U_*(0)+\sum_{j=1}^{254}m_j\max(0,U_*(j))\le0 .
$$
Here $m_j$ is the product of the maximum permitted coloop multiplicities. This uses the compulsory origin and forbidden top in $R$. Ordered dyadic cells cover equal ratios by choosing a consistent tie side. No box remains at side $1/32$. The integer checks have $|r_j|<2^{45}$. A lower partial value at least $2^{113}$ cannot fall below zero since $9\cdot2^{45}32^{12}<2^{113}$ and the scaled $t$ is at least one. Smaller nonnegative partials can be multiplied by 4096 safely. An upper absolute envelope from the factors is $32^9(128+6)(128+24+9+6/128)^8$, within signed 128 bits. The conclusion depends on the specified type menu.


## Wire recovery

[Adaptive solver](twentyeight/recovery.py) · [Every posterior choice and threshold](../artifacts/campaign28/recovery.json)

**Adaptivity saves no questions at any wire price, even for an arbitrary number $e$ of wrong replies.** For the registered one-error case, the depth needed to attain the fully informed wire price on each family is

| Transcript at $X$ | Zero questions | Three questions | Five questions |
|---|---:|---:|---:|
| Before orientation | 42 | 17 | 4 |
| With later orientation | 55 | 8 | 0 |

Use the [XXVII chart numbers, timing and universal map](campaign27_math.md#wire-recovery). A protocol is a binary decision tree on the three physical predicates, masks 3, 12 and 21 up to complement. At most one site retains its transcript when committing. The wire is fixed in advance. Count one unit per query, measuring the worst depth and attainable wire dimension separately. A private transcript at $Y$, $Z$ or fused $YZ$ alone is worthless, by the same upper and lower bounds as XXVII with $X$ unchanged. Each leaf at $X$ costs the common price for the possible charts there, with an additional split on masks 51 and 12 if orientation will be disclosed before $X$ commits. The old level equations, feasible row selections, single-site obstructions, 1,800 physical predicates and fixed distance law are regenerated.

It suffices to classify costs by their zero-allowance entries. Each possible entry $a$ determines all the others, monotonically.

| $a$ | Separate at allowances 0 through 3 | Fused at allowances 0 through 3 |
|---:|---|---|
| 30 | 30,4,2,1 | 30,2,2,1 |
| 36 | 36,4,2,1 | 36,2,2,1 |
| 60 | 60,6,2,1 | 60,2,2,1 |
| 66 | 66,6,2,1 | 66,2,2,1 |
| 72 | 72,7,2,1 | 72,2,2,1 |

For one error let $c,s$ be the disjoint masks of charts still clean or already requiring one wrong reply. If the answer selects side $p$, the new state is
$$
 (c\cap p,\ (s\cap p)\cup(c\setminus p)).
$$
Discard empty successors. At each depth compare stopping at the price of $c\cup s$ with taking a query and paying the larger child price at one less depth. Every legal first move is tested. The archive retains all optimal successor indices from the 63 roots and budgets zero through five. It also checks all fixed multisets directly by enumerating the radius-one answer balls. The adaptive tables have 2,076 early and 2,093 late states. Their prices agree with fixed schedules for every family and budget.

### Why the equality persists for every error budget

The table checks that every common price is the maximum of its singleton and pair prices. Singleton entries are $30,36,30,36,60,72$. For a desired threshold at least the maximum singleton in the family, keep just the contained pairs priced strictly above threshold. A leaf must avoid each such edge. These are all possible excess pairs before orientation.

| Pair of charts | Price | Separating physical masks |
|---|---:|---|
| $0,2$ | 60 | 3,12 |
| $1,2$ | 66 | 3,12,21 |
| $0,3$ | 66 | 3,12,21 |
| $1,3$ | 72 | 3,12 |
| $1,4$ | 66 | 3,21 |
| $3,4$ | 66 | 12,21 |

Only $1,4$ remains with later orientation. For every attainable threshold the archive checks that either no edge remains, one predicate cuts all edges, or the triangle on $1,3,4$ is present.

* Empty costs zero. For a common cut, repeat the predicate $2e+1$ times. Even two incompatible charts can survive $2e$ adaptive questions by assigning disagreements alternately to each chart.
* With the triangle repeat masks $3,12,21$ respectively $e+1,e+1,e$ times. Every edge receives distance at least $2e+1$. For necessity answer every question by majority on the three charts until one has accumulated $e+1$ disagreements. Each answer spends at most one disagreement in total. If the first elimination occurs on question $j$, the remaining two have spent at most $j-e-1$ disagreements and can stay consistent through another $2e-(j-e-1)$ questions. When they disagree, charge either one with remaining allowance. Thus even after $3e+1$ questions two candidates may remain, proving exact depth $3e+2$.

This lower bound even allows arbitrary binary questions. If a reader must be installed before the family is known, it must separate all listed edges, since each pair could itself be the family. The same proof gives depths $3e+2$ and $2e+1$ respectively. The all-error extension is a deduction from the checked edge classification.

## Clocks

[Boundary and repeat verifier](twentyeight/clocks.py) · [Archive](../artifacts/campaign28/clocks.json)

**None of the previously harmless rank-nine kernels becomes an ambiguity when one factor has zero mark.** This remains true throughout the original nonnegative mixture cone, including products of two zero-mark factors. Adding even one independent zero-mark ray to that face can change the answer for those products.

Use the [XXVII additive channels, prices and punctures](campaign27_math.md#clocks). In coordinates $X=C_0,Y=C_1,Z=C_4,W=C_2-C_0$ all ordinary time rows $c_t$ vanish on $W$ and $p=(1,1,1,-1)$. A gain $g$ reads the product of $c_t+gp$ on two factors. To correct one arbitrary corruption require separation after every pair of erasures. The earlier determinants, interval pivots and lower bounds from positive examples are replayed. The design with three fresh time labels at gains 1 and 2 remains minimal, with six additions. Charging positive times only permits two plus time zero at the previous gain or repeat costs. The unrestricted quadratic control still needs five new labels at one gain. Without the compulsory baseline the minima remain five labels, or four positive labels with normalization.

| Design | Rank ten | Rank nine | Rank nine with time zero already known |
|---|---:|---:|---:|
| Three new times | 1,760 | 60 | 60 |
| Two positive and zero, distinct | 1,710 | 90 | 90 |
| Two positive and zero, repeated | 1,710 | 90 | 90 |
| Linear control | 468 | 0 | 0 |
| Five labels, all choices | 0 | 2,205 | 1,575 |
| Five labels, repeated example | 0 | 190 | 190 |
| Four positive, normalized | 0 | 990 | 990 |
| Four positive, normalized, tripled example | 0 | 276 | 276 |

For every rank-nine case the unique missing quadratic $Q$ is supported on $H=\ker p$ in the basis $x=X+W,y=Y+W,z=Z+W$, and has rank three by the [five-label cofactor certificates](campaign27_math.md#why-some-rank-nine-tables-suffice). Four independent factors would give rank four for a nonzero product difference. Otherwise their span has dimension at most three and must equal the image of $Q$, so **all four** factors must have mark zero. This proves separation even with one arbitrary factor in $H$ per product. In nonnegative chart coordinates only $C_2=x$ and $C_3=y$ have mark zero, leaving a span of dimension two, still insufficient even for four such factors.

### When a rank loss gives a positive ambiguity

For all 21 five-time sets write $Q=a x^2+bxy+cxz+d y^2+eyz+fz^2$. The new interval check gives $d\ne0$ and $e^2-4df>0$. Thus modulo $x$ it splits into independent real linear factors. In any enlarged zero-mark face generated by $x,y,R$ with $R$ independent in $H$, take $P=x+\epsilon(y+R)$ for sufficiently small $\epsilon>0$. Modulo $P$ the binary form is still split, so $Q=P A+BC$. Choose $L=lP+B$ in the relative interior for $l$ large. Then
$$
 P(A-l C+tL)-L(tP-C)=Q .
$$
For $t$ large every factor is in the relative interior. One can also choose all ordinary zero-time readings positive since $c_0(x)=1$. If zero time is known, normalize factors by those readings. Their product scalings match. For the other 630 punctures on five labels, imposing normalization adds a sixth distinct time, which already separates all ternary quadratics. This construction needs both products entirely on the enlarged face.

### Follow-up on the normalized double repetitions

For each of 15 choices of four positive labels use gains $0,0,1,1$ at each, with $c_0$ known. The eight distinct rows together with $c_0$ are independent. Of the 120 erasure pairs per design, 112 preserve all nine rows and eight erase an entire row. **All eight rank-eight cases admit collisions even for strictly positive mixtures.** This resolves the [previously inconclusive ordinary-row deletion](campaign27_math.md#if-the-baseline-can-be-redesigned).

If both copies of a marked row disappear, only three marked linear functionals remain. Take a nonzero $L$ they kill. The [XXVII perturbation](campaign27_math.md#lower-bounds-and-price-conventions) by $WL$ preserves all ordinary and remaining marked readings and normalization.

Suppose both copies of an ordinary row at $j$ disappear. Write $w=-W$ so $p(w)=1$. The pure $Q$ above is still missing. A second missing form is
$$
 R_*=D+wL+w^2,\qquad D\in\operatorname{Sym}^2 H,\quad L\in H.
$$
Choose $c_i(L)=-1$ at the three other positive labels using their certified independent restrictions to $H$. Prescribe $D$ zero at these three and time zero, and $D(c_j)=-1-c_j(L)$. This is possible by the rank-five ternary table. Direct substitution cancels every retained measurement.

For $P$ near $x$ consider the determinant of $Q+sR_*$ modulo $P$, in the quotient basis $y,z,w$. At $(P,s)=(x,0)$ it vanishes. Its derivative in $s$ is the nonzero determinant of the split binary restriction since the $w^2$ coefficient contributed by $R_*$ is one. The implicit function theorem gives $s(P)$ keeping this determinant zero. The same indefinite two-dimensional block persists, so the quotient has rank two and splits. Choose $P$ in the interior of the original chart cone arbitrarily close to $x$ by adding a small positive mixture of all charts. The preceding factor construction, now in the full cone with $Q+s(P)R_*$, gives distinct positive products with identical observations. Their zero-time values agree, so normalization preserves the ambiguity. This is an existence proof without a uniform stability radius.


### Exact arbitrary-error redundancy for two gains

In the redesign with **gains 0 and 1 only** on five bought time labels and no other data, a retained table separates the allowed products **if and only if all five labels remain and at least four labels retain both gains**. This applies to positive products and the original nonnegative boundary.

If a label disappears, split the at most four remaining labels into two sets of size at most two. Choose a nonzero vector in $H$ killed by the ordinary rows in each respective set. Their product vanishes on all retained measurements and the [positive perturbation](campaign27_math.md#if-the-baseline-can-be-redesigned) gives a collision. If at most three labels have both gains, extend these to three and solve $c_i(L)=-1$ there. Prescribe $D$ zero wherever an ordinary row remains and $-1-c_i(L)$ at singleton marked labels. The preceding $Q+sR_*$ construction applies. Conversely any kernel form is $D+wL+a w^2$. Paired readings imply $c_i(L)+a=0$. Four of these force $L=0,a=0$ by the affine determinant on their three ordinary coordinates and one constant. All five labels then see $D$, leaving only the harmless ternary direction. The archive checks all 35 three-row linear and 35 four-row affine determinants by outward intervals.

For $e$ arbitrary corruptions test every $2e$ erasures by the same distance argument. At each label take the total count and the smaller count of its two gains. Every total and the sum of the two smallest smaller counts must be at least $2e+1$. If all smaller counts are at least $e+1$ the cost is at least $10e+10$. Otherwise four labels still need at least $2e+2$ channels each. Thus the exact minimum is
$$
 \boxed{10e+9},
$$
attained by repetitions $(e,e+1)$ at one time and $(e+1,e+1)$ at each other time. **Nineteen channels suffice at one error.** All 210 choices of five labels, exceptional time and thinned gain have 27 safe punctures with four paired labels and 144 with five, 35,910 checks in total.

With normalization and only four bought positive times, the free ordinary zero-time row is a fifth, unpaired label. Every bought time must keep both gains. Each of the eight rows needs $2e+1$ repetitions, giving exact cost **$16e+8$**, in particular 24 at one error. These two minima concern independent channel faults with exact, repeated real measurements. They do not cover simultaneous corruption of all copies of a time or freely varying the gain alphabet.


## Fox H

[Exact reconstruction and signs](twentyeight/fox.py) · [Grid and rank verifier](twentyeight/fox.cpp) · [Punctures and witnesses](../artifacts/campaign28/fox.json)

**The eighteen readings have minimum distance two on the allowed products. A single additional reading $M_{11}$ or $M_{44}$ corrects any one arbitrary wrong reading, including its own.** These are the only successful single coefficients. Among 21 coordinates and 420 signed distinct pairs up to overall sign, exactly 80 repair the table, namely all those touching at least one of these two coordinates.

Keep the [XXVII model and five independent additions](campaign27_math.md#fox-h). The marked vector must be a nonzero nonnegative point in one of the three prescribed planes $H_i$ in $V=\mathbb R^6$. Its partner is any vector. Product coefficients are $M_{ij}=u_i v_j+u_j v_i$ off the diagonal and $u_i v_i$ on it. The original thirteen readings numbered 0 through 12 are followed by $M_{35},M_{24}-M_{34},M_{26}-M_{34},M_{34}+M_{35},M_{35}-M_{66}$. The previous minimum support $2r-1$ for $r$ interchangeable independent backups with reliable originals remains valid. The disjoint support-three example $M_{35},M_{24}-M_{34}$ also remains. The previous positive contractions and cone certificates were replayed separately.

A one-error decoder needs separation after each pair of erasures. The table shows every exceptional original pair in the algebraic test below. Every deletion involving an addition passes. Use one-based vector subscripts and zero-based reading indices.

| Erased | Missing form $Q$ | Changes at those positions | Admissible plane pairs | Positive conjugate choices |
|---|---|---|---|---:|
| 0,1 | $e_4^2-8e_1^2$ | $-12,6$ | 0,1 | 1 |
| 8,9 | $e_4^2-2e_1^2$ | $24,-12$ | 0,1 | 2 |
| 0,9 | $e_2^2+2e_1^2$ | $2,4$ | none | 0 |
| 1,8 | $e_4^2+2e_2^2$ | $2,16$ | none | 0 |

### Exhaustion over the closed cones

For each plane $H_i$, the fifteen-dimensional $H_i V$ is separated under every puncture by rank 15 modulo 1009. These are 459 checks. Two different planes are complementary. For nonzero $u,w$ in the two planes the vectors $u e_m,w e_m$ span dimension eleven since the intersection of $uV,wV$ is the line $uw$. At the remaining sixteen readings put their images into a $12\times16$ table. Its known relation $(w,-u)$ gives the [normalized eleven-row minors](campaign26_math.md#certifying-the-new-reading). Indeed for any eleven columns the signed cofactors are proportional to that relation. The polynomial entries of the relation have no nonconstant common divisor, so the common multiplier is polynomial, of bidegree $(5,5)$ in plane coordinates. All these multipliers vanish precisely when the measured rank falls below eleven.

The dimension of the bidegree space is $21^2=441$. Evaluate on the product of grids $(1,x,y)$ with $x,y\ge0$, $x+y\le5$ integral, and eliminate modulo 1009. The unpunctured table has rank eleven throughout that grid. For efficiency take a basis of its seven-dimensional right kernel. Its exterior coordinates indexed by seven columns give the complementary eleven-column determinants up to a common nonzero factor per grid point and a fixed sign per column subset. This follows by reducing eleven pivot columns to the identity and expanding the remaining minors. At each puncture use the exterior coordinates whose seven columns include both deletions. The different nonzero scalings preserve rank. The largest elimination sum is bounded by $441\cdot1009^2+1009$ within signed 32 bits.

Of the 459 comparisons across different planes, 447 have rank 441. This certifies the full polynomial span in characteristic zero and excludes even complex projective base points. The other twelve, the four pairs above for each choice of planes, have rank 439 after all $\binom{16}{11}=4368$ minors.

For those twelve write $Q=(e_j+\sqrt d\,e_i)(e_j-\sqrt d\,e_i)$. Split the first factor into $u+w$ by the two projections. Each projection of $e_i,e_j$ has rank two by exact elimination. Both conjugate choices therefore give distinct projective addresses $([u],[w])$ where rank is lost. The two evaluation conditions are independent. The modular lower bound 439 proves the characteristic-zero span consists of **all** bidegree $(5,5)$ polynomials vanishing at these two addresses. There is no third base point, since linear forms on the two projective factors separate any distinct pair and one can multiply two such separators and pad to the required degrees. At either known point a product of a simple vanishing linear form with a separator for the other point, again padded, has nonzero first derivative. If the measured rank were at most nine every eleven-minor would vanish to second order, including after local normalization by a nonzero relation coordinate. Hence the rank is exactly ten. The missing direction in $uV+wV$ is exactly $Q$.

For $d<0$ both projected addresses are nonreal. For $d>0$ the archive compares signs of the projected coordinates in $\mathbb Q(\sqrt d)$ exactly, including possible zeros. The three admissible choices in the table are strictly positive after orienting each ray. For the conjugate factor $v$ and suitable signs one obtains $uv-wz$ proportional to $Q$. The substitution $v\mapsto v+t w,\ z\mapsto z+t u$ leaves this difference unchanged. The archive verifies positive partners at $t=1$ for each witness. Thus the failure survives even with both partners positive.

Every single erasure is contained in a successful double erasure. The positive witnesses give distance exactly two, so mixing their two changed readings gives an ambiguous one-error vector. For an added row, it suffices and is necessary that it read both real missing directions nontrivially. If the new row itself is lost, the old single-erasure result applies. This proves the claimed support classification for augmenting this fixed bank. It leaves open joint redesign of a shorter bank.


## Phase

[Conditional and pricing verifier](twentyeight/phase.py) · [Endpoint search](twentyeight/phase.cpp) · [Streamed columns](twentyeight/stream.py) · [Archive](../artifacts/campaign28/phase.json)

Use the [XXVII two intervention windows](campaign27_math.md#phase) at seed 23023, intervention 3, 48 records each and the five specified stage-pair combinations with four sign choices each. The unknown physical time is on the compact interval $[0,1024]$, whole ray or tail $[1024,\infty)$. In formulas below $X,Y$ are the first two clock moments at 1024. The loss is excess against the order or program chosen with full knowledge of the scenario, including time. Acquisition charges are added separately.

### Orbit readings before and after commitment

The scalar is the sum of the reading on actual low-eight record masks, least significant bit first. For a deferred probe the first test is irrevocable, and only records surviving it are read. Only the stated signal is sent to the order selector. The record counter and the invoice are not additional signals. The archive retains all 15 pairs of readings for every probe, its per-record fee and the numbers of survivors for each stage. The first 960 are in [XXVII current order](../artifacts/campaign27/fibres.json), including changes of marker, labels, position, cyclic sum and strand lifts. The next 2,436 use the [degree-four Magnus menu](twentyeight/chiral.py) with its own indices. The twelve-history tasks use the archived decision, count, stage and complete identity labels. Each required distinction must hold in every fibre.

| Reader menu | Split before | Split after test 0 | Decide on twelve | Decide and split before | Decide and split after 0 |
|---|---:|---:|---:|---:|---:|
| Ordered | 46 | 18 | 12 | 12 | 6 |
| Cyclic | 46 | 20 | 12 | 12 | 6 |
| Six lifts | 181 | 93 | 38 | 36 | 21 |
| Cyclic with six lifts | 190 | 142 | 108 | 102 | 90 |
| Magnus through degree four | 2,428 | 2,376 | 0 | 0 | 0 |

Among readings which do distinguish the two windows, the table gives the least worst paid loss **without sign information**. A scalar of fee $f$ costs $48f$ before selection or $n_s(j)f$ on the $n_s(j)$ records surviving first test $j$ in stage $s$. Put $B=-4100+99270X+374934Y\simeq3276.40$.

| Menu | Before, compact and ray | After, compact and ray | Before, tail | After, tail |
|---|---:|---:|---:|---:|
| Skip | 57,321 | 57,321 | 22,356 | 22,356 |
| Ordered | 57,705 | 57,519 | $B+384$ | 22,554 |
| Cyclic | 60,777 | 58,905 | $B+3456$ | 23,940 |
| Six lifts | 60,393 | 58,729 | $B+3072$ | 23,764 |
| Cyclic with six lifts | 81,897 | 68,585 | $B+24576$ | 33,620 |
| Magnus through degree four | 57,705 | 57,497 | $B+384$ | 22,532 |
| Old ordered probe 804, charged per record | 57,753 | 69,991 | $B+432$ | 31,644 |

The best deferred first test in the five menus is 0, with 22 survivors in each stage. For 804 the best separating first test is 7 on the first two ranges and 9 on the tail. The old one-table price convention gives 57,330 and $B+9$ before selection. Its fee is constant, independent of record count. The classical nine-attachment reading 804 gives $39,42$ before the first test but **26,26** after 0. Paying it anyway costs another 198 on both branches. A failed stage probe leaves the order uninformed, so skipping it at the same prefix strictly dominates it whenever selection is optional. This applies to every failed probe since all survivor counts are positive. The table restricts the mandatory purchases to actual splits. The benefits to a controller allowed to skip are obtained by taking the smaller of the attainable purchase and skip prices.

The reverse test asks which second readings preserve the order decision **and** recover the missing labels on the twelve histories while distinguishing the physical stages both before and after 0. In the [independent tests](../test_composition28_math.py) every one of the 108 successful combined currents can be supplemented at minimum per-record cost nine by a degree-four-menu reader. There are **220 common choices** working for all 108. The first is Magnus 39, with stage sums $114,133$ before and $80,89$ after 0. Cost eight cannot distinguish the singleton rotations. This counts a second reading, with the original current already installed. Standalone ordered readers 924 and 928 already recover all twelve. Reader 924 gives $617,618$ and $69,70$. The [separate post hoc degree-nine Magnus signal](twentyeight/chiral.py) also survives, changing from $-5730,-6151$ to $-1048,-1084$ after 0 at cost $22\cdot9$. It is outside the frozen lower-degree menu.

### A signal for the active signs

Order the signs $++,+-,-+,--$. Charge one unit for a single binary predicate. The best full-ray question asks **are both signs negative?** It is physically the test for value one of the label-zero multiplier $(2+u)(2+v)$. Alone it lowers full-ray loss from 57,321 to **53,812**. A witness uses prefix $0,3,10,4$ if yes and $7,0,3,10,4$ otherwise, with increasing unused suffix. On the compact interval its paid value is $53812-131235X-210718Y$. No binary predicate by itself lowers the pooled tail loss. With the window known the same bit gives the best tail value. This time the pre-test window signal matters.

| Binary observation | Full ray alone | Tail with stage given before ordering |
|---|---:|---:|
| None | 57,321 | $B$ |
| $++$ alone | 57,322 | $-4099+59147X+393939Y$ |
| $+-$ alone | 57,322 | $B+1$ |
| First sign | 57,322 | $-4099+59147X+393939Y$ |
| $-+$ alone | 56,091 | $B+1$ |
| Second sign | 56,091 | $-4099+59147X+393939Y$ |
| Sign product | 56,091 | $B+1$ |
| $--$ alone | 53,812 | $-2687+50770X+252386Y$ |

Adding an ordered or Magnus window probe of fee eight per record before selection gives the best binary-sign tail loss **$-2303+50770X+252386Y\simeq2337.59$**. With the twelve-case decision also required an ordered fee-nine probe instead adds another 48. A deferred order cannot recover the tail saving. Even when the sign is read first and the choice to buy a probe is allowed to depend on that sign, the best binary policy on the ray uses the sign alone.

As an additional price comparison, a single scalar revealing the entire label-zero multiplier has three values $9,3,1$. Charging one unit for this wider signal gives 47,590 on the ray without any window reader. Run test 0 first in the $++$ branch and read Magnus 0 at $22\cdot8$ on the survivors, skipping the reading on both other branches. The price falls to **47,040**. Its readings after test 0 are 152 and 150. A full four-valued sign disclosure charged the same hypothetical one unit gives the same optimum. These scalar prices use a different alphabet from the one-bit comparison.

### Certificates for the order policies

Fix an interval, one of the 15 nonempty sign subsets, one of the two stages or both jointly, and one compulsory first test. These are **1,890** problems. At each endpoint compute optimal suffixes on all $2^{14}$ subsets separately per scenario. For a partial order add each optimal suffix cost to the already incurred cost and subtract the unrestricted optimum. The maximum over scenarios and endpoints lower-bounds the loss of every completion. Visit children in increasing lower-bound order, pruning nodes unable to improve the incumbent. When all removable records have been removed, the union of newly paid work for the permanent survivors is independent of the suffix. This visits 11,894 prefix nodes after the Bellman tables. Only one attaining order per problem is needed.

At time zero both moments equal one, and at infinity both vanish. At 1024 the code uses floors at scale $10^{22}$ certified by the [clock intervals](../artifacts/campaign25/clocks.json). Integer charges per scenario sum to less than $3\cdot10^7$. Each endpoint comparison has identical affine coefficients or a scaled gap exceeding $10^9$, larger than the combined rounding bound. Signed 128-bit arithmetic suffices. For **every** selected order the [XXVI secant verifier](campaign26_math.md#a-bound-between-the-physical-samples) compares direct column costs against the entire earlier order envelope, bounding every interior loss by the same endpoint value. Thus the endpoints certify all these Jones optima. The earlier threshold at infinity for the extra two prefixes is rechecked separately, by their strictly positive finite-time excess on higher labels and zero constant term.

For a split before selection, minimize separately over the first test on each signal class, add the reader charge, then maximize over answers. For a deferred split hold the first test fixed across answers, add the actual stage charge and minimize the maximum over that first test. For a sign purchased before either choice, minimize independently within each sign class over skipping, immediate reading, or reading after each first test, then maximize. The archive gives every minimizing first-test index for the conditional subproblems and records the signal masks and policy prices. Branch-specific choices use $-2$ for skip and $-1$ for immediate reading. Slack in an inactive branch can create additional joint ties.


### Input storage and output deadlines

[Residency search](twentyeight/stream.cpp) · [Literal timing replay](twentyeight/stream.py) · [Interior maximum](twentyeight/interior.py)

In the continuous Walsh comparison preserve the 56 ordered pairs and four sign choices, charging each nonzero computed coefficient in its physical column. Use either orientation $j\mapsto j$ or $j\mapsto j\mathbin{\mathrm{xor}}8$, correcting the output signs as before. Inputs can be read on demand. A first load costs no extra unit. Every reread adds one to that column. Emit an output at production, keeping its value only through its last internal read. No intermediate may be recomputed. The minimax benchmark at each capacity is the best allowed plan for that scenario at the **same capacity**.

For a fixed trace consider each gap between consecutive uses of a given input. Retaining the input across the gap occupies one slot between those uses. At every operation count all live intermediates and required operands for the read. Retire final operands, then charge a slot for the write even if immediately emitted. The archive gives the mandatory profile and all optional intervals. Enumerate retained subsets. At minimal feasible cap $k$ for that subset it is maximal under inclusion exactly when every omitted gap intersects a saturated instant. At any larger cap one further gap can be added unless all are retained. The enumeration discards dominated constraints and enumerates every maximal subset at every useful cap. Dropping nonmaximal plans preserves the value since every extra retention reduces cost for all finite times. Counts of optimum plans refer only to this maximal menu. At an infinite-time tie a dominated plan could have the same supremum.

For each scenario keep every potentially minimizing loss form $a+bx+cy$ by dominance on $0\le y\le x\le1$. It suffices to compare $a,a+b,a+b+c$ at the vertices. At both endpoints of each interval compute the least maximum regret, keeping all tied plans. The same vertex rule on *negative* losses bounds every tied plan against every competing plan by a short list of affine forms. The archive gives those lists, the number of winners per program and orientation and a literal retention mask for each. The independent physical walk checks loading, retirement, charges and feasibility for each representative. The XXVI secant bounds prove every endpoint optimum on the whole interval except the case below.

### A strict interior maximum

Under the frozen [XXVII minimum-peak schedules](campaign27_math.md#minimum-peak-under-rescheduling), the mandatory peak equals the no-reload peak for each graph with immediate output delivery. At 20 slots only `parent`, `shared` and `opposite_chain` fit, each in both orientations. At 21 slots all 15 fit. The earlier simultaneous-output lower bound remains 21 under its own conventions.

| Cap | Compact | Whole ray | Tail |
|---|---|---|---|
| 20 | Interior, both `shared` | Same | $6Y$, both `opposite_chain` |
| 21 | $18-95Y$, swapped `attain` | 18, both `attain` | $-1+23X+76Y$, both `independent160` |

At 20 slots each orientation of `shared` has worst loss over scenarios exactly
$$
 27+7x-9y.
$$
It occurs as an actual comparison and dominates every alternative loss on the triangle. At time zero the other four plans already have loss at least 36. **The minimax value is between 27.071938371016533 and 27.071938371016535**, attained at a unique time between 10.45253771798988 and 10.45253771798989. The values at 0, 1024 and infinity are 25, approximately 27.01279, and 27. This is a physical failure of the endpoint prediction that sufficed on the prior menus.

Here is a general derivative test strengthening the [earlier two-sided slope bounds](campaign26_math.md#a-bound-between-the-physical-samples). Write $a=\sqrt{3t/4}$, $c=\sqrt2$, $x=f(a)$, $y=f(ca)$, and
$$
 H(a)=-a(\log f)'(a)=\int_0^\infty \frac{e^{-v}}{1+(v/a)^2}\,dv .
$$
Then $H$ is strictly increasing, and $aH'/H=1-\mathbb E_a v$ by differentiating the equivalent integral $a\int e^{-au}/(1+u^2)\,du$. Here the expectation uses the normalized integrand in $v$. As $a$ increases the ratio of the new density to the old is strictly increasing in $v$. Its covariance with $v$ is positive by taking two independent draws and multiplying their differences. Thus $\mathbb E_a v$ increases strictly and $H(ca)/H(a)$ decreases strictly. Also $y/x$ decreases because $H(ca)>H(a)$. Consequently
$$
 \frac{dy}{dx}=\frac yx\frac{H(ca)}{H(a)}
$$
decreases strictly with physical time. The physical graph $y(x)$ is strictly convex. The loss increases until this slope reaches $7/9$, then decreases. The same argument bounds every affine loss by endpoints and at most one possible interior maximum.

The critical-time verifier brackets the derivative sign on the two displayed rational endpoints with outward integer intervals at scale $10^{48}$. It evaluates the sine, cosine and two integral series through term degree 120 for arguments at most 12. The next alternating tails are below $12^{121}/121!<10^{-48}$. For $\pi$ it uses Machin's formula and 60 terms per arctangent. For Euler's constant it uses the harmonic sum through 4096 and Euler–Maclaurin through $B_8$ with remainder bounded by the next term $1/(132\cdot4096^{10})$. Decimal square root, logarithm and exponential use precision 96 and enclosures expanded by an entire unit of the coarser scale. Finally monotonicity of both moments bounds the price between the bracketing times.

### Index-order delivery

In the [registered follow-up](twentyeight/protocol_math.md#follow-up-registered-after-the-fixed-trace-controls) request outputs in index order, depth-first and left operand first. Retain all old programs and add the four third-update controls below. The signed instructions define the arithmetic graph. The original syntactic release point need not be a barrier in this separate trace experiment. Useful caps are 14 through 30. The enumeration covers 2,080,496 maximal plans over the seventeen capacities and both orientations.

| Slots | 14–16 | 17 | 18–22 | 23–26 | 27–30 |
|---|---:|---:|---:|---:|---:|
| Whole-ray minimax loss | 18 | 22 | 30 | 26 | 18 |

Both orientations of `attain` win on the whole ray at every cap. Both orientations of `independent160` win on the tail, even achieving zero regret at caps 14 and 15. At 30 the optima for all three ranges match the 21-slot fixed trace. The nonmonotone loss is compatible with cheaper executions since additional storage improves the scenario-specific benchmark too.

Capacity alone and reread count alone miss significant differences. At cap 21 graph `attain` has 16 overlapping retention intervals. Any seven can be kept and nine reread. In its first orientation 1,520 of the 11,440 choices minimize whole-ray regret, including mask 823. The superficially equal choice 127 loses at least 32. For pair $(14,4)$, signs $(+,-)$ at time zero, mask 23077 on the same program saves 32 units over 127 purely by changing the retained addresses. This exceeds the optimum 30. Tests compare both charges directly. No claim concerns arbitrary reordering, prefetch beyond the given slots or general recomputation.


## Walsh

[Programs and verifier](twentyeight/walsh.py) · [Projected and signed joins](twentyeight/walsh.cpp) · [Results and signed columns](../artifacts/campaign28/walsh.json)

Use the [XXVII finite mixed-gate model](campaign27_math.md#walsh). Each arm retains a downward closed state of one of 242 signed raw producers. A boundary requests $(n,\sigma n)$ up to simultaneous sign. It may use a raw crossing, a direct mixed result, or a mixed result plus one live signed raw value on either arm. Both components of every mixed gate must be nonzero. A direct match earns one credit, with no repeated credit for a request or gate. Sixteen final output doublings are outside the core.

Two mixed roots $A,B$ each use a raw value on both arms. After signs put
$$
 S=A+B,\quad T=S+h_X,\quad U=S+k_i,\quad V=T+l_j,\qquad i,j\in\{X,Y\}.
$$
Release $S$ after $U$, before evaluating $V$. Corrections, raw choices and orientations are signed throughout. The exclusion test can relax the release constraint since it is necessary even without that deadline. The live examples obey it literally.

### Counting names before the signed test

Retain the 350,457 suffix boundaries, 170,288 distinct sets minimized by continuation cost and 348,332 distinct live name sets. Write $M$ for the number of direct credits and $R$ for the total of the two producer and two suffix prices. The necessary cost test is $R+6-M\le55$. Exchanging arms and negating one arm allows the cheaper producer and cheaper suffix to be put first. Their combined cost is at most 27, hence the raw price at most 19.

On a fixed arm let $k$ count distinct missing names. **There is a joint bound $k+M\le7$.** Draw one vertex per component symbol before evaluating values. Two disjoint edges for the roots use four symbols. The four edges for $S,T,U,V$ form a tree on five symbols, because each update changes one component and introduces one new symbol. A credited edge equates its two endpoint names up to sign. Contracting $M$ edges leaves $9-M$ classes. Two different classes contain the local raw root symbols, unavailable for missing names. Each missing name must occur as the local or opposite component of some gate. Thus $R\le56-k$.

As in [XXVII](campaign27_math.md#necessary-tests), count a repeated demand at both signs twice unless twice the name is live or can occur as a signed sum of two live values on one arm. The far arm can use the whole library for this necessary condition. Indeed two corrections producing opposite signs against the same component must differ by twice the name up to signs, or one request is direct. Two copies of the repeated name alone would require a zero mixed component. For this effective demand $D$ the two roots can cover one local omission each and four other gates at most two each, with one fewer per credit. Thus $D+M\le10$ and $R\le59-D$. If no two missing names have a signed sum or difference locally live then $D\le6$. Keep the earlier regression where even a credited gate can cover an isolated omission.

Call the minimum number of signed raw values needed to express a local name its arity. Test through four exactly with repetitions allowed and use five for everything larger. The two opposite root names need at most two since a local correction is available. The local component of $S$ has arity at most two, and each local update adds at most one. For an opposite symbol use the arity of the local component at the same gate plus one. Taking the largest such bound over its incidences and checking the four templates in both orientations gives at most four names above two, at most three above three and at most one above four. If all seven names are missing the five extended symbols must have distinct names. The local ones are connected along updates by signed raw differences. Every opposite one must have such an edge to a local one through its required correction. Thus the local adjacency graph has a component of size at least five.

The projection tries all four topologies, 64 credit masks and two orientations. It respects component identifications, both correction roles, arity, repeated-label allowances and adjacency of assigned components. Local updates between known distinct labels require an edge. A local correction producing a different known opposite name also requires an edge. The key is lossless, with a leading bit, at most seven six-bit descriptors and at most 21 triangular adjacency bits. Across the cheaper arm 11,502,151,105 pairs reach the price tests, 716,155,314 survive the repeated-demand screen and 41,404,225 reach projection.

### Signed recursion and controls

For each remaining pairing form exact signed components for direct credits and all one-raw corrections on either side of an absent signed request. Record every other absent request supplied by the same choice. Unknown gates are relaxed, so even an uncredited gate can remain hidden if its demand is handled elsewhere. With known roots and sum require the signed sum relation. With one visible root and sum require a possible other raw crossing. For the extended tree compare every pair of visible nodes. Up to their common relative sign each arm difference along their path is zero, one raw value, or a sum of two raw values when its update distance is zero, one or two. Relax distance three. Record all charged column effects of the literal controls. Replay the [prior exclusions and isolated credit](campaign27_math.md#release-and-reset) and preserve the 56-core `attain` control.

| Arms for $U,V$ | Live core | Direct mask | Last read of $S$ | Charges in columns 0,1,8,9 |
|---|---:|---:|---:|---|
| $X,X$ | 62 | 16 | 22 | 53,54,55,53 |
| $X,Y$ | 62 | 48 | 23 | 53,54,54,53 |
| $Y,X$ | 63 | 0 | 22 | 55,55,55,54 |
| $Y,Y$ | 63 | 8 | 23 | 54,54,54,55 |

Every other column costs 50. The opposite orientation permutes by xor 8. The third update immediately follows the last read of $S$ in each given serialization. All four programs have live peak 28 in those serializations and minimum 21 with rescheduling, including the barrier after the mixed gates. The [XXVII retirement search](campaign27_math.md#minimum-peak-under-rescheduling) checks failure at 20 and gives explicit orders and retired addresses at 21. Tests independently execute all columns and walk the live fronts backward. These are simultaneous-output peaks. The separate [deadline comparison](#input-storage-and-output-deadlines) reprices the same arithmetic under the stricter order and input charges.
