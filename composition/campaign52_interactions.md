# Campaign LII · Covers, lattice prices and schedules

[Report](campaign52.md) · [Matrix theorem](campaign52_proofs.md) · [Histories](campaign52_readings.md) · [Reproduction](fiftytwo/protocol.md)

## A sharp activation bound

Each client requires certain sites of a common installation of exactly $k\ge1$ sites. There are $t\ge1$ fee functions on installations. A client specifies one of them and a budget. A block must use one installation satisfying all its requirements and budgets. Assume enough sites for the empty block.

**The maximum size of a minimal infeasible block is**
$$
 \max(k+1,k-1+t).
$$
If the budget is also fixed by type the answer becomes
$$
 \max(k+1,t,k+t-2).
$$

Write $U$ for the union of required sites. At $|U|>k$ choose contributors of $k+1$ sites. At $|U|=k$ the only possible installation is $U$ itself. At most $k$ contributors and one rejecting client suffice. For smaller unions choose one contributor per site and the strictest budget for each type. With fixed budgets, if the union is nonempty at least one type is already represented by a contributor. An empty union needs at most $t$ clients. Infeasibility of each selected subblock forces it to be the entire minimal block.

The $k+1$ construction uses distinct required sites and no binding fees. For the other terms put $k-1$ compulsory sites in separate clients and have $d$ further clients, each with a private filler. The site universe consists exactly of these $k-1+d$ sites. Filler client $i$ pays three per compulsory site, two for filler $i$ and one per other filler. Give it budget $3(k-1)+1$. No filler survives all clients. Deleting its owner frees that filler. After deleting a compulsory client take all other compulsory sites and any two fillers, which fit even the most expensive remaining fee. We only need $d\ge2$ in regimes where this construction improves the first bound.

* For variable budgets put $d=t$ and give the compulsory clients one existing fee with budget increased by one. This makes them indifferent to the final filler.
* With budgets fixed by type, for $k>1$ put $d=t-1$ and give the compulsory clients a common flat unit tariff with budget $k$. At $k=1$ there are no compulsory clients and $d=t$.

[Checks](fiftytwo/transfer.py) · [Witnesses](../artifacts/campaign52/transfer.json). These arguments need no additivity for the upper bounds. The extremal examples already use positive additive fees. In particular two fee types still give the old $k+1$ cap.

## One Hall test per placement can require many in common

Retain $k$ stores, each with demand one and its own disjoint interval of two sites. A movable role chooses a subset $S$ of $r$ retained stores, $1\le r<k$, sees just their $2r$ sites and has demand $r+1$. A final role, omitted at zero demand, sees everything and consumes $k-r-1$. Total demand is exactly $2k$.

The unique violated role subset is the movable role together with **all and only** $S$. To check, let $a$ of the other participating stores lie inside $S$ and $b$ outside. With the movable role and no final role, demand minus neighborhood is $1-r+a-b$, positive only at $a=r,b=0$. Without the movable role the disjoint neighborhoods suffice. Including the final role exposes every site. Consequently a single common list of named role cuts that rejects every placement has minimum size $\binom{k}{r}$. Demands, retained neighborhoods and total site count agree from placement to placement.

Restrict $S$ to consecutive runs in this order. All neighborhoods are intervals and $k-r+1$ different cuts are still necessary. With a fixed placement, every violated Hall constraint on intervals yields an overloaded coordinate interval. Split the union of the neighborhoods into its connected components and choose an overloaded component. Include **all** roles contained there. Its endpoints are endpoints of some participating neighborhoods, so at most the number of ordered left/right endpoint pairs need be examined. These are geometric tests whose role content can vary with the placement. To get a common polynomial list of **named subsets** one sufficient condition is an order of the roles in which both endpoints are nondecreasing in every placement. Containment in a given interval then selects consecutive roles, giving at most $m(m+1)/2$ tests for $m$ roles. These distinctions explain why the LI laminar shortcut and the lower bound here coexist. [All subsets through nine retained stores](../artifacts/campaign52/transfer.json) were checked.

## What three polarizations actually cost

Use the [Work2 loop block](fiftyone/transfer.py) with
$$
 Q=\begin{pmatrix}1&0\\0&1\\-1&-1\end{pmatrix},\qquad H=Q^\mathsf{T}JQ .
