# Campaign XXIV · The price of a decision after an edit

20 December 2026 · [Scope](campaign24_plan.md) · [Frozen choices](twentyfour/protocol_digits.md) · [XXIII controls](campaign23_digits.md) · [Independent tests](../test_composition24_digits.py)

**Forty of the 47 physical rows are necessary and sufficient under any two erasures.** A second result goes in the opposite direction. At another centre all 4,957 component choices have one best chart pair in common, yet any decoder of the marked lift needs at least 166 answers. Keeping the decision, reconstructing a proof, and replaying the chosen operation are different requirements.

| ID | Result | Reproducible evidence |
|---|---|---|
| `rdic` | Among 245 minimum physical sets, 113 keep every tie. Two histories with the same two prices have disjoint best repairs. | [Pricing](twentyfour/rdic.py), [exhaustion](twentyfour/rdic.cpp), [certificates](../artifacts/campaign24/rdic.json) |
| `faces` | All 4,956 alternatives lose the original marked correction. The unique chart optimum survives. | [Lift](twentyfour/faces.py), [costs](twentyfour/faces.cpp), [addresses and outcomes](../artifacts/campaign24/faces.json) |
| `digits` | A strict six-class gain exists at depth one on 640 of 672 paths, and at depth two on 592. | [Parity census](twentyfour/digits.py), [deeper search](twentyfour/digits.cpp), [replays](../artifacts/campaign24/digits.json) |
| `incidence` | Exact detection on 284 hidden observations takes 50 additional weighted pivots in the physical term model. Keeping every signed term on the 49 reveals takes 1,130. | [Support solver](twentyfour/incidence.py), [witnesses](../artifacts/campaign24/incidence.json) |
| `harmonics` | The first differing frequency stays quartic in 1,426 of 1,704 depth-two source edits. A duplicate observation erases every marked difference. | [Losses](twentyfour/harmonics.py), [ranks](twentyfour/harmonics.cpp), [spectra and sign factors](../artifacts/campaign24/harmonics.json) |
| `union` | With clears, selecting one minimizing action costs 827,392 states across 24 menus, against 6,356,992 for the tie sets. The four-arm ideal needs 226 price states. | [Editable panels](twentyfour/union.py), [machines](twentyfour/union.cpp), [certificates](../artifacts/campaign24/union.json) |
| `paths` | Moving just two exceptional slots preserves the transported harmonic space even with twelve word mismatches. Equal cell counts give differing rooted walk charges. | [Word and metric tests](twentyfour/paths.py), [six assignments](../artifacts/campaign24/paths.json) |
| `exchange` | At slot 13 equal character ranks conceal errors of ranks 18 and 15 after two shears. For signed line projections a simultaneous conjugacy settles every length. | [Cyclic and direct products](twentyfour/exchange.py), [first separations](../artifacts/campaign24/exchange.json) |

## Forty physical rows

