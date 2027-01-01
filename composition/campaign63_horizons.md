# LXIII · When may a choice be changed in the middle of the journey?

[Predictions](campaign63_horizons_predictions.md) · [Study contract](context/README.md) · [Previous questions](campaign62_horizons.md)

## Two permanently eligible answers suffice

Use the [directed receipts](campaign59_durable.md#which-counters-disappear-on-a-directed-graph) with one lifetime veto. Both answers are always eligible. Even a unique winner at every vertex, binary observations, simple outdegree two at each nonterminal, and permission to delete **either** outgoing edge without changing the observation on the survivor leave eventual bounded readership undecidable.

Give answer zero score zero. Write $h$ for completed instructions, $x$ for the register being tested. The following is the complete list of scores of answer one. Dependence of the affine forms on the vertex is allowed as in the original problem.

* At program vertices use $-2+(2h+1)/N$. This tests $h\ge N$.
* For a guess of zero put $F=2x-1$, for a guess of positive put $F=1-2x$. At the second member of each hidden continuation pair use $F$. At the second member of the hidden terminal pair use $-F$.
* Everywhere else use $-1$.

The scores never tie, even on illegal computations. If desired store only nonnegative receipt increments, using separate positive and negative tallies for a register and subtracting them in its score.

Here is the entire use of [the preceding reduction](campaign62_horizons.md#a-single-optionally-timed-veto-is-enough). At a nonhalting instruction show a binary guess, including a dummy test on an always-zero register for a deterministic update. Show two branches $C,D$. On $C$ give two successive binary choices with each pair hidden. Use distinct vertices $P_0,P_1$ then $Q_0,Q_1$ for their destinations. The second choice is possible from either first destination. From each $Q_i$ go to either of two copies of the next program vertex with the identical guessed update including $h\gets h+1$. On $D$ give a single hidden pair of terminal vertices. All hidden choices are between distinct successors with one observation. All intervening scores are evaluated before the guessed update.

A wrong guess on the truthful prefix forces deletion of $C$ since both hidden choices there would have to be forced. This leaves equal terminal answers at $D$. A correct guess prohibits deleting $C$ since $D$ would then require another deletion. The adversary can therefore proceed along the truthful path. At the guess itself a reader deleting the correct guess would already have spent its only veto before a wrong guess. When it leaves both, choose the one where it leaves $C$, and elsewhere the first available truthful successor. This is a deterministic function of the finite graph control and reader state with its spent flag. Any repeat at program vertices before the first change of their score sign would preclude that change. A nonhalting run hence requires unbounded size as $N$ increases. A halting run unrolls to a finite reader once $N$ exceeds the instruction count. Spend on a wrong guess to remove $C$, or on $D$ after a correct guess.

A fixed bound on reader size or on the last allowed deletion date, including mandatory root expenditure, is still decidable by the [finite scripts and residue tests](campaign62_horizons.md#a-single-optionally-timed-veto-is-enough). The proof uses the vertex-dependent scores. It does not imply undecidability for the old two-lane tariff.

## A quota-three excess of at most twice the unrestricted distance

Keep the [provisional journey with positive block cap](campaign59_renewals.md#a-linear-upper-bound-and-an-exact-test-for-a-finite-price). The layer of an edge depends on its endpoint colours. Each physical swap interchanges two right endpoints. With $d$ layers, a legal early edge per layer, $2d$ free late pairings, a legal three-per-layer target and cap $B\ge1$, let $D\le d$ denote the unrestricted endpoint distance. On **every finite instance** the number of extra swaps above $D$ is at most $2D$ provided a finite journey exists, equivalently $H\le B+1$ below. This improves [the previous bound](campaign61_horizons_repair.md) of $\lfloor17d/7\rfloor$. The fixed-cap lower family with coefficient $1/2$ remains.

Use the old launch criterion $H\le B+1$, with $H$ the minimum possible number of late blocks. Start with nearest unrestricted endpoints, $b\le D$ blocks. Cleaning to $H$ costs at most $b-H$ free transpositions. The launch when $H=B+1$ costs one paid transposition, indicated by $e=1$, otherwise $e=0$. Count any increase of remaining distance as well as paid cost. The launch and cleaning charge at most $b-H+2e\le D$. As in LXI at most $2D+b-H+e\le3D$ positions now disagree with the target.

Maintain an assignment of target edges to physical left positions and of right tokens to these edges. Protect one current pair per layer, settling any layer where a target pair is already present. A settled protector is frozen. Initially at most $D$ layers are unsettled, since all their target positions disagree. With $m$ unsettled, among their $3m$ target edges at most $2m$ touch unsettled protectors and none touch settled ones. Thus at least $m$ targets have both endpoints free. Each ordinary placement installs such a target by one swap, reducing remaining permutation distance by one, or costs zero if already installed. Transfer that layer's protection to it.

At capacity try placing without increasing blocks. Otherwise every available target $(a,b')$ has its two endpoints on $(a,t),(t,b')$ with $a,b'\ne t$. If some block $(r,r)$ has $r\ne t$, first exchange it with the one of those two positions avoiding $r$, then place the desired pair. The [ordinary preparation](campaign60_horizons.md#a-smaller-universal-upper-coefficient-for-positive-capacity) leaves the count below capacity and adds at most two to the excess. This preparation cannot occur on consecutive placements.

**The exceptional case costs zero excess.** All blocks have one colour $r$ and every available target has $t=r$. Write $A=(a,r),\ B'=(r,b')$ for the current pairs of one available target and $Z=(r,r)$ for a block. Let $\sigma$ send each left position to the current holder of its desired right token, so $\sigma A=B'$. Take the union of permutation cycles meeting any available target or any block. On this union the numbers of endpoints of colour $r$ before and after agree. Subtract these numbers from the number of positions and add back the number of blocks to count pairs avoiding $r$. Hence there are at least $m+B$ **current** avoiding positions, because there are at least $m$ target ones and no target blocks. No settled protector belongs to this union. Some avoiding $X=(x,y)$ is therefore free. It cannot be a position of any of the displayed available targets.

If its cycle contains a block $Z$, exchange $X,Z$ and then place any available target by exchanging $A,B'$. Both swaps split cycles, both respect capacity and the floor. Otherwise its cycle contains an available target $A\to B'$. Choose that target and any block $Z$. Make **the same two physical swaps**, clearing a block before creating one. In order $X,A,B',Z$ the resulting pairs are
\[
 (x,r),\quad(a,b'),\quad(r,r),\quad(r,y).
\]
For the residual distance exchange the assignments of the equal left endpoints at $B',Z$ and of the two right tokens of colour $r$ originally at $A,Z$. This preserves the target by colour, its quotas and all frozen protectors. Equivalently, in the old names the effect was to pass the old right of $A$ to $X$, of $B'$ to $A$, and of $X$ to $B'$, leaving $Z$ as before. On the cycle $A\to B'\to\cdots\to X\to\cdots\to A$ this fixes $A$ and cuts the remainder in two. The two paid swaps again reduce the residual distance by two. This argument changes **future assignments only**. All intermediate physical edges are the actual swapped edges.

Finish by sorting unprotected positions, placing on a blocked position first whenever one exists. Each swap shortens residual distance and creates at most one block while removing one if present. The excess is at most $b-H+2e+2\lceil D/2\rceil$. For odd $D$ only equality $b-H+2e=D$ could cost more than $2D$. If $e=1$, fewer than $3D$ positions disagree at launch, leaving at most $D-1$ unsettled layers. Otherwise $H=0$ so the first placement requires no preparation. Either way at most $\lfloor D/2\rfloor$ ordinary preparations suffice in that case.

The [simultaneous labelled lower bound](campaign62_horizons.md#two-precommitted-pairs-and-two-advances) of $2c$ swaps for $c$ specified exceptional targets is compatible with this calculation. We pay two swaps, changing their *effect on the remaining journey*. Requiring permanent token assignments would invalidate the renaming step. The two-reserve comparison on quota two keeps its own launch test.

## The protected agenda can freeze its seed throughout

[All raw sources](sixtythree/horizons_clock.py) · [Schedules](../artifacts/campaign63/horizons_clock.json) · [Earlier issuance and dual](campaign61_horizons_roster.md)

The adverse prediction fails. In middle-first order, **seed 1 at every withdrawal** retains turnover three and optimal issuance for the whole progression $k=11+5d$. At $k=11,16,21$ the issue bills are $254,368,476$ and adding fifteen to $k$ adds 340. This restriction is on the replacements. The original issue ledger and its two dual bounds still apply.

The three base assignments and the extra repeating block together have just eight group and raw pairs,
\[
 (0,32),(0,38),(1,33),(1,39),(2,35),(3,35),(4,44),(5,47).
\]
On the first of the [two transversals](campaign62_horizons_clocks.md#only-one-initial-seed-can-protect-every-retirement), take the first outsider indices $234,180,348,348,126,126,492,288$ respectively. Intersect the actual admissible arrival menus over the seven raw sources, with seed and middle jointly legal and at most three adjacent swaps from the source. There are still **38** common nonempty exterior incidences. In order by incidence mask, starting at zero, use the following triples $(X,Y,Z)$ from that common list.

| First group and raw | Indices |
|---|---|
|$(0,32)$|1, 2, 5|
|$(1,33),(1,39),(4,44)$|2, 0, 1|
|All remaining|0, 2, 1|

Here $X$ is the initial incidence and repeatable, $Y$ the second repeatable one and $Z$ reserved for the last turn. The ledger realizes every one from every source at seed 1. It also supplies neutral letters at that same seed. The conditions $X\setminus Y,Y\setminus X,Z\setminus(X\cup Y)$ nonempty and the full incidence on the partials hold. Thus the previous bracket policy applies to **every** retirement order. The second profile likewise passes the common-incidence test, without needing a new installation claim. Seed 9 already fails on an initial group-three removal in both profiles even without a turnover cap. The strongest A withdrawal still costs at least three. Retiring its forced replacement still loses a necessary arrival at threshold $k-2$. These are the old full-letter obstructions, unaffected by reducing the menus.

## The physical increment has exactly three useful live symbols

[All cells](sixtythree/horizons_clock.py) · [Full-increment probe](sixtythree/horizons_gaps.py) · [Second denial](sixtythree/horizons_live.py) · [Common scheduled rule](../artifacts/campaign63/horizons_live.json)

Keep [the same short-service loss 31](campaign62_horizons_clocks.md#a-decision-is-due-before-the-second-denial). For the clients with original dates 31 through 35 only, remove $32+(\Delta\bmod3)$ using the original $(4,8]$ and $(1,2]$ increments. Both registers have 128 clients and both original service lengths. For each of the four dry windows $(1,11],(2,12],(1,13],(0,14]$ the following prices agree.

* No number of available predicates suffices **if only one binary answer is returned** after the first denial. This remains true when the register, ordinary bit and dry bit select the predicate. There are just eight such cells. Eight predicates suffice to represent any such policy, independently chosen for all cells. Each menu size one through eight and separate fixed predicates by register fail. By comparison a single arbitrary client bit still suffices.
* Two common binary predicates are sufficient, the second needed only **after another denial**. They encode three symbols, and the same two predicates work before knowing which of the four ceilings applies. Awaiting two denials before any answer still fails even with full client identity by the [previous argument](campaign62_horizons_clocks.md#a-decision-is-due-before-the-second-denial).

Specifically assign class one to increments $8,23,26$, class two to $2,5,11,22$ and zero otherwise. Announce first whether the class is positive. Only on positive ask whether it is two upon a further denial. On the first ceiling in the first register with ordinary and dry zero, offer 31. From the live reply choose the second date, and on the positive branch the remaining bit can determine the third date. All actual conditional offers are in the [schedule](../artifacts/campaign63/horizons_live.json), using the ordinary and dry masks from the [full-increment trial](../artifacts/campaign63/horizons_gaps.json).

**Why the lower comparison is complete.** Reuse the two rectangular incompatibility graphs for each register. Before the dry answer every conflict forces opposite ordinary answers. Later conflicts require distinct ordered pairs, with the dry predicate shared across registers. Include a variable for each supplemental answer and a selector for each reached cell. If that cell and selector occur force its answer to be the selected predicate of the measured increment. Allowing several selectors to coincide imposes the same answer and one selector can always be retained. Use the earliest common dates and recursively require the earliest remaining common dates once the answer arrives, keeping the terminal null convention. Shrink every failed cell while preserving failure and forbid its assignment. Enlarging it at those fixed answers cannot cure the failure. Finite exhaustion gives the lower bound. The two isolated failed triples in the previous register still accept the single question of divisibility by three. Intervening on all clients changes the required decision.

Conversely, using the full increment in each cell first produced at most three distinct late pairs. Fit a two-stage rule across all ceilings by requiring the second offer common on each first answer and the third offer common on each final answer, again choosing earliest. This gave the single partition above. Here changing the **implementation** of a Boolean query even separately at every cell does less than one additional stage. In the agenda test changing the implementing letter while preserving exterior incidence was enough. The tests in the opposite directions explain when a reusable observation can actually be deployed.

## Physical controls on launches and critical crossings

[Legal reserves](../artifacts/campaign63/horizons_clock.json) · [Returned paths](../test_composition63_horizons.py) · [Earlier chain obligations](campaign62_horizons.md#two-precommitted-pairs-and-two-advances)

The two original quota-two chains were replayed with exactly two early endpoint advances on each side and two named commitments at launch. At five just the pair $2,3$ works. At six all ten pairs missing 5 work. On every returned plan keep the initial protected pairs, test coverage at launch and count blocks and coverage after each transposition. The [one-advance failures](campaign61_horizons_repair.md#a-reserve-does-not-repair-every-shortfall) still preclude both commitments at that smaller advance. Reassigning future targets by colour cannot waive a **past** commitment.

### Five crossings erase the advantage of triples

[Physical law and convention](campaign61_horizons_returns.md) · [Cut prices and comparison lower bounds](../artifacts/campaign63/horizons_travel.json) · [All unresolved cases and signed winners](../artifacts/campaign63/horizons_full.json) · [First reduction](sixtythree/horizons_travel.py) · [Full validation](sixtythree/horizons_full.py)

Seven vertices, all 720 permutations, two erased columns including within a joint law. A mark selects the positive half of the first edge, and with hidden orientation we also require distinguishing the sign among all 1,440 histories.

| Maximum crossings | Unmarked, pairs / triples | Marked, pairs / triples | Marked with hidden sign |
|---:|---:|---:|---:|
|3|11 / 10|9 / 9|9 / 9|
|4|10 / 9|9 / 9|9 / 9|
|5|**9 / 9**|**8 / 8**|**8 / 8**|

The two new pair lists below suffice for either purchase cap. Bit zero denotes date two. Keep the zero-based swaps and number the homes by the number of completed swaps.

* Unmarked, walk $13213$. Buy $(0,10),(2,8),(1,10),(4,10),(5,10)$, commuting purchases into visit order.
* Marked, walk $03213$. Buy $(0,9),(2,9),(5,8),(0,4),(5,10)$. The same list recovers both signed orientations.

The [visited-set rule](campaign61_horizons_returns.md#from-transpositions-back-to-all-histories) now leaves 138 maximal route classes. There is a quick necessary condition that uses only incidence. Each purchased nonterminal column indicates a prefix of one to four moving positions in that layout. For each pair of original positions count the bought prefixes separating them. There must be at least three, since deleting all separating columns leaves every surviving law unchanged on transposing those positions. The terminal count is independent of the order for each assignment. Keep it available in **joint** comparisons whenever affordable. Use the same three-unit demand recursion as for [the proof names](campaign63_renewal.md#what-changes-if-the-old-proof-transcript-is-read-first), with zero or one gain per purchased prefix. This gives minimum prefix counts

| Mandatory prefixes | 8 | 9 | 10 | 11 |
|---:|---:|---:|---:|---:|
|Classes|14|84|17|23|

This already proves both marked lower bounds, since only one orientation was needed. Unmarked, test each class still capable of improvement by requiring deletion distance three on transposition comparisons. If a group shows different integer laws, charge one plus the least deletion distance over its one-column punctures. Equal laws charge zero. This recurrence prices the fewest deletions needed for agreement. Sum across purchases.

The first check keeps only up to 24 demanding comparisons from a sample or from all 5,400. It retains the cheapest purchase per identical gain profile and tests whether one less than the earlier price is feasible. A negative answer is decisive. If the prefix condition already uses the whole proposed budget, omit the terminal purchases. In particular all fourteen candidate unmarked eight-column routes fail even at the triples limit. Where this method leaves a possible gain, reprice on all 5,400 comparisons in the earlier full solver. Any cheaper list must then survive *every* two-column erasure on the entire population. A collision would add a necessary comparison. The unmarked winner and the signed marked winner both pass. The positive half reaches the incidence lower bound while all orientations without a mark need another column. This reverses the inference from the quota example. Permutations of equal future targets can save an attempted repair, but here an observed mark is required to attain the same abstract incidence bill.

The [earlier third-write test](campaign61_horizons_returns.md#when-does-the-third-overwrite-happen) and the [eleven-cycle signed comparison](campaign63_horizons_axes.md) separate two other interpretations of the mark. The former changes an equivariant decision at an intermediate date. In the latter the mark is existential, with nonzero conditions on all proper intermediates. At ten and eleven cycles **three missing disjoint switches still give signed programs**, and a plane incidence obstruction reaches the upper quarter of the next dyadic interval at every larger budget.

## A fixed first product excludes twelve more ledgers

[Earlier survivors and literal pairs](campaign62_horizons_clocks.md) · [Full positional test](sixtythree/horizons_meta.py) · [All 54 outcomes](../artifacts/campaign63/horizons_meta.json)

Use edge 3 with two centres. Keep all 54 ledgers surviving the earlier 87 individual exclusions. At scalar mask 9 each of these ledgers is tight, meaning the count of active products equals the projected rank. On the surviving coordinates the matrix is
\[
                    M=I+E_{2,0},\qquad M^{-1}=M
\]
with zero-based indices. Both centre types 0 and 3 survive and types 1 and 2 disappear. Thus in any decomposition the projected active columns $u_i$ form a basis and the opposite factors $v_i$ satisfy $v_i^t M^{-1}u_j=[i=j]$.

Recreate the earlier one-slot pools using small partial maps and all scalar and alternating budgets. We use the larger partial exclusion **only** to select the ledgers. Re-admitting some individual representatives in the new necessary test is safe. Choose a smallest pool among active labels of multiplicity one, falling back to a smallest active pool if none. First take the [111-bit invariant](sixtyone/horizons_edge.cpp) of a proposed product, keeping the local four-by-four cells, sum over exterior diagonal blocks, permitted centre traces and demanded label parity. Require the projected residual in the binary span of the other requested labels, retaining the chosen label in this span only if its multiplicity permits another slot.

Now hold the first product in its chosen representative. For any proposed mate active on 9, require both cross pairings to vanish **at one common placement**. Transform the mate by each of the 168 changes of the three exterior blocks, using inverse transpose on the opposite leg. Also use all six changes on a repeated surviving centre type or the identity on the distinct types. Record the attainable *pairs* of cross bits on each piece and combine by exclusive-or with the literal corner pair including $E_{2,0}$. These simultaneous transformations preserve the earlier individual tests, the projected trace and $M$. A common change can always put the first product in its representative. Enumerating all images of the mate therefore includes every orbit under the remaining stabilizer. Finally require at least one mate per remaining label and the residual in the span of their traces. Different mates may use different changes. This relaxes the mutual constraints among the other products.

| Centre types | Ledgers | Excluded |
|---|---:|---:|
|00|1|0|
|01 and 02|12|0|
|03|8|2|
|13 and 23|28|8|
|33|5|2|

The first projection alone rules out two ledgers. The positional restriction followed by the new span test rules out ten more. In all twelve the fixed label is 14 of multiplicity one. On 03 at indices 21 and 30, for instance, projection leaves just 24 out of 248 representatives, and none survives the paired test. We count 104,547 possible first slots with multiplicity across ledgers, 95,984 passing the initial relaxation, 402 positional tests until exhaustion or first success. **42 ledgers remain open.**

Of the previous 25 actual two-product successes, three now fail. Of 29 unsuccessful restricted trials, twenty pass the new relaxation. A first-plus-second witness can therefore fail to extend over all demanded labels, and failure in a short list of pairs need not imply exclusion. At the repeated centre the [independent replay](../test_composition63_horizons.py) still recovers individual charges and the change from 120 to 114 on moving one slot. The common placement is tested before taking the invariant. The [shifted Walsh experiment](campaign63_horizons_bank.md#omit-arbitrary-pairs-or-triples-on-the-nuisance-cube) gives a reverse control. There a common linear witness really does suffice after adding the shift terms. Here the unrestricted projected span alone loses ten additional failures.

## The exact four-flag boundary changes at two new first questions

[Full three-flag comparison](campaign61_horizons_meta.md#when-are-three-binary-flags-worth-purchasing) · [Earlier four-flag installation](campaign62_horizons_clocks.md) · [Opening search](sixtythree/horizons_flags.py) · [First prices](../artifacts/campaign63/horizons_flags.json) · [New corners](sixtythree/horizons_exact.py) · [Literal policies and final bounds](../artifacts/campaign63/horizons_exact.json)

On the original 3,012 weighted tuples let ordinary price be one, first binary price $\alpha$ on at most two passed sites, and subsequent binary price $\beta$ on one passed site. Permit up to three subsequent flags. Both prices are nonnegative. Put $M=187489$. Strict improvement over 71,823,655,907 is **exactly** $M\alpha<\max(a-b\beta)$ over these six lines in increasing order of $\beta$.

| $a$ | $b$ | First pair | First mask | From $\beta$ |
|---:|---:|---|---:|---:|
|25,017|554,035|2,4|37,183|0|
|22,825|412,755|2,4|60,992|137/8830|
|22,105|375,745|2,3|12,703|72/3701|
|17,849|213,729|2,3|12,703|133/5063|
|13,417|47,281|2,3|12,703|277/10403|
|10,289|0|2,4|4,383|3128/47281|

All pass sites one through five. Use bit $4u+v$ for the two zero-based ranks. The first two policies strictly improve on the old installation for every $0\le\beta<72/3701$. At zero the old saving was 23,449. At higher fees the installation is already optimal. Retain the former three-flag boundary
\[
  M\alpha<\max(20528-370322\beta,16048-203154\beta,
               11392-31330\beta,10289).
\]
The fourth flag therefore still improves on three all the way up to $3128/47281$. This concerns the strict improvement region, without claiming minimum cost inside every such region.

### Fourteen earlier openings, then a different relaxation at four passes

Use the [same 21 orbits](campaign61_horizons_meta.md#when-are-three-binary-flags-worth-purchasing). Pay the cheapest arrival cost to the passed set by ordinary subset recursion. In fourteen cases, even disclosing all previously passed ranks and each subsequent passing rank for free **at and after** the first paid flag cannot compete at $M\alpha=10289$. To see this compute the minimum residual per fully revealed tuple at each passed set, zero if forced. Otherwise pay its mass plus the smallest sum of passing child costs over the next ordinary sites. The largest exposed saving in units of $M\alpha$ on these fourteen is below 3,031. The remaining cases including single-site openings are covered by one pair at four passes and three pairs at five passes.

At the four-pass set $1,2,4,7$ use the pair $1,2$. By the [same twin check](sixtyone/horizons_envelope.py), any four-rank tuple with a reject retains a reject after any next pass. Every rejected five-rank tuple has an accepting twin. A further check on this population proves a converse needed for the stronger relaxation. For each four-tuple with a reject, **every** fifth rank value occurring upon a pass has a reject. Indeed tabulate the mass of those passing rank values with no reject, separately for every four-tuple and each possible fifth site. It is zero on mixed four-tuples, and the full four-tuple mass on pure ones.

Consider any subset of four-tuples of mass $a$, fifth passing mass $d$ independent of the chosen next site, and pure mass $h$. Relative to paying $a+d$ for ordinary continuation, its saving is at most
\[
  \max(0,\ 2h-[\text{mixed subset}]\,\beta a,\ h-\beta d).
\]
One can ask another flag before the next ordinary test or after it. Even total disclosure then can save work only on these pure four-tuples. For a pure subset stop now. Apply this bound to both sides of each of the 65,536 first masks. After multiplying the savings by $M/555633$, the upper bound is strictly below the installed frontier at four of the six old price vertices, including zero and the start of the horizontal ray. At $133/5063$ and $277/10403$ the relaxation fails. There insist on a literal binary question when buying before the next ordinary test. Charge $\beta a$, try all 28 questions, then grant the same relaxation to each child. Retain the ordinary-first and pure cases. Both new bounds are strictly below the old frontier. At $133/5063$, for example, the optimistic 12,712 rounded saving drops to 11,708, below 12,235. This eliminates the four-pass cases completely by interpolation of each policy on the old segments.

### Exact first-mask search at five passes

Keep both sides of any binary opening. Charge ordinary work on each mixed node, with the option to replace it by paying the node's mass times $\beta$ and adding both child bills. Try all 35 questions, including repeated sites. As before the last question at any site should accept all ranks absent from rejected rows. A pure node is always accepting. The [earlier twin property](campaign61_horizons_meta.md#when-are-three-binary-flags-worth-purchasing) survives every rank-only restriction.

First split just the cells containing rejects, identifying complements. Use the resulting lower bill on both sides. Omitting clean cells cannot increase a policy price, and if both sides already contain a reject each omitted unit of mass will eventually cost at least $\beta$ at these prices, where $\beta\le1$. This last assertion holds because either kind of first continuation is paid at the entire reached node. Retain any mask beating the incumbent at a tested corner under this relaxation. Restore one more clean cell, heaviest first, in both possible positions and repeat. This implements the whole first-mask lower bound including arbitrary predicates of two passed ranks.

On pairs $(1,2),(2,3),(2,4)$ the first test uses 1,024, 256, 256 assignments. The first pair is eliminated early. On the other two, 446 and 512 complete assignments remain to test. Find the winning masks at any strictly improved vertex, recompute their literal policy hulls and adjoin them to the installed list. The [second calculation](../artifacts/campaign63/horizons_exact.json) checks the two newly exposed corners. Only six assignments need full evaluation on $(2,4)$ there, and none on the other pairs. No strict improvement remains. Each fixed policy is affine in $\beta$, and all extra flag charges are nonnegative, so the corners and the constant last segment suffice. The unit test separately walks every active output tree and prices all branches from the input masses.

In the other direction the successful masks identify why changing the implementation of a single question can matter here but failed on the priority clocks. At the five-pass rank plate every first mask assigns each observed pair separately. Even exposing a fourth paid flag did not make the previous masks sufficient. On the clock plate arbitrary one-bit reassignment with full knowledge of the reached cell still fails. Asking another question there changes the attainable information itself.

## Connections and reproduction

* The [bank and moment chapter](campaign63_horizons_bank.md) gives simultaneous fifth-loss protection on the signed Catalan stocks, an affine criterion for shifted omissions, a one-gap write theorem and the displacement of two critical jitter thresholds. The signed zero sums restrict the trit comparisons. Their converse test at the Walsh plate needs the actual shifted cosets, since equal direction spaces can give unequal prices.
* The [lag and menu chapter](campaign63_horizons_delay.md) corrects the old three-menu parity charge. The **same** pair-distance lower bound admits a different mix of singleton and balanced chart columns. Conversely an apparent missing rectangle in signed lag recovery disappears on using a relation among the measured sums.
* The [anonymous axis proof](campaign63_horizons_axes.md) uses incidence of a plane of changes before projecting the determinant. The [renewal comparison](campaign63_renewal.md) contrasts whole-family incompatibility, the loss of a visible date as a separate channel and the proof-panel test after a noisy prefix.

Use the same interpreter, numerical packages, SAT solver, C99 and C++20 as the earlier runs. Compare generated receipts with the archived copies. Regenerate in this order if rebuilding dependent receipts, placing the compared files in the indicated archive before their readers.

~~~sh
for x in clock gaps live bank sides stocks polar menu lags travel full axes meta flags exact; do
    python -B -m composition.sixtythree.horizons_$x --out /tmp/horizons_$x.json
    cmp /tmp/horizons_$x.json artifacts/campaign63/horizons_$x.json
done
for x in renewal renewal_clients; do
    python -B -m composition.sixtythree.$x --out /tmp/$x.json
    cmp /tmp/$x.json artifacts/campaign63/$x.json
done
python -B -m unittest test_composition63_horizons test_composition63_renewal
~~~

## Research omissions and constraints

### Policy restrictions

The experiments remain in the repository's stated scope.

### Interrupted investigations

Initial travel runs were stopped or failed before producing the final lower bound. The replacement uses prefix cuts and explicit reopening of all unresolved cases. All final receipts were reproduced.

### Mathematical obstacles

The two-colour lane tariff, the signed stock minima at five losses, antipodal missing lag pairs and program conversion below the new interval in larger dimension remain open. The 42 surviving ledgers have no new sufficiency claim. The movement bound allows future unprotected targets to be reassigned by colour.

### Technical limitations

Exhaustive scalar and opening exclusions are computational with replayable tests. The contact coefficients are asymptotic, with numerical roots for illustration. The renewed proof reader uses frozen selections and supplies no new Lean verdict.

### Scope deviations

The LXI three-menu surcharge needed correction. The later four-menu bounds from seven up are retained with a repaired lower-bound argument. The Green transfer with unit attenuation prices exact observations while retaining the previous noisy control separately.
