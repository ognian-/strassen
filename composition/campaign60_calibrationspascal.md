# An adjacent edit wins before the calls arrive

[Guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations.md) · [Ordered recurrence](sixty/calibrationsrotate.cpp) · [Trial code](sixty/calibrationsrotate.py) · [All 240 refits](../artifacts/campaign60/calibrationsrotate.json) · [Horizon tests](sixty/calibrationscalls.py) · [All tariffs](../artifacts/campaign60/calibrationscalls.json) · [Checks](../test_composition60_calibrationspascal.py)

**On thirteen installations an adjacent pair of rotations wins under the prior. None of those thirteen wins on the held calls.** The reverse intervention is just as misleading. The held calls make the adjacent pair win outright on twenty *other* installations. These are costs on the fixed first-witness representatives. Choosing another tied tree after seeing the calls would give the buyer more information.

## Compare the same trees at every deadline

Use all 48 ordered layouts of sizes 11 through 48 and all five kernels. Repeat the [five-class comparison](campaign59_rotpair.md#a-five-class-recurrence) with both conditional searches fitted afresh. Keep the two units at every traversed node and the 32-unit exposed comparison. Allow pruning of comparisons forced by the predecessor, with navigation still charged. Store a common lower search and either no script, one rotation, two disjoint rotations, two sharing a node, or an entire second search. For $r$ rotations on $K$ leaves pay $2+r\lceil\log_2(K-2)\rceil$ bits. Pay $2K-1$ bits for the independent second tree.

The interval recurrence uses the same-root split, the one changed root on a three-piece partition and the adjacent two-edge paths on the four-piece pentagon. Disjoint edits are counted once. Preserve all minimizing pair counts and store the first minimizing ordered witness. The compiled inner loop checks 128-bit multiplicities for overflow. The independent Python harness reconstructs the two trees, verifies each charged interval cost and the physical ordered moves, and repeats all seven earlier controls exactly. Whenever the optimizer has multiple winners the replay uses the same first-hit rule as LIX. The former common tree is beaten even in the refitted common class on ten of the 240, another event absent on those seven.

At the prior horizon of 4,096 calls, all class-level optima are strict. The table counts them.

| Kernel | Common | One | Disjoint | Adjacent | Separate |
|---:|---:|---:|---:|---:|---:|
|0|0|1|19|2|26|
|1|0|3|29|3|13|
|2|0|6|32|4|6|
|3|0|15|27|4|2|
|4|1|47|0|0|0|

The adjacent cases occur on layouts 7 and 19 at kernels 0 through 3, 15 at kernel 3, 24 at 1 and 2, and 43 at 2 and 3. For example on 17-leaf layout 7 at kernel zero the two changed edges connect labels $(14,15)$ then $(12,15)$ in the interval split notation. The adjacent script costs ten bits and the second full tree 33. At the prior the adjacent traversal saves enough against the disjoint pair and its installation saves enough against the independent second tree. There are eight minimizing ordered pairs in the adjacent class here.

The held calls replay the earlier generator with seed 59311, actual file offsets and conditional transitions. Include descriptor reads or stored ranks at their measured prices, initial and changed address bits, both predecessor checks, comparisons and both traversal charges. On the displayed example the five costs in class order in units of $1/32$ are 677847, 678037, 677293, 677727 and 677979. Exactly 139 of 240 prior choices remain optimal on their calls. Across the 240 trials the sum of excess units against selecting the winning witness after disclosure is 48,282. The largest is 3,672 on layout 27, kernel one, where two disjoint edits lose to a complete second tree.

## Change the resource rule instead of the trees

With denominator $D=32(\sum H_i)^2$, each installed class has an exact navigation numerator $v$ and extra bits $b$. For $n$ expected calls compare
\[
                         n v+32 bD.
\]
Intersect the strict half-lines against the four alternatives before rounding to positive integer horizons. With an absolute extra-bit cap instead, a candidate wins strictly at some cap iff its traversal cost beats that of every other class at no larger bit count. The class-optimal tree can be retained as $n$ varies because each member of a class pays the same installation price.

| Class | Strictly best for some cap | Strictly best on some open linear interval | Strictly best at an integer horizon |
|---|---:|---:|---:|
|Common|240|240|240|
|One|240|240|240|
|Disjoint|214|184|184|
|Adjacent|25|25|25|
|Separate|240|240|240|

The forecast of a skipped adjacent optimum fails on every layout here. All five kernels of each of the five listed layouts can use the adjacent price. On 7 at kernel zero its interval is 821 through 4,595. The next call changes the choice to separate. On 24 at kernel zero the interval is 1,978 through 4,065, just missing 4,096. On layout zero at kernel zero a strict disjoint winner at ten bits is skipped at **every** positive linear rate. Its traversal numerator 182773642048 lies above the chord from 182887707456 at six bits to 182408788736 at 21 bits. This is the same obstruction as in the paired-length menu below.

Keep both prior cuts on the [incompatible line and circle](campaign57_calibrations.md). Reapplying both traversal costs preserves hit ties at 52,964 and 136,596. On misses equality and ordered comparisons cost respectively 52,964 and 84,372 on the line, 262,906 and 330,074 on the circle. The [reset experiment](campaign60_calibrationspacking.md) independently charges the ten-bit width on return.


## Returning the test to physical file menus

[Menu and file experiment](sixty/calibrationsmenus.py) · [All measured edits](../artifacts/campaign60/calibrationsmenus.json) · [Earlier file specification](campaign59_sharedlengths.md)

Retain the twelve physical files with the 52 allowed lengths. An installed pair contains two **ordered** header fields, the shorter and longer length. At each cap on distinct pairs minimize total bytes, including every header, width field, pinned fragment and alignment payment. Enumerate all attaining assignments before testing whether they can be exchanged one header field at a time. For a set $S$ of files keep **all** shared minimizers over the 1,326 pairs. Split $S$ into the part containing its first file and the remainder and recurse with one fewer installed pair. During backtracking expand every tied split and pair choice. A repeated pair on two different parts would contradict strict improvement at this cap.

Count field changes within a file-to-file acquisition order, with no initial charge. Use increasing file number (order then mode), reverse it, then use mode first and increasing order within a mode. Compare those changes with the minimum distance between different optimal assignments at a fixed cap. The first two acquisition orders have the same total by reversal. Each total below holds for **every** optimal assignment at its cap.

| Cap | Bytes | Assignments | File transitions | Mode-first transitions | Closest assignments |
|---:|---:|---:|---:|---:|---:|
|1|634404|1|0|0|—|
|2|633544|1|2|10|—|
|3|633288|1|4|16|—|
|4|633172|1|8|16|—|
|5|633100|2|10|16|2|
|6|633024|2|12|16|2|
|7|632968|4|11|15|1|
|8|632920|4|14|20|1|
|9|632880|4|15|21|1|
|10|632852|4|16|21|1|
|11|632832|4|18|22|1|

The five-entry minimum is unsupported by any linear fee per installed pair. Its two assignments first use $(128,707)$ on files 0 through 4, $(192,1100)$ on 5 and 8, $(231,1152)$ on 6 and 7, and $(341,1816)$ on 9 and 10. Only the last file differs between $(576,3034)$ and $(647,3008)$. Both fields change. A one-field edit to another optimal assignment first occurs at **seven** entries, on file 8. Also, at seven the switching price falls relative to six despite more installations, in both acquisition orders.

### Edit the actual disk image

Take every distinct assigned file and length pair in this census, 52 cases. For each canonical byte-optimal schedule interchange any two consecutive, unequal **nonfinal** block lengths. Refit each of the two shears and widths in the original locations with the same absolute terminal record rule. Retain the move only if total bytes still agree. Regenerate the whole body, including rank, and decode every original record on a complete sweep. The 107 retained edits have distinct before and after digests. Twelve use fewer opening plus sweep words, 25 use more and 70 tie. The largest saving is 26, the largest loss 35.

At five entries the best such savings by file are two words on file 2 and one each on files 6, 8 and 10. At most one move may be made per file. For example, on order 29 mode 2, starting with block three (zero based), replace the following two records of length, shear, two widths and escape count.
\[
 \big((128,3,4,9,1),(707,3,4,9,1)\big)
 \quad\longrightarrow\quad
 \big((707,3,4,9,0),(128,3,3,9,6)\big).
\]
The file stays at 14,268 bytes. The opening and sweep fall from 19,135 to 19,133 words even though the number of escapes increases. On the two tied menus the locally improved bills are 787,655 and 787,495 words. The effect of picking the fifth pair differently is 160 words, much larger than the five saved across block moves. No header edit between these optima preserves one of the two length fields.

### Recovering a price by a second reading

For each stock $k$ keep its byte minimum $F_k$. Among these installs let $W_k$ be the best opening and sweep bill under a specified freedom to edit. Charge
\[
                         F_k + pW_k + fk
\]
in bytes, with $p,f\ge0$. Compare all stocks. For the one-move-per-file choice, $W_4,W_5,W_6$ are $787593,787495,787651$. Thus stock five can be strictly best only when
\[
             76-156p < f < 72+98p,\qquad p>2/127 .
\]
At $p=1/32$ and $f=73$ the strict comparison holds against **all ten** competitors. The sweep charge restores the skipped optimum. This test assumes each stock has first been required to meet its minimum byte bill. It leaves out more expensive layouts with cheaper sweeps.


### What every other byte-optimal schedule changes

[All schedules](sixty/calibrationsties.py) · [Packed witnesses](../artifacts/campaign60/calibrationsties.json) · [Independent test](../test_composition60_calibrationspascal.py)

Remove the one-edit limit. For each of the 52 assigned files and length pairs use the [complete length graph](../test_composition59_sharedlengths.py) with the original 48-block allowance. An edge tests every allowed shear and width pair with the pinned final record. Keep the least bytes and among ties the least sweep cost. For fixed widths, decreasing the escape count cannot raise either price. On the final edge include the actual opening cost of the schedule rank, using the number of lengths and the shorter final fragment. Compare whole paths lexicographically by bytes then words. Counting the first ties tracks **length words**, independently of the multiplicity of shear and width assignments on a fixed path.

Across the 52 assignments there are 3,323 byte-optimal length words. Three assignments tie at different block counts. A sweep improves on the canonical schedule in 35 assignments and on the best one-edit schedule in 31. File 9 with pair index 417 falls from 117,643 to 117,527 words at 97,196 bytes, with fourteen tied length words of 45 blocks. All the surviving packed bodies are represented by their exact records and digests. The single-pair control is 634,404 bytes and 787,608 words.

The five-entry price now falls to **787,397** words. Does this make the five-entry option more robust? The exact test for an open interval of installation fees making five strictly best is as follows.

| Permitted choice among the byte minima | Allowed positive sweep prices $p$ |
|---|---|
| Canonical records | $p>1/63$ |
| One neighboring swap per file | $p>2/127$ |
| Any schedule | $1/35<p<7/5$ |

Indeed for any schedule stocks three through seven use $787528,787495,787397,787439,787226$ words. Stocks six and four force $76-42p<f<72+98p$. Stocks seven and three force $66+171p/2<f<94+131p/2$. These give the lower and upper endpoints in the table. Against every rival $j>5$ the lower line is $(F_5-F_j+p(W_5-W_j))/(j-5)$, with the same expression an upper line for $j<5$. Compare every lower line, including zero, with every upper line. None shortens this interval. At $p=1/32$ the former $f=73$ loses while $f=75$ now wins. At high sweep prices **improving all installations** removes the five-entry optimum altogether. The effect comes from the greater freedom on the rival menus. A joint byte-and-sweep optimum allowing extra bytes at a fixed stock remains a separate question.
