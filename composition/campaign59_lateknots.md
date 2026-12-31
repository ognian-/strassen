# LIX · Removing a date can make the latest useful hint later

[Forecast](fiftynine/together.md) · [Clock](campaign58_weighted.md) · [Joint purchase](campaign59_together.md) · [Calculation](fiftynine/lateknots.py) · [Certificates](../artifacts/campaign59/lateknots.json) · [Independent replay](../test_composition59_together.py)

The hidden law here is the required stopping distance $h\ge1$. At each $h$ first minimize the finishing date and then the number of bought reports. Keep one calendar phase $d\in\{1,\ldots,30\}$ unavailable every lap. This is public before the walk. Phase zero below denotes no such deletion. Early stopping is allowed. All choices of whether to purchase through the actual end must agree with the informed optimum. A schedule for a later end may continue after an earlier client has stopped. A history price is the number of distinct prearranged sequences of buy or wait needed with an informed sender. For binary messages we ask how long the sender can postpone each bit when using the fewest fixed-length bits in the worst case.

## Exact prices

| Unavailable phase | Histories | First bit before | Second bit before |
|---|---:|---:|---:|
| 0, 3, 6, 9, 12, 18, 21, 24, 27, 29, 30 | 2 | 16 | — |
| 1 | 2 | 4 | — |
| 14, 15, 16 | 2 | 31 | — |
| 2 | 3 | 5 | 31 |
| 4 | 3 | 5 | 37 |
| 5 | 3 | 4 | 16 |
| 7 | 3 | 8 | 16 |
| 8 | 3 | 7 | 37 |
| 10 | 3 | 11 | 43 |
| 11 | 3 | 10 | 16 |
| 13, 17 | 3 | 15 | 16 |
| 19, 23 | 3 | 16 | 22 |
| 25 | 3 | 16 | 28 |
| 20, 22, 26, 28 | 4 | 16 | 16 |

Every missing phase lowers the period distance from 19 to 18. The rate alone predicts none of these differences. A missing phase at 14, 15 or 16 postpones the first choice to the **second lap**. Missing 20 forces both bits before tick 16 even though the first date made unavailable has yet to arrive.

## Why the schedule search becomes an order problem

Use the [six masks](campaign59_together.md#proof-by-the-physical-incidence-table) and write their first two as $A,B$. They cover the entire clock. At time $t$ let $f$ be the six hit counts if every available date is used. Put $h=\min f$. Keep the endpoints where $h$ has just increased. These are precisely the earliest deadlines.

Let $u=f_A-h,v=f_B-h$. At each endpoint one of these is zero. Skipping any common hit is impossible. One can skip exactly $u$ hits exclusive to $A$ and $v$ exclusive to $B$ in arbitrary positions. Indeed the four remaining counts tolerate the total $u+v$. The only exceptions are $d=1,2$ at date three. There the other eligible date and tick three are both indispensable for $h=1$ because no single report hits even the first four demands. Set $u=v=0$ at these exceptions. This gives the exact purchase minimum as the number of available dates minus $u+v$.

To check the counts indefinitely, take full prefix counts through 120 and period vector $D=f(30)$. For every $t$ from 60 through 90,
\[
                 \min f(t+30)=\min f(t)+\min D .
\]
This equality implies some minimal component already has minimal period growth, so it persists at every subsequent lap with the same phase. The first two growth rates are 18 or 19 and every other growth rate is at least 24. At each repeated endpoint $u,v$ grow by $D_A-\min D,D_B-\min D$, one of which is zero. Thus all the other slack checks persist. The [archive](../artifacts/campaign59/lateknots.json) lists every retained endpoint and the growth parameters.

Let $X,Y$ count available $A$-only and $B$-only dates. At each endpoint retain
\[
                        (u,v,X-u,Y-v).
\]
These are two skip counts and two kept counts. Two successively dated endpoints can share a history precisely when the later four counts dominate the earlier ones. Necessity follows from cumulative counts. For sufficiency, buy every common hit and distribute each new skip increment among the intervening exclusive dates of its own type. Any increasing chain works.

The records give both a covering by chains and an equally large antichain, with zero-based indices into the chronological rows. These certify the minimum even if a different placement of skips is tried. For the upper bound repeat each chain's endpoints in the third lap thereafter. Lap four checks membership and the join across the seam. The four coordinates increase by the same vector on every repetition of a given phase, so the join and the internal order persist. A chain with no more requests can stop.

## Which bits must arrive early?

Suppose the earlier endpoint of two demands needs $b$ more skips of a given type than the later one. Their schedules must already differ by the $b$-th from last available date of that type up to the earlier endpoint. Otherwise there are too few remaining chances to make up the difference. Every recorded incomparable pair admits this test. The earliest such obstruction proves the first-bit upper limit in the table.

For three histories there is a triple whose three pair tests have all fired by the stated second date. One bit is then insufficient. For four histories the antichain has one member that must differ from **each** of the other three by the first date. If only one bit had arrived by then, the others would all need the other value. The single remaining bit cannot separate their three incompatible continuations.

For example, omit 20. The four stopping distances $10,37,39,47$ end at ticks $17,62,64,76$. They require $(u,v)$ respectively $(1,0),(0,2),(0,1),(0,0)$. The last opportunity for the first skip is 16. The other three require no such skip, and their decreasing second counts preclude any later merging. This is an instance where merely knowing the width of the order leaves the timing of its binary code unspecified.

The upper schedules attain both dates at once. For three histories group the first chain alone, the other two together. For four group the first two and last two. Before the final split take a skip of a given type only when some deadline in the group would otherwise run out of places. More explicitly the cumulative minimum required by date $j$ for $A$-only skips is the largest of zero and
\[
             u(t)-\max(0,X(t)-X(j))
\]
over the assigned endpoints $t$, and likewise for $B$. After the split take each chain's necessary increments at their latest slots. The computation checks no common skip precedes the first bit and verifies all assigned deadlines against all six masks. Continuation from lap four is by the same relative chain increments, so no additional bits are needed. Finite termination follows from the stopping request. Silence before termination is part of the observed schedule.

## Reversing the origin test

For the first four minimal masks the two names have witnesses with **identical** origins $0,15,1,2$ respectively and both strides one. Every timing lower bound above and every joint price lower bound uses only these four. Their minimum alone gives the same deadlines, checked per phase and then by growth. Thus for a schedule committed before data, even an exact origin observation supplied to the decoder cannot improve these lower bounds in the worst case with unknown starts. An extra paid vulnerable chord brings no advantage here. Allowing the sender to route purchases after seeing the measured value would need a separate analysis. Prescribing a fixed start in advance would remove some of the pairs. A [missing physical input](campaign59_weights.md) produces a different law again, as does the [integrated receiver](campaign59_aperture.md).
