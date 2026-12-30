# Campaign LVII · Which later decisions does a stored observation support?

[Registered questions](campaign57_plan.md) · [Geometry of Context](context/README.md) · [Replay tests](../test_composition57_choices.py)

Hold an observation fixed, change its legal follow-up, and demand a witness for each response. This chapter tests that idea in both directions. The predictions below are follow-ups to LVI and the explicitly linked pre-interruption LVII work.

## The exact price of the hidden mark

[Order-two game and bounds used below](campaign56_latermark.md) · [Finite certificates](fiftyseven/choicesmarks.py) · [Numbers](../artifacts/campaign57/choicesmarks.json)

With anonymous answers, fresh cells, flags shared across the join, hidden actual charges, two downstream substitutions, and nonnegative real tariffs, the supremum of $H-S$ is a maximum. For **every** first order it is
\[
 g_0=0,\qquad g_1=31/3,\qquad g_i=29i/(i+2)\quad(i\ge2).
\]
Only the first positive order is exceptional. I expected a significant gain from keeping invalid replies in the lower test. In fact **valid replies alone suffice** once the two-coordinate position is retained.

### Upper certificate

Use the LVI notation with row, column and pair prices $9,8,p$, first invalid charges $X=9+u,Y=8+v,Z=p+4$, and marked valid row fee $d$. Put $W=\max(X,Y)$ and $x=d-2p+25$. For two flags let $h,l$ be the individual downstream minima and $C(a,b)$ denote feasibility by a single tree. The following implications use only the order-two downstream graph.

* At $p\le17$ one has $C(h+9,l+9)$.
* At $p\ge17$, if $W>h-76$ and $x\le8$ one again has $C(h+9,l+9)$.
* At $p\ge17$, if $W>h-76$ and $x\ge8$ one has $C(h+10,h+10)$.
* At $p\ge17$ and $x\ge0$ one has $h\ge p+70$. If also $h<5p+2x-7$ then $C(h+10,h+10)$.

The checker even allows $h,l$ to be arbitrary attained upper bounds where needed. For each implication assert the premises including existence of the individual trees, then deny the common tree or inequality. At each vertex take the disjunction over legal requests of conjunctions over all replies. Accumulate ordinary integer cost, number of pairs and number of possible marked answers separately on the two coordinates. Include the first invalid surcharge just once. At the leaf compare both totals with the stated ceilings, or just one for an individual tree. In the small region keep the entire flag recursion. In the large region compare the minimum at 17 and 500 at **every** state below two flags. Equality at a value below 500 supplies a minimizing tree without paired requests there, so monotonicity fixes its value for every $p\ge17$. All five violation formulas are unsatisfiable. These checks use Z3 over the reals. No independent proof object is archived.

