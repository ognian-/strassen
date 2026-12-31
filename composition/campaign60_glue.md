# What glues on overlapping boundaries?

[Question and forecasts](sixty/glue.md) · [LIX four comparisons](campaign59_galleries.md) · [Local signs](campaign60_calibrations_local.md) · [Circuits and chart tables](../artifacts/campaign60/glue.json) · [Code](sixty/glue.py)

**On translation pairs, every independent unfilled cycle costs one extra binary reading of a population.** Losing one interior point of the old building can create eight such demands. Two adjacent interior losses create fourteen. Two separated ones create sixteen. A single shared extra reading can insure a minimum list in all three cases. Its path may have to visit both boundaries.

## Why specifying the object matters

Keep the moving two-element sets of [Theory 157](file:///home/ogi-agent/poly_complex/poly_complex/theory157-relative-categorical-theorem.md) as in the [relative interchange pilot](campaign59_galleries.md#interchanging-two-measurements). Translation reverses each pair, reflection is trivial. On $m$ such sites an orbit is a bit string up to simultaneous complementation. On a nonempty chart $S$ read the restricted orbit. On linear combinations add the coefficients of equal readings. We use three contracts.

1. For a **single basis orbit**, two charts $A,B$ covering the sites glue uniquely whenever their restrictions to the nonempty intersection agree. The relative translation must match any one shared bit and hence all shared bits. Disjoint nonempty charts instead need one bit. This is the original failure of reconstructing a tensor from separate translation coinvariants. A factor with trivial translation needs no such bit.
2. For **unknown joint coefficients** and $s=|A\cap B|\ge1$, pin one shared bit to zero. At each of the $2^{s-1}$ remaining overlap values there is a $2^{|A|-s}\times 2^{|B|-s}$ table. The two charts give row and column sums. The missing scalar count over any field is precisely
   \[
     2^{s-1}(2^{|A|-s}-1)(2^{|B|-s}-1).
   \]
   Send the indicated corner of every table. The last row and column follow using only subtraction. The elementary signed rectangles prove necessity. With $A=12,B=23$ the basis price is zero and the linear price is one. Even the two nonnegative two-person populations on opposite diagonals of the table agree.
3. For **choosing a lift** of a product of separate orbit masses, require invariance under independent permutations of the pairs commuting with translation. Each bit flip is such a permutation, and together they act transitively on the $2^{m-1}$ possible joint orbits. A section sending the unit product to an invariant vector has to give each orbit weight $2^{1-m}$. This gives the sharp denominator and rules out any such section in characteristic two already on two moving sites. Without invariance one can choose an arbitrary representative. Over the rationals average the two relative translations at every join. Every final orbit occurs exactly once among the $2^{m-1}$ independent choices, by restriction to the two subtrees and the uniquely determined alignment. Thus every binary tree gives the same section and every permutation square commutes. For graded sites include the historical [Koszul interchange](file:///home/ogi-agent/poly_complex/poly_complex/theory156-iterated-cone-swap.md). The sign for a permutation is the sum modulo two of the products of degrees on its inversions, so the two three-strand words agree. Forgetting the sign on two odd factors fails integrally. Reducing modulo two removes that defect but leaves the section obstruction. This is a right inverse under a stated symmetry, with no recovery of unknown correlations.

## The full Smith profile of fixed size charts

Mount every $h$-site reading for $1\le h\le m$. The matrix has one column per full orbit and one row per outcome on each chart. Write $n=m-1$. There are exactly
\[
  \sum_{j=0}^{h-1}\binom nj\ \text{unit factors},\qquad
  \mathbf1_{2\mid h}\binom nh\ \text{factors of two}.
\]
All remaining input directions are in the rational kernel. Here and below a reading of all coefficients permits integer linear combinations, with the original coefficient precision retained.

Pin the last bit to zero. Boolean squarefree monomials in the other $n$ bits give a unimodular basis for functions on the remaining cube, by inclusion–exclusion. Charts containing the pin generate exactly the monomials of degree below $h$. Each outcome on a chart without the pin is the sum of the two opposite vertex indicators. The coefficient on the unique top monomial is zero for odd $h$ and $\pm 2$ for even $h$. The lower terms are already present and different charts have different top terms. This proves the formula. When the lost charts together miss a site, pin there. Every lost even-sized chart then removes one factor two, while lost odd-sized charts cost nothing. For instance on four moving sites any two surviving three-site charts give rank six by the overlap formula. Three surviving charts give seven. The forecast about two erasures depending on overlap needs a family whose union can cover the sites. For six sites removing two disjoint triples still leaves every edge and every triangular boundary in the span, by replacing a lost triangle with the other three faces of a tetrahedron. Removing two intersecting triples works too. The next section gives the exact test.

At $h=m-1$, even $m$ loses a rational direction. Odd $m$ loses a single bit of precision. The matrix here sums adjacent entries along edges of the cube of dimension $m-1$ with antipodal pairs additionally joined. A spanning tree solves every unknown from one. The antipodal edges close an odd cycle exactly for odd $m$, giving twice that unknown. This returns the loss predicted by [parity contrasts](campaign60_rings.md) to a different geometry, where parity itself may be identified with its negative.


## Where the missing factor of two lives

Keep a finite graph with $V$ vertices, $E$ edges and $c$ components, and a specified set of triangular faces. On a population read the total mass, every edge disagreement $r_{ij}=x_i\oplus x_j$ and every outcome on each selected triangle. Let $B$ be the binary span of the triangle boundaries. Then the nonzero Smith factors are
\[
  1^{[1+V-c+\dim B]},\qquad
  2^{[E-V+c-\dim B]} .
\]
Thus the number of twos is the first Betti number over $\mathbb F_2$ with these fillings. The claim concerns exactly the functions in the rational span of these readings. Other population coordinates can remain unavailable at any precision.

To prove this, take the total and the edge disagreements first. They are rationally independent, by their distinct Walsh characters. For any integral function $a+\sum b_{ij}r_{ij}$ in their rational span, evaluation at zero gives $a$ integral. The second difference on a pair of vertices gives $-2b_{ij}$, and the first difference at a vertex gives the sum of incident coefficients. Thus the odd numerators of $2b$ must form a binary cycle. Conversely every closed walk $C$ gives an integral function
\[
                   u_C=\tfrac12\sum_{e\in C} r_e .
\]
This counts half the number of changes on **each** ordered walk before summing over individuals. The changes occur in pairs. The quotient of the saturated lattice by the original rows is exactly the binary cycle space. On three sites the all-equal indicator is $1-u_C$ for the triangular boundary. The other indicators are $u_C-r_e$ with the appropriate opposite edge. This kills exactly $B$ in the quotient and proves the formula. Equivalently, if every comparison is performed after adding the population and reducing modulo two, the missing half-readings cannot be obtained. One higher bit on the edge totals suffices. For arbitrary populations reduced modulo two there really are $2^{\beta_1}$ possible distinct answers to a basis of missing readings at fixed old observations, by the rank change. Hence at least $\beta_1$ new bits are necessary even allowing nonlinear messages.

This also gives the first comparison between fillings. On four vertices, the signs on four triangular boundaries arise as products of signs on their edges precisely when the product of the four face signs is positive. Each edge occurs twice. Conversely choose the three incident edges at one vertex freely, solve the remaining three edges and use the condition on the fourth face. One bad sign passes every test on at most three faces. On a full simplex, coning to a fixed vertex proves these tetrahedral tests sufficient on all sizes. On the coefficient side
\[
       u_{123}+u_{134}-u_{124}-u_{234}=r_{13}-r_{24}.
\]
Thus even coherent reconstructions mod the edge readings need a correction at full precision. The replay enumerates all 64 edge signings. The four-site comparison uses a genuine fourth moving factor. The historical two-dimensional affine balls have triangles and no tetrahedra. No assertion about a global categorical equivalence is involved.

A deletion example with overlap now follows. In the complete five-site atlas delete three triangles around a single edge. If the original edge readings are retained, one extra bit is needed. The remaining triangles span all cycles avoiding that edge, by coning from an outside vertex. Delete $123,124,135$ instead. Replace $123$ using the tetrahedron on $1,2,3,4$ after first replacing $124$ through vertex 5. Replace $135$ through 4. All cycles are still recovered. If lost edge readings have to be discarded as well, the first case instead loses a rational direction. The two-erasure forecast failed on the complete five-site atlas. In fact a nontrivial binary edge labeling modulo vertex gauges has at least $m-2$ odd triangles in the complete atlas. Start with one such triangle. Every additional vertex forces another by the tetrahedron test. The star of one edge attains this bound.

## A square cannot replace its two triangles

Use the [actual radius-one and radius-two charts](campaign59_galleries.md#what-a-radial-measurement-had-suppressed) over the binary residue field. Each vertex receives one moving pair, with no change to physical lattice adjacency. At the two radii the numbers $(V,E,F)$ are $(15,35,21)$ and $(113,343,231)$. Both graphs are connected and the binary triangle boundaries are independent, hence form a basis for the cycle space. The 42 and 525 comparisons across shared edges each give the sum of the two triangular boundaries. Their spans have ranks 20 and 230 respectively. This follows by connectivity of the graph of faces sharing edges, also tested by elimination. All squares together miss **one** bit. Any one triangle repairs the whole chart.

There is a physical ambiguity on just **two individuals**. Color by determinant valuation modulo three. Write $U,V'$ for the indicators of two different colors. Compare the populations $(0,U+V')$ and $(U,V')$. All edge readings agree modulo two. Every triangle has the three different colors, hence across the two populations one sees the four different three-site orbits. The triangular half-readings therefore differ by one modulo two. The square half-readings all agree, since adjacent triangles differ in both comparisons and the common edge is already read. With one individual the edge disagreements alone fix the orbit by propagation, proving minimality. At the level of signs on edges, taking every edge negative gives no square signal either, yet changes every triangle. These are separate realizations of the same missing class.


## Remove the sites themselves

Keep the **induced** graph and every remaining triangle. Count new binary positions needed for the missing half-readings on this graph. We charge a circuit by the number of literal traversals, with no free jumps. First minimize positions and then the sum of lengths. Insurance means any one position may be lost at an announced address after the purchases. The insured list includes its spare.

| Deleted sites at radius two | Cases | Ordinary positions, length | Insured positions, length |
|---|---:|---:|---:|
| One outer | 98 | 0, 0 | 0, 0 |
| One interior | 15 | 8, 48 | 9, 54 |
| Two outer | 4,753 | 0, 0 | 0, 0 |
| Interior and outer, incident | 140 | 6, 36 | 7, 42 |
| Interior and outer, separated | 1,330 | 8, 48 | 9, 54 |
| Two interior, incident | 35 | 14, 88 | 15, 96 |
| Two interior, separated | 70 | 16, 96 | 17, 106 |

Radius one has just one interior site and 14 incident outer sites. The same applicable prices hold. A zero price concerns recovery of every half-reading still defined. It cannot replace the deleted sites.

**Count before routing.** Every tested deletion through size two leaves a connected graph and preserves independence of the surviving boundaries. At a single vertex $v$ the increase in $\beta_1$ is $b_v=1-\deg v+\#\{\text{triangles at }v\}$. This is eight inside and zero outside. For a pair the answer is
\[
 b_v+b_w+\mathbf1_{vw\text{ edge}}\,(1-\#\{\text{triangles on }vw\}).
\]
This follows by inclusion–exclusion on the three cell counts. It explains the two-bit saving at adjacent interior sites. If the dimension is positive, insurance needs at least one further bit by erasing any position. A list of that size suffices precisely if the classes have full rank and XOR to zero. This last assertion is for binary linear readings, since the unique relation must involve every member.

**Testing any proposed list.** A closed walk in the original ball has a unique binary filling by triangles. Solve once for an edge labeling by vectors so the sum on each triangle is its own unit coordinate. Such a solution exists by the rank test. Sum these vectors around a walk and retain only coordinates of triangles meeting the holes. This is exactly its class modulo all remaining faces, since the other coordinates can be filled. In particular at two separated interior holes the two blocks give independent coordinates. All repairs use actual surviving edges.


**Shortest ordinary lists.** Take a breadth-first tree at every possible starting vertex in turn. For each edge close its ends to the root, cancel the common prefix and retain the length of the resulting circuit. Every circuit of length $\ell$ is a sum of such records of lengths at most $\ell$. Root at a vertex of the circuit and sum over its edges. For the edge in positions $i,i+1$ the two tree distances are at most $i,\ell-i-1$. Closed walks with repeats split into circuits. Thus elimination by increasing length on this finite list gives the exact cumulative rank at every length. On each one-interior loss the eight increments all cost six. A further outer deletion cannot create any nonzero class of length below six. Every surviving walk already has zero filling coordinates on triangles through the outer site by the single outer deletion test. For separated pairs the two separate link lists remain available. On each adjacent interior pair twelve increments cost six, the last two cost eight. The calculation uses every root at all fifteen single interior sites and all 35 incident interior pairs.

**One spare.** At an interior site the link has 28 hexagons. Any one can be realized as the binary sum of eight independent others. This is verified with explicit bases for every hexagon. If a link vertex is also removed, 16 hexagons remain and a circuit of seven gives the six dimensions in the mixed incident case. For adjacent interior holes the common neighbors give three terminals in each punctured link. Join each terminal pair by a four-step path on each side and concatenate these to form three octagons. Choose six independent hexagons on each side whose sum is the sum of that side's three paths. The combined fifteen probes survive any single erasure. At least three of an insured list must cost eight or more, since after one goes missing the shorter span still has codimension two.

For separated interior holes, first include the eight independent others on each side. The two designated hexagons can be spliced into a single decagon of the required joint class. In 42 cases they can share an edge. Cancel it. In 28 cases their links meet only in a vertex. The prediction of length twelve **failed**. Choose the two hexagons through the common point with the exposed ends on opposite sides linked in pairs. Replace four spokes by the two cross-edges. This alters the sum only by the two surviving triangles. At sites 1 and 9 in the archived order a working decagon visits $8,43,15,53,10,5,47,86,48,3$ and returns to 8. The verifier checks every selected walk, the joint rank and the one relation directly. Any insured list of seventeen must include a mixed vector. Otherwise each side needs its own spare.

**Excluding a shorter joint walk.** Use the two blocks of filling coordinates. A mixed walk crosses an edge with a first-block charge. Rotate or reverse its description to begin at the lower end of one such edge. At each such start generate all pairs of endpoint and accumulated vector attainable in at most four steps. Join two records at equal endpoints or across one more edge. This exhausts every closed walk through length nine, even with repeated edges. None of the 70 pairs admits a mixed vector this way. Thus $16\cdot6+10=106$ is sharp. Two separate insured lists would cost 108 and one more position. No random search is used for any lower bound.


## Replay and next test

Run `python -B -m composition.sixty.glue --out /tmp/glue.json`. Compare with the [archive](../artifacts/campaign60/glue.json). The pair rows give the two single ranks, adjacency, shared face count, remaining components, joint rank, multiplicity and one example. The replay uses seeded candidate bases for some upper bounds and verifies them exactly. It tests uniform charts through six sites at two and three, which supplements the integer proof. The first attempted splice joined endpoints in the wrong order. The physical-edge check rejected it and the final installation uses the corrected orientation.

At three punctures the first return test is whether the shortest insured list can be assembled from two-hole splices. Measure it also with a shared edge tariff, where paying once for a path can change the best family. In the reverse direction, when a coherent comparison fails after loss of one coefficient bit, test for uncovered binary cycles before purchasing a more precise calibration. These are translation modules on the actual finite charts. The path prices and the section calculation leave open naturality beyond the stated module family, higher coherent gluing for other maps, and the geometric comparison hypotheses in the [original local study](context/liu-local.md#d-compare-path-coherence-periods-and-exchange-signs).
