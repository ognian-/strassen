# Campaign XXVIII · Adaptive knots and optimal planar panels

[Register](campaign28.md) · [Earlier crossing bounds](campaign27_recovery.md) · [Integral conventions](campaign26_recovery.md) · [Search model](campaign26_search.md)

## Two corruptions with maximum length six

Use the [248 shortest actions](twentyeight/panel.cpp) of cost at most six. For each triple apply the signed minor and odd primitive trace criterion from XXVI. Grow seven-sets whose triples all pass. The counts at totals 36, 38, 40, 42 are 472, 5,076, 19,024 and 28,240. These count certified sets. A failed triple test alone does not prove a collision.

One [witness](../artifacts/campaign28/knots.json) is `aaab abAA Abbb AAbbAb ABaaaa ABaBBa ABBaaB`. All 35 triples recover the pure integral matrix, so two distinct inputs differ on at least five readings. Decode every plausible triple and retain just matrices within distance two. This [replay](twentyeight/knots.py) includes 322 matrices and all 21 pairs of positions, changing the first value by two and the second by four. The proof covers arbitrary substitutions. XXVII excluded totals below 36 by actual collisions, and even five reliable readings require some suffix of length six. Thus **36 and six are simultaneously sharp**. Throughout, the central ambiguity of the underlying braid and the separate [descent tests](campaign26_knots.md) remain in force.

## One adaptive suffix

Fix the first four suffixes before seeing any answers. Choose the fifth after seeing the four absolute values. All five are charged, including a reading that will be ignored. In this model **16 crossings are necessary and sufficient for one arbitrary error**. The fixed cost was 22. This proof leaves more general five-stage adaptive optimization open.

Use `aB abAA Abbb bbAb` for 14 crossings. Each triple is certified. Omit each potential fault in turn and invert the other three, ignoring invalid triples. A singleton list is sufficient even with a faulty fifth reading. Otherwise all candidates have already spent the error, at distinct positions. If one candidate were clean it would agree on a triple with every other. The [adaptive rule](twentyeight/reliable.py) takes the first length-two action giving pairwise distinct absolute values on the entire list. For example $11,1,11,1$ leaves four candidates, separated by `AB`. The [archive](../artifacts/campaign28/adaptive.json) includes 10,304 trials. The following finite linear and congruence argument proves existence for every list.

For a suffix $S$, write $y(M,S)=2-\operatorname{tr}(MS)$ and let $q(S)$ be the row $(S_{00},S_{10},S_{01},S_{11})$ acting on row-major entries. All readings before taking absolute values are odd. Two pure inputs differ by $2V$ with even trace of $V$, by expanding their determinants modulo four. Modulo two the two possible suffix actions differ by the identity. Thus the difference of the signed readings modulo four is independent of the suffix. Choose one sign $s_i=\pm1$ per candidate so all $s_i y(M_i,S)$ agree modulo four, with $s_{i_0}=1$ for the first candidate. Two such normalized readings have equal absolute values exactly when they agree.

For each of the initial four coordinates at least one candidate is correct. Its normalized answer defines $Y_j$ independently of that choice. With $a=(-1,1,1,-1)$ the four trace rows satisfy the relation $a$ and $\sum a_j=0$. Hence candidate $i$, indexed by its fault, has normalized response vector $Y-(L/a_i)e_i$, where $L=a\cdot Y$ is a nonzero multiple of four. Use the first three rows and $E=q(\text{ab})$ as basis, of determinant $-32$. Let $t_i$ be the difference of the normalized answer on $E$ from that of the first candidate. These are multiples of four with $t_{i_0}=0$.

Express a possible fifth row as $\sum b_h q_h$ in this basis. Set $c_i=b_i/a_i$ for $i<3$, $c_3=0$. A failure to distinguish $i,j$ is exactly the affine equation
$$
 (c_j-c_i)L+2(1-\textstyle\sum b_h)(s_i-s_j)+b_3(t_i-t_j)=0.
$$
For each of the 36 choices of fault subsets and relative signs, intersect the eight unions of these equations by [rational elimination](twentyeight/adaptive.py), deduplicating row spaces and dropping forced $L=0$. There remain 240 points, four affine lines away from zero and two homogeneous lines. Invert the basis to compute the matrix differences $\Delta_i=s_i M_i-M_{i_0}$. On coordinate $h<3$ use
$$
 2(s_i-1)+L(\mathbf 1_{h=i}-\mathbf 1_{h=i_0})/a_h
$$
and on $E$ use $2(s_i-1)-t_i$.

On each homogeneous line a pair either coincides or differs by a nonzero multiple of a primitive matrix of odd trace. The first is impossible by the first-four responses. In the second case the multiplier is even. Subtract the determinant-one equations and divide by that multiplier. Reduction modulo two now requires even trace. For the other lines let $D$ clear the denominators of the slopes of both the parameters and the matrix differences. Test the free parameter in steps of four modulo $32D$. This preserves integrality, residues and every necessary determinant condition modulo 32. For points use the same test without a parameter. Reject nonintegral or odd differences and parameters outside $4\mathbb Z$. Enumerate odd $a$, even $b,c$ and $d=(1+bc)/a\bmod32$ for the base matrix. No case permits determinant one for every translate. This rules out failure of all eight choices.

**Lower bound and suspects.** If two inputs agree on three early coordinates, supply the first input's complete prefix and the second input's true fifth response to the selected query. Either history fits one error. Thus the first four must correct a known erasure, costing at least 14 by XXVI. The final knot costs at least two.

