# Campaign XXII · Recovering a signed computation after a change

20 December 2026 · [Standing questions](campaign22_plan.md) · [Earlier campaigns](frontier.md) · [Independent checks](../test_composition22_history.py)

An answer can be cheap to identify and expensive to realize. At one rectangular operation, one yes/no question identifies the cheapest price. Three are needed to supply a compatible signed recipe, even if price is irrelevant. In the current experiment, four fixed readings recover every seven-label state if fresh copies are available. The same four readings on one evolving copy merge 308 states. The arithmetic work on changing Walsh requests drops even when the time to find the maximum increases.

## Literal supply

[Stock code](twentytwo/stock.py) · [Trials, guard vectors and ordered excursions](../artifacts/campaign22/stock.json) · [Original named hosts](README.md#6-can-a-signed-relation-run)

Use every recorded basis, direct shell and selector-frontier trial. Bind the Plan 29 checkpoint and frozen Plan 28 input. Rebuild the named source, keeping each signed witness identity. One node consumes all its inputs before producing its physical outputs. Keep the net stock change $\Delta$, least initial stock $R$, largest net increase $H$ per column over completed prefixes including the empty one, and largest net increase $P$ of total stock. Write $\pi$ for the sum within each column. Concatenation has the exact rules
$$
\begin{aligned}
 \Delta_{uv}&=\Delta_u+\Delta_v,&R_{uv}&=\max(R_u,R_v-\Delta_u),\\
 H_{uv}&=\max(H_u,\pi\Delta_u+H_v),&
 P_{uv}&=\max(P_u,\mathbf1^\top\Delta_u+P_v).
\end{aligned}
$$
Every prefix lies either before or after the seam. In the second case it starts with the net change of the first word. This proves all four formulas. With initial stock $A$, require $A\ge R$, $\pi A+H\le1$ and $\mathbf1^\top A+P$ within the ceiling. The column bound matters even if two orders have the same prerequisites. For example $a\to x$ and $b\to y$ use independent ports, but $x$ and $b$ can share a column. Starting with $a,b$ requires moving $b$ first.

Check the envelope at every cut of each order, compare the deficit to direct simulation and replay both original simulators. Check named target ownership, protected and sealed occurrences, resource reuse, R2 and selector bitmaps separately. For basis substitutions, replay the archived selector check on introduced services and also apply the common selector test to the whole word. For the extension use a single listed selector for all fixed and decoded services. Allow one further archived supplier node from the same demand, excluding node IDs already used. Enumerate all insertions and permutations for admitted words.

| Source panel | Trials | Original orders | Within upper capacities ignoring supply | Added-node choices tried / admitted | Extended orders |
|---|---:|---:|---:|---:|---:|
| Basis | 8 | 192 | 96 | 32 / 0 | 0 |
| Direct | 12 | 24 | 14 | 8 / 8 | 48 |
| Selector | 70 | 162 | 80 | 53 / 45 | 384 |

**None of the 810 orders has enough initial stock.** The original incomparable example survives. Trial `dc56932e42ebae4…` can lack either of two different pairs of signed ports. Supplying each order's deficit hypothetically gives 238 duplicate-free initial column sets, of which only 39 permit collision-free execution. These are simulation controls only. No added port is credited. The trial archive lists permutations relative to each original trial's ordered node IDs. This is a bounded test on literal words. Service eligibility does not authorize an arbitrary substitution elsewhere.

## Two-leg marks

[Enumeration and decision trees](twentytwo/marks.py) · [Recipes, prices and decoders](../artifacts/campaign22/marks.json) · [Prior criterion](campaign5.md#1-recovering-a-minimum-from-two-leg-marks)

Take all 33 and 58 permutation representatives of the $2\times3\to4$ and $2\times4\to3$ families. Use the independent [subset rank oracle](rectangular.cpp) for the minimum rank and number of bases. Recover every minimum by quotient spaces and replay signs separately. There are **2,899** binary minima and **2,875** admit signs.

Here is the observation model. The hidden object is a binary minimum. On the four-dimensional cut each companion is a two-leg rank-one matrix. Its mask uses the cyclic order of the other legs. The full companion set identifies a minimum by independence. Sort distinct masks numerically. Query whether one companion belongs to the hidden minimum. To bound the tree search, expose all bits outside a circular window of ten companions, starting at indices $0,10,20$ when present. For fewer than ten companions query the whole list with no outside information. These are conditional depths. The 1,384 starting families across operations and windows overlap.

A replacement must contain the hidden companions with **odd support size**. This rule retains the marks whose pairing against all ones is nonzero modulo two. All replacement candidates come from the original full minimum list. A feasible recipe has an exact integer signing. Charge independent sums for each factor and each active output. The cost is total support minus twice the rank minus the number of active outputs. With no feasible choice return a separate failure symbol.

For each hidden state assign its set of acceptable outputs. Stop when the intersection over all remaining states is nonempty. Otherwise minimize one plus the larger child depth over all splitting questions. Every legal first question occurs in this recurrence, proving optimality. Replay the selected leaf output on all compatible states. The archive stores depths for every family and one complete set of trees per menu, including a largest price-to-witness gap. Leaves contain the lowest set bit index of the common output mask. Price codes are shifted by one.

| Output requested | Families needing a question | Maximum depth |
|---|---:|---:|
| Identity of the complete minimum | 1,007 | 8 |
| Existence of a signed replacement | 0 | 0 |
| Its cheapest price | 257 | 2 |
| Any common signed replacement | 36 | 3 |
| A common cheapest replacement | 263 | 3 |
| Signability with all original marks compulsory | 53 | 3 |

Nine families require more questions for the cheapest witness than for the price. At tensor mask 1,118,792 in the first shape, the complete panel of 68 minima has depths $(8,0,1,3,3,0)$ without prior bits. At 1,122,849 the ten minima have depths $(4,0,0,2,2,0)$. These give small controls for price recovery and for the distinction between individual feasibility and simultaneous choice.

## Signed Pascal grafts and sharp transverse order

[Jet and word checks](twentytwo/pascal.py) · [Ranks and counterexamples](../artifacts/campaign22/pascal.json) · [IV-B grafts](campaign4b.md#2-composition-before-and-after-the-pascal-fold)

Let $B_i^{(s)}$ be the folded input substituted for letter $i$ at slot $s$. Sum over one changed slot, with signs incorporated into $B$. For arity and alphabet size at least two, the result factors through the commutative fold on every outer input exactly when
$$
 B_i^{(s)}=B_i+x_i H_s
$$
for polynomials $H_s$ common to the letters. Compare words exchanging $i,j$ at $s,t$. All unaffected terms cancel. After cancelling a common monomial, equality requires
$(B_i^{(s)}-B_i^{(t)})x_j=(B_j^{(s)}-B_j^{(t)})x_i$.
Comparing terms without $x_i$ shows divisibility by $x_i$. The quotients are equal by cancellation of $x_ix_j$. Take a reference slot $t$. Conversely the operation is $\sum_i B_i\partial_i Q+(\sum_s H_s)Q$ on the folded polynomial $Q$. This argument works with repeated labels and zero divisors. Keeping just one slot recovers the earlier radial condition.

The five panels at arities 2 through 5 use coordinate squares at every slot, only the first slot, every slot with alternating radial corrections, alternating signed squares, and one radial graft. On the 243 ternary words of length five the second and fourth give 145 and 132 disagreements with the first word of the same content. The fourth vanishes as an obstruction modulo two. The other three descend integrally. Rebuilding [V's split product](campaign5.md#3-a-sign-ambiguity-on-an-actual-product) reproduces six entries of magnitude two invisible to the square and constant first variation. One coordinate-square graft sees all six. The top-cycle example retains zero boundary while revealing a previously invisible polynomial.

**Sharp transverse order.** Within content $\mu$ of total length $d$, recovering all ordered coefficients requires and suffices to observe through order
$$
 r=d-\max_i\mu_i .
$$
A jet of order $j$ marks any $j$ distinct named slots, one independent variation per slot, retaining the letter at each marked slot and the commutative monomial on the rest. To isolate a word mark every slot except those of one most frequent letter. Its remaining monomial forces the word exactly.

For necessity place each letter in the first $\mu_i$ columns, once per column. Flatten columns to consecutive ordered slots. Independently alternate the letters within each column and multiply the signs. This nonzero ordered input has coefficients $\pm1$. With fewer than $r$ marks some column has two unmarked slots. Swapping them pairs all contributions with opposite signs in the same observation. This works over every nonzero commutative ring, including characteristic two. Over the whole $k$-letter alphabet the sharp order is $d-\lceil d/k\rceil$. The tests check all 52 ternary contents of lengths 2 through 5, kernel cancellation over the integers and independent binary ranks. These jets have separate slot addresses. A derivative using the same direction in every slot can lose those addresses.

## Signed currents and fresh copies

[Price and block search](twentytwo/chiral.py) · [Optimal prices and probe paths](../artifacts/campaign22/chiral.json) · [Cubic bound](campaign22_pilot.md#5-smaller-prices-and-the-value-of-resetting-a-current)

For $m$ labels the initial coefficient is $(w_i-w_j)2^{k-2}3^{m-k}$ on an ordered pair in a support of size $k$. At fixed full support all positive differences must be distinct to identify the pair. To identify both pair and size immediately, exclude also ratios $(3/2)^h$ of two positive differences for $1\le h\le m-2$. These exclusions are necessary and sufficient since every support size from two to $m$ occurs for every pair. Translate the least price to one and sort. Search increasing span with endpoints fixed. During insertion, reject a difference forbidden by any earlier difference. Completeness follows because every exclusion persists on adding points.

| Labels | Minimum span for distinct differences | Minimum span for immediate pair and size | Fresh fixed blocks / labels attached | Fresh adaptive worst depth | Evolving fixed / adaptive |
|---:|---:|---:|---:|---:|---:|
| 3 | 3 | 4 | 0 / 0 | 0 | 0 / 0 |
| 4 | 6 | 8 | 2 / 4 | 1 | 3 / 1 |
| 5 | 11 | 16 | 3 / 5 | 2 | 4 / 2 |
| 6 | 17 | 25 | 4 / 7 | 3 | 5 / 3 |
| 7 | 25 | 41 | 4 / 11 | 3 | 6 / 4 |

For the last three columns use the immediate identification prices. On a fresh copy a right block $S$ gives the missing count $|S\setminus D|$ from the ratio $(2/3)^{|S\setminus D|}$. Equal-size alternatives with a common pair differ by exchanging two disjoint equal-cardinality sets leaving at least two labels outside. Conversely every such exchange occurs. A fixed block must split at least one count for every exchange. Search block families by size and then total attached labels. Complementing a block is free for discrimination given the known support size. Permute a smallest block to the initial segment. For $m\ge4$ distinct singleton incidence columns are necessary, giving the starting bound $\lceil\log_2 m\rceil$. For adaptive probes remove the known pair and condition on the number missing. At each depth cap minimize the maximum total labels on a path by trying every splitting block and every possible returned count. The first feasible cap gives minimum worst depth.

**Delayed identification can reduce the price span.** Allow the initial reading to mix different support sizes and insist on attaining both optimal singleton depths. The least spans for three through seven labels become **4, 8, 14, 24, 37**. At seven labels $(1,2,5,12,21,33,38)$ suffices. Distinct positive differences remain necessary because no attachment distinguishes equal-gap pairs on full support. They also imply that a support and its initial reading determine its ordered pair. For each candidate price list passing this test, group supports by the initial value and test the singleton decision tree at depth $m-3$ in every group. For $m\ge4$ a fixed schedule of size $m-1$ works precisely if some label is never the entire symmetric difference of two supports in one group. For three labels the adaptive zero-depth condition already settles both. A nonzero initial value and a singleton ratio give exactly the membership bit. For adaptation, a known pair with one unknown missing label already forces $m-3$ singleton queries. A fixed list chosen before the pair is known cannot omit two labels, since a disjoint pair leaves them exchangeable. This proves sharpness of the tested depth targets, and the increasing-span enumeration supplies the price lower bounds.

At seven labels prices $(1,2,14,17,31,36,42)$ use six bits each. Masks $(3,13,21,38)$ with three resets separate all 1,344 nonzero states. Keeping one evolving copy gives **1,036** distinct answer sequences with the same masks. The largest total answer lengths, including the initial value and one sign bit per result, are 70 bits for fresh fixed blocks and 95 for the fixed evolving singleton control. Adaptive fresh paths need at most two resets and six attachments. Evolving copies see a label only on first appearance, giving the [earlier sharp lower bounds](campaign22_pilot.md#5-smaller-prices-and-the-value-of-resetting-a-current). These minima concern distinct objectives. There is no common price assigned to a reset, a digit and an attachment.

The five-label direct computation checks 26,375 records with both signs and repeated slots. Independent matrix units check 360 disjoint contractions, 72 with both brackets live, and 360 overlapping Jacobi triples.

## Recoding a tree under a signed permutation

[Target code](twentytwo/targets.py) · [Maps, paths and proposals](../artifacts/campaign22/targets.json) · [XX tree witnesses](../artifacts/campaign20/trees.json)

Use the 32 archived placements, coordinate reversal and one shuffled permutation per placement, with common sign masks from seed 2216. Normalize complements at leaf 15. For each permutation transport the entire input tree and its actual execution edges. The signed root travels with the inputs. Subtract its mask by XOR before deciding legality. Replay every move on doubled sign-vector coefficients and restore the overall sign after each complement. This preserves the witness by graph isomorphism. The tests do not identify winners across different trees on fixed labelled leaves.

Each of the 156,800 conditional third targets round-trips both codes. The 12-bit index changes 153,620 times. Keeping the original signed vector also requires its complement bit, which was set in 76,300 cases. **All 64 rank recodings violate affineness** on the valid code domain. The images of zero and the twelve unit indices force an affine candidate. In the first case its value at 3 is 4, while the actual value is 15. By contrast each parity recoding is an invertible linear map of dimension 13. Permutation preserves even parity on both transported octets, and the common sign mask disappears from relative displacements. The 13 columns cost 169 bits per prepared map and applying them took 929,600 XORs of 13-bit words in total when combining selected columns. A fully stored rank table would take $2450\cdot12$ bits and one indexed read per target. The measured loops also perform decoding and checks, so their times do not measure those two primitive costs.

For the reverse transfer, take the actual [XXI compiler program](../artifacts/campaign21/compiler.json). Restrict transported signed clade sums to the nine coordinates of each input stage. Identify equal demands up to sign. Permit one paid reusable subform per stage. A size-$s$ subform shared by $c$ distinct demands saves $(s-1)(c-1)$ additions when every use agrees on the subform up to sign. Reconstruct the signed input forms and check all 729 tensor coefficients. Among 128 stage tests, the clades used for execution moves give four positive cases and six additions saved in aggregate. The entire setup tree gives 24 positive cases and 42 saved. In four rewired placements the tree reaches the unrestricted single-subform optimum on both sides, saving two per side against independent demand prices 26 and 22. These are separate presentations of one problem. Summed savings are a comparison statistic.

## Moving Walsh requests

[Dynamic index](twentytwo/boxes.py) · [All windows and winners](../artifacts/campaign22/boxes.json) · [Times](../artifacts/campaign22/boxes-seconds.json)

Use first, middle and last archived [XXI fifteen-slot masks](../artifacts/campaign21/matrix.json) on each of four original hosts. Slide nine consecutive selected terms in slot order. Also slide over the 27 products decoded from the XXI signed compiler. Each step regenerates [VI's requests](six/boxes.py) from scratch. The 103 windows give 652,297 box requests. A frozen first list misses requests on **all 90 updates**, including the winning box in 35. A cold plan and the incremental plan both split in fixed axis order. The latter rebuilds the needed dependency set, removes departed boxes, adds new cell incidences and invalidates every surviving cached transform incident to a changed cell. Every untouched value depends exclusively on unchanged cells. Recompute lazily. Verify every coefficient by direct signed summation.

For a maximum alone store the absolute input sum as a bound and try the previous winner first when legal. Ties use lexicographic box order and then lowest coefficient index. Replay the signed maximizing tensor against the actual weight array. A fixed list only controls values on surviving requests.

| Task | Cold additions | Incremental additions | Index entries inserted / erased | Dirty survivors |
|---|---:|---:|---:|---:|
| All outputs | 4,908,510 | 2,510,712 | 2,014,309 / 1,480,238 | 87,064 |
| Maximum only | 3,378,845 | 1,828,658 | 1,732,110 / 1,301,869 | 63,896 |

Separate butterflies require 10,964,890 additions. The two indexes each compare 65,610 weight entries. The full one visits 2,533,933 dependency calls, including repeated calls. Full incremental updates and arithmetic took 10.02 seconds versus 15.43 for cold construction plus 1.31 for replay. The maximum index transforms 259 boxes versus 640 cold, yet spends 3.42 seconds versus 1.00 cold. These are one-run host timings, excluding the common 2.36 seconds of request generation and independent checks.

## Exact source graphs and EML costs

[Schedules](twentytwo/eml.py) · [Operation and storage records](../artifacts/campaign22/eml.json) · [Source times](../artifacts/campaign22/eml-seconds.json)

Use the frozen sixteen constants per degree from XXI at inputs 1104 through 1135. Compute each output alone, share the nonconstant part, or keep forward differences. Charge the first $d+1$ evaluations and difference initialization to the last method. For the exact eight-point Walsh program use 32 input rows, updating $k$ consecutive cyclic entries at each step from position $3i\bmod 8$. Independent dot products compete with [VI's scaled witness](six/walsh.py) and a state update. For each changed coordinate compute its difference and add or subtract it at all eight outputs. Charge the shared witness once to initialize and store eight old inputs and eight outputs.

| Batch | Direct source / EML | Shared source / EML | Stateful source / EML |
|---|---:|---:|---:|
| Quartic | 2,048 / 82,432 | 608 / 7,072 | 661 / 4,368 |
| Quintic | 2,560 / 119,296 | 640 / 9,376 | 706 / 5,368 |
| Walsh $k=1$ | 1,792 / 30,464 | 896 / 27,424 | 307 / 4,568 |
| Walsh $k=2$ | Same | Same | 586 / 8,279 |
| Walsh $k=4$ | Same | Same | 1,144 / 15,711 |
| Walsh $k=8$ | Same | Same | 2,260 / 30,555 |

Four edits reverse the arithmetic and symbolic rankings. The shared Walsh graph pays 288 scale operations over the stream and the stateful one pays nine. In the four-edit case the stateful graph needs 17 live source slots and 25 symbolic slots per call, plus the 16 persistent host registers reported separately. Count loads, release a temporary after the last use, and hold each call's outputs through return. Arithmetic uses exact integers and fractions. EML counts the [symbolic real lowering](eml.py). No floating-point EML values are evaluated or accuracy inferred. Timings are medians of five source runs with graph construction and the direct oracle excluded.

## Common marked jets at three

[Jet and Witt code](twentytwo/jets.py) · [Intertwiners, profiles and arithmetic checks](../artifacts/campaign22/jets.json) · [Earlier counterexample](../poly_complex_atg_global.md#5-a-first-jet-separates-two-extensions)

For $x=T^h-3$, $h=1,3,9$, take the upper triangular presentation with diagonal $x^d,(x-3)^d$ and off-diagonal constant $u$. Fix both endpoints as in [IV](campaign4.md#1-which-marked-transformations-survive-reduction). The smallest exponent clearing the constant on the truncation $x^r=0$, $1\le r\le d$, is
$$
 E(d,r)=\max_{0\le j<r}\left(d+j-v_3\binom{d+j-1}{j}\right).
$$
Indeed, the unique rational multiplier of $(x-3)^d$ giving 1 on this quotient is the truncated series with coefficient $(-1)^d3^{-d-j}\binom{d+j-1}{j}$. Its denominators prove necessity and sufficiency at three. At $r=d$ the remaining terms are multiples of $x^d$. Thus $3^E=a x^d+b(x-3)^d$ supplies the two triangular shears with upper entries $b,-a$. This pair of polynomial maps works before taking any smaller truncation. Pullback $T\mapsto T^3$ preserves $x$ and takes basis $T^j x^i$ to $T^{3j}x^i$. We check both maps on the reduced bases including this transition. The size of the marked parameter set is $3^{E(d,d)}$ for constants in $\mathbb Z_3$.

| Power | Clearing exponents for successive truncations | Complete nonzero local Smith exponents at $u=0$ per tower block |
|---:|---|---|
| 2 | 2, 3 | 1, 3 |
| 3 | 3, 3, 4 | 2, 3, 4 |
| 4 | 4, 5, 6, 7 | 1, 3, 5, 7 |
| 5 | 5, 6, 6, 8, 9 | 1, 3, 5, 7, 9 |

The fifth-power test passes directly from six to eight. In particular $0$ and $3^8$ agree through truncation four and differ at five. At each scalar point in $\mathbb Z_3$ one of $x,x-3$ has valuation at most one, so even $3^d$ can be removed pointwise. The code checks every scalar $x$ modulo $3^{E(d,d)+1}$ and every jet profile in the table by local pivoting, with independent endpoint checks by minors. Stacking $uI$ with multiplication by $(x-3)^d$ caps every exponent at $v_3(u)$. The scale by two identifies $u=1$ and $2$ if the first end may change. It fails the marked test.

**Witt translations.** Differentiate the integral equations for addition in the second argument at zero before reduction. If $D_i$ extracts the variation of slot $i$, the $j$th ghost equation gives
$$
 D_i X_j=\mathbf1_{i=j}-\sum_{a<j}X_a^{3^{j-a}-1}D_i X_a .
$$
Each term on the differentiated left has the factor $3^j$, and the right has $3^j\mathbf1_{i=j}$. Cancel integrally. This evaluates the translation jets through lengths five and six with 31 and 63 total monomials, including the unit entries. Compare full symbolic addition through length four, verify truncation and test $D_i^3=D_{i+1}$ on every generator, taking the last derivative to zero. This computes first translations without expanding the full fifth and sixth addition polynomials.

For a separate arithmetic check use the balanced digits $-1,0,1$, whose odd powers preserve them. Solve ghost equations successively for addition and multiplication. Keeping coordinate $j$ modulo $3^{s-j}$ preserves its weighted ghost contribution modulo $3^s$. At $s=6$ all 531,441 ordered input pairs agree with integer arithmetic. Replacing just the final occurrence of $x$ in $(x+y)x$ by $x+3^{s-1}$ alters the answer exactly when $3\nmid x+y$. This changes 354,294 outputs at length six while preserving their reductions. Using one shared lift agrees with the distributive expansion throughout.

## A pair chosen before the reading

[Flag experiment](twentytwo/packing.py) · [All scores, cuts and moment checks](../artifacts/campaign22/packing.json) · [Source method and its hypotheses](campaign22_research.md#2-a-small-increment-for-one-difference-versus-a-large-increment-for-every-difference)

For a decreasing list of three binary subspaces $A_1,A_2,A_3$ in dimension $n$, assign score equal to the number of cuts containing a coordinate in an adapted basis. Two flags admit a common adapted basis by successively complementing the smaller intersections in each intersection. The score pairing multiplied by $n$ is $\sum_{i,j}\dim(A_i\cap B_j)$. Use the squared distance numerator
$$
 D(A,B)=\sum_{i=1}^3(2i-1)(\dim A_i+\dim B_i)
   -2\sum_{i,j=1}^3\dim(A_i\cap B_j).
$$
The diagonal pairing follows by nesting. The tests independently recover the ordinary squared score differences on coordinate flags. For the three lines in a plane the one-cut indicators would each have mean $1/2$ and be pairwise disjoint. They cannot live on one probability space.

For each context $h$ and revealed reading $b$, score an ordered pair $(i,j)$ by $D(A_{i,h},B_{j,h,b})$. The first flag stays fixed, including in the before/after increment
$X=D(A_{i,h},A_{j,h})-D(A_{i,h},B_{j,h,b})$.
Choose a pair under three information rules. The fully informed rule chooses separately after seeing $h,b$. The second chooses once per $h$ before seeing $b$. The third commits once for all weighted readings. For each choice minimize exactly over the same list of pairs. Scores below are weighted sums of integer numerators. Divide by $n$ times the total weight for normalized mean squares.

**Parity panels.** At every one of the ten X centres use each ordered pair of distinct bases among $(2,4,8,10,12,16)$. The three cuts are liftable parities modulo $2,4,8$. Add context $h\in(3,5,6,7,9,11)$ to each base and reveal a further chart $b\in(13,14,15,18,20,25)$ on the second flag. Give each branch the number of observed rows of $h$ as weight. Store the cuts by annihilators and compare two independent elimination routines. In the control, intersect the individual parity spaces in place of solving the stacked lift. Across ten centres, seven have a strict gap between the informed and common optimum for the true lifts. Two also have a strict gap between choosing per context and choosing once.

At 3,085,553 the dimension is 46 and the total weight is 276. **The projection control changes the unique optimal ordered pair.**

| Rule | Informed | Per context | One pair | Cost of $(2,4)$ | Cost of $(4,16)$ |
|---|---:|---:|---:|---:|---:|
| One lift for all rows of a cut | 16,997 | 17,281 | 17,347 | 17,347 | 18,043 |
| Intersect individual parity spaces | 17,091 | 17,649 | 18,171 | 18,315 | 18,171 |

On the true flags the wrong pair costs 696 extra numerator units. This changes a decision even though both constructions use the same integer observations. The other nine centres share at least one common optimal pair across the two constructions.

**Unequal overlap panels.** Use every directed unequal-dimensional edge in each of the two X examples. Work in the original 64 coordinates. Let $A_i$ be the derivative annihilator, $A_h$ any 18-dimensional context and $K$ the named reading kernel. Start from the cuts $A_i,A_i\cap A_h,A_i\cap A_h\cap K$. Reveal one of the [XI](eleven/transport.py) and [XII](twelve/transport.py) right-inverse frames at the common fixed projection. On the second flag replace $A_h$ by its selected 17-dimensional subspace. Weight by incident edge count at $h$. In trial 2 the informed, per-context and common scores are 816, 816, 912. In trial 9 they are 676, 728, 784. Both have total weight 32. The committed pairs are respectively $(0,1)$ and $(2,0)$ in the original presentation ordering.

The two trials give the same distribution of raw increments for the chosen pair. Values $-4,0,8$ have weights $16,4,12$. For independent draws the exponential moment of the sum at scale $\log2$ is $(3077/32)^2$. Repeating a shared draw gives $12582977/512$, strictly larger by the variance of $2^X$. The normalized contribution to twice the finite digit increment with $r$ equally likely reveals is $\log r+X/n$.

These finite constructions supply a fixed first flag, simultaneous comparisons in each pair, and exact finite moments for two explicit block laws. The first flag is a chosen reference. We have no construction of the manuscript's common mean on sections, uniform exponential bound on joins over arbitrary copies, or geometric translation law. The block calculation tests dependence of scalar readings. No conclusion about the finiteness theorem follows.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Common lifts and plan selection.** At 3,085,553 the pair selected by separately projected flags pays 696 extra on the actual task. The next test should identify a smallest addressed RDIC witness that preserves the winning pair across all single deletions. In the reverse direction, use the nearest rival's price gap to select which lost row to restore first. Check each order against complete repricing.
2. **Pascal jets and current probes.** A fixed content gives the sharp number of independently marked slots. Fresh attachments measure subset counts. Find the smallest count code recovering ordered coefficients when independent slot marks are expensive. In the reverse direction, use the alternating-column obstruction to test whether a proposed inexpensive current observation merges two distinct grafts.
3. **Stock and dynamic Walsh evaluation.** A signed stock excursion describes exactly which orders fit the column bounds. Use the same prefix accounting to schedule acquired matrix subforms with a live-slot cap. Then feed the observed cost of building and invalidating their addresses back into the planner. Compare the chosen witness and elapsed work with cold reconstruction and full signed replay.
4. **Transverse precision and common frames.** The gap from six to eight in the fifth-power extension suggests searching for consecutive skipped precision levels. Use the explicit binomial threshold to predict skips, then challenge the prediction on parameters with more than one coefficient, where cancellation changes the denominator test. Carry the same intertwining maps through every reduction.

## Reproduction

Run from the root with Python and the C++17 toolchain used for the rectangular subset oracle. Each deterministic report is separate from the machine timings.

~~~sh
out=$(mktemp -d)
for panel in stock marks pascal chiral eml boxes targets jets packing
do
    python -B -m composition.campaign22 "$panel" --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    cmp "$out/$panel.json" "artifacts/campaign22/$panel.json" || exit 1
done
python -B -m unittest -v test_composition22_history
~~~
