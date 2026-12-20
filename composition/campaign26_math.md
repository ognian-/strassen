# Campaign XXVI · Which readings determine a common decision?

[Protocol](twentysix/protocol_math.md) · [Register](campaign26.md) · [Independent checks](../test_composition26_math.py) · [Previous arithmetic report](campaign25_math.md)

The location of a label matters. The orientation bit is still worth its full price after one decoder has been fixed at $Y$ or $Z$. Fixing the map at $X$ loses the entire benefit. On the four-dimensional marked clock span, three additional readings suffice to determine products. Across the two remaining Fox cones a single reading suffices. Of the 21 coordinate readings exactly one works.

| ID | Result | Controls |
|---|---|---|
| `wires` | Seven equal-nullity positions give 568 examples at length 17 and 2,223 at 18. | All factored sections, 625,659 violations, six free and seven mixed positions |
| `wire-recovery` | Fixing $X$ early costs the common price. Fixing another site early costs the informed price. | 63 compatibility sets, 216 levels, separate and fused maps, physical singleton addresses |
| `clocks` | Every triple of distinct nonzero times with the same unit additive gain works. Four such times tolerate an erasure. | All smaller menus, six original readings, eight-channel collision, sharp flip threshold, reciprocal ranks |
| `fox` | The ordinary $(3,5)$ cross coefficient resolves even the closed cones. | 20 positive counterexamples, 94 subregions, all boundary supports, opposite and self comparisons |
| `phase` | Continuous time through 1024 preserves the finite optima. The joint Jones tail alone has exactly 7,247,894 optimal orders. | All signed endpoints, finite conflicts, both program menus and two-window lower bound |
| `walsh` | Neither new five-gate form reaches 55. The union of tested menus has minimum 56. | Both correction roles, both orientations, all earlier templates and isolated credit regression |

## Wires

[Search](twentysix/wires.cpp) · [Full verification](twentysix/wires.py) · [Archive](../artifacts/campaign26/wires.json)

