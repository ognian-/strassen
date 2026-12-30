# Movements, service and calibration under a late change

[LVII scope](campaign57_plan.md) · [LVI](campaign56.md) · [Register](frontier.md)

## Predictions recorded before the additional checks

The [frame and braid](campaign57_sharedmotion.md), [known losses](campaign57_fivecuts.md), [gap boundary](campaign57_offsetloss.md), [calibration](campaign57_display.md), [exchange barriers](campaign57_descent.md) and [priced turns](campaign57_logturns.md) already have results. Use those as controls. The following tests concern changed timing, operation or measurement.

* For a named deletion before the final interval arrives I expect the unmatched site to be replaceable by an ordered line of active gaps decorated by saturated intervals. Compare the resulting factorial recurrence to all small direct counts. Use the result to price one delayed lookup and compare it with installing the additional transition.
* A nonuniform first assignment can use a second bit to avoid almost all late service costs. Keep one threshold and the six disjoint triple obstructions as controls. Include an address restricted to physical observation of a second threshold, with the charge for asking it.
* Expect the depth-five rooted-triple bank to cost more than the fixed-panel minimum. Test changes among the high-weight positions, using complete response classes. Check a change-certificate on two actual symbol changes, with all ties retained.
* Track the signed midpoint factor of the Pascal jump beyond a contact, switching a support before testing global exclusion. Use the three formerly certified sections as controls. Test for a return to the same contact.
* At the first chronological owner-transfer price, look for a forced repeat payment on the tail of every minimum chain. Test both rosters and compare with a checkpoint where a high count of options fails.
* For the calendar I expect extra return-level constraints to invalidate the old seventeen-step guarantee on some free offsets. Test actual entrance arithmetic separately, changing the disclosed bits and keeping the reference height window. Price an installed page against a later construction.
* On the original 1,000-probe tariff try a new permutation on the unrepaired branch. Both capacities and the inspection count have to survive the transfer. Recheck the late activation on the native clock receipts and stress the service price when a query must be forgone. These are replayed measurements.


## Ordered gaps give the missing penultimate count

[Algorithm](fiftyseven/movement_gap.py) · [Certificate](../artifacts/campaign57/movement_gap.json) · [LVI reconstruction](campaign56_onedelete.md)

On twelve ordered sites with interval jobs, the state after eleven distinct names, with one optional named deletion still available, has **433,475,096,747,034,228** possibilities. Of these 74,926,845 are already infeasible without the deletion. At twelve names there are 418,550,084,565,706,505 possibilities. Each needs 59 bits. The slight decrease in the count hides a large difference between access prices. Delaying the edit to twelve takes the last lookup from 29,009,887,374,698,518,674,672 down to 391,762,879,153,501,288,680. The changing part of the installed transition bill goes from 85,828,069,156,157,659,080 **up** to 2,055,123,607,407,313,253,976 bits. The experiment counts responses and never traverses this state space.

### Reduce a one-hole matching to a perfect one

Let $A=\{a_0<\cdots<a_g\}$ be all possible holes. The other sites form maximal consecutive runs $T_i$ before $a_i$, and $T_{g+1}$ after the final possible hole. Empty runs are allowed. The jobs entirely inside each run fill it. Indeed the sites unavailable as holes are the union of tight Hall intervals, and intersecting tight intervals have tight union. Adjacent tight intervals combine as well. After removing these jobs and sites, the remaining jobs are intervals in $A$, with at least one unit of slack on every nonempty interval. A tight interval in the restriction would lift by filling its internal and boundary runs, contradicting availability of its sites.

Replace each remaining interval $[a_l,a_r]$ by $[l+1,r]$ on the $g$ **gaps**. Hall now gives a perfect matching. In a perfect matching use arrows from each matched site to every site allowed for its job, and close under paths. Every row of this preorder is an interval. Conversely every interval preorder is realized by taking its closed rows as input intervals. Deleting a matched job at site $i$ frees precisely the sites *reaching* $i$ by alternating reassignment. With these arrows the response is an incoming column. This convention matters when direction is asymmetric.

Deleting an active job can free $a_h,a_k$, with $h<k$, exactly when some gap in $[h+1,k]$ can be freed after the corresponding gap deletion. Indeed the pair fails precisely when both sites lie in a window with only one unit of slack after deletion. Shortening turns these windows into saturated windows on the gaps. A contiguous string of blocked gaps lies in one saturated window by taking unions. Adjacent hole tests therefore recover the gap columns and determine every pair test.

Allow a gap row reaching $L,\ldots,R$ to reach also the full runs $T_L,\ldots,T_R$, a closed suffix of $T_{L-1}$ and a closed prefix of $T_{R+1}$. These are exactly the additional possibilities. Take the span from $a_{L-1}$ to $a_R$, extend within the two adjacent runs, and impose transitivity of all arrows. These intervals realize every such extended relation. A deletion inside a tight run has two types of responses.

* One active hole and one site of the deleted job's incoming column within the run. The two choices are independent.
* Two active holes. Exactly one active job must then enter that run. Use the same gap test for deleting this migrating job and the within-run test for freeing a legal destination. Equivalently a gap in the tested span must reach the deleted job in the extended relation.

Thus the response distinguishes active and tight names and reconstructs the columns, including extensions, by adjacent tests. Within a perfect system the sites assigned to a column $W$ are $W$ less the union of its strictly smaller contained columns. These are precisely one strong component. Repeated columns give no further assignments inside a component, and every member has the same extension by transitivity. For a tight run apply this rule first to its internal columns. The pre-edit possible holes are known from the optional no-deletion response. LVI recovery supplies these even if only the one-deletion vector was saved.

### Counting the extensions

