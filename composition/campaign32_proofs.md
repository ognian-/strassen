# Campaign XXXII · Certificates and scope

[Results](campaign32.md) · [Larch3 proofs](campaign32_larch3.md) · [Reproduction and remaining model details](thirtytwo/protocol.md)

## A literal nine-message dispatch table

Keep the [XXXI timing and tariffs](thirtyone/disclosure.py). A state may contain several true masks if each question admits a common answer across the entire state. Insertions act by bitwise union. In the nonempty one-bit arm with prescribed bit $b$ the order is an arbitrary insertion, $b$, and two more arbitrary insertions. The initial output is also required. A static update cannot depend on the position.

For a proposed initial group require common answers now and after each single insertion. Also require its image under $b$ to fit a depth-three group. This is necessary by commutativity of insertion and the required answers after the actual first insertion. The [inherited lower search](../artifacts/campaign31/disclosure.json) intersects these restrictions for every bit allowed in a message and minimizes the number of groups covering all 512 starts. With two or more permitted nonempty bits the lower bound is 512. The 273-state empty-arm witness was already available.

For a single bit, every nonsingleton of the minimizing covers produced here is a pair $x,x\lor b$. From a group $G$ on letter $e$, go to the initial group containing $\max(G)\lor e$. Until $b$ is inserted, the only possible outstanding difference is the missing bit $b$. After that step the representative is exact and further insertions preserve exactness. To check common answers even when one slot occurs at several positions, the [replay](thirtytwo/fold.py) takes the union of **all** reached true masks per slot and tests the intersection of allowed answers question by question. It propagates the relation between state and true value, so merging duplicate visits cannot omit a word. The nine widths in increasing bit order are
\[
455,\ 458,\ 461,\ 456,\ 463,\ 455,\ 463,\ 455,\ 458.
\]
To reach width below 512 with nine messages the nine bits must get distinct messages. Group empty with bit 1. This is legal on all registered demands and costs the sum of those widths plus 455, or **4,579**. The all-demand lower bound charges at least that much. Fewer messages force some two-bit arm.

### Distinct prescribed letters

Now the order is $x,y,e,f$ with $x\ne y$ fixed. The public-position optimum follows from an exact initial cover. For each maximal depth-two common group pull back along union with $x\lor y$. Enumerate simultaneous compatibility cliques at time zero and after $x$, checking whole intersections and descending through incompatible cliques when necessary. Minimize the cover over the surviving groups. This is necessary at time zero. With a public clock, retain the group index after $x$, then use literal values after both letters. At most 128 values are possible then or subsequently, below every initial minimum here. Hence the lower bound is attained with a public position.

For static witnesses first restrict the double image to a singleton. Assign each nontrivial intermediate packet to a compatible existing slot when possible, checking the accumulated masks, otherwise add a slot. Replay without the clock. [All 72 records](../artifacts/campaign32/fold.json) store $x,y$, public optimum, restricted initial width and realized static width. The following **disjoint intervals** prove order dependence without assuming the static constructions are optimal.

| $x,y$ | Forward | Reverse |
|---|---:|---:|
| 1, 256 | 231–232 | 233–234 |
| 8, 128 | 231–232 | 234–235 |
| 32, 2 | 231–232 | 233–234 |

### Whole incoming packets in the union table

[Search](thirtytwo/union.py) · [Per-region capacity, lower vector and outcome](../artifacts/campaign32/union.json)

First reconstruct the 16,178 ordered adjacent pairs for each of the two tables. Each has 1,117 failures under the old rectangular common-destination restriction. Of these, 1,065 admit a third distinct nontrivial downstream fibre in the acyclic chain menu. There are 4,578 such triples per table. Keep exterior states fixed. Permit exterior arrivals to choose a new interior block, retaining each arrival as a whole. A reset for one record must work over the full fibre.

