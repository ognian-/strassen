# Which decisions are possible with one last intervention?

[Predictions](campaign62_horizons_predictions.md) · [Study protocol](context/README.md) · [Proof and finite controls from LXI](campaign61_horizons.md) · [Checks](../test_composition62_horizons.py)

The same uncertainty can have different prices according to **when a branch can be cut off**. One veto at a chosen future date suffices to make a decision problem undecidable. A single additional reading on each of three Catalan installations suffices even when that reading itself can disappear. In both cases the observer reaches the hard question with its extra resource still available. Spending it early changes the set of histories that must be handled.

* [Three signed stocks, dependent extensions, damaged ternary banks and contact jitter](campaign62_horizons_bank.md)
* [The exact four-menu deadline at every distance from seven and signed lag omissions](campaign62_horizons_delay.md)
* [Priority clocks, issue policies and arithmetic probes](campaign62_horizons_clocks.md)

## A single optionally timed veto is enough

[Channel checks](sixtytwo/horizons_clock.py) · [Controls](../artifacts/campaign62/horizons_clock.json)

Use the [LXI directed receipt game](campaign61_horizons.md#one-veto-on-a-directed-receipt) with finitely many channels, Presburger eligibility in the charges and scale, and at most **one deletion along the entire actual path**. The reader need not announce its date in advance. Even with all scores zero and a unique eligible answer, existence of an eventual uniform finite reader is undecidable.

As in LXI take a deterministic counter machine, retaining its instruction pointer in the graph and its registers in the charges. At every test **the adversary can try either guess** of whether the register is zero. Show the guess to the reader. Before changing any counter visit a checking vertex. Put five outgoing edges there, one to continue by the guessed instruction and two separate pairs to terminal vertices. The continued instruction applies its increment or decrement only after the check. The terminal answers are specified by the following rule.

| Guess | First pair | Second pair | Only successful channel |
|---|---|---|---|
|True|0,1|0,0|Continue|
|False|0,0|0,1|Veto|

The ordinary channel distinguishes every edge except the two in the second pair. The veto channel deletes the continuation and distinguishes every remaining edge except those in the first pair. Give different pairs distinct labels even when a pair's two members are hidden. The answer depends on the guess, vertex and counter, all allowed predicates. Give the graph no other deletion opportunity. At all vertices also request the bit saying that the completed instruction count has reached $N$. The trial and terminal edges leave that count fixed.

On any false guess the ordinary channel would merge rival terminal answers, so the veto must be used. The history then ends. On a correct guess the veto channel would merge rival answers and is impossible. The adversary can therefore continue every step of the truthful run, all the while preserving the veto. If the machine halts, unroll its finite run together with all terminal and false branches. At each check the unrolled reader knows the true register test. It takes the indicated channel, with enough terminal information to answer. For all sufficiently large $N$ the count bit stays zero. If the machine never halts, there is a path reaching the first count change after $N$ instructions. To see the unbounded state cost, at a guess vertex always choose the successor on which the reader will select the ordinary channel. It is unique on a correct reader. This choice depends just on the finite control and reader state, even though its truth was enforced by the counter predicate. Elsewhere always continue if possible. This deterministic path cannot repeat its control-reader state before the bit changes, since that would force indefinite repetition. Its length is unbounded in $N$, proving the reduction from deterministic counter-machine halting. The argument works for either winner convention.

**Deletion alone already suffices.** In fact fix every surviving edge's observation independently of the channel. Replace the five-edge check by two visibly different successors $C,D$. Permit a veto deleting only $C$. Keep the counters unchanged.

* From $C$ allow no deletion. Give the adversary a visible continuation to the guessed instruction and a pair of indistinguishable terminal edges. Those two answers are $0,[\text{guess false}]$.
* From $D$ give only a pair of indistinguishable terminal edges, with answers $0,[\text{guess true}]$. Permit the veto there to delete the second one if still available.

A false guess **forces** immediate expenditure since the adversary could otherwise go to $C$ and expose the pair. Then $D$ needs nothing. A true guess **forbids** immediate expenditure since the adversary could always demand the veto at $D$. Keeping it permits either successor, and the adversary can still take $C$ and continue. All terminal pairs stop the computation. Thus the same truthful path is forced with one veto available on that path at every depth. No deletion changes the surviving observations or leaves a deadlock. This stronger version moves the penalty for a premature choice to the possible **next** use, as in the [two protected withdrawals](campaign62_horizons_clocks.md). One can even allow deletion of **any** outgoing edge at every nonterminal vertex before the veto is spent. Give every formerly nondeletable edge two identical copies, including the edge to $D$ but excluding the single gate to $C$. Keep the terminal pair inside $D$ single, with either edge deletable. Removing one duplicated edge never removes a possibility or changes an observation. At most six outgoing edges suffice throughout. Every reachable true check still has at least one route to $D$ after any expenditure there.

**A simple binary graph also works.** Here every nonterminal has just two edges to distinct successors. Deleting either is legal and never changes the surviving label. Make every nonhalting instruction start with a visible binary guess, using a dummy test of an always-zero register for a deterministic instruction. After the guess keep visible $C,D$ and the hidden terminal pair on $D$. Replace the entire $C$ part by two consecutive hidden tests.

1. From $C$ go to either $P_0,P_1$ with identical observations. From either $P_i$ go to either $Q_0,Q_1$ with identical observations. The desired reports on $P_i,Q_i$ are $i[\text{guess false}]$.
2. From either $Q_i$ go on both edges to separate copies of the next program vertex, applying the identical guessed update. Give every program vertex two copies for this purpose. At program vertices request only the bit that the instruction count has reached $N$. The check vertices use the indicated bits and elsewhere use zero. This uses just one binary report with Presburger eligibility.

On a false guess reaching $C$ is impossible even with the veto still available. **Both** hidden decisions would have to be forced. Thus a false guess still requires deletion of the edge to $C$ immediately. On a correct guess deleting $C$ still fails on $D$, so the adversary can continue. At the initial guess a reader cannot delete the correct option, since this would spend its veto before the compulsory response to a false guess. Deleting the false option or the later $D$ edge could leave only the truthful continuation. That already suffices. For a finite state reader including its spent flag, follow the sole remaining guess if any was deleted, otherwise the one for which the reader will leave $C$ available. Then choose $C$ and the first available successor at each step. This again follows the truthful run by a deterministic function of the finite control and reader state. Nonhalting requires unbounded size by the first count change, with repeated states tested at program vertices. For a halting machine the same finite unrolling works, leaving all correct advance edges in place and spending only on a false guess or at $D$.

A mandatory **root** veto has a different answer. For each of the finitely many root choices, split off the initial state, retain all surviving edges with the observation chosen there, and use only channels with no deletion thereafter. In each residue class the [full-information and subset tests](campaign60_horizons.md#an-adversary-can-choose-the-next-quota-after-seeing-the-probe) decide eventual feasibility. In fact if a bounded reader using this root occurs infinitely often there, the same finite script recurs on a subsequence and must compute the pointwise limit. Any discrepancies between actual and limiting answers must eventually cease on the full surviving graph along that subsequence. For the last step one needs a finer periodic subdivision. The [LXI ray test](campaign61_horizons.md#one-veto-on-a-directed-receipt) applies to disagreement with a fixed limit machine, so the good scales are effectively ultimately periodic. Take the union over root choices. More explicitly first test the limit reader on each root restriction, then test for eventual coverage of the union of those good scales. A root failing the limit test can cover only finitely many scales at any fixed size. This gives decidability with no state budget specified. A prescribed bounded set of possible veto dates works the same way after enumerating its finite observation trees.

Fixed-size feasibility is still decidable in the optional game by the original script test. The actual two-lane pilots retain the asymmetric quota visibility and the two A/B failures. The $N$th-A gate demands $N+1$ states, and a single A-to-B passage allows unbounded ties at $((N-1)j,Nj)$. Neither example by itself implies the undecidability result for the narrow A/B tariff.

## Two precommitted pairs and two advances

[Positions and swaps](../artifacts/campaign62/horizons_reserves.json) · [Replay](sixtytwo/horizons_reserves.py) · [Both original chains](campaign61_horizons_repair.md#a-reserve-does-not-repair-every-shortfall)

Use the quota-two game with floor one, one permitted block after every swap, and two late left and two late right endpoints brought forward before the early assignment. Two specified old pairs must be retained **at that assignment**. Number them from zero in their original order. Test each such request with the best reserves and matching available to it.

| Depth | Winning two-pair requests | Failing requests | One winning pair of reserve multisets |
|---|---|---|---|
|5|Just $\{2,3\}$|The other nine|$(0,85)$ and $(0,82)$|
|6|Every pair from $0,1,2,3,4$|All five containing 5|$(0,2)$ and $(0,245)$|

At five the two earlier one-reserve successes each preserved only request 0 among singleton requests. The sole two-request success with exactly two reserves loses that very obligation. This is a question about changing the early population. With **up to** two reserves, the answers for two requests are the same since a single advance never preserves two on either board.

The following paths use zero-based left positions. The first $d+2$ entries belong to the early date. At five use
\[
 X=(0,1,3,9,27,0,85,0,0,0),\quad
 Y=(4,82,12,36,0,108,1,0,0,1).
\]
Exchange right entries $37,28,06$ in order. At six take
\[
 X=(0,1,3,9,27,81,0,2,0,0,0,2),\quad
 Y=(5,4,12,36,108,0,324,245,0,0,245,0).
\]
Exchange $(4,8),(3,9),(2,10),(0,1),(2,11)$. This one journey retains **all five** allowed originals through the early matching. These are feasible prices, with no minimization across all legal fillings asserted.

To exclude every other request, let $z$ count the reserved zeros on both sides. The unavoidable remaining zero blocks number at least $4-z$. Thus $z<2$ cannot launch. Removing two compulsory blocks in one swap would act only on late positions and contradict late minimality. For the remaining choices enumerate distinct right permutations, preserving physical early positions. Require every layer, no early blocks and both requested positions unchanged. Add every late filling with at most three blocks. Test every transposition from an over-capacity start. Only six combined fillings at five and 132 at six even pass these tests for any pair request. None of the rejected requests reach that point. The replay sorts equal left colors only after checking commitments and lifts the paths to actual positions. It retains all previous one-reserve trials and the [fixed-cap lower family](fiftyseven/horizons_levels.py).

**Can successive exceptional placements share one preparation?** For the disjoint candidates at the [first quota-three exception](campaign61_horizons_repair.md#a-smaller-coefficient-by-keeping-a-supply-of-nonincident-placements), fixing even two specified placements costs at least four swaps if both must still hold together. More generally $c$ of them cost at least $2c$. This lower bound permits arbitrary interleaving and ignores all floors. It applies to the actual labelled candidates and need not survive choosing new targets by color.

At the exception all $B$ blocks have one color $r$. Count pairs avoiding $r$. By the fixed marginals their number differs from the number of $r$ blocks by a constant, so cannot increase. Each new specified target $(a_i,b_i)$ with $a_i,b_i\ne r$ uses positions initially holding $(a_i,r),(r,b_i)$. These $2c$ positions are distinct. Form the undirected graph of paid transpositions. The two positions of each requirement lie in one component. For a component with $x>0$ requirements, let $y$ be the number of initially avoiding pairs that cease to avoid $r$, and $w$ the number of other **new** avoiding positions beyond the $x$ required ones. Its net change in avoiding pairs is $x+w-y$. It costs at least $2x+y-1$ swaps by connectivity. If this were less than $2x$, it therefore increases the count by at least $x$. To see that such increases cannot produce a net saving, a component with $x>0$ always costs at least $2x-(x+w-y)$, since $x+w\ge1$. Components with $x=0$ cost at least their net decrease, as any one exchange decreases the number by at most one. Sum over components and use the nonpositive total change. In the case where the earlier two-swap recipe supplies each labelled placement and preserves all previous ones, its charge is sharp. The argument explains why an improvement to the $17/7$ excess bound should change the required placement set or the final distance estimate.

## A fourth crossing and a sharp return of the mark

[Travel and writes](sixtytwo/horizons_travel.py) · [All optima](../artifacts/campaign62/horizons_travel.json) · [Prior protocol](campaign61_horizons_returns.md)

At seven vertices and four open crossings the full unmarked permutation costs **ten** with groups through pairs and **nine** through triples. Marking the first edge costs **nine in both cases**, even when both orientations must be recovered. The triple saving thus survives more travel. Conversely the mark now saves one only on the pair instrument. On the common winning unmarked walk 1323 buy the following groups. Use masks on dates two through six, least significant bit first, numbering layouts by elapsed crossings.

| Maximum group | (Layout, mask) |
|---|---|
|Two|$(0,5),(0,9),(0,10),(2,8),(3,5),(4,8)$|
|Three|$(0,8),(0,10),(2,13),(4,13)$|

There are 41 maximal route classes under the earlier renaming and visited-set inclusion rule. Nineteen have a strict unmarked advantage. No maximal route has a strict marked advantage. Walk 0132 attains the marked minimum by buying $(0,8),(0,10),(3,9),(4,4),(0,10),(4,4)$. As in LXI, prices start with the 5,400 necessary transposition comparisons on one orientation. Branch on a positive demand using integer deletion distance under all within-group marginalizations. Validate each winner after every pair of physical column losses against all 720 permutations, or 1,440 signed histories. Any remaining failure adds a comparison and reopens the search. Repeated purchases remain separately vulnerable.

The [third overwrite control](campaign61_horizons_returns.md#when-does-the-third-overwrite-happen) was recomputed on both sides of the intermediate date including unknown locations. With the first named but the second hidden the translated successive fine bill is 23 on an early overwrite and 15 on a late one. Both named give 22 and 14. In this experiment a marked address changes the legal equivariant decoder even when its ordinary minimum is unchanged.

## How far does contraction go without the old threshold?

[Programs](sixtytwo/horizons_axes.py) · [Lower interval](../artifacts/campaign62/horizons_axes.json) · [The matching reduction](campaign61_horizons_sections.md#contracting-the-assignment-geometry)

There is a threshold-free result for an important class of witnesses. Take a connected signed bipartite minor after deleting unusable edges, with cycle dimension $b$ and a matching permitting $m=b-2$ disjoint alternating cycle switches. There is **no assumption about the signs of those switches**. If an odd prime divides its nonzero signed determinant, a straight signed program already marks that axis at budget $b$.

Contract these cycles and the remaining fixed pairs. The external cycle dimension is two, so there are three nonzero even selections. On an admissible selection every touched piece has at most one completion. An untouched switch contributes two equal terms or cancellation. Thus the base is zero or $\pm2^m$, and each selection contributes zero or a signed power of two. With at most two nonzero extra terms this already gives a program by doubling through $2^m$ and taking at most two signed sums. If the original base vanishes one can start at the larger of the two remaining powers, reversing the overall sign if necessary.

If all three contribute, the [bipartition argument](campaign61_horizons_sections.md#contracting-the-assignment-geometry) forces two external cycles with one common switch piece. Their union has no untouched switch and contributes a unit. The other selections contribute signed powers $2^x,2^y$ with $x+y=m-1$. When the base vanishes these three terms alone again use at most two additions after doubling. Otherwise all original switches have positive relative sign, and the two disjoint arc changes in the old proof force the unit sign to be the product of the other two relative signs. Up to overall sign the determinant is
\[
  2^m+\alpha2^x+\beta2^y+\alpha\beta.
\]
From $z=2^x$ form $u=z+\beta$, then $z+u$, double $y$ times and add $\alpha u$. This takes exactly $b$ gates. Zero exponents are allowed. A zero intermediate in an adjusted sum can be omitted. In the product construction $u=0$ would leave a power of two. Stop at the first positive-index value that vanishes on the supplied axis after eliminating integer zero intermediates. Each earlier value is now nonzero there, and a sufficiently large generic prime gives a different answer. This compares the original existential observations including nonzero requirements.

As a reverse test take *all* these possible signed expressions, including cancellations, on $2^{b-3}<p<2^{b-2}$. The checker stores the actual nonzero-through-final programs, permitting a shorter prefix where it works. Their prime outputs or divisors are

* at ten, $131,137,191,193,223,227,233,239,241,251$,
* at eleven, $257,263,271,383,449,479,487,503,509$.

Every other prime in the indicated intervals requires a different geometry **if marked at exact dimension by a connected minor**. In particular 281 is already marked at ten and is outside this contracted class at eleven. The full eleven-budget observer allows earlier witnesses. The old separation of 277 and 281 at ten and both upper lists are replayed in the travel archive. Below the original threshold one cannot assume that a near-full affine switch family exists. The new implication gives a way to test this hypothesis on a proposed witness.

## Reproduction and limits

Regenerate each receipt separately. The route optimizer and two-product comparison are the longer runs. The latter compiles a restricted version of the previous C++20 enumeration in a temporary directory. The [unit checks](../test_composition62_horizons.py) use the saved results to test individual movements, schedules, mixed-distance words and purchase trees.

~~~sh
for x in clock reserves bank stocks delay travel axes flags slots; do
    python -B -m composition.sixtytwo.horizons_$x --out /tmp/horizons_$x.json
    cmp /tmp/horizons_$x.json artifacts/campaign62/horizons_$x.json
done
python -B -m unittest test_composition62_horizons
~~~

## Research omissions and constraints

* **Policy restrictions.** The studies are within the repository's mathematical scope.
* **Interrupted investigations.** A first timed run of the travel comparison ended during its second pass. Its replacement second pass agrees. An exploratory pool count was reduced to the compulsory first label before the two full recorded runs.
* **Mathematical obstacles.** The veto reduction uses full Presburger eligibility. The placement lower bound fixes labelled targets. The bank construction leaves lengths between its cap and the nonlinear obstruction. Anonymous contraction assumes a large disjoint switch family. A lag pairing failure alone gives no pair of indistinguishable histories.
* **Technical limitations.** The larger partial test is exhaustive only for the stated individual label exclusions. The four-flag calculation retains an installed list of openings. The contact numbers are quadratures in addition to the limiting proof.
* **Scope deviations.** Seed fixing covers the first replacement only. The physical gap policy changes one date on both short clocks. Both deletion clocks retain their original target and the signed lag controls retain the original installation prices.
