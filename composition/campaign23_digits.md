# Campaign XXIII · What survives deletion and transport?

20 December 2026 · [Scope](campaign23_plan.md) · [Frozen choices](twentythree/protocol_digits.md) · [XXII controls](campaign22_digits.md) · [Tests](../test_composition23_digits.py)

**Twelve addressed presence bits suffice to choose a best pair after one deletion at 3,085,553.** If the decision must also optimize the price computed on the rows physically retained, the sharp requirement rises to 31 rows. The difference is observable even after restoring the same literal proof.

| ID | Result | Reproducible evidence |
|---|---|---|
| `rdic` | Sense 12, 28 or 33 bits for one minimizer under up to one, two or three erasures. Physically keep 31 rows for single erasures. | [Decisions](twentythree/rdic.py), [lower search](twentythree/rdic.cpp), [addresses and witnesses](../artifacts/campaign23/rdic.json) |
| `digits` | The first-depth census gives 11,541,658 strict six-class gains. Of these 8,324,667 avoid all three recurring classes. | [Choices and weights](twentythree/digits.py), [elimination](twentythree/digits.cpp), [parity search](twentythree/parity.cpp), [witnesses](../artifacts/campaign23/digits.json) |
| `faces` | A 14-row dual isolates the new factor four. There are 4,956 other component choices restoring the original Smith profile. | [Generation](twentythree/faces.py), [component list](../artifacts/campaign23/faces.json) |
| `harmonics` | Exactly 24 minimum menus of size 14 first require a fourth mode at depth two. Depth three has no such menu on these 16 axes. | [Exhaustion](twentythree/faces.cpp), [masks and spectra](../artifacts/campaign23/faces.json) |
| `union` | With the source editable, error decoding costs 20,346 insertion states or 48,162 with clears, summed over 240 clients. | [Transitions and independent minimization](twentythree/union.py), [sizes](../artifacts/campaign23/union.json) |
| `incidence` | A source edit exposes 49 previously hidden full errors. The binary projection misses all 49. Transported lifted pivots recover all flags. | [Old ranks](../artifacts/campaign22/union.json), [new ranks and signed diagonals](../artifacts/campaign23/union.json) |
| `paths` | At width seven each rotation map loses 195 harmonic dimensions in chord coordinates. Their composite preserves all 314. | [Word checks](twentythree/paths.py), [actual generators and paths](../artifacts/campaign23/paths.json) |
| `exchange` | With the same addressed supports, equal rank-36 corrected shift errors lead to three-shear exchange ranks 36 and 38. | [Ordered products](twentythree/exchange.py), [rank ledger](../artifacts/campaign23/exchange.json) |

## Address retention and proof restoration