$$
Let $J$ range over symmetric integral perturbations, in coordinate order $01,02,12,00,11,22$. The three target coordinates $(H_{00},H_{01},H_{11})$ are the rows of
$$
 R=\begin{pmatrix}
 0&-2&0&1&0&1\\
 1&-1&-1&0&0&1\\
 0&0&-2&0&1&1
 \end{pmatrix}.
$$
The minor on columns $00,01,11$ is a unit up to sign. No hidden index in the input can remove a recovery obstruction for $H$.

For the three differences of rows of $Q$, evaluation on coefficients of $x^2,xy,y^2$ gives
$$
 C=\begin{pmatrix}1&-1&1\\4&2&1\\1&2&4\end{pmatrix}.
$$
Its absolute determinant is 27, entries have gcd one and two-row minors have gcd three. Hence its positive Smith factors are $1,3,9$. Actual quadratic readings $v^\mathsf{T}Hv$ act on the target coordinates by $C\operatorname{diag}(1,2,1)$. The minors still have gcd three and the determinant doubles, giving $1,3,18$. Both variants lose two coordinates modulo three. At two only the second loses the mixed coordinate. With the original three rows retained any two target coordinates repair at three. For integral quadratic recovery one of those two must be the mixed coordinate.

### Fixed menus under erasure

Give each of the six raw coordinates, three evaluations and three target entries one separately labelled slot. Recover by integral linear maps or by maps over $\mathbb Z_{(p)}$, allowing the decoder to see the erased positions. The table gives minimum installed sizes for zero, one and two erasures respectively.

| Convention | Integer | At 2 | At 3 | At 5 |
| --- | --- | --- | --- | --- |
| Coefficients $CR$ | 3, 4, 9 | 3, 4, 9 | 3, 4, 9 | 3, 4, 5 |
| Quadratic $C\operatorname{diag}(1,2,1)R$ | 3, 7, impossible | 3, 7, impossible | 3, 4, 9 | 3, 4, 5 |

[The exhaustive test](fiftytwo/transfer.py) adjoins the three targets to each surviving row family. Ranks must be equal. At equal rank the ratio of the two products of nonzero Smith factors is the index of the old row lattice in the enlarged one. It must equal one integrally, or be prime to $p$ locally. The two-erasure failure has a direct witness. Delete raw $J_{01}$ and target $H_{01}$. Modulo two no surviving quadratic reading sees a change of $J_{01}$, although $H_{01}$ changes. Hence even installing all twelve fails. This is a concrete reason to normalize a common set of moments before claiming savings across representations. The [conic calculations](campaign52_wires.md) have a separate normalization test.

## Adjacent capacities

At date $i$ let $A_i$ be available labels and prescribe a load $n_i$. A schedule chooses $S_i\subseteq A_i$ of that size. Entering a label costs its fee, starting with no labels. The adjacent problem has load $(n_i-1)_+$. Nesting means $S'_i\subseteq S_i$ at every date.

### Uniform fees always nest

For equal positive unit charges the following rule can be used at **every capacity at once**. Take surviving labels first. Within survivors and then among fresh labels take longest remaining uninterrupted availability first, with one common tie order.

For optimality fix the preceding set of choices and correct the next choice of an optimum. If it opens a fresh label while a survivor was omitted, substitute the survivor at this single date. The unit saved now covers at most one extra opening at the following date. For a wrong tie within survivors or fresh labels, let $x$ be selected and $y$ omitted although $y$ lasts at least as long. Replace $x$ by $y$ until the first date when $x$ is absent or $y$ is also selected. Availability holds throughout. The entering charge is unchanged. At the end, continuing with $y$ saves an opening if $x$ is absent. If both are used next, reopening $x$ replaces the former opening of $y$. This exchange never increases cost. Iterating fixes the entire greedy schedule.

If the smaller previous selection is contained in the larger one and differs by at most one, the surviving lists still have this property. The extra survivor can displace at most one label, paid for by the extra seat. If the smaller list needs fresh entries, either the extra survivor is one of them or both lists can admit the same fresh choices. With a zero smaller demand the claim is immediate. Induction proves simultaneous optimal nesting for every adjacent offset of the same load path. [All 20,736 four-date controls](fiftytwo/calendar.py) on three labels with nonempty loads agree with direct optimization.

### Constant label prices can fail in three dates

