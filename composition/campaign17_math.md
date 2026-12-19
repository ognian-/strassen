# Campaign XVII · Exact direction records at every length

19 December 2026 · [Campaign and reproduction](campaign17.md) · [Previous bounds](campaign16_math.md) · [Checks](../test_composition17.py)

**The two endpoint bounds of XVI give the exact wire dimension for a repeated partition, at every allowance and every number of copies.** A specialization of one column disposes of arbitrary unions of layers. For different partitions the same argument gives a finite exact algorithm using an integer flow. The other results below concern the paired digit observations, direct RDIC identities, the five-mode Fox H pencil and costs of evaluating restricted set unions.

## G. Direction records

[Calculator](seventeen/wires.py) · [Results and sample partitions](../artifacts/campaign17/wires.json) · [One-coordinate reduction](campaign15_math.md#reduction-to-a-single-group) · [Fibre lemma](campaign16_math.md#from-arbitrary-subsets-to-layers)

Use the separate-site Theory 150 task of XV. The point site sees the partition block of each direction. The direction site retains the direction record, including the possibility of external records. Maps are linear over $\mathbb Z_{(7)}$. There is one shared identity wire between these two sites and one scalar $7^b$ for the whole target.

Take a largest block $G$, breaking ties by smaller rank in the degree-six evaluation over $\mathbb F_7$. Let $C$ be the union of minimal dependent sets, $L=G\setminus C$ the coloops. Write $c=|C|$, $r=\operatorname{rank}C$, $\ell=|L|$, $D=c-r$. For an independent block use the convention $C=G$, $\ell=0$ throughout. Put
$$
 g(z)=1+(r-1)z+Dz^2,\qquad
 A_b(f)=\sum_{j=0}^b [z^j]f .
$$

For $n\ge1$ copies of this partition and any integer $b\ge0$ the minimum is
$$
 \boxed{s=\max\left\{
 \left\lceil\frac{c^n}{A_b(g^n)}\right\rceil,\quad
 \left\lceil\frac{(c+\ell)^n}{A_b((g+\ell z)^n)}\right\rceil
 \right\}.}
$$
In particular the seven-copy 25–11 example still costs three. This removes the earlier cutoff at twelve copies. Here is a proof.

### A coloop can be moved into the cyclic part

For the moment allow a separate block in each coordinate. Use the filtered rows on each block consisting of constants through cost zero, degree-six functions through one, and all functions through two. Let $R_b(S)$ be the evaluation rank of the rows of total cost at most $b$ on a set of words $S$, modulo seven. By [independent colouring](campaign14_math.md#when-the-original-direction-must-survive) the inequalities $|S|\le sR_b(S)$ for every $S$ suffice for a decoder with $s$ states. The [XVI fibre argument](campaign16_math.md#from-arbitrary-subsets-to-layers) works with arbitrary suffix coordinates. The largest maximizer of $|S|-sR_b(S)$ is unique by rank submodularity, and its fibres coincide within $C$ and within $L$ in each position. The uniform basis distribution used there follows from the same finite grid profile check. An independent block also has equal fibres by permutation symmetry.

Fix one position, $y\in L$, $x\in C$. For every suffix $u$ with $yu$ present and $xu$ absent, replace $yu$ by $xu$. This operation preserves cardinality and **cannot increase rank**.

Indeed, work over the rational function field $\mathbb F_7(t)$. Replace each one-coordinate function $f$ by
$$
 f+(1-t)(f(x)-f(y))\,\mathbf 1_y .
$$
The coloop indicator belongs to cost one. This substitution fixes constants and is invertible on every filtration step, with inverse obtained by using $1/t$. Thus after tensoring it preserves the total filtered row space. Its only effect on the columns is
$$
 v_{yu}\longmapsto t v_{yu}+(1-t)v_{xu}.
$$
When both columns occur, subtract $(1-t)v_{xu}$ and divide the result by $t$, restoring the original column. All columns are now polynomial in $t$. At $t=0$ they give exactly the claimed replacement. Vanishing minors stay zero on specialization, proving the rank inequality.

Apply this to the largest maximizer. The new set would be another maximizer of the same size, so the two sets coincide. Thus the set of positions occupied by coloops ranges over a **downward-closed family** $\mathcal I$. No missing lower layer can occur below a selected layer.

### Exact counts on every such family

In coordinate $i$ use a pivot in $C_i$, the constant, $r_i-1$ further degree-six rows on $C_i$ extended by zero, the $\ell_i$ coloop indicators, and $D_i$ complementary rows supported on $C_i$ at cost two. For a word of row labels let $J$ be the positions of its coloop indicators. The count polynomial at $J$ is
$$
 p_J(z)=\prod_{i\in J}\ell_i z\ \prod_{i\notin J}g_i(z).
$$
A row with $J\notin\mathcal I$ vanishes on all selected columns. Order row and column blocks by the number of coloop positions. Nonzero entries require $J$ to be contained in the column's coloop positions. Diagonal blocks are tensor products of invertible evaluations on the cyclic parts and identity matrices on the coloop letters. Consequently
$$
 |S|=\sum_{J\in\mathcal I}p_J(1),\qquad R_b(S)=\sum_{J\in\mathcal I}A_b(p_J).
$$

The latter is also the number of usable zero-slice Smith factors. As in [XVI](campaign16_math.md#a-recursion-with-two-pivot-choices), the row module contains 49 times the full module. Lift the adapted cost-one rows with their zeros exact, then multiply them by seven. The constant stays unchanged and the complementary rows carry 49. These generate the original row module since the adapted unweighted basis is invertible modulo seven and the cost-one lift choices differ after weighting by multiples of 49. After tensor restriction, the same square triangular evaluation remains invertible over $\mathbb Z_{(7)}$. Its row weights give the asserted valuations. Turning off records outside $S$ and counting generators modulo $7^{b+1}$ makes the inequality necessary even for unrestricted local mixing in this task. Thus the maximum rounded ratio over nonempty ideals is exact.

Use a largest block in each copy. All strictly smaller blocks have at most 17 directions and can reproduce the corresponding column restriction by XV's integral-at-seven left maps. For ties of size 18, an independent block can likewise supply any restriction. Dependent tied blocks have the same size, rank 17 and no coloops by the grid profiles. They give identical counts and admit the same wire price by the preceding argument even if the actual evaluation rows differ. Apply the colourings separately on each block word, reusing wire labels with the direction record controlling the choice. The level map is the identity throughout.

### Why only two endpoints matter for repeated copies

Permutation symmetry now makes the ideal a prefix of coloop counts. With $k$ cyclic positions, the density of its contribution is
$$
 P_k=\Pr(X_1+\cdots+X_k\le k+h),\qquad h=b-n,\qquad
 \mathbb E z^{X_i}=g(z)/c .
$$
The probability is zero for a negative cutoff. A prefix density is the weighted mean of $P_n,P_{n-1},\ldots,P_k$ with weights $\binom nj c^j\ell^{n-j}$ at index $j$. For a unimodal sequence the running weighted means first increase and then decrease, since once the next term lies below the mean all subsequent terms on the descending side do too. The minimum mean therefore occurs at the first or last prefix. Reversing a unimodal sequence preserves unimodality.

It remains to show that $P_k$ is unimodal. Only $\ell D>0$ needs proof. Write $a_{k,j}=[z^j]g(z)^k$, extended by zero. Conditioning on the last letter gives
$$
 c^{k+1}(P_{k+1}-P_k)=a_{k,k+h+1}-D a_{k,k+h}.
$$
Set $A=(r-1)/\sqrt D$ and $q_{k,j}=[z^j](z^{-1}+A+z)^k$. Then $a_{k,k+j}=D^{(k+j)/2}q_{k,j}$. The 84 admissible triples checked in XVI satisfy $A^2\ge2$. For $h\ge0$ symmetry and unimodality of the coefficients $q$ give a nonpositive difference, as in XVI.

For $h=-d<0$ the sign is that of $q_{k,d-1}-\sqrt D\,q_{k,d}$. On the nonnegative half-line the row vectors $q_k$ evolve by right multiplication by
$$
 M=\begin{pmatrix}
 A&1&0&\cdots\\
 2&A&1&\cdots\\
 0&1&A&\ddots\\
 \vdots&\vdots&\ddots&\ddots
 \end{pmatrix}.
$$
Every ordered two-by-two minor is nonnegative. A nonzero negative product can occur only on adjacent principal rows and columns, giving $A^2-2$ at the boundary and $A^2-1$ elsewhere. The two rows $q_0,q_1$ also have nonnegative ordered minors. The two-row determinant expansion for a product propagates the property to $q_k,q_{k+1}$ for every $k$, using finite supports. Hence $q_{k,d}/q_{k,d-1}$ is nondecreasing from $k=d-1$ onward. Before that both entries vanish. The sign of the increment can change only from positive to negative, proving unimodality and the formula.

The [finite checks](../artifacts/campaign17/wires.json) independently enumerate every prefix at lengths 1 through 24 and 32, 48, 64. All **76,860** rounded comparisons agree. The whole-block term alone falls short in 1,055 of them, counting parameter triples including redundant ones.

### Mixed partitions by integer flow

Group positions with the same $(c,r,\ell)$ into types of multiplicities $n_i$. The ideal objective above depends only on the types. Taking the union of all maximizing ideals preserves optimality by additivity on sets and makes it invariant under permutations within each type. Thus one vertex per count vector $v$ suffices, with polynomial
$$
 p_v=\prod_i\binom{n_i}{v_i}(\ell_i z)^{v_i}g_i^{n_i-v_i}.
$$
Omit positive counts if $\ell_i=0$. For a proposed $s$ put weight $p_v(1)-s A_b(p_v)$ at each vertex. Connect the source to positive vertices and negative vertices to the sink with capacities equal to absolute weights. Give every edge to an immediate predecessor capacity greater than the sum of absolute weights. A minimum cut has a downward-closed source side and maximizes its weight, by subtracting the cut capacity from the total positive weight. A positive result supplies a stronger necessary ratio. Raise $s$ to its ceiling and repeat. Starting at the largest endpoint-box price gives a finite exact algorithm, including when some types have no coloops. The number of count vectors can still grow exponentially in the number of types.

For example, use seven copies each of the bipartitions with lower-set heights $(6,6,6,6,1,0)$ and $(6,6,6,6,6,2)$, each paired with its complement. At $b=12$ the whole-block ratio rounds to **67**, and the exact answer is **68**. At $b=13$ the corresponding values are 14 and 15. All 12 archived mixtures attain their largest endpoint-box bound for every allowance. The algorithm also tests nonrectangular ideals. We leave open whether the simpler box bound is universal.

## F. Adding two digit bases together

[Quotient and pair sweep](seventeen/digits.py) · [Interval and pair decoder](../artifacts/campaign17/digits.json)

Keep [XVI's two marked loop lists](campaign16_math.md#f-adding-any-one-observation-base) and their old bases. Write arrival $k$ for the first constraint flag containing the functional, at modulus $2^k$. Four is the default if it has not been captured through eight, since the original modulus-sixteen identity persists.

At modulus eight eliminate unit pivots of the old rows. Both lists have 23 pivots and 21 free coordinates with no remaining old row. The old module is a direct summand, so reducing the new observations and the marked functional to the free coordinates preserves the tests. In detail the level-$k$ membership test asks for $2^{k-1}f$ in the row module modulo $2^k$. Reduction commutes with scaling and with decreasing the modulus. Thus one may reduce a zero-one lift of $f$ first and keep just its parity.

Split the base range at all floor quotient changes as in XVI. Within each interval remove zero and duplicate rows and identify unit multiples modulo eight. The two lists have exactly the same ordered runs and reduced target. The **6,177** maximal runs use **428** different row lists. For each pair concatenate the two lists and recompute the flags. A class of size $w$ contributes $\binom w2$ pairs internally and $ww'$ across two classes. This covers all **92,908,712,099,841** unordered pairs of distinct integers between 2 and 13,631,488. Larger bases add only zero rows. The three arrays in the archive give inclusive triples (first, last, class), single arrivals and a lower triangular table of digit strings. For classes $i\ge j$ read character $j$ in row $i$, starting at zero.

| Earlier single arrival | Joint arrival | Pairs | Example |
|---:|---:|---:|---|
| 2 | 1 | 3,797,418 | 15, 17 |
| 3 | 1 | 337,303 | 25, 320 |
| 3 | 2 | 193,052 | 25, 385 |
| 4 | 1 | 884,850,121 | 25, 301 |
| 4 | 2 | 516,441,233 | 25, 141 |
| 4 | 3 | 253,379,731 | 25, 302 |

There are **1,658,998,858** strict improvements. Each example was also checked in the original coordinates of both lists. The count concerns these two witnesses. Equality of the pair tables here does not follow from equality of single arrivals alone.

## G. RDIC identities and generator selection

[Construction](seventeen/rdic.py) · [Integer duals and coverage](../artifacts/campaign17/rdic.json)

At centre 3,070,663, use the same 334 mask and deletion queries per additional base as [XVI](campaign16_math.md#g-the-missing-rdic-functionals). At base 58 each of levels two and three has 145 positive gaps, 73 outside the old library span. For each first uncovered case prune rows in forward and reverse order while retaining a functional in the joint space outside the separate space. Keep the shorter inclusion-minimal list. Recompute the dual with integer coefficients.

**Two modulus-four identities suffice for all 146 misses.** The level-two records have 20 and 18 terms and masks 7659 and 385806. The first covers 61 queries per level, the second the other 12. For a dual $y$ on the listed integer rows $v_i$ the check is $\sum_i y_i v_i=2f\bmod4$, coordinate by coordinate. Double both sides for level three. Equality of observation vectors permits substituting another available row. The functional must still lie outside that query's separate space. The independently pruned level-three list also works, with a different first identity.

The 28 distinct row values common to all 73 queries have a joint flag of dimension 23 contained in every separate space at each tested level. Thus no single identity with **fixed observed row values** can work throughout. This proves minimality with that rule, even allowing arbitrary support size. The archive's portable field replays the level-two identities across both levels.

For chart-specific generators let $S,J,F$ be the separate, joint and old library spaces. For each missed unit gap pick $f\in J\setminus S$. Maintain the affine constraints $g\in f+S+F$ on a new generator. Start with zero, recompute a solution by binary elimination only on the first failure of the current choice, retaining earlier constraints, and check all cases again. In the archived order a single update suffices on each base and level. The first masks are 83 for base 53 and 75 for base 58, both without deletion. The solutions 75497472 and 276824064 respectively cover all 72 and 73 misses. Even these two first constraints have empty intersection, giving a short witness that one common generator cannot serve both bases. This rule uses joint elimination to detect failures during learning.

At additional bases 68 through 99 there are 10,688 fresh queries per level, with 2,657 and 2,711 positive gaps. The **old span already detected every one**. This panel gives no evidence that the generator choice generalizes to a third missed chart.

## H. A binary block for rational Fox H collisions

[Rational calculation](seventeen/fox.py) · [Sieve](seventeen/fox.cpp) · [Retained roots and determinants](../artifacts/campaign17/fox.json)

**Two observation orders determine all five-mode product weights for nonnegative integer profiles with entries through 64.** The unrestricted rational question remains open. We obtain an exact algebraic test for signed rational splitting on the entire relevant chart, then use it to enlarge the finite exclusion.

Let $H=H(a,b,c,d)$ be the Hessian of the [kernel pencil](campaign16_math.md#h-a-projective-search-for-rational-fox-h-collisions). Retain $d\ne0$, necessary for a nontrivial nonnegative collision by XIV. Put $v=(1,2,3,4,5)^\top$. Direct multiplication gives $Hv=d(36,-36,0,6,0)^\top$, so $v^\top H v=-12d$. Split off this line. The induced form on $e_2,\ldots,e_5$ has pairing
$$
 B(u,w)=u^\top H w+\frac{(u^\top Hv)(w^\top Hv)}{12d}.
$$
The last two basis elements span a hyperbolic plane since $B(e_5,e_5)=0$ and $B(e_4,e_5)=2d$. Take
$$
 u=2d e_2+b e_4,\qquad w=2d e_3+(c+3d)e_4.
$$
Both are perpendicular to $e_5$. To make them perpendicular to $e_4$ subtract appropriate multiples of $e_5$, leaving their mutual pairings unchanged. Write $S=\left(\begin{smallmatrix}x&z\\z&y\end{smallmatrix}\right)$ for this final block. The [explicit cubics](seventeen/fox.py) satisfy
$$
 xy-z^2=-4d^2(Aa^2+Ba+C)
$$
with the coefficient polynomials of XVI. Here $B$ in the quadratic denotes its linear coefficient. The checker verifies the identity by homogeneous normalization at $d=1$ and triangular interpolation through degree six.

**Rational signed splitting is equivalent to**
$$
 xy=z^2,\qquad 3dx,\ 3dy\text{ both rational squares, allowing zero}.
$$
Necessity follows because rank is at most four, and any four-vector restriction of a difference of two products has square determinant. Use the line, the hyperbolic plane and either remaining vector. The determinants are $48d^3x,48d^3y$. Conversely the conditions give $S=3d\,tt^\top$ over the rationals, using either nonzero diagonal entry, or $t=0$ if both vanish. The line and this block have form $3d((t^\top q)^2-4s^2)$, one product. The hyperbolic plane is the other. Rational rescaling absorbs signs and the Hessian convention. Nonnegative factors impose a further constraint.

Normalize $(b,c,d)$ to primitive integers with $d>0$, allowing arbitrary rational $a$. Use the box $|b|\le8192,\ |c|\le4096,\ 1\le d\le4096$. For each prime from 5 through 31 pass automatically if $dA=0$ modulo that prime. Otherwise $a$ is integral there since it solves a quadratic with unit leading term. A root modulo that prime must exist with both diagonal square tests passing. Intersect the permitted residues by bit sets before exact discriminant and minor checks.

| Stage | Count |
|---|---:|
| Integer triples before the primitive restriction | 549,856,481,280 |
| Survive all local filters | 690,244,278 |
| Nonnegative square discriminant | 33,876 |
| Primitive triples entering exact root recovery | 3,870 |
| Rational roots counted over those triples | 3,931 |
| Split over the rationals | **0** |

For $M=4096$, absolute term sums bound $|A|,|B|,|C|$ by $32M^2,460M^3,4140M^4$. The coefficients fit signed 64 bits, the discriminant fits signed 128 bits, and the root is below $2^{50}$. The exact checker handles linear and constant cases and finds no identically zero pencil in the box. It recomputes every retained determinant over the integers and checks agreement with the binary test. The tests independently scan the smaller box at $M=12$.

As in XVI, before normalization $b=\delta_{34},c=\delta_{44},2d=\delta_{45},-c-3d=\delta_{35}$ for the differences of product coefficients. Thus $d$ is integral. Entries through 64 give $|b|\le8192, |c|,|d|\le4096$. Primitive normalization preserves the bounds. The known positive real collision remains consistent with this result.

## I. One restricted union panel at a time

[Acquisition and evaluator](seventeen/rdic.py) · [Storage and reads](../artifacts/campaign17/union.json) · [Timings](../artifacts/campaign17/union-seconds.json)

Rebuild each of XV's 240 eight-label panels independently from its loop list. Compute every separate and simultaneous constraint rank, then the signed inclusion–exclusion coefficients of the difference. This common acquisition includes all 256 masks per panel. The task is to price **the correction** once a panel is produced. It does not measure a solver that acquires just the subintersections for a single known query.

Compare a neutral-mask shortcut with sparse signed terms, a reduced decision graph with an optimal variable order per panel, and a flat lookup built by subset zeta. All 61,440 evaluations agree. Storage below counts scalar entries in the finished structure. Sparse uses one mask plus two entries per term. The graph uses a root, three entries per internal node and one value per terminal. Working tables during construction are additional.

| Method | Summed storage | Peak per panel | Query work on all masks |
|---|---:|---:|---:|
| Sparse | 2,820 | 289 | 371,392 containment tests including shortcuts |
| Ordered graph | 4,095 | 183 | 48,888 branches |
| Flat | 61,440 | 256 | 61,440 indexed reads |

There are 991 internal nodes across isolated graphs against 591 in XV's shared graph. The largest stored signed coefficient or output uses 38 magnitude bits. Common acquisition took 73.82 s in the recorded run. Additional construction totals were 0.306 s, 33.625 s and 0.317 s respectively. The graph total includes tabulation, order search and verification. Median query times summed over one random-order query per panel were 332, 281 and 111 microseconds, estimated by repeated passes over all masks. In this timing model the flat table recovers its extra build time against sparse after about 49 queries per panel. The graph wins on peak storage and loses to flat on both time components. These timings are sensitive to load. The timing arrays give acquisition, the three builds in table order, then the three per-query estimates.
