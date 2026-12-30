# Can an installed choice be used twice?

[Geometry of Context](context/README.md) · [Forecasts](fiftyeight/rightsets.md) · [LVII rights](campaign57_rightsets.md) · [Operation and erasure experiments](../artifacts/campaign58/rightsets_returns.json) · [Controllers and prices](../artifacts/campaign58/rightsets.json) · [Independent controls](../test_composition58_rightsets.py)

A cheap prefix may be expensive to keep. In the first example the true record is a coefficient vector, the observation a damaged vector at the same precision, and the decision exact restoration. Two coarse replies suffice. Seven replies would pay for the final repair alone. **Keeping the coarse repairs costs nine histories. Requiring a single action of clock translations on each alphabet raises the successive bill to seventeen.** No approximate reconstruction or conversion to bits enters these prices.

## Two missing coefficients

Keep the ordinary four-point exception from [LVII](campaign57_twoholes.md) at the first lossy quotient and at full precision. The message sender sees the true and damaged records at precision two and then four, meaning moduli. The receiver has the damaged record at each date. A missing coefficient is overwritten by zero. Named positions are disclosed in order. Hidden names are never supplied. Only the original record must be recovered. In the positive case the two positions differ and both erased values must be nonzero **before reduction**. Repeating an address when this promise is absent is allowed in a separate test.

For $M=2,4$ the complete records are
\[
  (a+b+c+d,\ a-b+c-d,\ a-c,\ b-d)\pmod M .
\]
Translation sends $(u,v,w,z)$ to $(u,-v,-z,w)$ and swaps the final two addresses. The first pair stays addressed as before. Let $F(y)$ be the set of possible complete records given a fine observation $y$, including any address report. Obtain all coarse data by projecting the **legal events**. In the following table the first triple prices the two dates separately and then the second given a minimum first alphabet. The second triple adds equivariance on every message, including the parent map. External actions are those of the same four-element translation group at both dates.

| Loss | Locations | Ordinary | Equivariant | Ordinary child capacities |
|---|---|---|---|---|
| One | Hidden | 2, 3, 5 | 3, 7, 7 | 3, 2 |
| One | Named | 1, 2, 2 | 1, 6, 6 | 2 |
| Two different | Hidden | 2, 7, 9 | 4, 9, 17 | 5, 4 |
| Two different | Named | 2, 4, 8 | 2, 8, 12 | 4, 4 |
| Two nonzero | Hidden | 2, 6, 6 | 4, 8, 12 | 4, 2 |
| Two nonzero | Named | 2, 4, 6 | 2, 5, 9 | 4, 2 |

Allowing repeated writes gives both rows for two different positions unchanged. Their event counts differ. Of 384 ordered erasure events at different positions, 28 leave the record intact, 256 give a first detectable defect modulo two, 64 become detectable only modulo four and 36 change the record while leaving it legal. Repeats add 32, 64, 16 and 16 respectively. With both erased symbols nonzero the four counts are 0, 176, 32, 12. Thus detecting a discrepancy, proving illegality and restoring the record are distinct tests. All claims use the [four-point census](fiftyeight/_rightsets_chain.py).

### Sorting residual demands

At a fixed coarse observation $v$, for every permitted coarse original $a$ compute
\[
 d(v,a)=\max_{y\mapsto v}\#\{x\in F(y):x\bmod2=a\}.
\]
Distinct $a$ must use distinct parents at $v$. Each needs at least this many child labels. Sort demands at each $v$ decreasingly, pad with zeros and take coordinatewise maxima. These capacities suffice by matching demands in order. Necessity follows by sorting the actual capacities of the installed parents and comparing every row. The total is their sum, with no rectangular padding. A wide row at one observation can impose the same price as several different maximizers.

Allowing the early sender to know the full case changes just the hidden **one** erasure row in the ordinary table, from five to four. At an observation with two possible coarse originals both parents are already committed. Restricting the maxima to those observations produces capacities 2,2 there, and leaves 5,4 or 4,4 or 4,2 in the other two-parent rows. With only one coarse candidate, both parents can now carry fine variants, up to their summed capacities. In particular a load of three no longer needs to fit under one parent. When there is just one installed parent the original bound remains.

### One action on the whole alphabet

Require each message to obey the same transport law across all damaged observations. At a single date let $r$ be the period of the observation. The fibre must embed into the alphabet under translation by $r$. An alphabet cycle of length $b$ contributes $\gcd(b,r)$ cycles of length $b/\gcd(b,r)$. For every possible observation count the required cycles of each length. Taking the maximum for each $(r,\text{length})$ gives simultaneous lower bounds. They are sufficient. At one representative per orbit choose the injections matching cycle lengths, then transport around the orbit. The stabilizer condition makes the choices consistent upon return. Minimize total size over cycle counts of lengths 1, 2 and 4.

For the two-date problem fix each possible action at minimum early size. At a representative coarse observation of period $r$ enumerate injections of its coarse candidates into parents commuting with the $r$-step action. A parent orbit of size $l$ has a common child count. On one of these parents choose a permutation of the children giving the $l$-step action. Its cycles have lengths dividing $4/l$. Given fine observation $y$ and chosen coarse original $a$, set $t$ to the period of $(y,a)$. It is a multiple of $l$. A child cycle of length $b$ contributes $\gcd(b,t/l)$ cycles of length $b/\gcd(b,t/l)$ under this stabilizer. Compare these with the cycles on the actual fine originals over $(y,a)$.

For each selected injection combine lower demands by maxima on the same parent orbit. Combine distinct observations in the same way, branching over the different injections. Minimize the cost for each parent orbit separately given these demands and sum over orbits. This is exhaustive. Any family of injections descends from representatives by the same transport proof, and a cycle count exceeding every demand can be truncated to their maximum. For example, on two hidden losses a minimum early action uses two fixed parents and a transposed pair. One fixed parent takes four children in one cycle. The other has three fixed and a pair. The two exchanged parents take four each with two transpositions for the action of two steps. The total $4+5+8$ attains the bound. Coarse messages can move under translation even when the underlying quotient is already insensitive to that move.

## Gluing at two read-only inputs

There are two distinct experiments. In a diagram the observable is the count of compatible interiors. On a moving path it is a specified sequence of returns. We charge access to additional positions only in the latter. An algebraic product gate requires its own supplied law.