Use the [XXV labelled ideals](campaign25_math.md#wires) and $b=n$. A fixed factor has size $c\in\{2,\ldots,26,29,\ldots,36\}$, rank $r=\min(c,26)$ and polynomial $1+(r-1)z+(c-r)z^2$. The seven free positions have $(c,r)=(18,17)$ and sorted coloop counts $1\le k_i\le9$. A cell with bits $J$ uses $k_i z$ for each set bit and $1+16z+z^2$ for the remaining free factors. For a polynomial $Q$ its price-two excess is
$$
 Q(1)-2\sum_{d=0}^n [z^d]Q .
$$
Write this as $e_{|J|}\prod_{i\in J} k_i$. Seek strict failure on the ideal consisting of the origin and all seven singleton masks, with every factorization passing. A factored ideal can be tested by fixing one bit off or extending freely across it.

**The first length is 17 within this search.** The first example uses fixed sizes $9,10,10,13,19,22,35,36,36,36$ and $k=(1,1,2,9,9,9,9)$. The excess is 1,003,378,917,096,108. The best nonempty factored excess is $-213021111732978$. The actual wire price is three and the factored price is two.

### Exhaustion and bounds

For success $e_0\le 0$, $e_1>0$, $e_0+63e_1>0$ and $e_2<0$ are necessary. If $e_2\ge0$, extending the star on any six coordinates freely includes the entire requested star plus nonnegative pairs. The fixed factors normalized at one move stochastically upward in the stated order, by comparing their two upper tails. Thus replacing all remaining fixed terms by their minimum bounds normalized $e_0$ below. Their maximum bounds normalized $e_0+63e_1$ above. The search evaluates these convolutions by cumulative coefficients and skips only whole branches failing a necessary bound. Multiplicities include every skipped background. Products through length 18, including the factor 63 in the bound, fit in signed 128-bit arithmetic.

Let $K=\sum k_i$. Check $e_0+Ke_1>0$ and $e_0+(K-\min k_i)e_1\le0$, then the seven free extensions of the six-coordinate star. At every remaining candidate $e_j<0$ for all $j\ge2$. The code stops for a general flow check if this simplification ever fails. Every higher cell in a fixed-off or freely extended comparison now contributes negatively. The two exact **nonempty** maxima for bit $i$ reduce to
$$
 e_0+(K-k_i)e_1,\qquad
 e_0+k_i e_1+(K-k_i)\max(0,e_1+k_i e_2).
$$

| Length | Fixed multisets | Evaluated leaves | First three scalar tests pass | Successful pairs of background and counts |
|---|---:|---:|---:|---:|
| 7–16 | 445,891,810 | 2,501,966 | 0 | 0 |
| 17 | 1,471,442,973 | 7,724,244 | 68 | 568 |
| 18 | 5,752,004,349 | 28,448,065 | 1,339 | 2,223 |

There are 6,435 possible coloop lists per background. The verifier applies the full maximum-weight ideal algorithm at two and three to every success. Four representatives also reconstruct the original point partitions, verify the exact price there, and run the complete factor and flow comparison. Minimality is restricted to this fixed-factor chain, numerical budget and specified failing ideal.

Every violation contains all singleton masks, since omitting one gives a fixed-off comparison. Above the star the enumeration inserts higher cells in increasing order with all immediate predecessors present. The strict negative excess at each step permits pruning as soon as the margin vanishes. The 625,659 pairs of successful example and violating ideal have counts by cardinality 8 through 20
$$
2791,\ 21986,\ 90990,\ 202829,\ 207590,\ 92044,\ 4087,\ 1844,\ 654,\ 626,\ 164,\ 34,\ 20.
$$
Only the star fails for 981 examples. Each of the 21 pairs can be added separately for 343 examples. For every example, one largest failure is checked independently by inclusion/exclusion of its maximal principal ideals, with intersections computed by bitwise AND. The replay verifies the 2,020 six-position examples and 81,769 corresponding violations, and reruns the 31,657 mixed types from the [seven-position exclusion](campaign25_math.md#seven-mixed-positions).

## Wire recovery

[Verifier and global maps](twentysix/recovery.py) · [All prices and inverse rows](../artifacts/campaign26/recovery.json)

Keep the [XXV chart model](campaign25_math.md#wire-recovery) over $\mathbb Z_{(7)}$, the untouched record for every direction, one $XY$ wire and the single target scalar $7^b$. All maps constructed here are integral. The first-tile bit separates charts $\{0,1,4,5\}$ from $\{2,3\}$. In a nonempty compatible subset $A$, remove empty branches. Write $C$ for the price of $A$ without disclosure and $I$ for the maximum of the two informed prices, evaluated separately by allowance and by fusion. Fix the complete linear map at one site before revealing the bit. All other sites may then choose maps for that branch. The wire dimension is fixed from the start.

| Sites | Early map | Exact delayed cost |
|---|---|---|
| $X,Y,Z$ | $X$ | $C$ |
| $X,Y,Z$ | $Y$ or $Z$ | $I$ |
| $X,YZ$ | $X$ | $C$ |
| $X,YZ$ | $YZ$ | $I$ |

For the separate problem the joint distribution of $(C-I)$ at $b=0,1$ is

| Gap at zero | Gap at one | Number of subsets |
|---:|---:|---:|
| 0 | 0 | 46 |
| 6 | 0 | 4 |
| 6 | 1 | 4 |
| 30 | 2 | 5 |
| 36 | 3 | 4 |

The fused gap is identical at zero and vanishes at one. Both gaps vanish for $b\ge2$. At two every nonempty chart needs two states by the three-coordinate alternating difference obstruction of [XXV](campaign25_math.md#wire-recovery). At three and above one state suffices. The common interpolation sizes are $30,36,60,66,72$ with separate prices at one of $4,4,6,6,7$ respectively. Twelve subsets still require the irregular 66-point domain. Their cost-prefix capacities at $b=0,1,2,3$ are $1,11,40,66$.

### A map at Y that never needs the address

At a fixed physical address write each letter in Newton coordinates $(x,y,z)$, the successive axes having 4, 3 and 6 ordered points. The assignment to the wire at $Y$ uses only the actual letters. Use the complete first tile order irrespective of slot parity. In the last triangle always give the sixth point its index 5, including when that point occupies its own singleton address. At $X$ use the appropriate subset of these coordinates for that address. The archive computes all address masks by iterating the original chart assignments and verifies the local to physical mark is unambiguous. This avoids assigning a wire at $Y$ based on a physical slot visible only at $X$.

Let $L,R$ be the two halves in the first tile. Let $(a,d)$ denote last widths over $L,R$. For $b=0$ the map is an injection on each required family, except for one linear superposition.

* With 30 or 36 states fold the halves together. At 30 only, reuse the state for $z=0$ at the singleton $z=5$.
* With 60 states assign $(5,5)$ bijectively and reuse $z=0$ of the **opposite** half for $z=5$. Both half-width-six families and the full singleton family are independent.
* With 66 states assign $(6,5)$ bijectively. For $R$ at $z=5$ take the sum of the two states on $L$ at $z=5,0$ with the other local indices fixed. This is independent on $(5,6)$ since the first summand is then missing. It is also independent on the singleton with both halves since the second summand is missing.
* With 72 use the identity.

At one use the four-colour six-wide half schedule on either half, or the seven-colour full schedule. For six states reuse the $(6,5)$ schedule, giving $R$ at $z=5$ the same colour as its corresponding $L$ point at $z=5$. The last Newton row for index 5 vanishes at every other last index. Replacing that point within a class preserves invertibility. The isolated pair at the singleton is separated by the first-axis Newton row. At two and three use the common full schedule. For fusion at one use the complete 72-letter, two-state fused schedule from XXV. Thus the state allocation in every case needs only the price selected before disclosure. A separate $Z$ fixed early always keeps the level unchanged in the reduced bases.

For each listed domain the verifier forms columns $\mathrm{eval}(q)\otimes Y(q)$ on the eligible rows. Each stored inverse multiplies to the identity. At input level $h$, the coefficient for row $u$ at $X$ takes the additional power $7^{b+|\mathrm{supp}(h)|-w(u,h)}$ with $w(u,h)$ as in XXV. Every exponent and product is checked. The verifier also reconstructs all five old domains, their fused and separate inverses, and the translations and reflections. Each actual mask lies in a certified domain at the common price and each branch mask at the informed price. The constructions prove both upper bounds with the same letter convention.


### Why a fixed X cannot exploit the bit

At zero only the origin at level zero survives modulo seven. Its $s$ fixed $X$ columns must contain every mark in the union at the first address, proving $s\ge C$ also under fusion. The only further issue is $b=1$ separately, when $I<C$. Suppose $s=C-1$, padding any cheaper protocol.

In a branch $\alpha$ the level map $Z_\alpha$ must be invertible over the rationals by full rank on the output level leg. For each record $q$ take the coefficients $y_\alpha(q)$ at its required $Y$ direction. Writing $X_{\ell,u,h}$ for the fixed image of one source column, pull the target back through $Z_\alpha^{-1}$. On an input level $h$ the resulting vector identity is
$$
 \sum_{\ell,u} y_{\alpha,\ell}(q)\,\mathrm{eval}_u(q)\,7^{w(u,h)} X_{\ell,u,h}
 =\sum_g 7^{1+|\mathrm{supp}(g)|}
 (Z_\alpha^{-1})_{g,h}\,[q,g].
$$
In row zero of this inverse some entry has valuation at most zero, by multiplication with the integral $Z_\alpha$. Fix such an $h$ in each branch. The valuation must be zero. A negative valuation would require a unit or a nonintegral output on every record at the first address. At most $s$ columns survive modulo seven, while each branch needs at least 30 different marks. Project to output level zero and reduce modulo 49.

If both branches can choose $h=0$, the fixed columns must cover the entire union. The number of generators of an image over $\mathbb Z/49$ is monotone under subgroups and quotients. The zero-level prefix capacity gives $s\ge C$. Thus some branch must choose a positive level. The archive enumerates every possible such level. It can cover its branch only for $s=6$, 36 marks and $h=(0,0,k)$ with $1\le k\le4$. Exactly eight subsets reach this case. Here the eligible rows are precisely the six last-axis rows, all at weight one.

Dividing by seven gives an isomorphism modulo seven from the 36-dimensional space of state and last-row coordinates onto the 36 marks of this branch at output level zero. Indeed the 36 input vectors $y_\alpha(q)\otimes v_z$, with $v_z$ the last Newton column, map to nonzero multiples of distinct basis vectors. For each $z$ the six vectors span the full state space tensored with $v_z$. Thus any other record at the same $z$ can map only to those six marks.

* On masks $10,11,14,15$ the other branch has disjoint marks. Its entire set of $y$ vectors there must vanish modulo seven, since each right side is supported on its own mark. Even at level zero this leaves at most the $s$ origin generators modulo 49.
* On masks $26,27,30,31$ the other branch has 66 records. Its six records at $z=5$ are disjoint from the first branch's six at that index. Their $y$ vectors therefore vanish modulo seven. This deletes the last Newton row for index 5 throughout the 66-point set at input level zero. No positive input level can meet that branch's demand. The remaining zero-level capacity is $6(11-1)=60<66$.

In both arguments the other branch's pulled-back coefficient at the first branch's positive level need not be a unit. Support alone forces the vanishing. This covers arbitrary mixing by the adaptive level map.

## Clocks

[Mixed measurements](twentysix/clocks.py) · [All determinants, prices and obstructions](../artifacts/campaign26/clocks.json)

Use the [XXV unit mark](campaign25_math.md#clocks), $p=(1,1,0,0,1,1)$, on the six charts and ordinary readings $c_t$ at times $0,1/1024,1/64,1/4,4,64,1024$. The admissible new channel measures one linear functional per factor, and records the product of those two readings. The additive channel $c_t+gp$ is implemented using the tagged row minus the time-zero row for the bit. It respects the entire marked span. The required number of additional channels is **three**, even if arbitrary linear functionals are permitted.

Write $X=C_0,Y=C_1,Z=C_4,W=C_2-C_0$ in terms of chart columns. On the ordinary rows $W=0$. All six products in $X,Y,Z$ are determined by any six of those rows. This and the 21 failures on five rows are reproduced with the [XXV determinant and discriminant tests](campaign25_math.md#a-sharp-distinction-for-positive-products). The marked row reads $(2,2,2,-1)$. The quadratic kernel on all eight rows is therefore exactly
$$
 W\,\mathrm{span}\{X+2W,\ Y+2W,\ Z+2W\}.
$$
Each added row cuts this three-dimensional space by at most one dimension. If a nonzero $WL$ survives, take $P$ the average of $C_0,C_1,C_4,C_2$. For sufficiently small $\epsilon>0$ the two products
$$
 (P+\epsilon W)(P+\epsilon L),\qquad P(P+\epsilon(W+L))
$$
have strictly positive coefficient vectors and differ by $\epsilon^2 WL$. Time zero gives equal products of their normalization constants, so separate normalization preserves the ambiguity. At eight readings $L=Y-Z,\epsilon=1/8$ reproduces the explicit normalized collision. This lower bound concerns mixtures in the span. It also works with strict positivity in all six chart coordinates by taking $P$ the average of all six.

Evaluate the three kernel basis elements on the new rows. At unit gain they give $(1-X_t,1-Y_t,1-Z_t)$ with the subscript referring to ordinary readings. All 20 triples of **distinct positive times** give certified nonzero determinants by signed interval expansion. All other triples from the seven times include the old mark. The largest certified absolute determinant lower bound occurs at $1/64,4,1024$.

For reconstruction first solve the six ordinary product coefficients using a certified six-row minor. Subtract their contribution from the marked row. That fixes one combination of the four remaining coefficients involving $W$. Express the residual in the three displayed kernel directions and solve the certified triple by ordinary real elimination. This recovers the symmetric product even when a factorization is repeated.

**One erasure.** All fifteen four-element subsets of the positive times work. Losing an ordinary reading leaves six. Losing an extra leaves an invertible triple. Losing the mark leaves the four rows $(X_t+1,Y_t+1,Z_t+1,-1)$, each acting with nonzero $W$ on the four-dimensional kernel $W\,\mathrm{span}(X,Y,Z,W)$ of ordinary observations. Each such determinant excludes zero. Fewer than four additions cannot handle erasure of an addition. The largest four-row determinant lower bound occurs at $1/1024,1/4,4,1024$.

The $g/2$ threshold for the original first flip is reproduced on all 63 subsets. The additional unit-gain readings keep the sharp threshold $1/2$. The mark forces this lower bound, and identical unmarked charts 0 and 2 have spread exactly one on each new channel. On the selected triple and quadruple the reciprocal ranks of the full six-chart tables are 6 and 6. The reciprocal product ranks are 11 and 12. Outward-rounded interval elimination gives full column and full row rank respectively. The [four-site erasure maps](campaign25_math.md#physical-erasure-and-product-observations) follow by taking the reciprocal columns themselves with a selector for singles, and the identity on the row leg with transposed reciprocals for products.

### Two gains and a marking control

From both gains 1 and 2, **280 of 364** additive triples work. Besides the old mark, the only singular triples use time zero at gain two and both gains at one positive time. Indeed these rows are in the span of the constant vector and that time's ordinary triple on the quadratic kernel.

For comparison, assign $c_t(1+gp)$ on the four independent columns $0,1,4,2$. On this chosen basis a single gain one gives $X+2W=0$ at every time. With gains one and two, **260 of 364** triples work. The extra 20 failures are exactly the triples of positive times all at gain one. For the six duplicated-time failures the two rows at a fixed time lie in the same span of the constant and ordinary triple, after scalar rescaling. This comparison depends on the basis. Positive-time multiplicative assignment on the entire six-chart menu violates $C_2-C_0=C_3-C_1$ because $X_t\ne Y_t$. The additive optimum works on the original span without choosing representatives.

## Fox H

[Exact verifier](twentysix/fox.py) · [Integer minor calculation](twentysix/cone.cpp) · [Seeds and subdivisions](twentysix/fox_data.txt) · [Certificates](../artifacts/campaign26/fox.json)

Use the [XXV calibration](campaign25_math.md#fox-h) with 13 independent scalar readings of a symmetric product in six modes. The marked first factors $u,w$ belong to the selected planes $H_i,H_j$ with initial indices $58221,60027,22498$. Partners $v,z$ are free. The quantity to identify is the product in the symmetric square. Individual factor order and reciprocal rescaling cannot be read from it.

**Add just the coefficient $u_3v_5+u_5v_3$**, using one-based indices. It separates different products across $H_0,H_1$ for every nonzero nonnegative $u,w$, with real partners of either sign. The original strictly positive collision rules out cost zero. Among all 21 coordinate readings, including signed copies, this is the unique successful choice. Arbitrary signed linear combinations cost at least one by the same old collision. The two comparisons with $H_2$ already separate on the closed cones, and the stronger complex self-plane tests still apply. The verifier reconstructs the original three real collisions, the seven opposite-pair cone functionals, all three self-plane Sylvester ranks and the complementarity tests.

For a reconstruction specification over exact reals, enumerate the three plane choices. In each solve the measurement equations for a marked first factor in the closed cone normalized to coordinate sum one and a free partner. These are polynomial equations and inequalities with the given entries as parameters. A real algebraic decision procedure with sample points suffices. For fixed first factor the partner equations are linear. Every feasible solution returns the same product by the proofs below. The extra reading price counts acquisition only. No efficient numerical inversion or conditioning result is claimed.

### Certifying the new reading

Let $T$ stack the six row images of $u e_i$ over the six for $w e_i$, now in 14 scalar coordinates. The relation $(w,-u)$ gives rank at most eleven. Before measurement the rank is eleven since $u,w$ are independent and $uV\cap wV$ consists of multiples of $uw$. Thus rank eleven after measurement suffices. For each zero-based omitted column triple $a<b<c$ use
$$
 D_{abc}=(-1)^{j+13+a+b+c}
 \det T_{\widehat{6+j},\widehat{a,b,c}}/u_j,\qquad u_j\ne0 .
$$
The row cofactor vector of any 11-column stack is proportional to $(w,-u)$ wherever it has rank eleven and vanishes at smaller rank. Cross multiplication therefore identifies the normalized expressions as polynomial identities. Since the coordinate functions $u_j$ have no common nonconstant factor, the quotient is polynomial of bidegree $(5,5)$. This can be seen first with unrestricted coordinates, before restriction to the cones. A different omitted row may be used at every evaluation.

Use the fans with six, five and three rays from XXV. A support of a nonzero nonnegative combination is the union of the supports of its participating rays. This enumerates 13, 11 and 7 supports, including full supports. The first two fans give twelve products of triangles. Scale each ray $r$ by the positive integer $\lfloor 2^{224}/\sum r_i\rfloor$. At all pairs of triples of nonnegative integers summing to five, compute all 364 coordinates exactly. Fraction-free elimination finds a pivot minor of determinant $d$. For the three nonpivot columns, the integer kernel basis has free block $dI$ and pivot block given by the negated eliminated columns. Its three-row minors are complementary eleven-column minors times $d^2$ up to the permutation signs, as follows by expansion at the free block. All divisions by $d^2u_j$ are checked. The verifier inverts the 21-point monomial evaluation matrix up to a common scalar and applies it in both variables.

A linear combination of these coordinates with all 441 ordinary monomial coefficients positive proves strict separation even at a corner. To obtain such combinations the search bisected edges in one triangle at a time and chose new linear functionals on the resulting regions. The first 19 lines in `fox_data.txt` hold failed coordinate tests. The remaining twelve give trees in prefix order. A node $-1,h,i,j$ splits triangle $h$ on edge $i,j$, first replacing ray $i$ by the midpoint and then ray $j$ in the second child. A leaf gives the number of terms followed by index and integer multiplier pairs in lexicographic triple order. Each bisection substitutes the midpoint into the polynomial, multiplying through by 32. The children cover the parent including endpoints.

The twelve leaf counts are $22,5,1,6,26,1,1,20,1,1,6,4$. Maximum depth is ten. All **41,454 coefficients on 94 leaves are strictly positive**. The report stores each root's least scaled coefficient. These integers certify signs. Their magnitudes depend on the rescalings and subdivision depths. Floating point optimization selected candidate multipliers only. Independent tests use a different omitted row and direct determinants inside each of the twelve roots.

### Why the other twenty coordinates fail

Coordinate $(5,6)$ is already measured up to sign. Use the old positive collision there. For each of the other nineteen choices add its exact monomial equation to the original thirteen equations. Keep 14 free coordinates of the two three-coordinate plane vectors and two six-coordinate partners. Starting from the archived integers at scale $10^{13}$, lift to $10^{65}$ and do four rounded Newton steps. Partner entries have the additional factor $10^{15}$. With derivative $J$ on the free coordinates, the verifier checks $BJ=dI$, $d>0$, and the [XXV contraction inequalities](campaign25_math.md#real-witnesses)
$$
 \|BF\|_\infty+Cr^2<dr,\qquad 2Cr<d ,
$$
where $C$ bounds the absolute quadratic coefficient sums after applying $B$. Each box therefore contains an exact solution. At its centre with common physical numerator error $e$, the product difference on coordinate $(3,5)$ has certified magnitude at least $|q|-e\|\nabla q\|_1-4e^2>0$. Finally the commuting shift $(v,z)\mapsto(v+tw,z+tu)$ leaves the complete product difference unchanged. The archive gives an integer $t$ and a strictly positive lower bound for all physical entries in every box. No separation outside the stated cones is asserted.


### First nonzero label as advance information

This is an additional refinement of the support test. Suppose both marked factors are nonzero and nonnegative. Let each side report the index of its first nonzero coordinate. In each of the first two cones exactly the first two rays in the archived cycle have first entry zero, both with positive second entry. The only possible reported labels are therefore 1 and 2. On these four classes the minimum additional price is

| First label of $u$ | $w$ begins at 1 | $w$ begins at 2 |
|---|---:|---:|
| 1 | 1 | 1 |
| 2 | 1 | 0 |

For $2,2$ restrict to the two rays on each side. The [last row of the edge data](twentysix/fox_edges.txt) gives 78 weights for the original thirteen-reading minors. Use the six degree-five evaluation pairs $(i,5-i)$ on each side. All 36 coefficients of the resulting binary-by-binary polynomial are strictly positive. This covers the entire pair of closed edges with arbitrary partners.

For either mixed class the same restriction on just one side can still allow a collision. The first three rows of the edge data give independent equal-reading solutions, one with $u_1=0$ and two with $w_1=0$. Each has every other marked coordinate strictly positive. The extra equation in the contraction test is $u_1 z_1=0$ or $w_1 v_1=0$, respectively. The other factor of this equation is strictly positive in the certified box. Thus the vanishing is exact, even though its rounded centre may have small nonzero first entry. The commuting shifts 1, 8 and 3 respectively make all partners strictly positive, keeping the complete product difference invariant. The surviving discrepancy on $(3,5)$ rules out price zero even with this partner restriction. The all-positive case and the matching one-reading upper bound were proved above. These counterexamples explain why a proposed extension of the two-edge sign test to an edge against a full cone fails.

## Phase

[Interval and minimax verifier](twentysix/phase.py) · [Joint tail counter](twentysix/tail.cpp) · [Exact extremal prices](../artifacts/campaign26/phase.json)

Use the [XXV interventions, signed multipliers, programs and regret units](campaign25_math.md#phase). A schedule is fixed across all scenarios in its family. Measure the supremum of its excess over a schedule chosen separately at each scenario. Time $t$ is now continuous. The point at infinity stands for a limit, with both higher moments zero. Including it does not change the supremum. All other endpoint values use the [XXIII clock enclosures](twentythree/clocks.sage).

**For each of the tested families the two endpoints of the chosen time interval suffice to obtain the exact minimax value.** The verifier also proves which schedules remain optimal throughout the interval. This conclusion covers the compact range $[0,1024]$, the full nonnegative ray and the separate tail $[1024,\infty)$. It need not hold for arbitrary intervened prices.

### A bound between the physical samples

Put $a=\sqrt{3t/4}$, $x=f(a)$, $y=f(\sqrt 2 a)$ with
$$
 \log f(a)=\cos a\,\mathrm{Ci}(a)+\sin a\,(\mathrm{Si}(a)-\pi/2)-\log a-\gamma .
$$
Then
$$
 -(\log f)'(a)=\psi(a)=\int_0^\infty \frac{e^{-au}}{1+u^2}\,du.
$$
Indeed the differentiated expression and the integral both satisfy $\psi''+\psi=1/a$ for $a>0$ and tend to zero at infinity. For the sine and cosine integrals this follows by integrating their tails by parts. The homogeneous difference has no decaying nonzero solution. Thus $x,y$ decrease from 1 to 0. Since $\psi(a)\le1/a$ and $a\psi(a)$ increases by substitution $v=au$,
$$
 1/\sqrt 2\le y/x\le1,\qquad
 1/\sqrt2\le\frac{dy}{dx}=\sqrt2\,\frac yx\frac{\psi(\sqrt2 a)}{\psi(a)}\le\sqrt2 .
$$
These bounds place the whole physical curve in the [XXIV triangle](campaign24_math.md#phase), since $y\le x$ and $y\ge2x-1$. Use $L=49/70$, $H=100/70$ for the derivative bounds.

For $t\ge1024$ we have $a^2\ge768$. The estimate $\psi(a)\ge1/a-2/a^3$ follows from $1/(1+u^2)\ge1-u^2$. Consequently $y/x\le e^{1/(2a^2)}/\sqrt2$ and
$$
 \frac{dy}{dx}\le\frac{1}{\sqrt2(1-2/a^2)(1-1/(2a^2))}<\frac{50}{70}.
$$
Use $H=50/70$ on the tail. Also $y/x$ decreases with $a$ by the monotonicity of $a\psi(a)$.

For fixed schedule and alternative the loss is $A+B x+C y$. When $B+C L$ and $B+C H$ have the same weak sign, the appropriate endpoint bounds it. Otherwise write
$$
 Bx+Cy=\alpha(y-Hx)+\beta(y-Lx),\quad
 \alpha=-\frac{B+LC}{H-L},\quad\beta=\frac{B+HC}{H-L}.
$$
Each term is monotone. Bound it at its own endpoint of each interval between consecutive stored times. The archive reports the smallest strict slack after multiplying by $3570\cdot10^{54}$, and the expressions equal to the candidate maximum. The zero and infinite endpoints are exact. If several alternatives agree identically at such an endpoint the verifier reduces them to the same constant. This certifies the entire intervals including endpoints. Interior switches of the optimal alternative are allowed.

### Jones orders

Recompute every one of the 75 and 10 stored price profiles by direct execution on the two windows. The [XXIV exhaustive envelope](campaign24_math.md#phase) supplies an optimizer at every point of the triangle for each signed pair, so taking all these alternatives suffices. For each endpoint pair solve the corresponding family over **all** $14!$ orders with the [XXV Bellman differences and rounding band](campaign25_math.md#jones). A nonnegative accumulated excess bounds every continuation. Stop at a prefix after all removable records have been eliminated in the relevant windows. Every permutation of the remaining tests gives the same costs. Retain all candidates within twice the one-sided error bound of the rounded optimum. The exact endpoint and interval tests above certify all remaining prefixes. The two-window tail uses the separate count below.

Write $X=x(1024),Y=y(1024)$. Here are the exact minimax losses.

| Window and pair | Through 1024 | Full time | Tail alone |
|---|---:|---:|---:|
| Initial 1,9 | 52,528 | 53,811 | $-2484+17294X+225920Y$ |
| Initial 2,8 | $53811-131235X-210718Y$ | 53,811 | $-4100+46508X+320358Y$ |
| Initial 1,1 | 54,997 | 54,997 | $-5085X+139278Y$ |
| Initial 2,2 | $46863-226648X-167223Y$ | 46,863 | $97202X+63467Y$ |
| Shifted 2,2 | 31,056 | 31,056 | 0 |
| Initial pooled | 57,321 | 57,321 | $-4100+99270X+374934Y$ |
| Both windows pooled | 57,321 | 57,321 | 22,356 |

Through 1024 every sampled minimizing prefix remains exact and unique, with $9!$ suffixes. On the full ray the initial 2,2 family permits two further prefixes $0,3,7,10,2,4$ and $0,3,7,10,9,4$ besides $0,3,7,10,4$. Its total rises to 443,520 orders. The other prefixes remain unique. Both pooled choices retain $0,3,7,10,4$. On the separate tail the initial pooled prefix is $3,12,7,4,11,13$. The joint problem changes more dramatically.

### Exact joint tail count

At infinity only label zero remains, with worst multiplier nine. Retaining nondominated accumulated pairs of **unweighted** charges at each subset of tests gives 51,392 labels across the subset lattice. Future increments depend only on the subset, so domination is safe. The final pairs are
$$
 (11341,21673),\quad (12753,10250),\quad (13825,4994).
$$
Subtract the separate minima $11341,4994$, take the larger excess and minimize. The resulting lower bound is $9\cdot2484=22356$.

The whole tail lies in the triangle with vertices $(0,0)$, $(X,Y)$ and $(X,7071X/10000)$ by the bounds on $y/x$. Loss against an optimal alternative is convex in $(x,y)$, being a maximum of affine functions. At the two nonzero vertices take every signed pair in both windows. Scale moments by $10^{10}$ and floor. The interval endpoints give the same floor individually. Each record-work entry is charged at most once and the multiplier is at most nine. A complete order or its minimum can therefore only move down by at most $9\max\sum z_{ij}=25263117$ scaled units, so the regret has at most that absolute error.

Prune by exact limiting prices and the downward-rounded price at $(X,Y)$ only, allowing the full error at the latter. The search visits 4,487,505 prefixes and retains 2,185,268 stopped prefixes. Their largest rounded regrets at the two nonzero vertices are below the scaled lower bound by 25,850,669 and 4,656,334,561 respectively. Both margins exceed the error allowance. Every retained prefix therefore works on the whole tail. Multiplying by the factorial of each number of remaining tests gives **7,247,894 optimal orders**. For example $0,3,12,4,10$ permits any continuation. This count requires preserving ties at the limiting prices.

### Walsh programs and controls

For each of the 56 hidden pairs and both original menus, test every program at both endpoints. For every endpoint minimizer bound its loss against every competing program between samples by the same derivative argument. Here labels follow [XXV](campaign25_math.md#walsh). In the extended bank 10 and 11 are the 56-operation core in its two physical orientations.

| Menu and family | Through 1024 | Full time | Tail alone |
|---|---|---|---|
| Earlier, 32 pairs and pooled | 14 at 0,3 | 14 at 0,3 | 0 at 5 |
| Earlier, other 24 | $9-3X$ at 0,3 | 9 at 0,3 | 0 at 5 |
| Extended, 32 pairs and pooled | $9-8X-6Y$ at 10 | 9 at 10,11 | 0 at 5 |
| Extended, other 24 | $9-33X-3Y$ at 11 | 9 at 10,11 | 0 at 5 |

The 32 pairs reduce to $(1,9)$ or its reverse under bitwise AND with 9. All newly constructed arithmetic witnesses stay separate from these frozen program menus. The limiting point erases the strict orientation advantage on the tested compact interval.

The full finite calculation is replayed, including optimizer intersections, all signed deterministic endpoints and minimal conflicting classes. The paired conflict counts for the seven Jones groups in table order are $315,331,282,287,187,5097,7740$. The pooled Walsh counts are 536,576 and 815,872. The five deterministic event lists retain lengths $27,28,16,17,8$. Initial 2,2 still misses both the isolated origin and the closed interval between the larger roots of $86318q^2-21341q-14544$ and $13347q^2-10778q+386$ in the seven-sample control. Those algebraic endpoints lie on $(q,q^2)$, a different curve from the physical clock.


## Walsh

[Live circuits](twentysix/walsh.py) · [Projected and signed search](twentysix/walsh.cpp) · [Results and controls](../artifacts/campaign26/walsh.json)

Use the [XXV core convention](campaign25_math.md#walsh). Each arm has a downward closed state of one of 242 producers. A boundary asks for $(n,\sigma n)$ up to overall sign. Supply by a raw crossing, a direct mixed result or a mixed result corrected by one live signed raw value on either arm. Both components of every mixed gate must be nonzero. A direct match earns one credit, with no repeated credit for a gate or request. Free signs include exchange of arms and exchange of the two suffixes by negating one arm. The sixteen final restorations are charged separately.

Two roots $A,B$ each use one signed raw value on each arm. Form $S=A+B$ after free sign choices, and $T=S+h_X$ with signed raw value on the first arm. The new fifth gate is either $U=T+k_Y$ or $U=S+k_Y$ with signed raw value on the other arm. Test all direct-credit subsets of $A,B,S,T,U$. The two new menus **exclude cost through 55**. Combined with the older templates and both charging descriptions of the known 56 core, the union has minimum 56. This does not classify unrestricted circuits or two successive corrections on a single boundary request.

| Fifth gate | Oriented checks | Masks reaching signed recursion | Survivors | Live control cost excluding final scales |
|---|---:|---:|---:|---:|
| $T+k_Y$ | 122,026 | 203,551 | 0 | 62 |
| $S+k_Y$ | 116,960 | 164,720 | 0 | 59 |

### Projection and sign checks

The 350,457 suffix boundaries reduce to 170,288 distinct requested sets by keeping a minimum price at each set. Producer states reduce to 348,332 live signed name sets. Use the XXV signed arity tests through four terms and the same base-41 coordinate encoding. With $M$ direct credits the sum $R$ of both raw and both suffix prices must satisfy $R+5-M\le55$. The cheapest suffix costs eight. Swapping arms and negating one arm put the cheaper raw state and cheaper suffix first, with combined price at most 27 and raw price at most 19.

On a local arm count the missing names, counting a name requested at both signs twice unless a double can be supplied as a signed sum of two live raw values or a single live double on an eligible arm. As in XXV, the far arm may use any producer for this relaxation. Indeed two corrections producing opposite signs against a common component must differ by twice the name up to signs, or one request is direct and the other needs its double. Two identical copies of the missing label on the far arm alone would require a zero mixed component. Denote the effective demand by $D$.

A root can supply one local omission if uncredited, through the opposite-component role. Each extended gate can supply two, with one fewer when credited. Thus $D+M\le8$ and $R\le58-D$. Two distinct omissions on one gate require a signed sum or difference live locally. Call these labels adjacent. If no such pair exists then $D\le5$. A credited extended gate can still supply an isolated omission. This detail matters in the regression.

There are at most six distinct local omissions. The roots offer two opposite names. Across $S,T,U$ only two different component symbols remain on each arm, namely the unmodified sum and its update. Of these six roles, at most three admit local arity three or higher. At most two admit arity four. With six distinct omissions the two different local component names must be adjacent. Each opposite name of an extended gate also needs a local correction using one of these two local names. Their combined adjacency sets therefore contain at least four distinct names counting each other. These necessary checks are applied to each suffix and then the pair.

The projection retains both correction roles, the arm carrying each update and all 32 masks. Equal component symbols and direct credits identify names up to sign. A role using a component of arity $p$ allows arity $p$ for matching it directly and $p+1$ for matching the opposite one by correcting locally. A finite search assigns omitted requests to roles, checking these arities, adjacencies, doubles and identifications. It caches the full finite list of arities and sign flags and the adjacency bits. Joining the two projections reverses the arm role for the second.

Of 5,428,872,113 bounded cheaper-arm pairs, 1,551,626 reach projection. Only 2,999 cheaper states with suffix choices remain over 654 suffix pairs. The opposite-arm search yields 62,435 raw pairings before splitting by orientation and type. For each missing signed request enumerate the exact pair or the pair shifted by a single signed live raw value on either arm. For a known gate record all requests it can meet. Require distinct direct credits. Check each known parent sum and each update by signed equality. When comparing the two children of $S$, or comparing $S$ directly to the last gate of a chain with hidden intermediate, their difference up to overall sign must consist of one live raw value on each arm. Gates with neither credit nor required coverage may remain unknown. This relaxation preserves all legitimate assignments. No assignment survives.

Both new live examples pass the projection and signed tests outside the rejection budget, at masks 23 and 25. The 67-operation three-root example has one isolated local omission with all five slots credited. Its chosen arm 114 costs 30 in the tail. Arm 214 realizes the identical request set at 29, so the minimum-price search alone would understate the chosen witness by one. The verifier retains the actual 67 operations, checks that the projected demand is admissible and reruns the XXV and XXIV signed exclusions and both mask-11 charges at 56. Independent tests execute every input column including the last scales.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Wire ideals, harmonics and union.** In [the digit study](campaign26_digits.md), degree one distinguishes the six-position price classes, yet the same signed errors can change 181 pivot choices. Here 343 seven-position examples permit any pair of singleton masks to be joined by its two-bit face. In XXVII test the first conditional degree that determines the *cheapest repair and its ties* on all 625,659 violations, including aliases. In reverse feed the first two inequivalent repairs sharing their low-order readings into the union controller as two histories with a common principal-intersection update. Reject compression if the next paid action differs after any allowed insertion or undo. Extend the wire search to eight positions with the mixed-nullity inequalities as a separate test.
2. **Recovery, packing and fold.** The site fixed before disclosure decides whether the bit helps at all. The [packing and marking calculations](campaign26_history.md) charge for an address or a retained digit, while the [search review](campaign26_search.md) distinguishes a paid address from a free one. Delay the orientation bit until two maps are fixed and retain only one binary address during the first choice. Test all 63 subsets against the actual map equations. In reverse use the eight exceptional six-state obstructions as candidate pairs of histories in a hidden-horizon controller. Demand a legal common continuation after either bit and after one reset. A common numerical price with incompatible inverse coefficients is a failure.
3. **Fox, clocks and knot measurements.** The Fox certificate uses several signed maximal minors to justify one physically read coordinate. Clocks need three extra channels, and one known erasure requires four. [The knot panel](campaign26_knots.md#4-known-erasures-and-arbitrary-errors) distinguishes one erasure from one unknown wrong value by a distance condition. Require the marked clock to tolerate one wrong value at any coordinate, retaining the positive product criterion on every punctured table, and price the least number of different physical times. In reverse use the clock determinant margins to select crossing-limited knot probes. For Fox try two interchangeable additional readings with entries $0,\pm1$ and minimal total support. If either is lost, test every boundary cone and keep the original measurement rows. The twenty counterexamples exclude a spare *different coordinate* alone. Equal determinant rank at generic points cannot certify a robust panel.
4. **Continuous regret, signed currents and Jones histories.** The two active windows diverge even at the limiting moment pair. The [ordered probe experiment](campaign26_history.md#chiral-ordered-readings-and-a-single-reset) separates phase and insertion in four of 240 probes on the 431- and 461-record controls. Give exactly one of those probes before selecting a first test, then minimize continuous regret conditional on the answer and charge the nine attachments. In reverse choose a current that separates the two price comparisons which force the limiting Pareto frontier. Reject an inferred decision if the readings differ but permit incompatible optimizing suffixes after the first paid operation. Determine the first time cutoff at which the additional two initial $(2,2)$ prefixes tie or prove they enter only in the limit.
5. **Walsh, phase and storage.** Through time 1024 the extended menu prefers one orientation. On the full ray it accepts either. Add the four XXV live examples and the two new controls with both physical orientations to the continuous calculation, pricing actual consumption and the shared final scales. In reverse test the extremal scenarios as constraints on a five-gate search allowing both updates on the *same* arm and on an early release of $S$ before reset. Preserve the isolated-credit case and all price-55 exclusions. Fail a proposed shortcut if it uses an unavailable sign or discards a live component needed by another boundary.

## Reproduction

From the repository root run the following in a shell with Python, a C++17 compiler and GMP development headers. The archived data keep all timing fields in separate files. The Fox solver uses only integer certificates in verification. The phase calculation reuses the already certified clock intervals. The Walsh replay also executes the earlier signed searches.

~~~sh
for panel in wires recovery clocks fox phase walsh
do
    python -B -m composition.campaign26 "$panel" --seconds "/tmp/$panel-26-seconds.json" > "/tmp/$panel-26.json"
    cmp "/tmp/$panel-26.json" "artifacts/campaign26/$panel.json"
done
python -B -m unittest test_composition26_math
python -B -m composition.frontier
~~~
