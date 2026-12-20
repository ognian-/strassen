# Campaign XXIII · Can the optimum be cheaper to remember?

20 December 2026 · [Campaign](campaign23.md) · [XXII comparison proof](campaign22_prices.md) · [Protocol](twentythree/protocol.md) · [Tests](../test_composition23.py)

**With arbitrary common additions of legal tuples, a deterministic multiset planner that must return even one best order has to distinguish the entire comparison profile.** This statement concerns an unbounded stream with exact answers. The observed savings from forgetting distinctions in the [dispatch problem](campaign23_geometry.md) depend on its more restricted set of continuations.

## An exact continuation theorem

Use either the width or the frozen IX model, on the ordinary fourteen-test Jones graph. Each row is a nonnegative integer tuple. A batch is a finite multiset, and its cost on each test order is the sum of the costs of its rows. The arithmetic graph is memoized within each row. Charges at a fixed tuple are nonnegative integers. Each test has a strictly positive private final charge, even on a zero residual. The [width rule](six/transfer.py) uses a minimum bit length of one and the [IX lookup](eight/execution.py) includes the private test. The [singleton check](twentythree/representations.py) uses the [XXII construction](twentytwo/all_masks.py) for every singleton failure.

Write $L_H$ for the cost vector of history $H$ indexed by orders. Two histories have the same comparison profile exactly when $L_H-L_K$ is constant. Consider an online state with deterministic addition of a tuple, whose decoder must always return one minimizing order. First assume the state depends only on the multiset. A separate counting bound below also applies to insertion-order-sensitive states.

**Proof.** Suppose histories $H,K$ lead to one state but have different comparison profiles. The graph of orders connected by adjacent swaps is connected. On some pair
$$
   P i j S,\qquad P j i S
$$
their price differences $d_H,d_K$ differ. Take differences left minus right. The suffix order is immaterial for this difference. After both tests the survivors and paid nodes agree. This remains true for each individual tuple.

For the legal tuple failing only $i$, the difference is $-a$ with $a>0$, since inserting $j$ before the failing test pays at least the private test of $j$. For the singleton failing only $j$ the difference is $b>0$. Both are integers. Denote the singleton batches by $E_i,E_j$.

For a multiset state, $H\sim K$ implies $mH\sim mK$ by induction using common additions and commutativity. Take $m=2ab$. Add $b(d_H+d_K)$ copies of $E_i$ if $d_H+d_K\ge0$, or $-a(d_H+d_K)$ copies of $E_j$ otherwise. Both choices translate the difference by $-ab(d_H+d_K)$. The resulting differences are $ab(d_H-d_K)$ and its negative.

Force $i,j$ to occupy the first two places after $P$. Add a large multiple of $bE_i+aE_j$, which is exactly neutral on the swap. Its two minimal prefix bills after $P$ are equal. Any interloper before both failures increases at least one of the bills by a positive private charge. A multiple exceeding the entire existing cost bound for both histories suffices. Next force the labels of $P$ in reverse order of construction. For each label add more copies of its singleton failure than the current total full-evaluation bill of both histories. Conditional on the earlier prefix the singleton pays strictly more if any test precedes that label. Earlier singleton rows cease to matter once their own test has fired. Thus every optimum follows $P$ and then the intended pair, with opposite strict order on the two histories. All additions were common and nonnegative. This contradicts the shared state. Conversely the profile is additive and determines all comparison signs and ties. $\square$

**Scope.** The conclusion is exact for deterministic states of multisets with arbitrary future additions. It includes all additive signed-moment summaries. It gives no fixed-horizon bound or lower bound for returning an answer once with no future edits. A position-sensitive streaming algorithm is discussed below.

**Dimension and memory.** For a multiset summary linear over the rationals, any rational relation in the summary can be cleared to integer coefficients and split into two legal batches. Its kernel must therefore lie in the comparison kernel. The [full XXII rank](campaign22_prices.md) gives the sharp dimension **98,305**, attained by storing the adjacent contrasts. Absolute prices require one more coordinate. An all-success input has positive constant price, and one anchor suffices. This argument assumes rational coordinates, since unrestricted real numbers can encode countable information in a single entry.

