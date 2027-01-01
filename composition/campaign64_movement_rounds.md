# The timing of purchases after fourteen knot measurements

[Forecast](campaign64_movement_predictions.md) · [Physical knots](campaign60_movement_phase.md) · [Recomputed feedback](sixtyfour/movement_rounds.py) · [Exceptional prefixes](../artifacts/campaign64/movement_rounds.json) · [Tests](../test_composition64_movement.py)

## Why a cheap second probe can be a trap

At the sharp ordinary horizon of 21, allow no feedback until fourteen physical replies. A purchase commits to an entire ordered list of probes based on the responses already received, with neither stopping nor redirection during that block. An arbitrary history-dependent message selecting a block is charged as one purchase, independently of its bit length.

Use the four original knots and fourteen directions, with the exponent at each direction multiplied by a hidden unit modulo 13. Keep at most five changes of gain and four lies **on each explanation**. Change any working zero to one and normalize by the first working reply. On a nonzero exponent the substitution never increases the lie bill. Following [LXIII](campaign63_movement_knot.md), wait through the list
$$
 W=(0,1,4,2,11,7,13,6,9,3,8,0,1,4).
$$

Buy **two** probes together. Issue $2,11$ by default, $10,11$ on the same 25,488 specified reports through fourteen. Call the resulting openings $A,B$. In particular the sixteenth setting needs no additional purchase. On $B$ use the first safe five-letter list in the previous menu. On $A$ try $0,1,4,2,11$ first, then the same menu. This completes the policy in two purchases except for **2,910** normalized sixteen-reports.