When the suspect set is known in advance and includes the fifth position, the prices for two through five suspects are **14, 14, 16, 16**. For the first two use the old fixed panels and the mandatory triple after deletion of an early suspect and the last position. For four suspects every pair of early suspects must work with the trusted action. At prefix cost at most twelve this forces lengths $6,2,2,2$ since every required triple costs at least ten, and all actions must be distinct. The [10,976 cores](../artifacts/campaign28/reliable.json) are excluded by 4,057 actual collision pairs from XXVII. These bounds also price the worst placement if locations are disclosed before design. If an arbitrary suspect set of size at least two is announced only after choosing the prefix, every early position can pair with the last, giving 16. The lower argument requires the last position to be a possible fault.

## All optimal middle covers at nine pairs

[Graph and verifier](twentyeight/odd.py) · [Positive rational certificate](twentyeight/cover9.json) · [Counts and matching](../artifacts/campaign28/odd.json)

Use the XXVII diameter graph on noncrossing matchings. A pair is adjacent when overlay yields one loop. A selected vertex pays one. The verifier computes every loop count by [alternating mates](twentyeight/loops.cpp). For every distinct ordered pair $i,j$ it checks existence of $y$ with $\ell(i,y)=1,\ell(j,y)=10-\ell(i,j)$. Covering $i,y$ thus gives a probe attaining the full loop distance for $i,j$. Every diameter itself requires one endpoint. This proves equivalence to the unit cover problem at this size.

The graph has 4,862 vertices and 466,729 edges. Ranks $9-\ell(0,i)$ on each edge sum to eight. Outside rank four a perfect matching of 1,549 edges and the lower ranks give matching bounds. The middle has 1,764 vertices and 220,086 edges. A fixed adjacent chord gives an independent family of 490. The following argument proves optimality **and classifies all equality cases**.

Mark the boundary chords at each vertex. In a clique no chord can repeat. Enumerate cliques covering all 18 marks by branching on an uncovered mark with fewest available candidates. Compress by the multiset of vertex orbits under the 36 rotations and reflections. There are 65 vertex orbits. One representative per orbit multiset suffices. Of the 1,030 recorded cliques there are 89, 626, 282, 31 and 2 of sizes three through seven.

Assign each representative weight $1/100000$, plus the recorded positive corrections on 65 of them. These were found by solving for orbit incidence totals and rationally lifting a numerical basic solution. The verifier checks the sums exactly. Distribute each weight equally among all 36 images with repetitions. Each orbit receives its cardinality in incidence weight, so every vertex receives one. Total weight is 490. An independent family meets each clique in at most one vertex, so equality requires exactly one in **every** image, all of positive weight.

Over $\mathbb F_2$ those incidence equations have nullity 17. The 18 chord families have independent indicators and each solves the affine system. Their odd sums exhaust the $2^{17}$ solutions. Exactly 18 solutions have weight 490, and the next possible weight is 732. Hence every minimum middle cover omits exactly the matchings containing one chosen boundary chord. Its size is **1,274**. The total optimum is **2,823**, extending 3, 25 and 252. This argument uses a finite certificate at nine. The all-odd theorem and weighted travel at nine remain open.

A separate signed transfer applies the Pascal cut test to the breadth-first spanning tree of the middle component. Give the first half of a depth-first traversal sign $+1$ and the remaining half $-1$. The sum vanishes. Every proper rooted subtree has nonzero signed sum, checked on all 1,763 cuts. For oriented edge differences, a zero-sum row's coefficients in the tree basis are exactly those subtree sums up to sign. Adding this row therefore repairs any single deleted difference over the rationals. Coefficients need not be units over the integers.

## Two live queue rules

[Replay](twentyeight/probes.py) · [Panels](../artifacts/campaign28/probes.json) · [Order obstruction](../artifacts/campaign28/reliable.json)

Use both increasing and decreasing vertex order after the priority and distance keys. In the [earlier threshold proof](campaign27_recovery.md) replace the last tie condition by $d(s,v)\le D$, since either vertex order may place $v$ first. On all 36,802 tasks **84** unit probes preserve the nonstale expansion sets, distances and every optimal predecessor. Preserving all heuristic values takes **85**. The travel optima are both 534. Timings separate selection from the two replays. The travel panel preserves the full sequence.

The 84-panel changes exactly one ordered trace under decreasing ties. On rotation-only 114 to 68 the initial successors 69 and 128 have heuristic values one and two. The expansion order $114,69,128,86,68$ exchanges 69 and 128 when probe 68 is removed. Every expansion-set panel must keep a witness giving 69 its value one. Only probe 68 supplies two at 128. Therefore every panel preserving both orders must include 68. This singleton is the only minimal all-key demand missing from the expansion-set requirements. **85** is also sharp for both ordered traces.

## Joint sections for matrix search

[Section enumeration](twentyeight/search.cpp) · [Checker](twentyeight/search.py) · [Exact ties](../artifacts/campaign28/search.json)

For each of 649 graphs on 24 vertices fix a subset of the first two legs. A forbidden path of length up to three then excludes the entire section, a single vertex of the third leg or a pair there. Store these constraints in one word. Take unions over submasks to propagate every obligation, then enumerate the final eight bits. Skip only sections whose cardinality plus eight is strictly below the incumbent. Record intersection and union of all maximizing sets, as well as their number. The full results match the archived optima independently.

The disjoint path packing proves seven units on 72 graphs and eight on 577. Simultaneous constraints require 12 through 16. Using only three-vertex paths already gives all these prices. Four-vertex paths change **19** optimum counts. This distinction also motivates keeping the [restoration triples](campaign28_history.md) and complete successor obligations in [insertion controllers](campaign28_digits.md). No projection screen alone excludes the entire tensor window.