Use the [XXIII price](campaign23_digits.md#address-retention-and-proof-restoration) without changing the branch weights. For each of 36 context and reveal branches, form three successive flags at each side of an ordered pair among the six original charts. The left flag includes the context, the right includes context and reveal. With depths numbered from one, the branch price is
$$
2\sum_{d,e=1}^3 \dim(A_d+B_e)
-\sum_{d=1}^3 (2d-1)(\dim A_d+\dim B_d).
$$
Multiply by the context's original row count before summing. The removable addresses are the 47 nonzero original power rows, ordered by base and zero-based row index.

Write $D$ for a set of at most two missing addresses and $K$ for a fixed set physically retained. Let $W(D)$ denote the full set of minimizing pairs, and $V(K\setminus D)$ the minimizers computed from the surviving retained rows. A common policy must choose from
$$
V(K\setminus D)\cap\bigcap_{D'\cap K=D\cap K} W(D').
$$
For exact ties require $V(K\setminus D)=W(D)$ throughout. The [XXIII edge list](../artifacts/campaign23/rdic.json) exhibits 28 bits forced by disjoint full decisions on histories differing in that bit alone. Repricing all 1,129 histories shows their full winner sets are constant on the 407 readings of these bits. Thus for every remaining candidate, a single intersection with $W(D)$ suffices for each history. Even with all ties required, these 28 bits solve the sensing problem.

The search tests all $2^{19}$ supersets, stopping a candidate at the first disjoint intersection. It checks 21,817,425 history and candidate combinations. The archive gives counts and first numeric masks in three categories at each size, including a binomial check against the entire layer. No set through size 39 works. At size 40 there are 50,143 failures, 132 successes with some changed ties, and 113 exact successes. Counts alone would give a misleading monotonicity heuristic. Even at size 46 five sets fail.

| Rows | Omitted addresses in a minimum example | Changed tie sets | Disjoint optima | Empty decision classes / readings |
|---:|---|---:|---:|---:|
| 31 | [Earlier single-loss solution](campaign23_digits.md#physically-restricted-prices) | 115 | 86 | 76 / 497 |
| 40 | $(2,15),(8,3),(8,4),(10,3),(10,4),(10,5),(12,3)$ | 9 | 0 | 0 / 821 |
| 40 | $(8,3),(8,4),(10,3),(10,4),(10,5),(12,2),(12,3)$ | 0 | 0 | 0 / 821 |

A separate elimination on the signed integer observations verifies the minimum and complete tie set of every one of the 2,099 different surviving lists in these three panels. A deletion or restoration simply updates the corresponding retained bit, so the policy survives any legal chronology within this budget.

### Preserving a common physical span as well

A post-panel comparison with [packing](campaign24_history.md#four-chart-losses-and-two-restorations) adds the condition that the retained surviving integer rows span the full surviving original row space over both $\mathbb F_2$ and $\mathbb F_3$, at each erasure set. The unedited ranks are 23 and 24. Each of the 40-row examples above has ranks 20 and 20 before erasures. The sharp combined price is **44**, with a unique choice omitting $(8,3),(8,4),(10,5)$. It preserves all ties as well.

For a lower certificate, if deleting $i$ drops the full binary rank after some set $D$ of at most two other losses, every feasible support must contain $i$. Testing all full ranks through three losses gives 33 forced addresses. Their union with the 28 decision witnesses has size 41. This leaves only $(2,11),(2,12),(2,13),(8,3),(8,4),(10,5)$ optional. Check the 42 subsets retaining zero through three more rows. None retaining fewer than three passes the decision test. Of the twenty retaining three, only the stated choice passes that test, then spans both fields on all 1,129 histories. The archive's `spanning.cases` records each omitted mask, its decision category (0 fails, 1 common, 2 exact), the first tested rank obstruction field and its witnessing loss mask, if used. Testing the ternary span only after decision and binary success suffices for the conjunction.

### Equal prices before a repair

The decision now asks which missing row to restore to minimize the regret of $(2,4)$ against the best pair *after* restoration. The two missing sets $\{(2,0),(2,1)\}$ and $\{(2,1),(2,2)\}$ both read 17,347 for $(2,4)$ and 18,043 for $(4,16)$. The unique best restoration in each is the even index, giving regret zero. Restoring their common address $(2,1)$ costs 1,788 regret in both. The two-price groups number 136, containing 29,389 unordered pairs of histories with disjoint best actions. Grouping by the single price difference gives 93 groups and 53,118 such pairs. These counts include histories with disjoint available actions. The exhibited histories do share an action. This is a failure of a reading taken **before** the repair. Repricing both candidates after each repair has more information.

## One chart choice and 166 distinct corrections

Use the centre 4,259,863, endpoint 4,262,743 and root 4,259,927 of the [factor-four calculation](campaign23_digits.md#a-localized-factor-four-and-a-fourth-signed-mode). Deleting the middle component gives a common 26-loop matrix $A$. Each replacement appends a single signed column $c$ using the marked loop through its intermediate and back through the fixed root. Swapping the two intermediate steps permutes the two signed floor contributions, leaving the full column equal. The calculation checks both partners at every power on the six original and twelve additional charts before grouping. Either deletion route forgets the appended coordinate and restores $A$.

Fix the earlier parity separator $h=34026635$. Use the least numeric minimum-weight solution $p=401489$ of $Ap=Ah/2\bmod 2$. With masks interpreted as binary vectors, $t=h+2p$ solves the modulus-four equations. Extend $t$ by zero. A modulus-eight correction $t+4x$ requires
$$
(A,c)x=At/4\pmod 2.
$$
The old 14-row dual $v$ gives $vA=0\bmod4$, and $(vA/4)h$ is odd. Hence $vAt/4$ is odd. The signed residual $vc$ is odd on all 4,957 saturated replacements, forcing $x_{27}=1$ with coordinates here numbered from one. Consequently a shared correction forces identical $c\bmod2$. The 166 distinct signed original-chart columns give exactly 166 different parity columns. Every type is solvable. Thus **166 outputs are necessary and sufficient** even for an arbitrary feasible correction with this fixed first lift. This argument also applies if minimum weight is requested. There are 273 optimal masks across the disjoint types, with weights five through eleven. There are multiple minima on 1,810 components. Only the original intermediate 4,260,183 admits the original optimal correction 67510293.

We also solve every single deletion of one of the 44 original nonzero addresses. The other power slots stay in place, including slots zero before extension. Among 218,108 trials, 34,196 reduce the minimum weight and another 10,999 change the set of minimizing masks at fixed weight. The alternate parity extension with final entry one becomes legal only on the original component after dropping $(10,0)$. Restoring each row reinstates the original equation and the stored full solution set.

Adding the twelve context and reveal charts refines the signed columns to 3,174 types. Weights here are the original context row counts on the common 26-loop panel. There are 1,883 different price vectors, with minimum prices from 13,800 to 16,099. Every vector has the same unique optimum $(4,16)$. A common Smith profile explains neither the signed correction nor the equality of this decision.

## New strict six-class gains

The [XVII unit quotient](seventeen/digits.py) identifies the two original 44-loop problems on 21 free coordinates modulo eight. Keep all 428 class labels and their original base multiplicities. On a further deletion the new rows are differences against the replacement root, or unchanged surviving coordinates. The projection is surjective, with kernel spanned by one primitive binary vector $q$ when a loop is lost. For a nonroot deletion this is the omitted coordinate vector. Replacing a root uses the all-ones vector on its old fibre. Use zero for an unchanged list. To test arrival at depth $d$, adjoin $q$ before projecting and ask if $2^{d-1}h$ belongs to the row module modulo $2^d$. This works because every lift of a projected solution differs by a multiple of $q$. The code transports the marking as well. In particular deleting $\{14,70,78\}$ in the two ways gives the same rebuilt loops with markings 2066 and 3. Both land in the unchanged quotient panel.

At depth one reduce each binary class modulo $q$ and group equal projected spaces. A minimal six-class representation uses six independent nonzero vectors summing to the target. A dependence would drop its participating classes and preserve that sum. The [triple matching search](twentythree/parity.cpp) enumerates all independent tuples, assigns the containing spaces and discards choices for which any five full spaces already suffice. Equal spaces cannot occur twice in a minimum. This justifies multiplying by the separate class counts or base multiplicities after grouping.

There are 38 binary cases. The original panel has 11,541,658 strict class sets. The largest, at reduced mask 3072, has 39,836,013 class sets representing 493,614,446,936 base sets. Only 8,021,687 class sets survive from the original in that panel. The sum over all 672 edited histories is 7,516,920,064 strict class sets counted with repetition, of which 6,592,436,464 survive from the original.

| Further removals destroying all seven XXII gains | Reduced binary mask | New census of strict sets | A strict depth-two set exists |
|---|---:|---:|---|
| 2, 3, 4, 5 | 1,083,877 | 0 | No |
| 6, 7, 12, 13 | 1 | 3,464,777 | Yes |
| 20, 21 | 1,066,412 | 5,017,931 | Yes |
| 72, 73 | 1,048,576 | 2,871,560 | Yes |

At depth two retain the second bit plane when adjoining $q$. Search ordered six-class choices, skipping classes that already succeed alone, redundant additions and prefixes already successful. Require failure of the full sextuple at depth one, success at depth two, and failure of every five-subset at two. In the 40 distinct cases the solver found 38 examples. The remaining two have the target in the starting depth-two flag, making a strict depth-two gain impossible. No search hit the five-million cap. There were 7,484,185 final candidates across these first-success searches, at most 1,522,892 in any case. This settles **existence** on the histories. It leaves the complete depth-two enumeration open.

For example, after deletion 20, bases $25,68,70,133,208,223$ arrive at depth two while all six five-subsets fail through three. Replaying all reported examples on actual integer loop observations, with all five-subsets, gives 96 of the 100 marked histories with a first-depth gain and 90 with a second-depth gain. Weighting by path visits gives 640 and 592 of 672 respectively.


## Which lifted pivots carry the answer?

A stack is the joint matrix of a fixed set of physical bases at one original marked source. Group repeated observations of that same stack. The free prediction at each depth is the direct binary image of its old flag. To improve it, pay one per retained weighted pivot $2^j v_i$ from that stack, in the old elimination order. Only combinations of the retained lifts can certify additional directions. This is a fixed representation. It gives no lower bound for arbitrary recodings of a matrix.

### Necessity and attainment

For each depth $d=2,3$ solve
$$
\sum_i a_i 2^{j_i}v_i=\lambda q\bmod 2^{d-1},\qquad 0<\lambda<2^{d-1}.
$$
At each successive bit, the normalized binary pivots with $j_i$ at most that bit are independent. Thus the residues $a_i\bmod 2^{d-1-j_i}$ for $j_i<d-1$ are uniquely determined if a solution exists. Subtract, divide the even residual by two and repeat. Divide the final residual by $2^{d-1}$ in total, project along $q$ and read its parity modulo the free flag. A change of coefficient by its modulus adds only a free direction. The case $\lambda=0$ likewise contributes nothing new. This covers all combinations that vanish on projection modulo $2^{d-1}$ because the projection kernel is cyclic. The possible extra directions are a homomorphic image of the subgroup of feasible $\lambda$ in a binary vector space, so their dimension is at most one.

On every changed flag all successful multiples require the same nonzero coefficient support. When both depths change, the supports agree. This gives a compulsory set of pivots. Eliminating just their projected weighted rows and adjoining the free prediction attains the true flag. The panel checks these assertions per stack against fresh elimination. Small signed tests independently enumerate all cheaper subsets.

The 640 eight-axis menus give 56,310 nonempty physical stacks with 1,003,407 old pivots. Only 1,867 stacks need supplements, totalling **2,583** pivots. All 491,520 signed coefficients, their cardinality diagonals and full sums agree with fresh elimination, including the original sums on undo.

### Detection versus signed reconstruction

For slot mask $m$, let $r_s$ be the rank of the sum of singleton flags, $r_j$ the jointly lifted rank and $w$ the loop width. Write
$$
h(m)=(-1)^{|m|}\bigl(2^{w-r_s(m)}-2^{w-r_j(m)}\bigr),
\qquad E(m)=\sum_{t\subseteq m}h(t).
$$
An originally hidden reading has some nonzero $h(t)$ but zero full sum. Of these 284 observations, 49 acquire nonzero full sums on deletion, 17 at depth two and 32 at depth three. All projected full sums remain zero.

For every constituent $h$ of the 49 reveals, enumerate choices of singleton supplements. Conditioned on those, each joint stack independently takes either its free flag or the compulsory supplement. Test equality at every requested depth. The cheapest feasible choices cost 1,130. This coincides here with keeping every requested flag.

We also tested a weaker detector. A **probe** corrects one physical signed term on all formerly hidden readings where its value changes, paying for the corresponding joint and singleton flag supplements. Duplicate labelled terms for that physical set are summed with their signs. A chosen list of probes outputs the sum of their corrections to the projected full sum. The only required answer is whether this is nonzero. Minimize across a single fixed list per centre. The probe definition and the cancellation check below refine the weaker test in the protocol.

| Centre | Reveals | Every signed term | Cover ignoring false positives | Exact detection | Wrong signs with this detector |
|---:|---:|---:|---:|---:|---:|
| 294,001 | 4 | 38 | 1 | 1 | 4 |
| 1,282,529 | 28 | 67 | 18 | 20 | 12 |
| 3,085,553 | 15 | 1,024 | 1 | 28 | 6 |
| 3,326,489 | 2 | 1 | 1 | 1 | 0 |

**Why the detection bound is sharp.** Form the matrix of probe corrections with one row per query. Call a column unsafe if it touches a true zero. On the restriction to unsafe columns, every reveal row is a rational combination of the true zero rows. The two nonempty restrictions have 2 and 216 columns, with zero-row ranks 1 and 15 respectively. The archive gives the actual row combinations. Thus any unsafe probes cancelling on every true zero also cancel on all 49 reveals. Discarding them cannot harm a feasible answer.

Condition on the shared singleton supports as before. The remaining probes have additive costs and must cover every reveal. For a required row, branch on every safe column covering it, remove all covered rows, and memoize. This relaxation allows cancellation among the covered entries. Its minimum witnesses actually sum to nonzero on every reveal, proving **50** necessary and sufficient. The same test with the zero-row condition removed yields covers of cost 18 and 1 at the two difficult centres that trigger 1 and 20 false positives. Even the optimal detector above gives wrong signs on 22 reveals. Recovering a sign is a stronger request.

### The same test on the digit gains

There are 5,802 stack visits on the seven earlier sextuples and new examples, including all five-subsets. Reuse an original stack across contractions of the same original pair of deletions. This gives 300 distinct stacks and 9,218 old pivots. The sharp supplement is 117 for all flags. Projected parity already predicts every one of the twelve shared first-depth losses.

There are ten missed strict gains at depth two, from deletions $20,22,26,30,53$ on each original list. The necessary support sizes are $3,4,6,7,14$ on one, $3,4,7,8,15$ on the other. The exact minimum is **71** for the arrivals or for these strict decisions. In each miss a projected failure becomes a strict gain. Correcting a five-subset can only lower its arrival, so the full sextuple must be corrected. Its unique extra direction forces the recorded support. The union of these supports recovers every arrival. At deletion 20, pivots 12, 29 and 30 change the full reading from failure through three to success at two. At deletion 26 one marking needs the additional pivot 7 despite the same chosen bases and the same final arrival.

## A fourth frequency through source and alias edits

On the sixteen charts at 1,282,529 take three complete four-axis blocks and two axes in the remaining block, ordered as in the [protocol](twentyfour/protocol_digits.md). Recompute all $2^{16}$ rank quadruples (separate and joint, at two depths) on the original 37 loops and each of 71 component losses. There are 12 different width and rank tables. The archive stores zlib-compressed bytes in mask order. Returning to source zero restores the original table. A separate alias operation makes slot 13 use slot 12's physical observation, retaining two logical insertion labels.

For $m=7918,12014$ compute the unnormalized Walsh coefficients of $s\mapsto E(m\cup s)$. Only four free labels remain per history. Summing those 16 values and multiplying by $2^{|m|}$ suffices. Every frequency meeting $m$ vanishes by pairing. The two histories together use just five future coordinates, so 32 direct inversion checks per comparison cover all 16,384 futures. All nonzero labelled coefficients are archived.

| First differing degree | Equal throughout | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| Depth two, original | 0 | 0 | 0 | 0 | 0 | 24 |
| Depth two, edited | 8 | 0 | 78 | 96 | 96 | 1,426 |
| Depth three, original | 0 | 0 | 24 | 0 | 0 | 0 |
| Depth three, edited | 8 | 54 | 1,636 | 6 | 0 | 0 |

Aliasing makes the two histories physically identical after every continuation, including on all edited sources. The full [XXIII absence at depth three](campaign23_digits.md#the-minimum-menu-on-the-fixed-sixteen-charts) covers all submenus of the original sixteen axes. On edited sources the table concerns only the two specified histories of the 24 minimum menus.

### Reading the two signs as an edge cost

Use $x,y$ for the characters at masks 4369 and 8465. The [four-site coefficient problem](campaign24_eto.md#a-physical-test-of-the-two-quartic-modes) has scalar 9 and reciprocal entries $9/((2+sx)(2+ty))$ on the four sign corners $(s,t)$. With every sign pair available this gives factors $1,8,8,64$. Tying the two future bits gives equal signs, factors $1,8$ and edge dimension two. Preinserting just bit 12 before those tied futures restores all four pairs, 2,048 occurrences each. Preinserting both reduces the dimension to two again. The tests compute determinantal divisors independently.

There are two measurements. The raw one keeps the two labels even if their coefficients coincide across the histories. The second keeps only labels where the two coefficients differ, fixing an absent sign to $+1$. The rank is the number of distinct surviving sign pairs, since any subset of the four original reciprocal columns is independent. For the edited unaliased depth-two histories the second measure gives ranks 1, 2 and 4 on 80, 12 and 1,612 comparisons. At depth three the counts are 134, 48 and 1,522. Aliasing kills both active differences. Identifying future actions, preinserting a bit, and identifying observations are distinct operations.

## Editable unions and common actions

Work on a logical 14-bit mask, a source and an alias bit, with both depths queried. Source and alias can each be set independently, including restoration. The insertion alphabet sets any individual bit. The clear extension can also reset it. Undo here means explicitly restoring a prior bit or source value. These operations need no implicit history stack. In the reciprocal reading the alias bit also ties the two tail commands before OR with the current prefix.

| Required reading, summed over 24 machines | Insert | Insert and clear |
|---|---:|---:|
| True union cardinality | 305,220 | 3,342,336 |
| Signed error $E$ | 7,005,744 | 7,176,192 |
| Both optimal actions whenever tied | 4,438,554 | 6,356,992 |
| Fixed rule preferring slot 12 on ties | 3,214,636 | 6,356,992 |
| Raw reciprocal rank | 960 | 1,536 |
| Rank after retaining active labels | 4,602 | 4,992 |
| Every labelled nonzero $h(t)$ with $t\subseteq m$ | 7,176,192 | 7,176,192 |
| Same after alias collapse | 7,176,192 | 7,176,192 |

For a deterministic reading $f$, call a bit live at $m$ if inserting it changes $f$ after some continuation, at some source, alias and depth. Its set at $m$ is the union of the child sets and bits changing the immediate output. Equal live sets give identical externally set futures. Indeed the additional bits in the union of the two histories are dead at each respective history, even after any further insertions. Distinct live sets are distinguishable since identical future functions have identical influential bits.

For a fixed live set compare sources across both aliases on the full upper interval of masks. Separately compare the two aliases across all sources. Multiply the numbers of equivalence classes. Independent setters force both comparisons, and transitivity proves sufficiency without a setter. With clears every globally live bit is essential, since all other bits can be overwritten arbitrarily. The comparison of statuses then uses the entire cube. The six ordinary readings require 16,515,072 immediate-child comparisons.

For labelled supports, each participating bit can be exposed by inserting the other members of one of its nonzero terms. Source and alias can be distinguished at full masks in the settable frames. In this experiment the ordinary frame already exposes all fourteen bits, even for the collapsed task. Alias collapse combines two single copies and a double copy with opposite sign. Its effect on the number of emitted terms across all source occurrences, prefixes and depths is substantial, from 11,192,412,280 to 9,969,899,480, despite identical state counts.

### Allow either optimum

The action is to insert slot 12 or 13, minimizing the absolute error after insertion. Repeated insertions are legal. In the aliased frame both actions always tie. Mark a difference mask $D$ if some two histories with XOR $D$ have disjoint optimal actions at one source and depth. XOR convolution of the two forced-action indicator tables computes these differences. A fixed address set $K$ works exactly when it intersects every marked $D$. Necessity follows from indistinguishable histories. Sufficiency uses the two-action alphabet, for which pairwise intersection of nonempty subsets implies joint intersection. A subset sum over complements checks every $K$. Two menus need 12 visible bits, ten need 13 and twelve need 14. Full tie recovery needs 14 throughout.

The following proves the sharp state counts **with clears**, allowing arbitrary deterministic policies.

1. For each eligible $K$, intersect actions in each visible mask class per source and depth. Connect two sources if they disagree by disjoint sets on some such request. Color that graph. A state consists of the retained bits and a source color. Every color admits a common answer by the two-action property. This gives $2^{|K|}$ times the chromatic number. The archive gives the minimizing $K$ and color classes.
2. Every singleton marked difference forces separation even when arbitrary other bits differ, since the others can be overwritten. For the remaining bits, enumerate a clique of pairwise incompatible masks. A pair conflicts if retaining a submask of its differences and overwriting the rest identically can expose disjoint answers. Combine this clique with all assignments of the forced bits. Distinct resulting masks are incompatible regardless of source, since the source can be set.
3. At each such mask the states covering different sources must color the graph for **all** addresses visible. A future overwriting the mask to any requested value can expose every edge without changing the source. Thus multiply the mask bound by that graph's chromatic number. Direct clique checks attain every one of these source color counts.

The bounds meet on all 24 menus, ranging from 8,192 to 65,536 states and totalling **827,392**. For insertion alone the table proves minimality of deterministic readings including the fixed tie rule. Minimizing over all insertion-only tie policies remains open.

Every menu has equal raw rank with opposite unique optimal actions. On the first original menu at depth two, prefixes 8190 and 8199 both have rank four. Their pairs of errors are $(-134217728,-67108864)$ and $(-4294967296,-8589934592)$. The first prefers 13, the second 12. This also separates decisions at equal active-label rank because both original labels are active.

### The four-arm wire cut

Use the [actual fourteen-copy cut](campaign23_math.md#four-free-positions-at-fourteen-copies) with allowance 14. States are the 167 nonempty ideals and the alias bit. Inserting a face adds its entire lower closure. Clearing a nonempty face removes all its supersets. The alias identifies the fourth arm with the third and charges each physical cell once. The empty face remains. Recomputing each unaliased ideal recovers its demand, capacity and rounded price. The sole price-three ideal is $0,1,2,4,8$, with demand 951,184,223,797,248,000 and capacity 475,592,101,110,821,985. Its excess at price two is 21,575,604,030.

Partition by current reading and refine by every labelled successor until stable. By induction the rounds distinguish exactly the histories separable within that many steps. Price alone gives successive counts $2,7,17,27,32,33$ under insertion and $2,13,60,147,211,226$ with clears. The exact excess, the demand and capacity pair, or the physical signed support each require all 334 states in either mode.


## Closing the square on actual attachments

### Word equality, boundaries and the metric

Use the [XXIII signed chord and digit maps](campaign23_digits.md#the-two-paths-around-a-geometric-square) $R,S,T$ for mirror, section change and mirror in the new section. The two paths close with $M=SR=TS$. Verify the substitutions and inverses on ordered words. In the two prefix orders $(R,M,S)$ and $(S,M,R)$, compare four fixed targets reflecting neither, either or both of the exceptional attachments in the chosen section. Compare also the full transported target and a policy changing just those two attachments when the frame is reflected. Finish by returning to the original presentation, which adds no new condition.

Let $A$ be the original signed boundary span over the rationals. A prefix with coordinate map $P$ and target columns $B$ loses $\dim(A+P^t G B)-\dim A$ harmonic dimensions in target metric $G$ for identity source metric. Cumulative loss adds all prefix pullbacks before taking rank. With $G=P^{-t}P^{-1}$ the pullback is $P^{-1}B$. The experiment checks this identity on the actual columns. The fixed relations are preserved under reflection. At width seven exactly slots 13 and 14 escape when the attachments are held fixed. The archive stores their original and reflected gluing words. Both outside directions are independent, and reflecting one marked slot repairs its own direction. In a reflected frame the two-slot policy still has twelve mismatched words, but every pulled-back boundary lies inside $A$.

| Centre | Width-seven harmonic dimension | Identity chord loss with either coherent or two-slot transport | Loss on four fixed targets, neither / 13 / 14 / both | Width-eight harmonic dimension |
|---:|---:|---:|---|---:|
| 294,001 | 347 | 232 | 236 / 235 / 235 / 234 | 33 |
| 4,194,319 | 335 | 220 | 224 / 223 / 223 / 222 | 21 |
| 4,325,389 | 338 | 223 | 227 / 226 / 226 / 225 | 24 |

These cumulative counts agree for both prefix orders. With the transported metric every fixed target loses two cumulatively at width seven. Moving the two slots when required makes that zero, matching full transport. At width eight no substituted attachment escapes. The transported loss is zero, while the identity chord loss is the whole remaining harmonic dimension. Containment here is a rational statement about signed words. It cannot certify literal equality.

### Six placements and the cost of distinguishing them

Use clockwise legs $N0,N1,E0,E1,S1,S0,W1,W0$ and cells NW, NE, SE, SW numbered 0 through 3. Mark two cells. A mixed clade meets both boundary colors. Charge each mixed clade in the symmetric difference across a rotation, including connectors in both directions. The geometric mirror $i\mapsto 7-i$ on leaves preserves each charge when the tree and cells are mirrored together. Rotating labels by two leaves and carrying all clades along also preserves the counts. Moving cells by a quarter turn on a fixed rooted tree changes the mixed count on 368 of 429 shapes for every adjacent pair. The two diagonal choices are complements.

| Modified cells | Rooted section chord charge | Total on fourteen actual marked walks |
|---|---:|---:|
| 01 or 23 | 833 | 108 |
| 02 or 13 | 1,339 | 146 |
| 03 or 12 | 893 | 96 |

**Cross-check with the [literal boundary tensors](../artifacts/campaign24/grid.json).** All six tensors have the same four cut ranks and histogram. Every pair differs at 64 of 256 exposed words. Each single boundary address has at most two values on this family. Thus two address probes can distinguish at most four placements. Addresses 3, 5 and 9 suffice, numbering words with $N0$ most significant. Grouping identical observation columns and multiplying their multiplicities gives 114,688 successful unordered triples.

Even all rooted walk charges cannot distinguish complementary placements, because mixedness is invariant under color exchange. A single walk charge and a single boundary value can do it. Walks 2, 4, 5, 8 and 13 (one-based) each separate the three complement pairs. Exactly 64 boundary addresses separate every complement pair at once, including address 5. All 320 such pairs of probes work. This extra comparison is a [test across the two archives](../test_composition24_digits.py) made after obtaining both panels.

## Two shears already separate equal character ranks

Keep two ternary messages and all 859 auxiliary slots over $\mathbb F_7$, giving dimension 7,731. In the rotation block the two marked words have supports $\{442,774\}$ and $\{445,775\}$. Use either the coordinate projections or the actual signed flow lines with a normalized first-coordinate dual. Write $P$ for the first projection and $Q$ for the second. Compare chronological maps $(C_1,C_2)=(R,S)$ and $(S,T)$ with common product $M$. Test fixed $Q=P$, the same $RPR^{-1}$ on both paths, and coherent $Q=C_1PC_1^{-1}$ separately on each path.

On a character $t=1,2,4$, the shifted product is
$$
B_t=C_2(I+tQ)C_1(I+tP),\qquad H_t=B_t B_1^{-1}.
$$
The direct cyclic operators check all characters and translations. Use signed letters $\pm1$ for $y\gets y\pm x$ and $\pm2$ for $x\gets x\pm y$. On Fourier labels $(a,b)$ the former uses $H_{2^b}$ and moves to $(a\mp b,b)$, the latter uses $H_{2^a}$ and moves to $(a,b\mp a)$, with labels modulo three. Sum the ranks of ordered block products minus identity over all nine initial labels. The panel enumerates $4+16+64=84$ chronological words on each of 21 comparisons. Direct sparse shears in the full workspace check every first separation and the signed swap $(1,-2,1)$, including its final sign.

| Fixed labels | First differing word | Its two error ranks | Signed swap ranks |
|---|---|---|---|
| Earlier labels 1, 442, 445 | $(1,1)$ | 18 / 21 | 36 / 38 |
| Slot 13 coordinate support | $(1,1)$ | 18 / 15 | 28 / 26 |
| Slot 14 coordinate support | None | Equal throughout | 24 / 24 |
| Both coordinate supports | $(1)$ | 42 / 48 | 44 / 50 |
| Either signed line | None | Equal throughout | 12 / 12 |
| Both signed lines | None | Equal throughout | 24 / 24 |

At slot 13 the fixed coordinate products have common uncorrected character ranks $(4,4,4)$ and corrected ranks $(0,4,4)$. Every one-step shear has error rank 24. Reusing the same register exposes the difference at length two. The common first-image controls already differ at length one. Coherent placement gives literal equality of both cyclic operators.

**All lengths for the equal cases.** Write $V=C_1^{-1}QC_1$. Whenever $PV=VP=0$, $J=P+V$ is an idempotent and
$$
H_t=M\bigl(I+4(t-1)J\bigr)M^{-1}.
$$
Indeed $(I+tV)(I+tP)=I+tJ$, and $4=1/2$ in this field. Idempotents of the same rank admit a common change of basis by identifying images and kernels. One conjugacy therefore identifies all three character operators simultaneously across the two paths. Ordered products of every length have equal error ranks. The code checks the annihilation, rank, factorization and literal equality alternatives directly. These sufficient conditions account for every nonseparating comparison here. Necessity in general is open.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Physical retention and future repairs.** A common choice with two erasures needs 40 rows, rising to 44 with both residual spans, and pre-repair prices can agree while the best repairs differ. [After recomputing child prices](campaign24_history.md#four-chart-losses-and-two-restorations), one rival preserves all joint optimal restoration sets on four erasures. For XXV start with the actual minimum physical masks and ask which preserve those repair decisions when queried before the next loss. In reverse feed the 261 joint triples without a common first restoration into the row search. Determine how many disclosed bits of the future, at which addresses, remove the obstruction. Keep the 1,788 and 63 regret controls.
2. **Marked lifts and incidence.** The 166 correction classes are forced by the parity of one added column. The ten new depth-two recognition failures require 71 particular lifted pivots. For XXV allow two removed generators or two restored columns. Replace the cyclic residual parameter by a two-coordinate system and test for competing minimal supports. In reverse use the cost of retaining one common support to predict the first marked lift where choices diverge. Replay both orders of insertion, and compare the two markings on identical loops. A shared arrival with disjoint optimal supports or a single extra direction having two genuinely different supports separates the two questions.
3. **Harmonics, unions, wires and the square.** The price-two violation on one ideal needs only 226 editable price states. A rank-four sign reading cannot even select a tail action. The [new five-position example](campaign24_math.md#an-obstruction-involving-five-coordinates) has 56 violating ideals. Transfer the exact state and signed-support comparison to its 7,580 nonempty ideals. In reverse take the smallest responses separating these ideals back to the Walsh and reciprocal tests. Measure rank and decision cost with a common editable alias and ask whether all first separations are visible through degree four. Separately, bound the gap between the optimal clear policy and an unrestricted insertion-only policy on the 24 recorded menus. Any claimed insertion optimum must exhibit compatible transitions or matching lower witnesses.
4. **Rooted paths, extraction and exchange.** One rooted walk and one boundary word distinguish all six assignments where either single family loses information. Conversely the two-slot attachment repair transports the harmonic space without recovering every word. Feed the 320 successful pairs into the actual contraction trees with both mirror and root changes. Test whether any one pair also suffices to select a cheapest tree at every allowed edit. In reverse, take the earliest divergent edge of a tied tree pair as an additional signed-line error in the shear experiment. Look for equal character ranks without simultaneous conjugacy, searching beyond two shears and retaining all intermediate labels. The slot-13 ranks 18 and 15 and the orthogonal projection criterion are controls.

## Reproduction

Run at repository root with earlier archives present, Python and a C++17 compiler. The report files contain exact values. Host timings and compilation are separate. The hybrid-probe test also reads the [grid panel](twentyfour/grid.py). These commands reproduce to a temporary directory and compare the archived outputs.

~~~sh
set -eu
out=$(mktemp -d)
for panel in faces digits rdic harmonics union incidence paths exchange
do
    python -B -m composition.campaign24 "$panel" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json"
    cmp "$out/$panel.json" "artifacts/campaign24/$panel.json"
done
python -B -m unittest -v test_composition24_digits
python -B -m composition.frontier
~~~

Replay wall seconds are measured on a concurrently used Linux host. The last columns give peak resident KiB for the driver and maximum reported child separately, including compiler invocations. They are high-water marks and cannot be added to recover an exact simultaneous peak. Logical work and mathematical workspace are specified above.

| Panel | Replay seconds | Driver KiB | Child KiB |
|---|---:|---:|---:|
| Faces | 14.25 | 49,404 | 146,752 |
| Digits | 114.82 | 94,260 | 146,124 |
| RDIC | 66.92 | 248,244 | 155,084 |
| Harmonics | 36.11 | 81,924 | 83,084 |
| Union | 16.86 | 49,712 | 136,616 |
| Incidence | 58.09 | 117,196 | 0 |
| Paths | 118.45 | 55,296 | 0 |
| Exchange | 17.03 | 39,720 | 0 |
