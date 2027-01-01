# Can a longer rotation reuse every earlier fee?

[Prediction](campaign64_choicesforecast.md) · [Earlier dimension proof](campaign63_choicesperiod.md) · [First extensions](sixtyfour/choicesgrow.py) and [derivatives](../artifacts/campaign64/choicesgrow.json) · [Second scale](sixtyfour/choicesagain.py) and [derivatives](../artifacts/campaign64/choicesagain.json) · [Two successive extensions](sixtyfour/choicescascade.py) and [misses](../artifacts/campaign64/choicescascade.json) · [Reading back](sixtyfour/choicesback.py) and [derivatives](../artifacts/campaign64/choicesback.json)

Keep the triple-of-four renewal. With $q$ optional versions at a vertex write
\[
                        r(q)=3q-\lfloor2q/3\rfloor.
\]
At fixed raw fee sum and history length the full continuous dimension is now sharp through **$q=17$**. In the two new cases the dimensions are **37 and 39**. A least-length periodic fee rule already attains both. Moreover at **9, 12 and 15 together** a single 35-entry array works. For 9 repeat its first 21 entries, for 12 its first 28, for 15 the whole array. Each rule attains the full dimension for its own version count.

## Preserve the old phase

In one step give the ordered offsets $2f,f,f$ repeatedly. In each integer cell move the new offsets to endpoints, except for at most one interior entry required by conservation of the total. Before paying anything the offsets are zero. The same template repeats, allowing a last incomplete copy. Its length must reach $r(q)$ to give $r(q)-1$ independent directions at fixed raw sum. The exact [triple upper bound](campaign61_choicesrot.md#every-triple-of-four) also bounds unrestricted histories on this contract.

For the move $q-3\to q$, hold the earlier successful shortest array in place and append seven positive fees, keeping phase zero. The table gives the length of the actual history. A blank indicates a bounded failure. The first column of results uses the earlier array unchanged internally. The last column changes the starting array or the direction of the test.

| $q$ | Length on the original prefix | Template length | Further test |
|---:|---:|---:|---|
|4|3,589|10||
|5|1,582|12||
|6|1,820|14||
|7|14,718|17||
|8|6,964|19||
|9|5,932|21|7,112 by truncating the old 12|
|10|32,849|24||
|11|18,650|26|old 14 truncated reaches rank 25|
|12| |28|new 9 as prefix reaches 27|
|13|71,360|31|second scale|
|14| |33|new 11 as prefix reaches 31|
|15|30,300|35||
|16|136,138|38|second scale|
|17|79,630|40||
|18| |42|new 15 and a fresh start both reach 41|

A failed first attempt with 13 and 16 never reached the occupation threshold for computing a rank. The second scale alone solved both, without modifying an old fee. At 12 all the tested forward extensions missed, yet truncating the [old successful 12](../artifacts/campaign63/choicesperiodtail.json) yields a successful 9. This same 12 extended to the new 15. This reversal gives the simultaneous array. No failure certifies that a replacement is necessary.

## What the long array remembers

Use the [strict cell calculation](campaign63_choicesperiod.md#how-the-test-controls-every-occurrence) on denominator $1,000,000,007$, except for the first extension which keeps the three fees on denominator $1,009$ by scaling to $1,009,000,000$. Every shifted entry and occupied residue sum must be off an integer. Back-propagate the unique surviving derivative of each cell and add the contributions of all occurrences of the same fee. Each successful archive records the terminal numerators, the period and this derivative matrix. Its column sums equal $4q$ times the occurrence counts. The matrix times the array agrees with the terminal offsets modulo the denominator. The rank modulo 101 equals the template length. A further fee of one denominator unit keeps this rank. Thus the same physical prices [distinguish](campaign60_choicesrot.md) the offsets before and after the extra payment.

There is an exact simultaneous consequence. Take any nested family of these strict successes with period lengths $r_1<\cdots<r_k$. Vary the common array near the witness. Each history has finitely many strict choices, so all are preserved in one open box. Fix the $k$ original raw sums. Their equations are independent since each newly exposed tail has at least one positively charged position. The last derivative is injective on the entire parameter space. Hence the joint prices have continuous dimension exactly $r_k-k$ on this box, also after the common next fee. This is a lower bound for continuous state by invariance of domain and an upper bound by retaining the independent coordinates. For the new triple this gives **32**. If the prices at 9 and 12 themselves must stay exactly as installed then the first 28 fees are locally fixed, leaving **six** independent changes at 15. An appended control and a change to an already installed fee therefore have different prices even in a region where every update is affine.

This also gives a reverse test for [shared clock positions](campaign64_choicesstock.md). On a strict cell it suffices to intersect linear equations for all charged prefixes. On 538 the partial stock balance alone still leaves 10,628 cases. Testing the actual physical schedules excludes them all at 64. Conversely, testing an individual shorter renewal first and accepting its preferred array can miss a simultaneous solution. The 12-to-9 result witnesses this distinction. Neither experiment gives a general induction for periods or for arbitrary changes in appointments.

A separate control lets the *changes* to the fees repeat on an installed longer schedule. The [97-entry installation at 12](campaign62_choicesrot.md#the-ternary-rank-persists-with-only-one-repeating-fee-template) permits 28 independent grouped changes. Order its 97 folded derivative columns by phase, extend their nonzero total to a basis with earlier partial sums, then difference successive sums in that basis. This partitions the old phases into 28 contiguous blocks with independent derivative sums. Varying one increment per block, repeated on every occurrence of those phases, gives 27 dimensions at fixed fee sum. The same proof applies to the installed arrays here because their continuation maps are injective on the images. Grouping changes does not require the *base* fees to be equal within a group. That distinction is enforced by the actual 21-, 28- and 35-entry controls above.