The recurrence in `count` tracks the numbers of closed prefixes and suffixes, including empty and full cuts. First choose the lengths of the $g+2$ tight runs summing to $n-1-g$, then distribute the distinct job names by the multinomial. Each run of length $t$ uses the ordinary perfect count with $t+1$ undecorated cuts. At a cut $i$ of the gap line, record the number of prefix choices in $T_{i+1}$ and suffix choices in $T_i$. Set the external prefix at zero and suffix at $g$ to one, since nobody can enter from outside the board. In a subsegment, a row entering from the left can stop at a closed prefix of its active gaps, taking the full intervening runs and a closed prefix of the next run containing any required extension. Reverse the rule for an entry from the right. With no active gap the two counts are exactly the supplied cut weights.

Mark a nonempty subset of source strong components with alternating inclusion–exclusion signs. Each unmarked row avoids the marked sites. Distinct marked components cannot reach each other, so their spans are disjoint. Within a marked span, the marked sites reach the entire span. Each unmarked interval between consecutive marked sites is independent, its internal cuts unavailable to an external row stopping in that span. In `block`, selecting $j$ marked sites with intervening lengths $u_i$ contributes the ordinary counts on those intervals times $(j+\sum u_i)!/(j!\prod u_i!)$. The denominator $j!$ is essential because the marked columns coincide. A gap between marked spans can receive two independent extensions, even overlapping ones. If the entering row takes the $i$-th of $p$ ordered prefix stops, the number of surviving external choices is $p-i+1$. The suffix rule is identical. This is `extend`. Concatenation adds surviving choices and splits the names by binomial coefficients. `before` subtracts the decompositions with an additional prior marker and `prefix` then appends a marked block. Appending a final right segment completes inclusion–exclusion. The undecorated recurrence recovers every LVI full live count through twelve. Both penultimate components agree with all archived smaller square boards.

