# Campaign LIV · When a time label must survive a cut

[Scope](campaign54_plan.md) · [Frozen tests](fiftyfour/prospective.md) · [Calibration and clipping lemma](campaign54_centroid.md#primegame-calibrated-without-a-new-input-search) · [Fixed operands](liv_pilot/chronology.py)

Run the one fixed program forward from 2. Compare transitions 0–4,095 and 4,096–8,191, using local offsets within each. Start $i$ owns transitions $i,\ldots,i+h-1$ and arrivals $i+1,\ldots,i+h$. Only complete windows contribute. There are 3,969 common starts per block for $h\le128$. The blocks share a trajectory. These are exact finite counts on dependent windows. The comparison to the Jones atlas uses the common public label 2 at $k=0$. There is no identification of histories with witnesses.

**The three predictions passed.** The next block has a new last distinction at 99 rules, a common clipping cap of 17 and a repeated three-way obstruction. The latter has a structural explanation. The delayed rule and its earliest possible time follow from control-token conservation. The preferred cut also moves from 64 to 82 or 37 depending on what the receiver pays for.

## A delay after the word $(1,2)^k,1$

The six registers starting at 11 in the fixed list together hold at most one token. With a token, one of the first eleven rules is enabled, and exactly one token survives unless rule 9 fires. Without one, rule 14 can create one. Direct inspection of the changes proves this invariant by induction. Rule 1 transfers the token from 13 to 17, so a second rule 1 just two places later forces the intervening 2. At 825 the enabled rules are 5, 11 and 14. Only 5 can run.

Suppose $k\ge1$. Immediately before the final 1 of the displayed word write the first four register values as $A,B,C,D$. Then $A,B\ge k$. If a subsequent 12 occurs, its distance from that **final** 1 is at least
$$
                          2k+8 .
$$
Equality holds precisely if $(B,C,D)=(k,1,1)$, which itself guarantees the indicated occurrence.

To see this count rules from the final 1 through the first token loss at 9, inclusive, writing $n_i$ for their multiplicities. At loss the second and third registers vanish by priority. The flows give
$$
 n_1=n_2+n_3+1,\quad n_{11}=n_3+n_{10},\quad
 n_3=n_8,\quad n_4=n_7,\quad n_5=n_6,\quad
 n_5+n_3=B+n_2,\quad n_2=C+n_4.
$$
The first register is then $A+C>0$, so rule 12 is next. The distance is
$$
                 2+2B+4n_2+2n_3+2n_4+2n_{10}.
$$
If 3 fires, the first such visit forces a 4 since the first register was positive. Thus $n_2\ge n_4\ge1$, giving strict inequality. Without 3 the positive second register requires a visit to 5, hence a 10 to enter 11, and a 2 to return from 17. Equality forces $B=k$, $n_2=n_{10}=1$, $C=1$. If $D>1$, rule 1 would fire immediately after that 2 and a 3 would follow. Conversely at the equality values the suffix is
$$
                1,2,10,(5,6)^{k+1},11,1,9,12.
$$
[The checks](../artifacts/campaign54/delay.json) include equality on this trajectory for $k=1$ through 7 at final-rule offsets 120, 396, 913, 1609, 2826, 4504 and 6291 in global time. No attainment claim beyond these observed values is required. The bound is conditional on the later rule, without a liveness assumption.

### The same lower bound can be charged eight times by mistake

On each common cohort request 1 at offsets 0 and 2, and 12 at offset 4. Every pair occurs. The delay with $k=1$ forbids the triple, even outside the recorded horizon on the same trajectory. The first possible offset is 12, attained in the original sample at start 118. That offset gives no joint hit on the second cohort.

| Test | First block | Later block |
| --- | ---: | ---: |
| Drop 0 / drop 2 / drop 4 | 12 / 11 / 454 | 3 / 3 / 540 |
| Unit excess one, number of names | 477 | 546 |
| Instead require all offsets 4 through 11, drop only 0 | 6 | 3 |
| Drop only 2 | 4 | 3 |
| Drop all eight late demands and keep both early | 454 | 540 |

The last three rows exhaust the inclusion-minimal missing sets for the ten requests. The delay proves necessity and the [named witnesses](fiftyfour/delay.py) prove sufficiency. With strictly positive fees $a,b,c_4,\ldots,c_{11}$ the exact price is $\min(a,b,\sum c_i)$. Sum the corresponding row counts on ties. At unit prices adding the eight separate triple bounds would give eight for a cost of one. This is a return test for any tree pruning rule using overlapping restricted exteriors.

## How many register values must persist?

The [two interpreters](liv_pilot/chronology.py) verified every enabled set, state, first rule and arrival. There are 19,976 and 18,862 priority tests in the two blocks, 35,400 and 34,090 register requirement reads and 13,090 and 13,315 changed coordinates. A requirement read visits every register of every rule through the chosen one. Verification using the entire menu instead takes 14 tests per transition. The second block peaks at 94 integer bits and has one output, exponent 17 at local arrival 4,006.

For starts $i,j$ and an observation let $d$ be the first unequal answer, starting at one. Store a separate censored result when the common recorded suffix runs out. Clipping register $\ell$ at $c_\ell$ keeps this pair together precisely when
$$
       c_\ell\le\min(r_{i\ell},r_{j\ell})\quad
                  \text{for all }\ell\text{ where the values differ}.
$$
Hence a failure is a whole downward box in the cap grid. Put the earliest $d$ at its maximum and propagate minima along every decreasing coordinate. At horizon $h$ the safe cells are precisely those with minimum above $h$. This gives the entire exact test on the fixed population, for both independent fields $\sum\lceil\log_2(1+c_\ell)\rceil$ and a packed box of $\prod(1+c_\ell)$ possibilities. Every cell attaining a reported minimum counts, including caps inducing the same observed partition. Restrict each cap to the observed maximum. This clipping is a cohort-specific lookup rule. The [one-step clipping law](campaign54_centroid.md#primegame-calibrated-without-a-new-input-search) separately allows forward execution with a decreasing cap.

[The computation](fiftyfour/capping.cpp) treats all 7,874,496 pairs per block and 2,634,240 and 5,992,704 cap vectors. Direct grouping rechecks both winning keys at every listed horizon. The [records](../artifacts/campaign54/capping.json) include first disagreements, incomplete comparisons and the changing populations at shorter lengths. The following entries are classes / common cap / least independent-field bits on the **fixed** population.

| $h$ | Earlier rules | Later rules | Earlier arrival times | Later arrival times |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 14 / 1 / 10 | 14 / 1 / 10 | 2 / 1 / 4 | 1 / 0 / 0 |
| 8 | 151 / 8 / 19 | 106 / 8 / 19 | 9 / 2 / 10 | 1 / 0 / 0 |
| 32 | 2,296 / 13 / 21 | 1,247 / 16 / 22 | 33 / 6 / 16 | 1 / 0 / 0 |
| 64 | 3,900 / 13 / 21 | 3,805 / 17 / 22 | 79 / 11 / 18 | 28 / 9 / 12 |
| 92 | 3,969 / 13 / 21 | 3,962 / 17 / 22 | 112 / 12 / 18 | 56 / 9 / 12 |
| 128 | 3,969 / 13 / 21 | 3,969 / 17 / 22 | 148 / 12 / 20 | 92 / 9 / 13 |

In the later block 3,956 starts have unique 92-rule words. Starts 3,901 and 3,907 first differ on rule 99. A common cap 13 already fails for starts 477 and 571 at rule 28. At 128 rules the best independent cap vectors can use $(13,7,14,12)$ or $(1,16,17,16)$ on the first four registers in the respective blocks and one on the rest. The latter packed box has only 665,856 cells, versus 1,397,760 earlier. A direct index of the occupied classes needs twelve bits in both cohorts plus its external table.

In the first block a single step has seven possible arrival labels including no event. Its least uniform cap is 12 and least independent cost seven bits. Predicting just the event flag uses four. At horizon 128 the named exponents still have 582 classes against 148 for event times. In the later cohort there is just one possible nonzero exponent. At all available suffix lengths the first block has 245,371 right-censored comparisons of timing and 243,162 of exponents. The second has none, since even the last fixed start precedes the one event. The latest distinguishable pair for its timing needs 4,005 steps.


## Three different cuts at the same horizon

Let $L,R$ be the counts of distinct left and right answers. The joint table retains the common start index and orders the attaining starts within each pair of answers. Concatenation reconstructs the answer. Start-index intersection restores the valid named joins. Both association orders with an intervening one-step operand give exactly the direct partition. The [cut check](fiftyfour/cutwords.py) verifies this at each possible internal position and restores the ordered names at the selected cuts. A rank in a pair of dictionaries plus an index within a tie class names a start. Its index is charged when the start is wanted.

At $h=128$ in the second block, 91 possible arrival positions run from 38 through 128 inclusive. All occur exactly once and the other 3,878 windows have none. If $t=\max(0,k-37)$ positions precede or meet an interior cut $k$, the two messages have $1+t,92-t$ classes. Their product includes exactly $t(91-t)$ false joins. This gives a simple diagnostic for a chart that drops the origin.

| Policy | Cut | Classes | Largest message, bits | Both plus the literal checkpoint, bits | False joins in the product |
| --- | ---: | ---: | ---: | ---: | ---: |
| Midpoint by time, aggregate register visits or priority checks | 64 | 28, 65 | 7 | 101 | 1,728 |
| Minimum larger class count or balanced arrivals | 82 | 46, 47 | 6 | 101 | 2,070 |
| Least simultaneous payload with the checkpoint | 37 | 1, 92 | 7 | 96 | 0 |

Use separate fixed widths and a live integer at the cut. For equal scores choose the nearer midpoint then the earlier cut. The fixed dictionaries and the policy are public. This is a payload comparison, independent of the checkpoint search price below. An arrival-dependent policy using the first interior event can serve only 90 windows in this block and 577 in the earlier one. It needs a status and offset, encodable together in seven bits, with refusal at zero. For the earlier exponent messages the best larger count is 298 at cut 57 against 326 at 64. Both need nine bits. For the rule words both blocks prefer 64 by count. The later midpoint has 3,805 and 3,803 rule classes but only 3,969 legal pairs, leaving 14,466,446 false joins.

[Each record](../artifacts/campaign54/cutwords.json) lists left and right counts, illegal product size, maximum width, both messages plus the largest unsigned integer, left and right tests, register visits, arrivals, peak integer bits, total literal bits, sum of fixed register widths, then the named recovery check. This last entry includes the largest fibre, three of its names and the two-field cost of an answer and its within-fibre index. Per observation at width $h$ the direct comparison visits $(h-1)N$ named splits plus $(h-2)N$ three-piece tests. Direct interval work is additive since arrivals belong only to the terminating piece. Resetting the same width after a shift costs additional information in general. Specifically the coarsest message answering a word of width $h$ now and after up to $j$ successive one-step shifts is the word of width $h+j$ on the same starts, whenever all are available. The overlap reconstructs that longer word in either direction.

## Paying for the prefix

In this experiment a query supplies a start within a block and requests the next 128 steps. It can replay from the block origin or use an index. Record 0 is charged. The exterior price of reconstituting the second block's origin from 2 is 19,976 priority tests, common to both methods if paid once. A replayed query performs exactly the same requested suffix in either case. Across the later cohort those suffixes take 2,342,909 tests, 4,236,411 requirement reads and 1,649,630 writes, plus $10\cdot128\cdot3969$ reads for a literal full-register event check. The query need not store the emitted word. Materializing it would cost 512 bits for independent four-bit rule labels or 128 arrival flags, with occurrence exponents separate.

Let $P_i$ denote accumulated priority tests through start $i$. Under a maximum **extra** replay charge $B$, a saved start $i$ covers $[i,j)$ exactly when $P_{j-1}-P_i\le B$. Its total replay charge is $\sum_{u=i}^{j-1}(P_u-P_i)$. A later record before a query always weakly improves its replay, so these edges describe all increasing lists without duplication. Minimize number of records first, then total charge. Going as far as possible attains the first minimum by interval containment. For the second, [suffix dynamic programming](fiftyfour/resume.py) takes the minimum over every endpoint that preserves the first minimum and counts all ties. Visit endpoints in decreasing order for rank and unrank. The order-statistic intervals are disjoint by their first endpoint.

The first four registers use mixed radices from the known maxima at the possible starts. The other six together have seven states. The later records take 20 bits plus the 12-bit address, against 89 plus 12 for a raw fixed-size integer address record. The largest integer **anywhere** in that block needs 94 bits. The [price table](../artifacts/campaign54/resume.json) keeps these boundaries distinct.

| Extra tests allowed | Records | Record bits | Greedy replay | Least replay | Paid installation | First profitable query count |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 3,969 | 127,008 | 0 | 0 | 56,152 | 7 |
| 16 | 866 | 27,712 | 29,122 | 27,871 | 62,478 | 7 |
| 64 | 270 | 8,640 | 120,426 | 116,751 | 82,467 | 10 |
| 256 | 70 | 2,240 | 505,771 | 501,960 | 164,884 | 19 |
| 1,024 | 18 | 576 | 1,994,038 | 1,924,210 | 483,249 | 57 |
| 4,096 | 5 | 160 | 7,673,263 | 6,889,438 | 1,569,382 | 216 |

The unindexed total is 35,764,475 prefix tests, given the block origin. Charge two prefix scans through the last possible start for training and emitting records, one prefix update per name, each endpoint comparison, each dynamic-program edge inspection and each record write. The public format includes the radices, budget and list length. A separate self-describing header could store the four radices in 20 bits, length in 12 and budget in 15. Query fees add all actual binary-search comparisons and a load. Use the first integer lifetime with strictly positive expected net saving for uniform independent queries. No timing equivalence between these charges and processor instructions is assumed. The indexed memory is persistent payload. The plan also uses linear tables in the number of starts plus the stored minimizing edges and exact counts, up to 230 bits here for the 16-test budget. At that budget 78,675,968 distinct lists tie even after both objectives. The [independent tests](../test_composition54_chronos.py) compare the recurrence with all literal lists on small populations.

A tree search can use the same test to price a reusable threshold for its actual lifetime. The small record index here is especially expensive to optimize. It can also check whether one adjustment releases several obligations. A valid separate lower bound can be much larger than its allowed marginal contribution to a combined bill.