For any deterministic state, even one that can remember insertion order, take $D=98,305$ actual tuples with independent comparison profiles. Choose all multiplicities in $\{0,2M,\ldots,2ML\}$, in one fixed order. Here $M$ is the product over all prefix-set and unordered pair contexts of the corresponding $a b$. It is a fixed finite positive integer, independent of $L$. Two different histories now have some adjacent differences differing by a nonzero multiple of $2ab$. Both differences themselves are multiples of $2ab$, so the preceding centring and forcing construction applies **directly**, without multiplying the histories. Each pair needs distinct states. Thus at length at most $2MDL$ there are at least $(L+1)^D$ states when continuations are unrestricted. On this fixed finite alphabet enlarged by the singleton tuples, comparison counters require $D\log_2 N+O(1)$ bits through length $N$. The lower bound has the same leading coefficient. The constants can be enormous. The unrestricted input sizes do not admit such an upper bound solely in terms of length.

## A concrete collision through degree seven

[Generator and exact solves](twentythree/representations.py) · [Batches, weights and optima](../artifacts/campaign23/representations.json)

Start with `point(0,0,11)`. Toggle each of the eight letters `g f v i b s t w` by adding one independently. Q11 always fails. The other failures are exactly the toggles for Q2, Q3, Q8, Q10, Q12, Q13, Q14 and Q1. Split the 256 actual tuples by parity. Every row on either side has a positive integer multiplicity.

For a node of charge $c$, consumer mask $U$ and failure mask $F$, assign $c$ to every consumer at $T=F\cup U$. For $D\subseteq T$ take upper sums and consecutive differences on the labels of $D$. This is the [signed current convention](chiral_pilot.py). Check them against Walsh inversion on the eight-toggle difference. The decreasing-label price difference is zero. Of 98,305 current entries, **all orders through seven vanish** in the difference. At orders 8 through 12 the nonzero counts are respectively 7, 18, 24, 16, 4 for width and 4, 15, 24, 16, 4 for IX. All higher orders vanish too.

Give both histories the same initial bias toward Q11 using the unchanged row. The bias exceeds the sum of the two populations' full bills. Let $x>y>0$ denote the two Q1 versus Q11 differences after the seven other toggles are tested. The row with only the final toggle has difference $-s<0$. Repeat both histories $2s$ times, add $x+y$ copies of this row to each and force the seven-test prefix by successively larger positive batches. Each prefix tuple fails the designated test and Q11. The script confirms the strict optimum claims by independent full subset optimization and direct memoized billing.

| Price | Common initial optimum | Best joint bill above the two individual minima after the edit |
|---|---:|---:|
| Width | 13,261,671,562,699,711,164 | 18,638,392,916 |
| IX | 1,150,922,557,862,726 | 36,133,681 |

The initial first order starts with Q11 in both cases. After the same addition within each model all optima start with Q2, Q3, Q8, Q10, Q12, Q13, Q14, and then one batch needs Q11 before Q1 while the other needs Q1 before Q11. The strict joint excess independently certifies that no common optimum exists. The archive uses zero-based test indices. Compiling, computing the moments and checking the optima took about 9 seconds.

## Smaller simultaneous minors and expanded coordinates

[Construction](twentythree/variations.py) · [Common elimination](twentythree/common.cpp) · [Row addresses and four pivot lists](../artifacts/campaign23/variations.json) · [Expanded Pell check](twentythree/materialize.cpp) · [Widths and residues](../artifacts/campaign23/materialize.json)