Use availability $\{a\},\{a,b,c\},\{b\}$, loads $1,2,1$ and prices $2,2,1$ on $a,b,c$. The large schedule spends four by using $a,b$ together in the middle. It must do so to avoid a new label or another opening. The small schedule uses just $c$ and spends one. Nesting costs six. The independent lower bound of five is strict despite prices fixed in time.

For general fees an exact condition is a path through pairs of nested **optimal** states, with each step optimal on both sides. Compute forward and backward distances on each schedule graph. Keep an edge exactly when forward distance to its tail plus its price and backward distance from its head equal the optimum. Any paths in these subgraphs are optimal by telescoping. Thus extending a partial pair requires a common continuation using only zero excess edges. In flow language every discrepancy repaired without raising cost must decompose into zero reduced-cost circulations at its level. A swap along one interval is an inexpensive first check. Failure of that check on one chosen pair leaves other optimum pairs possible.

[Compiler replay](../artifacts/campaign52/calendar.json) uses the four LI schedules and then 16 fixed label tariffs per schedule. One case has a strict loss, program 1874 at capacity 12 with price draw 8 in zero-based order, **50 versus 51**. Independent capacity problems are single-commodity flow problems and the coupled problem uses binary decisions. The programs reprice the returned paths. The 64 trials use solver optimality with zero requested gap. The short counterexample above is independent of solver tolerances.

### From visits to storage

