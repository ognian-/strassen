# Campaign L · Extending a local choice

[Register](campaign50.md) · [Rational wire proof](campaign50_wires.md) · [Replay](fifty/protocol.md) · [Next questions](campaign51_plan.md)

## 1. Compatibility at a cut

Consider finite presentations, a cut with left and right realizations and a specified gluing relation $G$. For additive cost with all shared charges assigned once, the sum of the two separate minima is attained precisely when $G$ meets the product of the two argmin sets. This follows by nonnegativity of the two excesses. The same test applies to a tree of subproblems by sending to each parent the boundary assignments of **jointly realizable** minima. For each boundary assignment intersect the incident constraints before projecting out the shared labels. Induction from the leaves proves both directions. If a parent and two children all require the same choice among three labels, the allowed sets $01,12,02$ have pairwise witnesses but no common one. A cycle needs an additional closing constraint even when every neighbouring pair glues.

There are more informative tests when the domain has structure. The first uses two paired vector spaces, the second uses intervals of availability. The resulting contrast is useful. Splitting a multiplication is detectable by linear observations, yet even an indecomposable presentation can have a large deferral advantage. In a calendar, an order on future expiry dates can make the local choice exactly optimal.

## 2. Coupled rectangular multiplication

### Detecting a split in any basis

Use the binary shape $\langle a,b,c\rangle$, with term factors on the indices $ij,jk,ki$. For an axis of size $a$, let $U_t$ be the column space of the first factor of term $t$ in the row-index space $V$. Let $W_t$ be the row space of its third factor in $V^*$. Join different terms $s,t$ when $W_s(U_t)$ or $W_t(U_s)$ is nonzero. Use the other two axes by cyclic permutation.

**Splitting criterion.** For a full multiplication with no zero terms the components give the finest partition into complementary primal spaces with corresponding dual spaces and with each term supported in one part on both incident legs. In particular this detects a split hidden by a change of basis.

The total $U$ and $W$ spans are full, by the two flattenings of the target. Different components annihilate one another. A vector in one component's span and in the sum of the others is therefore annihilated by every dual component. It vanishes. The same proof works on the dual side, giving the required paired decompositions. Conversely any such decomposition separates the graph. The graph test is basis invariant under simultaneous dual changes. This tests the **given list of terms**. An exchange may change the graph.

The [twenty stored binary schemes](fifty/coupling.py) are connected on every axis. The two XLIX stacks have row components of sizes 20 and 20, including after scrambling the row coordinates. For terms with the same middle operand $B$, the change
$$
 A B C + D B F \longmapsto (A+D)B C + D B(F+C)
$$
in tensor notation preserves the sum over $\mathbb F_2$. We use either orientation across the two components. [All six exchanges](../artifacts/campaign50/coupling.json) connect all 40 terms on every axis. For the second stack both orientations give the following strict separation.

| Shape and stage | Inner first | Column first | Defer both |
|---|---:|---:|---:|
| Parent $\langle4,3,4\rangle$ | 40 | 40 | 40 |
| Best length at $\langle4,2,3\rangle$ | 29 | 28 | 27 |
| Number of different shortest children in that regime | 2 | 1 | 2 |
| Minimum peak, singleton issue | 5 | 5 | 5 |
| Minimum peak, batches of two | 6 | 6 | 6 |

