# LVII · Which later action is the customer buying?

[Plan](campaign57_plan.md) · [Replay](fiftyseven/rightsets.py) · [Archive](../artifacts/campaign57/rightsets.json) · [Checks](../test_composition57_rightsets.py)

## Expectations before the new replays

These were written after reading the LVI contracts and results. The proposals belong to the [Geometry of Context investigation](context/README.md). Here a distinction is tested by changing one later operation, then measuring both installation and use on the same underlying data. The numerical predictions concern the new replays only.

| Study | Prediction | Control and return |
|---|---|---|
| Receipt | Two opportunities should let a conditional choice save a paid contact in a restricted tree. | Compare every fixed ordinal and price a replacement even if never redeemed. |
| Matrix | A candidate pair of exterior payments survives the single-edge screen. I expect the joint crossing to fail. | Push a nonlocal transposition through the same screen. Give a subgroup a price and a date before disclosing the full client. |
| Two-slot XOR | The visible partial output should raise the relaxed lower bound on 26. | Retain a physically achievable program. Compare the next possible dependent release against an actual basis lift. |
| Steering | One independent latch will fail. Two toggles should suffice, with a higher reservation than acknowledgement. | A missed update followed by an inverse must still expire. Reprice the reserved units on the seven measured tapes. |
| Witness | At horizon two, the joint address should fit three labels, with an extra command needed by one common first policy. | Compare three earlier client policies and no loss disclosure. Test the extremal command list against every outage. |
| Execution | Eleven installed cuts should suffice. | Move a missing late cut to an early date, replay the damaged transcripts and return to the measured 601 case. |
| Boolean windows | At least seven tests should be required under withdrawal. | Keep six on the no-withdrawal problem, price the extra stock, then remove a physically named support. |
| EML | At least one earlier optimum should be movable by a prefix change followed by matching. | Require all late transitions and compare a self-return against both the old prefix and a shared successor. |
| Fold | Three services should be sharp with two writable destinations, all extremal banks obtained by moving dropped sides. | Compare one mutable destination and extra pending repeats. Competing phase assignments must work on one physical installation. |


## Fold · all extremal banks

**Two writable destinations take the maximum from two services to three. Every optimal triple consists of three dropped sides of two-host fibres with the same partial letter.** There are $2\binom{14}3=728$ choices. They all work even with both first-letter repeats. The answer table and initialization can be refitted as before. This counts distinct dropout pairs. Two bits can choose one of the three preinstalled services. They cannot in general name two arbitrary destinations.

Use [LV tightness](campaign55_otherorigins.md) and [LVI labels](campaign56_oneslot.md). Write $P,Q$ for the physical actions of $p=2,q=256$. Let $U,V$ label every state by the completed fibre after $pq,qp$ respectively, $n$ the old host counts. Then
\[
 U=V\circ P,\quad V=U\circ Q,\quad
 \#U=n-e_A,\quad\#V=n-e_B .
\]
The two deficits determine the pair. If they differ, the unique state with unequal labels is the pending host. It must receive *both* a $P$ and a $Q$ transition from initial states different from itself. The common labels after fixed phase composites can be read by the seven nonphase letters. This remains true for any completed state common to two interpretations when only phase letters change.

### Phase changes

First change two entries of $P$, at $i,j$. Only $x=U(i),y=U(j)$ may vary in $U$. In $V$ they occur at the $d,e$ predecessors under $Q$. For one change of each kind, $P(i), Q(j)$, instead use $x=U(i),y=V(j)$. Only the fixed $Q$ predecessors of $i$ and fixed $P$ predecessors of $j$ additionally depend on these variables. Indeed a two-letter path not traversing either writable entry has common completed endpoint. Thus the fixed residual count vectors are

\[
 \begin{array}{c|cc}
  &R&S\\\hline
 PP&e_A+e_x+e_y&e_B+d e_x+ e e_y\\
 PQ&e_A+e_x+e e_y&e_B+d e_x+e_y .
 \end{array}
\]

If some variable has no fixed predecessors of its indicated kind, its site cannot be pending. Its two labels coincide, so that variable is fixed or copies the other one. In either case the displayed counts leave at most two services. This includes coinciding mixed slots, when any predecessor of a pending host must come from outside.

Suppose $d,e>0$. Three services require both variables to vary, since fixing one leaves a single remaining variable whose varying positive coefficient and one deficit permit at most two choices. For $PP$ put $d\ge e$ by exchanging sites. If $d>e$, then $d+e+1\ge2d$ forces $d=e+1$, and $S$ has exactly two labels with multiplicity $d$. Then $y$ must be the one other than $x$, leaving at most two choices. If $d=e$, $A$ determines $B$, so three services require $R$ to have three different labels. Then $S$ has at least $3d$ entries with repetition, forcing $d=1$ and $R=S$. For $PQ$, if $e\ge2$ then $e+2\ge2e$ forces $e=2$, and $R$ has exactly two labels each appearing twice. Then $A=x$ is the other label. Apply the same argument to $d$. Thus $d=e=1$ also here, and three choices require $R=S$ with three distinct labels. The finite check verifies these count arguments independently for every positive predecessor count through four.