Pack each admissible pair of a true mask and a record into a bit. A block chooses consistent votes, closes in-fibre insertions in the same block and sends each leaving insertion into one destination. Enumerate the maximal consistent blocks by intersecting the vote choices with the preimages for each fixed outgoing insertion. Delete entries whose in-fibre supersets are missing. Every legal smaller block can be enlarged to one of these without harming an incoming inclusion. Compute minimum covers of resets and incoming packets ignoring internal edges of the triple. In 4,481 cases their sum already exceeds capacity. In the remaining 97 it equals capacity.

Process the triple backwards. For each insertion into a chosen downstream fibre, intersect the current source menu with all possible single-destination preimages, taking maximal results after each step. These preimages are closed because insertion commutes with upward inclusion. Enumerate subsets up to the residual capacity and cover every external arrival and reset. The recursion tries every admissible enlargement, including different destinations for different insertions. None fits. Changing exterior contents, splitting a reset by true mask, or changing the in-fibre update rule would require a new search.

## One substitution, two different cost bounds

### Chiral optimum 42

[Reader library and certificate](thirtytwo/optics.py) · [First-probe exclusions](../artifacts/campaign32/optics.json) · [Earlier reader IDs](../artifacts/campaign31/optics.json)

Use the 114 distinct response columns retained by the existing experiment. Thirty-four cost eight and eighty cost nine. Repetitions are legal. Among 2,556 labels, 2,552 have another label agreeing on **every** cost-eight column. Call these the restricted labels. A substitution changes at most one answer to an arbitrary other symbol. The clean and spent candidates in a transcript have zero and one discrepancies, respectively.

Fix a clean transcript for a restricted label $t$ through three reads. If at least two of these were cheap, an indistinguishable cheap rival has incurred at most one discrepancy. The two still need at least two expensive reads in the worst case. Indeed a cheap read never distinguishes them, and on a single expensive read $t$ can imitate the rival. The prefix and these reads cost at least $24+18=42$. An earlier clean stop in such a prefix is impossible by the same rival. Therefore a budget of 41 forces at least two expensive reads in the first three on any surviving clean restricted path. Those three cost at least 26, leaving room for at most one further read on **any** answer to the third. The third probe is chosen before its answer. This local observation is enough for the following search.

* For each first probe, exhibit a first reply whose restricted fibre $F$ defeats every second probe. The second probe may depend on the reply. It must inject $F$. Otherwise two clean labels survive together. Two more reads cannot distinguish two clean labels under one substitution, since one label can imitate the first reply of the other and vice versa on the second. A third further read would exceed the budget by the preceding prefix argument.
* For every injecting second probe $j$, the record gives a surviving clean $t$. Every other label matching either of the first two answers is a possible rival with at most one discrepancy. Treat even another clean rival as spent if necessary, which only relaxes the test. This includes labels that would have followed a different second question after an honest first reply.
* A third probe must separate $t$ from every spent rival. If it does not, the final answer can be forged by $t$. For each other third answer the final probe must inject the matching spent candidates **together with** $t$, who might have just lied. Search all 114 choices for each probe, ignoring cost in this last step. No such plan exists in the stored bad cells. With two expensive probes already spent, the last two reads are the most the budget can buy. With at most one so far, the clean-prefix argument again limits every possible third reply.

For the upper bound, columns 106 and 0 together distinguish all labels and cost nine and eight. Repeat 106 twice. On disagreement take a third copy, use the majority and ask 0 only once, costing 35. On agreement repeat 0 twice and take a third copy only if necessary. This costs 34 or 42. The [replay](../artifacts/campaign32/optics.json) covers the clean path and each first disagreement position for every label. The actual wrong symbol cannot affect a two-out-of-three majority.

### An unrestricted lower bound on the shared-fault packing objective

In [task 204](../artifacts/campaign32/packing.json), after the first accurate chart signal the target has five-bit word 8 and goal masks 2 and 4 for the two private readers. Rivals with words 9, 10, 12 and 16 have goal masks 5 and 3. Each rival conflicts with the target for **both** readers. Their distinguishing probe sets are the pairwise disjoint masks 1, 2, 4 and 24.