The [XLIX merge rule](campaign49_proofs.md#deferral-lemma) adds the third factor of two terms agreeing on the other two. Remove zero terms. Keeping the multiset and trying every pair gives all shortest children by induction on length. For an eager order keep **every** shortest intermediate, then minimize after the second cut. The [peak calculation](fifty/matrix.py) charges unfinished outputs plus the remaining current batch at each issue cut. Every order of the output masks is eligible. Equal masks can be permuted without changing any cut. The [whole table](../artifacts/campaign50/matrix.json) includes the old stacks. The calculation charges the evaluation of a selected child. Temporary space for finding it or for transforming the parent is a different cost.

In the single 40-term example the inner cut gives 35 raw terms and one shortest intermediate of length 34. The column cut gives 37 and 35 respectively. Both raw children and both shortest intermediates remain connected on all three axes for either orientation. The [direct contraction test](../test_composition50.py) verifies this separately from the price computation.

### A connected family with unbounded loss

Take exchange $(6,21,0)$ of the second stack and order its terms as in the archive. Term 28, numbered from zero, has masks $(2048,2056,52428)$. Its first mask uses only the last inner coordinate and its second mask uses only the last output column. Each of the two restrictions therefore kills it independently. Removing this vertex leaves the three pairing graphs **connected on 39 vertices**.

Stack $s$ copies on separate row blocks. Write the distinguished terms as $A_i B C_i$. For every $i>0$ change $A_i$ to $A_i+A_0$ and replace $C_0$ by $\sum_i C_i$. This is a sequence of the displayed exchanges and uses no extra products. Every changed term still dies under either first restriction.

On the row axis the unchanged 39-term graphs in each block remain connected. The modified term at $i>0$ has the old pairings with its own block. Either the $A_0$ part pairs with an unchanged term at zero or the new $C_0$ pairs with an unchanged term in block $i$, since the original distinguished vertex had an incident edge. Term zero retains its own incidences. On the other axes the unchanged graphs in different blocks are already connected to one another by copies of an internal edge, since their tested slices on the common index are the same. Each changed term keeps its old subspaces on those axes, by taking slices in its own row block. Thus no axis splits.

After either first cut the blocks are again separate and identical. Every nonzero term has its first and third factors in a single row block. Terms from different blocks can agree on at most one factor, so reductions and their optima add independently. This gives
$$
       \boxed{29s,\quad 28s,\quad 27s}
$$
for the two global eager orders and deferral. In particular the loss of the better eager order is $s$. This is a statement about the fixed cuts and permitted merges. It does not bound unrestricted tensor rank. The [construction](fifty/growth.py) checks every coefficient, graph, absence of an initial merge and both first-cut identities at $s=1,2,3,5,8$. For $s>1$ the construction loses the links between blocks on either first cut. Whether the gap can grow while preserving this coupling remains open.

### A five-term cause in a smaller parent

The [seven stored shapes](../artifacts/campaign50/minors.json) of volume at most 27 give 15,664 cut pairs. The excesses over deferral are $00,10,01,20,02,11$ with counts 15,597, 34, 26, 3, 2 and 2. Both two-order losses arise at $\langle2,2,5\rangle$. For axes 0 and 2 and cuts $(3,1),(5,12)$ the full prices are $9,9,8$. The raw child and one shortest deferred child are connected on all axes.

Within this parent the five term indices $3,4,8,11,14$ alone give $3,3,2$. By specialization of merges both losses require a mergeable pair after each first cut, before the other cut. Take unions of those two seeds and complete to the desired size. [Exhaustion](../artifacts/campaign50/growth.json) gives zero of 120 eligible four-subsets and one of 560 five-subsets. Three terms cannot lose by the [binary flattening argument](campaign49_proofs.md#deferral-lemma). Minimality here concerns these fixed cuts and parent.

## 3. Growth from a face

Use [the diagonal frames](campaign49_proofs.md#an-explicit-family-over-a-sufficiently-large-field) $u_i=a_i+t_i b_i$, $v_i=d_i-t_i c_i$, $P_i=b_i v_i$, $Q_i=u_i c_i$. The diagonal is $P_i+Q_i$. Consider an off-diagonal pair in which the only previously paid corrections are $P_i,Q_j$ with nonzero gains $\alpha_{ij},\beta_{ij}$. Each of the two remaining expressions is to use one common rank-one product with its own output coefficient and one private rank-one product.

**Classification within this support.** Put $d=t_i-t_j$, $U=u_i-\beta_{ij}u_j$, $V=\alpha_{ij}v_i+v_j$. Then
$$
 R_{ij}=M_{ij}+\alpha_{ij}P_i-\beta_{ij}Q_j=U c_j+b_i(V-d c_j).
$$
The rank is two. A shared product must lie on both column spaces and both row spaces, because each expression has just two terms left. In the independent coordinates $u_i,u_j,b_i,b_j$ the column spaces of the two orders intersect nontrivially exactly when $\beta_{ij}\beta_{ji}=1$, then in the line $U$. Dually $\alpha_{ij}\alpha_{ji}=1$ is necessary and the row line is $V$. The residual after subtracting $hUV$ has determinant $1-hd$ in these bases. Thus distinct site parameters are necessary and sufficient and the shared coefficient is forced to be $1/d$. The reverse direction follows by the same calculation with the reversed gains. This proves uniqueness of the common line in the stated gauge. It says nothing about supports with additional corrections.

A further demand that edge gains come from **site** scalings has content already on a triangle. For each of the two gains the oriented product around every cycle must be one. Integrating ratios along a spanning tree proves sufficiency. On a complete graph triangles generate the constraints. Among 4,096 tested reciprocal triangle assignments with forward gains in $\{-1,1,2,1/2\}$, 100 admit both potentials. Local formulas still work on the others. For example setting just one forward gain to two obstructs a site potential around that triangle.

**Independent row and column sets.** Choose any matching of $k$ rows and columns, use this family on the first two inner coordinates there and issue literal products elsewhere. The count at $\langle a,b,c\rangle$, $b\ge2$, is $abc-\binom{k}{2}$. Extending the matching by one saves $k$ additional products relative to literal issue. Deleting a matched row and column and their named pair formulas preserves the smaller program. Keeping only one endpoint instead requires returning the newly unmatched interactions to the literal rule. The matching specifies a construction. Its optimality is open.

At $\langle4,3,5\rangle$ the rational counts run from 60 down to 54. Ordinary disjoint two-by-two tiles cost 56, while the stored binary scheme costs 47. Our binary specialization at $k=2$ takes 59. The affine label chart has just two binary values. At rational $k=4$ the 60 target coordinates include 24 with two visits and the terms make 476 nonzero incidences including cancellations. The peak number of outputs live from first through last use in the displayed order rises from one to sixteen. The target's top cycle count stays $(a-1)(b-1)(c-1)=24$ by [XLIX](campaign49_proofs.md#incidence-dimension-and-the-dictionary). [The checks](fifty/extensions.py) compare integer or rational coefficients and binary parity separately, on five shapes with inner size three or four. Visits, partial-sum storage and the target complex measure different properties.

## 4. Scheduling absences

At cut $i$ let $A_i$ be the values eligible to be absent and $n_i$ the exact required number. For the [compiler](fortysix/compiler.py) these are the live nonoperands and the excess of the live count over capacity, truncated at zero. Select $S_i\subseteq A_i$ of size $n_i$ and pay $|S_i\setminus S_{i-1}|$, initially $S_{-1}=\varnothing$. Availability can have gaps. The expiry of $x$ is the end of its **current uninterrupted** availability interval.

**Theorem.** For a fixed finite order with feasible quotas, first take eligible members of the previous set, longest expiry first. Then fill the deficit from the other eligible members, again longest expiry first. This minimizes the total openings. It uses future intervals, so is an offline rule.

Take an optimum agreeing through $i-1$. Exchange a selected $y$ outside the greedy choice for a missing greedy $x$. At $i$ this saves one if $x$ was present and $y$ new, and costs zero otherwise. In the zero case $x$ expires no earlier than $y$. Continue the substitution through the consecutive cuts selecting $y$ alone of the pair while $x$ remains eligible. At the first cut selecting neither, both, or $x$ alone the connection to the unchanged schedule costs no extra. At the end of the calendar it costs nothing either. The only possible extra unit is if $x$ expires first and $y$ alone is still required. This is possible only in the case that saved one. Repeat for all differences at the current cut and induct. No assumption of equal interval lengths enters the proof.

**Exact extension test.** The count lower bound is $\sum_i(n_i-n_{i-1})_+$ with $n_{-1}=0$. Equality requires and suffices that the greedy set entering each cut retain at least $\min(n_i,n_{i-1})$ eligible members. This can be checked with one backward expiry pass and one forward pass. If $n_i$ is constantly one and the eligible sets at two successive times are disjoint, the count is one and two openings are needed. Any overlapping pair allows the greedy rule to pay one instead. Under differing item charges it can fail. For two dates with choices $\{x,y\},\{x,z\}$ and opening prices $3,1,1$, taking $x$ through both dates loses to $y,z$.

[Exhaustive comparison](../artifacts/campaign50/intervals.json) on all four-cut calendars over three labels gives the following differences from the rise count. Each cut has $\sum_A(1+|A|)=20$ choices, including empty eligibility.

| Extra openings | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Calendars | 131,596 | 24,714 | 3,444 | 246 |

The [52 stored orders](../artifacts/campaign50/spells.json) across 26 programs all pass at 14 and 15 slots. Changed orders on programs 1874 and 7 each require twelve openings at capacity twelve against a count of eleven, and eleven at thirteen against ten. [Actual subset optimization](fifty/intervals.py) checks each. The two capacities are charged separately along a common order. A joint nesting rule for their absent sets is outside the experiment.

**Memory and grafting.** In [the two-mask case](../artifacts/campaign50/eml.json), intersect the optimal moves at both masks and recurse on successor pairs. The six common two-letter words are precisely the ordered pairs of different letters from $27,30,44$. Each has spent ten units from a continuation value of 27. The maximum common length is three and leaves value twelve. Gate 20 is ready at exactly one successor after any such pair and after the recorded triple. A single bit then selects a complete suffix. Without this distinction even the remaining sets of gates differ. If memory is discarded, another reading before a divergent action is required. In a labelled tree over $\mathbb Z/7$ two subtrees with hidden totals $1$ and $-1$ have the same orbit. Two grafts of named zero leaves preserve it. A common graft of $1$ gives orbits of two and zero. One bit before the final graft suffices. The compiler's order, like the tree, determines when the missing information matters.

For service windows, each uninterrupted availability period is a candidate interval and the same theorem applies to unit starts. It need not survive a cut carrying linked obligations. In the [four-store problem](../artifacts/campaign50/stores.json) each duty can count only once. The full union and the union of the three replacements already witness failure across all 6,291,072 radius-three placements retaining exactly one old store. Neither inequality alone suffices. Radius four admits stores $0,1,2,9$ with the two extra units on positions 1 and 2. Distinct indices are zero based. [Hall enumeration](fifty/stores.py) uses the tighter radius for extra loads. For shared stock, clients requiring pairs $\{0,i\}$, $1\le i\le k$, fit any $k-1$ clients in $k$ slots at a common unit tariff. All $k$ fail. Thus no fixed arity independent of stock suffices. If required sets are fixed, filler sites unrestricted and tariff constant, a failure at stock $k$ always has a witness on at most $k+1$ clients by choosing one owner of each of $k+1$ required sites.

## 5. From two charts to a common sheet

Over characteristic zero retain the [XLIX guard](campaign49_proofs.md#4-composition-with-denominators) of each expression as well as its reduced value. Consider two finite weighted charts in rational powers of the **same** nonzero variable $z$. Treat the algebraic sheets over the complex numbers. On a real domain restrict further to the allowed real branches. A power shift $\rho$ and initial shape $a$ are allowed here only where the shifted shape in the normalized Mellin chart is positive. For a finite polynomial channel the degree-$k$ factor $(a+\rho-s)_k/(a+\rho)_k$ has nonzero top coefficient. Descending in degree recovers that channel, provided it has its own reading. This assertion does not separate unspecified sums of coincident channels.

Let the chosen root labels be $i\bmod m,j\bmod n$ relative to a common reference logarithm. A single root of order $\ell=\mathrm{lcm}(m,n)$ supplies both precisely when
$$
                      i\equiv j\pmod{\gcd(m,n)} .
$$
Indeed, the two roots are powers $\ell/m,\ell/n$ of the common root. Their branch labels are the two reductions of its index. Bézout's identity solves the simultaneous congruences exactly under the stated condition. The common index is unique modulo $\ell$. Group the shifted exponents in each numerator and denominator by residue modulo one after passing to this common denominator. If the chart includes additional rational weight powers, include their denominators in the common order. Keep the two guard tests, including zeros cancelled before simplification. For instance the labels 0 and 1 for orders 4 and 6 are separately valid but cannot come from a single twelfth root.

A chart can have isotropy. For a vector of nonzero channels with residue indices $J$ on an order-$q$ sheet, a shift $u$ preserves the vector iff $ju=0\bmod q$ for every $j\in J$. The effective period is $q/\gcd(q,J)$. Use the actual stabilizer of the guarded observation if cancellation changes it. On a network of such charts the relative shifts on each edge are allowed sets. Pick representatives that sum to zero on every fundamental cycle. A spanning tree integrates them and every chord then agrees. This also proves necessity. On a triangle with two exact shifts and a third visible through the $r$th power, precisely $q^2\gcd(q,r)$ ordered triples of proposed shifts admit closure. Compare the [prefix-sign test](campaign49_proofs.md#2-which-reading-graphs-work). The same cycle condition controls two different information losses. [Exact tests](fifty/charts.py) cover 64 root pairs, triangular recovery through degree three on every lifted channel and 77 cyclic examples.

### Which mixed heat readings are enough?

Let $X,Y\in[0,1]$ be scalar heat multipliers on two orthogonal unit modes. The mean transported squared area uses a **joint** moment. If both marginal laws are the same, just one mixed moment $E[XY]$ and the marginal second moments decide whether the two clocks agree almost surely. Test $E[(X-Y)^2]=0$. This detects a shared clock from identical positive-weight probes. A weight-zero multiplier is constantly one and cannot diagnose the clock. For unequal known weights take equal effective exponents by powering the readings if possible.

For a rate-one Gamma clock of shape $a$ and modes $m,n$ the expected determinant is $(1+2m+2n)^{-a}$ with the common clock. The determinant of the mean Gram matrix is $[(1+2m)(1+2n)]^{-a}$. The latter agrees with independent clocks on these orthogonal modes. Both agree when either mode has weight zero. This uses the same marginal transform throughout.

For a known finite support of $N$ different multipliers in each variable the mixed grid of orders zero to $N-1$ recovers the joint law by two Vandermonde inverses. A shorter grid cannot guarantee this. At nodes $x_i=(i+1)/N$, perturb the uniform joint probability matrix by a sufficiently small positive multiple of $v v^T$, $v_i=(-1)^i\binom{N-1}i$. The finite difference identity kills every moment with either exponent below $N-1$, preserving both marginal laws. The $(N-1,N-1)$ moment changes. Taking $N$ odd makes this directly a squared-area reading with equal integer mode weights. [Positive rational examples](../artifacts/campaign50/charts.json) cover six cutoffs. The single equality test and recovery of a general coupling are different tasks.

## 6. Tangent wheels and one-sided transport

For the [XLIX disk](campaign49_proofs.md#6-a-star-its-rim-and-the-work2-correction) with radii $1,1.4,0.8,1.3,0.51,0.73$, no positive-radius one-hub tangent wheel has even the same four-terminal **value**. In particular it cannot match that value and the velocity from perturbing interior log radius 4. The free positive star with independent rim conductances from XLIX still matches both. Uniform scaling leaves each model's own response unchanged.

Normalize the hub radius to one, set $u=r_i/(1+r_i)$, $v=r_j/(1+r_j)$ for two adjacent boundary radii. One face contributes
$$
 w=\sqrt{uv/(1-uv)},\quad
 w(1-u),\ w(1-v)\quad\text{to the spokes},\qquad
 \frac{w(1-u)(1-v)}{u(1-v)+v(1-u)}\quad\text{to the rim}.
$$
Here $w$ is the triangle inradius in the chosen scale. Each spoke contribution is at most $\sqrt{u(1-u)}$ or its counterpart. Each rim is at most $1/2$ from $\sqrt{r_i r_j}/(r_i+r_j)$. Use these global bounds at singular box corners. At every finite endpoint bound $w$ monotonically with integer square roots and round products outwards in units $2^{-24}$. The rim denominator is bilinear and has extrema at corners. For the resulting full spokes $v_i$, the off-diagonal conductance after elimination adds $v_i v_j/\sum_\ell v_\ell$ to the rim. It increases with either involved spoke and decreases with any other.

The [certificate](fifty/metric.py) encloses the target with independent interval arithmetic using the explicit two-interior inverse, to a grid of $10^{-5}$. Starting from the closed unit four-cube, bisect the four coordinates cyclically until one response interval misses its target interval. Every box terminates. The [2,800 terminal boxes](../artifacts/campaign50/metric.json) have depths six through nineteen. The proof covers the open positive orthant including arbitrarily small and large radii. It is specific to the stated cyclic labels and wheel topology.

For a Euclidean Gram correction $G=LL^T$ and orthogonal projection $P$ onto its range, a one-sided lift of $G+tJ+o(t)$ exists with extra columns of order $\sqrt t$ precisely when
$$
                 B=(I-P)J(I-P)\succeq 0 .
$$
Necessity follows on the kernel of $G$. For sufficiency factor $B=ZZ^T$, choose $L$ of full column rank, and set $D=(I-P/2)(J-B)L(L^TL)^{-1}$. The factors $[L+tD,\sqrt t\,Z]$ give the desired derivative. With the old columns differentiable and new columns initially zero, $\operatorname{rank} B$ extra square-root columns are necessary and sufficient. This is a first-order assertion. Exact positivity of the straight line $G+tJ$ may impose higher-order conditions on the cross block. For Work2 the missing form has eleven private coordinates and one shared by three loops. The difference $u$ of two unit vectors on that triple is in its kernel. $J=uu^T$ is impossible for differentiable factors, while one added $\sqrt t\,u$ gives even the exact line and lifts rank 12 to 13. At a cut one needs the null-space block, which a count of unchanged pair incidences can lose.

## 7. A sharp two-erasure bank

Use the two rational eight-column systems after the fixed prefix in [XLIX](campaign49_proofs.md#8-other-exact-boundaries). For a pool of 66 rows, a bank keeps full rank after any two deletions iff every nonzero functional is nonzero on at least three chosen rows in each system. A failed deletion supplies a normal by elimination.

**Eleven rows are necessary and sufficient.** Number the 98 inherited directions from zero. Select directions $0,1,6,51,80$ and rename them $A,B,C,D,E$. On these directions the support types of the 66 rows are

| Type | Empty | $AB$ | $AD$ | $BD$ | $C$ | $E$ |
|---|---:|---:|---:|---:|---:|---:|
| Count | 4 | 5 | 17 | 13 | 8 | 19 |

Thus the two private sets need three rows apiece. The triangle needs at least $\lceil9/2\rceil=5$ more. For sufficiency, buy rows
$$
 7453,7438,7472,7474,7458,7444,7454,7446,7419,7424,7760 .
$$
[All 110 matrices](fifty/certificates.py) obtained by deleting two rows have rank eight. The [separation search](fifty/banks.py) added 17 and then 15 further normals to find the witness. The proof of the minimum is independent of the optimizer.

**Five is also the minimum number of inherited directions needed to exclude width ten.** A support containing another can be replaced by the smaller one. This leaves 36 minimal representatives. The [122 ten-or-fewer-row proposals](../artifacts/campaign50/directions.json) include a satisfying assignment for every four-subset of these 36. Recompute the violation mask from each proposal. For each of the 58,905 four-subsets one such mask is disjoint. This minimum concerns the inherited directions only. The triangle proof does not assert a minimum row price.

## 8. Pricing disclosure and faults

**Digits.** Fix the twenty weight-three words on six bits. A schedule reads named coordinates with repetition. The recipient sees the ordered sequence after exactly two deletions, with no deletion addresses. In the new experiment one extra reliable bit can be requested on a conflict. For a received sequence $v$ let $F_v$ be its set of possible source words. A coordinate chosen after receipt suffices exactly when every fibre has size at most two. If the coordinate is fixed, it must also belong to every difference support of the ambiguous pairs. This assumes both sides know which query is being answered. Explicitly sending an arbitrary coordinate index can cost another three bits.

[Enumeration](fifty/fibre.cpp) uses restricted-growth strings, allowing even schedules omitting coordinates, since relabelling preserves the source set. Enumerate every deletion pair, including repeated outcomes, and count distinct origins only. The adaptive minimum is **11** with schedule $00123342231$. There are 128 singleton outcomes and 72 double outcomes, with 38 distinct pairs at distance two and ten at distance four. The fixed-coordinate minimum is **12** with $000111222333$ and a reading at 4 or 5. All 601,492 schedules of length eleven fail the latter test. The [independent reconstruction](fifty/digits.py) keeps the actual pairs. This disclosure takes place after the channel and therefore changes the previous moving-marker problem.

**Reader trees.** Keep separate clean and spent six-bit hypothesis masks. For a response matching mask $M$, send $(C,S)$ to $(C\cap M,(S\cap M)\cup(C\setminus M))$. The third, invalid response uses $M=\varnothing$. Stop if all remaining histories share a compatible decision at each required site. [All 16 installed menus](../artifacts/campaign50/recovery.json) admit five-answer trees with no unrestricted prefix. A binary return alphabet is sufficient if invalid answers are routed to the zero branch, which overapproximates every genuine invalid history. One symbol cannot resolve the initial conflict. This prices the reply separately from announcing a chosen query. The [earlier lower bound](campaign49.md) for a triangle with full feedback still applies.

**Relay sites.** At stock eight each of the two repeated keys has exactly one home. Both must connect the same adjacent endpoints. The two other homes have distances $(2,3)$ and $(4,5)$ to those endpoints. Enumerate paths of length at most three in the 14-bit cube. Any simple such path is shortest or a three-edge detour around a square for adjacent endpoints. Cycles can be dropped. A singly requested key can stay at its requesting site. Keep unit **undirected** edge loads and count distinct interior relay sites. On all [64 menus](../artifacts/campaign50/menus.json) shortest paths require three relays and six traversals at that minimum. Allowing detours needs exactly two relays and four traversals, one direct edge plus the other sides of a square. Waiting a date would change the capacity constraint.

**Closure and cyclic readings.** Apply the [cyclic logarithm calculation](campaign49_proofs.md#8-other-exact-boundaries) to four factors with periods $4,6,9,3$. Mark one stem independently of the permutation. When all periodic letters return, the quadratic terms of the two words cancel. Moving the marked stem changes the cubic term by a bracket of the stem difference with the difference of the two distinct leading commutators. Fixing the stem makes this term zero too. In the [finite panel](fifty/knots.py), of the 96 returning words, exactly the 72 permutations moving the marked position first separate in degree seven. Twenty nonidentity permutations fixing it first separate at eight, and four identities give equality. The other 384 cases give 376 distinctions at six and eight cyclic equalities, four each at shifts 12 and 18. The comparison is of based free words observed cyclically. It supplies no unbased link invariant without a descent argument.

## 9. Attainment throughout a continuum

Use the [XLIX bank and erasure rules](fortynine/fox.py). Let $r$ be the [certified optimum](../artifacts/campaign49/envelope.json) for the minimum ratio of fifth-largest to largest absolute reading. The upper proof needs just direction **10** in that log, numbered from zero. At that point any improvement would have to pass the strict count tests against every guaranteed lower bound on the maximum. Condition on survival when using a purchased row for that bound. The [seven-subset recursion](fifty/fox.py) discards a prefix only if even all remaining purchases could not meet an applicable count. No purchase meets them. The subset size of one point is minimal since the empty test allows every purchase.

For attainment refine the XLIX list of 20,445 survivors simultaneously. Write $r=p/q$. Clip the square into regions on which a signed row $M$ dominates every signed permanent row. A purchased $M$ is tested only if installed and surviving. One need not require it to dominate other purchases. Testing every possible $M$ includes the actual maximum and all tests against smaller values are necessary too.

A row counts when $q|f|\ge pM$. Within each polygon, a common successful sign at all vertices suffices by linearity. If neither sign strictly succeeds at any vertex and neither succeeds everywhere, the row can be ignored in the relative interior. Otherwise split along a crossing equality and repeat. Closed inequalities on adjacent interiors extend to their boundaries by continuity of sorted values. A face touching only on the boundary of the permanent envelope gives no stronger test there. For each unresolved polygon, sum its homogeneous vertices to obtain a rational interior test point when the count has become final.

For an installed base bank, count already guaranteed successes and let $n$ be the remaining deficit. If a surviving purchase is already forced to count, let $e=1$, otherwise $e=0$. No other test is needed if $n\le e$. Otherwise two erasures require at least $n+2$ distinct successful new purchases outside the installed bank, including any protected success. An adversary can erase up to two unprotected successes. For every candidate index the corresponding bit vector selects all purchases containing it. Updating the masks for “at least $j$ hits” downwards by union with the intersection of “at least $j-1$” and this vector implements the count exactly.

The [four faces and 56 recursive cells](../artifacts/campaign50/fox.json) leave exactly
$$
 \{4,15,23,26\}\ \cup\ T,\qquad
 T\subseteq\{0,\ldots,35\}\setminus\{4,15,23,26\},\quad |T|=3 .
$$
The [independent set comparison](../test_composition50.py) verifies the entire family of $\binom{32}{3}=4,960$ purchases against the output mask. This classifies the optimizers for this fixed pool and erasure rule.

### One clock move for the 134 onsets

For a baseline axis coordinate $T$ compare $(\theta h,T+(1-\theta)h)$ with $(0,T+h)$ in the local orientation, $h>0$. Both spend $T+h$. Sort absolute affine forms by value and right derivative, breaking a tie at zero by the absolute derivative. Call fifth and top on the first path $A,B$ and on the second $C,D$. The derivative of $AD-BC$ has the required sign. Only the blocks tied at the two relevant heights can change this derivative. Break the $\theta$ axis at all slope crossings within them, then at any zero of the affine derivative on each resulting interval. Include the last unbounded interval. The test seeks a strict decrease of the ratio relative to the axis.

[Every instance](../artifacts/campaign50/clocks.json) gives two adjacent successful cells including their common boundary, jointly $(0,u)$ with $u>9/10$. The unit ratio works in 112 of them. The [direct rational test](../test_composition50.py) recomputes **all** the sorted forms on both paths at $\theta=9/10$. At $h=10^{-6}$ all 134 decrease strictly. At $10^{-5}$ just 130 do. Match the banks in source order since their displayed triples repeat. This establishes a common finite move and leaves the largest common uninterrupted interval open.

### Changing the terminal observation

In the [zero switching fee panel](fifty/phase.py) perturb one of the eighteen loss entries by an integral number $d$ of ticks. At most two uses of a given entry are possible because adjacent letters must differ. For each policy retain the worst unperturbed bill $v_i$ on histories with $i$ uses, skipping empty classes. The new price is $\max_i(v_i+id)$. Histories combine by coordinatewise maximum. Discarding dominated vectors within each decision class is safe at all $d$. Compare constant or cut-two terminal policies with the remaining nonconstant terminal partitions. A strict reversal must start at a crossing of forms of different slopes. Testing the neighbouring integers in both directions therefore suffices. The [minimum absolute change](../artifacts/campaign50/phase.json) is positive at entry $(0,3)$, about $6552.802658$ in units of $10^{54}$ ticks. Entry $(0,0)$ also works at a larger cost. The remaining sixteen single entries yield no strict reversal. Joint modifications are outside this certificate.
