# Can ordered collision charts carry all leg permutations?

[Langlands review](langlands.md) · [Signs and powers](cycles.md) · [Grouped readings](folded.md) · [Code](collision.py) · [Data](../../../artifacts/campaign57_pilot/gln_collision.json) · [Independent checks](../../../test_composition57_gln_collision.py)

The suggested experiment combines a diagonal projector with a permutation of the legs. It has a real obstruction already at two moving legs. **The folds depend on the ordering.** Below is a minimal finite common extension, with actual maps under further collisions, a test where all final homology agrees despite wrong support, and an exact integral price of retaining the separate charts. These are deductions in the finite model. Liu treats the ordered collision projector and the permutation on the Whittaker cube in different constructions.

## What comes from the manuscript

In [Liu v2, Set-up 10.8(3–7), p. 113](https://jihaoliu.org/pdf/2612.0205.pdf#page=113) there is a site $x_0$ and $m$ moving sites. The $i$-th double has two copies glued away from $L_i=\bigcup_{0\le j<i}\{x_i=x_j\}$. The fiber product has a fold to the minus chart in each position. [Lemma 10.12(1), pp. 117–119](https://jihaoliu.org/pdf/2612.0205.pdf#page=117) uses pullback after restriction, excision and supports. The joint complement of the folds selects the supported contribution at the total diagonal. The associated Chern-class computation uses $m$ equal to the **number of roots**, with further geometric inputs [on pp. 120–121](https://jihaoliu.org/pdf/2612.0205.pdf#page=120). Its ordered data have more structure than the finite fibers below. The separate [cofiber construction on pp. 148–150](https://jihaoliu.org/pdf/2612.0205.pdf#page=148) includes the Koszul sign on zero coordinates.

The [historical Theory 153](file:///home/ogi-agent/poly_complex/poly_complex/theory-153.md#L30) distinguishes five partitions of three points, braid histories, and fusion. [LIII](../../campaign53_search.md) used the simultaneous eigenbasis of commuting idempotents to recognize an integral combinatorial structure over a binary field. Here we retain the base site, allow arbitrary numbers of legs, specify all fold maps, and compare the *support* of their simultaneous summands under collision. The finite permutation action factors through the symmetric group, so it loses pure braid history.

## At a point

Use the partition $p$ of sites by equality. Its root block $B_0$ contains 0. For a chosen total order on the moving sites put $0$ first and let $D$ consist of those sites repeating a previous value. The fiber is the set of plus-mark subsets $T\subseteq D$. Fold $i$ removes $i$ from $T$, and $F_i$ acts by pullback on integer functions. The monomials $u_A(T)=[A\subseteq T]$ give a unimodular basis by Möbius inversion. This holds for any downward closed family of marks. We have
\[
  F_i u_A=[i\notin A]u_A,\qquad
  P=\prod_i(1-F_i),\qquad
  P u_A=[A=[m]]u_A .
\]
Thus $P$ is zero off the diagonal and sends $f$ there to the full contrast times the indicator of the all-plus chart. The restriction to that chart identifies its image with one free copy of the input rank. In the ordered model only the first occurrence of a value can be missing. Since any first appearance away from $x_0$ blocks the projection, the support test is exact.

At $x_1=x_2\ne x_0$ we have $D=\{2\}$. Swapping the two equal legs fixes the point but would have to conjugate $F_1=I$ to a rank-one operator on a rank-two fiber. More generally **every nonidentity permutation fails somewhere** on an alphabet with at least two values. Use an inversion pair, equal to one another and distinct from the root, and put all other sites in the root block. The repeated site of the pair changes. Equivariance of an individual ordered chart does hold on loci where the repeated set is transported correctly, in particular on the total diagonal.

## A smallest equivariant enlargement

For each block $B$ away from the root, the initial site may be any one of its members. Consequently the union and intersection of the monomial supports over all orders are
\[
 Y_p=\{T\subseteq[m]: B\nsubseteq T\text{ for every }B\ne B_0\},
 \qquad Y_p^{\cap}=2^{B_0-\{0\}} .
\]
Every set in $Y_p$ occurs. Put all unmarked sites first. The family is closed under removing marks and permuted naturally under relabeling. Restriction $T\mapsto T\cap D$ maps it onto every ordered chart, commuting with all the removals. The pullbacks identify the ordered monomials with the correspondingly named ones in the enlargement. If $b_0=|B_0|-1$ and the remaining block sizes are $s_1,\ldots,s_l$, the ranks are

| Receiver | Rank | Where the simultaneous complement survives |
|---|---:|---|
| Common monomials | $2^{b_0}$ | Total diagonal |
| One order | $2^{b_0}\prod_j2^{s_j-1}$ | Total diagonal |
| Minimal enlargement | $2^{b_0}\prod_j(2^{s_j}-1)$ | Total diagonal |
| Allow every site having any partner to be marked independently | $2^{b_0+\sum_{s_j>1}s_j}$ | Every pattern without a singleton away from the root |

**Minimality holds among free linear realizations**, even allowing extra hidden states. Require commuting idempotents indexed by all moving legs and injective intertwining maps of the functions from every order. The integral projectors $\prod_{i\in A}(1-F_i)\prod_{i\notin A}F_i$ split the module directly. Every $A\in Y_p$ must occur as a nonzero summand, each of rank at least one. The construction attains the sum of these bounds. At the two-leg obstruction the respective ranks are $1,2,3,4$. The fourth state creates the false positive. This minimum requires all ordered observers. Merely detecting the diagonal would have a cheaper solution.

For $q$ named values and a fixed $x_0$, the exponential generating function for the sum of minimal ranks over all tuples is
\[
 e^{2z}(1+e^{2z}-e^z)^{q-1}.
\]
The root value has two choices of mark per site. Each other value contributes one when absent and $2^s-1$ on a positive size $s$. One order instead gives $e^{2z}((1+e^{2z})/2)^{q-1}$. These formulas count tuples with their value names. The next comparison uses just equality patterns.

## Further collisions and the false trace

Order equality patterns by merging blocks. $Y_p\subseteq Y_{p'}$ under a merger $p\le p'$, since each new nonroot block still contains an unmarked member. The ordered and overly large families have the same monotonicity. **Extend monomial names** by $u_A\mapsto u_A$. These commuting maps compose exactly and intertwine folds. They are additive. They need not preserve products when a previously forbidden union becomes allowed.

On a strict chain $p_0<\cdots<p_k$ take the free module at $p_0$ with the alternating boundary, applying the indicated extension for deletion of $p_0$. This gives an integral complex with nonzero differentials and an action of the symmetric group for the two symmetric families. Each monomial sector is the order complex of an upper ideal with a terminal point, the total collision. Appending that point with sign $(-1)^{k+1}$, or giving zero when present, contracts the augmented complex. The entire homology is concentrated in degree zero with rank $2^m$. Projecting before taking chains selects just the top monomial. In the correct family it lives only over the diagonal. In the overly large family it survives away from it as follows.

| Moving legs | Correct projected chain ranks, from degree zero | Overly large projected chain ranks | Both projected Euler traces |
|---:|---|---|---:|
| 2 | $1,0,0$ | $2,1,0$ | 1 |
| 3 | $1,0,0,0$ | $5,4,0,0$ | 1 |
| 4 | $1,0,0,0,0$ | $15,23,9,0,0$ | 1 |

The contraction is equivariant. Even traces of all permutations on the final homology agree. Restricting the *supported object* away from the diagonal before globalizing detects the discrepancy. In fact there are $B_m$ allowed patterns for the incorrect support, with $B_m$ the Bell number. From any partition of the moving legs place exactly its singleton sites in the root block. Omitting one fold also fails. With three moving legs the minimal model then has aggregate projected rank six across the 15 equality patterns, compared with one when all folds are retained.

## A permutation on the legs and one on the base

Let $\sigma$ act on the moving legs and $\tau$ on the $q$ named values. The permutation action on the minimal monomial basis makes the trace an actual count. For a fixed tuple require $x_{\sigma i}=\tau x_i$ and $x_0=\tau x_0$. Fix one possible root value. Assign each cycle of $\sigma$ of length $c$ to a cycle of $\tau$ of length $L\mid c$, choosing one of $L$ phases. This visits every value in the assigned orbit. Write $h_D$ for the number of cycles assigned to value orbit $D$. The mark must be constant along a leg cycle. Thus the weight for this assignment, before summing over root choices, is
\[
  \prod_{\text{leg cycles}}L
  \ \cdot 2^{h_{\{x_0\}}}
  \prod_{\substack{D\ne\{x_0\}\\h_D>0}}(2^{h_D}-1).
\]
Exactly one choice is forbidden in each occupied nonroot orbit, marking every assigned cycle. For $\tau=1$ the preprojection trace is the preceding count with $m$ replaced by the number of leg cycles and multiplied by $q$. After projection the trace is $\#\operatorname{Fix}(\tau)$. The [replay](collision.py) compares independent full tuple enumeration on 99 permutation pairs and additional three-cycle tests. With $\sigma$ of type $(3,1)$, three base values and $\tau=1$, the common, minimal and overly large preprojection traces are $48,60,84$ respectively. The minimal projection leaves three. Interchanging two base values gives $4,4,4$ before and one after. A three-cycle of the three base values leaves no fixed root.

## The integral price of going back to charts

Stay over one stratum. Consider one nonroot block $B$ of size $s$. Retain each possible first member $i$ as a chart, keeping all monomials $u_T$ avoiding $i$. There is a surjection
\[
 \Phi:\bigoplus_{i\in B}\mathbb Z\{(i,T):i\notin T\}
 \longrightarrow \mathbb Z\{T:T\subsetneq B\},\qquad (i,T)\longmapsto T .
\]
Price an integer, $S_B$-equivariant map back by the least positive $c$ with $\Phi R=cI$. No equivariance would allow $c=1$ by choosing an available first site. With equivariance the minimum is
\[
 c_1(s)=\operatorname{lcm}(1,\ldots,s).
\]
Indeed the stabilizer of $T$ acts transitively on the $s-|T|$ legal choices. On the coefficient of $T$ this forces divisibility by $s-|T|$, even allowing unrelated entries of $R$. Conversely use equal weight $c_1(s)/(s-|T|)$ on those choices. With a product of the within-block groups the price over several blocks is the product of their prices, by the same orbit argument and independent choices. No permutation of equal-size blocks is required here.

### Several copies with a shared relabeling

For $\Phi^{\otimes k}$ allow different first members in the different copies. With the full product group the price is $c_1(s)^k$. With **one diagonal group** the sharp price $c_k(s)$ satisfies, for every prime $p\le s$,
\[
 r=\min(k,\lfloor s/p\rfloor),\qquad
 e=\lfloor\log_p(s/r)\rfloor,\qquad
 v_p(c_k(s))=re+\left\lfloor\frac{s-rp^e}{p^e(p-1)}\right\rfloor .
\]
Larger primes contribute zero.

**Orbit proof.** For one output tuple let $A_j=B-T_j$ be the allowed first sites in copy $j$. Partition $B$ into cells $C_D$ according to the set $D$ of copies allowing that site. The stabilizer is the product of the symmetric groups of the cells. Its orbits of legal tuples have sizes whose gcd is the precise obstruction for this output. Necessity follows by looking at the one desired coefficient. Integer linear combinations of orbit sums attain the gcd, and transport to other outputs in the orbit defines the map equivariantly. Thus this result allows signed integer maps.

If a tuple uses $a$ distinct first members in a cell of size $h$, the orbit factor is $h(h-1)\cdots(h-a+1)$. Reuse a single member of that cell in all those copies to reduce the factor to $h$, which divides the original one. Hence the valuation of the gcd is the minimum weight of a set cover of $[k]$ by nonempty cells' membership sets $D$, with cost $v_p(|C_D|)$. Zero-cost cells are allowed. The computation uses this formulation. The [unit tests](../../../test_composition57_gln_collision.py) separately enumerate actual tuples and stabilizer orbits.

For the worst case an inclusion-minimal cover uses at most $k$ cells and their sizes sum to at most $s$. Conversely force each of up to $k$ disjoint cells by allowing it alone for one copy. Repeat that restriction on any surplus copies. Therefore the exact maximum is $\max\sum a_i$ over at most $k$ positive exponents with $\sum p^{a_i}\le s$. An optimal list can have $r$ entries. If shorter, split an exponent $a\ge2$ into $1,a-1$ without increasing cost, or add an exponent one when all are one. For a fixed sum balancing any two exponents differing by at least two decreases cost. This gives the formula.

| Block size | One copy | Two, same action | Three, same action | Stable value |
|---:|---:|---:|---:|---:|
| 4 | 12 | 12 | 12 | 12 |
| 6 | 60 | 360 | 360 | 360 |
| 9 | 2,520 | 5,040 | 15,120 | 15,120 |
| 12 | 27,720 | 1,663,200 | 3,326,400 | 9,979,200 |

The stable value $\prod_{p\le s}p^{\lfloor s/p\rfloor}$ also equals the lcm of all one-copy prices over partitions of $s$ sites into independently relabeled blocks. For each prime the maximum is attained by blocks of size $p$ and surplus singleton sites. A **single common first member** in all copies is a third problem. Surjectivity already fails when the allowed sets have empty intersection.

### Full orders and naturality

Instead use the sum over all $m!$ global orders, with $S_m$ acting also on their names, and require a lift commuting with the specialization maps above. The exact multiplier is $m!$. The empty monomial at the discrete equality pattern has all order names in a free transitive orbit. Conversely for $u_A$ take all orders putting unmarked sites before marked ones, each with multiplicity $\binom m{|A|}$. Every one of these orders realizes $A$ whenever $A\in Y_p$, and the rule is independent of $p$. Their contributions add to $m!$. This is a separate occurrence of a factorial from the [shuffle calculation](cycles.md). Its proof uses a free orbit of history names, while the divisor computation counts ordered choices in a product.

Run `python3 -B -m composition.lvii_pilot.gln collision`. This constructs a finite permutation module and an additive specialization complex. Constructing a corresponding object on the geometric doubles would additionally require descent on overlaps, base-change compatibility, supported cohomology and comparison with the fused Satake object. The finite enlargement makes no assertion about that extension.