For an infeasible input use [LVI's unique failed circuit](campaign56_onedelete.md). When a deletion succeeds, the remaining job system has two holes. After removing the blocked sites, the possible pairs are exactly the pairs separated by a partition into at least two consecutive blocks. Indeed the forbidden pairs lie in slack-one intervals on the active sites. Overlapping such intervals again have slack one by Hall and submodularity, and isolated sites are singleton blocks. Realize any partition with one fewer interval than sites per block, covering the whole block including intervening blocked runs. For a circuit of $c$ jobs its $c-1$ sites must fit inside a blocked run. Conversely use $c$ copies of the corresponding interval, pin the remaining blocked sites and use the prescribed active blocks. For each choice of $a$ active sites take $2^{a-1}-1$ partitions, and sum $\binom{n-1}c$ over $2\le c\le\min(n-1,1+\text{longest blocked run})$. The all-reject response contributes one more for $n\ge4$.

For two optional named deletions the direct small check enumerates every single and unordered double omission. At three or more names, fixing one deleted name and applying LVI recovery to the remaining omissions recovers each single deletion. Before then retain the single responses. The complete counts from zero through three names are $1,6,36,216$ at three sites, and through four names they are $1,10,100,1000,8873$ at four. Install these editable tables, then at the announced time read a single unordered pair for removal and refill in ordinary mode. At three sites delaying the edit from two to three raises the final lookup from 7,776 to 23,328 and the installed price from 390 to 4,062. At four sites delaying from three to four raises them from 3,000,000 to 5,323,800 and from 24,440 to 418,130. Thus the savings on last lookup for one deletion need not survive a change in arity. These prices retain the optional states even at two names.

### A last request changed after a common prefix

The strongest physical control is [the erased sensor experiment](campaign57_erased.md). At cap thirteen, all 2,688 shortest rational walks require further movement after a reported loss to serve the integral client. On 86,016 walk and date pairs the prices two through five occur 45,696, 32,256, 4,992 and 3,072 times. In the first recorded order, after the common move five the two erasures 3 and 11 require distinct moves four and thirteen despite agreeing on the parity test. The [ticket experiment](campaign57_ticket.md) supplies a stronger warning for an unrevealed loss. Even two complete integral histories at the same order and cost may need two and four further steps respectively. The list of deletion lattices closes under common updates, just as a list of incoming hole columns determines every pair test.

Use the [complete cancellation criterion](campaign56_cancellation.md) whenever the full product domain is available, and [the LVII obstruction](campaign57_descent.md) when a move must respect the physical exchange. Even the elementary sensor version has a trap. Start from $e_1$ with $2e_2$ available at price one and $e_1+e_2$ at price two, each once in either order. The shortest rational completion takes the first. The shortest integral completion takes the second alone. Imposing the first move before disclosing the request raises the integral bill from two to three. An abstract residual group still loses information. From either $\langle 2e_1,e_2\rangle$ or $\langle e_1,2e_2\rangle$ offer $e_1,e_2$ once each with equal costs and allow all prefixes, including stopping. The defect group has order two on each start. The optimal next sensor differs. Keeping each candidate's image in that group suffices for every suffix by passing to its quotient by the selected images. This observation transfers to adjacent-hole tests above, which retain the address at which a column can be used.

## A sharper calendar with a bounded loss of level

[Proof computation](fiftyseven/movement_calendar.py) · [All cut witnesses and bills](../artifacts/campaign57/movement_calendar.json) · [Block conventions](campaign56_macroblocks.md)

Fix exactly the old seventeen-letter library, the height window, the $3/40$ ordinary-time discount, and the same public low digits. Write $a=\log_2 3$. The greatest uniform local coefficient in $G=as-m\ge r(s-t)$ is now exact,
\[
 r=2a-\tfrac52=0.66992500144\ldots.
\]
At this coefficient **six** is the smallest uniform cap on the net level drop $s-t$. The operator may finish at a higher level. Both sharpness examples are free entrances. The local upper bound even allows all low bits.

* For existence, reuse every [LVI closed interval](campaign56_macroblocks.md#constructing-a-finite-cover) and replace the minimum companion count by $s-\min(6,\lfloor G/r\rfloor)$. Cross multiplication reduces the floor to integer powers of two and three. The interval sweep ends with twelve undecided cells at fifteen bits, one at sixteen and none at seventeen. On those twelve cells the LVI hidden-pair masks work using sixteen bits alone. The very same five cells fail an unconditional last action. The prior impossibility certificates remain valid by restriction. Fifteen public bits of each coordinate plus one adaptive reply suffice. If the sensor identity must also be transmitted this costs two bits in total for the final exchange, as do the three fixed messages. The choice is public when both parties have the low digits. The three-bit neutral obstruction, the full guard-94 checks and the previous two-spare contacts are independently replayed.
* For sharpness put $V=3^k$ and $R=V-1+\lfloor h_* V\rfloor+\delta$. Use $(k,h_*,\delta)=(24946,351/200,108542)$ and $(7026,873/500,31665)$. At these heights enumerate all isolated-zero words using the exact parity recurrence and the necessary height intervals enlarged by the full drift bound. Of 103 candidate words in the first case, only `0111011111` meets the new discount, with equality at $(s,t)=(8,4)$. Of 101 in the second, only `0111011111101111` passes, at $(13,7)$. The cover already proves actual feasibility. The outer enumeration supplies necessity.

Use the [LVI switching proof](campaign56_macroblocks.md) with the new $r$. A preliminary one loses at most $0.085$ of surplus, a preliminary `01` at most $1.085$. Nine of the former and two of the latter still lose less than three. The upper bound on the increase in surplus per reference one remains $a-1$. The earlier bound on the length of an H visit reaching 128 and its payment for the additive losses remain valid. The final length coefficient $107/4$ also survives since $r/0.06<107/4$. Thus the upper calendar coefficient becomes $(127/4)/r=47.393365\ldots$ rounded upward, against the existing lower bound 6.573671. The guaranteed limiting rate near 70 exceeds 0.05150377. Neither conclusion determines the optimum calendar.

### How far is a free obstruction from height five?

Start at $R_0=5V_0-1$. After $j$ shortcuts at final level $k$,
\[
  2^j(R_j+1-V_j)=P_j V_j+M_j,\quad
  P_0=4,\quad P_{i+1}=3^{b_i}P_i-(1-b_i)2^i,\quad
  M_{i+1}=3^{c_i}M_i+[c_i=0]2^i,\quad M_0=0 .
\]
This follows by substitution in the height recurrence, since $V_{i+1}/V_i=3^{c_i-b_i}$. In particular $0\le M_j\le3^j$ by induction. For $h_*=u/q$ in lowest terms with an odd divisor of $q$, $|2^jh_*-P_j|\ge1/q$. Each explicit offset above therefore requires
\[
  3^k/q\ \le\ 3^j+131072\,2^j.
\]
This gives $j\ge k-4$ for the denominator 200 and $j\ge k-5$ for 500 by comparing at $k-5$ and $k-6$. For [the earlier seventeen-letter obstruction](campaign56_macroblocks.md) with $h_*=16/9$ the same comparison gives $j\ge9296$. The argument applies even to uncontrolled prefixes. Longer reachability and reachability of other offsets in the same cut cells remain open.

### From failed cuts to dated questions

With three spares, two expiries, the eleven-key baseline, and four nonterminal fees in $\{1,2,3\}$ quarter units, use [the LIV recurrence](campaign54_renewal.md) literally with $c=3$. This is a declared extension of the surcharge game. Publicly reveal the total. At an interior boundary of cumulative charge $t$, prepending $t$ copies of `110` to the level-24 word admits precisely $24-t,25-t$. All thirteen accepting sets were recomputed. An installed question asks whether its specified adjacent pair **ever** passes at an interior boundary. The 81 histories give 63 distinct separation obligations for the two-expiry bill. Exactly six questions suffice, with five minimizing panels. For example take $t=1,2,3,4,6,7$. The two old questions miss thirteen obligations. On histories $1113$ and $1131$ the final charge is six, but the bills are 106 and 105 quarter units. This sends the sensor problem back to physical dates and makes the additional price depend on the requested decision.

### Which construction can use the installed pages?

Fix [the nine pages](campaign56_mixbank.md) on the fresh 17,986 requests. Let construction of a supplemental record use those installed pages. Opening the key costs one and expanding stops at a page even during construction. A winning prefix need only be read until it reaches such a page, since the stored maximum there already determines the rest of the answer. Longer codes in the certificate use the same charged byte width and their unused suffix can be filled arbitrarily. Per byte width one may take the longest usable winning prefix. More choices never increase visits. Compare also the literal. For a key queried $q$ times with old walk $n$, new walk $c$, construction work $v$ and surcharge $p$ per **positive** directory read, the gain is $q(n-c-p)-v$. Choose at most one record per key by the ordinary descending capacity recurrence. Every installed-page walk and every winning prefix is replayed. A directory charging every miss as well changes the tariff.

| Bits | Original build at zero surcharge | Installed build at zero | Installed at one | Installed at six | Installed at nine |
|---:|---:|---:|---:|---:|---:|
| 1,424 | 235,092 | 235,075 | 235,117 | 235,315 | 235,342 |
| 1,488 | 234,455 | 234,403 | 234,532 | 234,935 | 234,980 |

At 1,488 bits the service at price six buys only 15 positive reads, down from 129 at price zero. The frozen page layout already improves on the old 235,299 page-only optimum even at price nine. The reoptimization here is exhaustive conditional on this layout. A joint optimum over all page layouts with the new tariff remains open.


## A second compulsory payment on the 59 to 78 transfer

[Both physical rosters](../artifacts/campaign57/movement.json) · [Verification](fiftyseven/movement.py) · [LVI ordered bound](campaign56_firstvacancy.md) · [Packing](campaign56_latepacking.md)

**Peak 96 is sharp through 110 edits** starting at six, under either protection rule. First charge a single address twice, then use the exact saturation of the owner packing. Recall that at 95 every date must serve a new owner. Owner $x$ is late when first served on or after date 78. The chain $Q$ in the ordered bound runs from the earliest moving member of date 59 to an originally late owner, decreasing strictly in first late time. Each edge uses its own late insertion. All eight chord-shortened paths $P$ on each roster contain $208,22,166,45$ consecutively. Thus the original $Q$ meets them in that order. The only nonsingleton affordable masks at 166 are
\[
 O=\{22,155,166\}\quad\text{from date 36},\qquad A=\{45,166\}\quad\text{initially unused}.
\]
It must enter 166 via $O$, since 45 lies later on $Q$. It must leave via $A$ by distinctness. In particular a late installation of $A$ is compulsory. The physical $O$ is unique.

Use the instant immediately **before** the edit first making 208 late. The only crossing between the two sides is $\{208,22\}$. Along $Q$ this crossing can only occur at its two named vertices. It is installed late at this instant, serves 22 and must have another occurrence of 22 later by the LVI packing. The two isolated dates 81 and 82 cannot help. If both 79 and 80 have changed along the path, the second restoration already exceeds the old bound. Otherwise precisely two late slots are available to the crossing and the additional 22. In particular $A$ cannot be late at this instant.

If 166 now uses a fresh singleton or an earlier $A$, this is a write beyond the old charges. Otherwise it uses $O$ and that copy must be late because 22 is late. To restore $O$ at date 36 some other request must hold 166 at or before removing it from the late slot. The unique physical copy cannot occupy both slots and each edit changes one date. This forces another singleton or $A$ write, even if at a late slot. The compulsory late $A$ on $Q$ preceded the crossing instant since 166 first became late before 22.

No selected exclusive set $C$ in the old proof meets $\{45,166\}$. The additional write is distinct from the separate 114 and 87 or 112 replacements, all restorations and final writes. A singleton cannot serve as a joining edge, and at most one $Q$ edge uses $A$. Thus every old path bound increases by at least one, to a minimum of 109. The saturated case below improves this intermediate bound. The original two rosters, first replacement lists, six-edit path, [gate verification](campaign56_gateproof.md), both 59 and 80 exclusions and all 6,639 cases involving 71 are replayed. This argument allows every affordable physical endpoint. No restriction to a particular stock of helpers is used.

### Two more payments from a saturated packing

[Mask tests](fiftyseven/movement_bridge.py) · [All path charges](../artifacts/campaign57/movement_bridge.json)

The crossing serves none of the 83 owners of $I$ in the packing. Exactly two affordable masks contain two members of $I$. They are $O$ and $J=\{22,162,190\}$ from date two. All others hold at most one. At the crossing instant 22 is late, so any present copy of either double must be late. At least one is present. If just one is present, all 83 owners of $I$ occur **exactly once** and all slots except the crossing and the double serve exactly one. This forces additional payments beyond the old ordered count.

* If both 79 and 80 change at any time, there are two extra charges for the second displacement, restoration and singleton. If $J$ is present at the crossing its late insertion is a third charge. It cannot join $Q$ since 162 and 190 have no exit from this pair and 22 except by repeating a vertex, and neither is an allowed endpoint. If $J$ is absent the sole double is $O$. Its 155 requires a second singleton, furnishing a third charge by the next argument.
* If only one of 79 and 80 changes, the crossing and sole double occupy the only two mutable late dates. Each original double is physically unique. When it first leaves its early slot its two exclusive owners must obtain other coverage before it can move late. At the packed instant neither has any other coverage. When the double leaves its late slot both must again receive separate replacements before it can return to its original address. For $J$ this requires separate repeat payments for 162 and 190, on top of the insertion of $J$ and the earlier charge at 166. The only fresh masks meeting those two are $\{162\},\{22,162\},\{190\}$. None can join $Q$. For $O$ the repeat singleton for 155 and the additional 166 payment established above give two distinct extra writes.

It remains to find a third payment when $O$ is the only double and there are two mutable late dates. Each path continues through $45,147,78$ in that order. The only nonsingleton masks meeting 147 are the unique original $D=\{45,147\}$ from date 53 and the fresh $F=\{78,147\}$. Both are compulsory late insertions in $Q$ since the path enters 147 before reaching 78. Neither 147 nor 78 belongs to $C$. A singleton for either owner or a repeated installation of $F$ pays the desired extra charge immediately.

Otherwise $F$ covers 147 when it first becomes late, and $D$ covers 147 when 45 first becomes late. At the packed instant neither late slot contains 147. Therefore $D$ must return early. At a moment between its late and early copies it is absent. Only $F$ can cover 147 at that moment. Thus its single installation persists from the first move of 147 through the restoration of $D$, including the moment just before 45 first becomes late when $D,F$ occupy both mutable late slots. After that restoration $F$ must serve a new owner, necessarily 78. To remove it later there must be a late backup for 78 or the removal must itself replace 78 at the same date. That backup cannot predate the two-slot occupation. Apart from the fresh options already charged, the only choices are original masks from dates 74 and 75. A later insertion of either at a late date is a new payment. Indeed a $Q$-edge using a mask containing 78 has successor of first late time at most that of 78, and along $Q$ must have been paid before the first move of 45. This proves at least three extra payments in every case and hence the bound **111**. Eventual feasibility at 95 remains open.

The reverse test uses the [charged checkpoint board](campaign56_batchtriples.md). At width sixteen and offset two, withholding the best next choice at an interruption raises the public bound 63 to 64 when the first checkpoint is four. Interruption 14 loses option 15, with the local cost rising from 59 to 64. With first checkpoint five, interruption four loses option eight, raising 63 to 70. This gives a missed-credit test for a new owner transfer. Remove the helper *already used before* the required instant and check the next payment, just as a previously paid $A$ fails to supply the later copy.

## An address that chooses the measured cohort

Keep [the physical temporal quote](campaign56_latereward.md). At founder dictionary address 41, the pinned cut uses positions 151 through 156 and the destination is 181. Measure the destination ancestry to test $d\le16$ after the standing $d\le15$ test. This targets cost $c=d+3=19$ and permits direct replay with the proper join and legality guards. No compatible new cohort after T38, or replacement for T32, was available. All calibration here remains retrospective.

For one arbitrary preassigned bit and at most $K\le97$ second probes, require an addressed class to be inspected as a whole. In reward order nine and ten the exact losses on a joint sweep and on individually assigned rewards both equal
\[
                    \min(6,97-K).
\]
For the worst of two common rewards the exact loss is $\min(3,97-K)$. Without a read use [the six disjoint triple obstructions](../artifacts/campaign56/latereward.json), splitting the six price-19 starts three and three for the common-reward guarantee. With any inspected class the other class has at least $440-K$ starts and must use one common word. A loss below six requires that word to accept both rewards because the 149 starts of cost 17 cannot all be inspected. At least $97-K$ starts then pay at least one at reward nine. For $K\ge91$ inspect the $K$ highest prices and leave exactly $97-K$ price-19 cases in the low group. The result uses all possible first assignments as a benchmark, including assignments costing more to discover than a physical threshold.

Now keep the actual first bit and give the high class a **second address bit** selecting whole cohorts. Charge one installed flag per cohort, eleven total if used. Unselected high starts reject both rewards. This remains optimal separately for every such cohort by its nonpositive aggregate gain. Selected high starts test $d\le16$. The exact minimum positive inspections to gain $j=0,\ldots,6$ units are
\[
                 p_j=(0,5,12,20,29,38,53).
\]
The six productive cohorts each contribute one, and enumeration includes every subset of all eleven. The same schedule works for individual and common rewards. For $u$ uses and capacity $K$ add to the first 880 units
\[
      \min_{j:p_j\le K}\{(6-j)u+2p_j+11[j>0]\}.
\]
With fresh reads replace $2p_j$ by $up_j$, which makes the empty choice optimal. A separate unconstrained stored flag per start would cost another 440 units at this tariff, sufficient to encode all three actions outright. The cohort mask fails prospectively on the archived reserve split. Selecting the cohorts with training gain inspects six held high starts and gains zero. Both held exceptions occur in T37 and T38. Thus the extra address has a demonstrated pooled value and no validated predictive gain.

## What survives a lost right to read?

### Shared pure substitutions

[Frame comparison](campaign57_sharedmotion.md) · [Traces](../artifacts/campaign57/sharedmotion.json) · [Five losses](campaign57_fivecuts.md) · [Six-loss control and exact gap threshold](campaign57_offsetloss.md) · [572](campaign57_bothends.md)

The two changes of setting $BC,CB$ detect the ordered switch after every shared pure substitution through powers one and two. The six oriented edges on three trace signatures have multiplicity 576 each. Either individual coordinate misses exactly 1,152 of the 3,456 changes of chart. For **comparison of both histories in one fixed unknown chart**, allow repeated paired readings at those two settings, losing up to $r$ readings with a public erasure indication. A fixed schedule needs exactly $2r+2$. Either coordinate can be the sole witness, so both need $r+1$ copies. With feedback the price is $r+2$. Obtain one successful reading of each, stopping upon separation. The adversary can spend all erasures first and choose an edge invisible on the first successful setting. The argument also covers the squared traces. At fourth powers even the complete pair fails. Identifying one history alone requires the [separate chart information](campaign57_sharedmotion.md#when-the-reader-cannot-see-the-change-of-chart).

These are reading prices. They add no crossings to [the four-crossing common lift](campaign56_centralcut.md). The single-setting calculation with changed live images covers 884,736 assignments in 59,884 pure orbits. Under five known missing dates the gap maxima are eight and six with the endpoint hidden and fixed, respectively. Both displacement maxima are six. Different surviving gaps at equal displacement and endpoint first occur with ten known losses. At 572 only the $b=3$ class indexed 8 is excluded here by the separate [both-ends calculation](campaign57_bothends.md).

### A blackout on one calibration date

Keep [LVII's paired and common calibrations](campaign57_display.md), nine dates, both activation stages, credit 600 and two expiries. As an additional stress test, before the next pending purchase and activation choices the opponent may publicly withdraw **both** pending and current readings for that date. Once withdrawn the right is spent. The premium compares to each horizon's ordinary optimum without withdrawal. It includes a possible stop just after a pending payment. Thus each stage with a withdrawal remaining takes the larger of the ordinary stage with that right carried forward and the disabled stage with it spent. Both stages separately minimize all legal choices. Setting a known failure date in advance gives a lower bound, replayed for every date. A fully unannounced loss following an already paid order is outside this timing.

On the nominal terminal game the old charges and the ceilings of paired replay durations give baselines 11,462 and 12,554 ms. One withdrawal adds exactly 3,243 and 2,215 ms respectively. In either case advance announcement of a single worst date already forces that much. Under the rectangle calibration and unknown horizon the following premiums are in ms, rounded to the nearest unit. The charge using ceilings takes the greater rounded duration on the two archived runs for each date and instrument.

| Gain and band | Posted, intact | Posted, withdrawal | Ceilings, intact | Ceilings, withdrawal |
|---|---:|---:|---:|---:|
| Paired lifetime |6,104|10,604|4,843|9,101|
| Paired concurrency |6,087|8,080|4,465|8,664|
| Common lifetime |6,334|10,799|4,995|9,101|
| Common concurrency |5,923|8,054|4,421|8,672|

All four ceiling-based policies meet 5,201 before the loss and all four fail afterwards. This is a finite service guarantee conditional on the fitted gain bands and known charges. The use of both archived clocks in setting the ceilings means that this stress comparison is retrospective. The [frozen validation, service and solvency thresholds](campaign57_display.md) remain the out-of-fit test.


## Beyond the right-hand Pascal contact

[Slabs](fiftyseven/movement_pascal.py) · [Bounds](../artifacts/campaign57/movement_pascal.json) · [Earlier jump](campaign56_jumplens.md) · [Both changes of support](campaign55_trianglejoint.md)

The jump continues to at least **$m=27$** after the second contact $m_*=17.649818947352\ldots$. Throughout $m_*<m\le27$ there are exactly two maximizing triangles on the continued curve. A keeps endpoint E and B now uses H. At fixed $m$ in this interval, A wins locally below the jump and B above. The abandoned J contact cannot recur here. At $m=27$ the new jump lies within $10^{-7}$ in both coordinates of $(n,w)=(31.5753115148,5.5955364208)$.

In the notation of [the divided-difference proof](campaign56_jumplens.md#a-stable-equality-test-and-a-stable-exclusion), intersect H with R for the B triangle. Solve $g_A=0$ and $\Delta=0$ with this new $x_B$. At the LV contact H and J give the same left vertex, so the two systems agree there. The stored isolation lies inside the first new box. The earlier 1,537-slab certificate, both isolated events and the $m=16$ section are preserved as controls.

Use rational slabs centered on proposals of radius $d$ in all three coordinates. With $C$ the inverse central Jacobian in $(n,w)$, bound $I-C\partial_{n,w}(g_A,\Delta)$ by interval arithmetic. The norm, the centered residual divided by $d$ and the remaining drift from the entire $m$ interval have row sum below 0.986716 on all 401 slabs. The image lies strictly inside each box. The smaller radius $10^{-7}$ works at each endpoint and center without drift. Adjacent boxes therefore identify a single graph. All interval evaluations use the earlier outward-rounded arithmetic. The first box straddles the known event to identify the root.

The only newly active outer exclusion is H against P. Replace the former J support in the concavity and outer endpoint tests by H. Check J separately on **both** triangles. A has a strict margin at J, while on B the J slack has derivative at least $256264\cdot10^{-10}$ in the first box. Each subsequent box either verifies positive derivative or bounds its possible movement by $d$ times the maximum absolute derivative. In the latter case the center's rigorous lower margin exceeds that movement. This argument excludes a second zero even where a whole-box substitution loses the sign.

All other enclosure and lens inequalities from [the ten-arc proof](campaign54_metric.md) remain strict off the prescribed contacts. In particular the cleared midpoint margin
\[
  \tfrac14 F_P(r,s)
  \left(\frac{\rho_R(x_A-x_B)}{(r-x_A)(r-x_B)}\right)^2
\]
is at least $10^{-14}$ throughout. The old concave middle and both outer exclusions thus force exactly the two candidates, including their supporting contacts. The new determinant $D=\partial_n g_A\,\partial_w\Delta-\partial_w g_A\,\partial_n\Delta$ is negative. Both width derivatives are negative. Along $g_A=0$ one has $d\Delta/dn=-D/\partial_wg_A<0$. Since $g_B=(x_B-x_A)\Delta$ there and $x_B<x_A$, increasing $n$ gives B the greater width. This continues one sheet. It gives no claim beyond 27 or about other sheets.

## Reopening the physically priced raw branch

[Directed replay](fiftyseven/movement_walk.py) · [Bills](../artifacts/campaign57/movement_walk.json) · [Complete service and sensitivity results](campaign56_stoplists.md)

In the previous tariff-1,000 comparison the sole policy change from three to four installed orders was on the 3,807 tuples answering yes twice to tests 41 and 16. This leaf takes the raw walk. Keep the remaining questions and repaired leaves, both capacity bills and the full 371-program sensitivity intersection fixed. Reconstruct the physical directed program under the two old orders and four independent shuffles seeded 56188 through 56191. For each of the 22,842 walks the physical verifier checks completion and bill. The six capacity sums are identical at 297,792 and 169,209 although 2,442 individual tuples change directed work across these six orders.

| Order | Even rows, work | Odd rows, work | Total work |
|---|---:|---:|---:|
| Three-list deployment |2,452,320|2,451,069|4,903,389|
| Four-list deployment |2,452,165|2,450,918|4,903,083|
| 56188 |2,452,279|2,451,038|4,903,317|
| 56189 |2,453,165|2,451,916|4,905,081|
| 56190 |2,453,185|2,451,935|4,905,120|
| 56191 |2,452,751|2,451,511|4,904,262|

Among the four new proposals nominate 56188 on even positions in ascending program order. It retains a 31-probe improvement over the three-list order on odd positions, but exceeds the four-list order by 120 there. On the full leaf it gains 72 and loses 234 respectively. The original advantage 306 survives. At setup 48, a new fourth list using this nomination would still pay for itself relative to the old three-list deployment.

There is a universal lower bound on directed work, independent of how any service ties are resolved. At least one root arc and a six-level successful check must be paid in the opening. Each of the remaining 47 advances inspects at least one outgoing arc and supplies a successful depth-eight certificate truncated at the end. A successful certificate with $r$ gates remaining after the move needs $\min(8,r)$ positive-depth entries. Even a memoized success requires an earlier witness for the same key. Two such chains for different advances have different values of remaining-gate count minus requested depth, constant on each recursion. The opening's value is different again. No charged edge can pay two chains. Thus work is at least $1+6+47+39\cdot8+28=394$ on each tuple and 46,027,080 in total. This lower bound is loose. The new measurements cover the raw leaf of the selected policies. Global optimality among directed permutations with tied service elsewhere, and whether a different three-list deployment can close the gap, remain open.


## A single stock for five adaptive questions

[Programs and edit audit](../artifacts/campaign57/movement_tips.json) · [Reconstruction](fiftyseven/movement_tips.py) · [Original fixed and adaptive bounds](campaign56_batchtriples.md)

Nineteen physical triples suffice, reducing the previous installation of 37. The panel rebuilds the signatures from 184,350 actual nonreference edited outcomes and retains every one of the 4,214 distinct signatures at 492 source and pilot pairs. One error is shared between the original 33 readings and the supplement. Delivery uses at most five supplemental answers. The installed stock, in proposal order, is
\[
 629,1419,296,460,487,764,777,813,894,1061,1137,1223,1242,1325,
 1341,1423,1425,652,1424 .
\]
Relative to LVI's optimal fixed 17 positions, remove 665 and 938 and add 629, 1419, 652 and 1424. The first two were taken from the difficult pilot cases. They become the first reads on 234 and 235 ambiguous receipts. The three exceptional receipts 36, 16,388 and 4,294,983,684 use 1,061, 296 and 1,341 respectively. Earlier roots were proposals, with the exhaustive legal continuation test deciding among them.

At each proposed reading retain both masks of still possible signatures, one with an error left and the other with none, and the set of already used positions. Stop only when all candidates share a label. Replaying the saved programs branches on every allowed lie and checks that no position repeats. Of 650 ambiguous receipts, 224, 168, 65, 114 and 79 use respective maximum depths one through five. At a tariff of one per distinct state opened to compile a tree on the fixed stock, rebuilding all trees costs 7,348. This excludes discovery of the stock. Each deployment pays the stock plus actual reads. If reloading only the active addresses on a change of pilot, 92,316 of the 421,850 ordered distinct pairs need no new addresses. Another 91 need eleven, the largest reload. These are counts of receipt pairs, without assuming that real histories are uniformly distributed.

The fixed-panel lower bound of 17 applies to **any** feedback stock. Two different labels whose pilot and entire stock signatures differ in at most two places could give the same corrupted joint answer. Any adaptive traversal would then see the very same replies. The integer dual charging all 26,395 inequalities is replayed. Each of the 19 selected addresses has a private tight inequality in the archive and therefore cannot be deleted from this stock. Global optimality remains open.

### Why a small change of stock cannot close the gap

Every successful installation of eighteen **must abandon at least four** positions of the displayed nineteen. Remove $r=1,2,3$ addresses and allow $r-1$ arbitrary new ones. Only inequalities intersecting the removals with old slack at most $r-1$ need attention. Recalculate their residual demands. A demand exceeding the new allowance kills this choice. Every replacement must lie in the intersection of supports with residual demand equal to the allowance. For two replacements the first must also lie in one specified residual unit support, if any. Try each such first position and intersect the remaining unmet supports to choose the second. Eliminate order duplicates without eliminating a case where only the second choice of orientation works.

The three searches leave respectively zero, eight and 1,311 installations satisfying all fixed inequalities. On receipt 4,294,983,684, identify each available column with its complement up to swapping replies. Keep multiplicity and sort the columns. The eight installations give seven different menus, the 1,311 give 336. **Every one fails at depth five** on that one receipt, exhausting 4,681 and 178,577 distinct search states over the two studies. This also excludes smaller menus retaining sixteen positions by adding arbitrary unused tests. The proof is local to the stated intersection size. Reproduce this additional exclusion with the module entry point below. It rebuilds the same physical pilot table as the ordinary panel.

    python -B -m composition.fiftyseven.movement_tips

### Shorter compatibility check through two symbol edits

Use the first nine tips of the real width-six tape `new-6-0`. Choose each right group of five containing tips zero and one and the four remaining left tips. On the right enumerate every one of the 105 rooted binary labelled topologies. Test each of the fifteen left topologies. Change character zero of tip zero, then character one of tip one, exchanging symbols one and two. Keep all minimizing right root profiles with multiplicity for the joined Fitch score.

Store buckets of right topology indices ordered by the original score, with the best score at the head. One leaf character edit changes the optimal score of a fixed joined topology by at most one. Indeed retain a minimizing assignment to the internal vertices and only the incident edge can change, then reverse the comparison. After $t$ edits read old scores in order and recompute the new score. Once the next old score exceeds the best new score plus $t$, stop. Strict inequality retains every tie. At both edits use the **original** index, so the first partial read never pretends to have built a complete second index.

| Prefix | Direct joined scores | Inspected | Queries whose old answer changed | Distinct tied profiles summed | Tied trees summed |
|---|---:|---:|---:|---:|---:|
| One symbol |55,125|15,150|525|2,255|3,579|
| Two symbols |55,125|17,681|525|2,277|4,031|

The full audit computes every score and compares the complete multisets. Charge one initial bucket write per old row, one header read per new query and one unit per inspected score. The original catalogue and output writes are common to both methods. On the first changed tape the index costs $55125+525+15150=70800$ against 55,125. Through both tapes it costs 89,006 against 110,250. This illustrates a concrete reversal of the break-even point. The check concerns these restricted groups and a topology index. It does not replace [the full changed-tape cache experiment](campaign56_batchtriples.md) with its 510 false projected hits.


## What crossed between the lines

The common question is **when can an action still make use of a distinction?** A list of covered labels can hide that a helper was already spent. An integral lattice can hide which reading will be lost. Two ends of the same price interval can meet a stopping allowance and still fail when an intermediate purchase is disabled. A stock can have enough Hamming separation while missing the only questions that can be asked early enough. The tests above use completely different legal moves.

Three useful transfers were tested in both directions.

1. For a history with one possible deletion, retain its incoming columns. They become complete answers by shortening the slack windows on the ordered sites. Conversely, [the lost sensor](campaign57_erased.md) shows why even a correct defect group needs marked positions. The two-deletion reversal is an audit of which cost advantages survive an extra forgotten name.
2. Disclosing the sensor address can erase a saving in the reply price. The Collatz obstruction supplies necessary bit questions. In reverse, the three-spare calendar forces six separately addressed contacts on actual positive words even though the old two contact tests suffice on their original game. The six temporal exceptions illustrate the same distinction between flexible and physically installable addresses.
3. At a contact, an equality can conceal an additional constraint. Use a divided difference for the Pascal tie, the older support for a reverse sign test and the cleared midpoint identity to forbid a third optimizer throughout the new interval. On the discrete board, use the whole collection of tied profiles to certify a safe skip after each edit. The smooth branch then provides a control in which service sums stay tied but directed work changes. These are separate arguments. Equality of an observation alone supplies no transfer theorem.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `knots` | Two common settings cost exactly 2r+2 fixed or r+2 adaptive paired readings under r announced erasures. Five losses yield gap maxima 8 and 6, displacement 6 and 6. Only the b=3 class indexed 8 is excluded at 572. | [Shared motion](campaign57_sharedmotion.md) · [Losses](campaign57_fivecuts.md) · [Offset](campaign57_offsetloss.md) · [Paths](campaign57_bothends.md) · [Erasure price](campaign57_movement.md#shared-pure-substitutions) |
| `search` | Eleven names on twelve sites need 433,475,096,747,034,228 editable states. Two deletions reverse the last-lookup saving on both tiny boards. After a common move parity alone misses the next required integral correction. | [Gap construction](campaign57_movement.md#ordered-gaps-give-the-missing-penultimate-count) · [Erased sensor](campaign57_erased.md) · [Route dependence](campaign57_ticket.md) |
| `collatz` | The sharp 17-step local coefficient is twice log₂3 less 5/2, attainable with net drop at most six and impossible at five. The global upper coefficient falls to 47.393365. Six physical contacts solve one three-spare deadline. Fixed pages lower a refitted build bill by 52. | [Sharpness and remaining reachability](campaign57_movement.md#a-sharper-calendar-with-a-bounded-loss-of-level) · [Checks](../artifacts/campaign57/movement_calendar.json) |
| `phylo-invariants` | A single stock of 19 gives depth five for every pilot. Any successful 18 must replace at least four positions. The minimum is between 17 and 19. A changed-score certificate verifies all tied profiles on two successive symbol edits on a nine-tip slice. | [Construction](campaign57_movement.md#a-single-stock-for-five-adaptive-questions) · [All programs](../artifacts/campaign57/movement_tips.json) |
| `continuation` | Swapping 59 and 78 at peak 95 needs at least 111 edits on either roster and under either rule. The gate prices 6 and 10, exclusion at 80 and all 6,639 marked cases survive replay. | [Packing](campaign57_movement.md#two-more-payments-from-a-saturated-packing) · [Charges](../artifacts/campaign57/movement_bridge.json) |
| `display` | With the recorded reading ceilings, all four unknown-stop rectangle premiums meet 5,201 before a date loses both quote rights. Every one then fails. | [Disjoint validation](campaign57_display.md) · [Additional exposure](campaign57_movement.md#a-blackout-on-one-calibration-date) |
| `temporal-actions` | An extra flag per cohort reduces 97 second probes to 53 on the pooled corpus. The training mask gains nothing on reserve. For one unrestricted first bit the joint loss with capacity K is the lesser of 6 and 97 minus K. | [Cohorts and prices](campaign57_movement.md#an-address-that-chooses-the-measured-cohort) · [Physical address](../artifacts/campaign57/movement.json) |
| `smooth` | One new physical order gains 31 held probes over the old three-list choice on the raw leaf, losing 120 against the fourth. Four fresh shuffles preserve the 306 advantage. Universal work is at least 394 per tuple. | [Traversal](campaign57_movement.md#reopening-the-physically-priced-raw-branch) · [Bills](../artifacts/campaign57/movement_walk.json) |
| `pascal-metric` | After the second contact the two maximizing triangles continue through m=27. The discarded support does not retouch. All 401 new slabs exclude a third triangle. | [Support change](campaign57_movement.md#beyond-the-right-hand-pascal-contact) · [Certified bounds](../artifacts/campaign57/movement_pascal.json) |

## Next scoped investigations

* `knots`. Keep the two marked settings while allowing one unknown false reply as well as a lost reading. Test the first new 572 degree class with both incident and internal budgets. Return a surviving path to the common lift and inverse movement test.
* `search`. At two optional deletions, characterize which ordered state determines all three-hole tests. Compare costs on five sites. On the physical lost-row board, price a sensor disclosed exactly one move later and recover the obstruction at indices 3 and 11.
* `collatz`. Seek actual prescribed-start entrance or exclusion for an entire sharpness cell, keeping the exact correction term. Refit the page layout jointly with installation and positive and negative directory reads. Check the first new deadline where totals and all six current questions fail.
* `phylo-invariants`. Decide whether depth five is possible with a different stock of 17 or 18. Retain the support of the hard pilot cases while varying the rest. Price the score-bucket bound against full changed-tape cache service and preserve every minimizing profile.
* `continuation`. Test equality at 111 by following the actual backup for 78 throughout the exchange. Require both plans and the full physical masks. Compare a second interruption on the width-sixteen board with the repeated-cover lower charge.
* `display`. Move withdrawal after the order is prepaid. Can a narrower calibrated band keep service under 5,201 at every stop with a real credit reserve? Check the fixed and late disclosure controls on newly measured, disjoint jobs.
* `temporal-actions`. Test the first compatible native cohort on the frozen six-tip question before fitting any threshold. Compare paid cohort indexing with a two-bit clade measurement under individual rewards. Include T32 when a compatible prefix appears.
* `smooth`. Require matching service on both capacities. Use symbolic directed certificates to improve the universal work floor among all tied policies, then price the best new name on all four leaves including repair and setup 48.
* `pascal-metric`. Continue the H support after 27 by rescaling the midpoint inequality. Decide whether an endpoint test, loss of a strict ten-arc guard or coalescence of the triangles acts first. Return to the old two isolated events and the m=16 section.

## Limits and replay

[Tests](../test_composition57_movement.py) exercise the small boards, positive integer paths, changed-level and 94 controls, physical costs and signed midpoint identity. The seven panels beginning `movement` use the regular [LVII runner](campaign57.py). The display comparison consumes existing clock receipts. The three-spare schedule is a specified extension of the earlier recurrence. Scaled calibration, site addresses and legal continuation domains are kept explicit. No claim concerns unrestricted Collatz behavior or global directed-menu optimality. No new compatible temporal cohort was available. The edited-profile and physical shuffle work used restricted slices so full-board transfer remains open. Thermal pauses and a stopped exploratory inequality-pruning pass changed no reported conclusions. The completed panels were run twice on one CPU.