Either conclusion $C(h+9,l+9)$ immediately limits the loss to nine. For the other cases take $i\ge1$ and put
\[
 q=p-9,\quad R=25i+17+(i+1)d,\quad P=25i+p+id,\quad A=(2i+1)p .
\]
When $d>q$ put $e=d-q$ and use the LVI valid lower bound
\[
 S\ge h+P-\max(0,L-i,ix),\qquad L\le\min(e,\max(9,x-7)).
\]
The bound $L\le e$ uses the zero choice. In particular $ix\ge8$ implies $S\ge h+A$. With $x\ge0$, the paired prefix followed by $C(h+10,h+10)$ fits in $A+h+10$ whenever this tree exists. Indeed $Z+76=p+80\le h+10$ pays for the first flag, with the [last simple vote](campaign56_latermark.md#upper-bound-for-every-first-order) absorbing the second. This handles the remaining expensive-flag region.

Now $W\le h-76$. Repeating a flagged simple question fits the common allowance exactly. The LVI valid counts and $C(h+1,h+d+1)$ therefore give
\[
 H\le h+R+1,\qquad H\le h+P+\max(2,97-h-id).
\]
The 2 includes one possible unit on the rival path and one for the common tree. The other term is the flagged initial pair followed by rows and columns. For $d\le q$, $S\ge h+\min(R,P)$. If $P<R$, the excess is at most
$\max(2,\min(18+d-p,97-h-id))\le13/2$ by $p\ge17,h\ge85$. When $R\le P$ one unit suffices.

For $d>q$ and $ix\le8$, each of $0,L-i,ix$ is at most eight. Adding the first term 2 costs at most ten. Adding $97-h-id$ costs at most four, since $d>q\ge8$, $L\le d-q$ and $d-x=2p-25\ge9$.

Finally if $ix>8$, use the stronger LVI conclusion $C(h,h+d)$ at $x>0$. The rival valid excess is at most $8-7k-(i-k)d$ for $1\le k\le i$, hence at most $[i=1]$. The flagged initial pair costs no excess. Thus $H-S\le ix+[i=1]$. The last downstream implication either gives the ten-unit bound above or implies $h\ge5p+2x-7$. In the latter case the old balanced strategy $H\le A+5p+22$ gives the simultaneous upper bound $29-2x$. Maximizing the smaller affine bound gives exactly the announced result. For $i=0$ the mark is known.

### Matching witnesses

At $i=1$ use $(p,u,v,d)=(113,0,30,179)/3$. In thirds the terminal efficient pairs are $(600,779),(631,631),(724,545)$. The exact shown and hidden bills are $939/3,970/3$. For $2\le i\le8$ use $p=100,u=0,v=10,d=175+29/(i+2)$. Here the rival entry in the first terminal pair is **$h+122$**. Replacing the 122 by $d$ would change the experiment. In all witnesses $l\le h$ and $Z+76\le h$, so the paired strategy buys the shown result for at most $S_0=A+h$.

For each actual efficient terminal pair separately, restrict nature in the first game to two rows and two columns, valid replies, and a first row name of zero. Relabel columns in disclosure order. Keep the four remaining allowances, initially $i$, and whether any row has been named. A row, column or pair answer agreeing with a live cell decrements every disagreeing allowance, with $-1$ absorbing. Before the first row name restrict row-bearing replies to the first row. Both rows are still symmetric before then. Finish as soon as a single cell remains and charge its actual terminal coordinate. A request admitting an unchanged state cannot lower the value since nature may repeat that state at nonnegative cost. Any extra such request available in the full game can be deleted in this lower test. Every retained transcript with a surviving cell extends to a choice of that true cell in the original game. Early termination and fewer possible replies only help the controller.

Backward minimization over the three request types gives at least $S_0+g_i$ for **every** terminal pair, precisely that value for the best. This needs just 4,718 states per pair even at eight. The full graph also agrees at one through three. Combining the bounds gives attainment, and [the previous all-order proof](campaign56_latermark.md) handles $i\ge9$.

### A third substitution and a supplier

For order three downstream, $p\ge17$, the same finite implication test gives **$C(h+3,h+d+3)$**. Three is sharp even if $d\ge2p-25$. At $(20,10,40,28)$ the efficient menu is $(157,213),(160,160),(185,157)$. Both the one-unit and no-unit implications fail. The order-two control is $(120,120)$. This is a downstream theorem, leaving the full $(i,3)$ price open.

In the separate [three-game experiment](campaign56_markregion.md), move $x$ along $y=0$ in sixteenths. At $x=-3/16$ the four bills in sixteenths are $2877,2877,2877,2876$. At $-4/16$ they all equal 2872. At $+3/16$ the first three already differ, giving $2909,2909,2906,2903$. All reset controls are constant across the four purchase choices at each tested setting.

At the center and in quarter units, preserving the bracket difference and trace of a ceiling pair determines both ceilings. The two suppliers, indexed by last-game bills $(283,283)$ and $(286,280)$, have different feasible sets even under those observations. At $(457,451)$ the first accepts and the second refuses. Retaining one supplier bit is necessary and sufficient on this two-supplier domain. The archive gives the complete membership table on the 35 tested ceiling pairs and the two minimal menus, which decide arbitrary ceilings by upward closure. With worst-case loss one for a wrong accept/refuse and a charge $c$ for the bit, the deterministic price at this collision is $\min(1,c)$. This transfers a decision rule to the [gate experiment](campaign56_sharednodes.md). The earlier physical node masks and the activation fee there remain separate obligations. These are tests of scalar readings and supplied policies. They do not construct chiral factorization maps or realize game trees as physical gates.

## A finite correction for every spare count

[Calendar checker](fiftyseven/choicescalendars.py) · [Grids and graphs](../artifacts/campaign57/choicescalendars.json) · [Conservation law](campaign56_expiryflow.md#a-conservation-law)

The LVI splitting inequality puts the greatest deficit at any fixed grid total on a sequence of unit increments. The following recurrence gives the exact correction using $O(bc^2)$ integer steps, **independent of the denominator as an iteration count**. Let $F_b(n)$ be the deficit in grid units after $n$ increments of $1/Q$ beyond the terminal. Use $F_0=0$ with one intercept zero. For budgets $1,\ldots,b$, denote the preceding intercepts by $a'_h$. Set $t_c=0,\ a_c=bcQ$. Work downwards from $j=c-1$ through zero,
\[
 t_j=\max\left(t_{j+1},\min_{0\le h\le j}
  \left\lceil{a_{j+1}-a'_h-jQ\over j+1-h}\right\rceil\right),\qquad
 a_j=a_{j+1}-t_j.
\]
Use only existing predecessor lines. Then $F_b(n)=\max_j(a_j-jn)$. The first vanishing time is $t_0$, the finite delay beyond $bQ$ is $t_0-bQ$, and the block count includes one more for the terminal. This assumes positive unit reads, with no bound on inserted zero margins inferred.

Indeed the grid update subtracts $\lceil (F_b-F_{b-1})/Q\rceil$. Its values decrease from $c$ to zero and dominate the corresponding predecessor drops by the LVI order law. Thus the sequence is discretely convex. When constructing the first date of drop at most $j$, continue the current line of slope $-(j+1)$ until it falls to $F_{b-1}+jQ$ or below. At this first date an active predecessor line has slope magnitude at most $j$ by the drop ordering. Every earlier crossing with such a line would already certify the reduction. Taking the first crossing after $t_{j+1}$ gives the recurrence, including coincident dates for skipped slopes. Consecutive lines meet at the corresponding integer dates and are supports by convexity. A positive deficit chain cannot stabilize above zero since its first positive difference would decrease. Direct minimax calendars test 72 capacity/grid pairs through six budgets. Intercept tests include capacity 64 and denominator $10^{18}+3$.

For fixed finite budget and **real** total $S$, the exact supremum over finite partitions follows from the same recurrence. Set $Q=1$ and remove the ceiling signs to obtain rational intercepts $A_{b,j}$. The normalized supremum at $u=b-S$ is
\[
 V_b(u)=\max_j\{ju+A_{b,j}-bj\}.
\]
Indeed division of the grid recurrence by $Q$ gives these limits by induction over the finitely many slopes and budgets. For any fixed partition approximate its entries by grid points, use continuity of the finite update, and split to unit reads for the upper bound. For the reverse inequality take $\lfloor QS\rfloor$ unit reads and one remainder. Its effect on the deficit is at most $c/Q$ by the conservation law. Thus the finite-budget correction to the universal envelope is $V(u)-V_b(u)$ even when a maximizing finite partition does not exist.

The original common root already dominates arbitrary descendant losses. Merely admitting those shared ancestors leaves $c-1$ independent residual coordinates. To change the observation, divide $c=rq$ versions into $r$ sibling families of size $q$. One expiry removes the eleven mandatory versions and one adversely chosen family of held versions. Holding $t$ in total minimizes the largest possible loss at $\lceil t/r\rceil$ by balancing. Filling the last tier to $r\lceil t/r\rceil$ can only help. This is exactly the $q$-spare recurrence at effective margin $\min(ra,1)$. Above one, retaining all dominates. Hence there are **$q-1$** residual continuous coordinates given length and effective total. The lower bound pulls back every independent witness by $a\mapsto a/r$. This is a specified sibling model. The raw total cannot replace the effective total, as $(0,1)$ and $(1/2,1/2)$ at $r=q=2$ show. Direct checks minimize over all occupancy vectors on three small sibling systems.

## The price of merging punctured colorings

[The old three graphs](campaign56_oldtriangle.md) · [Replay](fiftyseven/choicescalendars.py) · [Libraries and per-vertex prices](../artifacts/campaign57/choicescalendars.json)

Fix a paid graph before installation. Install colorings of its vertex punctures, modulo a permutation of the three colors. Later receive the puncture, the free completion (triangle or any one edge), and the requested feasible single split. Require deletion witnesses at either endpoint too. My control was the largest single-completion requirement. Pooling **costs exactly three extra colorings in every type**, even though the number of usable colorings and the edge counts change.

| Type | Usable punctured colorings | Triangle, 01, 02, 12 separately | Joint minimum |
|---|---:|---|---:|
| 0 | 366 | 33, 28, 24, 25 | 36 |
| 1 | 208 | 27, 23, 23, 24 | 30 |
| 2 | 368 | 30, 25, 27, 24 | 33 |

Generate each proper coloring of the punctured paid graph once. Reject equal colors on any surviving free edge. A detached tip and the root can be filled precisely when each sees fewer than three colors among its neighbors, assigning free neighbors to the root. The [LVI split test](campaign56_oldtriangle.md#expand-delete-and-replay) determines which requests are feasible. Use the resulting coverage masks per puncture. Drop dominated masks, pick a remaining request, try each mask covering it and recurse on the uncovered requests. The punctures are separate purchases, so these exact minima add.

For a singleton tip the root's only possible color is the color across the detached edge. Any other available color would color the impossible unsplit completion. Filling with that color certifies deletion. The checker also tests both endpoints literally for each deletion. Conversely, in the chosen minimum dictionary for each graph every nonterminal pair that is never observed equal, ignoring omitted vertices, is exactly a paid edge. Here “nonterminal pair” excludes only pairs of two terminals. The full usable library gives the same inverse. This demonstrates existence of a minimum library recovering the graph. Necessity for every minimum library remains open.

## A paid preview before choosing the angular instrument

[Fixed prefix](fiftyseven/choicespilots.py) · [Adaptive preview](fiftyseven/choicesadaptive.py) · [Prefix bills](../artifacts/campaign57/choicespilots.json) · [Trees](../artifacts/campaign57/choicesadaptive.json)

Use the [LVI protocol](campaign56_anglepick.md) on the same 64 training and 64 held charts, each paired with its reverse. Also permute each bin to its even zero-based positions followed by its odd positions and pair with the reverse. All observations still reserve two positions per bin with charged blanks. The additional instrument is a **paid preview** of any of the ten reserved signs before making a purchase. It gives no order flag. Charge every preview separately, with no refund for a later ordinary pilot, and keep count purchase before the ordinary pilots. Each leaf selects one of the pooled, forward or reverse training fits and one of B,S,F,FS. Ordinary count and pilot fees are one fifth. The primary rent is seven fifths.

At each training subset compare the cheapest terminal sum to each permitted next preview, charging the preview fee times subset size plus the optimal child sums. Ignore constant adaptive questions, which cannot improve the training bill. In a fixed prefix keep even the constant positions. Use bin order $1,2,3,0,4$ for the first signs then again for the second signs. Ties prefer fewer calls, then the earlier tested choice. An unseen answer falls back to the best training menu at its parent and still pays. A preview program with ordinary bill $b$, $n>0$ previews and no-preview baseline $B$ pays strictly at prices below $(B-b)/n$. Starting at price zero and iterating this quotient for each winner terminates at the largest such fraction, since ratios strictly increase until no positive improvement remains.

| Paired orders | Fixed break-even | Adaptive break-even | Training at unit preview, fixed / adaptive | Held, fixed / adaptive | Held pooled B |
|---|---:|---:|---:|---:|---:|
| Supplied | $9/17$ | $268/311$ | 3115 / 3115 | 4688 / 4688 | 4090 |
| Even then odd | $116/139$ | $115/104$ | 3001 / 2965 | 4686 / 4798 | 4300 |

The prediction that three first signs could pay at the training price failed. In the second experiment the adaptive winner first reads bin 0, improving training by 36 but losing 112 on transfer against the no-preview menu. At half a fifth in supplied order the selected first read is the **second** sign of bin 1. Its held bill is $4192+414/2=4399$. No ten reserved signs can always identify the order. The held samples contain five and one paired charts respectively with completely identical pilots. Even when chart identity is withheld, the minimum numbers of mistakes from overlaps of the two empirical word histograms are ten and two. The first three supplied signs leave 20 coincident pairs and a minimum 50 mistakes without chart identity.

The unit-price supplied control reproduces the paid F versus paid S difference of $-113$ fifths, and $+15$ if only F pays for order. Keep the [two previous failed forecasts and chart controls](campaign56_angleseries.md). Return the actual differing action counts, rents and sensor fees to the [nearest-distance calculation](campaign56_anglepick.md#returning-the-actual-decisions-to-inspection). At integer preview prices the three-sign inspection recursion and formula agree throughout. For the supplied unit comparison to pooled B the initial summed worst regret 1266 becomes 665 with 133 inspections at five fifths. The paired charts are reused. This transfer test does not provide an independent new population estimate.

## Reusable Walsh lists at a positive fee

[Recurrence and installation test](fiftyseven/choiceslists.py) · [Fifteen suspect sets](../artifacts/campaign57/choiceslists.json) · [One-use controls](campaign55_stalerows.md) · [Physical population](campaign56_refreshlist.md)

Keep a fixed list across $k$ services with fresh words. First suppose each posting independently admits at most one stale member of a known suspect set. Each installed slot is filled once per service at fee $p$ measured in raw questions. Exposed writes share the reply error. Verified writes are faithful.

For each list let $L$ be the one-service minimax depth and $T$ the least bound on truthful paths in a robust service, giving spent-only subtrees unlimited depth. Optimize the two minima separately over all lists of at most $n$ slots. The test revealed that at **every** budget a single list and policy attain both bounds simultaneously. Thus at a frontier point the exact worst bill is
\[
 (k-1)T+L+knp\qquad\text{or, with reset,}\qquad kL+knp .
\]
Minimize over the rows. For example, the following lists give $(n,L,T)$ for unassisted service.

| Objective | Verified | Exposed |
|---|---|---|
| Exact | (0,11,10), (2,9,8), (4,5,4) | (0,11,10), (2,9,8), (4,8,6), (6,7,6), (8,5,4) |
| Loss one | (0,5,4), (2,3,2) | (0,5,4), (2,4,4), (4,3,2) |

The expected one-unit difference fails in both directions. For $k=2,p=11/16$, four exposed writes, one per address, uniquely minimize the exact shared-error bill at $312/16$. At reset two writes win at $332/16$, beating the eight-write choice at $336/16$. At this same price a two-bit clue subject to one separate flip lowers the optimal shared bill to $276/16$ before charging the clue. Testing the 64 encodings with the first group at zero leaves precisely six permutations of the other three symbols. Every received word permits a triple, whose best response here buys six slots. This reverses an installed-list calculation into a noisy-clue requirement.

### Why these are exact

Retain every one of the 704 LV lists with repetitions and every compatible root $(X,U)$, with $X$ the possible words and $U$ those that remain honest. A raw answer supported on $B$ gives $((X\cap B)\cup U,U\cap B)$. End only on an action common to **all** of $X$. To compute $T$ alone allow immediate success on $U=\varnothing$, since the now faithful bits identify the word. Disable the padded leaf lower bound there and throughout this auxiliary game. To check attainment test depth $L$ with a surcharge $L-T$ on every terminal having $U\ne\varnothing$. This directly adapts the stop-field comparison, with the charge now buying a future service. Keep the usual whole-intersection rule even when every pair agrees. The archive uses LV's $L$ values on 394 roots for each objective and gives all new truthful tests in the same batched order. Repetitions beyond three provide no additional information since three exposed reads give truth and a disagreement certifies the spent error.

For necessity, nature may keep every service truthful until the last, forcing at least $T$ each time and leaving a full one-use game. Conversely the simultaneous policy has depth at most $T$ on every honest service and $L$ on the sole possible damaged service. With resets each one-use maximum can be forced independently.

### What must be durable?

At minimum raw depth one verified or two exposed slots per selected address suffice by the [previous proof](campaign56_refreshlist.md). To certify each selected OR **before raw questions**, three exposed copies are necessary and sufficient. For a required group choose a weight-two true mask missing that bit and its weight-three extension. Both fit the first posting with at most one stale entry and all other addresses agree. One error confuses one or two copies. This is the difference between a service response and an individually certified slot.

If the original clue names a singleton but subsequent damage may add a new address anywhere while the old posting stays damaged, permit up to the two errors, including the case that one damaged position happens to return the truth. Then at $k\ge2$ the final service still contains all four singleton-location alternatives on a truthful earlier history. The sharp minimum raw prices and the minimum installations attaining them are thus the unassisted [LVI endpoints](campaign56_refreshlist.md). Refreshing all required addresses tolerates even both wrong postings. For example the durable exact installation rises from three to twelve exposed slots if all four addresses must be certified before raw reads. The intermediate paid frontier above uses one stale entry per posting. It does not silently apply to the more general accumulated damage contract.

## Adaptive intervals and an intermediate capacity

[Search](fiftyseven/choicesboxes.py) · [Policies and hard branches](../artifacts/campaign57/choicesboxes.json) · [Previous fixed panels](campaign56_hintcuts.md)

Use the 14-bit reading word, free total and delayed flags on windows $(65,70,3),(68,71,3)$. A question may select the next interval from earlier answers. The protocol is named after the counts, with one optional binary question along the way. Each response must therefore work for every remaining rule and flag. With **no hint** the fixed seven counts become exactly **five**. A real deadline comparison at any chosen point still needs **five**. An arbitrary bit needs **four**, attainable even after first counting $[1,3)$ in zero-based half-open coordinates. Thus the original four-versus-six gap shrinks to one. The prediction of a drop below six succeeds without buying the comparison.

For the upper bounds retain positions 1,2,8,9,10,11 and the number of ones on 3 through 7. These 384 signatures need no free total. The archived trees are verified on all 16,384 words and every flag. For the arbitrary bit distinguish $Y$ from $S,X$ after the common first count. For the lower bound fix positions 6,7 to one and 5,13 to zero, with five ones among the ten remaining positions. Every word has public total seven. All intervals collapse to 45 distinct informative partitions of these 252 words. A state retains a set of words, a set of rules, remaining counts and the bit permission. Stop if every remaining truth table is constant. Otherwise try every informative interval and require success on every nonempty answer. Permit asking the bit before **any** interval, also before the first or after the last. The only possible real splits isolate $X$ or $S$ since the rules are strictly nested. The search rejects depth four with this permission and depth three even for $Y$ alone. The certificate identifies a bad first answer for each interval at depth four. An arbitrary partition of three classes need not be a threshold on the observed quantity.

### Paying an intermediate calendar

The [uncrossing proof](campaign56_hintcuts.md#intermediate-programs-at-every-span) still works for separate middle caps on sums of positional fees $c_i(u)$ if, for every precedence $i<j$ and $u<v$,
\[
 c_i(u)+c_j(v)\le c_i(v)+c_j(u).
\]
Each repaired date pays weakly less. Without this Monge condition a single adjacent exchange can already matter.

On the actual dependency $58<68$ permit window 57–68 with radius 11 and then 58–59 with radius one. The final assignment swaps jobs 59 and 68 from the identity. At the middle date require job 68 by position 58, equivalent to a cap zero on its tardiness indicator. There are exactly two possible middle assignments, the final one and its swap at 58–59. The first is legal but costs one. The second meets the cap but inverts the dependency. The cap itself admits an executable middle assignment by sending jobs 57,58,68 to 68,57,58 respectively, which cannot reach this final assignment. Raising the cap by one restores the endpoint. The original noncontiguous 43/46 failure is replayed separately. This establishes a sufficient condition and a counterexample to unrestricted repair, leaving necessity on a given job set open.

## No longer dispatch route beats 35

[Diagnostic contract and shortest witness](campaign56_shortmoves.md) · [Proof and optimization](fiftyseven/choicesalarms.py) · [Scripts and prices at each date](../artifacts/campaign57/choicesalarms.json)

On $1\to2$ at 1,016 the advance-warning peak of 35 is **global**. There is also a single 58-edit path simultaneously minimizing both sums among shortest paths, with immediate and persistent totals **1316 and 1707**, including initial, release and terminal dates.

The prediction was that six inseparable inputs to the new split provide a barrier even for detours. Any release leaves a triple of installed positions. A filled triple needs at most 1,016 states only in the two cases
\[
 B=\{(4,243),(4,319),(64,245)\},\qquad
 F=\{(4,243),(4,319),(16,319)\}.
\]
Exhaust all legally supported triples using names present in the signed terms. A triple involving another name reduces to at most two contributing positions and costs at least 1,022. Filling only relaxes the state and diagnostic constraints by monotonicity of the underlying identifications. At the start only $B$ can be released and at the finish only $F$ can. Choose the last $B$ before the first $F$. Between these two releases the installed four must be the union.

Every term using the incoming redirects of $(16,319)$ includes the same group of six bits. At the $B$ release they are off. At $F$ they are all on because all six are immediately critical on the saturated triple. Consider the instant just before their **last** completion. The five active members persist from that instant to $F$. No term using this new split is yet active. The old triple can only be less supplied than full $B$, whose immediate list has size 30 and is disjoint from the five. Thus all 35 are required together. Overwriting an earlier address cannot evade this last completion. The LVI order attains 35.

For sums on shortest paths the changed rows force 13 removals, a release, 30 toggles in either direction, a release and 13 additions. Between fixed planes retain every monotone interleaving. Group toggles by equal membership in all signed terms. Within a group every permutation is equivalent, and the ten mixed-direction bits in the middle belong to no term and are never harmful. At a state $Y$ the immediate objective adds $|D(Y)|$ to the best suffix. For persistence retain the least sum **for each exact entering guard set**, pulling $Z$ back by $D(Y)\cup(Y\cap Z)$. Filling $F$ fixes $D(F)$ for the last release because future additions can only decrease diagnostics. The computed middle entrance is always $D(B)$, so the three minima compose. The group search visits 480, 11,704 and 480 states. Immediate phase minima are $326,664,326$ and persistent minima $420,961,326$. The immediate optimizer also attains the latter. Another persistent optimizer spends 1450 on immediate guards. As a physical control all 79 actual edits of $2\to3$ at 1,021 replay with zero charged prefix guards under both definitions.

## How long may a public read fail?

[Compiler construction](campaign57_groups.md) · [Debt and cyclic observations](campaign57_readings.md) · [New route prices](fiftyseven/choicesbridges.py) · [Witnesses and covers](../artifacts/campaign57/choicesbridges.json)

The [pre-interruption classification](campaign57_allstart.md) shows that early payment saves one edit on 31,881,600 of 523,560,960 starts and never more. Program 1874 at reserve 22 with the second tariff separately realizes the three-component obstruction on an unreplicated six-edit optimum. Its 144 first-destination orders at reserve 14 give three components despite all fifteen pairs being swappable. The branch and second tariff in the [original proof](campaign57_groups.md) matter when the destination is free. On stock 506 the [charged exchange analysis](campaign57_scans.md) improves $(346,170)$ to $(346,163)$ with one adjacent exchange and attains $(326,139)$ by span 23. On 539 the two measured debts and the compiler's opening-pair condition yield three components. Moving a public read between dates two and four connects 120 and 240 orders respectively under the shared-date edge rule.

Keep the read **fixed at two**, but price failure at each intermediate vertex in a route of adjacent swaps. The compiler charge is the number of incomplete pairs, the stock charge the sum of the two named debts. Zero characterizes the corresponding public success set. The compiler counts for two instructions $a,b$ use $a+b-2ab$ for arrival indicators and $f+a+b-(f+2)ab$ for the excess with $f=5,5,3$ on the three pairs. This signed-incidence test agrees with the physical prices on every prefix of all 720 orders at reserve 16. The three individual prefix excesses 8, 10, 15 at date two show why testing exact equality to 8 misses a complete pair. The stock indicators use $+1$ at $A,B$ and $-1$ at $a,b$, verified against every intermediate true debt in 176 orders.

| End components | Minimum peak | Fewest failed dates at this peak | Sum of charges | Swaps at these minima |
|---|---:|---:|---:|---:|
| Compiler, any two | 2 | 3 | 6 | 4 |
| 539, Aa to DC or Bb to DC | 1 | 3 | 3 | 4 |
| 539, Aa to Bb | 1 | 6 | 6 | 12 |

For each allowed peak, start at all vertices of the first component and use nonnegative lexicographic path costs, charging the arrival vertex and one swap. The predicted bypass through DC exists. In fact no vertex in the paid stock window has both measured debts present on date two. The two measurements have the same number of zero classes, with sharply different repair costs. This gives a reverse test for dispatch. A peak on shorter paths can be global for an incidence reason, whereas the required duration of the violation needs its own certificate.

### Comparing the installed menus on 538

The [one-choice exhaustion](campaign57_onechoice.md) requires at least two distinct exterior signed terms on any improvement over 65. It leaves simultaneous use and the conjectured lower bound of 63 open. The [first-exit test](campaign57_exits.md) and [priced excursions](campaign57_outwalk.md) address a different question. Use the latter's exact common-prefix families for the 64 attainable terms. Offer at most $m$ different prefix instructions before the exact term is known, with a choice among those instructions based on a coarse label. Require the exact individual excursion minimum and allow each singleton its own private word.

| Number of choices | 1 | 2 | 3 | 4 | 8 | 16 | 32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Latest full service on 65 | 27 | 32 | 35 | 37 | 43 | 69 | 85 |
| Latest full service on 206 | 75 | 79 | 79 | 80 | 139 | 158 | 177 |

At each distinct cutoff take the inclusion-maximal remaining masks plus private singletons. Branch on a client with few covering masks and recurse after removing each possible cover. At **every** cutoff a separate greedy choice of clients with no two sharing a mask matches the minimum. Thus the archived covers and packings certify the table without trusting optimal search. This transfers the punctured-coloring dictionary to a physical prefix problem. In reverse it asks whether an equally short pairwise certificate exists for those graph libraries. Equality here is specific to the full 64-client population. The earlier three-client counterexample at date 43 still rules out replacing the actual masks by pair tests on arbitrary subfamilies.

## Exposed stop prices on the two larger trees

[Interrogation and placement tests](fiftyseven/choicesprices.py) · [Books and date witnesses](../artifacts/campaign57/choicesprices.json) · [Earlier reliable trees](campaign55_stopaddress.md) · [Framing contract](campaign56_paidlength.md)

On the installed interrogations of 210 and 280 clients the exposed prices are exact **even allowing every compatible leaf decision to be reselected**. The header alone determines length. Charge $b\lambda$ additionally for a width $b$ header.

| Multiplicities | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4,2,2 | 19 | 19 | 19 | 18 | 18 | 17 | 16 |
| 3,3,2 | 18 | 18 | 18 | 17 | 17 | 15 | 15 |

Intersect all physical decisions feeding each leaf. Each alternative decision can be normalized to one accepted on a superset of clients. For every label the largest truthful depth in the old tree is still attained at a leaf forcing that normalized label. For every label a spent-only leaf forces it at depth 12. Thus the original truthful vector and every spent deadline bind jointly. Within each length, protected words require disjoint closed one-balls. If $k$ lengths carry protected words, only $2^b-(b+1)k$ addresses can be spent-only. Assign the short protected words first to the largest truthful depths. At total budget $C$, every assignment with length above $C-12$ requires one further raw word below or at that cutoff. Count the spare words outside protected balls in the short lengths, then add all raw slots at the largest available remaining short lengths up to the address limit. These counts suffice and are necessary. As in LV a longer-than-fixed protection can be coalesced at the fixed width for every strict improvement. The checker replays every lie, exposed header error and payload error.

The unrestricted problem admits a separate lower bound. On a truthful transcript let $U$ denote the remaining honest explanations, $X$ all possible explanations. For the truthful deadline alone, release every history with $U$ empty. Otherwise still demand one decision common to $X$. With $t>0$ interrogations left the ordinary noiseless problem on $U$ must be solvable within $t-1$. Indeed the entire parent $U$ remains possible on either last answer. A truthful last answer can only finish if all those clients have a common decision. The recursion tries every nonconstant equality, with child masks $((X\cap B)\cup U,U\cap B)$ for answer support $B$. The checker rejects truthful depth eight on 4,2,2 and nine on 3,3,2. With two exposed header bits only one protected length fits, giving a global lower bound of 16 on each. Widths zero and one are globally sharp by the fixed-width argument. For wider fields the displayed entries are installed-tree upper bounds on unrestricted interrogation. A full replacement-tree trial was stopped for thermal load. No lower bound is inferred from that stop.

### Which neighboring names matter?

Fix the positions of two fourfold names. With any number of extra pairs, mark each outside position by whether it is the first or second occurrence. These are precisely balanced parenthesis words, by pairing each second occurrence with any earlier unused first. Each first occurrence is eligible at rates 190 or 380. Two eligible outside positions always belong to different labels. Hence an optimal calendar depends on those parentheses, with **no** need to know their matching. This gives a converse test for variation. Try swaps of an adjacent close and open in the outside subsequence, keeping the longer labels anchored. Each valid swap is physically realizable on some matching, and moving openings earlier connects all the words to the one with every opening first. A response change anywhere therefore occurs on one such neighboring pair. For two outside pairs there are just the words ()() and (()), corresponding to the three physical matchings.

Score each eligible adjacent date in both orientations using the [physical local table](campaign56_firstfour.md#derivation-from-the-physical-prices). For four writes add the largest single marginal over still unused eligible dates. The table therefore gives a finite exact test for each edge of this graph, with no search over matching assignments. If the first two occurrences of a fourfold name are adjacent, exactly those dates win for three and four writes, saving 2195 and 3485. Without such a pair, adjacent second and third occurrences win at four writes for 3230. The best split with three writes on one name and the fourth on another gives at most $2195+614$, and two on each at most $2\cdot1228$. The archive checks both orientations on 4,4,2 and 4,4,3 controls and all 17,325 supports of 4,4,2,2 up to relabeling, including three matchings on each support.

The two outside-pair strata change the winning date set on **1,387** supports with three writes and **460** with four. For example, switch `030310101122` to `030210101132`. Only the matching on the four outside positions changes. The first date set $\{1,5\}$ becomes $\{1,4,5\}$ at both budgets. The best savings remain 1418 and 2385. Thus recording a scalar optimal value can lose a newly available response even under this one local change.

## The connections to keep testing

The same **choice of when evidence is needed** now has measurable effects across the lines.

* The Walsh optimizer makes truthful depth a terminal price in another service. The reverse deadline argument prunes the larger equality games without imposing a price on a spent-only continuation. The next transfer is to ask which *subset* of future services needs a trustworthy bit.
* A stored coloring, an excursion prefix and a supplied response tree all represent sets of later requests that can share one physical witness. A minimum cover can sometimes be proved by pairwise packing, as on the complete 538 population. On its restricted requests a triple obstruction survives, and for chiral prices the same advertised ceilings can hide different supplier memberships. These give controls to prevent replacing a common witness by pairwise compatibility.
* Signed incidence controls both current and future exposure. Last completion of a six-address group makes a detour futile in dispatch. In the compiler and in 539, projection to a public response leaves three components but forgets whether two components can touch without the third. The first-appearance marks of the shorter names turn the comparison calendar into another order graph, whose edges can be tested using physical prices.
* The interval panels and angular experiment test whether timing and adaptivity change the cost of the same observations. Adaptivity improves the exact worst-case answer on the interval example. A better priced training tree can still fail when transferred to held angular orders. The fixed-tree inverse, the worst-case policy and a statistical prediction should therefore be reported separately.

### Replaying the chapter

Use Python with the campaign environment, Z3, NumPy and a C++20 compiler. The common driver takes `python -B -m composition.campaign57 choicesmarks` and the other eight panel names below. The `choicesbridges` replay reads `groups` and `outwalk` from the specified LVII inputs directory. Run `python -B -m composition.fiftyseven.choicesmarks` and replace the suffix `marks` by `adaptive`, `pilots`, `calendars`, `alarms`, `bridges`, `boxes`, `lists` and `prices`. The default compares to each archived JSON byte for byte. `--write` regenerates that file. The native deadline and list tests build only temporary executables. Use [the small independent checks](../test_composition57_choices.py) for selected witnesses and lower certificates.

## Outcomes for the campaign register

| ID | Actual outcome | Evidence |
|---|---|---|
| `chiral` | The exact hidden-mark loss at $(i,2)$ is $31/3$ at one and $29i/(i+2)$ for every $i\ge2$. At order three downstream the sharp simultaneous slack is three for $p\ge17$. | [Restricted ballots and terminal implications](campaign57_choices.md#the-exact-price-of-the-hidden-mark) |
| `comparisons` | Exposed stop prices on the two installed larger trees are $19,19,19,18,18,17,16$ and $18,18,18,17,17,15,15$ even under leaf reassignment. Truthful paths need at least nine and ten questions on arbitrary trees. Pair matching can be forgotten behind two fourfold names. | [Deadline and neighboring-stratum tests](campaign57_choices.md#exposed-stop-prices-on-the-two-larger-trees) |
| `walsh` | At all 60 suspect and instrument settings one installation attains both truthful and last-service optima for every budget. At two services and fee $11/16$, four exposed writes win exact shared service. Durable correction before raw replies needs three per selected address. | [Paid lists](campaign57_choices.md#reusable-walsh-lists-at-a-positive-fee) |
| `rotations` | Integer intercepts give the exact transient correction at all capacities and denominators. Expiry of one of $r$ sibling families of $q$ versions leaves $q-1$ residual coordinates at fixed effective sum. | [Slope transitions and ancestor tests](campaign57_choices.md#a-finite-correction-for-every-spare-count) |
| `target-code` | Single installed dictionaries for all four completions, every feasible single split and all paid deletions cost 36, 30 and 33. Each chosen minimum library also recovers its entire paid graph. | [Witness covers and inverse](campaign57_choices.md#the-price-of-merging-punctured-colorings) |
| `angles` | Arbitrary next previews raise training break-even from $9/17$ to $268/311$ in supplied order. On even-odd permutations a unit preview saves 36 on training but loses 112 on transfer. | [Preview trees and failed predictions](campaign57_choices.md#a-paid-preview-before-choosing-the-angular-instrument) |
| `boxes` | Adaptive intervals cost five with or without one real comparison and four with an arbitrary bit. Monge calendar fees preserve uncrossing. One late job and an adjacent exchange suffice to violate it under a general capacity. | [Hard public total and intermediate calendars](campaign57_choices.md#adaptive-intervals-and-an-intermediate-capacity) |
| `compiler` | Early payment saves one on 31,881,600 starts. A single shortest six-edit repair family realizes three classes. Connecting any two opening classes needs three failed reads and four swaps. | [Population](campaign57_allstart.md) · [Unreplicated example](campaign57_groups.md) · [Priced bridges](campaign57_choices.md#how-long-may-a-public-read-fail) |
| `dispatch` | No longer route improves the persistent peak of 35. A 58-edit path simultaneously minimizes both shortest-path sums at 1316 and 1707. | [Last completion and two objectives](campaign57_choices.md#no-longer-dispatch-route-beats-35) |
| `stock` | On 538 a gain needs two distinct exterior terms. Packing certifies every full-population menu cutoff. On 506 span 23 attains 326 total and base 139. On 539 moving between Aa and Bb needs six failed public dates. | [One exterior](campaign57_onechoice.md) · [Billed orders](campaign57_scans.md) · [Menus and debts](campaign57_choices.md#how-long-may-a-public-read-fail) |

## Next scoped questions

| ID | Question | Control and return experiment |
|---|---|---|
| `chiral` | Test the candidate tail $28i/(i+3)$ for the $(i,3)$ loss using the four-cell adversary. Does a third prefix exception appear? | Preserve the slack-three obstruction. Price the supplier bit against an actual gate activation. |
| `comparisons` | Close unrestricted exposed-width prices on 4,2,2 and 3,3,2 using joint deadlines on proper action subsets. Which ballot-path edges survive a third shorter name? | Keep the installed optima and truthful bounds. Test the same projection on Walsh across unequal service menus. |
| `walsh` | Optimize every positive write price under persistent old damage plus a new arbitrary fault and price durability after raw inspection. | Test truthful compatibility across services, retaining the two-bit control and three-copy local obstruction. |
| `rotations` | Find the dimension and delay when ancestor families overlap and a single loss can hit two related families. | Compare the effective $q$-spare recurrence and return the first discrepancy to the physical catalogue. |
| `target-code` | Does every minimum dictionary recover its graph? When does a disjoint packing prove minimum size? | Test all three representatives, then transfer a failing subfamily to the signed prefix problem. |
| `angles` | Does a genuinely reused preview buy held performance on fresh charts? | Preserve count timing, charge blank calls and report both old order failures together with changed inspection regret. |
| `boxes` | Characterize the middle bills that preserve every endpoint on a given dependency graph. Find the first adaptive split gap over the old window census. | Keep the deadline and 43/46 controls. Return a failing paid window to the compiler. |
| `compiler` | At a fixed price compare groups by the least duration of a failed read and by the set of allowable intervening components. | Retain the unrestricted six-edit example and test whether a temporary group cuts peak on another program. |
| `dispatch` | What is the length and cumulative guard frontier under bounded persistence or paid overwrites? | Preserve 79 with zero prefix guards. Seek a release plane without the six-input barrier and transfer it to a paid compiler read. |
| `stock` | Can sequential use of several exterior labels improve 65 without overlap? Is 63 forced? | Preserve distinct insertion, reordering and deletion controls. Identify the first subpopulation with a nontrivial gap between cover and packing at every deadline. |

## Research omissions and constraints

### Policy restrictions

None encountered in these ten lines.

### Interrupted investigations

The previously paused compiler and stock panels are credited at their source links. A trial of a replacement interrogation with protected length seven or six and bill 16 was stopped when it sustained excessive laptop heat. It supplied no proof of feasibility or exclusion. The pricing chapter retains the smaller truthful deadline projections and the exact installed tests. A thermally stalled replay was restarted with the lead's gentler pacing.

### Mathematical obstacles

For comparisons the arbitrary interrogation and exposed header frontier is open beyond width one. The installed books need all longest truthful labels jointly, but a new question order can change those deadlines. For stock the one-term exclusion bounds the number of distinct exterior terms over time. It does not force overlap, prove 63 or optimize unbounded reorder on 506. For chiral prices the order-three slack is a terminal result, and supplier disclosure tests a current coefficient and stated ceilings. Configuration-space factorization and the full new hidden-mark maximum remain open.

### Technical limitations

The mark checks use exact real linear arithmetic with an SMT solver and finite recursions. The Walsh and stop-field tests adapt the prior C++ decision procedures. These are reproducible computations without separately checked formal proof objects. The held angular population is reused with changed exposures. The observed losses measure transfer under the frozen rules, without a population guarantee.

### Scope deviations

The sibling expiry model specifies which versions one ancestor can damage. Other overlapping damage models are open. Durable slots are priced before raw inspection. For accumulated Walsh damage the proven results concern endpoint installations and their raw service minima. The positive-fee tradeoff for intermediate budgets uses one stale entry per service. The angular preview is charged separately even when a later sensor returns the same observation. No fee is assigned to constructing a shared instrument or to the statistical fitting work. The next scoped questions retain the unresolved distinctions.