In either equality case the deficits coincide, so all physical states have identical $U,V$ labels in each service. The varying sites carry **different** labels. Every fixed transition by a phase letter preserves labels and thus cannot enter a varying site from elsewhere. In particular these sites are distinct, with their own immutable phase entry a self-loop. Neither site can be a pending host without initializer. At a four-host fibre in an undropped service all names have their own initial state. The completed name is immediately incompatible with each other name. The root must send each phase to its own partial state, since the complementary step must reach completion and another partial or the root fails this test. Each partial in turn reaches the completed name. Thus no varying site can represent a four-host fibre. All three are two-host dropped sides. The varying site cannot be the completed side, which receives the step from the root side. The letter that loops there identifies the partial bit of that side. A mixed installation would require one of each kind of partial bit for every remaining pair out of three, which is impossible.

### Nonphase changes

For one mutable $P$ entry and one mutable nonphase entry $r$, all $U$ endpoints except one are common. The [single nonphase loop test](campaign56_oneslot.md#upper-bound-even-when-the-answer-tables-change) recovers their labels. For each $t\ne r$ outside the phases, insert all other nonphase letters except $r,t$ and test the $t$ loop. If some such $t$ is absent, test $r$ before or after inserting that $t$ on the resulting two distinct states, at least one test being immutable. For full projection the top and the coatom missing $r$ are reached from their $t$ predecessors by fixed $t$ transitions. For either desired label there are six predecessor choices, of which the deficit and the one excluded $U$ source can remove at most two. The remaining variable permits at most two $U$ vectors, and $V=U\circ Q$ follows.

For two mutable nonphase entries take their letters in a two-set $J$, padding if necessary. Both phase maps are fixed. The completed bottom representative after a phase composite is common. Indeed from it each upper label with at least three new bits is reachable by three transition-disjoint paths using cyclic orders of those bits. The two mutable entries cannot block all three. This gives at least $128-1-7-21=99$ distinct descendants under either interpretation, above the [77 bound](campaign55_otherorigins.md#why-changing-initializers-cannot-reuse-a-table) for any other label. The same paths give a common representative for each of those high labels.

At a shared completed state, its two $J$ bits are determined by inserting all other nonphase letters. Of the four possible labels reached, only the one missing both $J$ bits could have nonunique completed hosts. All others have a unique common representative. If the interpretations differ on a bit $t$ outside $J$, insert all letters except $J,t$ and the phases. The resulting adjacent labels must **both** have nonunique hosts. Therefore both $J$ bits were absent and the two labels missing $J$ and $J\cup\{t\}$ must both be three-host fibres. The archive has at most one such $t$ for each $J$. At the original differing state both $J$ entries must be mutable, since either fixed transition would preserve the discrepancy while introducing a $J$ bit. Thus a single physical state can differ on a single bit, giving at most two services.

**Return construction.** In each surviving triple assign the two undropped root sides to slots 246 and 247 in increasing order. Their common partial letter loops, its complement points to the appropriate ordinary completed host. [Replay](fiftyseven/rightsets_fold.py) closes all original 25 contexts under repeated insertions on each of the 28 individual tables, then actually conjugates the three tables for every triple, checking identity outside the two slots. This verifies every extremal assignment using the same two writable entries. No classification of all smaller nonextremal installations is implied.


## Boolean windows · a two-installation premium at either speed

Keep the [six grades, two tariffs and sixteen given observations](campaign56_beforerate.md). The root answer survives. The adversary can then withdraw any one installed test, naming it before the second read. Hardware and read fees $s,r$ are nonnegative per test and per worst-case interrogation. The exact answers are
\[
 \begin{array}{ll}
 \text{intact}&\min(5s+5r,\ 6s+4r),\\
 \text{withdrawable}&\min(7s+5r,\ 8s+4r).
 \end{array}
\]
The crossing stays at $s=r$. This contrasts with the [learned clade menus](campaign56_stoplists.md) where a later repair changes the optimal number of names and repricing inspections can buy yet another name.

Each question is a frozen or conditional test at its own grade and eligible support, chosen before the requested contract. Number the [144 columns](../artifacts/campaign56/beforerate.json) from zero. The [tree checker](fiftyseven/rightsets_service.py) uses these banks, root first.

| Worst reads | Tests | Supports |
|---:|---|---|
| 4 | 78,15,61,4,32,7,127,132 | 22642,29036,31340,29156,30821,30820,31595,32737 |
| 5 | 78,0,35,4,8,132,141 | 22642,29028,30828,29156,30822,32737,26723 |

Both survive deleting **all** interrogations of one support. Each bank uses only one grade per support. The certificate stores every surviving tree on both root replies. A leaf recovers the original class, hence its full tuple of twelve eligibility sets, including all infeasibilities. Use the original optimal reply at every starting mask. The same simulation at each arrival preserves the two change premiums 4 and 4 on 94 and 1,355 feasible intersections and the original delay check for changes of up to fifteen orders. These two fees pay for interrogation separately from the service. Timing the interrogations as additional rotation delays would need another test.

Four reads force exact bisection. The original 32 five-test panels that even separate the pairs after balanced first and second tests each fail a later bisection, and six suffice. With withdrawal each half now needs two second tests and their lists are disjoint. In all **12,810** root and double-child choices every pair within a half must be cut twice among nonroot tests. For any still-uncut pair **both** remaining slots of a seven-test bank have to cut it. For each singly cut pair **one** must. The simultaneous test always fails, even allowing repeats. This refutes the initially plausible price of one spare.

Even with arbitrarily many reads six installed cannot survive. For each possible root begin with the pairs still tied, each needing two cuts. Take any outstanding pair and branch on the first remaining occurrence of a column cutting it. Exclude earlier columns cutting that pair from this branch, keep the chosen column for possible repetition and decrement covered positive demands. At two slots intersect the column masks for double demands and require the union of the two answers to cover every single demand. This exact recursion rejects all roots. At seven the returned bank actually works in five reads. Padding by duplicates gives the smaller-size obstructions. All calculations here use only pre-existing Boolean windows.

## Steering · two bits or a second counter

Preserve the [one-edit pair, write loss, stoppable account and price order](campaign56_swapsafe.md). Every register independently receives the same tick, using its own current state and a stationary transition. One attempted update of any one component may disappear per record. Joint validity can stop further tracking. No address, current debit, write acknowledgement or auxiliary clock is available. The reader pays to learn validity as before. Require exact acceptance after zero or one writes, rejection after two, including an inverse move immediately undoing the first. The main count saturates at two.

**A second ternary counter suffices**, locking four attempted writes. Accept iff both are below two. At least one counter is reliable. Any exact independent implementation needs at least two components to change on the first tick and two on the second fault-free tick. Otherwise an omission can hide that step, leaving the previous state. Thus four is the optimum lock with arbitrary register alphabets. If the second register has only two states it must change at both ticks. It toggles. Missing the bit on the first tick yields exactly the state produced by missing the main count on the second of two ticks.

With independent binary latches, **two extra toggles suffice and are minimal**. Charge all three addressed components on each tracked tick, locking six. With main count one the two latches are 11, 01 or 10 after one event, and 00 after two. Zero and two on the main count already decide. One cannot skip a paid change using a saturating latch. If only one auxiliary bit changes on the second tick then the others are constant or saturated and the same two-path collision applies, losing that toggling bit first or the main count second. Each auxiliary that changes on tick two must already have changed on tick one. This excludes a free clock or joint recoding of the latch vector.

Replay the seven LVI held-out streams with all five openings, both fee schedules and all 144 schedules apiece, classing by physical tape. Exact detection makes the ledger independent of the missed component. The archive retains copy, tracking, query, savings, edited successes, paid failures and expirations, plus worst individual and aggregate prefixes. The four-lock replay agrees with the acknowledged control throughout. Check 15 and the check 66 two-edit failure remain in force alongside the earlier 185,976 two-edit controls. At 66 the erroneous second winner 5 would displace 18, so reject even when only one increment registered.

| Excess over 836,352 visits, opening 48 | Unit, four | Unit, six | Changing, four | Changing, six |
|---|---:|---:|---:|---:|
| Stride 1 | −29,808 | −17,424 | 6,552 | 6,264 |
| Stride 5 | 6,912 | 6,912 | 6,624 | 6,624 |
| Stride 43 | 6,912 | 6,912 | 6,624 | 6,624 |
| Equal | 6,912 | 6,912 | 6,624 | 6,624 |
| Unequal 1 | 6,744 | 6,864 | 6,576 | 6,528 |
| Unequal 2 | 6,765 | 6,828 | 6,687 | 6,624 |
| Reactive | −29,808 | −17,568 | 6,552 | 6,264 |

Thus even a hardware surcharge can improve this fixed policy, by blocking unprofitable renewals. Return the rule to [expiring prices](campaign57_display.md). With credit $A$, outstanding exposure $L$ and current query $q$, permit exercise iff $A\ge L+q$. Upon expiry release only $L$ less actual tracking expense. Never refund the purchase. If each reserved unit were one ms and job nine used its measured 97 ms current fee, credits 101 and 102 would exercise under the four-lock policy and expire under six. This is a conditional hardware charge, separate from the measured wall times and optimal display policies.

## Witness · joint addresses and installed second commands

Use one common protected site before any losses, the [153 pairs and six-bit reserve and count contract](campaign56_clientmenus.md). A prefix chosen by client identifies the entire first prescription. A later suffix depends on this prefix and the loss. It may also use the saved reply but has no fresh private client distinction. Price the number of prefixes, total complete addresses (sum of suffix alphabet sizes over prefixes), and distinct second masks in the whole installation. No loss information is available at the first read. Second masks may depend on the saved reply.

| Failed domains up to | All undominated triples of these prices |
|---:|---|
| 1 | $(1,2,3),(3,3,1)$ |
| 2 | $(1,3,4),(3,3,1)$ |
| 3 | $(3,3,1)$ |

Take the smaller dot product for any nonnegative tariffs. At two failures even the less informed first policy can use the minimum total of three joint addresses. Paying for the command alphabet separately can reverse its advantage. If binary addresses are wanted, round the logarithm of each priced alphabet separately. A sequential code with independently rounded fields is a different charge.

Each prefix serves a subset of six active games. By the old maximal sets even with all disclosures, at horizon three no proper covering can have fewer than three prefixes. At the shorter horizons a cover of one or two prefixes must contain one serving all six games. Otherwise the pair of their omissions fails. For this prefix the endpoint divisions fail and both the loss and saved bit are necessary by the same census. Some saved branch has no permanently available legal command. All its commands read unprotected singletons. At least $h+1$ domains and loss labels are required, since any $h$ can disappear. If the whole hardware had just $h+1$ commands, lose all but one of those domains. The survivor is now forced for **both** saved branches. Repeating for each survivor would make the saved disclosure dispensable to the question selector. Hence at least $h+2$ commands. With three prefixes at least three addresses and one command are necessary, the latter since no first-only menu cover suffices at the optimum here.

For clarity on that last count we count the null second mask as a command when implemented. Site 6 and the old masks 128,132,831 with a constant second 64 attain $(3,3,1)$. Their active sets 31,47,55 cover every pair. First 887 with the saved threshold four, then 64 above or the first live singleton among the first $h+1$ of 1,4,16 below, attains the other point. Direct checking includes the empty outage in addition to the 5,15,25 nonempty outage lists. This gives a counterexample to pricing a client and a loss by their full alphabet product.

## Execution · holes in the paid calendar

**Eleven installed thresholds are necessary and sufficient for eight consultations at three advice bits.** More generally there is an exact reduction for every [LVI interval](campaign56_causalcode.md), with either repeated or distinct consultations. Say $e$ dates precede the window and $f$ form the unaskable final tail, including date 18. Write $q(e,f)$ for the old optimum at the specified width and consultation rule. If feasible the new minimum installation size attaining it is
\[
 13-e-\max\{g\ge f:q(e,g)=q(e,f)\}.
\]
Include the empty calendar with the thirteen isolated centres at seven bits. The [replay](fiftyseven/rightsets_service.py) checks the stored words, directional replies and corrupted advice and rebills the most contracted optimal calendar for all 237 feasible rows. The formula inherits the LVI negative instances and the two- and seven-letter timing controls unchanged.

To see this, every skipped date must have advice distance at least three from **all later dates**. Otherwise at a common received word it must decide by then, with no informative question available. This includes holes in the middle. Move every such internal omission to the beginning of the final tail, preserving order among omissions and among installed dates. The new tail is pairwise isolated and all early dates are still isolated. For each received word with $p>1$ candidates of which $c$ are clean the required $p-1+c$ replies are unchanged. The distinct version still requires zero clean candidates in that case. Conversely the contracted interval is itself a legal installation. At three bits the tail has at most two dates. Use the words
\[
  0,1,2,2,3,3,4,5,5,5,6,0,7 .
\]
They attain eight with cuts 6 through 16. Instead removing the **first** cut leaves eleven too, yet raises eight to 23. With that early omission a two-date tail becomes impossible.

The observed 601 switch preselects cut 11. Words 3 and 7 there and at 18 are confusable, so this placement really requires it. Reprice the separate pilot decision at 11 from the [fresh experiment](../artifacts/campaign56/causalwork.json), without advice. Three replies at one installed cut suffice by majority with one damaged transmission. In the worst case two disagree and cannot decide. For both pilots (82 and 79 against 104), margin 598 keeps date 18, and 601 selects 11. At 601 the ordinary continuation now saves 10,328 with supplied replies, the late one loses 198,216. Paying for three duplicate services with only one reuse changes these to 3,213 saved and 205,331 lost. At 598 the extra duplicate expense is 6,526 with no date change. The old 66,376 margin of 60 also stays below the switch. No amount of repeating the same truthful measurement reveals the missing future suffix.


## Matrix · both exceptional purchases work together

The first prediction fails. Keep the [serial torus and unrestricted temporary payments](campaign56_toruslocks.md). Outside the two crossing private pairs, **17 and 43 together attain 36** exchanging 12 and 15 at the head. This is the unique such pair reducing the price by two. Erasing either payment could increase any peak by at most one. Hence each alone must achieve the single-saving threshold, leaving only this pair in the LVI screen. Only a left pair even has two to save.

Use the adjacent indices
\[
 2,1,0,2,1,0,2,1,0,2,1.
\]
At the central crossing the right blocks 29 and 28 precede both lefts. The unpaid incidences there exactly equal the central choices 3 and 1 of 12 and 15. The other ten grids cost 32 to 36. Both exceptional edges stay paid, then can be released. Direct head exchange would still cost 38. The two-body integral gives the unrestricted 36 floor. Thus eliminating an apparently irrelevant exterior edge by inspecting direct crossings alone can remove both complementary witnesses.

### Restoring all intervening blocks

Exchange positions $i<j$ in the actual order. Preserve the intervening subsequence and both archived endpoint scripts. The following **exact refinement for shortest sequences of complete adjacent block crossings** gives constructive upper bounds allowing arbitrary instruction paths. Count a block crossing by the best central grid with script changes and no payments. There are $2(j-i)-1$ required inversions, so every shortest sequence has the two endpoints moving inward, meeting at some position $k$, then moving out to their reversed ends. No intermediate pair can cross. A state before meeting is determined by the two numbers of inward steps. At each step minimize the maximum of the earlier price and the next grid. Compute the analogous table backwards from the answer. Take the minimum over meetings of the maximum of the two prices and the central grid. Every grid realizes a lower bound for that complete block crossing by the LVI cut expression.

The archived words replay all 496 exchanges. At each grid, even 24 plus the larger of the two outer waiting loads is at least four below the route peak, so switching to the preferred scripts and back fits. Final-order script loads are at most 29. This gives the following exact histogram for this block protocol.

| Peak | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Positions | 1 | 2 | 21 | 32 | 39 | 110 | 44 | 172 | 33 | 4 | 38 |

The 31 adjacent cases recover all the older prices. Pair $(0,18)$ reaches 45, nine above its two-body floor. This by itself gives no unrestricted lower bound of 45. Indeed the preceding paid head route is a reason to test longer detours. One such detour already changes an unpaid answer. At positions 20 and 23 exchange $4,20,21,7$ to $7,20,21,4$. A shortest route costs **41**. Adjacent indices $20,21,22,20,21,20,21$ cost $39,40,40,38,40,40,39$. All middle blocks are restored. With only these four blocks moving and using complete grids, closing under crossings at 39 reaches twelve orders and omits the destination. Thus **40** is sharp in that larger protocol. For unrestricted instructions the 2,048 projected left orders at cap 38 still keep 4 before 7, leaving just 39 or 40. The unrestricted non-neighbor classification remains open.

### Two public stages

On batches 001 and 002 use all 30 clients, both frames and both address conventions of [the dated game](campaign56_earlysplit.md). Only the first leg varies, with groups 0,1,2 of sizes 17,7,6. At date $d$ disclose whether that group is a chosen singleton. At date $e\ge d$ disclose it completely. Each subgroup must issue $e-d$ further common instructions, with its own choice of their distribution among legs. Keep the same final split across subgroups. For $0\le d\le e\le8$ store the exact write price $C_{d,e}$ and attaining split for each singleton. Price buying both as
\[
 F_1+F_2+\min_{d\le e}\{C_{d,e}+\lambda_1(8-d)+\lambda_2(8-e)\}.
\]
A direct full disclosure uses just the diagonal and its own fee. The one-bit stage carries no compulsory purchase in that control.

The [algorithm](fiftyseven/rightsets_matrix.py) keeps minimum prefix costs by reached tuple, preserving physical column order on the fixed version. Restrict each tuple to the two announced groups and keep the cheapest continuation of each length on that leg, including individual completion. Combine legs by addition and minimization at fixed triple of lengths (prefix, first subgroup, second subgroup), then require equal subgroup lengths. This is exact since legs act independently until the common final choice. Every diagonal agrees with LVI and $C_{d,d}\le C_{d,e}\le C_{e,e}$.

With full disclosure at eight, giving the partial answer at five in frames 20 and 7 reduces 1,422 writes to 1,388, 1,408 or **1,374** for singletons 0,1,2. At six the three bills are 1,414, 1,422 and 1,386. In frame 4 the same early choice at four reduces 976 to **950**, 962 or 964. Both physical conventions agree here. Hence changing the intact frame can switch the optimal partial question from isolating the smallest class to isolating the largest. With the second purchase fixed and first fee 30 at zero advance cost, the first answer is worth buying on one frame and skipping on the other.

## Rank-nine · a useful cancellation on row 26

**Row 26 does tie 44 XORs with two slots.** This is among the three shared-score 34 lists at distance seven. The [LVI interval bounds](campaign56_sevenlabels.md) already exclude the other shared winners and the earlier five. Keep free input units, one use per product, dedicated output accumulators and permission for arbitrary binary XOR. Count 13 first-leg sums, 15 second-leg sums, three internal output sums and 21 pushes less eight free first writes. The [actual program](fiftyseven/rightsets_rank.py) emits products in the order
\[
 0,1,7,6,8,9,11,2,4,5,12,13,14,3,10.
\]
Retain 18 across 1 and 7, and retain 130 through 8. At products 2,4,5 reuse the first leg but build 176 again on the second. Keep 288 through 12 to generate 304 for 13, then 432 for 14 while the result of 13 remains live.

The crucial tail sends product 14 to mask **8**, even though its required mask 193 has this bit clear. Add 13 and 14 and keep that sum. Send 3 to mask 18, add it into the retained sum, and send the triple to 128. While keeping this triple, generate 193 on the second leg from the three units 1,64,128. Add product 10 and send all four to 73. The four masks are exactly
\[
  128\oplus73=201,\quad 8\oplus128\oplus73=193,\quad
 18\oplus128\oplus73=219,\quad73.
\]
The replay checks the eight output masks as formal sums of fifteen independent products. Cancellation is essential to this schedule.

Here is a stronger ordered block relaxation. At each new product retain the mask $r$ of future output uses of the live previous value. The new product wants mask $a$. The only nonzero form that can be carried across the following birth is one of the two inputs or their sum. For coefficients $(s,t)$ and future demand $d$, the immediate residual masks are $x=r\oplus sd,\ y=a\oplus td$. Charge $|x|+|y|$ if no sum is computed, forbidding $(1,1)$, or at least $1+|x\cup y|$ if any sum is computed. Minimize over forms and residuals, finishing with $d=0$. Earlier immediate pushes can be included at the first next birth as a relaxation. The proof uses the single surviving output dimension at that cut. Output values already pushed cannot be used later as sources.

For $13,14,3$ the bound is nine, one more than for $13,3,14$. For $13,14,10,3$ it is eleven. Yet adding 10 **after** 3 needs just ten for the whole final block and the program achieves it. This corrects the prediction about eliminating 26. A local loss at the three-product truncation disappears in context. The new ordered recurrence can be applied to every shared block, with separate input prices. This witness and the LVI lower bound suffice without re-enumerating all orders of all 322 lists.

### Five retained columns

Retaining five $yz^\top$ columns and allowing ten replacements, a dependent result has a basis of size at most fourteen extending the five. Write $\rho$ for the rank of the omitted eight first factors. The [same slice bound](campaign54_release.md) gives $5+\rho+4\le14$. Select a minimal independent extension representing the slices, deleting zero coefficient columns as necessary. For each distinct retained subspace use all coset rank constraints, then intersect candidate columns of minimum-rank readings exactly as in [LVI](campaign56_sevenlabels.md#excluding-dependent-columns).

| $\rho$ | Additional columns | Retained subspaces | With any label multiset | Multisets | Simultaneous survivors |
|---:|---:|---:|---:|---:|---:|
| 4 | 8 | 4 | 0 | 0 | 0 |
| 4 | 9 | 4 | 4 | 21 | 0 |
| 5 | 9 | 408 | 18 | 42 | 0 |

Thus **dependence is impossible with five retained** on this catalogue. The calculation uses an independent bitset implementation of the label stage and the earlier exact simultaneous test. The next case is the full independent ten-column extension. The negative screen here does not classify those solutions.


## Marks · the first answer can choose the only writable ordinal

**Yes, a single conditional installation can strictly beat every fixed ordinal on a fixed legal five-question tree.** A second tree separates payment for installation from payment per write, even if the competitor can select two fixed eligible ordinals. Keep [game 14](campaign53_renewals.md#physical-rules-and-edits), 162 candidates, height 18, quota three, the original one-reset certificates and two initial disjoint reads. Count the quota against five available questions. A consecutive reset on read four or five may redeem one stored logical receipt by [LV's rule](campaign55_receipts.md). A redeemed logical count can itself be stored after the answer. A stored receipt may be consulted twice with a separate toll each time. The comparison fixes every logical question and retention. All edit tariffs are zero in these examples.

Take row 1 (zero based) of the [LV full plans](../artifacts/campaign55/receipts.json). Number children in increasing count order starting at zero. Retain all instructions except for two subtrees. Stage disclosure is still compulsory when the game first permits it. Use these replacements, terminating immediately whenever allowed.

| Child route | Mask | Retain | Next if unresolved |
|---|---:|---:|---|
| 1,0,1 | 556 | 1 | At child 1 ask 596, retaining 1 |
| 2,0 | 296 | 0 | At child 1 ask 363, retaining 2 |

Both branches are part of the same installed program. On first answer 1 store the first receipt, mask 516. It can supply **both** later requests, by reading differences 40 then 80. On first answer 2, in the second subtree store the third receipt, 296, to ask the difference 67. The new fifth question is actually needed on seven candidates. The [full replay](fiftyseven/rightsets_marks.py) recomputes every candidate group and terminal condition, including both games after disclosure. It uses one mark and four edits. Thus this witness covers every upper allowance 1 through 6. With no fees, fresh contact costs on the two critical paths are 21 and 20. The adaptive single write takes both to 17. The four fixed choices give 20,21,21,21 even with a free register, using it as often as useful. In particular a timing policy fixed before the first answer loses the ability to meet the cap. This answers the existence question left by [the four-read result](campaign56_registerfee.md).

Replace **only** 596 by 636. On the same seven candidates use the stored answer to 556 instead of 516 on read five. The physical difference is again 80. On this tree every pair of predetermined eligible ordinals has worst height at least 19. Indeed even relaxing the register to offer both at once, the pair costs in lexicographic order are 20,19,20,23,20,19. Along the first critical route full contact costs 23, and the maximum savings are two on read four and four on read five. The first requires 516. The second requires 556 for the full saving. The other route requires 296. This proves necessity and sufficiency of conditional replacement.

With nonnegative disclosure $h$, per-redemption toll $t$ and fee $u$, the exact feasibility test under the cap on the first tree is
\[
 17+h+2t+u\le18.
\]
On the second tree this remains the test for a single installation fee with free replacement. Charging each write substitutes $2u$ for $u$. In particular $u=3/4$ at $h=t=0$ separates the two. The inequalities include earlier written but unused receipts, since those shorter paths have fresh cost at most 16. In both trees the critical paths must make the stated redemptions to stay under 18. The theorem concerns the two installed logical programs. Optimizing over unrestricted five-question trees, and resolving the zero-mark case, remain separate objectives.


## EML · two last-date identifications save 54

**The common unseeded peak-19 program can reach 14,051.** Keep [LVI's 63 prefix codes](campaign56_relay.md), all 3,740 reporting histories and the [LV reduction of physical names](campaign55_fourthlight.md). For new names at date four allow reuse of the code of an older name absent from date four. Two jointly legal savings survive full propagation.
\[
 \operatorname{code}(bjk)=\operatorname{code}(bj)=65,\qquad
 \operatorname{code}(dgk)=\operatorname{code}(dg)=82.
\]
Thus $k$ need not cost anything at those two older names. Reoptimize all 63 last assignments after these choices. The direct reachability test is essential.

| Stage | Price | What the number measures |
|---|---:|---|
| Forbid all overlap with the prefix | 14,105 | LVI price |
| Allow the nine absent old codes | 13,947 | Relaxed assignment, even ignoring newly coincident update addresses |
| Close one proposed equality at a time | 13,983 | Necessary physical implications only, the joint optimum at this price fails |
| Require the LV completion rule throughout | **14,051** | Achieved and exact with this prefix, naming and completion rule |

For verification form the last cost matrix as in [LV](fiftyfive/fourthlight.py), adding the old nonfinal slots for the empty name and $ak,bj,bk,dg,dk,ek,hk,k$. Every incoming history constrains the valid costs, including the eight-unit question on each pair of masks. Charges before these last changes cost 11,949. The earlier 54 forced assignments remain unchanged. After the first minimization, coalesce all physical masks with prescribed equal labels and iteratively merge the successors reached by each common letter. This uses all 17,679 edges. In particular comparisons at dates five and six survive even when unpriced. For each additional identification of a new and an old label, a forced equality of distinct old or distinct new labels is impossible. A forced old value at another new label must itself be an allowed edge of the assignment. This eliminates 94 of the 379 individually proposed identifications. It still leaves a 2,034 last charge whose joint closure fails.

For the last row, every physical mask uses its LV reduced name if available, otherwise that name with $k$ removed if available, otherwise one separate sink. Form the actual transitions on these names first. Merging names now requires merging all their common successors, recursively. In this protocol a legal nontrivial equality must pair a new name with an old one absent on date four. Otherwise the prefix or terminal distinction, or the prescribed separate sink, has been lost. **Only the two displayed pairs** remain. The minimum-cost matching on these available slots realizes both and meets every implication. It gives a lower bound in this protocol and the complete replay gives equality.

| Date | Histories | Changes | Questions |
|---:|---:|---:|---:|
| 1 | 14 | 12 | 12 |
| 2 | 90 | 162 | 64 |
| 3 | 542 | 1,537 | 310 |
| 4 | 3,094 | 12,340 | 1,380 |

The [solver](fiftyseven/rightsets_eml.py) checks every mask, answer and legal suffix on 4,129 masks. The common updater has 927 occupied addresses, ten fewer than LVI, and sink 91. Its width remains seven. The two middle prices are lower bounds for the stated fixed assignments before the final choice of completion. They do not lower-bound other prefixes or names.

### A false improvement with the seed

Keep the first two dates from [the minimum-width study](campaign56_narrow.md), in particular the self-return after $df$ on each arm. Allow one third-date name to take a vacant value or two to exchange their values. Then give the last assignment its full available cube. This keeps the early placement, including the self-return, and changes later identifications. A date-three history must cost at most three. Otherwise the distinct legal children cannot both stay within four. Enforce every earlier update address and every current collision. At date four group all histories of each mask and impose the remaining peak individually. Distinct terminal masks must occupy different values. Use the best matching.

| Third-date changes | Legal before the last matching | Empty last domain | Matching impossible despite nonempty domains | Feasible matching totals |
|---|---:|---:|---:|---|
| Persistent width 8, one branch | 41 | 26 | 12 | 6,140, 6,175, 6,178 |
| Common width 9 | 85 | 80 | 5 | None |

The control placements themselves give 6,144 on one persistent branch and 12,322 with one common mask code. The relabelled other persistent arm has the same lower bound by isometry. The apparent improvement comes from changing physical $bcfj$ to 14. Its prefix price including all but the last step of date four is 4,726. Repeat the physical equality closure above on the first branch even allowing a private register universe for that branch. Of 172 old-label assignments at the last date, 107 fail. Their deletion raises the last matching to 1,418, removing the whole gain. Unchanged LVI tables provide feasible upper bounds. Thus **neither minimum-width total can improve by a single third-date relocation or transposition from these placements**, even with all final matches free. The earlier replay of a complete table with the tempting 6,140 matching failed at late deterministic identification. Enlarging the arithmetic test to include the continuation graph explains the failure.

The two unrestricted intervals $[12128,12288]$ and $[12101,12322]$ remain open. The obstacle is that correlated changes to several third-date names or to the earlier self-return alter which final identifications propagation forbids. A certificate conditional on this earlier choice cannot simply be summed across different choices.


## What crossed between the lines

The common question is **when the consequences of identifying two things have all been charged**. In the [Geometry of Context](context/README.md), the subject may be a count, an installed circuit, an order, a labelled history or a continuation graph. Which distinction is free depends on the later action and its deadline.

* Date-three equality in EML and two writable destinations in fold both force equality after **each common letter**. The implication gives a cheap prospective rejection test in both settings. But EML can reuse an unobserved earlier name to save traffic. Fold disallows a third service in most triples because the immutable return loops still reveal the name. An empty observation slot alone is inconclusive.
* The same clock can create two opposite effects. Skipping thresholds in execution reduces exactly to moving holes to the end because every candidate list has the same cost under allowed reorderings. Moving receipt installation likewise would miss the strict first-answer advantage in marks. This gives a test for transferring the clock argument. First preserve the feasible action set and earliest mandatory distinction on every suffix.
* In the Boolean game, the physical pair-separation condition is enough with unrestricted reads. A four-read deadline adds balanced splits **inside** each surviving block. The joint client game goes in the other direction. Even a complete list of pair separations need not supply one common second command. Keeping the surviving acceptable commands explains why three joint addresses can trade against hardware.
* On the torus the two individually useful external purchases can work together only via a detour. In rank-nine, sending a contribution outside its final mask makes a shorter program possible because a later sum cancels it. Requiring projected correctness at an intermediate date would forbid both. Keeping a bounded unresolved contribution is a concrete common bridge to test against composition. The contributions have different algebra and prices in these two settings.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `marks` | On a five-count program one conditional write achieves height 17 against 20 for fixed ordinals. With a replacement, 17 beats every fixed ordinal pair at 19 or above. The installation fee ceiling at zero other fees falls from 1 to 1/2 if charged per write. | [Two inherited prefixes and all live cells](campaign57_rightsets.md#marks--the-first-answer-can-choose-the-only-writable-ordinal) |
| `matrix` | Exterior payments 17 and 43 together attain 36. A non-neighbor exchange costs 41 by shortest routes and 40 within four freely permuted blocks. Two paid disclosures can reverse the best partial question with frame. | [All 496 exchanges, the detour and both addressings](campaign57_rightsets.md#matrix--both-exceptional-purchases-work-together) |
| `rank-nine` | Row 26 ties 44 by cancellation. All 63 candidate dependent label multisets with five retained columns fail simultaneous reconstruction. | [Physical order, live output masks and independent labels](campaign57_rightsets.md#rank-nine--a-useful-cancellation-on-row-26) |
| `steering` | One ternary auxiliary matches acknowledgement at lock four. Two independent toggles need six. The larger lock sometimes improves the changing-price policy. | [Minimality and seven streams with full prefix bills](campaign57_rightsets.md#steering--two-bits-or-a-second-counter) |
| `witness` | Minimum joint addresses are 2,3,3 up to one, two, three domain losses. At two, three early labels with one second mask compete against one early label and four second masks. | [Entire price frontier and original reply checks](campaign57_rightsets.md#witness--joint-addresses-and-installed-second-commands) |
| `execution` | Eleven cuts attain eight consultations. Starting a cut later with eleven available costs 23. Compressing holes to a tail determines installation on all 237 feasible rows. | [Damaged transcripts, controls and 601 repricing](campaign57_rightsets.md#execution--holes-in-the-paid-calendar) |
| `primes` | With one named withdrawal after the first truthful answer, five reads need seven tests and four need eight. The installation premium is two at all nonnegative tariff ratios. | [All withdrawal trees on the existing Boolean windows](campaign57_rightsets.md#boolean-windows--a-two-installation-premium-at-either-speed) |
| `eml` | At peak 19, sharing two old values lowers traffic to 14,051 with 927 update addresses. No single third-date relocation or swap from the two minimum-width controls improves their bills after propagation. | [Full continuation graph and conditional last matchings](campaign57_rightsets.md#eml--two-last-date-identifications-save-54) |
| `fold` | Two writable destinations can serve exactly three dropout pairs. All 728 extremal banks are same-partial triples and work under repeats. | [Ordered deficits, immutable loops and realized tables](campaign57_rightsets.md#fold--all-extremal-banks) |

## Next scoped investigations

| Next ID | Question | Return test |
|---|---|---|
| `marks` | Can the two-address conflict survive unrestricted five-question optimization with zero or one mark? | Force both fifth masks in turn, including replacement charged before a possibly unused final answer. |
| `matrix` | Can 39 suffice at positions 20 and 23 with unrestricted instruction paths? | Retain projected left reachability and track the right labels that can cross the two distinguishing events. Test two-stage disclosures on 000 after fixing actual client correlations. |
| `rank-nine` | Which independent ten-column extensions can occur with five retained? Does forbidding cancellation force 45 on 26? | Fit simultaneous quotient readings before lifting. Carry the ordered live-mask price through every competitive block of 26 and 51. |
| `steering` | Can a joint binary transition rule reduce the six-attempt lock under a missed component? | Keep exact acceptance, no clock or address, charge each attempted component. Test lower reserves where an immediate quote expires despite intact hardware. |
| `witness` | What changes if the client and loss may also select a joint late suffix after the first answer? | Preserve the first prescription and actual output witnesses. Charge distinct first addresses, dialogues and physical commands. |
| `execution` | With eleven fixed cuts and eight consultations, minimize actual duplicate-service work. | Price the two confusable 11 and 18 assignments against the measured reversal, and permit permanent corruption of one cut in a separate control. |
| `primes` | On the same Boolean observations, can one unnamed loss preserve four interrogations? | Distinguish silence from a wrong reply. Test the original eight-stock tree and a ban on duplicate supports. |
| `eml` | Can multi-name third-date changes improve either narrow total? Can relaxing the unseeded late rule improve 14,051? | Generate coupled final-code implications on the full graph from self-returns. Compare the nine missing names against alternative sink assignments. |
| `fold` | Does three-slot capacity first admit mixed partial banks? | Start with the two ordered deficits and force every surviving installation to serve the same 25 contexts, including both repeated first letters. |

## Boundaries for closeout

The nine studies use the prior finite contracts except for the explicit interventions above. The general search, complete five-question optimization, unrestricted non-neighbor barriers, independent ten-column classification and both unrestricted narrow traffic prices are unresolved. The execution calendar inherits the earlier finite coding optima. The Boolean-window study is entirely on supplied observations. The new physical prices are replays and hypothetical installation tariffs, with no new wall-clock measurements. Earlier thermal holds interrupted development checks. Only complete panels and final certificates count as results.
