# Campaign XXVII · Arithmetic, information and continuous costs

[Registered tests](twentyseven/protocol_math.md) · [Scope](campaign27_plan.md) · [Previous arithmetic results](campaign26_math.md) · [Tests](../test_composition27_math.py)

These deductions use the existing finite models. The signed circuit exclusions concern the stated templates. Clock and Jones costs use the physical clock curve. A product means a point of the symmetric square throughout the identification tests. Readings need only determine that point. Reciprocal rescaling or interchanging the factors need not be observable.

## Wires

[Verifier](twentyseven/wires.py) · [Background scan](twentyseven/wires.cpp) · [Section bounds](twentyseven/sections.cpp) · [Archive](../artifacts/campaign27/wires.json)

### Eight equal-nullity positions

At allowance $b=n$, the first success in the registered star search occurs at **17 positions**. There are 15 successes at 17 and 170 at 18. On every success the best factored integer cost is two and the full cost is three. The new archive also rechecks the [seven-position controls](campaign26_math.md#wires), all 2,791 instances and 625,659 violations. The separate pure CZ calculation uses different maps.

Use the [XXV labelled ideal model](campaign25_math.md#wires). The eight free positions have cyclic polynomial $F=1+16z+z^2$ and coloop multiplicities $1\le k_1\le\cdots\le k_8\le9$. All 12,870 such tuples are allowed. The other positions have sizes $2,\ldots,26,29,\ldots,36$, rank $r=\min(c,26)$ and fixed polynomial $1+(r-1)z+(c-r)z^2$. Write $P$ for their product. A mask $J$ selecting $j$ coloop terms contributes to demand minus twice capacity
$$
 \left(\prod_{i\in J} k_i\right)e_j,\qquad
 e_j=P(1)18^{8-j}-2\sum_{d\le n}[z^d]P F^{8-j}z^j .
$$
A star consists of the empty mask and all singletons. A factored ideal can omit one coordinate entirely or freely extend an ideal along it. If the star violates and all such ideals pass, then $e_0\le0$, $e_1>0$, $e_0+72e_1>0$ and $e_2<0$. These follow from the origin, the star and the free extensions containing every singleton and all pairs through one coordinate. The normalized tail probabilities at degrees one and two of each fixed factor increase with size. Convolution preserves this ordering. Thus at a prefix the smallest remaining types bound normalized $e_0$ below and the largest bound normalized $e_0+72e_1$ above. The scan counts each skipped branch by its multiset multiplicity, including the terms of a partial product whose degree already exceeds $n$. Integer masses and signed sums in this search are bounded by $100\cdot36^{18}$, within signed 128-bit arithmetic.

| Length | Fixed multisets | Visited leaves | Pass the first three scalar tests | Pass cheapest omission | Successes |
|---|---:|---:|---:|---:|---:|
| 8 through 16 | 95,548,245 | 561,118 | 0 | 0 | 0 |
| 17 | 350,343,565 | 1,952,779 | 5 | 16 | 15 |
| 18 | 1,471,442,973 | 7,746,418 | 109 | 240 | 170 |

The last two columns count joint choices with the free tuple. Let $S=\sum k_i$. After requiring positive star excess $e_0+Se_1$, omission of the cheapest singleton must leave nonpositive excess. Test each free extension through one axis of the smaller star. Every survivor has strictly negative excess at **every** mask of size at least two. This reduces the exact best nonempty off and free costs at axis $i$ to
$$
 e_0+(S-k_i)e_1,\qquad
 e_0+k_i e_1+(S-k_i)\max(0,e_1+k_i e_2).
$$
All sixteen are nonpositive. The archive checks maximum closure by flow on all 256 masks at prices two and three for every instance. The star is the unique maximizer at two. At three there is no violating ideal. By the original integral matching criterion this supplies a decoder at three. The principal box lower bound and the point partitions are replayed directly for representatives at each length and extension status.

For example, take seven multiplicities one and the eighth eight, with fixed sizes $6,7,9,23,24,36,36,36,36$. The star's excess is $113123796581144$ and the largest nonempty factored excess is $-378423428841928$. Any violating ideal contains the star by the omission test. Add further masks in numerical order only when all immediate predecessors are present. Stop at nonpositive margin since every addition has negative weight. The sizes of violating ideals in this example have counts $1,21,210,1330$ at sizes nine through twelve. Across the 185 instances they have counts **185, 1,216, 2,920, 3,237** respectively, 7,558 in total. Exactly 47 instances have only one violation. For each instance one largest ideal is also verified by inclusion/exclusion of its maximal masks using principal sums. The search makes no assertion about shorter witnesses with a different required ideal or different fixed positions.

### Eight mixed positions

**For a nonnegative log-concave background $P$ supported on a contiguous interval beginning at zero, a strict gap against every factored ideal at eight free positions from the XXI menu requires equal cyclic nullities.** The proof is independent of the allowance and price. All 75,360 mixed multisets close. There are 4,578,658 accepted lower tests and 603,680 upper tests, counting accepted boxes.

Here are the changes to the [seven-position argument](campaign25_math.md#seven-mixed-positions). Compare additive demand minus $s$ times capacity at $s>0$. In each position write the violating ideal as nested sections $L\supset R$, off and on, with $R$ nonempty and proper. Let their additive measures be $A$ and $B$. The off and free tests give
$$
 B(R)>0>A(R),\qquad A(L\setminus R)>0>B(L\setminus R).
$$
Write $d_i=c_i-r_i$ for the nullity. For a mask of the other seven positions let $Q$ multiply their seven cyclic or coloop factors, with a bare $z$ in a coloop and its positive multiplicity outside. The sign of $B/k_i-A/c_i$ at that mask is the sign of
$$
 [z^b]P Q(1-d_i z)
$$
by $F_i-c_i z=(1-z)(1-d_i z)$. Thus at a minimum-nullity position some nonzero mask has negative sign. At maximum nullity the weighted sum on $R$ must be positive.

Set $r_j=[z^j]Q(1-d_i z)$ for $0\le j\le15$. For lower bounds use all masks except the origin at minimum nullity, replacing a positive $r_8$ by zero. For upper bounds use all except the top at maximum nullity, replacing a negative $r_6$ by zero. After these changes multiplication verifies $r_j\ge0$ for $j<7$ and $r_j\le0$ for $j>7$. If $p_{b-7}=[z^{b-7}]P=0$, contiguity leaves either nonnegative lower terms alone or nonpositive upper terms alone. Otherwise write $t,x,y,z,w,v,u$ for successive ratios $p_j/p_{j-1}$ at $j=b-7,\ldots,b-1$, in decreasing order, with infinity at the left endpoint and zeros beyond the right. After dividing by $p_{b-7}$ use
$$
\begin{aligned}
 L_* &= ((r_4 z+r_5)y+r_6)x+r_7+\sum_{j=8}^{15}r_j/t^{j-7},\\
 U_* &= ((((((r_0 u+r_1)u+r_2)v+r_3)w+r_4)z+r_5)y+r_6)x+r_7+r_8/t .
\end{aligned}
$$
The lower bound drops nonnegative terms and uses $1/t$ for all inverse ratios to the left. The upper drops later nonpositive terms and repeats $u$ for the next ratio. Both increase weakly in every variable. Direct evaluation gives $L_*\ge0$ at $t=x=128,y=z=0$ for every case. Thus it suffices to cover $x\le128$, representing $t\ge128$ by its lower endpoint and dropping $r_8/t$ in any upper test touching that boundary.

Bisect the ordered cube, retaining both sides of dyadic boundaries, until all 127 lower bounds hold at the lower corner with $t>0$, or at the upper corner
$$
 U_*(0)+\sum_{j=1}^{126}m_j\max(0,U_*(j))\le0 .
$$
Here $m_j$ multiplies the maximum permitted coloop counts. The origin is compulsory in $R$ and the top mask is excluded. No box remains at side $1/64$. For the scaled integer checks $|r_j|<2^{42}$ is verified. In the lower Horner computation a partial result at least $2^{113}$ cannot be made nonpositive by the remaining terms, of total scaled magnitude at most $8\cdot 2^{42}\cdot64^{11}$. Smaller nonnegative results can be multiplied by 8192 safely. The upper sums are bounded in absolute value by $64^8(128+6)(128+24+9+6/128)^7$ using the coefficient envelope with multiplicities. Both fit signed 128 bits. The conclusion applies to ratio gaps and rounded costs within this menu.


## Wire recovery

[Verifier](twentyseven/recovery.py) · [Prices and every address choice](../artifacts/campaign27/recovery.json)

Use the [XXVI orientation](campaign26_math.md#wire-recovery), with charts numbered $0,\ldots,5$ in order fine five and six, flipped five and six, coarse five and six. On a given nonempty family $A$ let $C(A)$ denote the common price. Let $I(A)$ be the maximum of the two prices with the orientation disclosed, dropping empty parts. Both are vectors over allowances and fusion. The wire dimension is fixed from the start.

| Maps fixed before orientation | Remaining site | Exact price |
|---|---|---|
| $X,Y$ | $Z$ | $C(A)$ |
| $X,Z$ | $Y$ | $C(A)$ |
| $Y,Z$ | $X$ | $I(A)$ |
| Both maps in the fused version | None | Fused $C(A)$ |

In fact the price depends only on the information at $X$. If the chart classes visible when choosing $X$ form a partition $\mathcal P$, then for arbitrary chart information at the other sites the exact price is
$$
 \max_{B\in\mathcal P} C(B).
$$
The information here selects a map and the same map must work on every record on the indicated charts. All point labels and external records remain as in XXV.

**Upper bound.** The [XXVI universal letter rule](campaign26_math.md#a-map-at-y-that-never-needs-the-address) for $Y$ depends only on the available wire size and allowance. It includes a two-state superposition in the construction at size 66. Keep $Z$ unchanged on levels. For each of the ten distinct separate allowance and wire combinations in use, the verifier collects **every** address mask of every family with common price no larger than this wire. All 239 mask checks embed in a certified domain. The XXV and XXVI decoders and the products of their inverse rows with the evaluation matrices are recomputed, with the level factors $7^{b+|\mathrm{supp}(h)|-w(u,h)}$ on eligible rows. Select the corresponding columns at $X$ for the records of the known class. For fusion use the same zero-allowance rule and the full two-state or one-state schedule above it.

**Lower bound.** Even giving the other sites the full chart while keeping $X$ fixed on $B$ cannot improve $C(B)$. At zero the surviving origin columns of $X$ have to contain the union of all marks jointly, also after fusion. At two and higher a single chart attains the bound. The same holds for fused allowance one. At separate allowance one a single chart or a pair with opposite assignments already forces the full price. The archive gives such a subfamily in every case. On a pair the other sites can be completely arbitrary on each side under the [XXVI inverse-level obstruction](campaign26_math.md#why-a-fixed-x-cannot-exploit-the-bit). This suffices even for any further refinement of the information owned by those sites.

In detail, pull output level zero back by the invertible rational level map of each side. An inverse coefficient of valuation at most zero exists, and a negative valuation would require at least thirty unit marks from at most six origin columns. If both can use input zero, reducing the identity modulo 49 requires the common prefix capacity. The only possible positive input with one state too few has six states, 36 marks and levels $(0,0,k)$ for $1\le k\le4$. The six eligible last-axis Newton rows give an isomorphism modulo seven onto these 36 marks. A conflicting mark at the same last index then forces its state coefficients to vanish modulo seven, ruling out the disjoint opposite half. The eight larger-family controls are $10,11,14,15,26,27,30,31$ in bit-mask notation. For the last four the 66-point opposite side loses the last Newton row, leaving capacity 60. The verifier retains these controls even where a smaller pair suffices.

### One retained bit

An early address is a chart predicate read once. Charge one bit for a nonconstant predicate separately from the wire price. For an address retained at $X$ before commitment split $A$ on it and take the maximum of $C$ over those parts. If $X$ learns the orientation later and also receives the retained bit, split each part again on orientation. A bit privately retained at $Y$ or $Z$ with unchanged information at $X$ is worthless by the same theorem. These formulas distinguish a public bit remembered through the late choice from a bit available only to the early maps.

All 1,800 physical tests ask whether a single letter belongs to one slot of one axis. Up to complementation their chart masks are 0, 3, 12 and 21 with frequencies 1,720, 36, 36 and 8. Also test all 31 nonconstant binary predicates up to complement and the no-bit option. For **every** family some physical test simultaneously attains all unrestricted one-bit minima. Savings relative to the corresponding price without the bit are as follows. The four entries are the separate savings at $b=0,1$ without orientation available at $X$, then at $b=0,1$ with orientation available there. For fusion keep the zero-allowance entries and use zero savings at all positive allowances.

| Savings | Families |
|---|---:|
| $0,0,0,0$ | 42 |
| $6,0,0,0$ | 4 |
| $6,0,6,0$ | 4 |
| $6,1,6,0$ | 4 |
| $30,2,0,0$ | 5 |
| $36,3,0,0$ | 4 |

**Post hoc universal installation test.** Installing one reader before even knowing the family changes the answer. The best globally fixed predicate misses the family-specific one-bit optima on four families, masks 24, 25, 28 and 29. This is attained by masks 3 and 28, the first physical. A retained alphabet that always achieves the fully informed wire price needs **three symbols**. Charts 1, 3 and 4 are pairwise incompatible at zero since the two-chart common price strictly exceeds the maximum individual price in each pair. The three symbols fine, flipped and coarse suffice because the two last-size choices inside each class are nested for the common capacity. In binary hardware any two distinct nonconstant physical predicates work, verified on all families. This is a fixed information alphabet with the wire still priced for the given family.


### Faulty readers and the incompatible triangle

The [faulty packing test](campaign27_history.md#packing-with-one-erasure-or-one-wrong-answer) includes genuine triple obstructions. Here pairwise checks suffice, giving a sharp law for fixed readers. The six incompatible pairs are $(0,2),(0,3),(1,2),(1,3),(1,4),(3,4)$ in chart-index notation. Every subset avoiding those pairs has its common price equal to the maximum of its individual prices, as verified on all 63 subsets. Thus for an installation serving every family each possible transcript may retain uncertainty precisely when it contains no incompatible pair.

With $t$ arbitrary errors and $e$ known erasures set $d=2t+e+1$. Two binary words have a common possible transcript exactly when their distance is below $d$. Erase up to $e$ differing positions and split the remaining disagreements between the two error budgets. The converse follows by counting changed positions. Hence every incompatible pair must have distance at least $d$. The incompatible triangle forces at least $\lceil3d/2\rceil$ binary readings since a single binary predicate contributes at most two to the triangle's total distance. This bound is attained for every $d$. Repeat the three physical predicates 3, 12 and 21 in that order, stopping at the bound. Every incompatible pair differs on at least two of the three predicate types. The two least frequent types together occur at least $d$ times. The archive checks all feasible received transcripts for the honest, one-erasure and one-wrong cases, costing **2, 3 and 5** binary readings respectively. This assumes independent query positions and precommitted tests. Their prices are numbers of readings.

## Clocks

[Verifier](twentyseven/clocks.py) · [Punctures, interval pivots and kernel determinants](../artifacts/campaign27/clocks.json)

Use the [XXVI additive mark](campaign26_math.md#clocks). Write the independent chart columns as $X=C_0,Y=C_1,Z=C_4,W=C_2-C_0$. Ordinary readings $c_t$ at $0,1/1024,1/64,1/4,4,64,1024$ all vanish on $W$. The mark $p$ reads $(1,1,1,-1)$. A channel of gain $g$ returns the product of the readings of $c_t+gp$ on the two factors. The baseline has seven ordinary readings and $c_0+p$. A fault changes **any one** returned scalar arbitrarily. We require uniqueness for products of strictly positive mixtures. The main result holds with or without normalization.

**Count the distinct time labels used by additions, then positive gains. The optimum is three time labels and two gains.** Six additions attain both minima, using gains 1 and 2 at any three distinct positive times. If only positive time labels cost, the optimum is two positive times plus additional use of time zero. With distinct channels use three gains 1, 2 and 3 at all three times including the original mark. Independent repetitions permit gains $1,1,2$ instead. For arbitrary symmetric quadratics the corresponding optimum is five distinct added time labels, with a single unit gain and five additions.

### Why some rank-nine tables suffice

A one-error decoder exists exactly when every twice-punctured observation table separates products. Two codewords coinciding there would give a single received vector within one change of each. Conversely a feasible product matching all but at most one received value is unique by any two such matches. This also specifies an exact decoder by discarding each candidate bad position in turn, solving for a positive product and checking the other entries. It assumes exact real feasibility. It gives no numerical stability bound.

In the basis $X,Y,Z,W$ the full quadratic dimension is ten. The pure ternary space with coordinates $X+W,Y+W,Z+W$ lies in $\ker p$ and evaluates on any mixed channel exactly as on its ordinary part. On any five time labels the ternary quadratic table has a one-dimensional kernel. For each of the 21 sets take the [old cofactor vector](campaign25_math.md#a-sharp-distinction-for-positive-products) $(a,b,c,d,e,f)$ in degree-two order and verify
$$
 \det\begin{pmatrix}2a&b&c\\ b&2d&e\\ c&e&2f\end{pmatrix}\ne0
$$
by interval expansion. Its lift therefore has rank three with image equal to $\ker p$. It cannot be the difference of two products of strictly positive mixtures. Four independent factors would give rank four. Otherwise their span has dimension at most three and must equal the image, forcing every factor to have zero mark. Strict positivity gives each a positive mark. Consequently a rank-nine table on these five labels still determines the admissible product. This is a distinction between separation on positive products and injectivity on the whole linear space.

For each puncture the verifier eliminates on ten degree-two columns, using outward interval operations at denominator $10^{54}$, storing the pivot indices and a strict lower bound on their absolute sizes. At the baseline constructions the rank-nine cases occur exactly on erasing two ordinary readings outside the mixed labels. In that case precisely five labels survive. Every other puncture has full rank. The earlier three-addition and four-addition controls are regenerated, including all 20 triples and 15 quadruples.

### Lower bounds and price conventions

The ordinary rows kill every $WL$. If fewer than four independent mixed functionals survive, choose a nonzero linear form $L$ they all kill. For an interior mixture $P$ and small positive $\epsilon$,
$$
 (P+\epsilon W)(P+\epsilon L)-P(P+\epsilon(W+L))=\epsilon^2 WL
$$
gives distinct positive products with the same readings. Their coefficient-sum products agree since $c_0(W)=0$, permitting normalization. This proves that at least six mixed channels including the original mark are necessary. The span of mixed functionals has dimension at most one plus the number of mixed time labels. Delete the original mark and another channel. At least three added labels are necessary. With exactly three, each must appear at least twice and one common gain would leave at most three independent rows after deletion of the original mark. These are the time, gain and length lower bounds attained above.

Charging only positive times permits two of them if time zero is reused. Each of the three mixed labels must then have at least three channels to withstand two losses. Thus eight additions beyond the original mark are necessary, with at least three gains when channels must be distinct. If repeats are available at least two gains remain necessary by the dimension argument. For arbitrary quadratics any design using at most five mixed labels allows deletion of two unmarked ordinary times, leaving a nonzero lifted ternary kernel. The baseline must therefore reach at least six mixed labels. Five new unit channels suffice at every five positive times.

| Design | Choices checked | Rank-nine deletions | Rank-ten deletions |
|---|---:|---:|---:|
| Three positive times with gains 1 and 2 | 20 | 60 | 1,760 |
| Time zero and two positive times with gains 1, 2 and 3 | 15 | 90 | 1,710 |
| Same with gains 1, 1 and 2 | 15 | 90 | 1,710 |
| Five positive times at unit gain | 6 | 0 | 468 |

### If the baseline can be redesigned

Without compulsory readings and without normalization, **five time labels** are necessary. On four or fewer labels split them into two sets of size at most two. Choose nonzero $L_i\in\ker p$ killed by the ordinary rows in set $i$. The product $L_1L_2$ vanishes on all available gains. Using the preceding perturbation with $L_1,L_2$ in place of $W,L$ gives a positive ambiguity. At the five-label minimum each label needs at least three channels. At any five labels gains $0,1,2$ attain this bound with all 2,205 punctures across the 21 choices of rank nine. Allowing repeated readings, gains $0,0,1,1$ at the first five times give 190 more successful rank-nine punctures. Repeats assume individual channel faults.

**Post hoc normalization test.** If normalized products are required, $c_0$ gives product one for free, with no possible corruption. The same lower bound now counts this known time, so at least four further labels are necessary. With at most three others the perturbation also matches $c_0$ and normalization preserves the ambiguity. Gains $0,1,2$ at any four positive times attain the bound. All 990 punctures are rank nine with the known row. With one positive gain and repetitions, taking $0,0,0,1,1,1$ at the first four positive times gives 276 successful punctures. Double repetitions in this example leave rank eight after deleting both first ordinary copies. The rank-nine proof then ceases to apply. No positive-product collision is inferred solely from that rank.


## Fox H

[Verifier](twentyseven/fox.py) · [Contraction centres](twentyseven/fox_roots.txt) · [Cone certificates](twentyseven/fox_cones.txt) · [Archive](../artifacts/campaign27/fox.json)

Retain the [XXVI thirteen readings](campaign26_math.md#fox-h) as reliable. The first marked vector is a nonzero nonnegative point of one of the three selected planes. Its partner can be any real vector. Let $M_{ab}$ be the physical coefficient of the product, $u_av_b+u_bv_a$ for $a<b$ and $u_av_a$ for $a=b$, using one-based indices. A backup may use coefficients $0,1,-1$. Count its number of nonzero entries. Each backup by itself alongside the original thirteen must determine the product, even at the boundary of the closed cones.

**Use $M_{35}$ and $M_{24}-M_{34}$.** Their total support **three** is optimal for distinct readings up to sign, for independence modulo the original rows and even for disjoint supports. If repetition is permitted the minimum is two by reading $M_{35}$ twice. If both backups must avoid $M_{35}$, take $M_{24}-M_{34}$ and $M_{26}-M_{34}$ at cost four, allowing the two rows to share $M_{34}$.

### Complete signed two-term classification

The unique successful coordinate is $M_{35}$. All twenty competing coordinates still have certified collisions. Of $2\binom{21}{2}=420$ signed pairs up to overall sign, exactly **six** succeed. Two are $M_{35}\pm M_{56}$, since $-M_{56}$ is already measured. Four give new directions.

| New reading | Zero-based coefficient indices and sign | Subregions | Maximum depth |
|---|---|---:|---:|
| $M_{24}-M_{34}$ | $8,12,-1$ | 68 | 7 |
| $M_{26}-M_{34}$ | $10,12,-1$ | 76 | 14 |
| $M_{34}+M_{35}$ | $12,13,1$ | 84 | 9 |
| $M_{35}-M_{66}$ | $13,20,-1$ | 87 | 9 |

The four rows together with $M_{35}$ raise the rank of the original stack from 13 to **18**. The first two give the two disjoint-support choices alongside $M_{35}$. All other signed pairs with $M_{56}$ reduce to failed coordinates. The sum $M_{46}+M_{55}$ is measured up to sign and the original positive collision applies. This leaves 375 failures requiring fresh witnesses.

**Consequence for multiple backup losses.** For $1\le r\le5$ interchangeable backups linearly independent modulo the original readings, surviving loss of **any $r-1$**, cost exactly $2r-1$ in total. Choose the successful coordinate and $r-1$ rows from the table. At most one independent successful row can have support one. In particular three independent rows of support cost five correct one arbitrary wrong backup by taking the product on which two surviving readings agree. Conversely one wrong backup among three requires distance three on every original fibre, hence separate success for each row. This statement keeps the thirteen original readings reliable.

### Verification

The three self-plane ranks, complementarity, three real comparisons, seven earlier cone functionals, both first-coordinate boundary tests, 94 earlier subregions and all old coordinate failures are regenerated. Only comparisons between the first two planes require new positive certificates. The candidate search used real feasibility and linear programming. All accepted signs are rechecked with integers.

For each winning row append it to the old measurement and form the $12$ by $14$ stack $T$ of the images of $u e_i,w e_i$. Its trivial relation $(w,-u)$ leaves rank at most eleven. Before measurement the rank is eleven for independent marked vectors, since $uV\cap wV$ consists of multiples of $uw$. Preserving eleven therefore suffices. For each omitted column triple $a<b<c$ use the normalized minor
$$
 (-1)^{j+13+a+b+c}\det T_{\widehat{6+j},\widehat{a,b,c}}/u_j,\qquad u_j\ne0 .
$$
Here the indices are zero-based. The [cofactor argument and exact interpolation](campaign26_math.md#certifying-the-new-reading) give polynomial functions of bidegree $(5,5)$. The [integer implementation](twentysix/cone.cpp) verifies the exact divisions, evaluates on the 21 degree-five grid points of each triangle, and reconstructs every monomial coefficient up to a common positive scale. Each of the four groups in `fox_cones.txt` contains twelve prefix trees, one per pair of fan triangles in XXVI order. A split `-1 h i j` replaces vertex $i$ and then vertex $j$ in the two children by the midpoint on side $h$. Each leaf lists a term count followed by signed index-multiplier pairs on the 364 minors. Substitution of a midpoint clears a denominator of 32. The children cover the parent including every boundary. All **138,915 coefficients on 315 leaves** are strictly positive. Independent tests expand signed determinants by rows in a sample leaf inside each of the 48 roots.

Each row of `fox_roots.txt` holds the signed pair, fourteen free-coordinate indices and eighteen integers for the centre. Append that pair equation to the original thirteen equations. For the Jacobian on the free coordinates check $BJ=dI$ exactly with $d>0$. With $\beta=\|BF\|_\infty$, bound the quadratic remainder after multiplication by $B$ by $Cr^2$ on the sup-norm box, summing absolute coefficients in the free variables. Verify
$$
 \beta+Cr^2<dr,\qquad 2Cr<d,\qquad r=2+2\lfloor\beta/d\rfloor .
$$
The frozen-Jacobian correction contracts the box into itself. The equations are homogeneous, allowing integer centres at different scales. Transform back through the two planes, including the common partner scaling $10^{15}$. Interval margins certify strictly positive marked coordinates and a nonzero discrepancy in $M_{35}$. Adding $tw$ to $v$ and $tu$ to $z$ leaves the difference $uv-wz$ unchanged. Each archived integer shift makes both partners strictly positive over its entire box. Thus all 375 failures persist even with positive partners. No accuracy or conditioning guarantee follows for measurements with real noise.


## Walsh

[Live programs and release traces](twentyseven/walsh.py) · [Projected and signed joins](twentyseven/walsh.cpp) · [Archive](../artifacts/campaign27/walsh.json)

Use the [XXVI core model](campaign26_math.md#walsh). Each arm starts from a downward closed state of one of 242 producers. A suffix requests signed pairs $(n,\sigma n)$ up to simultaneous sign. A request can use raw values, a direct mixed result, or a mixed result plus one live signed raw value on either arm. Both components of every mixed gate must be nonzero. A direct match earns one credit, with no repeated credit for a gate or request. Sixteen final scale restorations are charged separately.

For two mixed roots $A,B$ built from one raw value on each arm, let $S=A+B$ after signs. Set $T=S+h_X$ and now put both updates on the **same arm**, with $U=T+k_X$ or $U=S+k_X$. Check both arm orientations and both correction roles. The two new menus **exclude cost through 55**. Combining them with the retained earlier menus, the minimum in this union is still 56. This gives no exclusion for unrestricted signed circuits or requests with two successive corrections.

| Fifth gate | Oriented checks | Masks reaching signed recursion | Survivors | Live control cost |
|---|---:|---:|---:|---:|
| $T+k_X$ | 75,616 | 138,684 | 0 | 62 |
| $S+k_X$ | 75,512 | 138,372 | 0 | 61 |

### Necessary tests

The 350,457 suffix boundaries give 170,288 distinct sets after minimization of the price at each request set. Producer states yield 348,332 distinct signed live name sets with the eight inputs always present. With $M$ direct credits the sum $R$ of both producer and both suffix costs must satisfy $R+5-M\le55$. By exchanging arms and negating one arm, the cheaper arm and cheaper suffix may be put first. Their combined price is at most 27 and their raw price at most 19 since each suffix costs at least eight.

At a local arm count missing names. A double demand at opposite signs costs two unless twice that name is available as a signed sum of two live values or a single live double on the appropriate arm. The far arm may use any producer in this relaxation. Indeed two corrections producing opposite signs against the same component must differ by twice the name up to signs, or one request is direct and the other needs its double. Two identical copies of the missing label alone would force a zero mixed component. For the resulting count $D$, the two roots can cover one local omission each and the three remaining gates two each, with one fewer per credit. Thus $D+M\le8$ and $R\le58-D$. Call two names adjacent if a signed sum or difference is locally live. Two distinct omissions on one gate require adjacency. In the absence of an edge $D\le5$. A credited extended gate may still supply a single isolated omission.

At most **six different names** can be missing on one arm. The roots offer two opposite names. The three extended gates use three symbols on the changing arm and one symbol on the unchanged arm. A missing name can be the local component or the opposite component requiring one local correction. The two root omissions each have local arity at most two. The other four roles on the changing arm have arities bounded by $2,3,4,3$ for a chain. On the unchanged arm these bounds are $3,4,5,2$ since an opposite name can use the correction. Siblings only decrease the bounds. Thus at most three names can require arity at least three, at most two arity at least four and at most one arity at least five. Test signed arities through four exactly and relax every larger one to five.

With six distinct omissions the changing-arm names of $S,T,U$ form a path of local adjacencies, and the remaining opposite symbol needs an edge to that path. On the unchanged arm instead all three opposite names need an edge to the one common local symbol. In either case some adjacent pair has union of neighbourhoods of size at least four. The projection also merges symbols of each directly credited pair and checks consistency of assigned names, signs and available correction roles on each arm. These are necessary tests. They allow hidden gates to remain undetermined.

The scan bounds 5,429,662,428 cheaper-arm pairs, of which 1,551,657 reach projection. Only 6,706 cheaper states with suffix choices remain across 1,120 suffix pairs. The opposite-arm search yields 60,200 pairings before splitting by orientation and type. For each absent signed request generate the exact pair and every pair differing from it by a single signed live raw correction on either arm. Record all requests each such pair can meet. Require direct credits to be distinct. For each known gate test signed parent equalities whenever its inputs are known. Compare $S,U$ for the chain and $T,U$ for siblings even if the intermediate is hidden. After normalizing the unchanged component, the difference must be a sum of two signed live values on the updated arm, with repetition permitted. Unknown values relax these conditions. Exhausting the relaxed recursion with no survivor excludes a literal program within the bound.

### Release and reset

For the controls set
$$
 A=x_1+(y_2-y_1),\quad B=x_2+y_1,\quad S=A+B,\quad T=S-x_2,\qquad
 U=T+(x_2-x_1)\ \text{or}\ S-x_1 .
$$
Then $T-(y_2-y_1)=x_1+y_1$ and $U=x_2+y_2$. Both controls earn mask 16, pass the projected and signed tests outside the rejection budget and complete every requested suffix with all gates live. Inputs have indices 1 through 16. The chain reads $S$ last at gate 22, releases it there and resets at the boundary after gate 23. Siblings need $S$ through gate 22, their last mixed gate, and release it after that read before resetting. The archive lists every retired name after each read. Both given serial programs peak at 29 live names with reuse of dead slots. These traces give feasible orders, without a claim of peak minimality.

The 67-operation regression with an isolated omission and five credits uses a chosen suffix one above its cheapest equivalent. The literal cost remains 67. The earlier opposite-arm checks, XXV and XXIV exclusions and both mask-11 accounting descriptions of the 56 core are rerun. Independent tests execute all input columns and verify no retired operand is read again.


### Minimum peak under rescheduling

For comparison with the phase bank the [joint verifier](twentyseven/phase.py) also solves a stricter storage problem after the initial traces. Charge all 16 inputs from the start, every intermediate through its last read and all 16 outputs through completion. A read may release a slot before writing the new value. Forbid recomputation. In this model **all 15 programs have minimum peak 21**, independent of physical orientation. The same-arm witnesses still attain 21 when every mixed prefix operation including the release of $S$ must precede all suffix gates. The 29 above is the peak of one listed order.

To prove the bound, memoize by the set of unexecuted gates. This determines all live values because every gate is used and each output is retained. A ready gate that releases any operand can always go first. Move it forward from a feasible completion. The intervening gates still have every operand, and the newly live result takes at most the place of the released operand which previously had to stay live that long. This remains true when the gate is ready under an extra precedence constraint. Thus take the first such gate whenever available. Otherwise branch on every ready gate provided a slot remains. Exhaustion at 20 excludes smaller peaks. The archive retains all 17 successful orders at 21 and every last read, with a second test walking those dependencies backward. This comparison concerns the given fixed arithmetic graphs. Streamed loads and immediate output disposal give different storage objectives.

## Phase

[Conditional and expanded solver](twentyseven/phase.py) · [Results and interval certificates](../artifacts/campaign27/phase.json)

Use the [XXVI continuous minimax problem](campaign26_math.md#phase). A schedule covers every hidden pair and sign in its family. Its regret is its largest excess over a schedule chosen separately at each scenario. Write $X=x(1024),Y=y(1024)$ for the two higher moments. Infinity denotes the limit $x=y=0$. Reconstruct the old sample conflicts, both program menus and the signed Jones results, including the 22,356 joint tail loss and all 7,247,894 minimizing orders.

For clarity about interpolation, for each fixed candidate and alternative the loss has form $a+b x+c y$. Use the [derivative proof](campaign26_math.md#a-bound-between-the-physical-samples) bounding $70\,dy/dx$ between 49 and 100, with upper bound 50 on the tail. Where $b+c\,dy/dx$ has fixed sign the appropriate endpoint bounds it. Otherwise write the linear part in $y-Hx$ and $y-Lx$ using these upper and lower slope bounds, and bound each monotone term at its own endpoint on each interval between samples. First obtain a lower bound from both endpoints of the requested time range. Check all surviving schedules on the entire range with these upper bounds. The legacy Jones pass includes the Bellman and rounding-band checks over all $14!$ orders and direct evaluation of both windows. The continuous certificates for the extended Walsh bank compare every surviving program against every alternative. An endpoint lower bound alone would not justify interpolation.

### One observation before the first test

Use intervention 3 at seed 23023 on the 48 original records and the same five pairs by stage. Keep the low eight bits of each actual failure mask, least significant first. Encode zero and one as matrix labels 2 and 3. Place $D_+$ first, then take the left-nested commutator with those eight matrices. Sum entry $(1,3)$ over the records. The price convention is **nine attachments for this one ordered observation**, with one attachment priced as one additive regret unit in the paid comparison. The table shows both amounts so other constant prices can be used. The observation receives the failure masks as inputs. Acquiring them by executing the unknown order would be a different model.

The result is 39 initially and 42 after the shift. On just the label-zero records responsible for the limiting Pareto conflict the sums are 2 and 3. On the [earlier controls](campaign26_history.md#chiral-ordered-readings-and-a-single-reset) the four phase and insertion values are $627,1203,628,1204$ at size 431 and $671,1247,672,1248$ at size 461. Of the 240 full-word probes, including the unmarked controls, 46 separate the stages. Four also separate all four states on both controls. The current sum over cyclic rotations costs 72 attachments without sharing and yields 381 and 387 on the actual windows. See the [cyclic controls](../artifacts/campaign27/chiral.json) for the corresponding old histories. This is an ordered observation. It has no assumed invariance under braid basing or reduction.

Within a separate shorter menu the least stage-only cost is two. All 260 successful two-attachment parameter choices are stored, including the unmarked positions 0 and 1 with labels 2 and 3 giving $-2,-3$. Proper subsets cannot see the earlier parity states, since completion in either parity class has equal multiplicity. These cheaper choices fail that additional requirement.

The observed class gives the stage while leaving the sign, time and active pair hidden. Thus the exact conditional optimizers are the two separately pooled minimax solutions. Every unlisted suffix is free after the displayed prefix. Their componentwise minimizing policies count $(9!)^2$ on the first two intervals and $8!9!$ on the tail. This counts policies minimizing **within both classes**. An objective allowing slack on the cheaper class may admit additional policies.

| Time | Initial prefix | Shifted prefix | Without observation | After observing | Including nine |
|---|---|---|---:|---:|---:|
| $[0,1024]$ | $0,3,7,10,4$ | $0,7,3,10,4$ | 57,321 | 57,321 | 57,330 |
| $[0,\infty)$ | $0,3,7,10,4$ | $0,7,3,10,4$ | 57,321 | 57,321 | 57,330 |
| $[1024,\infty)$ | $3,12,7,4,11,13$ | $0,7,3,10,4$ | 22,356 | $-4100+99270X+374934Y$ | $-4091+99270X+374934Y$ |

The initial class forces the maximum in each row. The shifted values alone are 31,056, 31,056 and zero. The paid tail loss is approximately 3,285.40. A constant fee below $26456-99270X-374934Y$ strictly helps on that interval. Any positive fee loses on the first two. Under the [history panel's literal per-record price](campaign27_history.md#chiral-averages-and-order-selection), execute the observation on each of 48 records without sharing. The corresponding charge $48\cdot9=432$ gives 57,753 on both ranges starting at zero and about 3,708.40 on the tail. This preserves the direction of all three comparisons.

### First cutoff for both extra prefixes

The answer for the initial pair $(2,2)$ is **only the infinite limit**. Direct execution comparing insertions of 2 or 9 before the final 4 in $0,3,7,10,4$ changes the charges at labels $1,3,7$ by $(633,3519,633)$ and $(1540,1540,1540)$ respectively, with zero elsewhere. For each of the four signs each change in regret is $\alpha x+\beta y$ with $\alpha,\beta>0$. It is bounded below strictly away from zero on every interval $[0,T]$ with $T$ finite. Both extra prefixes are then strictly worse than a feasible schedule independently of which schedule actually minimizes. At the limit the two higher moments vanish. The replayed full-ray certificate gives all $9!+2\cdot8!=443520$ minimizing orders with these three prefixes.

### A program that changes the preferred orientation

Add the four XXV programs, both opposite-arm updates, the isolated-credit control and both same-arm updates to the twelve-entry bank, each new one in both physical orientations. Price one unit for each nonzero intermediate, including the final scales. Indices 10 and 11 are the two orientations of the shared 56 core. Indices 16 and 17 are the orientations of the program `independent160` with 57 core operations. The 56 ordered hidden pairs give 28 distinct scenario families. In the full bank the compact winner is 10 on 16 families and 11 on twelve. On the full ray both tie on every family. On the tail the minimizers are 16 and 17 in each family, with regret zero on five families.

**Post hoc interaction test.** Reprice all $2^9=512$ subsets of the nine additions, installing both orientations together and keeping the initial twelve programs. For the pooled objective the only change that matters is whether `independent160` is installed.

| Program 160 | Through 1024 | Full time | Tail |
|---|---|---|---|
| Absent, 256 menus | $9-8X-6Y$ at 10 | 9 at 10,11 | 0 at 5 |
| Present, 256 menus | $18-95Y$ at 11 | 18 at 10,11 | $-1+23X+76Y$ at 16,17 |

For each ordered pair of programs take its worst difference over both endpoints, all 56 pairs and all four signs. Maximizing over the installed competitors then minimizing over the installed candidate programs gives the endpoint lower bound for each menu. For every tied candidate and claimed price, union the sets of competitors that must satisfy this bound and check the whole time range by the interval proof above. The archive stores every menu and the resulting two, four and three continuous certificates. This change is possible because installing a program also improves the reference cost at individual scenarios. Program `independent221` also uses 57 core operations yet changes none of these pooled decisions.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Wire ideals, harmonics and union.** The 7,558 violations at eight positions are unusually tractable. Direct checking on all 185 instances shows that the cheapest four pair masks already exhaust the margin. A triple together with its three required pairs does too. Therefore every surviving correction is a choice of at most three weighted pairs on eight singleton labels. For XXVIII transfer the [seven-position harmonic test](../artifacts/campaign27/harmonics.json) to these labelled edge selections and measure the first degree that determines the cheapest physical repair after a clear. In reverse compare each unresolved pair of repairs using principal inclusion/exclusion sums. Use any surviving ambiguity to choose a nine-position star instance and test the ordered-ratio certificate on nine mixed positions. Require a witness in the original cells if a dyadic box remains open.
2. **Delayed recovery, packing and conditional pricing.** The six pair obstructions and the triangle give an exact distance law on a tiny alphabet. The [packing study](campaign27_history.md#packing-with-one-erasure-or-one-wrong-answer) has 195 triple obstructions in one first-action sample. Transfer its adaptive one-wrong recurrence to chart addresses, charging the physical slot and allowing only one site to retain the answer through commitment. In reverse impose the recovery timing on packing. Test whether any small installed alphabet attains the fully informed price for every family when its answer arrives at only one owner. A pairwise certificate fails immediately if a possible transcript retains an incompatible triple.
3. **Fox, clocks and signed supports.** Three of the five independent interchangeable directions alongside the original thirteen readings suffice for one wrong backup at support cost five. The clock calculation has genuine rank-nine punctures that separate positive products because the surviving quadratic has image in the zero-mark hyperplane. In XXVIII allow the wrong reading to be anywhere in the Fox table, including an original row. First puncture each pair of original rows against the five successful additions. Test actual real contractions alongside signed minor certificates. In reverse apply the Fox boundary test to clock mixtures allowing one factor to have zero mark. Check whether a rank-nine kernel can then be a difference of allowed products before imposing the full linear criterion. Use the same signed support filters only as necessary tests on the [remaining four-copy square](campaign27_extraction.md).
4. **Continuous regret, currents and decisions.** The nine-attachment ordered reading resolves the limiting two-window conflict and buys no compact improvement. In the [strand-and-cyclic comparison](campaign27_history.md#chiral-averages-and-order-selection) 154 probes distinguish phase and 108 allow a common decision on all fibres. Run those probes on the two physical phase windows, charging the full record count and separating stage, phase and insertion. In reverse use the worst signed scenarios for the remaining initial class to choose a second observation. A function of the masks alone has no information about the sign on a fixed window. Test a separately priced sign-sensitive reading against this obstruction. Compare ordering after one irrevocable first test with ordering after no commitment, retaining the exact conditional minimizers.
5. **Walsh, storage and phase.** The two XXV programs based on arms 160 and 221 both take 57 core operations and have minimum peak 21 under the current storage rules. Only the former changes the pooled answer in any of 512 paired menus. Return the active endpoint losses to the arithmetic search, retaining live profiles of the 16 column charges even when their static operation counts tie. Test a mixed sum shared by two independently corrected children, allowing a third raw update after the parent is released. Preserve isolated credits and the five-gate exclusions. In reverse impose streamed input loads, charged rereads and an output deadline on each phase contender. Recompute the continuous benchmark over exactly the schedules meeting the storage budget. Reject any comparison which discards a program from the controller but silently keeps it as an attainable competitor under that same budget.

## Reproduction

Run at repository root with Python, a C++17 compiler and GMP development headers. The cone and contraction files store proposed certificates. Their verification needs no numerical optimization packages. The Walsh driver repeats the previous signed searches. All times are separate from logical results.

~~~sh
for panel in wires recovery fox clocks walsh phase
do
    python -B -m composition.campaign27 "$panel" --seconds "/tmp/$panel-27-seconds.json" > "/tmp/$panel-27.json"
    cmp "/tmp/$panel-27.json" "artifacts/campaign27/$panel.json"
done
python -B -m unittest test_composition27_math
python -B -m composition.frontier
~~~
