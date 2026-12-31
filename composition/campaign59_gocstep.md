# LIX · What a second visit buys

[Predictions and repricing](fiftynine/gocstep.md) · [Geometry of Context](context/README.md) · [Independent replay tests](../test_composition59_gocstep.py)

This report follows a purchase through several different experiments. First carry the purchased products across a change of chamber. Then carry a paid instruction through two different orders. Finally ask which earlier observations are necessary when only a future answer is charged. The retained object differs in each calculation. The prices below specify whether the receiver has a span, a named product, a terminal value or an admissible script.

## Retaining the products changes the Coxeter experiment

[Previous chambers](context/coxeter.md) · [Exact purchases and readouts](fiftynine/gocstep.py) · [Walks, phases and decoders](../artifacts/campaign59/gocstep.json)

Use the original seven products on $A V^{-1},V B W^{-1}$. A step multiplies $V$ on the right by a simple reflection. Keep the two original Cartan and signed permutation examples at orders three and four. At orders five and six take
\[
 S=\begin{pmatrix}-1&x\\0&1\end{pmatrix},\qquad T=\begin{pmatrix}1&0\\x&-1\end{pmatrix}
\]
with $x=(1+\sqrt5)/2,\sqrt3$ respectively. The two alternating words of length $m$ end at the same matrix. There are $2m$ distinct chambers. Cover one $W=V_*J^{-1}$ for every projective class, a shear of seven units, $I$ and the earlier unit shear. The seven-unit shear is a control with no isolated discount. Prices permit linear readout of purchased products, including at a checkpoint requesting the transpose on the original inputs. Other previous outputs do not substitute for the product list.

### Quotes available by a deadline

For a fresh purchase the transpose surcharge is three at the marked projective class and four elsewhere. Give the observer the long route's direct quotes through step $t$ and the first short step. Require a report on short steps $2,\ldots,j$ with $2\le j<m$. The worst-case smallest message alphabet is
\[
 N(m,j,t)=
 \begin{cases}
 j &m\ \text{odd},\\
 \max(1,\min(j,m-1-t)) &m\ \text{even}.
 \end{cases}
\]
Indeed, if all disclosed prices are four, there is one possibility for no discount and one for each hidden date whose class has not been quoted. A revealed discount identifies its class. Only even orders have antipodes, and the long antipode of short step $k$ is at $m-k$. Each remaining class and the empty case occurs in the panel. This gives five messages at $m=6,j=5,t=0$, dropping one per long quote through $t=4$. At $m=5,j=4$ all four messages remain necessary even after the whole long route. The test on every deadline counts actual profile collisions. A fixed-length binary report costs $\lceil\log_2 N\rceil$ bits.

### A bound for any number of visits

Write a product coefficient as $Z_{i\alpha,\beta j}$ pairing $A_{i\alpha}$ with $B'_{\beta j}$, $B'=B W^{-1}$. Trace the two exterior positions to get the matrix $L_{\alpha\beta}=\sum_i Z_{i\alpha,\beta i}$. For each of the seven standard products this matrix is scalar. This follows by inserting their two linear forms. For example the trace-times-trace purchase gives $I$. At $V$ this matrix changes by left and right inverse basis changes, so remains scalar. Every retained span lies in a fixed **thirteen-dimensional space**, the kernel after reducing $L$ modulo the scalar matrices.

The correction from $AB$ to $AB^T$ spans the four products of the entries of $A$ with $B_{12}-B_{21}$. The latter functional of $B'$ has coefficient matrix $\left(\begin{smallmatrix}W_{12}&W_{22}\\-W_{11}&-W_{21}\end{smallmatrix}\right)$, invertible for every frame. Thus tracing those four products gives all four inner coordinates. Three remain independent modulo scalars. **No amount of reuse in these installations can lower the transpose surcharge below three.** When the retained rank reaches thirteen, every invertible $W$ has price three, since each independent complement can be purchased as one of the four actual correction products. This gives a frame-independent stopping test. A route can also acquire the discount earlier.

The entries below count distinct products up to proportionality and the rank of their cumulative span. They hold for either route in these bases. The truncated test keeps only start, first $T$ step and final chamber. It omits purchases at the skipped chambers.

| $m$ | Physical products through final step | Ranks through final step | Truncated final count and rank |
|---:|---|---|---|
| 3 | 7, 12, 17, 20 | 7, 9, 11, 12 | 17, 11 |
| 4 | 7, 12, 17, 22, 22 | 7, 9, 11, 11, 11 | 12, 9 |
| 5 | 7, 14, 19, 22, 25, 28 | 7, 10, 12, 12, 13, 13 | 19, 12 |
| 6 | 7, 14, 21, 28, 35, 42, 42 | 7, 10, 13, 13, 13, 13, 13 | 14, 10 |

The archive gives the actual pivot slots at each step. With a price of one per simple move add the step index to either cumulative bill. The final move cost remains $m$ if the skipped steps must be traversed to reach the final frame. A restart policy buys seven at every charged chamber. With only proportional reuse use the second column. With full linear reuse use the third, since any new dimension requires a new scalar purchase and the selected pivots attain the bound. Add the separate transpose price once at the requested stop.

For $W=I$ at order three, neither gallery has any fresh discount. Both retained surcharges are $4,4,4,3$, while the truncated path reads $4,4,4$. In the linear model the uncontracted final visit costs $12+3=15$, the truncated one $11+4=15$. The seemingly valuable discount alone predicts the wrong saving. At order six **the second step** already forces a surcharge of three for every $W$ on either full gallery. The six-element example at order three could not have predicted that stopping date from the parity law. At order five the same conclusion follows from step four on. The direct computation checks the coefficient identities on every pair of input basis units. The rank calculation uses the invertible change to $B'$ on the whole route, followed by exact elimination over the indicated quadratic fields.

### Stability under a genuine metric change

Take $R=ST$ at order three, $D=I+2R$, $E$ the swap matrix, and $Y=D+tE$. This is the positively oriented turn generator multiplied by $\sqrt{\det G_t}$ for
\[
 G_t=\begin{pmatrix}2+t&-1\\-1&2-t\end{pmatrix}.
\]
Demand $AB$ and the four output entries for every $A h Y h^{-1} B$ in the six chambers. Keep the original seven. Charge absolute Euclidean error at most $10^{-3}$ per row of sixteen coefficient entries and gain (sum of absolute readout coefficients) at most 100. This uses the displayed scaled generator. Rescaling the requested answer would change the tolerance.

| $t$ | Exact cost | Cost at the specified tolerance | Largest squared error of the original Cartan readout |
|---:|---:|---:|---:|
| 0 | 11 | 11 | 0 |
| $1/65536$ | 16 | 11 | $3/4294967296$ |
| $1/16$ | 16 | 16 | $3/256$ |