Retain the proved first 89,088 and 7,265 dimensions from [XXI and XXII](campaign22_prices.md#two-successive-rank-certificates). In the remaining two quotients we need 1,592 and 360 more directions. A single address supplies one row per model. The same **1,952** addresses now suffice in both models, the smallest possible number for these two increments given the retained space. XXII generated 6,604 candidates for these increments. That was a generation count, with no minimality claim. This run explored 7,025 candidates before retaining a common basis.

| Stage | Candidates | Selected | Distinct selected masks | Width pivots | IX pivots |
|---|---:|---:|---:|---:|---:|
| Ordinary | 4,813 | 1,592 | 463 | 1,592 | 1,592 |
| Locality | 2,212 | 360 | 136 | 360 | 360 |

In the first stage use the existing ordinary constructions, but try the addition $2^4$ to a single editable letter. Width reaches 1,592 while IX stops at 1,379. The next trial $2^{256}$ crosses another calibration boundary and supplies all pivots, down from the earlier $2^{3056}$ perturbation. Only scale zero is used in the final ordinary basis. Its largest input width is 5,129 bits. The selected ordinary tuples have 7,394,223 input bits in total.

For the second stage let $p$ be the Jones letter, and use $p=0,1,3$ with
$$
 n=2,\quad k=0,\quad z=p^2,\quad q=(p+1)^2,\quad e=4+p+q+z.
$$
This gives $e=5,10,32$ respectively. Use exactly the first exponent $e$ in the Q5 Pell pair. Put $y=2a$, $x=2a^2-1$. The last coefficient of Q13 becomes $2a(p+1)-(p+1)^2-1$, giving equality at $s=1$. The [script](twentythree/variations.py) solves Q14 for $t$ where possible, uses $m$ and $b$ for Q9 and Q12 and adjusts the first two equations separately. For example $p=1$ allows $\ell=0,m=1$ if Q10 is to fail. The construction filters every candidate against its actual residuals.

In the proxy let $u=4a+1$, $r=0$, $E=a+u^2(u^2-a)$, $d=(E-1)/(4a)$ and $c=(2E^2-1-x)/u$. The proxy has the requested failures plus Q7. For the actual tuple use
$$
 U+Y\sqrt{a^2-1}=(a+\sqrt{a^2-1})^{16a},\qquad
 (u,r)=(U,Y/(16a^2))
$$
and recompute $E,d,c$. Direct pair powering modulo $16a^2$ checks $16a^2\mid Y$ and $4a\mid U-1$. Then $E\equiv1\bmod 4a$ and $E\equiv a\bmod U$, ensuring the divisions are integral. The norm and the square identity verify Q7 and Q11. Only $c,d,r,u$ change. The graph support check rules all four out of every retained charge in this quotient.

| Letter $p$ | Selected rows | Second exponent | Verification |
|---|---:|---:|---|
| 0 | 228 | 64,960 | Full GMP integers and independent modular replay |
| 1 | 87 | 1,899,875,788,960 | Exact locality |
| 3 | 45 | $16a$ with $a$ of 183 bits | Exact locality |

For $p=0$ all 228 rows share the four affected coordinates. They take 5,905,563, 3,374,593, 843,612 and 843,652 bits in $c,d,r,u$ order. Compute them once with 24 quadratic-ring multiplications or squarings. Evaluate both sides of the three large square identities and verify all residues independently at three primes. Repetition would use 2,500,636,966 input bits on these rows. The remaining 132 rows still have symbolic coordinates. The 333,926 bits for all locality **proxies** do not include the expanded integers.

**Rank and work.** Sort the locality candidates by second exponent and the ordinary candidates by maximum width, breaking ties by address. Keep a row when independent in both reductions modulo $1,000,000,007$. Neither stage needs its single-model fallback. Re-run the prior elimination on the selected rows alone for both models. All four minors reach their rational ceilings. The row address is failure mask, scale, edited letter and bit. Negative scales $-2,-3,-5$ denote the three short frames above, and letter $-1$ means no edit.

One graph evaluation per candidate represents 861,527 and 395,948 node evaluations in the two stages respectively. Width and IX each evaluate the graph. The common selection routine records 26,383,138 and 23,833,687 modular coefficient updates for stage one and 5,884,569 and 5,638,474 for stage two. These exclude the independent rank verifications. Elapsed times were 34.5 seconds for search and verification and 2.6 seconds for expanding the shared coordinates.

## A matched planner crossover

[Driver](twentythree/comparisons.py) · [96 decisions](../artifacts/campaign23/comparisons.json) · [Times](../artifacts/campaign23/comparisons-seconds.json)

Use 48 two-failure rows with Q11 fixed. Distribute the other failure across the first one, two, three or four letters in `wgfv`. Replace four rows while retaining exactly the support set. Check the same supports under both charge models and all six seeds. The dense and cold and updated folded optimizers agree on price, first order and number of ties. Direct evaluation checks the bills. K at 256 always chooses dense.

On even seed offsets from 23023 choose the least total solve time among cutoffs 256, 4,097, 6,145, 7,169 and 7,681, separately for cold solves and updates. Compare on odd offsets. These empirical thresholds are specific to this run. Each row has twelve cold measurements and six warm updates. Times are medians in milliseconds. The warm comparison uses just the post-edit dense calls.

| States | Supports | Edges | Dense | Cold fold | Updated dense | Warm fold |
|---:|---:|---:|---:|---:|---:|---:|
| 4,097 | 32 | 32,768 | 522.6 | 387.7 | 529.2 | 182.8 |
| 6,145 | 61 | 48,128 | 520.2 | 709.6 | 501.3 | 237.5 |
| 7,169 | 87 | 55,296 | 510.2 | 765.3 | 496.1 | 241.5 |
| 7,681 | 115 | 58,624 | 471.8 | 1,002.5 | 421.6 | 287.9 |

The training choice for cold solves is 4,097. On holdouts it takes 20.838 seconds against 22.515 at 256. For warm updates the training choice is 7,681, taking 8.190 seconds against 11.167 at 256. A retrospective 7,169 takes 7.832. The pre-edit and post-edit phases share a memo table only in the warm column. Compilation, acquisition, update and selection times are recorded separately. Other panels ran concurrently. The comparison counts and answers are reproducible, while the crossover remains a hardware measurement.

## Minimum observations for coupled witnesses

[Code](twentythree/witness.py) · [Certificates](../artifacts/campaign23/witness.json) · [Original laws](campaign22_prices.md#two-directions-of-the-witness-check)

On the XXII Jones, marks and compiler observation matrices, extend the best individual row basis to the pooled basis by retaining actual source rows. This needs respectively **10, 1 and 3** extra readings, by the rank deficits. From the selected readings of the vector $z_i=i^2-3$ with indices starting at zero solve for a common coefficient vector and verify all unselected observations. This only uses a joint measurement protocol where extra samples are available.

For two actual samples with spaces $A,B\subseteq\mathbb Q^n$ observe the first $\lfloor n/2\rfloor$ coordinates of $a+b$ with $a\in A,b\in B$. Let $r$ be the rank of this truncated sum map and $h=\dim(A\cap B)$. To reconstruct the pair by linear readings, the least extra count is
$$
 \dim A+\dim B-r
   =(\dim(A+B)-r)+h.
$$
Take additional full-sum coordinates to a basis, then left-only coordinates until injective. The kernel of the full sum is exactly $(x,-x)$ for $x\in A\cap B$, so $h$ separate coordinates are necessary even with all sums. The construction is integral at acquisition and solves over the rationals. A stored null direction for each illustrated class demonstrates the loss after dropping the last reading.

Use offsets zero, one and half the sample count, preserving each empirical marginal. Solve and replay all 2,355 pairs, using signed coefficients on actual independent generators. Every marks pair needs seven more readings. At offset one, 21 of the 696 marks pairs require four left-only coordinates and the rest need five. In the compiler law at half offset, one pair needs only two more sums with no separate coordinate. The clocks and Walsh experiments give a [second application of common observations](campaign23_math.md#phase).