Use the [XXII packing price](twentytwo/packing.py) on the same 30 ordered pairs of distinct original charts, with the reveal applied on the right only. The six fixed contexts have weights equal to their original row counts, with six reveals each. A row is addressed by base and zero-based index among its original nonzero observations. The first 47 addresses enter prices. Three more at base 48 enter proof tests only. All other context and reveal data stay fixed. For the [repair policies](campaign23_history.md#first-rival-and-the-next-repair) the same evaluator supplies the 36 by 30 table before weighting and can also substitute separately lifted readings.

Write $m$ for a mask of missing original rows and $W(m)$ for its full set of minimizing pairs. In a **sensing** problem, retain the bits of $m$ on one fixed set $K$. A decoder can return one optimum exactly when every group with the same $m\cap K$ has nonempty intersection of its $W(m)$. An observed deletion or restoration sets the relevant bit, so the certificate also supports arbitrary sequences staying inside the budget. The state counts below count possible readings of those bits. No optimality claim about the number of states of unrestricted machines is needed.

| Maximum missing | Histories | One optimum, bits / readings | Entire tie set | All prices | Present bits certifying original pair |
|---:|---:|---:|---:|---:|---:|
| 1 | 48 | 12 / 13 | 12 / 13 | 42 / 43 | 12 |
| 2 | 1,129 | 28 / 407 | 28 / 407 | 44 / 991 | 18 |
| 3 | 17,344 | 33 / 6,018 | 34 / 6,580 | 47 / 17,344 | 19 |

For each claimed compulsory bit the archive gives two histories differing in that one bit with disjoint winner sets, or unequal outputs in the two stronger tasks. Grouping by all compulsory bits and taking the intersections verifies sufficiency, including ties. This last step is essential for sets of winners. A separate positive certificate for the original pair $(2,4)$ has to hit every missing set for which that pair ceases to minimize. We delete redundant supersets, branch on every bit of a remaining clause and memoize the remaining clauses. At depth three this takes 52 subproblems on 29 minimal clauses.

For one erasure the compulsory indices are $0,2,4,6,8,14,16,17$ at base 2 and $0,2,4,6$ at base 4. Each such loss permits $(4,16)$, with the additional tie $(16,4)$ on losing $(4,6)$. All other losses leave $(2,4)$ uniquely best. The price search uses three bit planes per column to subtract signed rows and divide even residuals. An independent integer implementation checks all 30 prices on 102 histories including the lower witnesses for the decision.

### Physically restricted prices

Here $K$ indexes rows kept in the original charts, and the same decision has to minimize both the full and restricted prices after an erasure. Histories identical on $K$ require a common answer. All twelve compulsory rows remain mandatory. A minimum choice is

| Base | Retained row indices |
|---:|---|
| 2 | 0, 1, 2, 3, 4, 5, 6, 8, 14, 16, 17 |
| 4 | 0, 1, 2, 3, 4, 6, 7, 8 |
| 8 | 0, 1, 2 |
| 10 | 0, 1, 2 |
| 12 | 0, 1 |
| 16 | 0, 1, 3, 4 |

For the lower bound first enumerate supersets on charts 2, 4 and 16. In each of the 48 histories, the cheapest **permitted** pair among these three charts has a price $p_t$ already determined. Any cheaper competitor makes a completion impossible. The tie at $(4,6)$ uses the cheaper of the two allowed orientations. The twelve compulsory addresses leave $2^{20}$ choices in these charts. A cardinality bound skips 21. Pair comparisons leave only 79 of the remaining 1,048,555. For each of these, enumerate rows in the other three charts separately. Test both orientations against all three fixed charts under every erasure, then test the three remaining cross comparisons. A comparison depends on its two row sets alone. The least feasible sizes already seen in the other charts give further cardinality lower bounds. This covers all 30 competitors. The 31-row witness passes all 48 original and restricted comparisons afresh. With mandatory rows retained, indistinguishable histories occur only for the baseline and erasures outside the retained set, and all allow the baseline choice. Thus the exhaustive exclusions also prove the lower bound for deterministic common choices.

### An available proof can hide a changed winner

Start with just one of $(10,3),(12,3),(48,1)$ missing. Delete one of $(2,15),(2,16),(10,4)$. Each of these nine steps destroys the targeted proof through depth three. Restoring the original literal recovers depth two in all nine, while $(2,16)$ still changes the winner. Delete any other available row. Of these 441 continuations, 414 have a depth-two proof and 27 have no proof through depth three. Fresh elimination on all 150 distinct panels agrees with filtering all 45 prior supports.

For instance, after restoring $(10,3)$ with $(2,15)$ still missing, only proof zero is available. Drop $(2,0)$ and exactly the same proof with the same coefficients remains. The unique optimum changes from $(2,4)$ to $(4,16)$. This is a concrete obstruction to folding by available proofs alone.

## The six-base challenge

The [XVII reduction](seventeen/digits.py) gives the same 428 observation classes on both original loop lists. Class equivalence is modulo the old rows and multiplication by odd units modulo eight. Repeating a class cannot strictly improve over every five-subset. The frozen search records the earliest depth for the six-set and the best of all six deletions, using 4 as a sentinel for absence through depth three. Each success was replayed on the full signed columns on both loop lists. A separate slow integer replay of the full successes agreed with the bit-plane implementation.

| Nearest change from an old success | Distinct sets tested | Strict gains | Actual base choices giving those gains |
|---|---:|---:|---:|
| Original | 7 | 7 | 502 |
| One class | 15,976 | 116 | 6,706 |
| Two classes | 7,293,961 | 3,817 | 2,540,208 |
| Uniform outside all three recurring classes | 150,000 | 0 | 0 |

All 3,940 gains reach depth one from best deletion depth two. Deduplication partitions a choice into its intersection with the union of the seven old sextuples and the remaining labels. The 7,459,944 tested sets include 41,734 seen in XXII, and represent 3,494,519,518,401,750,045 actual six-base choices. The two campaigns together leave 8,242,202,956,990 distinct-class sets without a full depth-through-three classification. The archive separates actual multiplicities of repeated classes and the unseen distinct sets using the sixth elementary symmetric sum.

### A complete first-depth census beyond the frozen sample

The negative holdout result motivated a separate exhaustive search at depth one. Let $V_i$ be the binary row space of class $i$ in the 21-column quotient, and $f$ the target. Exclude zero spaces and those already containing $f$. Coalesce equal binary spaces, keeping all labels and their weights. A strict first arrival must use six different spaces, since a repeated space can be removed. There are 114 eligible spaces with 137 distinct nonzero vectors.

Every such arrival has a decomposition $f=x_1+\cdots+x_6$ with $x_i\in V_i$. Each $x_i$ must be nonzero. Any linear dependence would remove a nonempty subcollection while preserving $f$, so the vectors must be independent. Sort the six vectors by their integer masks. Match triples whose XORs differ by $f$, requiring the first triple to precede the second. There are 190,117 matching vector sets, 114,443 independent. For each vector try every space containing it. During this assignment replace still unassigned spaces by the lines generated by their chosen vectors. If any five can already express $f$, all completions fail minimality. At the final step this test is exact. Sorting and deduplicating the 137,992 assignments leaves 77,484 unordered space sextuples.

Expanding their distinct label multiplicities gives **11,541,658 class sets and 37,947,692,567 actual six-base sets**. Of these, 8,324,667 class sets and 24,728,373,408 actual sets avoid classes 100, 164 and 167, represented by 113, 183 and 186. A direct example is $13,15,20,50,114,192$. Every deletion moves first arrival from one to two. The holdout has expected count only $150000\cdot 8324667/\binom{425}6\approx0.158$ at depth one. The complete census fixes the first-depth question while deeper gains outside the sampled sets remain open.

### Edits of the source

Use both old missing-pair lists and their four respective paths. Each extra component deletion changes generator $a$ to a difference of old generators $e_a-e_b$, assigning zero to the old root. Pull the functional back by the same matrix. Direct signed observations on the rebuilt loops check this transport. These 672 histories give 99 distinct loop lists and **100** distinct loop-list and functional pairs. The shared deletion set $\{14,70,78\}$ carries functional 2066 along one route and 3 along the other.

Each of the seven old gains stays strict in exactly 576 histories. All fail on the same twelve further deletions per path, indexed $2,3,4,5,6,7,12,13,20,21,72,73$. There a five-subset already succeeds at depth one. The new functional never vanishes.

## A localized factor four and a fourth signed mode

At centre 4,259,863 and endpoint 4,262,743 the three original pairs have first intermediates 4,259,927, 4,260,183 and 4,261,015. Each partner is the complementary intermediate, summing with the first to the centre plus endpoint. Either intermediate of the middle pair alone restores the original column. Removing the pair leaves 26 loops and rank 22 with sole nonunit factor four. Among 51 original component deletions at multi-component endpoints only this one creates a four, two create a two and 48 have no nonunit factors.

Successive parity ranks are 21, 21, 22. In the [recorded row order](../artifacts/campaign23/faces.json) the 14-row integer combination
$$(-1,11,-3,-2,2,9,1,1,2,-7,-7,-6,-6,1)$$
is divisible by four. Its quotient has parity mask 1756. Mask 34026635 annihilates both earlier flags and pairs oddly with the quotient. Every single row deletion from this support loses the additional independent constraint. This verifies inclusion minimality.

We regenerated every two-position return in bases 2 through the centre. Above the square root of the endpoint both numerals have two digits and the high digit must change. Iterate constant floor-quotient intervals, testing the low digit change too. The original return condition requires a prime endpoint and two composite intermediates. The 19,660 accepted base choices give 18,166 different pairs. The original component itself occurs at bases 8, 512, 640, 1280 and 2560.

| Loops | Rank | Nonunit factors | Distinct choices |
|---:|---:|---|---:|
| 27 | 22 | none | 4,957 |
| 27 | 22 | 2 | 2,018 |
| 27 | 22 | 4 | 3,712 |
| 27 | 23 | 4 | 7,477 |
| 26 | 22 | 4 | 2 already present |

### The minimum menu on the fixed sixteen charts

For an observation selection $m$, let $E(m)$ be the error from substituting a common lift in inclusion-exclusion. For each subset in the inherited slot order test $H_m(s)=E(m\cup s)$ for every history $m$. Equal current values and all labelled signed Walsh coefficients through degree three must imply identical futures. We recomputed all 65,536 underlying row stacks at moduli four and eight. For each submenu, unnormalized Walsh coefficients on $T$ are zero when $T$ meets $m$, and otherwise equal
$$2^{|m|}\sum_{J\subseteq T}(-2)^{|J|}\sum_{s\supseteq m\cup J} E(s).$$
The [integer search](twentythree/faces.cpp) groups candidates by current answer and lower frequencies. Equal fingerprints only trigger exact comparisons. Two histories have identical futures precisely when their sets of still influential insertion labels agree. Indeed every missing label of that set is irrelevant after all insertions, so each history has the same future as the union of both histories. Descending through all immediate children computes the influential labels.

All 168 previous minimum cubic controls pass. At modulus four all menus through size 13 pass the degree-three test. Exactly 24 of 120 fourteen-slot submenus fail. These are precisely three complete sign blocks and any two axes in the remaining block, giving $4\binom42=24$. To see why, preinsert BCD in each of the complete blocks. The [XXII calculation](campaign22_digits.md#how-many-complete-charts-force-degree-three) gives zero separate product and common product $\chi_A\chi_{A'}\chi_{A''}$ on these blocks, where $\chi_i=(-1)^{s_i}$. Preinsert one of the two remaining axes. The last common count is four if the other axis $i$ remains absent and two if inserted. Thus
$$ H_i(s)=-2^{25}\chi_A\chi_{A'}\chi_{A''}(3+\chi_i). $$
Switching the preinserted extra axis changes precisely two fourth modes. In the first 14 slots, masks 7918 and 12014 read $-2^{27}$ and differ only at frequencies 4369 and 8465 by $2^{39}$ with opposite signs. Adding mask 4096 separates their values. At modulus eight every one of the 65,536 submenus passes. This minimum and the absence result concern this fixed sixteen-chart family.

## Moving source and observation axes together

The 240 clients keep their nine pairs of final observation slots and three depths, including repeated physical bases. Delete the first lexicographic component at a multi-component endpoint of each centre. Let $s=0,1$ select original or edited source. The operations set or restore $s$ independently of inserting or clearing any of eight observation slots. Clients are minimized separately with all 27 readings available. Shared computations cover 640 different physical ordered menus and 56,310 distinct nonempty stacks within centres.

### Exact state counts

For any scalar reading write its response as $f_s(m)=\sum_{T\cap m=\varnothing}c_s(T)$ by Möbius inversion on the complementary mask. Collect all supports $T$ nonzero at either source for any requested reading. The insertion state keeps the union $L$ of those disjoint from $m$. Their exact list is recoverable as all such supports contained in $L$. Also retain $s$ if a still unhit term differs between sources, including the constant term. To prove minimality, any difference of unhit supports can be read by first setting a source at which a differing coefficient is nonzero and then using the distinguishing insertion given by invertibility of the complementary transform. A differing source bit retained by the rule is similarly detectable without changing source. Clearing allows arbitrary restoration of all other coordinates and therefore requires every globally essential slot. It requires the source bit whenever some output differs between sources.

For witness recovery return every nonzero signed inclusion-exclusion term contained in $m$, with its support mask and value. A support of a labelled term exposes each of its slots by inserting every other member of the support. With duplicates collapsed, the relevant test for two aliases is whether either has been inserted. After collapse the two positive single-alias copies and the negative double copy combine to one coefficient, up to their common sign. Clearing one alias can still distinguish the copies. All 512 raw states and all outgoing edges were checked for each proposed machine. Independent partition refinement from equal current readings separates every pair of proposed states.

| Required outputs | Insert, with source undo | Insert and clear, with source undo |
|---|---:|---:|
| Error alone | 20,346 | 48,162 |
| True cardinality alone | 53,760 | 122,880 |
| Both | 53,760 | 122,880 |
| Every labelled witness | 48,162 | 48,162 |
| Witnesses after alias collapse | 48,162 | 48,162 |

These are sums over clients. Every client needs 224 / 512 states for true cardinality, including those also reporting error. For 148 clients, labelled witnesses cost more insertion states than error alone. With the whole nine-choice menu a nonduplicated reading already exposes the address distinction wherever needed. In isolation, collapsing the aliases halves insertion states in 9 of 20 repeated-axis cases. For instance case 4 falls from 128 to 64 and stays at 128 with clears. Across the 120 duplicate readings including both sources and all depths there are 12,653 raw witness occurrences and 8,235 after collapse over all 256 masks. The signed diagonal changes in 29 readings.

On each of the 61,440 shuffled requests use original, edited and restored readings, with the XXII scalar selector cycling through the 27 entries. Each decoder thus supplies 184,320 query responses and processes 122,880 source commands. Insertion with resets requires 230,336 slot operations and 55,339 resets. With clearing there are 247,568 slot operations. The [clock ledger](../artifacts/campaign23/union-seconds.json) separates rank acquisition, tables, state keys, transitions, minimization checks and replay. The `transport` timing is part of `check_projection`. Replay uses compiled responses. The row counts below measure input lengths.

### What the rank predictor misses

For $w$ old loop coordinates, let $a_d(T)$ be the rank of the sum of the separate annihilator flags and $b_d(T)$ that of the joint flag. Write
$$ h_d(T)=(-1)^{|T|}\big(2^{w-a_d(T)}-2^{w-b_d(T)}\big),\qquad E_d(m)=\sum_{T\subseteq m}h_d(T). $$
The sign is substituted union minus true union. Exact membership patterns by upper inversion check the true union. Three-coordinate controls enumerate all lifts directly. The archive stores six rank bytes per mask in the order $a_1,a_2,a_3,b_1,b_2,b_3$, plus the signed diagonal $\sum_T h_d(T)t^{|T|}$ and the first erroneous mask of the initial predictor.

A component removal maps an old row to differences along the new section. The binary map has one-dimensional kernel generated by $q$, a single deleted nonroot coordinate or all old coordinates of a rerooted fibre. For a fixed old flag $V$ the projected rank is $\dim V-\mathbf 1_{q\in V}$. This is a lower bound for the new annihilator rank. An old constraint can become even on restriction and its quotient may introduce a new parity constraint. Predicted powers use the new width $w-1$.

| Depth | Old hidden full requests | Become visible | Binary predictor misses among those | Wrong error values over all $640\cdot256$ masks |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 |
| 2 | 130 | 17 | 17 | 8,959 |
| 3 | 154 | 32 | 32 | 10,258 |

Hidden means some nonzero restricted error with full value zero. At centre 294,001 and extra charts 29 and 57, both deeper full readings change from zero to 46,036,680,704. The projected ranks predict zero. At 1,282,529 with 56 and 43 the depth-two reveal is negative, $-30,932,992$. No edited nonzero table has an identically zero diagonal on this panel. At the separate positive control 4,259,863 with 3 and 5, the depth-three full value predicted as 8,573 is 8,578.

An **exact** repair retains every lifted pivot $v$ discovered after $j$ divisions as the row $2^j v$ modulo eight. Subtracting a pivot row preserves the module and an even residual is carried to the next level with its factor restored. Induction therefore recovers the original entire row module modulo eight. Apply the source map to these weighted rows and eliminate again. This commutes with taking row span, so it recovers the edited joint flags. Using singleton stacks and summing their annihilators gives the separate flags too. All 56,310 transported stacks matched fresh flags by direct span comparison. Their input lengths total 1,003,407 weighted pivots against 1,466,112 rows for a cold rebuild of each old stack. Prefix sharing in the fresh implementation makes a performance conclusion from these lengths alone unsafe.

## Actual words, transported metrics and the exchange

### The two paths around a geometric square

The 429 planar eight-leaf trees carry 1,287 rotation edges. Verify the archived 859 chords by reconstructing the breadth-first tree at vertex 0. Mirror each ordered node by interchanging its children and reflect every label $i\mapsto 7-i$. This gives the reflected tree rooted at 428. The two root paths agree in opposite orientations on the connector $(0,132,188,222,253,296,428)$.

Write $R$ for reflection read in old chord coordinates, $S$ for the identity on the graph read in the new section, $T$ for reflection read in new chord coordinates and $Z$ for $S^{-1}$. On each based generator expand its tree path out, traverse its chord and return along the tree. Perform the graph operation and read the appropriate target chords, reducing words. All generators satisfy $R^2=T^2=ZS=SZ=1$ and $SR=TS=M$ as **words**. $M$ sends every generator to one signed letter. Checking all 990 squares, 495 pentagons and 14 marked attachments includes their based stems. Reflection preserves each width. We independently expand each generator action to a flow on the original 1,287 edges. There the isometry is the actual edge permutation with orientations for a reflection, and the identity for a section change.

For a presentation let $A$ be the rational span of signed boundaries in its chord coordinates. Harmonic means belonging to $A^\perp$ for the chosen metric. For a linear map $L$ to a presentation with boundary span $B$, the dimension lost on harmonic input in the identity chord metrics is
$$\dim(A+L^\top B)-\dim A.$$
Accumulating the pulled-back spaces of **prefixes** asks that the same input stay harmonic at every intermediate step. We checked forward boundary containment as well. In the metric induced from the original edges the maps carry harmonic inputs to harmonic inputs since they carry boundary spans onto boundary spans isometrically. Thus the following losses are specific to declaring each contracted chord basis orthonormal.

| Filled cells | Width 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|
| Squares | 0 | 0 | 6 | 44 | 193 | 65 |
| Pentagons | 0 | 2 | 10 | 38 | 134 | 217 |
| Both | 0 | 2 | 14 | 62 | 195 | 0 |

All four directed edges give the same individual loss. No additional loss appears after the first step in either order around the square. Indeed $S=MR$ and $M$ is an orthogonal boundary transport, so $R$ and $S$ impose the same harmonic-input condition. The second prefix itself is $M$ and has no loss. The two remaining prefixes impose the same first condition and then the identity. At width seven with both kinds filled, the common harmonic input has dimension $314-195=119$.

### Digit attachments

For each endpoint move the least root to the last component representative, or the other partner at a singleton. Also interchange the two intermediates of every actual pair. In target generators based at the new root the image of the old letter at $a$ is the letter at its image followed by the inverse of the letter at the image of the old root. The root letter is empty. Each square word is preserved or inverted in the target section. All signed chart readings agree by dual transport, and projection to one intermediate per pair gives the original and rebased Nielsen words. We checked the ordered gluing words $d_j w_j^{-1}$ for all fourteen marks at each centre.

| Centre | Roots moved | Squares | Harmonic dimensions before gluing | Lost under swaps | Additional loss after root change |
|---:|---:|---:|---:|---:|---:|
| 294,001 | 671 | 718 | 47 | 44 | 3 |
| 4,194,319 | 711 | 746 | 35 | 31 | 4 |
| 4,325,389 | 712 | 750 | 38 | 32 | 6 |

Changing roots first consumes the whole harmonic dimension in this metric. At width seven, when the digit swap and rotation mirror act together, two of fourteen transported gluing boundaries at each centre lie outside the original glued boundary span. Carrying the attachments with the map gives a valid target span. The corresponding losses are 232 of 347, 220 of 335 and 223 of 338. At width eight no moved boundary escapes the original span. These are rational linear statements. Word checks concern specified substitutions and do not infer equality of arbitrary words from their flows.

### The same maps in a cyclic exchange

Reduce the actual chord maps over $\mathbb F_7$. Compare chronological orders $(R,S)$ and $(S,T)$, denoting their stages by $C_1,C_2$. Both correct products are $M$. At each stage add the wrong contribution $C_1P$ or $C_2Q$, where $P$ is the coordinate projection on $\{1,442,445\}$ and $Q$ uses either those labels, their supports after $R$ or $S$, or the union of the latter. The **raw** rank stacks $P,Q$ by their numerical indices. The transported rank stacks $P,QC_1$.

Use the same 859 slots and two ternary message indices throughout, giving ambient dimension 7,731. Each correct stage shifts the second message by $2x$ with the shear sign, and each wrong term has one extra cyclic step. After removing the ideal shift and correct product, the error on a cyclic character $t\in\{1,2,4\}$ is
$$D(t)=t(P+V)+t^2 VP,\qquad V=C_1^{-1}QC_1.$$
The unshifted error rank is $9\,\mathrm{rank}\,D(1)$. The shifted error rank is $3\sum_t\mathrm{rank}\,D(t)$. Right normalization by the inverse of the actual unshifted product replaces $D(t)$ by $D(t)-D(1)$ for the rank calculation. Each inverse uses $(I+P)^{-1}=I+3P$ or the same identity for $Q$. The code checks both inverse products and the direct cyclic shifts against the character calculation. It then applies all three corrected shears on the same auxiliary memory and compares to the swap, including the final sign. The tiny controls independently reuse XXII's dense nine-dimensional matrices.

| Second support | Order | Rank sum | Raw | Transported | Plain / shifted / corrected | Three-shear error |
|---|---|---:|---:|---:|---|---:|
| Same | $R,S$ | 6 | 3 | 6 | 54 / 54 / 36 | 36 |
| Same | $S,T$ | 6 | 3 | 6 | 54 / 54 / 36 | 38 |
| Image by $R$ | $R,S$ | 12 | 12 | 9 | 81 / 81 / 45 | 54 |
| Image by $R$ | $S,T$ | 12 | 12 | 12 | 108 / 108 / 72 | 72 |
| Image by $S$ | $R,S$ | 12 | 11 | 12 | 108 / 108 / 72 | 72 |
| Image by $S$ | $S,T$ | 12 | 11 | 9 | 81 / 81 / 45 | 54 |
| Union | either | 21 | 20 | 18 | 162 / 162 / 99 | 108 |

The raw stack can underestimate or overestimate the transported rank. The same-support case exceeds the proposed raw bound $9\cdot3$. Even the transported rank and all three individual character ranks miss the 36 versus 38 distinction. For a positive control transport the intermediate projection by the signed permutation $M$. The image-by-$R$ choice on the first path and the image-by-$S$ choice on the second give identical normalized operators entry by entry. Workspace here counts dimensions, with nonzero entry counts separately archived. It does not measure allocator peak memory.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **RDIC, packing and dispatch.** The 33 versus 34 sensing split occurs only when a tie-compatible choice is allowed. On the [packing repair audit](campaign23_history.md#first-rival-and-the-next-repair), the first-rival gap selects an optimal repair on all 16,215 triples with joint lifts, yet misses the projected triple $(4,6),(4,8),(16,3)$ by 63. Use the positive hitting clauses to prioritize repairs, then send the actual contextual winner intersections back into the sensing search. For two physical erasures start with the 28 mandatory addresses and compare a common output against full tie preservation. Require an explicit erasure, restore and distinct second deletion that falsifies every smaller choice.
2. **Digits, faces and incidence.** The same rebuilt loop list can carry two targets, and all 49 hidden reveals are lost by transporting only the binary flags. Apply the weighted-pivot transport to the old six-base supports and both target markings. In reverse, take the twelve shared loss addresses and search for the smallest set of carried higher pivots explaining them. Check the first-depth census after each removal and seek a strict depth-two gain invisible to the binary matching. The 4,956 alternative saturated components supply a controlled test of equal Smith data versus different decisions.
3. **Harmonics and editable unions.** Degree four first appears on the 14-slot menus, disappears at depth three on the fixed family, and axis aliasing halves some isolated witness state counts. Use the 24 minimum menus as editable-axis cases with one source loss. Conversely take the 49 newly exposed full errors to select candidate mixed Walsh frequencies. Test whether a jointly sufficient frequency set before deletion stays sufficient after undo. A pair with equal selected coefficients and unequal common continuation rejects it.
4. **Paths, exchange and transported errors.** The geometric square closes on ordered words and its composite is orthogonal, but holding numerical intermediate labels fixed changes the exchange error. Choose intermediate supports from the two gluing words that escape at width seven. In reverse use the rank-36 versus rank-38 pair to test whether equality of the actual transported error operators suffices for every permitted shear word, and whether character ranks can be supplemented by a smaller intersection invariant. Demand one literal commuting control and one smallest differing word.

## Reproduction

Run at repository root with previous archives present. The `faces` and `paths` panels supply inputs for `union` and `exchange` respectively. Python and a C++17 compiler suffice. The JSON reports store exact masks, addresses, representatives and finite search counts. Separate host timings include compilation.

```sh
for panel in faces digits rdic union paths exchange
do
  python -B -m composition.campaign23 "$panel" --seconds "/tmp/$panel-seconds.json" > "/tmp/$panel.json"
  cmp "/tmp/$panel.json" "artifacts/campaign23/$panel.json"
done
python -B -m unittest -v test_composition23_digits
```
