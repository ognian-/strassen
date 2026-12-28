# LVI · One damaged consultation on a causal window

[Protocol](fiftysix/reuse_plan.md) · [Window solver](fiftysix/causalcode.py) · [All codes and query minima](../artifacts/campaign56/causalcode.json) · [Walsh lower bounds](../artifacts/campaign56/causalprice.json) · [Paid branches](../artifacts/campaign56/causalbill.json) · [Independent transcript tests](../test_composition56_causal.py)

**On the full window, zero through seven advice bits require exactly 25, 19, 13, 8, 5, 3, 1 and 0 paid binary consultations respectively.** Each bit or consultation can be damaged, with one failure across the whole service. Repeating a consultation at the same cut is permitted. With distinct cuts even unlimited consultations require at least five bits. The ordinary counting bound misses three entries of this table. The first Walsh characters supply every missing lower bound.

## Recover a decision in time

Use the [13 physical workloads](campaign54_execution.md) with optimum dates $d=6,\ldots,18$. The supplied cut window $[l,h]$ lies in 6 through 17. A consultation at $j$ discloses whether $d\le j$. The physical frozen reading per row is 8 when true and 55 otherwise. At each date finish all questions at that cut before deciding whether to stop there. A question later than the required stopping date is useless. A second consultation costs another unit. The experiment permits an erroneous transmitted response, including when a previously issued response on the same cut was correct. Permanent corruption of a source would require a different model.

The [prefix check](fiftysix/causalbill.py) reconstructs all thirteen possible actions at **each** of the seven horizons 18 through 24, including pilots, service, training and the switch charge in the original objective. At every horizon the target date uniquely minimizes the service bill. The smallest gap to a wrong date is 2,305. Thus exact recovery gives a simultaneous prefix guarantee, independently of summing the seven bills. The new charges below count $n$ advice bits, the consultations and a change of date from 15. Any separate preview permit would add one. Keeping the original pilot charges is essential.

At a received advice word a candidate date is either **clean** (the word was sent exactly) or **spent** (it differs by one bit). Let $p$ be the number of candidates, $c$ the number clean. Each date has one assigned word, with sharing allowed. Any list of size zero or one requires no questions. For $p\ge2$,

$$
Q=p-1+c .
$$

This holds provided every candidate except the latest is a usable cut. Otherwise the task is impossible. Indeed the earliest date must be distinguished from every later date before that earliest action closes. Earlier cuts allow the adversary an uninformative truthful reply. The only possible informative question is at the earliest candidate itself. A reply retains matching dates in their respective classes, drops mismatching spent dates and moves mismatching clean dates to spent.

For a spent first date, a negative answer leaves the remaining list intact. A positive answer leaves the first date and all later clean dates, all now spent. For a clean first date, a negative answer instead retains the first date as spent too. A positive one retains it as clean alongside formerly clean later dates, now spent. Taking one plus the larger continuation cost gives the formula by induction on $p+c$, including a singleton continuation at zero. This also proves that asking at the first possible cut every time suffices. Under the distinct-cut restriction, a clean date cannot coexist with another candidate. The one available reply can be wrong for the clean date and consistent with the other, leaving the earliest decision unresolved.

## A sharper count from the first characters

For each advice word $w$ let $x_w$ be the number of assigned dates. The number of spent candidates at $w$ is $(Ax)_w$ where $A$ is adjacency of the binary $n$-cube. For a positive allowance $q$, the residual vector

$$
r=(q+1)\mathbf1-(2I+A)x
$$

must be nonnegative, by the formula above, including the trivial singleton cases. With $N$ dates its sum is $D=(q+1)2^n-(n+2)N$. For odd $N$, each first character $\chi_j(w)=(-1)^{w_j}$ has odd dot product with $x$. The eigenvalue of $A$ on this character is $n-2$. Therefore

$$
D\ \ge\ |\langle \chi_j,r\rangle|
=n|\langle \chi_j,x\rangle|\ \ge\ n .
$$

Equality $D=n>0$ would force every first character to be constant on the support of $r$, putting all the defect at a single word. Each entry is at most $q+1$. Thus equality is impossible if $q+1<n$. These arguments apply to any odd number of ordered targets in this model. At two and four bits for the present problem $D$ falls below $n$ at the counting bound. At five it is exactly five and each entry is at most three. The first characters rule out that apparent solution too.

| Bits | Count alone | Repeated cuts | Distinct cuts | Worst bill for the repeated-cut witness | Single-row / 64-row duplication |
|---:|---:|---:|---:|---:|---:|
| 0 | 25 | 25 | impossible | 26 | 1,376 / 88,001 |
| 1 | 19 | 19 | impossible | 21 | 1,047 / 66,882 |
| 2 | 12 | 13 | impossible | 16 | 718 / 45,763 |
| 3 | 8 | 8 | impossible | 12 | 444 / 28,164 |
| 4 | 4 | 5 | impossible | 10 | 280 / 17,605 |
| 5 | 2 | 3 | 4 | 9 | 171 / 10,566 |
| 6 | 1 | 1 | 1 | 8 | 62 / 3,527 |
| 7 | — | 0 | 0 | 8 | 8 / 8 |