**Tree theorem.** On $\mathbb Z/N$ with two pins $x,y$, exact-order restrictions and private vertices, allow signed sum trees and product gates $uv=w$ in the given ring. Gluing any number of such interiors at those same two pins requires exactly the tuple
\[
     \big(o(x),o(y),o(x+y),o(x-y)\big).
\]
Here the restriction to trees applies before gluing. A tree can measure each coordinate directly. For sufficiency, any subtree meeting the rest at one point gives a function only of its order. This follows by stripping leaves. For multiplication, the distribution of the third order given the other two depends only on their orders, since the valuation of a product is the truncated sum. For **any** two fixed entries of the gate the count of choices of the third of a given order is invariant under separate unit changes of the two entries. Scale the third by their product or quotient as appropriate.

On the unique pin-to-pin path a multiplication gate therefore cuts all dependence except order. Sum gates on either side cannot undo that loss, after summing the interface values by order. With no product on the path use [the signed tree convolution](lvii_pilot/boundary.md), with the order weights computed off the path. Conditional counts multiply at the common pins before summing over them. For the two positive populations at 35 with $x=1$ and $y$ taken from $(6,2)$ or $(16,27)$, the bin $(o(x-y),o(x+y))=(7,5)$ still reads one versus zero. Gluing the separate sign histograms after averaging would fail.

On the 60-clock this gives **300** records. The signed linear continuation language with feedback or arbitrary movements distinguishes **350** ordered pair orbits under common units. The latter is not an upper bound for arbitrary *ring* feedback. For example fixing a product output equal to one of the inputs gives the equation $xy=x$. On unit inputs it tests the absolute point $y=1$, which a common unit change need not preserve.

### What two positions cost

Keep the two read-only increments $x,y$ and positions $u,v$ on a common board, with assigned forward translations. The aperture reads the four signed tree coordinates at the current positions and the two input orders. Its use is common to all controllers. A move advances one position by its assigned increment. A restart returns a position to zero. A reset-free continuation uses forward moves only. We separately price a *new* exchange instruction that swaps positions while leaving the increments fixed, even off home. Swapping the two complete register names with their increments would be just bookkeeping.

Write $m=o(x),n=o(y),h=\operatorname{lcm}(m,n),g=\gcd(m,n)$. With retained positions and ordinary forward movement, the minimum record contains the common-unit orbit of $(x,y)$ and the two phases in their own laps. There are exactly $\varphi(g)mn$ choices for these fixed orders. Individual returns determine the phases. After returning home the signed zero tests determine exactly the relation subgroup $\{(a,b):ax+by=0\}$. This determines the orbit because two quotient identifications differ by an automorphism of the cyclic image. Conversely common units preserve every observation. An enforced restart of the second cursor alone reduces $mn$ to $m$, restarting both to one.

With arbitrary paid off-home exchange and both inputs retained, each position can be moved by either step, since a swap, a step and the reverse swap realizes the other addition. Each ranges independently over the generated subgroup of size $h$. The exact count becomes $\varphi(g)h^2$. The set of shifts returning each position to zero is a coset of the common relation subgroup. These two cosets recover the phases and the subgroup. Conversely one such record simulates all steps, resets, exchanges and signed probes. This explains how buying a more powerful operation can *increase* the minimal record size.

| Clock | Static trees | Both reset | Second reset | Ordinary retained | Paid exchange allowed | Shortest common continuation |
|---:|---:|---:|---:|---:|---:|---|
| 35 | 36 | 63 | 1,377 | 34,299 | 59,343 | $xx$ |
| 36 | 130 | 170 | 2,475 | 41,405 | 109,981 | $xxxyy$ |
| 60 | 300 | 350 | 7,425 | 180,375 | 608,983 | $x$ |
| 70 | 144 | 252 | 8,262 | 308,691 | 771,459 | $xx$ |

The last column starts with positions $(x,y)$ and their readings already bought. Each additional instruction costs one. Observe after every move. The [breadth-first test](fiftyeight/rightsets_returns.py) carries all tied orbit pairs along the same script. Each minimum is unchanged on allowing reset and then exchange. Thus on 60 one more translation of the first position suffices simultaneously on all 50 unresolved pairs. At 36 every pair has a separator of length at most two and yet one common route costs five. These are numbers of calls, with neither free rewinds nor simultaneous ticks. A population needs a **linked** histogram of the whole path for the same conclusion.

### Why the length is five

There is a local criterion for an arbitrary common script. At each date include in a list the integer coefficient pairs of both positions and their sum and difference in the original inputs. Paid restarts and exchanges just alter that list. Split the board into its cyclic prime-power components. For one component let the local orders be $p^h,p^k$, with $h\ge k>0$, interchanging the inputs if needed. In the subgroup generated by the larger input, choose that input as unit. The other input is $p^{h-k}\rho$, with $\rho$ an unknown unit modulo $p^k$. This parameter is precisely the remaining local orbit. If either order is one there is no parameter.

A measurement with coefficients $(a,b)$ returns the valuation of $a+bp^{h-k}\rho$ truncated at $h$. Unless
\[
  v_p(a)=h-k+v_p(b)<h
\]
it is independent of $\rho$. When the condition holds put $m=k-v_p(b)$. The reading gives the common residue depth of $\rho$ and $-a/(bp^{h-k})$ up to depth $m$. The ratio in this probe has a well-defined unit residue after cancelling powers of $p$.

**At every parent of depth $j<k$, the probes of depth at least $j+1$ must visit all but at most one unit child.** This is necessary and sufficient. If two children are missed, choose one candidate above each. Every probe has equal common depth with both candidates up to its own limit. Conversely, when two candidates first split, a probe visiting either child separates them. Different components can be varied independently. For a common script require the criterion at every permitted pair of local orders, in both orientations.

This proves the length column without an orbit search. At 35 and 70 the component of order seven has six unit children. The initial reading visits two, one ordinary step adds at most two and a reset or swap alone cannot improve this. The successive slopes $\pm1,\pm2,\pm3$ suffice there and on five. At 60 the component of order five requires a third child and $\pm2$ suffices. On three and four, $\pm1$ already suffice for equal orders and unequal orders have no hidden choice.

At 36 the orders nine and three require a probe with first coefficient divisible by three exactly once and second a unit. The reverse order needs the converse. Starting with one of each increment, a coefficient of magnitude three in each input needs at least four extra forward steps in total. Resets and swaps cannot increase the supply of either increment. With exactly four steps the final position counts must be $(3,3)$, and whichever reaches three last never gets its required probe. Five suffice through the pairs $(3,1)$ and $(4,3)$ on $xxxyy$. For equal orders nine the probes at $(1,1)$ and $(2,1)$ already visit two of the three children over **each** nonzero residue modulo three. This gives another explanation of the common-script premium. The distinguishing contacts for opposite orientations must occur at different dates.