The [eight-start obstruction](campaign52_readings.md#why-independent-dates-can-fail-even-without-shared-labels) can itself be stored as two nested snapshots. Use one address per directed pair. At the early snapshot demand two addresses, one per layer, licensed only by released endpoints. At the final snapshot demand four, two per layer. Forbid reusing a physical endpoint within a snapshot. All prices may be one. The early snapshot has a unique feasible mask and every feasible final mask is disjoint from it. This translation preserves the endpoint constraints. Dropping them would incorrectly permit nesting by the uniform-price lemma. Conversely the three-date price example isolates a purely economic obstruction even when endpoint conflicts are absent.

**Exact check of the compiler loss.** Let $x_{lit}$ select a label and $y_{lit}$ pay its opening, each in $[0,1]$. At every available label impose $x_{lit}-x_{l,i-1,t}-y_{lit}\le0$, with absent previous use zero. Use equality for the required load and, in the coupled case, $x_{1it}-x_{0it}\le0$. Add nonnegative multiples of the inequalities and signed multiples of equality residuals to the cost. The resulting affine function is at most the cost on every feasible point. Minimize it on the entire unit cube by adding all negative variable coefficients to its constant term. The [two integer certificates](../artifacts/campaign52/calendar.json) use scale 1,000. The lower numerators are 50,000 and 51,000. Both are attained by explicitly listed binary paths. The [independent arithmetic check](fiftytwo/calendar.py) needs no tolerance when given the multipliers.

## Obligations at different dates

**Expiry.** [The producer model](fortyeight/displacement.py) covers jobs 43 through 73 and all tied service orders. Keep its two scratch positions and the constraint on the chronological order of distinct service dates. For displacement radii zero through four, [the audit](fiftytwo/boxes.py) first tests each of the 31 possible payment literals separately. At radii zero through three the single forced expiry is $(2,1)$. At four there is none. Remove the forced literals from the list of deadlines under investigation while leaving their physical obligations in the solver.

| Radius | Smallest set that cannot all avoid expiry | An example |
| ---: | ---: | --- |
| 0 | 2 | $(9,8),(10,9)$ |
| 1 | 3 | $(7,7),(8,8),(9,9)$ |
| 2 | 5 | $(6,5),(7,6),(8,7),(9,8),(10,9)$ |
| 3 | 7 | $(4,3),(5,4),(5,5),(6,6),(7,7),(8,8),(9,9)$ |
| 4 | None | One calendar clears every deadline |

For each feasible calendar its paid set must meet every impossible family of deadlines. Ask for a hitting set of size at most $k$ of the known paid sets. If one exists, require all its deadlines to be clear. Infeasibility yields an upper certificate. Feasibility adds a new paid set after greedily clearing further deadlines. Failure of the hitting problem proves the lower bound. [The archive](../artifacts/campaign52/boxes.json) includes the paid sets and the producer placements after releasing each member of each reported obstruction. Tied service permutations are recomputed by the solver. Radius four is the last radius supported by the current producer inversion window.

**Seals.** With [the two late cells](fiftytwo/dispatch.py) compulsory, require all seals strictly before a prefix length. Feasibility with nine edits is monotone in that length. The least length excluding them is 244 for each of the three original source menus and each available change of source 64. Each individual late cell still allows the edits there. Changing source 4 permits nine edits even with the whole prefix. Changing the single installed split on 16 to the other available source excludes nine edits at length zero. Even either single seal already excludes them there. Thus the original two-cell explanation is installation-dependent. [Installs, trials and feasible witnesses](../artifacts/campaign52/dispatch.json).

## Correcting the signs in the stock search

A change of coordinates reverses a negative result in [the inherited stock searches](../artifacts/campaign52/stock_history.json). The supply language identifies the four representatives
\[
(u,v,w)\sim (\epsilon u,\eta v,\epsilon\eta w),\qquad \epsilon,\eta\in\{-1,1\}.
\]
It retains the **overall** sign. Canonicalization chooses the lexicographically least representative. In [XLIII](fortythree/stock.py) a split canonicalized the new complement but the inverse could request the uncanonicalized triple. There is exactly one such read in each of 594 schedules. Its five possible values have multiplicities $180,162,162,45,45$. One instance asks for $(-e_5-e_7,e_1-e_6,e_4+e_7)$ where the supply has the last two signs reversed.

This is why the raw labels make such an easy obstruction. With a third temporary join required to reverse exactly, [the old coordinates](../artifacts/campaign52/stock.json) give 12,924 entries, including 82 with both previous joins pending. Of 744,155 choices of the preceding inverse splits, 731,037 have a negative terminal column and 13,118 fail the signed value test. There are 21,440 distinct vectors and 15 deficit sets. Each vector has coefficient $-1$ on that unmatched read. Changing the third reversal cannot supply the literal triple either, as every available output is canonical.

We repeated the two-edit generator with the normalization **before** choosing the restore. The same 594 words arise, checked as a multiset against the independently normalized old words, with identical first collision indices. The original XLIII counts therefore stand. The consequences for completing a schedule change substantially.

### One join and the cost of splitting

At a collision the first temporary join must use an offending column, leave the current inputs alone and avoid protected values. Run the fixed instructions in order whenever legal. With a missing input, choose whether to open another join or repay an outstanding one by a split. Never join a current input or an outstanding midpoint. At a collision with all inputs present one may only repay. An original instruction or a new join must leave distinct columns. An inverse split may leave one extra value in an occupied column in the relaxed experiment. The strict replay forbids even a transient extra value.

| Index of collision, from zero | Words | Legal first joins | Strictly repaired by one join |
| ---: | ---: | ---: | ---: |
| 0 | 324 | 0 | 0 |
| 1 | 90 | 45 | 0 |
| 2 | 90 | 0 | 0 |
| 5 | 90 | 90 | 90 |

Only the 90 words colliding at five admit a repair with up to three joins in this policy. Already one exact return at the first missing read suffices. For each delay $2\le d\le10$ there are $2(d-1)$ successes. Seventy-two peak at 31 live terms, eighteen at 32. The [archive](../artifacts/campaign52/stock.json) contains the actual 90 orders in compressed coordinates. Each went through the original witness, guard, selector and inventory checks.

Now let the return occur at **any** permitted intervening date as in XLV. For a delay $d$ there are two words with each number $m=1,\ldots,d-1$ of possible dates. This corrects the former square sum using the [LIII interval replay](campaign53_stock.md). The archived total stands. This gives
\[
2\sum_{d=2}^{10}\sum_{m=1}^{d-1}m=330
\]
orders with a join. [Replaying XLIV through LI](fiftytwo/stock_history.py) gives a precise correspondence. For each of these 330 choices of original word and opening and closing dates, replace the join by splitting the offending term and then restoring it. The same **41** splits work for every choice before the storage ceiling, and no other split schedule passes the value and column conditions. These two equalities of sets are checked directly. The resulting 13,530 schedules differ in their use of space.

Write $O,I$ for the maxima in the join schedule outside and inside the open interval, respectively. The split holds one term more than the original and the join one fewer, so the two peaks are $\max(O,I+2)$ and $\max(O,I)$. For any ceiling $H$, count $41$ split alternatives for each pair with $O\le H$ and $I\le H-2$. The [interval counts](../artifacts/campaign52/stock_history.json) give the full trade-off.

| Operation | Peak 31 | Peak 32 | Peak 33 | Peak 34 | Original words covered at 32 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Join followed by its inverse | 240 | 90 | 0 | 0 | 90 |
| Split followed by its inverse | 5,084 | 7,544 | 820 | 82 | 84 |

The split gives 12,628 valid orders at the physical ceiling. It loses six entire words relative to joining, even with 41 choices per date. This is a second example of the interaction between multiplicity and storage in [the main construction](campaign52_proofs.md).

### A test that remains valid when the third inverse changes

For a fixed choice of the first two inverse splits, let $W$ be the vector of final signed-term multiplicities obtained by adding their net changes to the common unedited endpoint. A signed term and its negative have different indices. A negative projected column, more than one total excess above column capacity, or a value outside $\{0,1\}$ precludes an exact third excursion. The order of the reversals cannot affect this test.

If the third join takes pair $A$ to midpoint $v$ and a different split of $v$ gives pair $B$, then $A$ and $B$ are disjoint. A common term would force equality of the other terms by cancellation, since the four factor orientations have already been identified. Hence $A$ lies in the positive support of $W$ and must contain every doubled term. The pair $B$ lies outside that support and must contain every deficit. Any entry below $-1$ or above two is fatal. Enumerate these possible joins and legal splits, requiring a binary final vector $W-1_A+1_B$ and the column bound. This is a necessary test independent of dates. [Forward replay](fiftytwo/_canonical.py) tries every passing prescription at every possible date in the policy, including earlier repayments.

The 12,740 second joins yield 735,875 choices. The exact-third control excludes 723,125 by columns and 6,752 more by values, leaving 5,998. A changed third reversal is worth testing on 274,262 choices. Of the 21,351 distinct vectors, the counts with zero, one, two or three negative entries are $1,1331,11862,8157$. Actual choices of dates give 3,786 attempts with exact third repayment and 290,598 with a different third repayment.

| Number of joins | No-overflow histories | Further histories using one overflow | Distinct strict orders | Strict orders at peak 31 | Strict orders at peak 32 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 90 | 0 | 90 | 72 | 18 |
| 2 | 3,788 | 312 | 3,788 | 3,068 | 720 |
| 3 | 192,164 | 28,704 | 192,148 | 162,952 | 29,196 |

A stronger equality holds on **all** completions, including those with overflow. The multiset of pairs returned is a permutation of the multiset taken. This was checked on completion without using it for pruning. For three joins there are 404 distinct strict orders with no changed return, 49,400 with a transposition, and 142,344 with all three returns changed. There is no single changed return. No additional starting word becomes feasible. Sixteen labeled histories duplicate another physical order. The physical replay checks all 196,026 distinct orders, sharing the 748 local witness calculations and the guard checks on 1,784 operation multisets.

**Effect on previous conclusions.** Under consistent signs, the XLIV and XLV zero counts are superseded by the split and join counts above. XLVI and XLVII still fail for a compulsory different split. XLVIII now completes 90. XLIX, L and LI each complete 254 histories, the 90 single returns plus 164 two-join exact returns. Changing only one inverse cannot raise that count. These corrections concern this population of duplicate events. The archived results with the old coordinates remain available. Neither the permutation property nor the exclusion of the 45 remaining first joins has been proved for arbitrarily many joins.

## Local feasibility, cover and representation

**Initializer repair.** Use the six [LI near-misses](../artifacts/campaign51/fold.json) with exactly two bad states after a merger. Keep the table fixed but let **all 512** origins change their starting state in common for both orders. For a chosen start, the set of arrivals consists of the two forced two-step prefixes followed by the closure of the final state under arbitrary suffixes. The actual state and the physical union mask both belong in the closure. A state may be unused, or must have a common answer across every arriving mask in each of 25 contexts.

[The complete test](fiftytwo/fold.py) uses one variable per locally viable origin/start and shares arrival indicators by state and mask. On a failed whole intersection learn the clause excluding that set of simultaneous arrivals. Check with and without coverage. In all six, each origin has at least one choice. In all six, **two origins already make the complete instance impossible**, even permitting unused states. The [small independent certificates](../artifacts/campaign52/fold.json) replay all 248 choices from either origin and then every surviving pair, bypassing the solver's screening. Origin 0 must start at state 0. Its incompatible partner is 141, 165 or 172 depending on the table. For example, 141 can start only in 234, 235 or 236. Combining with origin zero forces an empty answer at context 12 in states 210, 211 or 214 respectively. The conflicting mask pairs are $(470,479),(471,479),(478,479)$. There is no finite support price for changing just the initializer.

**The three marks.** On the recorded reset tree, paths $(2,0),(2,1),(2,2)$ have no exchangeable ancestor. They arrive with the second bit warm and no certificate after the choices at the root and $(2)$. Their requests include that bit and the reset fires regardless of the retained bit. The paid bit is contained in $(\mathrm{need}\cup\mathrm{keep})\cap\mathrm{warm}\setminus\mathrm{cert}$. The invariant supplies a lower bound of three regardless of how many other exchanges are changed.

[Tree recursion](fiftytwo/marks.py) composes subtrees by maximum height, sum of changes and union of marked positions. It checks all $2^{22}$ subsets, of which 1,572,864 meet height 18. The unrestricted exchange convention first attains three at three changes. A fourth cannot do better. **Under the older physical retention rule** the next retained set must come from warm or requested bits, and a nonempty request cannot keep nothing. Only 96 subsets remain and all require six marks. For instance at $(0,1)$ the warm set is empty and the only requested bit is the second. Substituting the other bit there was what removed a later paid mark. [Both ledgers](../artifacts/campaign52/marks.json) are retained so the cheaper result is not used as a physical schedule under the stronger rule.

**Retaining one bit.** In the first seven-state readiness block no common optimal execution is possible before reading. Nine questions split the block. The sizes are $1+6,2+5,3+4,4+3,5+2,6+1$ with multiplicities $1,2,1,1,3,1$. Three binary questions could only work via a $3+4$ or $4+3$ split. In either case the side of four has no depth-two solution even allowing free common executions. [The lower recursion](fiftytwo/eml.py) first exhausts the whole set of common optimal prefixes. A common execution clears the same bit from every history and is injective there, so a group exceeding $2^d$ cannot finish with $d$ reads. Otherwise one of the recorded splits must have two successful depth-$(d-1)$ children. This proves four are required. The other seven-state block admits three.

The [63 nontrivial binary partitions per block](../artifacts/campaign52/eml.json) give an optimum worst two further questions, total 13, after one retained bit. Three total binary answers are necessary by cardinality. With seven-bit operation addresses and a one-bit response, the two unassisted worst bills are 32 and 24. With the bit stored they both become 17, total 111 across the seven starts. This improves questioning but direct storage of a state number costs three. The partition function is public and the retained bit is available at initialization.

**Smooth search.** Exact continuation testing identifies seven intrinsically infeasible roots in the 13-edit panel. Of the six completable roots, four finish with six-step lookahead and the other two lose feasibility on the very first tie. On both, operation 19 is fatal and eight equally light alternatives permit completion. Increasing depth to ten on viable ties still loses both. Depth 18 on ties finishes all six in 64,948 inspected edges, compared with 78,469 for an added depth of 70. Looking 18 ahead everywhere uses only 49,717. [Charged traversals](../artifacts/campaign52/smooth.json) keep the independent continuation oracle outside the online choices. The first longer look can be cheaper because it prevents repeated exploration of doomed subtrees.

## A coupled probe can cost less stock

The [LI witness](../artifacts/campaign51/witness.json) has 18 distinct damaged cases. Each pair needs a common read after one of five domains fails. A response may split the remaining states into groups but each group must be coverable by that case's original number of goal sets. A ten-bit mask addresses one or both sites of each two-bit domain. We retain that rule and count installed sites, domains touched and response channels separately.

* One ordinary popcount leaves 14 impossible pairs across 41 failed pair/erasure tests.
* A signed difference of counts on disjoint domains leaves 11 pairs.
* Two distinct count channels, still on disjoint domains, leave four pairs with five failed tests.
* Let the two channels share sites on surviving domains. All 765 obligations clear. The previously failed tests need respectively three, one, three, three and one domains in the [recorded order](../artifacts/campaign52/witness.json). The three-domain tests need four installed sites each. Two domains would not suffice uniformly.

The minimum common installation now has **seven sites, uniquely mask 762**. For the lower bound grant both channels the entire restriction of the state to the surviving sites. A failure even with this partition excludes every coarser pair of readings. Test all stocks through size seven. Only 762 passes. Then [enumerate actual submask pairs](fiftytwo/witness.py) for every obligation using this stock. Each returned pair has a valid partition under both goal caps. This reduces installed width relative even to the earlier eight-site answer on just the old feasible pairs. It uses a more expensive observation. The two counts may each require multiple bits, and the menu is public. This comparison does not imply a lower bit cost.

## Propagating a change through a calendar

For the rotation model take two eight-date halves, retaining up to two optional records. After a spare assignment the adversary can spend part of a global budget $b\le2$ on expirations at a seam. The state includes the surviving ancestor tags. Concatenate a second copy, a different ordering, or the other price pattern, keeping the initial set, parent universe, rent and total length fixed.

Let $F$ be the full-period Bellman operator on seam states and budgets. It is monotone and commutes with uniform addition. Compute $V_h=F^h(0)$. Once the clean layer differs by a constant $\rho$ on every state between consecutive periods, subtract $h\rho$ to obtain $U_h$ with fixed clean layer $g$. Find an integer $D$ such that $W(u,b)=g(u)+bD$ dominates this first $U_h$ and $F(W)-\rho\le W$. These are finite checks on the actual transition tables. Thus $W$ bounds all future normalized values.

Induct on $b$. Once all lower layers are stationary, suppose $U_{j+1}(\cdot,b)\ge U_j(\cdot,b)$. No decision at budget $b$ depends on higher budgets. Monotonicity propagates the inequality indefinitely. Until stabilization at least one coordinate increases by at least one at every step. The transient from $j$ is bounded by
$$
 \sum_u(W(u,b)-U_j(u,b)).
$$
The bound uses seam geometry and budget, conditional on the clean increment, supersolution and first monotonicity check. It requires no general eventual-period theorem for games.

[All 432 checks](../artifacts/campaign52/rotations.json) have the first clean increment after one period. The largest $D$ used is 13, the largest layer bound 30. The exact transient is one or two for each identical concatenation. Changing the tariff gives 16 cases requiring three. There the first budget layer takes until period two and the second until period three. Comparing only the clean leading rate would miss the extra period. [Transition construction](fiftytwo/rotations.py).

## Order and physical identity

**Priority.** Fix only slot 1 or only slot 3 of the five-letter word, in zero-based indexing. In each of two physical graphs the reachable component has respectively 80 or 76 vertices, but only four different words. Any first unequal letter is among the four variable letters. Word ties use the physical label. For a common larger neighbor the test is existential over the available orders. Therefore the exact closure depends on the set of induced comparisons, including how one order ranks **both** neighbors. Multiplicity cannot affect existence.

[The computation](fiftytwo/priority.py) quotients all priorities again by their action on the four words. The two cases have eight and six possible orderings. All 255 and 63 nonempty sets occur. Summing the multiplicity of minimum-cost realizations over these sets gives 118,091 and 2,994 respectively per physical graph. There are 25 and seven distinct closures. Every membership bit is needed if the only permitted statistic is projection onto a subset of those bits and the target is the physical count. The proof of the quotient holds independently of those numbers.

**Receipts.** The registered first crossing $x\to y$ is an extra service in all four instances. Neither orientation is native to the input graph. Changing the availability of $y\to x$ is a change in permitted service. A second receipt may be requested at any other nonterminal site $z\ne y$, before absorbing delivery. With a fixed inventory compute distance to $x$ from the seeds, charge one for the forward crossing, then add distances from $y$ to $z$ and from $z$ to any terminal. Use a directed graph with no outgoing terminal edges, reversing it just for the last distances. Stationarity and no other consumed resources make this concatenation exact. Before the designated crossing no added reverse is used.

There are only two nonoriginal inventory kinds, one compulsory at $y$. For each reverse policy take the lower envelope of one- and two-kind prices $\ell_1+p,\ell_2+2p$ over $p\ge0$, omitting impossible branches. [All 213 second sites](../artifacts/campaign52/receipts.json) per instance have a constant strict-gain classification over the whole half-line. The counts are 71, 49, 71 and 49 in input order. At $z=x$ both kinds are required and the comparisons remain 9 versus 10 and 7 versus 8. The [site ledger](fiftytwo/receipts.py) retains every strict case with endpoints, slopes and breakpoints.