Along the clean target transcript each reader must see at least two probes from each of the four sets. Otherwise the rival can give the same transcript with one substitution. Count the $k\le2$ public prefix probes for both readers. Each still needs at least $8-k$ private probes. If their private lengths already exceed this floor, the bill is at least $17-k$. Otherwise take either reader's last private probe. Its set was observed exactly once before it. Change its reply to that of the corresponding rival. Both labels are possible with one substitution each in their respective explanations, so one further private read is necessary. The other reader follows its clean path. This proves $17-k$ even for arbitrary adaptive private continuations without communication after the shared prefix.

The old fixed policies already attain these three worst prices. For the individual improvements, the [new search](thirtytwo/packing.py) changes each private root and uses the prior minimax tie rule below it. On a given true row combine lengths by maximizing $h_1+w_2$ and $w_1+h_2$ with $h$ honest and $w$ worst under the remaining budget. A row already spent at the prefix has $h=w$. The 25 improvements are constructive. The lower bound settles the maximum across tasks, leaving individual optima open.

## A frozen deadline is an extra constraint

### Compiler

The [ordinary search](thirtytwo/peak.py) tracks an unfinished set of operations. Only the first phase can run while any of it remains. The other phase begins at the seven-adjoint cut. Immutable inputs start live when used. Outputs remain live. A consumer releases a parent at its last use and may reuse that slot. For a fixed unfinished set, the current live set is determined.

Without intervening deadlines, a ready operation retiring at least one parent can be moved to the front of any feasible completion. None of the intervening operations can read the retired parent or require the new result. At worst its result replaces the slot of the still-live parent. The two schedules agree after the original position. When no such move exists, branch on every ready operation fitting the cap. This proves exact minima by increasing the cap from the initial load. Rebuild the signed program in the returned order and verify every output. The 144 selected programs start at 15 live inputs, fail 15 and 16 and attain 17. This conclusion fixes the program and the barrier.

The exchange argument can fail before a deadline. In the [constrained search](thirtytwo/deadlines.py) collect the remaining ancestors of all products due by each position, including those products. If their number exceeds the available slots the state fails. At equality the next operation must be one of them. Branch on every allowed ready choice until all deadlines have passed or been satisfied. Retiring-first then applies. The signed products and dates come from the **original** example and its 21-slot reference, using its minimum recorded times plus four. Both reversals of this selected program are tested.

The 16 triples generate 14 singleton, 29 pair and 16 triple tests on each reversal. Take the smaller peak over reversals per face. Every triple has the same threshold as its most expensive pair. The sole triple requiring 19, $(7,9,15)$ in zero-based product indices, contains product 15 which requires 19 by itself. A plot of triple fill times alone would give a misleading diagnosis here.

### Walsh

For each of the two mixed families, enumerate all signed live prefixes. Group equal dependency graphs with multiplicity. For each graph count all paths in the completed-set lattice with peak at most 21, retaining three named timestamps. The barrier fixes every surviving value needed by the tail. A verified prefix below 21 whose full program fails at 20 proves that the common tail alone needs 21. One feasible tail suffices for every prefix. Counts include signed programs and prefix orders, with no factor for alternate tails. [Witnesses](../artifacts/campaign32/walsh.json) include one signed realization and both charge roles per time triple.

Keep the old time origins $(3,2,4)$ and $(3,2,3)$. For a face $F$ minimize $\max_{i\in F}(t_i-o_i)$ over the new rows. At nonnegative slack the pair thresholds in lexicographic order are $(1,0,0)$ and $(0,0,0)$. Triple thresholds are 3 and 4. Thus both local first-homology classes persist even with the enlarged menus. The earlier births can move to the left because new orders fill pairs too. Recentring the deadlines would answer a different question.

### EML

For each cold group of $q$ outputs, traverse each of 15 inputs once and share its five-gate log-gap evaluation across that group. The coefficient on the zeroth input is always positive one. Preserve the running signed sums. The last intersection of four owners can retain an initial segment of length $s$ and regenerate the rest. [Replay](thirtytwo/eml.py) checks the source chain, updates, ownership, outputs and write-before-release high-water mark. If $B$ denotes the prior closing bill before its five-gate saving, the exact count in this menu is

