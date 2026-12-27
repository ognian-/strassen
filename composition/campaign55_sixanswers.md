# Campaign LV · The price of a sixth backup

[LIV orders and service](campaign54_orders.md#the-cost-of-combining-answers) · [Prediction](fiftyfive/integral_protocol.md) · [Replay](fiftyfive/sixanswers.py) · [Coverage and movement](fiftyfive/_sixanswers.cpp) · [Coefficient prices](fiftyfive/_readcap.cpp) · [Archive](../artifacts/campaign55/sixanswers.json) · [Tests](../test_composition55_sixanswers.py)

**Six extra readings leave just three losses requiring a combination if movement is free. Limiting the extension to two checkpoints raises that to four.** Under the same two-checkpoint convention the five-reading minimum was 25 and seven could serve every loss individually. A different price appears at the first tight deadline. Restoring each lost reading with six extras by 12 moves is possible and requires coefficients of magnitude 13, even though the six extra answers themselves need only signs and omissions.

## Contract and exact prices

Keep the [fixed seven-pair order](fiftyfour/_orders.json), its 429 primary readings, complementary signs and normalized integral units. Supplement at the end before one erasure is announced. Charge a scenario if its lost primary needs more than one backup. Losing an extra itself costs nothing. Price the *restoration of that primary scalar*. Subsequent reconstruction of all populations has its own cost.

Read six answers in at most two additional orders. Starting from the actual terminal order, count adjacent interchanges including approach to the first and transfer to the second. The first two columns are the full efficient frontier. At each displayed deadline minimize the number of charged losses, then the worst absolute coefficient in any of the 429 primary restoration rules, including the coefficients on surviving primaries. The last column lets a decoder use combinations even on a loss with a single available unit, while retaining a menu with the same optimal count of available units.

| Move deadline | Charged losses | Best coefficient with service enforced | With service relaxed |
| ---: | ---: | ---: | ---: |
| 12 | 41 | 13 | 13 |
| 14 | 32 | 13 | 12 |
| 15 | 25 | 13 | 12 |
| 16 | 23 | 13 | 9 |
| 18 | 19 | 13 | 9 |
| 20 | 18 | 9 | 9 |
| 21 | 11 | 13 | 12 |
| 24 | 9 | 10 | 10 |
| 30 | 7 | 9 | 9 |
| 35 | 6 | 9 | 9 |
| 43 | 4 | 9 | 9 |

The service price stays fixed between these deadlines. The coefficient claim is at the displayed deadlines, where every service-optimal menu lies on the efficient frontier. Among all 16 such menus a cap of one suffices if charged only on the six extras. In contrast LIV's five-answer 25-move schedule needs a coefficient of two there. More allowed movement can increase the optimal coefficient price **when first maximizing service**, as at 20 to 21.

At 12 moves the added words are `432439` and `ba987b`. They supply masks $(1933,1989)$ and $(4730,6262,6266,6501)$ up to complement. At 43 moves the words `21876543245cba9876ba9` and `0215432ba9876543658768` supply $(1658,2746,5242)$ and $(4838,5302,6858)$. One unique set attains three charged losses with unrestricted movement. The archive gives a 46-move, three-checkpoint realization, without minimizing that move count. Every displayed route is checked at its actual windows with all rotated positive representatives.

## Certificates

Write $C$ for the matrix of six answers in the original measurement basis. For a lost primary $j$ the exact solutions have $b C_j=1$, where $C_j$ is column $j$ and $b$ acts on the extras. The coefficients on the other primaries are $-(bC)_k$ for $k\ne j$. Thus a column needs gcd one, a single supplier needs an entry of magnitude one, and the full coefficient cap $t\ge1$ requires both $\|b\|_\infty,\|bC\|_\infty\le t$. A negative unit output can be corrected by negating the whole row. The [cap enumeration](fiftyfive/_readcap.cpp) tries all bounded coefficients up to this sign, pruning a partial sum in coordinate $k$ when its magnitude exceeds $t(1+\sum_{i\text{ remaining}}|C_{ik}|)$. For service enforcement combine this optimum with the separate single-row minimum on every column admitting one. The archive reports the number of still infeasible columns at every cap.

**Coverage.** Work with all 1,716 half masks modulo complement. Repeated masks cannot improve availability, since one can replace a repeat by another free window at its checkpoint. The coefficient comparison is for six distinct addresses. Partition sets by their first supplier of the rarest as yet uncovered odd coefficient, removing earlier suppliers from subsequent choices. If five already suffice, try every remaining sixth. Earlier termination would contradict the four-reading exclusion. The last-supplier intersection is visited 931,356,349 times. Among 20,601,932 odd covers, exactly 12,777,649 pass integer recovery. On nonunit columns, after the odd test it suffices to check divisibility at 3, 5, 7, 11, 13, 17 and 19 since all entries have magnitude at most 21. An independent development census using ordinary gcd returned the same histogram. Only the divisibility implementation is needed for replay.

**Calendar.** Try every unordered bipartition including an empty part. A set of $r$ distinct windows assigns each label its $r$ membership bits. Around a feasible circle the signatures change at $2r$ edges. In one half each bit flips once and opposite runs have complementary patterns of equal size. Thus every triple must omit an antipodal pair of signatures. Reject a partition if one of its triples fails this necessary test.

For $r\ge2$ the induced graph on the $2r$ signatures under single-bit changes must itself be a cycle. Two runs at cyclic distance $d\le r$ differ in exactly $d$ bits. Walking this cycle in either direction therefore covers all orders of the runs. Check counts, distinctness and the antipodal rule, which conversely guarantee the half windows. For one address the two runs are immediate. For every linear cut through the cycle, try all allocations of the cut run's labels between its front and rear pieces. Keep labels within each piece unordered.

Represent a placement by the set $I$ of pairs forced to invert relative to the starting order, and $K$ of all pairs whose order it forces. For two consecutive placements the minimum number of moves is
\[
 |I_1|+\left|(I_1\mathbin{\triangle} I_2)\cap K_2\right|.
\]
Every indicated reversal is required on the corresponding leg, except that a pair unordered in the first placement could pay earlier for the same reversal. Stable sorting at each leg attains the formula simultaneously for every pair. Try both orientations of the two legs. The direct distance $|I_i|$ lower bounds the full cost, so placements above an already attained cost with no worse service can be discarded. Keep all ties. Recomputing each winning route by the independent [LIV signature permutation procedure](fiftyfour/service.py) verifies the exact words and costs.

**Return test.** A pure count of unit columns would select the same menu at the two service rules in the 16-move row. It would miss the difference between 13 and 9 on the complete decoder. Conversely the calendar gives a small search problem for any proposed wire or branch calibration rule. Require it to reproduce all 429 restored scalars under each of those two caps, using the very same surviving primaries. A claim of interchangeable signatures can be tested by moving a label across the linear cut and recomputing the two forced-pair sets.