To check the first lower bound, take the four coordinates $A_{12}B_{1j},A_{21}B_{2j}$ for $j=1,2$. Every standard purchase vanishes in those coordinates. The four rows for $Y$ restrict to a permuted diagonal with least magnitude $2-t$. Any rank-three replacement has total Frobenius error at least that much, by testing a unit kernel vector. The allowed total is at most $2/1000$. For attainment use the [two orientations](context/coxeter.md#a-completion-by-the-coxeter-element-itself) in the archive. They reconstruct $D$ exactly and the largest gain is twelve. The wrong Euclidean four slots give only ranks ten and nine. Applying the same decoder with the sign of each chamber gives worst squared error $3t^2$.

For positive $t$ in the table, $I$ and the three rotation conjugates form a basis. Their inverse coefficient rows $C_k$ are archived. Thus exact answers span all sixteen coordinates. To see the stable obstruction, read $AB$ exactly from the retained products regardless of the proposed approximation. Form each coordinate product by the inverse coefficients. The squared Frobenius error on the resulting identity matrix is at most
\[
 10^{-6}\,4\sum_k\left(\sum_{j=1}^3 |C_{kj}|\right)^2 .
\]
At $1/16$ the factor before $10^{-6}$ is $149770/81$. The error is below one, impossible at rank fifteen. Adding the nine listed coordinate purchases gives exact readout and gain at most $235/16$. This transfers the [decoder gain issue](campaign59_gain.md) back to the chamber test. The [final threshold](#the-exact-last-threshold-for-the-perturbed-metric) can be determined analytically.

### Multiplication and the held half-turn

The [normalization question](context/liu-local.md#c-ask-whether-a-change-of-normalization-preserves-multiplication) has an explicit physical check. The ordinary and inner quarter-turn readouts on **77 installed products** are reconstructed on all 256 monomial pairs. The negative readouts supply the other two rotations. For a normalized phase $i^{e_x}$, all 64 choices are tested against the sixteen ordered rotation products, literal reflection and the reserved half-turn. The products here are compositions of middle matrices, with each resulting action decoded on the original inputs.

To equalize opposite inputs one needs $e_{-x}-e_x=2x\bmod 4$. Separate real signs preserving the half-turn admit $(0,0,0,2)$ or $(0,2,0,0)$. Both fail six ordered products, already $(1,2)$. The multiplicative choices are exactly $(0,1,2,3)$ and $(0,3,2,1)$. Both turn the marked $-I$ into $I$ and both fail extension to linear reflection, which would require $e_1=e_3$. Thus a multiplicative rotation table alone cannot also be a literal marked table. A client demanding both at one address needs a distinguishing bit between the two requested signs. Given the ordinary output, restoring the marked client costs one shared coefficient $-1$ and zero product slots. If the mark is hardcoded the distinguishing bit need not be transmitted. No extra scalar supplies a character with all three properties. This is a finite test of the normalization method. No claim about categorical equivalence is used.


## A physical square and a higher arity

[All nine executions](fiftynine/gocsteporders.py) · [Prices and antichains](../artifacts/campaign59/gocsteporders.json) · [Minimum and classifier for 506](campaign59_swaps.md) · [Encoded responses](campaign59_decisions.md)

For each of the nine selections choose the earlier nearest optimum, placing 702 before 690 at span zero, or moving 676 past 678 and swapping 701 with 702 at span eighteen. The others already meet the minimum. Bring 97 left to immediately after 92, and 116 right to immediately before 121, preserving the other labels. Both pairs now lie at the same two independent positions, zero-based 56 and 84, on all nine words. Write $a,b$ for their reversal bits. With the entire signed multiset retained and the fixed calls retimed after every choice, the visible base prices are
\[
  p(a,b)=p+a+b-ab,\qquad
  p=163,163,160,159,159,146,146,141,139.
\]

Each script is independently legal at the actual inventory bound. The two local windows return to precisely the original forced-call index, stock and debts. Outside those windows every full state is identical. In computing price the checker tries every equal-state interval avoiding a third axis and the forbidden boundaries, minimizing visible occurrences. The independent single-pair payments thus overpredict the joint payment by one. This mixed term is a literal inclusion/exclusion correction to two activations. It does not imply a formula for other occurrences.

Start at $10$ and end at $01$. The two reduced commuting words share the same endpoints and endpoint costs. Require the price at the intermediate stop to be at most $p$. Exactly the path through $00$ passes. At $p+1$ both pass. Thus the endpoints alone cannot classify a client's submitted path. One binary answer is necessary and sufficient on these two words. Under both signed state checks and endpoint pricing the other word can look equally good. This returns the Coxeter calculation to the **boxes** deadline and supplies a control for **compiler**. On the [539 ledger](campaign59_passage.md), deleting DC is a stronger operation, with consequences even without a path-length bound. The comparison with bare interleavings is below.

### Allow two physical products to satisfy one request

Use all 28 earlier binary boards and their actual schedules. Retain the eight combinations of round limit, scratch and live versus occurred. For the named alphabet ask whether a physical product is provided. For the next alphabet allow disjunctions of up to two products. For the final one allow any nonempty disjunction. All requests must be met by the **same** legal schedule. Drop requests that cannot be met individually. On the resulting conflict building sets charge the largest order subset inspected by a summand in an additive observation that descends to the vertex and determines the greedy decision. The [alternating difference proof](context/coxeter.md#4-which-wall-readings-survive-a-polytope-fold) gives the largest minimal conflict as the exact arity.

| Games | Named only | Up to two | Any disjunction |
|---:|---:|---:|---:|
| 206 | 2 | 2 | 2 |
| 6 | 2 | 3 | 3 |
| 8 | 2 | 3 | 4 |
| 4 | 2 | 3 | 5 |

To verify these prices, keep only the inclusion-maximal delivered sets. For each such offer $H$, some requested subset must miss $H$ to witness infeasibility. Intersect these obligations by retaining the inclusion-minimal hitting sets of requests after each new offer. For the full alphabet the count has a closed form. Every request in a minimal conflict needs a private offer rejecting it while accepting every other request. Conversely the complements of all maximal offers form such a conflict whenever there are at least two offers. This proves equality with the number of maximal offers.

For example, case 24, occurred, round one and six slots offers singleton masks $1,2,4,32$ in action coordinates. Requests $6,34,36$ accept two of the last three choices each. Every pair can be answered, the three cannot. All three are needed by an additive observation constrained to the vertex. Unrestricted raw pair comparisons recover the entire order and can be decoded afterwards. They obey a different contract. The controls reconstruct the [75 Pappus designs](context/driver/pappus.md) from the nine forbidden triples. The two descriptions give conflicts $9$ of size three and $72$ of size four versus $9$ each of size six and seven. The triangle with all two-subsets available gives a single conflict of size three.

This arity concerns which subsets a summand can inspect. The independent [timed decision calculation](campaign59_decisions.md) charges messages once a sender can inspect the whole order. Keeping these prices distinct matters even for the three displayed requests.


## Decisions on public supports

[Window code](fiftynine/gocstepbills.py) · [All earlier cells](../artifacts/campaign59/gocstepbills.json) · [Two-transfer and 43/46 controls](campaign58_choices.md#a-criterion-for-bills-inside-a-calendar)

In the earlier fourteen-bit census, **code 13** is the first instance admitting a one-count versus two-count gap on any public support. The smallest support for this instance has five words. A literal binary comparison is permitted at any time. The comparison control may use any binary partition of the rules. Both receive the total for free.

| Word, weight four | Simultaneous | Forward | Reverse |
|---:|---:|---:|---:|
| 23 | 21845 | 21845 | 21845 |
| 27 | 0 | 21845 | 21845 |
| 816 | 0 | 85 | 85 |
| 568 | 0 | 85 | 0 |
| 116 | 0 | 0 | 0 |

Each entry encodes all sixteen flag answers. An arbitrary comparison isolates reverse. For reverse count $[0,4)$, otherwise count $[0,3)$. The two literal partitions isolate simultaneous or forward. Among all 105 intervals, none resolves the pair containing reverse on either branch. None resolves all three. If the count is asked first, an unresolved rule for two words with the same count cannot be rescued by any comparison about the rule alone. Both displayed counts together always work. This gives both prices exactly.

For an exclusion on **all** public supports, write $P_M$ for the response tuple on the set $M$ of rules. For every proposed arbitrary split $I,I^c$ at codes 0 through 12 the archive exhibits a literal split $L,L^c$ such that each of $P_L,P_{L^c}$ is a function of one of $P_I,P_{I^c}$ on the entire universe. Thus the receiver can reuse the appropriate branch of any proposed one-count solution on any subpopulation. Indeed the transfer works at every count budget when the single comparison can occur at an arbitrary node. At each comparison node keep the count prefix unchanged, replace the split and simulate its chosen subtree. No further comparisons are needed on that branch. The terminal response tuple determines the required one by the displayed functional dependence. If a count is asked before comparing, then the comparison cannot resolve a difference for a fixed rule, as above. Totals can select different protocols on different weights. At 13 the same test works once **any** of the five rows is removed. Since these five response tuples exhaust the full universe, four words cannot witness this gap here. Code 162 remains the [smaller three-word witness](campaign58_choices.md#three-words-already-force-an-adaptive-gap) under the earlier transfer shape.

### Several bills

For finite window systems, fix the allowed billed dates and their position in the calendar by a finite-state rule. A transition now carries the displacement window and an allowed price cut, possibly the intersection of several cuts. At a marked unrestricted assignment $y$ retain the inclusion-minimal sets of reachable legal assignments, using only legal endpoints at the start. Propagate a window to $z$ if $z$ passes that date's bill. Update the legal set by image under the same window, intersected with both precedence and that cut. Include the calendar state in the key. Endpoint preservation fails exactly when a reachable legal endpoint in an accepting state is absent from one of its stored sets. Each retained pair has a realizing word. Conversely images and intersections preserve inclusion, so a dropped superset cannot be necessary to witness failure. Finiteness proves termination. Keeping the same cap across several dates amounts to storing its finite equivalence class once.

Separate one-date tests cannot be multiplied. Take three jobs with job zero preceding both others, encoding a placement by the positions of jobs in order. Let $u=(0,1,2)$, $v=(0,2,1)$, $y=(2,1,0)$. Bill one accepts only $u,y$ cheaply, bill two only $v,y$. Each is universally safe by sorting job zero against its two successors in the appropriate order. These projections preserve every legal endpoint and every uniform contiguous window. The checker verifies all windows. From $u$ back to $u$ take a full window, then $[0,1]$ of radius one, then a full window. Repeating $y$ passes both intermediate bills. The only legal choices $u,v$ cannot be joined by the middle window. This comparison uses connected intervals throughout. The older failure on the noncontiguous 43/46 control has different hypotheses. The physical $10$ to $01$ test above prices an actual submitted compiler path.


## Dispatch at every overwrite budget

[Compressed recurrence and physical replays](fiftynine/gocstepbills.py) · [Budgets and horizons](../artifacts/campaign59/gocstepbills.json) · [Detour projection](campaign58_choices.md#detours-versus-an-overwrite)

Minimize the cumulative protected-address count at every physical date of the 58-edit dispatch transfer at cap 1,016. A reset cancels one pending gap, excluding the reset from the dated counts. Allow every shortest physical order and every allocation of up to $k$ resets. The old 1,707 script is optimal at **26 of 31** budgets $0,\ldots,30$. The exact improvements are

| $k$ | Old script | Minimum |
|---:|---:|---:|
| 1 | 1,687 | 1,685 |
| 2 | 1,668 | 1,666 |
| 3 | 1,649 | 1,648 |
| 8 | 1,561 | 1,560 |
| 9 | 1,545 | 1,544 |

At or above thirty the price is 1,316. The old separate peak comparison remains 35 before resets. At cap 1,017 the number of legal triples jumps from two to ten, so the reduction below uses 1,016. The 79-step prefix control at 1,021 has no warnings.

### Why 164 states suffice for the lower bound

Use the [two mandatory releases](campaign57_choices.md#no-longer-dispatch-route-beats-35). The three consecutive pieces have 14, 31 and 14 charged dates including their endpoints, joined by two changes of arm. The diagnostic sets at the two shared boundaries are fixed. Every gap belongs to one piece. On the first and last pieces the extra arm alone supplies up to five unit savings, using five core bits and four single leaves plus four neutral addresses. For $i$ installed, the best possible saving count is zero for $i<5$, then $\min(5,i-4)$. On top of the thirty required boundary addresses the resulting slack leaves at least $30,26,24,18$ immediately critical for $i<5,i=5,i=6,i\ge7$ respectively. All thirty must be protected on the first piece unless individually released. The first-piece bound is the sum of those fourteen entries raised pointwise to $30-k_0$ when $k_0$ resets are spent there. The final piece uses the immediate bound, since activation only decreases the critical set. The archived outer orders attain both bounds.

In the bridge, the twenty common critical addresses have one-deletion losses $1,3,8$ with multiplicities $2,6,12$. Each changing arm has six core addresses, two single leaves and two other leaves sharing an extra saving when both are present. For active counts $(c,u,v)$ on an arm the saving is
\[
 e=\mathbf1_{c=6}(1+u+v+\mathbf1_{v=2}).
\]
The six core losses are $e$ each. The two classes of active leaves lose $1,1+\mathbf1_{v=2}$ respectively with a complete core and zero otherwise. The bridge requires $e+f\ge6$ for incoming and outgoing savings $e,f$. These formulas are checked against the actual term signatures. An address is critical precisely when its loss exceeds slack $e+f-6$.

Keep counts on both arms. This gives 164 feasible vertices, with one addition or removal per step. Allocate the remaining budget among the common addresses and the incoming core and two leaf classes. For a class with $n$ active addresses, $d$ critical and $q$ allocated resets, charge at least $\max(d,n-q)$, since every active address in these classes is required at the end. Charge only the immediate critical count on the outgoing arm. This relaxes the true budget by allowing the chosen identities to change for free and ignoring outgoing gaps. The ten neutral edits contribute at least ten times the smallest visited charge, achievable in the relaxation by a single block. Compute a shortest sum on the count graph with a second layer recording whether the ten copies were inserted. Minimize over all allocations. The archive retains the full literal script at each improvement. Recomputing all active intervals and removing the longest $k$ gaps matches every lower bound exactly. The other budgets attain equality on the prior script. Hence the relaxation certifies the entire frontier.

### Finite lookahead and arbitrary detours

For a path with gaps of lengths $g_i$ and immediate sum $D$, the lookahead-$h$ sum is $D+\sum_i\min(g_i,h)$. Equivalently minimize $P_{\rm path}(k)+hk$ over $k$, where $P_{\rm path}$ is the reset frontier. This identity converts the new table into an exact lookahead optimum on shortest paths. It first reaches 1,707 at $h=22$.

In fact **no longer path improves it for any integer $h\ge0$**. Project an arbitrary path as in LVIII. The two legal release triples force every intermediate installation to contain one of the two, even if some of its addresses are off. At any such date saturating the installation can only reduce the critical set. Checking every legal extra arm on both triples gives at least twelve critical addresses even after saturation. Each projection reset is charged to an old reset or to two distinct omitted edits. Thus a projected sum plus $h$ per reset cannot increase for $h\le24$, since two omitted dates save at least 24. This uses the priced-gap identity before projection, avoiding an assumption that shortening a time interval preserves an alert. The optimum is nondecreasing in $h$ and a 1,707 path always exists, so equality extends to all larger horizons. This conclusion concerns cumulative load. It does not identify a simultaneous minimizer of peak and sum.


## Matrix

[First change and universal split](fiftynine/gocstepmatrix.py) · [All 496 prices and all message masks](../artifacts/campaign59/gocstepmatrix.json) · [Earlier projection](campaign58_rightsets.md#matrix)

### One event, viewed from either endpoint

Return to the [actual 32-block order](campaign57_rightsets.md#restoring-all-intervening-blocks) with **zero** purchases. Swap two positions, restoring all intermediate blocks and both local endpoint scripts. Keep the 496 grid routes as upper bounds except for the verified seven-step detour on positions 20 and 23. The lower bounds allow arbitrary individual instruction paths. They reach the upper prices on **400** pairs. Adding four previously settled adjacent exchanges gives at least **404 of 496** exact answers. The test only retains one left observation at a time.

Write $S_y$ for the three edges of star $y$. At the first private event of left vertex $x$, let $L$ be the union of earlier left stars in event order, $R$ the union of right stars with full-side low markers there. At either endpoint these are read directly from the serial word. Write $A_x$ for the four choices of one private incidence with or without the singleton, $\mu$ for the number of mixed right stars. Define
\[
\begin{aligned}
 \lambda(x,L)&=36+\min_{y\text{ left},\ y\ne x,\ u\in A_x,\ v\in A_y}
 \mu((L\setminus S_y)\triangle u\triangle v),\\
 f(R)&=\min_{u\in A_x}\#(L\triangle R\triangle u),\\
 d(x,L,R)&=34+\min\{f(R),\min_{j\text{ right}} f(R\triangle S_j)\}.
\end{aligned}
\]
If $L$ changes, charge $\lambda$ at both ends. If **either** part changes, charge $d$ at both ends. Maximize with the earlier serial floor. Do this for every $x$.

Here is why. At the first change of $L$, an event of $y$ crosses $x$. The earlier left set apart from these two is exactly $L\setminus S_y$. The [two-cut rounding lemma](campaign56_toruslocks.md#two-ways-of-recording-progress) gives $\lambda$. At the first high right marker at $x$ before this crossing, the other right labels are fixed, since a low label cannot change without a high step. Two high markers together cost at least $18+32$, above every upper bound. The high star costs at least sixteen plus its mixed fee, which for three incidences equals the smaller mismatch with a uniform star. This gives $d$. If instead the first change is a left crossing with no earlier high marker, the uniform labels charge at least $36+f(R)-2$. Indeed the choice of whether to cross an earlier or later $y$ changes at most two of its three marks compared with $L$. This too gives $d$. The adjacent-swap expansion in LVI covers relocations. In applying this argument one follows the *earlier* private event even when its identity swaps with the other private at that vertex. That swap leaves all exterior preceding sets unchanged. Reverse the path for the terminal tests.

There is a useful exact closure *in this relaxation*. Keeping $L$ fixed, adjacent right labels $R,R'$ one star apart have edge cost $34+\min(f(R),f(R'))$. At any fixed cap all nonisolated vertices in the resulting cube belong to one component. To see it, $f$ sums the mismatches on incidences outside $x$ plus one if the two private neighbors of $x$ have equal labels. The singleton at $x$ is free. For each right vertex the outside incidences number two or three. Correcting a strict minority choice decreases the outside charge by at least two and changes the equality penalty by at most one. After these corrections the only free coordinates are ties. Their minimizing choices are connected by steps at the minimum, except possibly for the opposite assignments to two tied private neighbors. They connect through one higher intermediate using two minimum-cost edges. This proves the assertion by descending from each affordable endpoint of an edge. In particular $d$ is the exact threshold for leaving a marker configuration at fixed $L$. A left crossing attaining $\lambda$ admits a uniform label vector realizing its mixed count. There $34+f\le\lambda$, by the same two-mark estimate. Thus combining $d$ with $\lambda$ also gives the exact threshold of **some** first left change in the one-event relaxation allowing any crossing partner. The compatibility of several events remains unpriced.

| Necessary test against the grid bills | Ties |
|---|---:|
| Initial left change | 76 |
| Also reverse left change | 196 |
| Also both marker bills | 400 |

The remaining gaps are one on 79 pairs, two on 13, four on two and five on two. The last four are precisely the already known adjacent right exchanges at positions $(2,3),(5,6),(13,14),(21,22)$. On $(0,12)$ the right observations take 40 to the exact 41. On $(0,18)$ the sequence is $40,43,44$ against 45. Next track two first events with the same intervening right cut there. The one-event test leaves 92 nonadjacent pairs unsettled.

### The unique universal bit on 000

Keep the [51,768 clients and six marginals in frame 27](campaign58_rightsets.md#the-same-bit-at-the-same-price). Give one bit after three instructions, reveal the case completely after five. Keep one final split. At **both** address conventions, for **every** coupling, asking whether **leg five starts at 10 rather than 27** attains the full date-three optimum of **2,645,120**. On a full-support population this binary question is forced up to exchanging its answers. Thus the previous leg-two question works separately on both tested couplings, yet fails as a universal choice. With no bit the costs stay 2,729,136 sorted and 2,771,144 fixed.

For the proof use the marginal completion costs of [LVI](campaign56_earlysplit.md). With no mandatory prefix the only split attaining this bill is index 2. That lower bound adds over clients, so equality requires zero excess over each individual shortest completion. A coupling with all 32 tuples present exists. Put one client on each tuple and fill the remaining marginal counts by matching the six lists in arbitrary order. All residual counts are nonnegative. It therefore suffices and is necessary to cover the full Cartesian product for a universal solution.

Expand just the prefixes with zero excess for every start. With command indices starting at zero there are two common choices up to interleaving. The fourth leg executes 2 and the sixth executes 2,3 in either order. For each prefix enumerate two more instructions, recording the tuples where both preserve shortest completion. This leaves 30 nonempty distinct masks at sorted addresses and 28 at fixed addresses. The **only** pair whose union is full consists of `0x55555555` and `0xaaaaaaaa` in the archived product order. They are disjoint. Both branches use the fifth leg alone, issuing 2,3 for start 10 and 1,5 for 27. The replay updates the current column permutation at every step. This argument allows arbitrary binary partitions and different suffix legs on the two answers. No single message can attain the optimum.


## Rank nine

[Joint translations and 26](fiftynine/gocsteplifts.py) · [All attempted moves](../artifacts/campaign59/gocsteplifts.json) · [Mark census](fiftynine/gocsteptransfer.py) · [Mark counts](../artifacts/campaign59/gocsteptransfer.json)

### A compulsory isolated term beyond the known components

On walk 19 keep the [original 132 lists](../artifacts/campaign52/split.json). Retention concerns the $yz^\top$ columns. In a retained column the first label $x$ may change. In **every** binary 15-term presentation retaining at least five such columns of one list, the term
\[
  (x_*,y_*,z_*)=(195,32,6)
\]
is compulsory. More strongly, with $\eta(y)$ the binary dot product with 54 and $\xi(z)$ the binary dot product with 4, every other term satisfies $\eta(y)=\xi(z)=0$. This constrains independent ten-column extensions even if unrelated to any known path of flips.

The certificate uses two earlier complete exclusions and one new projection. The original 132 lists each contain the dyad $(32,6)$, the only dyad on which either mark is nonzero. The [322 lists with at least six retained](campaign56_sevenlabels.md) each contain the specified full term, with all other terms unmarked and **no other first label 195**. Thus the target equals
\[
 T=T_0+x_*\otimes y_*\otimes z_*,
 \qquad T_0\in X\otimes\ker\eta\otimes\ker\xi .
\]
The [five-column dependent exclusion](campaign57_rightsets.md#five-retained-columns) forbids even a span of at most fourteen actual dyads containing the five retained columns and all target slices.

First suppose a new presentation lacks the specified dyad. Five retained dyads are unmarked. There is an $\eta$-marked term $i$ and a $\xi$-marked term $j$, by contraction. If one term alone accounts for both marks, the two contractions force its three labels, a contradiction. Otherwise choose $i\ne j$. Apply
\[
 y\longmapsto y+\eta(y)y_i,\qquad z\longmapsto z+\xi(z)z_j .
\]
This annihilates both selected terms, fixes all five retained dyads and gives $T_0+x_*\otimes(y_*+y_i)\otimes(z_*+z_j)$. Add the correction and the isolated term to restore $T$. There are at most fifteen terms and at least six retained dyads, counting the restored one. Any collapse to fewer than fifteen independent dyads contradicts the dependent exclusion. Otherwise there are two first labels 195 in a list covered by the 322 census, also impossible.

If the specified dyad is present and another term carries either mark, choose the dyad to eliminate the opposite mark. The correction vanishes and adding the isolated term back needs at most fourteen dyads while retaining five. Again impossible. Finally the two contractions force the label on the sole marked dyad.

This is reversible. Split off that term, work entirely on the two kernels and retain four further original dyads. Adding the term back gives the original problem, preserving independence since contraction separates the summands. Removing it from the search does not reduce the number of new dyads from ten. The [counts](../artifacts/campaign59/gocsteptransfer.json) group the 169,884 raw choices by rank of omitted first factors and whether they omit the marked dyad, before identifying repeated subspaces. Only groups with the flag false need the full simultaneous test. At omitted rank five, hence quotient rank six, this eliminates 1,239 of 7,340 choices. At omitted rank six it eliminates 33,992 of 67,871. All ranks above six already fail the elementary bound. This is a necessary reduction. Existence of further independent solutions in the reduced search remains open.

The attempted direct extension had a different outcome. The [prior 387 lists](campaign58_rightsets.md#ten-independent-columns) include 822 incidences at exact distance eight. On all three orientations of all lists, take any subset of at least three terms whose first factors sum to zero. Add the same matrix to all paired dyads on that subset, requiring that each remain rank one. There are exactly 36, 90 and 90 nontrivial moves respectively, all on triples, all staying on the old lists. This tests beyond two-term flips.

To see completeness for these moves, the same-leg pairings are distinct and the checker rules out collinear dependent subsets. Use two dyads independent on both sides as $E_{11},E_{22}$. A rank-one shift must share one factor with each, leaving only $E_{12},E_{21}$. A rank-two shift forces all participating rows and columns into its two planes. Requiring both shifted diagonal units to be rank one forces diagonal entries one and off-diagonal product zero. The only choices are $I,I+E_{12},I+E_{21}$. In the binary two-plane at most six distinct dyads can pass, since for invertible $D$ the condition on $uv^\top$ is $v^\top D^{-1}u=1$. Higher rank is impossible by subadditivity. The checker verifies the unreduced tensor at every result.

### A third slot saves four even without cancellation

[Three-slot script](fiftynine/gocstepthree.py) · [Every intermediate register](../artifacts/campaign59/gocstepthree.json) · [Earlier two-slot bounds](campaign58_rightsets.md#a-single-output-cancellation-buys-one-addition)

Keep presentation 26 at distance seven, one birth per product, eight free first writes. At two slots the optimum with **one temporarily wrong push** is 44. In the earlier optimal script product 14 visits bit 8 at zero-based step 37 and is cancelled exactly once at step 45. Without such pushes the optimum is 45. Row 51 still attains 44 with no cancellation.

At three slots the answer drops to **41** even with no repeated hit. The [shared lower bound](campaign56_sevenlabels.md#one-more-release-changes-the-two-slot-threshold) is $34+7$ on this very row without any limit on slots. The first direct rearrangement achieved 42 at three and 41 at four. The decisive change is keeping input $X_{304}$ throughout the output block. Use the following pushes, with numbers in braces indicating product sums by XOR.

| Value | Output mask |
|---|---:|
| 3 | 18 |
| $\{13,3\}$ | 8 |
| $\{13,3,14\}$ | 128 |
| 10 | 8 |
| $\{13,3,14,10\}$ | 65 |

Build $X_{260}$ and use it at product 11. Now $X_{52}=X_{304}\oplus X_{260}$. The final three births 5,4,2 can use the consecutive second inputs $48,176,432$. The replay counts 13 and 12 input sums, three output sums and 21 pushes less eight free writes. Thus at two slots a wrong temporary bit can help, but added storage buys more by carrying the *input* across a full output component.


## Wires

[Coefficient experiment](fiftynine/gocstepphi.py) · [Signs, controls, minor and binary decompositions](../artifacts/campaign59/gocstepphi.json) · [Physical replay](../test_composition59_gocstep.py) · [Square check](../test_composition59_gocstepmore.py)

### How many additive readings recover the golden output?

Keep the four local maps of the [two pentagons](campaign59_pentagon.md) over $K=\mathbb Q[t]/(t^2-t-1)$. Fix **any** number $m\ge1$ of blocks. Multiply the $m$ local factors on each site in $K$, obtaining two coefficient lists per site. A branch applies one linear functional to the two lists at each site, constant across its addresses, and runs the actual $4m$-copy restriction on those four resulting tables. Permit an **external sum** of such readings. Each reading uses the source afresh. A scalar on one summand may be absorbed into the first site when it belongs to the allowed ring.

Seek multiplier $5^m h$ on $I_{7^m}\otimes I_{7^m}$, with $h$ rational and nonzero.

| Allowed coefficients | Exact minimum branches |
|---|---:|
| Rational | 4 |
| Integral, $h$ even integer | 4 |
| Integral, $h$ odd integer | 6 |
| Integral, $h$ nonintegral | Impossible |

The same lower bound survives every block length. The [unassisted rational descent](campaign59_descent.md) uses two more CZ copies to implement a functional inside one restriction. Here the number of copies per reading stays fixed and the sum of readings supplies an additional operation.

### First recover the exact space of possible answers

Write $E=K^{\otimes_{\mathbb Q}4}$ and $\pi:E\to K$ for multiplication. For a fixed output position on one block, keep the four entries in four separate factors of $E$ before summing the signed Walsh contributions. Call the resulting tensor $e$. Its sixteen entries are the possible products of site coefficients, with signs retained. Since $\pi(e)$ is either 0 or 5, all such rows lie in $H=\pi^{-1}(\mathbb Q)$, a 15-dimensional **unital subalgebra**. Of the 2,401 positions, 79 have nonzero $e$. The archive gives 15 independent positions by rational elimination. The second test also verifies independence modulo 101. Thus the rows span $H$.

On $m$ blocks the rows are all $m$-fold products of the old rows in $E$. Walsh signs multiply independently and pooling the site coefficients is exactly multiplication in each factor. Hence their span is again $H$. Inclusion follows from closure. To recover every old row multiply it by $m-1$ copies of the unit and expand the unit in the old rows. This step prevents an unproved promotion of a generic lower bound to the given physical outputs.

A sum of branches is a tensor of functionals on $E$. A successful sum must agree with $h\pi$ on $H$. Consequently the entire solution space is
\[
  h A + r B,\qquad
  A=(1,0,1,1,2),\quad B=(0,1,1,2,3)
\]
where the five listed entries give values by binary Hamming weight zero through four. They record the two coefficients of $1,t,t^2,t^3,t^4$. On the integral side $h,r$ must both be integers, by inspecting weights zero and one.


### Upper and lower prices

Each such tensor evaluates $(x_1,\ldots,x_4)\mapsto \lambda(x_1x_2x_3x_4)$ with $\lambda(1)=h,\lambda(t)=r$. Its two-pair flattening has rank two. Both image spaces are the two-dimensional spaces of bilinear forms $(x,y)\mapsto\ell(xy)$. Every nonzero one is invertible since $K$ is a field. In a sum of at most three simple tensors a span on one side must have dimension at most two, since three independent columns on both sides would give rank three. That side would contain a nonzero rank-one form in the image space, a contradiction.

For explicit branches let $a=(1,0),b=(0,1),p=a+b,n=a-b$, writing juxtaposition in site order and powers for tensor powers. The identities
\[
\begin{aligned}
 2(A-B)&=2a^4-p^4+n^4-2b^4,\\
 A&=aana+bbaa+ppba-aaab+bbbb+pppb
\end{aligned}
\]
give all upper prices. The archive checks every output at one block and exhibits a wrong position after deleting any single displayed summand.

For odd $h$ reduce the **coefficient solution** modulo two. The quadratic remains a field, $\mathbb F_4$. Each of the three nonzero first-leg contractions gives a ternary tensor of rank at least three, since two terms could not span its two-dimensional space of invertible nonzero slices. These are precisely the three tensors of values $\mathbf1_{w+j\not\equiv1\bmod3}$ at weight $w$ for $j=0,1,2$ in some order. A nonzero binary summand contributes to exactly two contractions. With at most five summands the only possible counts are $3,3,4$. The two threes must share a summand, since each of the four in the last contraction contributes only once more. But among all $\binom{27}{3}$ subsets of ternary simple tensors, each target has exactly three decompositions, and the nine triples **partition** the 27 possibilities. The archive lists the triples in lexicographic order of factors encoded by $1,2,3$. Repeated summands in a triple would reduce its rank below three. This proves six necessary. Performing this reduction only after determining $H$ avoids assuming that an integral choice of physical output coordinates stays independent at two.

For the original single-restriction problem keep the [44 construction](campaign57_scalarcells.md), the [50](campaign55_fiveaxes.md) and [54](campaign54_wires.md) exclusions, and the [five-](campaign59_sixcells.md) and [six-cell tests](campaign59_seventh.md). At dimension sum sixteen under the unmarked minimal hypotheses a rational solution needs at least seven invertible cells on each specified rectangle. The four-copy rational product 49 remains open. On the separate physical bin task the [population prices](campaign59_binprices.md), [pivot repair](campaign59_binkit.md) and [two-loss shelves](campaign59_binboth.md) all require genuine integer addresses. In particular known single losses need one additional reading whenever repair is necessary, with one exception to keeping the reading in the same family. These are controls on what a formal coefficient branch can legitimately replace.


## Separating the order rule from the physical payment

[Unpriced interleavings](fiftynine/gocsteporders.py) · [Physical removal](fiftynine/gocsteptransfer.py) · [Both debt dates](campaign59_passage.md)

On 539 start with the 420 interleavings of $Aa,Bb,DCcd$. Allow at most one outstanding A or B at the second instruction, so prefixes $AB,BA$ are forbidden. Ignore the actual signed stock temporarily. Under adjacent swaps the resulting 360 orders stay connected even after deleting the 90 starting in $DC$. All 270 remaining orders can be reached from those starting in $Aa$, including all 15 starting in $Bb$. One bypass is
\[
 AaDBbCcd,\ ADaBbCcd,\ DAaBbCcd,\ DABabCcd,\ DBAabCcd,\
 BDAabCcd,\ BDAbaCcd,\ BDbAaCcd,\ BbDAaCcd .
\]
Restore the actual ledger of [LVI](campaign56_thirdloan.md). The 176 successful orders are connected with the same cap. Removing the 42 starting with $DC$ now leaves 67 reachable from the $Aa$ starts and **none** of the $Bb$ starts. Thus the compulsory checkpoint on this instance depends on physical legality, even with no intermediate visit budget. It cannot be inferred merely from the three precedence chains and the measured peak.

## Exchange

[Paths and withheld answers](fiftynine/gocstepexchange.py) · [Complete transcripts](../artifacts/campaign59/gocstepexchange.json) · [Address moves](fiftynine/gocsteptransfer.py) · [Five transferred programs](../artifacts/campaign59/gocsteptransfer.json)

### Change the graph before selecting any new questions

Use the [429-vertex rotation graph](twentysix/paths.py). Over each of its two root charts mark the first edge at the root, $(0,1)$ or $(428,296)$. Pass to the graph with vertices $(u,b)$ where $b$ is binary. Traversing the marked edge in either direction toggles $b$, and all other edges keep $b$. This is a connected double cover. The marked edge lies in a square or pentagon of rotations, so one circuit changes sheet. Generate the same $6\cdot5^5$ nonbacktracking paths starting on sheet zero. Keep the legacy endpoint update, including the frozen values. The **scheduled walk** updates the sheet even at a disabled endpoint move. Its answer is the old endpoint plus $858b$, with the legacy destination flag still inside the old endpoint.

Each of the six old complete classes now lacks an old twin on each of the eight menus. The archive gives a witness address above 857 for every comparison. Reducing the answer modulo 858 before the reader restores all 28 earlier leave-one-out certificates, including the one-replacement guarantee. This experiment separates history from the decision using an exact projection. It is intentionally a lift of the old installation problem. There is no new price model for an installation on an arbitrary 858-vertex graph.

### Keep the base graph and change the destination

The [earlier 28 paid cases](campaign58_observations.md#all-graph-holdouts) came from 32 original rows. The four others are two copies each of destinations 5 and 423. They missed the original eligibility bound of 22 by four. Use that preexisting gate to prescribe skip and hide the graph identity. Correcting a single corrupted answer while identifying whether to install is the only requested decision. We do not infer how much an installation would pay if these four were exceptionally admitted.

Before testing the new endpoints, at each menu choose the least modulus preserving every old response partition over the entire half menu. Then run the old adaptive reader unmodified except for applying the same modulus to table and input. For an empty candidate set the decoder returns skip. Every replacement at a read is represented by a known answer or one outside the local alphabet. The following table compares the two new destinations. Exact old endpoint answers, without reducing them, pass on precisely the same menus.

| Earlier prefix | Modulus, residue / full | Both new destinations pass, residue / full |
|---:|---|---|
| 2,713 | 122 / 245 | yes / no |
| 2,809 | 157 / 228 | no / no |
| 10,041 | 272 / 318 | yes / no |
| 10,073 | 224 / 309 | no / no |

Every new complete row lacks a twin, both before and after this reduction. Thus the first tested destination already breaks the old proof by identical data, even where the installed policy succeeds. The responses need seven to nine bits, down from ten. Use the [same tariffs](campaign56_sidebanks.md), counting one extra reduction on every read, with a pre-agreed modulus per menu. Charge 27 training checks per position. The archive gives survey, setup, online cost and strict break-even for both caps and pointer tariffs, charging one label or all eight at discovery. For example on 2,713 residue the table occupies 1,672 bits, setup costs 394, online 75. At the smaller cap including slots the setup and a one-label survey repay in one sweep and the eight-label survey in four. These are storage and audit comparisons, without presuming that compression always reduces the total cost. The [label-sensitive failure on graph 3](campaign57_observations.md#distinct-paths-discovered-with-one-graph-hidden) remains outside this endpoint protocol.

For a new installation first retain the old program, relabeling addresses so each new graph agrees with one old negative on its own side at **all chosen fixed and adaptive locations**. Require identical training partitions. A direct search finds placements on 2,713 residue, 2,809 full, both 10,041 menus and 10,073 residue. On 10,041 full, reduction modulo **four** already works. The reader needs 833 bits including ten for the new modulus, 323 setup units with all 32 rows checked, and 56 online units. The old minimum depths still apply by restriction. Failure of this particular relocation procedure on the other three would not rule out a different tree.


## The exact last threshold for the perturbed metric

[Follow-up forecast](fiftynine/gocstep.md#closing-the-last-numerical-rank-gap) · [Independent eight-product replay](../test_composition59_gocstepmore.py) · [Same error, scaling and decoder gain](#stability-under-a-genuine-metric-change)

There is an exact threshold for when the tolerance forces **all sixteen** products. Keep $\epsilon=1/1000$ and $0\le t\le1/16$. The price is sixteen exactly for
\[
 t>\sqrt{67/18}\,\epsilon .
\]
Throughout the nonempty interval $1.7\epsilon\le t\le\sqrt{67/18}\,\epsilon$ the price is **fifteen**. In particular at $9/5000$ the price is fifteen. Intermediate prices further down remain to be determined.

To prove this, use both signs of the three turns. In coefficient coordinates their inserted matrices are
\[
 \pm D+tE,\quad \pm D+tF,\quad \pm D-t(E+F),\qquad
 F=\begin{pmatrix}1&-1\\0&-1\end{pmatrix}.
\]
Suppose a unit vector in the space of the sixteen monomials is perpendicular to every purchase. In the four blocks of monomials giving a specified output entry $ij$, this vector has traceless matrices $Z_{ij}$ because $AB$ is already exact. In each block put $r=\langle D,Z\rangle,p=\langle E,Z\rangle,q=\langle F,Z\rangle$, $m=\max(|p|,|q|,|p+q|)$. Pairing the missed vector with each output error gives
\[
 |r|+tm\le\epsilon .
\]
Solving for the entries of $Z$ gives
\[
 18\|Z\|^2=4p^2+10q^2+10(p+q)^2-8(p+2q)r+5r^2.
\]
At $r=0$ the maximum on the hexagon $m\le1$ occurs at $(p,q)=(0,\pm1)$ and is $20/18$ for the squared norm. Hence $\|Z\|\le\sqrt{20/18}\,m+\sqrt{5/18}\,|r|$. Use this on the two diagonal blocks.

Now use **the actual seven**, beyond their ordinary multiplication capability. At position 12 the third purchase forces $Z$ of the form $\left(\begin{smallmatrix}a&a\\c&-a\end{smallmatrix}\right)$ in row order. Here $r=2c$ and $m\ge|2a+c|$. At position 21 the second purchase forces $\left(\begin{smallmatrix}a&b\\-a&-a\end{smallmatrix}\right)$, so $r=-2b$ and $m\ge|2a-b|$. In both cases $\|Z\|\le\sqrt3\,m/2+|r|$. With $t>0$ the four bounds therefore imply
\[
 1\le(2\cdot20/18+2\cdot3/4)(\epsilon/t)^2.
\]
This proves the upper threshold is necessary for any savings. Sixteen suffice with the coordinate basis already used. Its gain bound on the interval follows from convexity between the two endpoints.

For the converse, order each input's four entries row by row. As a matrix in those two flattened indices take
\[
 N=\begin{pmatrix}
 4&3&2&3\\-2&0&-4&-3\\3&4&0&2\\-3&-2&-3&-4
 \end{pmatrix}.
\]
This annihilates the seven old products and has squared norm 134. Its largest pairing with a requested row is $6t$. Writing the two inputs as $(a,b,c,d),(e,f,g,h)$, the following eight additional actual products fill $N^\perp$:
\[
 bf,\quad cg,\quad a(2g-e),\quad (2b+a)e,\quad(2c+d)h,\quad
 d(2f-h),\quad (4c-3a)e,\quad a(4f-3e).
\]
The independent test checks rank fifteen by appending $N$. Orthogonally project each desired coefficient row onto the span. This incurs error at most $6t/\sqrt{134}$ and gives a linear decoder on the fifteen purchases. The coefficient sum stays below 100 by the rational check at $0,1/16$ and convexity. At the endpoint the error meets the tolerance exactly.

Finally, if fourteen were sufficient choose two orthonormal missed vectors. Package their $p,q,r$ as two-component vectors per block. The parallelogram identity applied to the two signs gives $\|r\|\le\epsilon$ and $\|p\|,\|q\|,\|p+q\|\le\epsilon/t$. Sum the norm identity over the two components and four blocks, bounding the mixed term by $16\epsilon^2/t$. This gives
\[
 2\ \le\ \frac{4(24+16t+5t^2)}{18}(\epsilon/t)^2 .
\]
Even bounding the numerator at $1/16$ makes this impossible at $t\ge1.7\epsilon$. The one-dimensional obstruction measures the last missed coordinate, while the two-dimensional obstruction genuinely requires simultaneous rows.


### An almost matching threshold at eleven

The smaller threshold has a particularly narrow bracket. Eleven suffice whenever $t\le\epsilon/\sqrt2$. Eleven are impossible for
\[
 t>\epsilon/\sqrt{2-3\epsilon^2/2}.
\]
At the specified tolerance the two endpoints differ by less than $3\cdot10^{-10}$. Both statements concern arbitrary permitted readouts, with different roles for the frame. The first uses the original Coxeter completion. The second allows any four new products.

For sufficiency retain the completion by $R$ and project each requested coefficient vector orthogonally to this span. For a missed unit vector, in each block $r=0$ and we may write
\[
 Z=\begin{pmatrix}a&(a+p)/2\\(p-a)/2&-a\end{pmatrix},\qquad
 \|Z\|^2=(5a^2+p^2)/2.
\]
Thus $|p|\le\sqrt2$ and both $|(3a\pm p)/2|\le\sqrt{7/5}$. These are exactly the three perturbation pairings in absolute value. The projection error per row is at most $\sqrt2\,t$. To check gain, the product of the Euclidean norms of the seven bought coefficient vectors is 32. The four added vectors from $R$ have norms $3,1,1,4$ in order. The eleven-dimensional volume is at least one, since a nonzero integral minor exists. The dual vector for any one coefficient therefore has norm at most $32\cdot12$ by dividing the complementary ten-dimensional volume by the full volume. The extra gain on top of twelve is at most $11\cdot384\sqrt3\,t$, well within budget.

For necessity take a unit missed vector in an orthogonal complement of dimension at least five. In each block write $a_{ij}$ for the first diagonal entry. Impose the four homogeneous conditions $p_{22}=a_{11}=a_{12}=a_{21}=0$. The sixth original purchase forces $a_{22}=0$ as well. Then the two off-diagonal blocks each have only one possible nonzero entry by the second and third purchases. Computing the norm gives
\[
 1=\frac{p_{11}^2}{2}+\frac{r_{11}^2+r_{22}^2}{8}
       +\frac{r_{12}^2+r_{21}^2}{4}
 \ \le\ \frac{(\epsilon/t)^2}{2}+\frac{3\epsilon^2}{4}.
\]
This proves the bracket without assuming that optimal approximate purchases reproduce $D$ exactly. Locating any intervening prices twelve through fourteen would require a simultaneous analysis of the missed directions and an actual product completion.


## Encoding all deadlines by one order

[Lexicographic obligations](fiftynine/gocstepobligations.py) · [Common priorities and failed suborders](../artifacts/campaign59/gocstepobligations.json) · [Independent replay](../test_composition59_gocstepobligations.py)

There is an exact connection between the arity experiment and the [paid message problem](campaign59_decisions.md). Keep a board, all eight sets of attainable masks and one common priority list of requests of size at most $k$. Require the tuple of greedy winners, one on each question. Every question permits its own schedule. Each winner is an attainable inclusion-maximal set of supplied products, and the singleton requests identify it. Each question separately has the same number of possible winners for every $k$, since a priority beginning with all members of one maximal set forces that set. A joint answer can behave differently.

**Full alphabet criterion.** Form one vertex per distinct maximal offer appearing anywhere. Direct strict inclusions from the larger offer to the smaller. For each question direct edges from its proposed winner to each of its competitors. The vector can occur exactly when this graph is acyclic.

Necessity follows because the priority list totally orders the offers lexicographically by which requests they satisfy, respecting strict inclusion. For sufficiency choose a compatible total order. From the least preferred offer to the second most preferred, ask for the complement of each offer as one disjunction. This rejects exactly that offer and its subsets. Among the offers still tied for first, only that offer can be a subset of itself at its elimination step, because proper subsets have already lost. Complete the order arbitrarily. This directly constructs the prescribed ranking with no repetition.

**Bounded alphabet criterion.** Keep only the winner-to-competitor obligations. Choose any allowed disjunction settling at least one unsettled pair toward the winner and none against, then remove all pairs it settles. If the process stops early, the remaining nonempty list proves infeasibility. No first distinction on that list can be safe. Conversely an empty list supplies the required word. This argument also allows increasing the size bound without undoing safe earlier choices. The direct computation records a witnessing priority and the last obstructing pairs at each smaller bound for every vector reached. It checks full feasibility independently by the inclusion test. This is a question about a simultaneous answer tuple. Requiring one physical opening before the question is known imposes the separate feasibility conditions of the earlier study.


The number of necessary and sufficient simultaneous messages is exactly the number of winner vectors. Distinct tuples must be separated. An index of the tuple suffices because the question determines which entry and which realizing schedule to use. The full answer alphabet grows even on **every ordinary board**, although neither individual answer counts nor maximum additive arity change on those boards.

| Boards | Singleton priorities | Up to two | Up to three and full | All tuples before the common-order test |
|---|---:|---:|---:|---:|
| 25 ordinary | 4 | 5 | 5 | 8 |
| 24 and 27 | 19 | 114 | 144 | 240 |
| 28 | 3 | 4 | 4 | 6 |

On 24 and 27 a one-shot fixed binary report therefore needs five, seven and eight bits respectively. Additive priority arity can reach five on the full alphabet, while the message set has already stabilized by request size three. On 24 take the desired answer tuple
$(1,33,18,18,1,33,40,40)$ in masks on sorted action labels. Beginning a priority by $24,3,11,16,1$ realizes it. Consider the five obligations
\[
 1\succ2,\quad18\succ41,\quad18\succ42,\quad33\succ34,\quad40\succ16.
\]
The only nonempty requests of size at most two settling none of these the wrong way are $3,4,24,48$. Each ties all five comparisons. No first distinction is possible. Request $11$ contains three product options and favors 40 over 16. The sharp gap comes from the combination of deadlines, even when separate optimal schedules for the eight answers are available.


## Changes to the fixed and adaptive programs

[All eight menus](fiftynine/gocstepreader.py) · [Physical addresses and replacement tables](../artifacts/campaign59/gocstepreader.json) · [Every one-error transcript](../test_composition59_gocstepreader.py)

Now permit refitting on all 32 rows including both extra destinations, keeping the same endpoint vocabulary, path lanes and deadline halves. One path ordinal may be read once in a history. Retain the same two decision classes and the one-replacement adversary. **All eight adaptive minima stay unchanged, but two fixed minima go up by one.**

| Old prefix | Residue fixed / adaptive | Full fixed / adaptive | Full setup | Full one-label / eight-label break-even, first cap with slots |
|---:|---|---|---:|---|
| 2,713 | 9 / 5 | **7** / 4 | 398 | 3 / 21 |
| 2,809 | **10** / 5 | 7 / 4 | 511 | 3 / 21 |
| 10,041 | 6 / 4 | 6 / 4 | 438 | 12 / 91 |
| 10,073 | 8 / 5 | 6 / 4 | 476 | 12 / 96 |

First restrict any protocol to the six old classes for the previous lower bounds. For fixed reads, each opposite pair needs three distinct separators. Aggregate paths by the set of opposite pairs they separate. Drop a set when at least three individual paths have a strict superset. Unless redundant, a dropped purchase can be replaced by an unused better one. Iterating terminates by strictly increasing the total coverage size at fixed cardinality. Track available copies for sets occurring fewer than three times. For any one of the others a fourth repetition is redundant. From any unpaid obligation try each type of path covering it. The recursion keeps the masks still requiring at least one, two or three separators. Exhaustion at the old price supplies the two new lower bounds.

For adaptive reads keep clean and spent classes, initially all eight clean. At reply block $B$ send $(C,S)$ to $(C\cap B,(S\cap B)\cup(C\setminus B))$, allowing the empty reply for arbitrary substitutes. Equal partitions can exchange their real ordinals while retaining multiplicities. Use a fresh ordinal at each read. A homogeneous decision ends the path. This gives certificates at the prior lower bounds, replayed by injecting every possible single change in turn. On 10,073 full this succeeds even where the joint relocation rule failed. No side recognition or recovery of the held graph itself is required.

The table reprices the **adaptive** installation. Budget 17 bits per address, ten response bits per class per address, and two flags per class. Store both eight-bit masks, a mask of the used addresses and a next index in each instruction. Charge table words of 24 bits plus 32 checks per installed location. Each read pays one address, one division, eight checks and the binary length of the number of instructions. Survey all 32 rows on the menu at one or eight labels. Apply each setup to the [actual 28-case traffic](campaign56_sidebanks.md), keeping its two tariffs and both caps. The displayed break-even counts the first strictly positive number of sweeps for the given setup. These overheads describe exhibited programs, without minimizing bytes over equally shallow trees.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A missed direction often has a compulsory destination.** The trace on the seven purchases leaves a three-coordinate obstruction invariant under all intermediate $V$. On the pentagons the exact response span is a unital algebra, retaining precisely one missing linear functional under every positive power. In the first case extra chambers can fill the permitted span. In the second case taking powers preserves the span automatically. Test the reverse implication by varying the site frames on just one block. Compute the image of the unit and the actual multiplication table before predicting a fixed price. Conversely retain a single frame on the gallery and test repeated restrictions against its generated algebra. The first failed multiplication is a falsifier of this transfer.
2. **Deleting a checkpoint and forgetting a coordinate can have opposite effects.** Discarding sheet parity restores a robust endpoint protocol on the lifted graph. Removing a physical $DC$ checkpoint on 539 instead separates the $Aa$ and $Bb$ components. The 506 square identifies an intermediate case where a price gate, without any graph deletion, separates two reduced histories. For the next exchange test withhold the physical path *and* remove its read address, keeping the decision labels fixed. On the compiler side hide the intermediate observation but retain the state. Charge separately for relabeling addresses and for replenishing an actual state.
3. **A coupled receiver imposes stricter equalities than marginal tests.** On 000 every positive-support tuple needs a shortest completion, forcing a unique bit. An endpoint-only extrapolation would have predicted the old 1,707 dispatch script worked at every budget. That prediction fails at five intermediate budgets. Return the universal-bit argument to dispatch by requiring one early word before the reset budget is public. Transfer the dated-gap calculation back to 000 by charging a price for disclosing the bit later. Test any claimed universal optimum on the full product support first.
4. **A physical return can replace a correction.** On walk 19 the marked dyad cannot be removed even when the first labels are free. Holding an input through an output block, however, replaces the need for a wrong temporary push on 26. The analogous question for the marked half-turn keeps the installed 77 products and charges only the coefficient bank. In reverse apply the two contraction tests of walk 19 to an installed decomposition before giving the compiler freedom to move that term. Retain the old physical order as a negative control.

## Limits

The normalization argument is a finite application of a method motivated by [Liu](context/liu-local.md), without a categorical comparison theorem. The chamber prices cover the stated representation, list and tolerance. No distinction is claimed for arbitrary metric normalizations. Ninety-two torus pairs remain open under unrestricted instruction paths. The ten-column problem remains open on the two reduced kernels outside the known catalogue. A single rational four-copy 49 remains open. The cumulative dispatch law is at cap 1,016. The exchange holdout keeps the earlier eligibility gate and does not price a hypothetical purchase for ineligible clients. The adaptive split comparison uses a public support and one comparison about a rule. The compilers with multiple deadlines still require explicit payments for compatible openings. All finite reports are checked calculations. None is a literature-priority claim.
