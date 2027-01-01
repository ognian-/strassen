# Paying for the instructions on the marked knots

[Forecast](campaign65_movement_predictions.md) · [Earlier four-block result](campaign64_movement_rounds.md) · [Physical knots](campaign60_movement_phase.md) · [Tests](../test_composition65_movement.py)

## Six individual gain changes

[Prefix proof and calculation](sixtyfive/movement_six.py) · [Full surviving words](../artifacts/campaign65/movement_six.json) · [Purchased continuations](sixtyfive/movement_double.py) · [Choices](../artifacts/campaign65/movement_double.json)

Retain four actual knots of 202 crossings, fourteen directions with nonzero exponents in $\mathbb F_{13}$ and at most **six gain changes and four lies on each explanation**. Change zero replies to one and normalize by the first nonzero working reply. The ordinary depth is at least 23 by the [ten-query ambiguity](campaign61_movement_nineteen.md#model-and-lower-bound-on-readings) followed by twelve gain changes. At sharp depth after waiting fourteen at least five purchases are required by the [five-ratio argument](campaign64_movement_rounds.md#why-three-purchases-cannot-suffice). Unlike a bit cost, a purchase permits any one instruction selected from earlier replies but commits the full indicated list.

Start with the familiar
$$ W=(0,1,4,2,11,7,13,6,9,3,8,0,1,4). $$
Buy $2,11$ except on the **same 25,488 normalized fourteen-reports** where we buy $10,11$. Call these sixteen-letter openings $A,B$. This part of the prediction that a change in the opening would be necessary was too pessimistic.

The reserve is the combined unspent changes and lies on a particular pair of explanations with the same report. After $W$ the bound is eight. With fewer than twelve units paid on the first fourteen, the joint truths would need two successive equal-ratio intervals with disjoint interiors and at most eight deleted positions between their respective endpoints. The [old interval check](sixtytwo/movement_fifth.py) excludes this on $W$. Likewise on $A$ any breach of reserve six must have such intervals at payment thirteen or less. The old check finds that every pair ends on date fifteen, with at least seven interior deletions. Through fifteen the normalized obstruction therefore needs exactly seven or eight lies and at most five changes combined. One can take a minimum witness with no waste, since fewer than 12 units at fifteen would need three equalities, impossible by the same endpoint test. There is no new sixth change on one side at that stage. Thus the original exceptional set still contains every bad fourteen-prefix. The second probe creates no other interval pair. On $B$ we directly test all the exception histories with the new individual budgets. At reserve eight forbid a free match at 10 and a match at 11 if a lie remains. Ratios differ on these two directions for every pair, so either test suffices to detect a two-step expenditure below two, and a smaller reserve cannot match twice for free. The gate passes.

On $A$ first try the last seven settings $(0,1,4,2,11,0,1)$. Any surviving pair through all 23 needs at least fifteen jointly truthful positions with at most twelve ratio changes. This requires at least two stationary equalities. A third would need three successive intervals with disjoint interiors costing at most eight positions. The check excludes it **for this full word**. Thus eight deletions, fifteen joint truths and twelve changes are compulsory. With a tight total, each change is paid on exactly one side and every intervening lie is paid on just one side.

To generate every failing sixteen-report, choose those two stationary intervals on each pair of rivals, the remaining omissions and the dates of the twelve changes between consecutive retained truths. The initials are determined up to a common unit. Keep the date and new ratio of every change before the sixteen-prefix ends. Dates beyond the prefix can be identified. With $i$ changes and $l$ lies visible through sixteen, choose the first payer on between $\max(0,i-6)$ and $\min(i,6)$ changes and between $\max(0,l-4)$ and $\min(l,4)$ lies. Pay the rest on the opposite side. All such splits can be completed since the future switches and omissions can choose their payers independently. There are 35,526,652 raw reports after this compression, 6,517,816 normalized distinct reports and 6,450,646 on the actual $A$ branch. On $B$ use all $25,488·144=3,670,272$ reports.

For each report solve the independent single-knot history problem by gain, remaining changes and remaining lies. Intersect the two history sets *before* projecting to the present ratio and total reserves. The [subsequence argument](campaign63_movement_knot.md#checking-a-proposed-tail-against-all-histories) then gives the exact test. Pay for every deleted position, and for all changes on the retained subsequence including its first ratio compared with the current one. E.g. six remaining lies between the two histories can split only $2+4,3+3,4+2$, never $1+5$.

At depth seven or six finish each of the 3,024 five-letter menus by avoiding equal ratios within distance two on every pair. Among continuations minimize the sum of $2^{6-|i-j|}$ over pairs and repeated positions $i<j$, taking the lexical first minimizer. Try the historical default first. The resulting 3,025 seven-letter choices leave **11,664** reports on $A$ and **32** on $B$. Each archived report uses one hexadecimal digit per normalized observation, earliest in the low digit. These are failures of the chosen fixed menu only.

## Price of a calibrated observation at six changes

Keep the [reference-only law](campaign62_movement_knot.md), where correction of a single exponent reports no additional gain and does not reset the cap. Among fixed lists the minimum exposures are **24, 23, 22, 9** for respectively zero, one to four, five to eight, and nine calibrated dates. The no-calibration lower bound follows by defeating a length-21 prefix at five changes each and paying one extra change apiece. For the upper construction repeat the five ordinary settings $0,1,2,4,11$, with their ratios distinct on every pair. Use direction 4 on each calibrated question.

A collision has at most eight lies between both accounts, with every calibrated date using at least one. At 24, 23 and 22 there are at least 16, 15 and 14 ordinary joint truths respectively. Each adjacent equality requires four skipped ordinary probes, so at most 2, 1, 0 respectively survive. All need at least thirteen gain changes. For the converse at 21 spend one lie per calibrated position and the balance on ordinary dates. Thirteen truths require at most twelve changes. At 22 with one through four calibrated, use the [six-direction exclusion](campaign60_movement_clashes.md) on the first six ordinary probes. Keep a repeated pair of ratios and delete its intervening positions first. This costs at most four, giving fourteen truths and at most twelve changes. Each kind of payment splits separately under the two caps, irrespective of interleaving. Nine calibrated votes suffice, and any eight readings are jointly payable by lies.

Hence among fixed lists with at most one replacement the cost is $23+\min(1,\tau)$ with surcharge $\tau≥0$. The choice can follow 22 shared ordinary probes. With unrestricted calibrated counts the fixed minimum is $\min(24,9+9\tau)$. If price in $[0,L]$ is disclosed only after the first setting the exact fixed-list worst regret is $\min(1,\max(0,\min(9L-15,L-1)))$. Starting ordinary loses one at zero, and retaining that exposure followed by nine calibrated if needed attains regret one. Starting calibrated permits the three other minima with their required first setting in common. Its excess peaks at $L$, where the five-calibration order never improves the stated envelope. This does not price arbitrary adaptive mixing of calibrated and ordinary dates.

## Sharp depth and block count

**Twenty-three exposures and five purchases suffice.** Both values are sharp in the ordinary model with the fourteen-answer wait. The longest feedback schedule has block lengths $2,2,2,2,1$. It gives price $23+5b$ at nonnegative per-purchase tariff $b$ among uncalibrated policies required to meet that depth and wait. There is no calibrated surcharge on this strategy even when the reference price is hidden.

At $d$ remaining, all pairs have reserve at most $d-1$. Permit an ordered pair of probes only if its two ratios differ on every knot pair. For each explanation at the top reserve forbid a first ratio equal to the current one and a second ratio equal to it if there is at least one lie left. These conditions keep every child at reserve at most $d-3$. Indeed paying less than two at top reserve either allows a free first match, a lie followed by a free match, or one change matching both probes, the last excluded by distinct ratios. One below the top the only danger is a free double match, excluded likewise. Lower reserves are harmless.

Use this guard on **all** the failed reports at each node, trying pairs $(0,1),(13,8),(8,5),(2,11),(3,7)$ then lexical order throughout the fourteen settings. On each report take the first passing pair. No report needs the singleton fallback. A two-probe commitment costs just one block. Carry all 144 replies, testing the first safe fixed ending on each. At five use the established 3,024 lists, at three all $14^3$ lists and at one all fourteen directions. The [archive](../artifacts/campaign65/movement_double.json) preserves every chosen menu index per node as a set, with the deterministic priority rule in the producer.

| Prior side | Next pair | Incoming reports | Still requiring another guarded pair after testing fixed endings |
|---|---|---:|---:|
| A | 0,1 | 7,056 | 8,552 |
| A | 13,8 | 3,878 | 2,016 |
| A | 0,8 | 616 | 0 |
| A | 5,7 | 114 | 0 |
| B | 2,0 | 20 | 0 |
| B | 3,5 | 12 | 2 |
| A 0,1 | 13,8 | 8,552 | 1,670 |
| A 13,8 | 0,1 | 2,016 | 168 |
| B 3,5 | 0,1 | 2 | 0 |
| A 0,1 13,8 | 2,4 | 1,670 | 0 |
| A 13,8 0,1 | 2,4 | 168 | 0 |

All 3,470,976 further descendants are accounted for. The largest queue for another purchase has 8,552 reports and the size guard of 25,000 does not bind. Methodologically the hard change from [five](campaign64_movement_rounds.md) was to synchronize two payments before shrinking the menu. The same direction that is harmless one date at a time can be inadmissible in second position under a remaining lie. A declared physical erasure is handled by repeating its setting, hence costs exactly one exposure by the same removal argument as at five changes. The wait counts delivered answers.

## Closing the remaining two short paths

[Complete calculation](sixtyfive/movement_last.py) · [Per-palette counters](../artifacts/campaign65/movement_last.json) · [Gap rule](sixtyone/movement_fours.cpp)

All **174,439 remaining roots** of type $4,4,17$ on 572 positions fail. In the unchanged [LIX order](campaign64_movement_rounds.md#a-complete-palette-on-the-572-position-circle) skip only finished roots. For each of the remaining seven palettes use the earlier exact forest recursion. At each join pay every new cross distance, respect the adjacent-sum requirements and preserve disjoint paths. The combined run takes 77,198,869 calls, at most 3,014 on one root. None of the per-palette 80 million call limits binds. No core gets as far as the joint endpoint-285 and antipode-286 test. The physical receiver is rechecked separately, including the failing and passing controls, all split tests and the 163,306 pairs on the accepted 572 layout. This clears a whole shape by necessity, without a new positive layout or a global obstruction on the circle.

## A shorter wait for the four purchases

[Earlier exceptional sets](campaign64_movement_rounds.md#four-purchases-suffice) · [Projected gate](sixtyfive/movement_codes.py) · [All fourteen waiting times](../artifacts/campaign65/movement_codes.json)

Return to five changes per explanation and the sharp horizon 21. When feedback is first available at $h$ count the remaining probes of $W$ as part of the next purchased block, even if they are fixed. The previous binary gate cannot simply be issued after thirteen answers because fifteen prefixes are in conflict. Indeed even considering the guard with fixed last direction 11, of the tested distinct-ratio first probes only 0 clears all extensions of those fifteen at the reserve test. This alone gives no completion.

Instead project **two different obligations** to the first $h$ replies. The first is the set of 25,488 gate exceptions requiring $B$ under the published policy. The second consists of the 496 sixteen-reports which use the *fourth* purchase on $A$. Call their projected sets $D_h,L_h$. These can be computed without any guess of undisclosed later replies. The intersection has size one at 9 and 10 but **zero from 11 onwards**. At 11 the two sizes are 9,048 and 224.

* On $L_h$, buy the rest of $W$ **together with** $2,11$. The original policy would have chosen $A$ regardless of how $W$ is completed.
* Outside $L_h$, buy only the rest of $W$. Apply the published policy from fourteen. None of its completions can require the fourth purchase.

Hence for $11≤h≤13$ four purchases still suffice. At fourteen omit the empty instruction and use the exact earlier result. Before eleven the same rule is obstructed, while sending the rest of $W$ separately always gives five. Waiting fifteen already fails in the [original lower test](campaign61_movement_nineteen.md). Optimality of four at the earlier waits is open. The change is about timing. The extra probes from eleven to fourteen are physically taken and paid.

## Buying the block over a binary channel

[Old dictionaries](sixtyfive/movement_codes.py) · [Length histograms](../artifacts/campaign65/movement_codes.json) · [Reduced terminal choices](sixtyfive/movement_dictionary.py) · [Issued lists and residuals](../artifacts/campaign65/movement_dictionary.json)

Specify an actuator that sees only prior instructions, with no free access to readings. Use a binary prefix code for the next physical block, dependent only on the already issued blocks. The controller sees all reports to date. Charge the worst **total** number of transmitted bits. A sole choice has length zero. The following dictionary prices require addressing the full advertised choices at each node, including defaults and arbitrary extensions tested in the verification. Pruning physically impossible replies or changing the gate defines a further optimization.

If child $i$ needs $b_i$ further bits, the minimax price at its parent is
$$
 B=\left\lceil\log_2\sum_i 2^{b_i}\right\rceil.
$$
Indeed the length must be at most $B-b_i$ and Kraft's inequality is necessary. Taking precisely these lengths is sufficient, for instance by assigning consecutive dyadic intervals in order of increasing length. Shorten an isolated choice or an unnecessarily long code if desired.

At five changes and wait fourteen, the existing explicit policy costs **nine bits**. Side $B$ has twenty terminal choices costing five bits. On $A$ there are 60 fixed five-letter endings besides the default, with alternatives issuing 0, 3, 7 or the pair 13,8. Their respective remaining prices are 5,4,3,4. The sum of the Kraft weights is $61+32+16+8+16=133$, requiring eight bits after $A$. Nine in total suffice with the original first bit.

Now keep the 61 and 20 five-letter instructions, keep the full four-way feedback decisions at $A$, and change only **later terminal lists**. For each distinct earlier instruction sequence take all terminal reports under that rule, including all continuations of the applicable guard. For a candidate fixed ending mark the reports on which it is safe by the same individual-gain and deletion test. Repeatedly take the list covering the most still unresolved reports, breaking ties in earlier menu order. All residuals reach zero.

| After $A$, instructions already sent | Terminal reports | Distinct endings used |
|---|---:|---:|
|13,8|180,000|3|
|0|16,368|3|
|0 followed by 13,8|55,296|2|
|3|2,576|2|
|3 followed by 8,5|16,128|2|
|7|480|1|

Thus 0, 3, 7 and 13,8 now have prices 3,2,0,2. The Kraft sum on $A$ drops to 78, and the total falls to **eight bits**. This is optimal even granting arbitrary improvements to the terminal lists **under those retained choices**. There are already 65 required alternatives on $A$ and at least one on $B$, forcing seven bits after $A$ and at least one before it. This is a minimax result without assuming the greedy covers are smallest.

For the six-change policy above, including the default on $A$, count 66 and 28 terminal choices at the two sides. The four guarded pairs on $A$ in table order have remaining prices 5,5,4,0. On $B$ they cost 3 and 4. Recursing gives 8 and 6 on the sides, **nine bits total**. The [independent check](../test_composition65_movement.py) computes every price from the archived subtrees. This leaves the unrestricted minimum after fourteen between four and eight bits at five changes, five and nine at six. Indeed the [purchase lower bound](campaign64_movement_rounds.md#why-three-purchases-cannot-suffice) applies after merging a forced zero-length continuation into its predecessor. A forced first action would already extend the fixed wait to fifteen. No channel error is included in these bit prices. Keep the [separate four-symbol gate tariff](campaign64_movement_rounds.md#erasure-lies-and-the-price-of-issuing-the-gate) if one instruction bit can be altered and another erased.

The [temporal rank proof](campaign65_movement.md#pausing-a-positive-rank-for-a-sale) predicts an exact optimization on the prefix tree rather than adding the largest stage costs from incompatible branches. In return the differing child prices here show why the common residual board matters to the proof that a seller interruption cannot save bills. Even without moving a single feedback boundary one can change the total transmission cost by reusing different **legal physical endings**.
