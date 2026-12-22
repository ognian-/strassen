# XXXIX proofs and limits of the searches

[Results](campaign39.md) · [Protocol](thirtynine/protocol.md) · [Prior geometry assessment](campaign39_geometry.md) · [Next questions](campaign40_plan.md)

## A closed paired-reader price

Use the [four-state rectangle and the two separating probes](campaign37_proofs.md#a-paid-reader-with-substitutions-and-flags). A single $X$ costs 9, a single $Y$ costs 8, and a joint read costs $p\ge0$. One substitution can corrupt a whole joint response. For every integer $e\ge0$, with no flags, the exact worst adaptive price is
$$
 \min\{(2e+1)p,\ (e+1)p+9e,\ 25e+17\}.
$$
The switches for $e>0$ are $9$ and $16+1/(e+1)$. The upper bound works on all 2,556 states.

For the first line take a majority of pairs. For the last line use the earlier single-coordinate protocol. For the middle line buy $e+1$ pairs. A candidate with multiplicity $m$ has $m-1$ errors left, and no unobserved candidate survives. The sum of one plus residual budget over possible truths is at most $e+1$. While two survive, query any single coordinate distinguishing them. Every answer lowers this sum by at least one, so at most $e$ further singles suffice. Invalid pairs can be discarded.

For the lower bound grant a best possible reader of either coordinate or both on the rectangle. Useless probes can be ignored. Two remaining truths with budgets $a,b$ can force $a+b+1$ distinguishing reads by keeping both feasible until their allowances are spent. For $p\le9$ use a pair differing only in $X$. For $p\ge17$ replace each joint query by two singles, which can simulate it under the same fault limit.

For $9\le p\le17$ count single $X$, single $Y$ and paired reads by $n,m,q$. Answer the singles with zero and the pairs with $(1,0)$. The numbers of disagreements with $00,10,01$ are $q,n,m+q$. Continue **until just before** a query would take either $n$ or $m+q$ past $e$. All three truths still survive. The next query has already been selected.

* If the next read is the $(e+1)$st single $X$, give the common truthful answer for $00,01$. These two require at least $2e+1-2q-m$ further informative reads, each costing at least 8. Total cost is at least $25e+17+(p-16)q$. For $p\ge16$ this suffices. For $p<16$ subtracting the middle line gives $1+(16-p)(e+1-q)>0$.
* Otherwise $m+q=e$. Keep $00,10$ and force $2e+1-n-q$ informative reads including the next read if paired. The total is at least $9(2e+1)+8m+(p-9)q$ plus either 8 or $p-9$. This is at least the middle line.

The [finite games](../artifacts/campaign39/chiral.json) with three substitutions match on both alphabets. Flags are a separate budget. With one flag the middle plateau costs 100 from $73/5$ to 16, followed by $36+4p$ up to $65/4$, then 101. This illustrates why simply adding a retransmission charge to each of the three lines can miss a switch.

## One extra negative probe

Use the [earlier private-interior model](campaign38_proofs.md#exactly-21-three-owner-first-hits). The all-negative default must still be A since there are 83 A owners. Choose one first occurrence per B and give the extra probe a dummy B label 80. For each of the 61 C owners mark its first occurrence. Forget the C coordinate on unmarked probes. Grant the dummy any physical A,C pair, even when B is present and the probe could only occur later. A wasted step can be dropped, returning to the bound of 21.

Let $x_{abc}$ denote a selected option. Require exactly one per B including the dummy and exactly one per marked C. An A occurrence is free if it is unmarked or at the dummy. Otherwise it can cost a triple. Let $z_a$ be one if the first occurrence of A owner $a$ costs a triple. Group its paid options by fixed B, and separately by fixed marked C. For either such group $G$,
$$
 z_a+\sum_{\text{free for }a\text{ outside this group key}} x_{abc}
 \ \ge\ \sum_{(a,b,c)\in G}x_{abc}.
$$
At most one member on the right can occur. When it does, a free occurrence excusing the payment cannot use the same key. Allowing a free occurrence later only weakens the inequality.

The [certificate](../artifacts/campaign39/certificate.json) gives scaled multipliers on all 382 rows. The [verifier](thirtynine/certificate.py) reconstructs the options and checks signs in integers. For multiplier sum $w^TM$ subtract it from the scaled objective $Dc$. Add every negative residual coefficient to $w^Tb$ since each variable is in $[0,1]$. The result is **18,000,000 at scale 1,000,000**. This bound even holds for the fractional relaxation. The [physical reader](../artifacts/campaign39/readers.json) has two singles, 61 pairs and 18 triples. Its private positive branches fit depth 81. A second [integer optimization](../artifacts/campaign39/relax.json) agrees.

[Constrained joins](thirtynine/joins.py) split the same eighteen children into halves using strides 1, 5 and 7 modulo 18. Recursively enumerate every unordered binary split inside each half, fixing one child on one side. Reject banned clades and multiply counts for the two subtrees. Equal Fitch vectors can be combined because all later joins and the final ranking use only those vectors. This covers the three specified root splits exactly with fixed child interiors. The [interval experiment](thirtynine/trees.py) clips intermediate layers at 128 and is a separate control.

## The exceptional wire centres

Keep the [normalization of XXXVIII](campaign38_proofs.md#the-sixteen-slot-test). Write $g_y=f_y-\mu$. Delete the $m$ coincident slots and factor the remaining sum as $UV^T$. Then
$$
 8-m\le r=\operatorname{rank}(UV^T)
 \le\min(\operatorname{rank}U,\operatorname{rank}V),\qquad
 \operatorname{rank}U+\operatorname{rank}V\le16-m .
$$
Indeed, a generic linear combination of the zero moment equations gives $UDV^T=0$ with invertible diagonal $D$. Also a hyperplane avoiding $\mu$ can contain at most eight observations by the [affine test](campaign37_proofs.md).

At $m=1$ the rank is seven and at least one factor rank is seven. The coincident $Q_c$ is a rank-one projector since $I-Q_c$ has rank seven. A functional killing all the other terms and taking value one on $I$ exists by annihilating the rank-seven factor span on its deficient side. Applying it to the full equation forces
$$
 \sum_x(-1)^{x\cdot c}P_x=I_7
$$
in the normalized coordinates. This is a transposed singleton constraint on a lift. It does not construct that lift.

**Odd directions.** All lines of odd multiplicity among the fifteen shifted observations must lie in one vector plane. To see this, split the $Q_y$ into connected components of their matrix-span matroid, with zero terms as isolated slots. In each component of size $N_i$, its sum has rank $r_i$, its span has dimension $d_i$, and its directions span dimension $s_i$. The zero moments hold separately. Thus $N_i\ge2r_i$ and $s_i\le N_i-d_i$. By the [connected factor lemma](campaign28_extraction.md#a-rank-bound-for-seven-nonzero-patterns), $d_i\ge2r_i-1$. Since $\sum r_i\ge7$, at most one unit of slack $N_i-2r_i$ is available in total. Every component with zero slack has even size on a single line. Only the exceptional component can leave odd lines and it has $s_i\le2$.

Moreover if the factor ranks sum to fifteen, then $D\operatorname{im}V^T=\ker U$. As in XXXVIII, diagonal ratios split $\operatorname{im}V^T$ by lines. On a line of size $n$ and image dimension $k$, the rank contribution is at most $\min(k,n-k)$. Rank seven therefore allows only one odd line. Every surviving multiplicity-one case has at least three, forcing **both ranks seven**.

[Exact enumeration](../artifacts/campaign39/wires.json) uses the same address types, rational coefficient grid and rank-two filters. The odd-line span excludes all 1,584 circuit singletons. All 2,704 paired singletons survive. At multiplicity two, affine tests remove 8 paired and 408 circuit centres, leaving 6,752 and 3,552 respectively. The 44–56 interval is unchanged. For the separate matrix supplier search, the [binary projector](thirtynine/physical.cpp) replaces the retained basis vector by its XOR with another available vector while flipping one bit of each other factor. It skips both occupied directions when projecting. All 576 trials fail binary necessary conditions before any signed lift.

## A fixed machine with a variable initializer

Use the [shared-order control](campaign39_geometry.md) for two mandatory insertions, 2 and 256 in either order, then two arbitrary letters. A literal is one of 512 nine-bit masks. The machine is deterministic with a fixed decoder for each output cell even at intermediate layers. No layer counter is available.

1. With one common initializer the earlier minimum is 246. With the order available **only at initialization**, each order alone requires 229 states, so their maximum is a lower bound. [Align the two tables](thirtynine/fold.py) by common maximal groups, then images by a mandatory letter. Pair the remaining singletons 221 and 252 and exchange the second table's 121 and spare positions. Use the first table with column 8 from the relabelled second table except at position 71. The [certificate](../artifacts/campaign39/fold.json) gives the permutation, both initializer arrays, the table and every reachable state fibre. At every state the intersection of permissible outputs in each cell is nonempty across both orientations. Choose the least set bit of that intersection for a static decoder. The two displayed initializers differ at 19 literals. This is an upper bound on the number of exceptions.
2. With three free insertions, each individual order needs 232 states. A shared initializer needs 249. For each lower bound the stored private literals admit pairwise separation by a legal prefix. The separator may depend on the pair. Every resulting group has a legal static decoder. For a possible first letter $e$ the destination group contains every $v\lor e$. For any other letter it contains $v\lor258\lor e$. At the second mandatory step the first bit is already present, and thereafter both are present. This inductive invariant proves that the same tables work for **every longer free suffix**. The private pair bounds persist because earlier layers remain observable.
3. For the separate four-fibre problem, demand a further packet above the unconstrained minimum in the target fibre of the dropped edge. Keep every internal transition and the original total size. In reverse topological order intersect menus with all allowable preimages. Only maximal packets are needed for covering. The experiment requires distinct maximal packets at the split target. Of 96 attempts, 64 succeed. In 32, the last target, reached by letter index 7 or 4, fails this requirement. Every old witness and successful new one accepts all the fixed external incoming packets. In the [opposite direction](../artifacts/campaign39/exterior.json), every old witness fails four or five individual outgoing packet tests, and every new one fails six. This locates a boundary failure for those witnesses. Other packet choices could behave differently.

## A paid library and legal schedules

**Transport.** For each of the two failed keys on quotient 170892 the [search](thirtynine/transport.py) retains the original plus all four ordered parity rewrites. A two-dimensional projection of a three-row span meets the two old rows in a nonzero direction. Choose $k$ from $a,b,a\oplus b$. For each defect pair $u,v$ the new row must take value one on every member of $\{u,v,u\oplus v\}$ annihilated by $k$, and zero on every anchor. These affine equations are necessary and sufficient for that choice.

Start with the union of the physical supports used by a pair of rewritten codes. Eliminate on those columns, carrying the omitted coordinates along. An inconsistent XOR with right side one requires purchasing at least one of its missing coordinates. Take the union of these cuts across choices of $k$ for a failed projection. Branch on every bit in that union and prune visited supports, forbidden bits and supports already at the incumbent price. Thus every cheaper support has a searched branch. Replay each resulting two-row decoder against its original checks. Menu address 5 buys mask 17179960228, using 9 coordinates across the two keys at traffic 30. Combining with the independent 36/261 gives **45/291**. Of the original ten positions, masks 256, 512, 16384 and 65536 are indispensable under these rewrites. Each of the other six can be dropped individually while keeping nine. The count assumes the original traffic convention for the added physical row.

**Compiler.** With inputs and live results charged at cuts, the earlier [ideal obstruction](campaign34.md) forces a cut of at least 17 live values in every order. Thus any budget of exactly $17-C$ absences must have them all active at such a cut. The [search](thirtynine/compiler.py) starts at 15 live inputs, including one initially absent at cap 14. It reloads at first use. When a step would exceed capacity it tries every live value for the new absence. Any earlier start of that absence could be postponed to this first excess without increasing the sum. A return before all absences have opened is impossible at minimum count. The current absence mask, remaining operations and number of starts determine future possibilities. Cache failures by the greatest remaining duration allowance they disprove. Charge after each operation, on the initial cut and after each output in the declared order. For all 144 schedules (36 distinct models), cap 14 has a witness with three starts and duration 89. At cap 15 the search excludes duration 45 and realizes 46 with two starts. The 89 is a feasible value. Early voluntary reloads are outside the duration optimization.

**Walsh.** A date alone can allow many operation orders. Under each of the four precedences, the left panel has two forced dates. The vector $(6,5,7)$ admits a single common order for 4,637 graphs. The other 99 need $(4,5,7)$ or another admissible date. [Subset dynamic programming](thirtynine/walsh.py) finds three orders covering them in groups of 41, 26, 32. Three recorded dependency rows are pairwise incompatible at *every* date they share, and none permits $(6,5,7)$. A row forced to that last date proves the fourth order necessary. On the right $(5,6,7)$ works on all 4,381 graphs. The recursion enforces union dependencies and checks the live bound of 21 separately on each graph at every cut. With one installed sign vector per assigned date group chosen among the observed spellings, sum the Hamming costs over the twelve operand signs of every retained signed spelling. The resulting separate charges are 453,696 and 7,036 on the left and 471,416 on the right. Reassigning overlapping graphs to optimize that secondary charge remains open.

**Exchange.** Edge prices are positive. At each case and fixed prefix the reverse layer solver reports each strict reduction in suffix cost with increasing available length. Other suffixes are dominated at that same case and prefix for both cost and length. For extending a prefix only feasibility is needed. The next step is regenerated from all outgoing edges. At the two final lengths we use all improvements in both suffixes, match the physical prefix, enforce the separating cut, and retain every nondominated (sum, total length) under the original maximum. The [fronts](../artifacts/campaign39/exchange.json) distinguish the single-step losses at the two shorter prefixes.

## Shared labels and curvature

Use the assumptions of the [assessment](campaign39_geometry.md) for one common two-valued basis label. The [finite relaxation](thirtynine/geometry.py) uses one variable for each nonempty subset of ABCD, then ABCDE, then ABCDEF. A through F are the count pairs $(0,0),(1,0),(1,1),(0,1),(2,0),(0,2)$ with a half-unit prior per coordinate. Singletons cost zero and pairs use midpoint values from rational distance enclosures. Impose inclusion, the radial-span lower control and diminishing returns on every nonempty base. Iterating one-site diminishing returns proves intersecting submodularity. In particular copying to a new site costs at most its distance from any old site, so moving a single leg obeys the corresponding bound in both directions. The radial lower control follows already from inclusion and pair distances. Impose equality upon adding a site strictly inside the Klein triangle of three existing sites, conditional on geodesic extension. The six incidence tests are stored as bitmasks, with A the low bit.

These are numerical linear programs. The [archive](../artifacts/campaign39/geometry.json) retains a full subset price vector for each optimizing endpoint. The tests replay the inequalities within $10^{-9}$ after rounding. We use two extra assumptions separately, first the planar half-perimeter value on every triple, then also the Euclidean tetrahedron value on ABCD. Neither follows from six pair distances alone.

| Prescribed prices | ABCD on four sites | ABCD on six sites | ABCDEF on six sites |
| --- | --- | --- | --- |
| Pairs only | 0.716618–0.973638 | 0.716618–0.973638 | 1.168455–1.344283 |
| Also triples | 0.797658–0.845128 | 0.810801–0.845128 | 1.222041–1.256369 |
| Also tetrahedron | 0.844889 | 0.844889 | 1.222041–1.256130 |

**A five-site obstruction to mixing rules.** A shortest closed tour through all points may pay for a redundant interior stop. Half its length overcharges by up to 0.001209 in these checks. Using the half-perimeter of the hyperbolic convex hull instead passes the finite inequalities within tolerance. Now replace just ABCD by the Euclidean tetrahedron width. The intersecting inequality
$$
 \delta(ABCD)+\delta(ABCE)\ \ge\ \delta(ABC)+\delta(ABCDE)
$$
fails by about 0.000238956. The left side is approximately $0.844889286+0.845976619$, the right $0.640356276+1.050748585$. Keeping those first three prices requires $\delta(ABCDE)\le1.050509629$. Several compatible *lists* meet the restriction. The earlier Hilbert obstruction on ABCE and this price failure are distinct. These tests establish neither existence nor impossibility of a spectral system pricing all tensors on the hyperbolic plane.

### An exact conditional interval

The middle row admits a stronger result. Write $T(S)$ for half the perimeter of a triangle and $d$ for the pair distance. Under the triple and interior assumptions above, the allowed values of $\delta(ABCD)$ form the entire interval $[L,U]$ with
$$
\begin{aligned}
U &= T(ABC)+T(ACD)-d(AC),\\
L_{4}=L_{5}&=T(BCD),\\
L_{6}&=T(ABC)+T(ACD)+T(AEF)-T(ACE)-T(ACF).
\end{aligned}
$$
The upper bound follows from intersecting the first two triangles. Inclusion gives the first lower bound. On six sites B lies inside ACE, D inside ACF. Intersect ABCD with ABCE, then ABCDE with ACDF. Adding the two inequalities cancels ABCDE. The remaining whole-set price dominates the price of AEF. This proves the last bound. It raises the minimum by more than $0.013142816$.

For attainment the [six endpoint certificates](../artifacts/campaign39/overlap.json) supply a linear combination of actual pair distances for **every** nonempty subset. Pairs are identified only by swapping the two original count coordinates. The [construction](thirtynine/overlap.py) uses the numerical search to suggest tight equations, solves for coefficients by rational elimination and verifies the entire inequality system again. Each determinant giving a Klein orientation has constant sign over the corners of its coordinate box. Multi-affinity extends this to the box. Applying the [outward distance bounds](killing_pilot.py) after collecting like coefficients leaves only zero identities or strictly positive slacks. Inclusion and pair distances imply the radial bound by the triangle inequality. Convex interpolation attains every intermediate price. This proof covers the stated finite inequalities with specified triples. It does not assert an extension theorem for tensor prices.

**The width lies strictly inside.** In the [symmetric tetrahedron](campaign39_geometry.md) use $A=(0,0,0)$, $C=(c,0,0)$, $B,D=(x,\pm d(BD)/2,z)$. Projection to the first two coordinates can only reduce Gaussian width by conditioning on the projected Gaussian and using convexity of the support function. The projected convex quadrilateral has normalized width
$$
\sqrt{x^2+d(BD)^2/4}+\sqrt{(c-x)^2+d(BD)^2/4}>0.84046>L_6.
$$
Here $0.18522613<x<0.18522614$ and $0.43558430<c<0.43558432$ by the rational enclosures. In the other direction, the variation of a linear functional around ABCDA is at least twice its range. It is strictly greater on an open set of directions since the nondegenerate tetrahedron admits alternating high and low affine values. Averaging over the normalized Gaussian gives strict inequality between the width and half the cyclic perimeter, which is $U$.

Consequently even the actual tetrahedron width is feasible with adjusted subset prices. Keeping the hull prices on ABCE and ABCDE forces $\delta(ABCD)\ge U$ by the displayed five-site inequality, since their hulls are ACE and AECD. The cycle order follows from the same Klein orientation checks. Thus the **sign** of the obstruction is independent of the numerical dihedral-angle evaluation.

### Marked observations and Pascal geometry

**Killing fields.** In a block with masses $x,y$ and increment $u,v$, the [exact checks](thirtynine/killing.py) recover loss $(xv-yu)^2/(4xy(x+y))$. Of 256 directions, the two proportional choices per mass vector preserve the conditional distribution and both single-member moves change it. B and D agree after merging but have different named-letter probabilities. A and C even agree on the first named read with probability $1/2$. After the same first success they predict $3/4$ and $5/8$. The generator on $p^2$ has values 2 and $2/3$ there. Observing $p$ alone at the symmetric point would miss the clock. In the marked half-plane test an observed gap $g$ is embedded as $(2^g-1,1)$ against $(0,1)$. The three derivatives correctly predict which of translation, dilation and the third Möbius flow preserve each tested gap. This is a readout test. The [actual discrete continuation](../artifacts/campaign39/smooth.json) at reserve 45 and action 2 separates gaps 4 and 3. It rules out quotienting by the common scale when a gap must be reported in physical units.

**Spacing.** The [integer-height proof](campaign38_proofs.md#pascal-spacing-with-a-movable-centre) applies verbatim for half-integral $h$ because $B=(n-1)(n+1-h)$ is integral for the two odd sizes. On the relaxing side the least successor is $a+\lceil(a+h)/R\rceil$. It is monotone in $a,h$ and antitone in $R$. For two adjacent instances a first shared successor occurs exactly when the two integer expressions agree, with the strict counterpart using $1+\lfloor(a+h)/R\rfloor$. Equal starting slopes persist precisely while every such ceiling agrees. For example $23$ and $23.5$ start $2,5,9,13$ in size 41, but differ in their worst ratios. Check all three lower bounds at every half step including the previous integer grid. At $23.5$ the balanced ratio is $17/2$, and the 127,920 directed corner tests attain the lower bound. Its excess area is 0.00093036754137. At size 29 the best odd half step, $16.5$, has excess 0.00091837761728 and loses to 16.


## Robust prices and finite information

**Fox instruments.** Count four erasures from the enlarged physical bank after two purchased instruments fail. A purchase costs $a$ per instrument that succeeds alone and $b$ per other instrument, both nonnegative. The [three incidence cuts](../artifacts/campaign39/fox.json) each need three purchased hits, preserving one after failures. They imply that a purchase of size three must consist of the three individual successes 4,12,13. Size four requires at least one individual success. Size five can use none. The cuts allow 6,909 five-member purchases of this last kind. Passing a cut alone says nothing about lifting all projections.

The [previous controls](../artifacts/campaign38/fox.json) attain the first two alternatives. In 2,3,14,18,19 every surviving triple with two of 2,14,18 inherits a previously tested pair. Each of the remaining three triples was checked against every base including coincident purchases. The 3,833,456 additional deletion tests use the prior determinant and [ray tests](../artifacts/campaign39/rays.json). There are no unresolved residuals. For $b\le a$ a larger set costs at least $5b$, while for $a\le b$ the individual-success triple is cheapest. Hence the full envelope for this menu is
$$
\min(3a,a+3b,5b),
$$
with switching ratios $a/b=3/2,2$ for positive $b$.

In the separate [clock experiment](thirtynine/clocks.py) replace the first positive factor by its linear interpolation with another positive factor of equalized total. Keep both gains and the other factors fixed. Each response is affine, so after taking absolute values both order statistics are fixed affine functions between successive signed crossings and zeros. The largest stays positive at all breakpoints. A ratio with positive affine denominator is monotone or constant on each of these intervals. This proves the rational extremum on each chosen segment. Gains and the rest of the plane have not been exhausted.

**Seven-input disclosures.** Use the [simultaneous arrival universe](thirtythree/disclosure.py) and the earlier 36 representatives modulo constant, duplicate and complementary columns. A global complement interchanges the fibres and is free here. This convention fixes the literal menu before forming products. Choose exactly seven active variables. Either there is no product, one product, two different products sharing a variable, or two disjoint products. Variables outside products are mandatory linear terms. Variables in the products can occur linearly as well. The resulting count is
$$
 {36\choose7}(1+21\cdot4+105\cdot8+105\cdot16)=21,745,706,400.
$$
The [enumerator](thirtynine/screen.cpp) puts the products and optional linear terms first and takes just enough of the smallest remaining variables to have four distinct variables. Exactly three mandatory linear terms remain. The order and disjointness tests count each polynomial once. A direct count is checked independently of the rejections.

For each of 26 actual 14-cliques each side needs an absent edge in order to admit 13 colours. Thus one edge must have value zero at **all** its occurrences and another value one throughout. Compute 24 parities over odd subsets of each edge's occurrences. Constants give the all-zero or all-one word. The parities are linear in the chosen monomials, so combining two partial answers costs a wordwise XOR. A collision can only admit extra work. The [exact pass](thirtynine/harmonics.py) checks full edge masks, colours each graph with backtracking and retains both colourings. At a mixed decision node $H$ a test costs the sum of its occurrence weights plus the optimal costs of its two nonempty children. A constant fibre is free. The [weighted implementation](thirtynine/_price.py) counts each binary place of the weights separately. An [independent enumeration](thirtynine/seventh.py) fixes the product terms from XXXVIII, adds a new variable and tests every optional linear term again. Its comparison with the full search checks both cost conventions.

All 1,948 seven-input winners have two disjoint products and three linear terms on the remaining variables. Exactly one linear deletion yields a previous winner in each case. The 116 parents have 15 to 18 extensions apiece and 11 columns extend all of them. Even the smallest parent-relative increase in the primary bill is 186. Giving access to bit 10 lowers the bill in 282 individual cases. A minimum for either convention is $x_{11}\oplus x_{13}\oplus x_{38}\oplus x_{17}x_{34}\oplus x_{18}x_{36}$, starting with bit 11.

**Reduced Jones key.** For a parent box delete a linear inequality if its maximum over the box is nonpositive. Otherwise substitute fixed coordinates, divide by the positive common divisor and remove duplicates. The remaining forms and bounds determine the feasible set on every subbox. The recorded test also compares the actual child narrowing at the first widest-coordinate split. At 216 there are 243,883 distinct reduced keys across the six searches. All 22,908 reuses agree. Omitting the forms leaves 70,177 keys with 6,530 disagreements on 196,614 reuses. The [224 search](../artifacts/campaign39/jones.json) keeps the original unmerged algorithm. Its six work counters at index five sum to 757,473,592 visited nodes.

**Clock codes.** In [delay](thirtynine/delay.py) a certified rate gives a bound of the form $X(r/100000)^j$ in the earlier normalization. Here $X$ is the sum of the initial peaks. Only a smaller rate can take over, and the ratio of two such bounds crosses one at most once. Compare integer products on either side of the first winning exponent. The last switch, from 126385 to 126384, occurs at 49,480. This is the lower envelope of the recorded upper bounds.

Within a [bucket](thirtynine/cohorts.py) of size $k$ first pay $\lceil\log_2 k\rceil$ for its offset. The payload then uses either the common decoder or the worst of the individual date decoders. Given these costs $c_i$, a binary prefix label can give total maximum length $L$ exactly when $\sum_i 2^{c_i}\le2^L$ by Kraft's inequality. Minimizing this sum over contiguous partitions gives 1,260,544 in both cases. Both need 21 bits. Under fixed-length bucket labels the smallest optimal counts are 30 and eight respectively.

In the separate [rival experiment](../artifacts/campaign39/rival.json), refine one clock of a previous separation. For cutoff 7, depths 6 and 6, and cuts $(4,5)$ and $(2)$, one negative-sign edge is witnessed by $(8823,105867,9925)$ and one positive-sign edge by $(8793,105525,9893)$. Each component has size two in its own graph. The named endpoints exist but are disconnected in the opposite graph. The two alphabets have sizes $3\cdot729$ and $2\cdot729$, requiring 12 plus 11 bits separately or 22 jointly. These are bounded graph and coding claims. They imply no Collatz convergence result.

**Clade prices.** In [reroot](../artifacts/campaign39/sites.json), counting a child once per helper under exact singleton support gives four rate vectors $(3,18,17,10),(17,18,17,10),(4,18,18,9),(17,17,18,9)$. With rates $(a,b,c,d)$ subtract the first cost. The remaining differences are $14a$, $a+c-d$ and $14a-b+c-d$. Thus designs one, three and four can win. The switch between the last two is $b=13a$ when they beat the first. Under membership in ambiguous supports their fourth coordinates are all 11 and the second coordinate of the fourth becomes 18. The first then weakly dominates. Palette has only the first two options. Counting possible support separately can combine incompatible choices on one child. A simultaneous realization has to be tested separately.

## Cost of a checkpoint and cost of a path

**Nine-word code.** At cap 15 generate every word with the original emission and movement price including the return to zero. A code is a clique at common-prefix distance at least four. Losing any one position leaves distance at least three, enough for a single substitution. For a date and emitted symbol, charge one slot per two distinct incoming prefixes, rounded up. Date decisions use the sender's true emitted symbols. This counts storage assuming the date rule is available. The recipient's cost of learning a corrupted date decision is outside this model.

The [fixed and initial-symbol search](thirtynine/codes.py), [one-date controls](thirtynine/calendar.py) and [full-prefix search](thirtynine/prefix.py) use the same compatible-word recursion. Prune a partial schedule by already occupied slots because merging another group cannot reduce any slot count. Charge shared slots only once even if they serve different checkpoints on different branches. The following totals coincide for alphabet sizes three and four.

| Information for the first date | Information for the second date | Equal length | Variable length |
| --- | --- | ---: | ---: |
| Fixed | Fixed | 141 | 140 |
| Initial symbol | Fixed | 141 | 140 |
| Fixed | Initial symbol | 141 | 140 |
| Initial symbol | Initial symbol | 140 | 140 |
| Fixed | Through first checkpoint | 140 | 140 |
| Initial symbol | Through first checkpoint | 140 | 140 |

For equal lengths one winning initial-symbol rule chooses dates $(1,2),(1,4),(2,4)$ after symbols $0,1,2$ respectively, with positions numbered from zero. The words cost 133 and the slots seven. The variable-length fixed-date winner spends 135 plus five. A difference of one in the equal-length experiment depends on exactly which observation is available.

**Work2 transport.** For the [weighted routes](../artifacts/campaign39/links.json) integrate the [boost-frame primitive](campaign39_geometry.md) at the two endpoints using interval logarithm and arctangent. All 11 distinct unit steps in the selected paths fit the previous Simpson enclosures. The [small-step control](../artifacts/campaign39/killing.json) keeps twenty increments of $2^{-40}$ strictly between the two derivative bounds. Each adjacent change is conjugated by the frame on the common suffix. The [interval replay](../artifacts/campaign39/metric.json) includes reversals, cycles and perturbed starts.

For a suffix going from $x$ to $y$ on the unit hyperboloid the distance is $2\operatorname{asinh}(\sqrt{\|x-y\|_L^2}/2)$, with positive spacelike convention. For length sum the individual boost orbit lengths $R\Delta u$. A change to operands with identical words requires zero transport. For an actual word change the endpoint of the changed block is common to both spellings. Thus one suffix suffices for the correction. The [motion log](../artifacts/campaign39/motion.json) records the distance and curve length separately for each transported suffix on all twelve selected paths.

| Bridge | Suffix letters | Sum of endpoint distances | Sum of curve lengths |
| --- | ---: | ---: | ---: |
| Ordinary | 8 | 1.718540 | 2.473049 |
| Coupled | 3 | 0.641249 | 0.875220 |

Dijkstra minimizes the pair (steps, suffix letters), then separately (suffix letters, steps). Both optima agree after exchanging coordinates. For the third objective include the set of purchased operation orders in the search state. All three representatives agree in the table for each of the two disconnected inputs. This does not yet minimize geodesic cost over all possible routes.

## Where compulsory prefetch matters

Keep game 14, four reads, three permitted resets and paid renewal. The [experiment](thirtynine/marks.py) makes the second high slot optional at one specified read on every branch. A branch ending earlier incurs no further obligation. The search lowers the unresolved-child price bound to one so that an optional read without a warm slot is never pruned at price two. The [witnesses](../artifacts/campaign39/marks.json) give the depth mask, lifetime, depth, reset allowance, fee, rent convention, price and the complete decision tree. At rent −1 retaining both slots is forbidden. At rent zero it is allowed without extra rent. The two conventions give identical prices here.

Each cell gives the minimum worst bill for a tag lasting one further reset followed by the bill for a tag lasting two.

| Optional read | Fee 1 | Fee 2 | Fee 3 | Fee 4 |
| --- | ---: | ---: | ---: | ---: |
| None | 19 / 18 | 20 / 19 | 21 / 20 | 22 / 21 |
| First | 17 / 17 | 18 / 18 | 20 / 20 | 21 / 21 |
| Second | 17 / 17 | 19 / 18 | 20 / 19 | 21 / 20 |
| Third | 16 / 16 | 18 / 17 | 19 / 18 | 20 / 19 |
| Fourth | 15 / 15 | 16 / 16 | 17 / 17 | 18 / 18 |

At fees two through four, among single relaxations that preserve the gain, releasing the third read is cheaper than releasing the second. An individual price is monotone under further relaxation. A difference of two prices need not be monotone. These data do not establish which multiple relaxations preserve the gain.