We recompute the prefix enumeration of [LXIII](campaign63_movement_knot.md#listing-the-failures-of-a-default-tail) on $A$. Two stationary equal-ratio intervals are compulsory for a failure against the default five, and three are impossible. The exact locations and paying sides of all switches and lies are therefore enumerable, with thirteen joint truths. This leaves 4,587,522 different normalized reports after removing the gate exceptions. Check all 3,024 five-letter tails in their fixed order until finding a safe one. The new archive lists each surviving prefix little-endian in hexadecimal, four bits per report. On $B$ use the archived complete success on all $25488·12^2$ possible continuations.

For the additional test, compute separately at every gain and pair of caps whether a report can be the present history of each knot. A step may keep or change gain, spending the appropriate switch credit. It may pay for a lie or match truth. For each pair intersect the report sets *before* using their remaining budgets. With $e$ lies and $s$ switches left between them, the rival can survive a proposed word exactly when one can delete at most $e$ of its ratios and the rest have at most $s$ changes after the current ratio. Each change can be realized on a side with credit, and a deletion paid by the side lying. See the [subsequence argument](campaign63_movement_knot.md#checking-a-proposed-tail-against-all-histories).

A premature reduction gives a particularly revealing **false positive**. The shorter-list code assumes that when $d$ questions remain, $s+e≤d-1$. Testing a single question before a fixed four without enforcing this condition suggests that 0 works on 1,164 of the remaining histories and 9 on the other 1,746. This pilot is retained as a failed control in [the first calculation](../artifacts/campaign64/movement_rounds.json). In fact 9 is unsafe on **every** one of the 2,910. A rival with four units of reserve can answer it at zero cost. Any four further questions, even adaptive, then admit common replies.

The [independent reserve check](sixtyfour/movement_gate.py) examines all six pairs and every split $e+s=4$ on the original reports before buying that question. Only then carry its twelve responses into the [four-probe test](../artifacts/campaign64/movement_gate.json). The four-letter menu permits no repeated ratio within distance two on any pair, as before. If the top reserve cannot answer for free, each child indeed has reserve at most three.

| First admissible success in the test order | Incoming sixteen-reports | Safe before branching | Safe with a fixed four after every reply |
|---|---:|---:|---:|
| 0 | 2,910 | 2,506 | 1,012 |
| 3 | 1,898 | 1,858 | 112 |
| 7, after also trying 5 | 1,786 | 1,786 | 40 |

No further singleton in the fourteen-letter alphabet clears any of the **1,746** holdouts with this menu. Project these back to their 1,254 distinct fourteen-prefixes. The old branch $10,11$ exceeds the reserve cap on all of them. Try nine alternate two-probe openings selected by reserve coverage, using only openings where each pair sees two different ratios. In [each replay](sixtyfour/movement_reopen.py) retain all 144 children, a five-letter finish or a guarded singleton before a four-letter finish. No tested opening rescues an entire fourteen-prefix by this method. The [archive](../artifacts/campaign64/movement_reopen.json) includes the exact remaining histories. Exhaustion of these menus does not prove a general impossibility.

## Four purchases suffice

[Guarded two-probe purchases](sixtyfour/movement_pairs.py) · [Chosen histories and full child counts](../artifacts/campaign64/movement_pairs.json)

**At five switches per history, the optimum after waiting fourteen is exactly four blocks at the sharp 21-probe horizon.** Keep the original one-bit choice of the first block. The price if every new block costs $b≥0$ is therefore $21+4b$ among uncalibrated strategies required to finish at that horizon with this wait. The third and fourth purchases may use the complete preceding transcript, including the last delivered reply.

The key is to test an entire two-probe purchase against the *current* reserve, before asking whether the next menu works. At $d$ remaining dates with reserve at most $k=d-1$, a pair of reports can leave too much after the two questions precisely if a rival with $k$ can spend at most one unit or a rival with $k-1$ can spend none. For each pair of histories write $v$ for its current ratio and $x,y$ for the two proposed ratios.

* At $k$ exclude $v=x$ since the first answer is free. Also exclude $v=y$ if a lie is available, and $x=y$ if a switch is available.
* At $k-1$ exclude $v=x=y$. Smaller reserves impose no restriction at this stage.

These are exhaustive. One payment means matching one report and lying on the other, or changing the ratio once and matching both. All tests are unions over the exact individual reserve splits. With those guards in place we can safely use the shorter menu after the pair, preserving the invariant $s+e≤d-1$.

Proceed as follows on the 1,746 holdouts at sixteen. Every one passes the reserve guard for $13,8$. Among them **1,250** allow a fixed last three after every one of the 144 answer pairs to these two settings. Issue that two-probe block on those histories and at the third purchase choose the first safe word of length three. All $14^3$ fixed endings are allowed. The verifier tries seventeen further pairs without settling any of the 496 remaining histories in this test. No completeness claim about that exploratory choice of pairs is needed.

On each of the **496** issue just the least admissible single probe, meaning the first in increasing index order that passes the reserve test. This is 0 for 384 histories and 3 for 112. On each of the twelve replies take the first safe four when available. There are exactly 384 and 112 children respectively still requiring feedback. On those from 0, buy $13,8$ together. On those from 3, buy $8,5$ together. Both choices pass the two-step guard. Check each of the 144 possible paired replies, and choose a safe last two from the full alphabet. All pass. This attains four blocks, with sizes $2,1,2,2$ on the longest feedback branches. The 1,304,352 paired descendants in the first search include the failed alternatives. The last two tests of pairs cover another $496·144$.

## Why three purchases cannot suffice

[Eight physical witnesses](sixtyfour/movement_force.py) · [Initial gains and ratio paths](../artifacts/campaign64/movement_force.json) · [Prior shorter obstruction](campaign61_movement_nineteen.md#why-no-two-blocks-suffice)

The improvement is to move one gain change from one explanation to the other **before the common wait ends**. The resulting adversary can keep five different ratios fully funded for two more blocks.

Write $s≥5$ for the individual switch cap with four lies and depth $2s+11$. Any winning fourteen-prefix is among the same eight candidates. Otherwise truncate at nineteen using the earlier two-interval obstruction, then use the extra $2(s-4)$ available changes one per date. On each of those eight candidates choose the indicated pair $a,b$ and form the ratios $C_i=Q_a(p_i)/Q_b(p_i)$ at the actual directions.

| Initial direction | Knot indices $a,b$ | Equal ratios |
|---|---|---|
| 0 | 0,1 | 7 and 10 |
| 2 | 2,3 | 7 and 10 |
| 4 | 0,1 | 5 and 8 |
| 11 | 2,3 | 5 and 8 |

In every case $C_1\ne C_2$, the five ratios from 10 through 14 are distinct and there are only seven possible ratios in all. Until the tenth date give truthful answers on $a$. For $s=5$ start with gain $C_3/C_2$ for the first two answers and one thereafter. For $s≥6$ use gain one throughout. Write $w=1$ or 0 respectively for the number of changes on this side. From the eleventh date on, always answer truthfully on $b$ with gain $h=C_{10}$ until a bad commitment is made.

These ten replies admit $b$ ending at $h$ with **$6-w$ changes and two lies or $5-w$ changes and three lies**, as upper budgets. Indeed divide all replies by $Q_b(p_i)$. Skip the two intervening dates of the indicated equal pair. Among eight remaining gain values there is one adjacent equality and, if $w=1$, the extra equality on dates two and three by construction. The alternative realization also skips date one, saving a change since the first two ratios differ. Use the same gain through each skipped stretch or start at the first retained gain.

At time $14+t$ for $0≤t≤s-w$, suppose the last five ratios are distinct. **Each** can be the current ratio on the same transcript with full reserve $2s-4-t$, including two lies, or with at least one switch and one lie. Keep either realization of $b$. For $t>0$ choose $t$ matches on $a$ among the $4+t$ dates after ten, ending at the desired date. This is possible even for the earliest of the final five. Change the gain at each chosen date to $h/C_i$, paying four lies elsewhere. At most $w+t≤s$ switches are used on $a$. For $t=0$ either keep gain one throughout or change once at the desired match, paying lies elsewhere. Total expenditure through $14+t$ is at most $(6-w+2)+w+(4+t)=12+t$. The combined budget is $2s+8$. This proves the claimed reserve, which is **one less** than the number of still unasked questions.

If a new block uses any of these five ratios in its first three places, select that terminal ratio, pay lies on its predecessors in the block and match for free. There are then enough units to maintain ambiguity to the end. If none appears among three, two must coincide. With one switch and one lie those three can be answered in common, again making any recovery impossible. The same argument excludes a repeat inside a two-letter block. Thus each block begun in this range has at most two letters, distinct on this pair and drawn from the other two ratios. Continuing to answer truthfully on $b$ preserves the five-distinct hypothesis. Choosing a rival realization later is legitimate since all the transcripts coincide. The checker verifies the gain arithmetic on every path of successive outside choices out to $t=4$ and $t=6$, 31 and 127 nodes per opening.

At $s=5$ the third block must begin by $t=4$ and still has at least three dates to cover. It cannot do so, proving the necessity of the fourth purchase. For $s≥6$ the same argument forces at least $\lfloor s/2\rfloor+2$ purchases, since the block after $\lfloor s/2\rfloor$ short blocks begins in the specified range with at least three dates remaining. This last result is conditional on achieving $2s+11$ after this wait. No upper bound attaining that depth for every $s$ follows.

## Erasure, lies and the price of issuing the gate

The first choice is deliberately one bit. In the [physical late test](campaign63_movement_knot.md#the-exposed-fourteenth-answer-matters), at the *same* thirteen reports a fourteenth answer of 10 forces the alternative and 6 forces the default. Guessing the action from the shorter transcript before that answer is available cannot implement this gate. There are fifteen such conflicts for these two lists. A corruption of the actual fourteenth reading **within** the allowed four lies is already covered by the history calculation. A separate, declared erasure can be repaired by repeating its setting before committing. Removing the erased date never increases the number of changes on a history. This costs exactly 22 physical calls with one erasure, even if the adversary always erases just the fourteenth. Any 21-call strategy against that erasure would yield an ordinary 20-call strategy by simulating that fixed erased slot with unchanged gain across it. Count the first wait in delivered answers.

If instead a separately transmitted **instruction** can be corrupted once and erased once, a fixed length binary transmission of the gate needs exactly four symbols. Its two possible messages must differ in at least four positions, since after an erasure a distance at most two admits a common received word with one alteration on each rival. Repetition attains the bound. The witness above supplies both opposing actions. This separate tariff assumes the actuator receives only this instruction. Repeating an instruction cannot repair a hidden error in the original measurement.

There is zero reference surcharge at 21 calls for any unseen nonnegative fee. Keep the [fixed-list comparison](campaign63_movement_knot.md) $21+\min(1,\tau)$ when the reference decision can follow twenty ordinary replies. If one must select that purchase before learning an unbounded price, the 22 ordinary calls still give its fixed-list guarantee. We have no exclusion here of earlier calibrated adaptive finishes. Fixing the first direction to 2 with one paid replacement remains sufficient on this opening, with necessity for that wait inherited from the earlier obstruction.

## A complete palette on the 572-position circle

[New full recursion](sixtyfour/movement_gaps.py) · [Certificates](../artifacts/campaign64/movement_gaps.json) · [All-distance rule](sixtyone/movement_fours.cpp) · [Physical verification](fiftynine/_jacobitails.py)

Finish palette zero of type $4,4,17$. The two short paths fix a root including their internal distances and reserve of adjacent sums. Retain the same generation and reflection convention. Skip precisely the 6,316 **completed** roots of [LXIII](campaign63_movement_knot.md#the-unpaid-distances-at-a-short-seam), starting again on its unfinished root. Use the complete forest search that branches over the needed endpoint or missing adjacent sum with smallest feasible domain. At each join the two components cannot already be joined. Charge all newly formed cross distances before advancing. Every continuation requires the adjacent-sum price as well as avoiding each previous distance. The constraints on length three alone did not suffice.

The remaining **18,713** roots finish in 9,482,948 calls, at most 2,483 on a single root. None reaches a distance-valid core. This clears the 25,029-root palette, leaving 174,439 open in other palettes. The 24 million call limit did not bind. Endpoint contacts at 285 and internal antipodes at 286 are checked together on each core by the original verifier. No new layout reached that stage. The separate physical replay retains both passing and failing placements, every split test at 540 and 572, and the full 572-position pair check on an accepted control. This closes a palette, without a new full layout or a global exclusion.

The transfer back to the [spiral](campaign64_waves.md#the-angular-obstruction-recurs-on-a-spiral) preserves the timing of the payment. Moving a disclosure earlier can lose a decisive physical answer, but moving it later can also leave an essential state unreachable. The knot gain ledger and the layout distances both require a single admissible completion. Disjoint bilateral tests do not provide one.