### Anonymous durations

Keep [the anonymous verifier](campaign57_twolaps.md) where each step produces only the home flag and different input streams cannot be superposed. A **paid** reset of one position, even repeatedly, cannot replace two positions uniformly on all finite boards with a fixed finite controller. Each interval from home to a reset, halt or return takes the same non-return transition until the first exceptional event. If the controller would choose reset or halt before ever seeing return, it does so before repeating a control state on that lap. Otherwise it either runs forever or sees return and applies an eventually periodic summary as a function of duration. Taking a common threshold and period over all starting controls and slots makes these summaries identical on sufficiently long congruent durations. Replacing a long true result $r$ by $r$ plus that period spoils either equality $m+n=r$ or $mn=r$ without changing any decision. Put both triples on a common multiple clock. Counting resets externally adds no available state. Letting the machine *read* a running debit would change the argument.

Two positions still suffice by serially gluing the controllers at home. If $m,n$ are the supplied read-only operands and both candidate answers are supplied, sum against $r$ takes $r+m+[r>m]n$ calls with compulsory release. The product verifier against $s$ adds at most $(16\lceil\log_2 M\rceil+27)s$ for $M=\max(m,n)\le s$, and at most $m+n+s+M$ otherwise. Both charges include finishing the live laps. With a reset at one call the cost of releasing any unfinished lap can fall to one, and that saving cannot fix the one-position obstruction. The obstruction is uniform over sizes. A controller allowed to store a clock-specific table can count the durations on a fixed board.


## Steering