The last two columns price witnesses attaining minimum question count. These are upper bounds for those alternative pricing questions. When the read is made physically, one answer can be reused at the actual stop. All earlier reads and all repetitions are charged at the true reading price. The duplicate-service bill can exceed the separation of 2,305. For this reason exact target recovery alone need not optimize a duplication bill.

Seven bits use the classical binary length-seven distance-three code, restricted to thirteen words. Up to six bits, a no-question code is impossible by disjoint radius-one balls. To see the five-bit lower bound with distinct cuts, occupied words must form an independent set, hence at most half the cube by matching along one coordinate. At five bits every independent set of thirteen vertices has one parity. Indeed take the smaller nonempty part of size $m\le6$. Its neighbours have cardinality at least $(5m)^2/(5m+2m(m-1))$ by Cauchy–Schwarz, since each pair shares at most two neighbours. The ceiling exceeds $m+3$ for all six values. The other part then has fewer than $13-m$ choices. On one parity the three unoccupied words miss at least one opposite vertex in their combined neighbourhoods, leaving five candidates there and forcing four questions.

## Every shorter window

Let $e=l-6$ be the number of dates too early, and $f=18-h$ the number too late. For every advice length the first $e$ dates need their own centres at distance at least three from all other assigned words. Likewise the final $f$ need mutual distance at least three. They may share receipts with middle dates. These are all the time restrictions, since they ensure that every candidate list has only usable nonfinal dates. For an empty window seven bits are necessary and sufficient.

For six bits the result is particularly simple.

| Early dates | Final dates | Repeated minimum | Distinct minimum |
|---:|---:|---:|---:|
| 0 or 1 | $e+f\le8$ | 1 | 1 |
| 2 or 3 | $e+f\le7$ | 2 | 2 |
| 2 or 3 | $e+f=8$ | 2 | impossible |
| 4 or 5 | $e+f\le8$ | 3 | impossible |
| 6 | 1 or 2 | 7 | impossible |
| 7 | 1 | 11 | impossible |

Above eight isolated early and final centres it is impossible even with repetitions. Extending those words by their parity gives length seven and distance four. Comparing total pair distances with $7k^2/4$ on $k$ words gives $2k(k-1)\le7k^2/4$ and $k\le8$. The same argument for lengths through five gives bounds 1,1,1,2,2,4. The [LV isolated-centre calculation](campaign55_windows.md) is replayed for the one-question impossibility with two early dates. With centres at distance 3,4,5,6 the maxima of further centres are 8,10,6,10. Eleven would be necessary.

For the other finite bounds encode nonnegative occupancies in unary with total 13. Mark the required early and final centres and impose their distance conditions. Translate a first such centre to zero and permute the coordinates of a second to its initial segment of ones. For repeated reads impose the nonnegative defect at every word. For distinct reads require an independent support of singletons and at most $q+1$ occupied neighbours at each vertex. Solve in increasing $q$ by exact cardinality satisfiability, retaining every first feasible code. The [independent transcript tests](../test_composition56_causal.py) recompute candidate sets from the full observed history on every branch. Negative results outside the mathematical bounds use the finite solver. The displayed full-window repeated minima have an analytic lower proof independent of it.

For comparison the [undamaged one-question controls](campaign55_windows.md) with two letters have optimal free losses 37,408 in advance and 56,112 at the current cut. With seven letters exact current recovery first occurs at width six and is guaranteed at every location by width eleven. Those letters name actions directly. In the new setting a shared damaged receipt can need several consultations even though a single question maintains exact service under six-bit advice on the full window.

## A real threshold crossing and its reversal

[All new streams](../artifacts/campaign56/causalwork.json) · [Verified service construction](fiftysix/causalwork.py)

The five new 24-stream launches made one comparison, on seed 111,163 at position eleven, with margin $-269$. None exercised the stop. The last-disagreement rule saved 2,128 against date fifteen with maximum excess two. The supplied window comparison saved 2,127 and also peaked at two. Paying to run both services cut the saving to 195 with maximum excess 1,934. Seed 66,376 still has a margin of 60 and continues.

The separately registered intervention uses 11,640 distinct physical input rows in the new batches, reusing the same paid prefixes across alternatives. At position eleven compare all 15 possible pilot compositions and 131 different service compositions, with four physical suffixes. Two pilots call for the observation. They have costs 82 versus 104 and 79 versus 104. If a batch of 64 has $x$ late and $y$ shifted rows, the rest ordinary, its margin is $1152-47x-25y$. The nearest lower attainable margin to 601 is 598. At $(8,7)$ the margin is exactly 601, and the decision changes from date 18 to date 11.

Each triggering pilot exercises the stop on 35 service compositions per suffix. On ordinary continuations, including those returning to late after position 16, every stop improves the service total. On entirely shifted or immediately late continuations every stop hurts. At exactly 601, a supplied comparison saves 10,330 on an ordinary continuation and costs 198,214 more on a late one. The duplicate-service amounts are a saving of 8,667 and a loss of 199,877. A common current measurement fails to identify the profitable continuation even at the exact advertised threshold.

The exchange experiment has another way to pay for a questionable reply, by switching to a different address on its reported side. Here a strictly increasing time order forbids that remedy at a closing date. In reverse, allowing new replies at the same cut collapses the obstruction at six bits and $e+f=8$ with two early dates. Any purported transfer to exchange must therefore specify whether failure attaches to a response or permanently to an address.
