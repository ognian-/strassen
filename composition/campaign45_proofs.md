# Campaign XLV · Proofs and limits

[Register](campaign45.md) · [Initial experiments](fortyfive/pilots/assessment.md) · [Origin proof](fortyfive/pilots/geometry.md) · [Protocol](fortyfive/protocol.md) · [Checks](../test_composition45.py)

## Three matches are necessary

Consider the exact rational [four-copy equation](campaign28_extraction.md) and a one-sided projection killing ten of sixteen slots on side eight. By [XLIV](campaign44_proofs.md#six-surviving-slots) there are two independent singleton columns and a rank-two contribution from four remaining columns. These are two proportional pairs or a four-circuit. Translate the first singleton address to zero. On the opposite side the two character sums can be normalized to $I_7,tI_7$ with $t\ne0,\pm1$ by the [singleton magnitude argument](campaign28_extraction.md). Hence the two halves each have eight slots and sum to $\alpha I_7,\beta I_7$ where $\alpha=(1+t)/2,\ \beta=(1-t)/2$.

**A rank count with marks.** Split the opposite list into its direct components in the matrix span as in [XXVIII](campaign28_extraction.md). Write $M_j$ for the component of the identity and $r_j$ for its rank. Both half sums project onto the same $M_j$ with their respective scalars, so each uses at least $r_j$ slots there. Thus $7\le\sum r_j\le8$. If the sum is eight every positive component is exact in both halves. If it is seven, at most two components use extra slots. By the connected rank bound each positive component uses at least $2r_j-1$ dimensions. Since the total span has dimension at most nine, the sum of $r_j-1$ on positive components is at most two. The exceptional components therefore have total rank at most four. In either case the components using exactly $r_j$ slots in each half account for at least **three ranks**. Zero evaluations or zero-rank summands only consume slack.

In such a component each half is a minimal rank factorization of $M_j$ after division by its scalar. The left and right spaces coincide with those of $M_j$. Use the first factorization as coordinates so $M_j$ is the identity on this block. The second list becomes $S E_{ii} S^{-1}$ for one invertible $S$. For every coordinate of the four-column quotient the projected equation has the form
$$
 \alpha\,\operatorname{diag}(f_i) S+\beta S\operatorname{diag}(g_i)=\mu S.
$$
The vector $\mu$ of required coefficients is common to every component. A nonzero determinant term of $S$ gives a matching valid simultaneously for **all** coordinates. Taking the union over exact components proves the claim. This needs no assumption of a global scalar grouping.

### Checking every rational ratio

Mark positions 0 and 1 as the singletons. Each observed pattern is $(1,\pm1,s)$ with $s$ a four-sign word satisfying all affine parity relations. These conditions are sufficient because the image of the binary character map is the orthogonal complement of the relation space after fixing position zero. The actual character multiplicity is one with a single relation and two with three. Keep copies distinct in the matching.

For opposite observations $s,r$ form $z=s+u r$ with $u=\beta/\alpha\notin\{0,\pm1\}$. A common match requires identical images of the $z$ in the quotient. In the paired case the first two and last two coordinates must each lie on an affine line with both direction entries nonzero. Neither line may pass through zero, since both contributions are needed. For a circuit all differences are parallel to one full-support vector $\lambda$. If three ratios $z_i/\lambda_i$ coincide, subtract that multiple of $\lambda$. Only one coordinate survives, so the required rank two is impossible. The test allows a singleton point class to use a generic direction and hence errs on the permissive side.

All changes in these tests involve zeros of entries or two-by-two minors. Coordinates and half differences are linear in $u$ with coefficients in $\{-1,0,1\}$. Enumerating the rational roots of the resulting quadratics gives the exceptional set
$$
 \{\pm3,\pm2,\pm 1/2,\pm 1/3\}
$$
after removing the forbidden ratios. Only equality tests matter, so one further value, 4, covers the entire complement. [Enumerate line classes](fortyfive/incidences.py) using two distinct points to determine each line and include the singleton classes. For pairs intersect the masks for the two blocks. Augmenting paths give maximum disjoint matches for each mask. An [independent triple calculation](fortyfive/wires.py) normalizes a first match by even sign changes and solves the collinearity equations directly for the weight-six case.

| Marked relations | Cases | Maximum for pairs | Maximum for circuit |
| --- | ---: | ---: | ---: |
| Weight six | 1 | 2 | 2 |
| Weight four except the two below | 13 | 2 | 2 |
| Supports 0123 or 0145 | 2 | 3 | 2 |
| Three weight-four relations | 15 | 4 | 4 |

The two paired exceptions put both singletons and an entire proportional pair in the relation. The fifteen last cases come from pairing six positions and taking all unions of two pairs. The [full record](../artifacts/campaign45/incidences.json) gives an attaining matching for each combinatorial test. Passing does not realize the component equations. Side seven and the overall 44–56 interval remain open.

## A dictionary of linear tests

Use [the projected presentations](fortyfive/pilots/assessment.md#changing-presentation) over the binary field. For a fixed walk and projected axis let $M$ be the killed slice in the fixed section and $W_s$ the span of the other-leg outer products of presentation $s$. A rejection test is an 81-bit functional $f$ with $f(M)=1$. It covers $s$ when it vanishes on all its generators. One test suffices exactly when $M$ lies outside the pooled span. [The traversal](../artifacts/campaign45/large.json) gives twelve such families and six failures.

For two tests make generators adjacent if they occur in a common presentation, including self-loops. For every ordered adjacent pair $(p,q)$ enforce
$$
 \neg(f(p)=1\ \wedge\ g(q)=1).
$$
This is necessary and sufficient. A missed presentation supplies a violating pair. A violating pair occurs in some missed presentation. Each matrix evaluation is an XOR of its selected coefficients. [The solver](fortyfive/duals.py) first tries to build the tests by elimination. If a candidate second test is forced to vanish on a neighbourhood spanning $M$, the first test must vanish on its centre. Conversely, an expansion of $M$ in the remaining columns forces a nonzero first evaluation on at least one of them.

For walk 19 axis zero the two-test formula is unsatisfiable in both CaDiCaL and Glucose. The latter run omits the symmetry constraint on the first presentation and rebuilds the XOR clauses. For three tests, a missed presentation adds a clause requiring some test to cover it, with implications for every generator. Stop only after replay of the full family. The [record](../artifacts/campaign45/duals.json) contains the test masks and the number left uncovered after each test.

| Walk | Axis | Presentations | Minimum tests | Uncovered after successive tests |
| ---: | ---: | ---: | ---: | --- |
| 12 | 0 | 335,811 | 2 | 243, 0 |
| 17 | 1 | 11,151 | 2 | 88, 0 |
| 17 | 2 | 13,542 | 2 | 108, 0 |
| 19 | 0 | 3,555,450 | 3 | 2,493, 1,125, 0 |
| 19 | 1 | 84,692 | 2 | 36, 0 |
| 19 | 2 | 16,209 | 2 | 135, 0 |

This prices stored linear tests. Evaluating them in sequence adds work. For a thirteen-term projection nonmembership alone leaves a possible one-term repair. [Independent lifting](fortyfive/pilots/short.py) checks all 8,192 masks for each of the 159 shorter states and finds minimum rank three. The original fourteen-term presentations already attain a one-term repair. Thus the optimum over these families is exactly fifteen.

[The new move](fortyfive/splits.py) splits one factor along any of the three axes of walk 24 axis zero, exchanges a child with a different old term, then merges or cancels a pair involving at least one of the three changed terms. If neither other leg agrees, the split child must share the split leg with the exchange partner. Otherwise enumerate every nonzero proper choice, keeping the projected pivot clear. Choosing the other child first already covers its exchanges. All 319,488 recompressions from 701,952 directed attempts return to the original 64 states. Longer walks while split remain available.

**Transport comparison.** A plane is two linear readings. After imposing common zero inputs, each independent pair $p,q$ requires all of $p,q,p+q$ to have nonzero two-bit images. [Reduce by the kernel](fortyfive/transport.py), fix the first nonzero image by a frame change and branch on each subsequent pivot in four ways. A zero input with forbidden zero image closes a branch. Deleting redundant requirements gives cores of sizes 7, 29, 20 and 7. A punctured binary three-space alone proves failure for either size-seven core. The graph of failed pairs contains a triangle, so the three installed planes are minimal. The two larger failures require joint constraints even though no single forbidden image reduces to zero.

## Exact bills and incompatible paths

A [third edit](fortyfive/third.py) is generated anew from every one of the 230 two-edit lists. Remove exact signed instruction lists already at earlier depths and deduplicate by the entire ordered list. Operand order and intermediate names matter. Verify the signed circuit at generation. The graph of [remaining gates](fortyfive/pilots/ordered.cpp) starts with 15 live inputs. It extends every legal prefix of peak at most 17. A live value has been produced and has a future consumer or an output read. The live set depends only on the remaining gates. For a cut of size $l$ use charges $(l-14)_+$, $(l-15)_+$ and their sum. Each full order visits all 49 layers.

For a quotient, at each layer copy the least prefix charge to all states with the same reading. This admits spurious continuations but never raises any true path's charge. The best of independently valid lower bounds remains valid. The full graph gives the exact cut floors. The physical bill also needs legal absent operands and openings. The [saved orders](../artifacts/campaign45/shared.json) attain the following values for row 7.

| Order optimized at | Capacity 14 bill and openings | Capacity 15 bill and openings |
| --- | --- | --- |
| 14 | 54 and 9 | 27 and 8 |
| 15 | 60 and 8 | 26 and 7 |

The first order realizes 81. Among all 1,114 feasible programs just one attains 54, ten attain 26 and just one attains 81. The dual-capacity conclusion allows different absent masks at the two capacities. No single order realizes 80. The [interval controls](../artifacts/campaign45/crossings.json) for the older rows require maximum interval lengths 13, 16 and 13 to reproduce both lower bounds. They use full viability information.

The frozen orders 2 and 3 merge cuts by the word of remaining consumer counts capped at three in the chosen identifier order. They miss 25 individual entries including sum objectives. Recording the pending status of gates 51–66 still misses 22. [Testing one status at a time](fortyfive/flags.py) shows that the earliest repairing both errors on row 19 is gate 21. The union of the repairs for 21 and 33 covers 17 misses, as does recording them jointly. The remaining eight are beyond the union of **all individual** gate flags. Retaining all 16 high gates together with gates 21 and 33 recovers exactly the same 17 entries. So does taking the union of 66 separate tests for whether one value is live. The best individual live bit (33) recovers 15. The union of the separate live-bit results for 21 and 22 recovers 17. This last union allows a different test per entry.

All eight remaining misses lie in a two-by-two comparison. The first edit is $(62,63,39)$. Write the next two edits as $(63,65,x)$ and $(52,66,y)$. Row 1873 is the neighbouring control. The three floors below come from the full state graph.

| Row | $x$ | $y$ | Capacity 14 | Capacity 15 | Common order | Missed entries |
| --- | --- | --- | --- | --- | --- | --- |
| 1873 | 62 | 51 | 67 | 34 | 101 | 0 |
| 1874 | 62 | 49 | 69 | 36 | 105 | 2 |
| 1879 | 38 | 51 | 70 | 36 | 106 | 3 |
| 1880 | 38 | 49 | 70 | 36 | 106 | 3 |

These choices of flags were fitted to the failures. They are safe lower bounds but have no established predictive advantage on fresh edits.

The [bounded probe](fortyfive/smooth.py) checks whether a child can continue for a specified depth. Count each inspected edge, memoizing by state and depth. At depth six row 19 still picks a dead branch. A local score favouring smaller live cuts and more final reads reduces total viable-state regret on 7 and 19 while increasing it on 231. The [EML test](fortyfive/eml.py) changes the two relevant operand endpoints to half ticks. Reading before writing frees one slot in 2,368 comparisons. This is a timing convention for the added lifetimes, with base lifetimes kept closed.

A further test learns the live histogram of the one failed choice on row 19 at depth six. It has two values with a single consumer, seven with two and seven with at least three. Establishing that the proposed child cannot survive eleven steps takes 706 extra edge inspections using the existing cache. Extend the probe to eleven only on that histogram and charge one lookup per option. The fitted rule still makes one dead selection on row 19, with the walk stopping after one step instead of five. Transferring it unchanged to rows 7 and 231 changes neither bill. The physical walks require 3,717 and 3,733 inspections and lookups against 2,565 and 2,591 at constant depth six. The histogram alone is an uneconomic trigger here.

## Boxes, signed rectangles and deadlines

**Four multiplication boxes.** Index the 64 cells by the three four-valued legs. A signed unit box becomes a rank-one binary tensor modulo two. For any proposed parity error set through size three, flatten along the leg of largest slice rank. In [every case](../artifacts/campaign45/boxes4.json) the slice space has dimension four. Four boxes would therefore supply a basis of four rank-one binary matrices **in** that space. Intersect the space with the 225 outer products of nonzero four-bit columns. Their span is always too small. The four counts are 1, 64, 2,016 and 41,664. A correction at an integer cell can remove at most one parity discrepancy. Conversely take four of the eight target singletons and add the remaining four positive unit corrections. This proves both the minimum number of changed cells and the minimum total absolute coefficient of an entrywise repair. It gives no bound on general arithmetic circuits.

**Walsh delivery.** The [two-rectangle classification](campaign44_geometry.md) leaves 32 signed solutions with three errors of magnitude two. A one-entry repair of a sum of three rectangles for $H_4$ must have magnitude four. Indeed the matrix determinant lemma and $H_4^{-1}=H_4/4$ force the correction at $(i,j)$ to equal $4H_{ij}$. Thus the three supports have full XOR and every exclusively covered cell already has the correct sign. This gives 477 unordered support triples and 2,381,888 signed trials after exclusive checks. Deduplication yields 32 one-error triples. [Reprice](fortyfive/prices.py) each rank-one star by the integral rectilinear median and each error by its magnitude times $1+|\operatorname{pos}(i)-\operatorname{pos}(j)|$ with separate row and column orders. The two-star bill takes values 21, 23 and 25 on 96, 192 and 288 orders respectively. All three-star minima are 26.

In the mask-508 [priority closure](fortyfive/links.py), adding a missing edge is compulsory when the endpoints are both below a common neighbour under a retained priority. Iterate until fixed. Rechecking all such forks ensures each descending fork in a connected induced restriction rejoins, since the two lower neighbours are adjacent and one lies below the other. The 181 forced new edges all exchange the same two marked letters between positions 0 and 2. Thus storage with free inverse costs one. The parallel two-start route experiment prices the two covers separately. In one mode each start has a line of slope one and intercept 405,779,393,292. In the other each has a constant minimum of 1,247,281,222,106. Units are the inherited integer trillionths. A non-frontier mask at the endpoints could in general win inside. Here each mode has just one path or five undominated mask pairs per start. For the latter the constant winner is already cheapest at the left endpoint and every slope is nonnegative.

**Displacement two.** For the fixed [return model](thirtytwo/returns.py) on row 41 permute producer positions 43–73. Count prefixes by their set of consumed positions. The next producer must be at distance at most two, all its dependencies must be consumed and the position about to leave the window cannot be skipped. This gives the legal count in the register.

The first two returned values are fresh at their own reads and expired before the third. Their relative order gives no later advantage. The other returned producers form runs 54–57 and 64–73 with disjoint windows. For each placement, fill unused locations in increasing order. Uncrossing two unassigned producers preserves the displacement bound and reduces inversions. Dependencies for producer indices from 52 onward have separation at least four, enough to prevent reversal under displacement two because equal positions are forbidden. Earlier positions can stay fixed. All these dense coefficients have the same materialized pool sizes. The two lists have 146 and 7,113 entries.

A read at time $t$ of a returned producer placed at position $x$ is expired if $t>x+9$. An expired operand costs at least fifteen because a reload needs one scratch slot and only two slots are free. In a group of reads at one date every operand except the last is read twice in that group. Start by counting two payments per expired operand. If all are expired, the last saves one payment inside the group. If all are expired by the next date the last also pays across the boundary. When at least one is fresh now but none stays fresh to the next date, putting a fresh one last still incurs the boundary payment. Other cases only weaken the bound. Count no boundary payment after the final group. Sum these lower bounds and add inversions. The initial ceiling 111 is validated by an attaining replay.

Only 1,999 placements survive. After the first two reads the free capacity is constant at two. Between successive dates retention load can only increase as values expire. Therefore the grouped multisets of expiration suffixes determine the remaining optimization, as in [XLIV](campaign44_proofs.md). Rebuild all signed outputs, pool sizes and dependencies of the cheapest representative in each of 490 classes. The [winner](../artifacts/campaign45/displacement.json) pays 109 plus two inversions.

## Geometry, transport and homogeneous prices

The [complete origin argument](fortyfive/pilots/geometry.md) works with one admissible price on all finite site sets. We additionally checked the two places where a limit might invalidate the argument. Strict triangle inclusions persist at actual lattice sites before the limit, and only the known pair distances are sent to the limit. For a discount, the measure budget must be disjoint in cut parameter space. A shared geometric hit on its own cannot pay twice for the same slack. The proof uses the intersecting-set form of submodularity throughout.

### A translated family with a quantitative discount

Use $A=K(16,0), B=K(16+n,0), C=K(16+n,n), D=K(16,n)$ for $n\ge100000$. For the respective sites $B,D,C,A$ take
$$
 x>0.99999,\quad y>0.999,\quad x+y>1.41,\quad x+0.30y>1.005.
$$
Write $e=10^{-7}$. All four margins exceed $3e$ at the lower endpoint. The first two increase. For the third the squared coordinates are $(n+16.5)/(2n+18)$ and $(n+0.5)/(2n+18)$. Their sum increases and their difference decreases, so the sum of their positive square roots increases too. The last site is fixed.

The four caps are pairwise disjoint inside the unit disk even after lowering each offset by $3e$. For relaxed normals and offsets $(a,c),(b,d)$ the [record](../artifacts/campaign45/geometry.json) supplies positive multipliers $v,u$ with $(vc+ud)^2>\|va+ub\|^2$. Normalize each original normal and offset together. Perturb its angle and normalized offset by at most $e/2$ each. The corresponding change in the original inequality on the unit disk is at most $\sqrt{2}e$. The boxes stay inside the cut domain. Every perturbed cap hits the required site and the caps remain disjoint. No triple can hit all four. Each parameter box has area $e^2$ and density at least $1/4$. The cut argument therefore gives **one common price** discounting every such quadrilateral by $e^2/4=1/400000000000000$. The construction only supplies a lower bound on the largest attainable discount.

### Two ways of approaching the boundary

On the counts $(0,0),(1,0),(1,2),(0,2)$ the fixed-proportion auxiliary sites converge to
$$
 E=(\sqrt{17},1)/\sqrt{18},\qquad F=(1,\sqrt{33})/\sqrt{34}.
$$
The strict inclusion determinants for $B$ in $AEC$ and $D$ in $ACF$ have lower bounds above 0.011 and 0.022. The triangle excess in the chord proof therefore applies. In the Klein model use $\cosh d(x,y)=(1-x\cdot y)/\sqrt{(1-|x|^2)(1-|y|^2)}$. On taking the auxiliary sites to the limit, the upper bound on the deficit tends to
$$
 \tfrac12\log\frac{4(1-A\cdot E)(1-A\cdot F)}{1-E\cdot F}
 =0.05297279424846\ldots .
$$
This bounds the loss in this argument. The true infinite-domain deficit is zero by the axial chord. Joint [eight-site extensions](fortyfive/geometry.py) at scales 3 and 27 include both the proportional and axial auxiliaries. Their lower endpoints are about 1.088370 and 1.098533 against the same upper endpoint near 1.100000.

On homogeneous vectors $(\sqrt{a+1/2},\sqrt{b+1/2},\sqrt{a+b+2})$ the $(5,3,4)$ boost sends $(X,Z)$ to $((5X+3Z)/4,(3X+5Z)/4)$. It preserves $X^2+Y^2-Z^2$. Moving a cut normal with it preserves all four marks. Keeping the normal for $x>3/5$ fixed changes three. At equal radius, moving counts from $(n,0)$ to $(n-1,1)$ changes angle by about 0.365, 0.183 and 0.091 radians at $n=2,8,32$. The ratio of the first half-prior beta-binomial mass to the second is $(2n-1)/n$, by the Gamma recurrence. For repeated relative errors, multiplying $1+c/(m+1)$ for $m=1,\ldots,M-1$ gives $\Gamma(M+1+c)/(\Gamma(2+c)\Gamma(M+1))$. The integer checks at $M=33$ give 17, $595/3$ and 83,657. These are normalization controls. No convergence estimate follows without an injection bound.

### Jets and price cells

The old mass vector scales by $s$ and the new weights are $x,y$. A decision tree gives a linear price $as+bx+cy$ where $a$ is the old weighted depth and $b,c$ are the two added depths. [The recursion](fortyfive/jets.py) sums child vectors, adds the mass of the current nonconstant class and removes coordinatewise dominated vectors. Thus for each vector $q$ its entire closed cell is given by $(r-q)\cdot(s,x,y)\ge0$ for every vector $r$ in its [recorded list](../artifacts/campaign45/jets.json), intersected with the nonnegative orthant. The four active vectors at $(1,64,128)$ are $(369,3,3),(400,2,3),(456,4,1),(529,2,1)$. Their mixed difference is $(42,-1,0)$, so within this chamber the two columns are complementary precisely at $x>42s$. At a wall each value is continuous even where its active gradient changes.

For [chiral prices](fortyfive/chiral.py) leaves have the form $a+bp+cx+dy$, with $p\ge0$ and $0\le x,y\le17$. The paired second-erasure surcharge is four. Comparing slopes in $p$ and maximizing the remaining difference over the four corners proves a leaf ordering. For maxima on the left or minima on the right every child must satisfy the comparison. In the opposite positions a single child suffices. These sufficient tests justify absorption before interning each minimum or maximum. Binary and anonymous roots reduce to the same expressions in all six cases. An unsuccessful reduction alone would carry no conclusion.

## Two clock problems

**Free transverse motion.** Use the [XLII score](campaign42_proofs.md#the-moving-axis), the fifth-largest absolute reading divided by the largest. On each of eight minority instances the preferred point is $(0,T)$. Fix $0\le y\le T$. On each signed-order segment of $0\le x\le1$ the score is linear fractional with positive denominator. Its minimum occurs at an endpoint. Split the nonhorizontal walls, including vertical borders, at all intersections, at all changes of the axis score and at the ends of the strip. Horizontal slices at exceptional heights follow by continuity.

For homogeneous endpoints $p,q$, comparison with $(0,y)$ reduces after clearing denominators to $l+hs+rs^2\ge0$ along $p+sq$, $s\ge0$. Check $l,r\ge0$ and either $h\ge0$ or $h^2\le4lr$. [Exact integer tests](fortyfive/free.cpp) give zero violations. Thus even when $x$ is free one may replace $(x,y)$ by $(0,y)$ through the strip. Above $T$ choose the previously certified global optimum. Either replacement is affordable at every nonnegative transverse fee. A requirement to spend the entire budget is stronger.

**Fixed Collatz words.** For odd $x\equiv3\bmod 6$ let $T_s(x)=(3x+s)/2^a$ with $a$ the exact valuation and $s=\pm1$. Let $u=T_s^2(x)$ and choose the unique $1\le c\le6$ with $2^cu\equiv s\bmod 9$, so $y=(2^cu-s)/3$. Both inputs are below the exclusive bound. Keep eleven left and ten right letters, charging one plus each valuation. The left limit 25 permits a total $S\le14$, so at most three excess units are distributed among eleven positive letters. For a prescribed word the affine numerator after eleven steps is $3^{11}x+B$ with $B$ obtained by the recurrence in [the enumeration](fortyfive/rival.py). The congruence
$$
 3^{11}x+B\equiv 2^S\pmod{2^{S+1}}
$$
fixes one residue. It enforces every intermediate valuation by reversing the affine recursions, since three is odd and every prescribed exponent is positive.

Take all representatives below $9\cdot2^{S+1}$ satisfying the input condition. Adding this period preserves $x\bmod18$, changes $u$ by a multiple of 81 and preserves $c$. The right input increases by a positive multiple of 54. Its first letter and the nine-letter common tail are unchanged in valuation. Thus after imposing the right limit 23 each sign has 69 progressions. A progression first contributes at $1+\max(x,y)$ for its least representative and never changes the graph edge it contributes. At any finite bound one can also expand these progressions to recover multiplicities. Both signs agree with direct enumeration below 354,294.

The left vertex is $(\lfloor x/6\rfloor\bmod3,\mathbf1_{\text{left clock}>k})$, the right vertex is $\lfloor y/6\rfloor\bmod9$. For each sign require an edge forming a size-two component whose two vertices both occur but are disconnected under the other sign. [All entry events](../artifacts/campaign45/rival.json) give first success at bound 66,148 for $k=23$, and no subsequent failure. Both final graphs have eight edges and five components. At bound 354,294, fixed words give 61 and 59 samples. Filtering early hits gives 60 and 59. Truncation at one gives 119 and 126, and no split from 11 through 25 succeeds in that convention. The periodic proof uses fixed words only. It also checks $(T_s(x)+s)2^a=3(x+s)+(2^a-2)s$ without dividing by the shifted coordinate at a fixed point.

## What the smaller panels certify

* A clade bank still distinguishes its trees after any single erasure exactly when every pair to distinguish differs on at least two installed probes. [The integer programs](fortyfive/pins.py) use all symmetric differences within each comparison group. They check equality of the integer price and solver bound, then replay each possible loss. For substitutions, the entire 94-clade trees collide with multiple members of every pack. The experiment selects sixteen allowed clades, prioritizing scheduled encounters and then numerical order. Each chosen set comes from one tree. This establishes probe-menu feasibility only. The original plan never encounters 46 of the 83 first-pack owners. Requiring coverage of all 224 would silently change its objective.
* The [Fox procedure](fortyfive/fox.py) maintains for every purchase its least exact score over points seen. Maximizing over the purchases gives an upper bound on the continuous optimum. The candidate separator works on homogeneous signed cells. Every rounded rational point is tested again against the outgoing winner before full repricing. The latest upper bound and the previous one differ by less than $2\cdot10^{-13}$. That difference gives no lower bound on the achievable guarantee.
* The [holdout](fortyfive/meta.py) excludes every occurrence of the held mode in training. A quarter of a group is paid as validation. The switch compares extrapolated remaining validation work against a frozen rate for prefix indexing plus the decision cost. The decision is charged even when validation continues. The group length is known. Timings, fanout summaries and prospective join counts in other panels have separate cost conventions stated in the register.
* The [renewal replay](fortyfive/marks.py) applies to one fixed policy tree. A certificate surviving to a reset is consumed there, so renewing early can introduce later payments. For [based branch words](fortyfive/knots.py), common conjugation preserves the first nonzero homogeneous part of a difference of Magnus series since both conjugators have constant coefficient one. This explains why a common stem does not delay a degree-four discrepancy. Distinct stems need a separate test.