**Two jointly addressed bits and the original saturating counter attain the four-attempt minimum.** The [LVII independent latches](campaign57_rightsets.md#steering--two-bits-or-a-second-counter) cost six. Read state $(m,p,q)$, initially $(0,0,0)$. At every tracked tick try to increment the saturating count $m$. If $m=p=0$ at the start of the tick also try to set $p$. Otherwise set $q$. The addresses are computed from the old state. Reject and stop tracking if $m=2$ or $q=1$. At most one attempted component update can disappear during the whole record.

One tick leaves $(1,1,0),(1,0,0)$ or $(0,1,0)$. Two ticks set $q$ unless that update is missed, in which case $m=2$. An inverse edit immediately after the first still rejects. To attain this price at least two components must change on each of the first two fault-free ticks, since hiding the only change would lose a tick. With the main register and only one bit, the first tick reaches 11 and an omission permits both 10 and 01. From 11 on a clean first tick, both components must change on the next. Missing the main change then gives 10, an accepted state. The joint rule is thus minimal in auxiliary bits as well as paid attempts with the prescribed count. It needs no external tick number. The combinational choice of address is free here.

A valid counter does not imply a valid price quote. [All seven tapes](fiftyeight/_rightsets_service.py) use the old 144 schedules apiece at reserves 4 through 9. On unit stride and unit tariff, opening five buys the pair for one unit but leaves only four. Its first validation expires in all 144 schedules even though every pair is still usable. The summed excess over unassisted service is 432. Opening six admits 14,688 successful validations with excess $-29,808$. Under changing tariffs even opening seven gives 144 usable expirations on this tape. Paying for the counter and reserving the future measurement are different obligations.

## Witness

Allow the sender to use client, saved reply and loss jointly to choose the suffix. Keep [the 153 physical clients, site 6 and separate two reply bits](campaign56_clientmenus.md). A suffix instruction may use the saved reply too. At horizon three **two first prescriptions now suffice and one is impossible**. With both prescriptions used the minimum number of complete dialogues is six, and five distinct physical second commands are necessary and sufficient. Three early prescriptions still need only three dialogues and one command. With a late address alone selected by loss, two early prescriptions had been impossible.

The [complete incidence test](fiftyeight/_rightsets_clients.py) reconstructs the six active games and twelve inactive ones at their LV caps. Collapse the 153 pairs to their 21 nonempty active subsets, numbered in lexicographic order on $22,48,89,135,137,172$. For each first mask and partition of its possible live counts into at most one, two or four bins, check the permitted second masks of cardinality at most three, one or zero respectively. For each branch the successful **clients** are now the intersection over losses of the unions over surviving commands. Retain the intersection over branches. Each count cell must be covered by at most the allowed number of actual goal sets for each game, using the [LV count predicate](fiftyfive/_savedcount.cpp). In the one-bit branch a client either has a permanent command or has alternatives in at least $h+1$ domains. Losing the other domains proves necessity. The empty loss cannot reduce this guarantee.

Through one and two losses the old one-prescription solutions still attain the lower prices. Through three, the three maximal client words are 1572863, 1863415 and 2079711. Their counts of covered clients do not identify their joint obligations. No full word occurs. To attain two prescriptions, send clients involving 137 to mask 128. Send all others to 132. On 132 save whether the count equals two and ask 64. On 128 save the single count. Always ask 64 except at count one for the client $(137,172)$, who can ask the first live one of $1,4,16,512$. These occupy four domains. The exceptional pair alone therefore needs four alternatives on this branch while other clients force a protected choice. The complete successful words in the archive allow direct checking of every pair.

Here is the lower bound independent of this construction. If each prefix has at most $h+1$ suffixes, inspect any one saved branch. If every assigned client can use some permanent command, use the protected singleton for everyone. A null count is weaker, and when that singleton is illegal as a repetition use the null count. If some client cannot use a permanent command, all $h+1$ choices must occupy disjoint nonempty domain supports. Each must serve **every** assigned client, by losing a domain from each other support. In this case too the client is unnecessary at the late selector. This argument also applies to the zero-plus-two division with multisite masks and to the null-only division. Two early prefixes would then solve [the old problem](campaign57_rightsets.md#witness--joint-addresses-and-installed-second-commands), a contradiction. Hence some prefix needs at least five suffixes, and at least five physical commands by the same reasoning. At least one further dialogue is required for the other prefix.

## Execution

Keep [the LVI duplicate-service tariff](campaign56_causalcode.md), three advice bits, one error shared by advice and replies and eleven installed cuts. **Worst expense 444 is sharp**, or 28,164 after multiplying the raw duplicate work by 64. This is forced under the eight-consultation cap even when the eleven cuts can be chosen. The old timetable attains the bound. There are exactly two unaskable dates including 18. Their words must be complements. The radius-one balls of those words partition the cube, so the latest candidate at every received word is the corresponding unaskable date or later. An internal omission followed by any later date other than the other omission would have to be isolated from it too. Both omitted words must have distance three from each other. Every date following the first omission must therefore have the last word. If the first omission is 15, its own ball can instead pay zero for the switch. We account for this case below.

Let $p$ count candidates at a received word, $c$ those receiving it cleanly. The weight $p+c$ sums to $13(4+1)=65$ on eight words, so at least one word has weight nine. For a received word of that weight, take its latest possible date. Earlier clean candidates require two negatives each, earlier spent candidates one. If the latest is spent this gives eight replies. If it is clean, spend the error on the last negative needed against the preceding candidate. That earlier candidate can still be true, so a further query at its cut is necessary. All eight consultations then fall before the actual date. The last-date credit cannot reduce them. The 55-unit services cost 440 before advice and switch.

For an internal omission, every intervening date must carry the last word. With the tail at 15 and 18, words at 16, 17, 18 are therefore identical. In fact no ball containing 15 can also contain any later date. A tight case needing a closer look is whether **all** weight-nine words could lie in that ball. Normalize the two omitted words to 0 and 7. Let $a,c,b,d$ count words of respective weights $0,1,2,3$. Then $a\ge1,d\ge3$. If every ball at 7 or a neighbour has weight at most eight, $2d+b\le8$. The ball at zero gives $2a+c\le9$. Using $a+b+c+d=13$ forces $a\le b+d-4\le4-d$, hence $(a,c,b,d)=(1,7,2,3)$. Yet the three weight-two balls together have total $2b+3d+2c=27>24$. Thus some tight ball always charges the switch too. For any other first omission, both possible latest dates differ from 15.

On the specified installation at dates 6 through 16, the [two replayed codes](../artifacts/campaign58/rightsets.json) exchange the words at 11 and 14. Both leave 11 and 18 confusable. The maximum duplicate expense conditional on 11 drops from 334 to 224, while that on 18 remains 444. In the [independently measured reversal](campaign57_rightsets.md#execution--holes-in-the-paid-calendar) at margin 601, transmitting the stop decision by majority at 11 produces changes $-3,213$ and $205,331$ on the two endings for pilot $(82,104)$. Those numbers charge the actual extra measurements. They are not a uniform 55-unit simulation. A permanent inversion at one cut makes a three-bit code impossible even with unlimited repetitions. Among thirteen dates some two have the same advice. At their first distinguishing deadline invert that whole cut in one case. Earlier replies and the complete cut transcript can then coincide.

## Boolean windows

Use [the 16 observations and 144 paid tests](campaign56_beforerate.md) only. Start with a trusted answer to test 78. A later fault may silence one answer, returning an erasure at the time of the query, or invert one answer with no notice. Count every attempt. These are transient faults. The [adaptive trees](../artifacts/campaign58/rightsets.json) use the same physical support convention as LVII.

| Stock after the common start | Silent | Wrong |
|---|---:|---:|
| Eight, reuse allowed | 5 | 8 |
| Eight, distinct supports on the path | 6 | Impossible |
| Full, distinct supports on the path | 5 | 7 |

Even choosing a different trusted first question cannot improve either full-menu price. With one silent read four attempts leave at most three answers. For $q$ total reads, wrong replies produce at least $q$ distinct transcripts per class including the reliable one, by padding earlier stops. Hence $16q\le 2^q$, excluding six. On the old eight-test stock the tied class pairs $(2,4)$ and $(0,8)$ within their respective halves are separated only by columns $(32,132)$ and $(4,127)$. With no repeats one discrepancy in each direction can make either pair indistinguishable. For the other exact entries the recurrence retains disjoint sets $C,S$ of clean and spent candidates. On indicated side $B$, keep $C\cap B$ clean and $(S\cap B)\cup(C\setminus B)$ spent under inversion. Under silence retain truthful sides or move all $C$ to spent. With $r$ attempts left, reject when $|S|+(r+1)|C|>2^r$ for inversion and when $|S|+|C|>2^r$ for silence. Branch over all allowed supports and require every possible answer. Recursion on the old stock rejects the shorter lengths even with adaptive choice after the fault. The older four-read withdrawal result announced the unusable address **before** a failed attempt could be spent.

## Fold

Take the 28 two-host root drops from [the one-slot banks](campaign56_oneslot.md). For any $r\ge2$ of these drops in a **phase-only** installation, the exact number of writable destinations is
\[
           r-1+\mathbf1_{\text{both partial letters represented}} .
\]
In particular three entries suffice for all 2,548 mixed triples, and for the 2,002 uniform quadruples. The [actual table test](fiftyeight/_rightsets_fold.py) exercises all 28 services under both first-letter repeats and the same 25 contexts, checks that the remaining tables are identical on removing the root rows, and calculates the mutable entries of every triple and quadruple.

For the lower bound use the [two ordered deficits](campaign57_rightsets.md#fold--all-extremal-banks). For these drops they coincide, so each physical state has a single label in each service. Fixed phase edges preserve that label. Take undirected components of all such edges. A component containing a state with both phase entries fixed and no exit via a mutable entry has a fixed label, since a two-letter completion is inside and the immutable nonphase readings recover that label. Thus every varying component uses at least one mutable phase edge. Subtract the fixed components from the host counts. Each service leaves the same residual vector minus its own missing label. Every selected label must occur in this vector. In a single service at least $r-1$ different labels must occur on varying components.

Equality forces each of the remaining labels to occupy one component, with the missing one absent. Hence every residual multiplicity is one, by looking at the service dropping that label. The varying components are singleton states with one fixed phase self-loop each. A varying singleton cannot be the completed side, since that side receives the complementary phase from the root, and the completed state would have to reach completion on either phase. More explicitly, on a two-host fibre with all initializers the completed side must loop under both letters. If it were a varying singleton, the root would have a fixed outward edge into it or spend a further mutable entry. Thus these are root sides. Their fixed loop letters specify their partial type. Removing a member of one type or the other cannot leave the same multiset of fixed loop letters. Equality therefore fails on mixed banks. The older two-entry exclusion for mixed triples also allows nonphase edits, so three is the first price even under that extension.

For attainment order the selected roots by type and take the surviving list in order at $r-1$ designated positions. Only one position can straddle the type boundary when the deleted row changes. It may need both phase entries rewritten. Each other position needs only the complementary destination. All nonphase entries on these rows are self-loops. This also supplies a common installation on a mixed bank of arbitrary size, with the same freedoms for initialization and answers as before.


## Matrix

**Forty is sharp** for the [LVII unpaid exchange](campaign57_rightsets.md#restoring-all-intervening-blocks) of positions 20 and 23, allowing unrestricted instruction paths. The endpoint subsequence is $4,20,21,7$ and must become $7,20,21,4$. The seven-grid detour already gave the upper bound. A much smaller projection proves necessity.

Monitor only the **set** of left vertices preceding the first private event of vertex 4. Initially it is
\[
  L=\{5,6,8,9,10,11,12,13,14,15\}.
\]
It must change. At the first change vertex 4 crosses another left vertex $j$. For any $j$ the earlier left set at the crossing excluding these two must be $L\setminus\{j\}$. Apply [the two-cut rounding bound](campaign56_toruslocks.md#two-ways-of-recording-progress). Start with all three marks of each earlier left star. On each crossing star try either private mark, with or without the singleton. Count right stars containing both marked and unmarked incidences. Minimize over these sixteen choices. For $j$ in increasing order excluding 4, the [exact mixed fees](../artifacts/campaign58/rightsets_matrix.json) are
\[
       6,4,6,4,5,4,4,6,4,6,5,6,4,6,6 .
\]
Thus every first change costs at least $36+4$. This obstruction needs no assumptions about later right progress.

For comparison the [joint projection](fiftyeight/rightsets_matrix.py) keeps the actual right labels at the event as well. A change to one right marker costs at least 34 plus the minimum mismatch with the other uniform right labels, allowing either endpoint label on the changing right. With degree three this also charges its mixed contribution. The two high markers cannot coexist at this cap. At a left crossing use 36 plus the mismatch with the retained labels. Low marker changes without a high step are excluded by the LVI component test. The relaxed closure at 39 has **32 states**. Every single right label can vary somewhere, yet all 32 have the same left set. These are allowed projections, with no assertion of global realizability. Here even dropping every right label retains the decisive obstruction.

### The same bit at the same price

On 000 frame 27 pin the [51,768 clients](campaign56_earlysplit.md) in rank order by each of the six start lists. For a second population reverse only the fifth ordering. These are two explicit couplings of the measured marginals. The historical dual does not choose a coupling. The [seven joint rows per population](../artifacts/campaign58/rightsets_matrix.json) are fixed before optimizing the writes.

Disclose one bit after three instructions and the complete case after five. Keep one common final split. At both address conventions a bit asking whether **leg two starts at 9** attains the full date-three optimum 2,645,120 on either population. Without the bit the bills are 2,729,136 sorted and 2,771,144 fixed. This is a genuine two-message minimum at the first date for this five-instruction obligation. The receipts suffice because the two choices after instruction three may use different legs. No movement or extra side information is bundled into the answer.

The question **leg one starts at 10** has exactly 9,059 yes cases on either population. On the first it yields no improvement at all. On the reversed population the bills fall to 2,692,900 and 2,716,790. Thus predicting the value of even a specified installed bit from all six marginal lists is impossible. The two client correlations supply a direct control. A fixed price for that bit can be worth paying in only one population.

For verification, expand every word of up to five elementary additions on each three-column leg. Decode the current physical column permutation for the fixed convention on every step. For each final split, common prefix length and pair of subsequent lengths, group the words by actual prefix and minimize the two subsequent payments separately. The client weights used in this sum are conditional on the disclosed bit. Minimize the sum for each common prefix length. Combine the six legs by minimum sum at fixed triple of total lengths, finishing at $(3,0,0),(3,1,1),(3,2,2)$. The empty bit control recovers all three LVI prices. The intermediate table includes all seven specified bit choices for each coupling. Only the statement about the **minimum number** of messages restoring the date-three cost is unrestricted over binary questions.

## Rank nine

### A single output cancellation buys one addition

The [LVII 44-XOR list at index 26](campaign57_rightsets.md#rank-nine--a-useful-cancellation-on-row-26) needs **45** if each product may hit a given accumulator at most once. Keep the two physical live slots, one birth per product, arbitrary input XORs and eight free first writes. Even a temporary output cancellation internal to the two registers is permitted in the lower bound. On the other 44-XOR list at 51 the previous schedule already obeys the stronger rule.

For attainment change only the final block of LVII. Push product 13 on 8 and form its sum with 14 without an individual push on 14. Push 3 on 26 and the triple on 128. Push 10 on 8 and the final four-way sum on 65. The masks reconstruct as disjoint bit unions
\[
 201=8+128+65,\qquad193=128+65,\qquad219=26+128+65,\qquad73=8+65 .
\]
The two-slot [replay](fiftyeight/rightsets_rank.py) checks every input and output mask. Its counts are 13 and 15 input sums, three output sums, and 22 pushes less eight free writes. Row 51 uses 15 and 12 input sums, two output sums and 23 pushes less eight.

Here is the lower certificate. Keep the [LVI interval recurrence](campaign56_twoslots.md#a-lower-bound-allowing-arbitrary-recomputation) with its original three-helper threshold, changing just eight prefix bounds. A double product requires both input slots. Until the next double, singles have just one nonunit input here. In the first shared output block starting at double 13, grant one free surviving input at the beginning. After each of the following births inside the shared block, the two positions are both occupied by output values. All later single inputs thus start afresh. With double 13 the only possible first single saving two input sums in our selected sets is 14, using $304+128=432$ in binary XOR. First 3 or 6 costs one from scratch, 7 and 10 cost two. Even if the input of 13 survives it cannot improve these single costs. For 7 and 10 a one-addition construction would have to be 136 XOR a unit, which gives neither 26 nor 193.

Number singles $1,3,6,7,8,9,10,14$ in this order as bits 0 through 7. The eight prefixes are 130 or 194, optionally including either or both bits of value 4 and 8. The [interval log](../artifacts/campaign58/rightsets_rank.json) lists their prior bounds, the independent alternative when the double has already drained and the old output circuit charge. At 130 and 194 the old output charges are 5 and 6. The corresponding bounds before transposition are eight and ten, adding one per product in the respective blocks of three and four. Optional products 6 and 7 each add at least one further payment in this latter convention. Project out one such independent product. Its first use disappears, either a push or an XOR whose other input can pass through. This works one product at a time and leaves a valid two-position relaxation.

It remains to rule out equality after 13,14 on the projected block. Let $r$ be the pending uses of the surviving old form and $a$ the next product's requests. A surviving value after this birth can be the old form, the new one, or their sum. Its residual demand $d$ must be a subset of $r,a,r\cap a$ respectively, since pushes cannot cancel. Remove $d$ from the selected masks leaving $x,y$. Charge at least $1+|x\cup y|$ if an internal sum is used. Without a sum pay $|x|+|y|$ and forbid carrying both. Minimize over all choices recursively with the last birth fully drained. The [independent check](../test_composition58_rightsets.py) includes the case of zero live demand after projection. For $13,14,3$ the bound is nine. The orders $13,14,3,10$ and $13,14,10,3$ give eleven and twelve. Each selected prefix therefore gains at least one unit. The branch already draining 13 costs at least three extra in every row. Increasing only these eight lower bounds and rerunning the full interval minimization yields 45. Row 51 has lower bound 44 even with cancellation, hence the whole catalogue still permits 44.

### Ten independent columns

Close all 322 [LVI lifts](campaign56_sevenlabels.md) under a binary two-term change of basis at any common leg. For example, with first leg fixed send $(y,z),(Y,Z)$ to $(y+Y,z),(Y,z+Z)$, also trying the opposite orientation. The tensor is unchanged. Sort but retain the three leg names. A first wave adds **57** distinct lists at exact distance eight. The next adds **eight** at distance nine. The third adds nothing. Hence the union of the components visited from the catalogue under these operations has size 387.

For every new list and each nearest one of the original 132 presentations, keep the common $yz^\top$ columns. The **822** nearest incidences at distance eight all give ten independent columns modulo the retained five. On 40 lists and 558 incidences the nine target slices modulo $B$ have rank six. On the other 17 lists and 264 incidences they have rank seven. These correspond to omitted first-factor ranks five and six respectively under the [LVI bound](campaign56_sevenlabels.md#excluding-dependent-columns). Thus even the saturated rank-six case truly occurs. At distance nine all 117 incidences have residual slice rank seven on eleven new columns. At each incidence reduce all nine readings against $B$ and require simultaneous reconstruction on the same ten or eleven addresses. Then verify the unreduced tensor. Swapping the first-leg labels of two new columns with different labels preserves the label multiset and all weight constraints while changing at least one quotient reading by the nonzero sum of two independent columns. This is a failed control for every recovered instance. The result classifies these flip components only. Other independent extensions at distance eight have not been exhausted.


## Marks

**The two-address conflict disappears under unrestricted replanning at cap 18**, even forcing either fifth mask and permitting **zero** marks. The minimum installed receipt stock for each forced-count problem is exactly zero. The new witnesses reach height 17. This minimizes stock under the cap, with free edits. It does not assert 17 is the smallest possible height.

Keep [the LVII disclosure, reset and quota rules](campaign57_rightsets.md#marks--the-first-answer-can-choose-the-only-writable-ordinal). Use the same [LV row 1](../artifacts/campaign55/receipts.json) outside the branch reached after answers $(1,0)$ in increasing-count order. The first two masks and kept flags there are $(516,1)$ and $(129,0)$. All remaining reads on this branch keep zero, spending the allowed edits. Read mask 2. On child 1 finish with 536. On child 0 use the following paid continuations.

| Required fifth mask | Fourth mask | Fifth masks by child, with 0 meaning stop |
|---:|---:|---|
| 596 | 768 | 0, 596, 16 |
| 636 | 256 | 636, 568 |

The compulsory fifth mask has five candidates in each tree. The first two reads cost five together. The fourth-read totals on these routes are 11 and 9 respectively. Their required final reads cost six and eight, both ending at 17 with four edits on that path. The other children cost at most 15, and so does the inherited tree outside the change. The [branch checker](fiftyeight/rightsets_marks.py) recomputes live positions, disjoint first reads, disclosure, answer partitions and terminal action tests on the 162 candidates. The [certificates](../artifacts/campaign58/rightsets_marks.json) include actual count-cell sizes, unchanged branch fees and all replacement charges.

**The point where the price changes is earlier than the fourth read.** Keep exactly the third mask 768 and retention 1 on that $(1,0)$ path, then take child 1. This prefix already costs ten. Try every legal fourth mask and every retention pair, requiring the designated final count on every unresolved child without an intervening stage split. Fresh readings of 596 first fit at 18 with fourth mask 40. For 636 the best is 19 with fourth mask 2. Both minima hold at zero or one mark. This is a local exhaustive result on that installed prefix and final-count condition. Allowing the earlier change to mask 2 yields the two zero-stock trees above.

For the original **seven** surviving candidates, fourth mask 556 preserves the LVII obstruction. Its fresh total is 16. Storing 516 and redeeming it on 556 saves two. For 596 the fifth read also saves two using that receipt. The 636 route buys another write of 556 after the fourth answer, saving four on the fifth. With kept flag 1 fresh totals 21 and 23 both reduce to 17. Keeping zero gives totals 22 and 24, each reducing to 18. Even on a branch ending at read four the fourth receipt has to be purchased if the policy writes it before learning whether it will be used. At per-write fee $u$, free disclosure and redemption, the respective peak charges with kept flag 1 are $17+u$ and $17+2u$. The unused branch costs at most $14+2u$ on the latter route. Restoring the exact arrival law is thus a substantive restriction. Requiring just the final logical count does not restore it.


## EML

### Two changed names

Keep the [LVII placements through date two](campaign57_rightsets.md#a-false-improvement-with-the-seed), including each $df$ self-return. Permit an arbitrary simultaneous replacement at **two** distinct third-date names, moving both values. Include chains ending in vacant codes and arbitrary pairs of relocations. Transpositions and one-name moves already have the LVII exclusion. Together these experiments exhaust distance at most two on the third-date assignment.

For each changed name intersect all Hamming balls reaching it from the second date while paying at most three units so far, enforcing every reuse of an already specified address. Require injectivity at date three. Rebuild the remaining address constraints at date four. For each physical last mask charge every incoming path at its own paid distance so far, take the intersection of its permitted final balls at total four, and force any destination already fixed for the same address. Use minimum cost matching across masks, with every code in the original cube available, then propagate equalities for any promising assignment on the entire continuation graph. The fast version revisits a final row precisely when a changed name occurs as one of its parents or changes an earlier instruction read at that parent's original code. The resulting matrices agree with using fresh constraints at every row.

| New simultaneous changes | Tested | Empty final domain | No matching | Dearer | Apparent improvements |
|---|---:|---:|---:|---:|---:|
| One persistent branch, width 8 | 704 | 632 | 67 | 4 | 1 |
| Common, width 9 | 3,108 | 3,076 | 31 | 0 | 1 |

The first tempting change sends $bcfj$ to 14 and $cdfg$ to 8. The projected 6,140 again has prefix 4,726, but full propagation eliminates 110 of 172 old-label assignments and raises the last cost to at least 1,418. The common change sends $abfj$ to 31 and $bcfj$ to 28. Its projected 12,318 has prefix 9,466. Propagation eliminates 132 of 225 old-label assignments and gives at least 2,856. Neither can improve the achieved 6,144 per branch or 12,322 common. These lower tests use every legal continuation even after the priced fourth date. The result is local to these initial placements.


### Unseeded names

On the seven-bit [unseeded placement](campaign57_rightsets.md#eml--two-last-date-identifications-save-54), keep the 63 old codes, the physical names at all four reporting dates and the peak cap of 19. Let *all intermediate physical masks outside those dates* take arbitrary codes, subject to one deterministic update table. The lower bound rises by **44** from 13,983 to **14,027**. This leaves 24 between the necessary conditions and the achieved 14,051.

The last-date assignment places 63 new names into 74 available slots. These include the nine old codes absent at the final date. Two names sharing a code must give equal successors under every common outgoing letter. Impose this recursively on the whole graph of 4,129 masks and 17,679 edges. An alias is a proposed identification of one new name with one old one. A closure cannot force distinct old names together or distinct new names together. A forced old code at another new name must have a legal last-date cost there. Individually 285 aliases pass. **No single one requires another alias on its own.** Nevertheless treating the survivors as independent gives a false price.

The [solver](fiftyeight/rightsets_eml.py) keeps a queue of assignments with specified and excluded aliases. Key each entry by the minimum cost of a matching under those conditions, plus 11,949 fixed charges. Pop the cheapest and close *all* its chosen aliases together. If closure fails or forces an absent pair, remove aliases from the explanation while the matching still fails on the subset. Every possible installation either omits a first member of this subset while keeping its predecessors or contains it all. In the latter case either discard an inconsistent branch or impose the additional forced aliases. Reprice each child. Those with bound at least the achieved 14,051 need no further processing. This is exhaustive for the necessary conditions because forcing fewer equalities can only weaken their consequences. The [ledger](../artifacts/campaign58/rightsets_eml.json) records 105 matching calls and 70 failed joint tests. The first matching passing this test identifies
\[
  adg=dg,\qquad aeil=bj,\qquad bhj=bk,\qquad bjk=\varnothing .
\]
These are code equalities. They leave the off-calendar classes to be assigned.

A greedy completion tries predecessors of named classes in order of agreement with the old fallback, trying each existing code with full deterministic propagation before spending a spare. Reserve one spare to absorb classes with no path to a named class. This attempt makes 24 mergers and stalls with 86 immediate predecessors still to place. It does not exclude other completions or other tied assignments.


Two restrictions sharpen this result. First keep the LV completion rule, sending an unlisted mask to the same name without $k$ when available, otherwise to one common sink. Allow that sink to coincide with **any** named code. Build the outgoing table on these named classes plus the sink and retry every alias with this extra equality permitted. The only possible pairs remain $bjk=bj$ and $dgk=dg$, both already attained. Thus freeing just the sink leaves the exact price **14,051**.

Next abandon the sink rule entirely and retain these two aliases. Of the prospective third aliases, 176 close without contradiction or forcing a fourth. Reoptimizing the entire remaining matching with exactly these three old-name slots used gives no strict saving in any case. This gives a necessary signature for a larger improvement. Compare a cheaper feasible matching keeping both pairs with the best two-pair matching. Their symmetric difference decomposes into alternating cycles and paths between columns. At least one component saves money. It must take a previously unused old code, since otherwise that component alone would improve the best two-pair matching. Only the entering endpoint can be such a code. Applying just this path therefore gives a cheaper three-pair matching. Its three equalities cannot be contradictory, being a subset of the proposed feasible installation. By the 176 exclusions their closure **must force at least one more alias**. Thus a coupled saving with these incumbents would require a new implication visible before the remaining assignments are known.

The [independent control](../test_composition58_rightsets.py) generates legal prefixes from their precedence predicates on both arms, then checks the 3,740 reporting histories, reused addresses, peak and total of the relaxed 14,027 assignment without making any assumptions on unreported masks.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A child must carry the action of its parent's stabilizer.** The price 17 comes from intertwining rotations across two resolution levels. It cannot be obtained just by comparing ordinary alphabet sizes or separate equivariant sizes. On the mobile board, augment the parent observation by a partial orbit at the deadline, then price the remaining alphabet under its stabilizer. In reverse test the coefficient decoder when translation by two steps is the only allowed continuation. Does breaking just this symmetry recover the ordinary capacities?
2. **The price of an intersection depends on when its witness must be named.** Six active games, twenty-one active client types, three early menus with a loss-only suffix and two with late client access use identical count predicates. The 000 reversal changes a bit's value while preserving all six marginal basis lists. Predict the profitable late suffix from a client versus command incidence matrix at each count. Return to the column-addition controller and ask whether an anonymous supplier with just these conditional histograms can name the right suffix without naming the client.
3. **Hardware and information can substitute at one date while separating at the next.** Joint control buys a two-bit lock at the ternary price. Yet a saving of two attempts still leaves the first validation unpaid on the reserve-five tape. At an output cut on row 26 the joint bit sent early to a temporarily wrong destination buys precisely one XOR. Test the latter under a paid third live register and measure the first budget at which the wrong push is avoidable. On the counter, in reverse, let a prepaid observation grant one extra state bit only through the first attempted update.
4. **The exceptional event can be easier to locate than an optimal complete history.** A first change of one predecessor set certifies 40 without closing all possible left orders. In the fold proof a first change of loop type locates precisely the extra write. Test whether a small list of such event cuts certifies the next non-neighbour exchanges. Give the fold a second date when the physical sites of the mutable entries may be chosen after learning just the partial type.
5. **The same child test has two implementations.** At each residue split, negative readings can identify the single unvisited child. In the Boolean search, a single failed answer must still leave every competing pair separated. Replicate the child probes only where elimination of one contact reopens two branches, then test physical reachability on 36. Conversely, for a frozen variable-depth Boolean panel ask which unqueried alternatives can be distinguished from absence alone, and price the lost short paths.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `marks` | Both forced fifth masks attain height 17 with zero marks on five candidates. The original seven still need different writes. | [Five counts](campaign58_rightsets.md#marks) |
| `matrix` | Exact unrestricted peak 40 for 20 and 23. One paid bit recovers 2,645,120 on 000 at dates three and five. | [The predecessor set and the coupled populations](campaign58_rightsets.md#matrix) |
| `rank-nine` | Without cancellation 26 costs 45 and 51 costs 44. Flip closure adds 57 distance-eight and eight distance-nine independent lists. | [Ordered masks and lifted readings](campaign58_rightsets.md#rank-nine) |
| `steering` | Joint binary logic attains the optimal four attempts. All 144 unit-tape quotes can still expire with intact hardware. | [Counters and cash](campaign58_rightsets.md#steering) |
| `witness` | Joint late client and loss information reduces three prescriptions to two at horizon three. The two-prefix price is six dialogues and five commands. | [Client intersections](campaign58_rightsets.md#witness) |
| `execution` | Duplicate work attains a forced 444 on eleven cuts. Price conditional on 11 can fall from 334 to 224 at identical worst cost. | [Calendar and reversal](campaign58_rightsets.md#execution) |
| `primes` | The given Boolean windows need five attempts for one silent read or seven for one transient inversion after a trusted start, even with no duplicated support. | [Aperture control](campaign58_rightsets.md#boolean-windows) |
| `eml` | No two third-date replacements improve either minimum-width bill. Joint unseeded propagation raises the lower bound to 14,027. Freeing the common sink still costs 14,051. | [Deterministic continuation](campaign58_rightsets.md#eml) |
| `fold` | Three writes first admit mixed triples. The phase-only minimum is the number of roots minus one, plus one if the letters differ. | [Fixed components](campaign58_rightsets.md#fold) |

## Next scope

| ID | Next investigation | Control |
|---|---|---|
| `marks` | Which shortest fifth-query trees minimize paid edits and contacts jointly? | Keep the seven candidates and compare forcing the count alone against forcing its exact arrival set. |
| `matrix` | How often is the first change of any one predecessor set sufficient on the other 495 exchanges? | Keep the right-marker closure when a constant set loses a unit. On 000 optimize a question against all couplings sharing the six start marginals. |
| `rank-nine` | Which rank-six quotient extensions with ten independent columns lie beyond the 387 lists? | Start with the 822 verified incidences and require actual joint lifts. Price one temporarily wrong push against a third slot. |
| `steering` | Price expiry when the first event can trigger a paid renewal decision. | Preserve no clock, exact one-fault behavior, and the original movement tapes at reserve five. |
| `witness` | Can earlier identification of a particular protected component save the late-client suffix? | Keep joint and loss-only senders separate. Restore the other protection sites including no reserve and price early pair-specific choices. |
| `execution` | Minimize the maximum duplicate bill conditional on both 11 and 18, retaining the global cap. | Test moving an omitted cut with the same advice, and the first advice width robust to a permanent cut inversion. |
| `primes` | What is the smallest installed subset of the existing windows attaining five or seven? | Test support-unique trees, then fixed early questions and unknown fault type. |
| `eml` | For every improving alternating path, which other equalities follow with the two old pairs fixed? Can a different equation family in the 24-unit interval be completed? | Keep the full graph and require a physical transition table before claiming any price. |
| `fold` | Can writable nonphase entries ever reduce the mixed-bank price for four roots or more? | Keep both first-letter repeats. Verify completion labels using disjoint routes avoiding the changed entries. |

For the operation extensions, price successive recovery at an intermediate mobile deadline with one retained phase or one cheaper restart. On 36 keep the two-step separator bound versus the five-step common word. On a longer coefficient chain compare two exogenous write addresses with one address chosen from the first observed defect. Track messages commuting with every translation and then only a proper subgroup. Prices of delivery, multiplicity and identification remain separate.

## Research omissions and constraints

### Policy restrictions

The `primes` entry is restricted to the existing Boolean windows by the assignment. No cryptographic or factorization work was undertaken in this chapter.

### Interrupted investigations

Two preliminary EML replays were stopped under thermal pacing. One rebuilt the final table for each small name change. The second returned both narrow counts but made slow progress on completion. Updating only affected rows and maintaining predecessor lists during mergers allowed the full bounded experiments to finish. The forecast referred to six clients. These are six active games inducing 21 distinct active obligations among 153 physical clients. An early extraction omitted twelve inactive games and failed the population check. Both complete replays use all eighteen. The independent flip control caught a draft count grouped by slice rank alone. The account now conditions on distance and rank.

### Mathematical obstacles

The best height at zero marks, unrestricted early questions at all fee schedules on game 14, the complete independent lift catalogue, arbitrary earlier EML placements, unrestricted off-calendar assignments between 14,027 and 14,051 and nonphase edits on larger mixed banks remain open. The first-change proof solves the specified torus pair only. The two staged populations for 000 do not characterize all couplings. The failed projection of one hidden erasure has a different first sender in the informed control. A joint equivariant optimum for a sender already informed of all future digits was not claimed. The chain census covers the ordinary four-point obstruction. Longer boards, arbitrary charts and an unrestricted translation-equivariant repair theorem on those boards remain open.

### Technical limitations

Both runs of all six panels match the archived files byte for byte. All eleven independent tests passed twice. Sustained checks used the [campaign driver](campaign58.py) under a wrapper with one logical processor, temperature holds and reduced duty. Recorded wall times under shared thermal pacing are not algorithm benchmarks. The comparative prices count logical resources. They exclude electrical costs and storage of the free public policies. The small solver reuses LV's physical count predicates, LVI's interval lower bound and the previously checked service and movement rules. Tests independently check key arithmetic, schedules and obstructions. They do not reprove each inherited lemma.

### Scope deviations

The two fixed correlations at 000 are prescribed controls because the dual supplies only marginals. The extra product relation on the signed board is the cyclic ring operation, stated separately from a duration product and from legal movement on anonymous streams. Off-home exchange is a separate paid variant. An erasure returns a missing answer at query time in the silence control. The balance is not visible during tracking. No universal equality is inferred between the message, marker, expenditure or gate measures.