\[
 B-5-9(s-1)-75(16-16/q),\qquad q\in\{1,2,4,8,16\},\quad 1\le s\le4 .
\]

At $q=16,s=1$ the original best drops to 2,480 at peak 36. The other histories start with different charges. Across all histories the total decreases from 88,888 to 61,888. Retaining all four raises peak to 37 and gives 61,240. The gap-sharing term alone accounts for 27,000 gates of savings over 24 histories.


## Simultaneous product restrictions

### Fox supports and real counterexamples

[Pairings](thirtytwo/net.py) · [Second elimination and witnesses](thirtytwo/rays.py) · [Prior proof of the projective test](campaign31_proofs.md#four-pair-readings-correct-two-fox-errors)

Each of seven compulsory monomial coordinates must occur in a new reading. For four sums of two distinct coordinates, add one endpoint from the 21 available positions and enumerate all pairings, removing duplicate row orders. Keep the ten earlier incidence inequalities, counting a row only once per demand. This gives 48 positive supports. Every excluded single-partner substitution has a failed demand. Also reverse one coefficient on each of the four rows of the reference. These 52 tests cover the positive pairing problem and four signed neighbours. General real coefficients are outside the search.

On each of the 7,315 four-row deletions of a successful bank the three-variable kernel is checked by determinants and mixed quintics. As in XXXI, modular rank 21 excludes every projective difference, rank 20 with a known rank-two positive diagonal direction leaves just that point, and rank 17 with a rank-one direction forces all quintics vanishing to order three there. The real projection test excludes the surviving line. For the last two cases the point itself supplies the upper dimension bound. Two additional zero coordinates merely **locate** the point by elimination, they do not restrict the original claim. The first pivot choices and prime 1,000,003 finish 41 banks. Widening the pivot search and using 1,000,033 finishes three more.

The eight failures have an independent rational obstruction. With zero-based indices take $(a,b)=(0,1)$ or $(1,3)$. Decompose $d(e_a+e_b)=u+w$ using the first two planes and put $L=d(e_a-e_b)$. Then
\[
 uL-w(-L)=d^2(e_a^2-e_b^2)
\]
in the symmetric product notation of the measurement bank. Change both signs in either product as needed to make the marked factors positive. If the second factors are now $y,z$, replace them by $y+s w,z+s u$. The difference stays fixed and both become strictly positive for sufficiently large integer $s$. [The four vectors and all changed reading indices](../artifacts/campaign32/rays.json) show at most four changed coordinates for each failed design. These two positive responses can be confused under two errors. The eight counterexamples have opposite signs on their two diagonal entries, unlike the excluded positive diagonal rays.

For each of the 44 survivors, on each of the nine old witness differences order the absolute readings and divide the fifth largest by the maximum. The smallest ratio over witnesses is $1/15$ for every bank. This is a finite **upper test** for uniform robustness. It gives no positive lower bound over all possible differences.

### Matrix suppliers

[Two](thirtytwo/coupled.cpp) · [Three](thirtytwo/third.cpp) · [Third-step addresses](../artifacts/campaign32/third.json)

In the earlier binary tensor experiment, two assigned legs of the same supplier and its fixed basis direction determine one physical term. Start at the 37 first terms left by XXXI. On another basis slot take both labels from the earlier permitted direction lists whose obligation mask is zero or exactly that slot. Subtract the entire term, by addition in this field. Do the same on a third distinct slot for each survivor. After $r$ forced terms, quotient by the span of a subset of $s$ further basis directions. A solution in this branch would have projected rank at most $13-r-s$ since every one of those slots must contribute a term. Apply the existing slice-rank, spanning and near-rank exclusions in order. A failure records the first subset and leg. A successful bound alone would not reconstruct a decomposition.

The initial pass leaves four choices on two Smirnov variants. All third proposals fail. The hypotheses fix a basis, a direction menu and the interpretation of a slot. They do not force arbitrary algorithms to expose such suppliers. The separate shuffle has a different population. There, 1,226, 481 and 645 new rejections leave 649 sampled survivors. The 5,903,814 open addresses include the cumulative 8,411 sample survivors.

### Twelve slots and a complement

The seven nonzero binary triples have capacity two each. A deficit of two from fourteen gives either one empty pattern or two singletons, hence $7+21=28$ multiplicity vectors. [The rank closure](thirtytwo/ranks.py) detects no contradiction among these twelve-slot cases. For the restricted diagonal construction place an independent diagonal unit with signs $+,+,-$ at patterns $a,b,a\lor b$ with $a,b$ disjoint. The three weighted sums vanish and the total has one copy of the unit. Enumerating four such triples with capacities two gives three multisets. This does not classify general realizations.

There is an additional obstruction to using such a block on the seven-dimensional side of the [four-bit extraction](campaign28_extraction.md). Suppose twelve of the sixteen $P$ slots are supported in one four-by-four block and projection to the two complementary three-spaces takes the identity to a rank-three matrix. The remaining four projected rank-at-most-one terms must span this matrix. If their span has dimension four, at least three coefficients representing the projected identity are nonzero. Dual basis functionals then give at least three singleton rows after normalization. If the span has dimension three, three independent terms spanning an invertible matrix have independent left and right factors. Change both bases to make them diagonal units. A fourth nonzero rank-one term in this space can use only one axis. At least two axes are singletons and both occur in the identity. Rank below three cannot span the projected identity. All cases contradict the earlier at-most-one singleton row bound. This uses the complementary-rank assumption and is asymmetric between the two sides.

The separate puncture experiment uses $P_0,\ldots,P_8=1$, $P_9=0$ and $P_{9+j}=9^j$ for $1\le j\le8$. The two recorded section tests at masks 255 and 0 have signs from $-1$ and $18,845,420,778$. A tail restarting after zero violates the ratio hypothesis of the earlier envelope. The example records opposite section signs under that relaxation only.

## Recovery and signed geometry

For normalized homogeneous coordinates of length $k=29$ or 41 let total mass be exact. Save the linear measurement with coefficients $q_j=2j-k+1$ for zero-based $j$. Two missing coordinates are determined by their mass and this measurement. With one unit of backup error the amplification per recovered coordinate is at most $1/\min_{i\ne j}|q_i-q_j|=1/2$. For distinct integer coefficients in $[-k,k]$, $(k-1)$ gaps have total at most $2k$, so the minimum gap cannot exceed two. Coincident coefficients fail on the corresponding erasure. This proves optimality under that bound.

For triples also save the measurement with squared coefficients. For missing coefficient values $x,y,z$, subtract all known coordinates from the three moments to obtain $m_0,m_1,m_2$. Recover the coordinate at $x$ by
\[
 (m_2-(y+z)m_1+yzm_0)/((x-y)(x-z)).
\]
If both nonconstant moments have absolute errors at most one, the bound is $(1+|y+z|)/|(x-y)(x-z)|$. [Exact enumeration](../artifacts/campaign32/pascal.json) gives the two stated maxima. This is an upper bound for the chosen triple scheme. Exact recovery gives a left inverse on every vertex before forming oriented differences. Path order, signed areas and commutators are then preserved, including reversal of orientation. No stability constant for the nonlinear area or bracket follows from the coordinate bound alone.

For the jet experiment the unscaled sequence uses the coefficients of $(1-at)^{-j}(1-bt)^{-j}$. Swapping $a,b$ leaves the convolution and both prime-specific normalizations unchanged. [The full lists](../artifacts/campaign32/sensors.json) have the same unordered arguments and degree within every ambiguous class. More coefficients of the symmetric expression cannot supply the lost provenance.

## Delayed attachment on certified paths

[Prior hypotheses and ordinary clock](campaign31_proofs.md#delayed-attachment-with-one-inverse-deviation) · [Exact weights and paths](../artifacts/campaign32/attachments.json) · [Generator](thirtytwo/attachments.py)

Use the second legal unit-producing inverse letter at up to two distinct interior positions. At the final position, adding any positive multiple of six to the greedy exponent consumes one deviation. Keep the original size, ordinary horizon and first-arrival requirements. Deduplicate by cut $D$, suffix length $L$ and odd suffix root $v$, preferring fewer deviations. Each row gives the start, root and positions of the changes. Replaying the actual forward orbit checks the ordinary time of the $k$th odd jump and the first arrival at one.

| Common $(D,L)$ at $(11,17)$ | Up to one deviation | Up to two | Two at half delay |
|---|---:|---:|---:|
| 39, 69 | 519 | 737 | 181 |
| 40, 77 | 560 | 773 | 181 |
| 40, 82 | 551 | 796 | 213 |

The horizon is 203 in all rows. Greedy and final-letter-only maxima remain 82 and 123. Among the enumerated two-change cuts the same cut maximizes both objectives. The two-change gain on the old winning clock is 213 extra initial answers. Changing the clock then adds 23. At most one nonminimal letter of the specified kind per position is allowed. Other inverse schedules remain open.

### A stronger uniform delay bound

Take $m=81$, $\lambda=1272/1000$ and the archived positive integer weights $W$ on residues prime to three. For every $y$ prime to three modulo $3m$ verify by rational arithmetic
\[
 \sum_a \lambda^{-a-1} W_{((2^a y-1)/3)\bmod m}
 \le (1-\lambda^{-2m})W_{y\bmod m},
\]
where $1\le a\le 2m$, $2^ay\equiv1\bmod3$ and $2^ay\not\equiv1\bmod9$. The unit condition and successor modulo $m$ repeat with period $2m$ because $2^{2m}\equiv1\bmod 3m$. Summing the geometric series gives a bound for all exponents. The floating iteration only proposes weights. The exact inequality certifies them.

By induction on exact ordinary cost $d$, the number of such inverse paths from $y$ is bounded by $\lambda^d W_y/\min W$. Include the empty path at zero. At delay $e$ roots with the same last odd vertex reached it at one common ordinary time $d\le e$, since they have the same remaining depth from that vertex. Thus every merged block is bounded by $\lambda^e\max W/\min W$. For the delayed answer matrix with $N$ initial answers,
\[
 \operatorname{rank} M_e \ \ge\
 N\max\{(3/4)^{e+1},(\min W/\max W)\lambda^{-e}\}.
\]
The two prefactors differ, so retain the earlier estimate too. Under the **same density and size hypotheses as XXXI**, $N=\Omega(3^k/k)$ and $L\le12k$. At $e=\lfloor3L/8\rfloor$ the second bound grows at least as fast as a constant times $(3/\lambda^{9/2})^k/k$, exponential since $\lambda^9<9$. The identity here uses a supplied suffix and a one-way interface. It gives no lower bound for arbitrary programs retaining their inputs and no assertion about unverified orbits.

### Held-out prediction

At $(12,18)$ restrict roots to $v\ge3^{11}$, disjoint from the previous suffix-root range. For each eligible $L>34$, choose the most populated cut with smallest $D$ breaking ties, shuffle with seed $32000+L$ and take at most 24 disjoint batches of 16. The 2,189 batches have 35,024 distinct suffix roots. Tails after a merger can coincide. The target is the number of distinct last odd vertices at time 34. Use only frames through 17 and the supplied depths, holding out each $L\bmod3$ group together. Preserve the [XXXI five-neighbour metric](campaign31_proofs.md#attachment-prediction), including training-only ranges and integer ties.

| Moduli | Counts and durations | Adding topology |
|---|---:|---:|
| 32, 27, 64, 81 | 11,049 | 11,477 |
| 32, 64 | 10,835 | 11,133 |
| 27, 81 | 11,314 | 11,672 |

Entries are total absolute errors in fifths. Divide by 10,945 for mean absolute error. Binary counts and durations give approximately 0.990. Homology worsens all three comparisons. The earlier pooled 1.242 concerned another depth panel and a different base feature set. Comparing these two raw error levels would confound a changed cohort with an improved predictor.
