# One aggregate can retain all eight readings

[Forecast](fiftyeight/weightname.md) · [Earlier knot clock](campaign57_nivenclock.md) · [Tested weights](../artifacts/campaign58/weighted.json) · [Exclusion and optimum](../artifacts/campaign58/weightname.json) · [Direct labelled test](../artifacts/campaign58/lastbit.json) · [Independent checks](../test_composition58_walk.py)

There are two prices here. To distinguish two knots, a simple change of weights cuts a deadline from ten ticks to two. To preserve the **whole ordered vector** with one fixed product, the minimum weight sum is **21** with every address used and **17** with omissions allowed. The forecast of at most 18 with positive weights failed.

## Same receiver and calendar

Keep $n\in\{21,22\}$, primitive thirtieth root $\zeta$, and addresses
$U=(1,7,11,13,17,19,23,29)$. The receiver records, at a chosen tick $j$,
\[
 \prod_{a\in U}|\Phi_n(\zeta^{s+jga})|^{2w_a}.
\]
The starting position $s$ is arbitrary and the stride $g$ is a unit. Each remains fixed, but competing explanations can choose different ones. One aggregate is one report, even when weights repeat. Charge $\sum w_a$ taps and $\sum w_a-1$ binary product gates without sharing. Reuse of a physical input or a square could lower a different bill. All addresses move on the original clock.

No single tick can work with an unmarked origin. At any proposed date choose $s=0$ modulo each prime divisor of 30 **not** dividing $j$, and $s=1$ modulo every other prime divisor of 30. Every address is now primitive. The [original equality](lvii_pilot/niven_knots.md#a-different-failure-at-order-30) applies separately at each. This defeats even the full vector. Conversely the [direct scan](fiftyeight/weighted.py) in the real cyclotomic basis gives the following first possible dates at required report distances $h=1,2,3$, corresponding to no damage, one loss, or one arbitrary false report. At these earliest dates all preceding ticks are available. The table charges time, regardless of how many preceding readings are bought.

| Weights | Taps per report | First three deadlines | Minimum period distance |
|---|---:|---|---:|
| All one | 8 | 10, 25, 40 | 2 |
| First six only | 6 | 4, 5, 9 | 11 |
| All one, double address 1 | 9 | 2, 4, 5 | 19 |
| All one, double both 1 and 29 | 10 | 2, 3, 6 | 18 |
| All one, triple address 1 | 10 | 2, 5, 6 | 19 |
| Full vector, or either optimal encoding below | 8 raw, or 21 or 17 | 2, 3, 5 | 19 |

Eight raw entries require eight scalar reports if separately sent. Treating the vector as one potentially corrupted record is the comparison used for the last row. Any fixed positive power preserves all these equalities and differences because all entries are positive. Odd and even lifts can have different precision charges on the [operation walk](campaign58_walk.md). Neither that chart cost nor a finite precision guarantee is assumed here.

## A finite, exact encoder

There are 371 distinct labelled vectors over both targets, every start and every possible $jg\bmod30$. The following encoders are injective on all of them.
\[
      (1,1,1,1,9,3,4,1),\qquad (0,0,1,2,4,10,0,0).
\]
Their exponents belong to the eight addresses in the displayed order. This finite family has strong restrictions. Four selected entries can carry the full information. An unrestricted vector of eight positive reals has no such property.

**Lower certificate.** The [search](fiftyeight/weightname.py) enumerates all compositions of each smaller total into eight parts with the required lower bound. Keep the strictly least representative under multiplication by units. The population is invariant under that group and contains an orbit of size eight. Thus a weight fixed by a nonidentity element fails on that orbit. The exact product test uses integer coefficient vectors modulo $c^4+c^3-4c^2-4c+1$, $c=2\cos(2\pi/30)$.

A failed pair is useful beyond the particular weight. Form $Z$ with one row per distinct scalar and one column per address, subtracting its two occurrence indicators. For a failed weight $w$, let $h=Zw$. If $h=0$ eliminate all $w'$ with $Zw'=0$. Otherwise choose $h_j\ne0$ and eliminate all $w'$ satisfying
\[
               h_j Zw'=h (Zw')_j .
\]
Indeed the product ratio raised to $h_j$ is a power of the original ratio one. All values are strictly positive. This is a sufficient elimination rule and only removes proven collisions. The search ends each excluded total with no candidates left. It needs 163 and 238 learned conditions respectively through first success. The test verifies both encoders by expanding each product on the original population.

## A single bit by tick 16 for arbitrarily many laps

The immediate prediction was six compatible deadlines, since buying every tick was compulsory at each. The independent [labelled pass](fiftyeight/lastbit.py) extends this to all thresholds and finds the first incompatibility.

For a competing pair record a mask of the dates where the reports differ. By the cyclotomic action fix one stride to one, adjusting both origins. Discard masks containing another. The result is six masks. Two have weight 19,
\[
 A=247131054,\qquad B=903290229,
\]
bit zero denoting date one. Their union is every date. The other four have weights 25 or 26. The [full prefix table](../artifacts/campaign58/lastbit.json) gives the following exact rule. Write $h=19q+r$, $1\le r\le19$. The first deadline is $30q+t_r$, where
\[
  (t_1,\ldots,t_{19})=(2,3,5,6,8,9,11,12,14,17,18,19,21,23,24,25,27,29,30).
\]
At that date **every tick is compulsory** except when
\[
                       r\in\{10,11,13,14,15,17,18\}.
\]
In each exception exactly one report can be saved. Skip tick **16 of the first lap** in every such case.

To see this, at the end of the residual prefix $B$ has exactly $r$ hits. $A$ has $r$ plus the displayed exceptional indicator. One of these two masks is deficient just before the deadline. The four others already have at least $r$ hits. Whole laps add 19 to each of the tight masks and at least 25 to the others. Since $A\cup B$ covers the clock, no other savings are possible. Date 16 lies in $A$ and outside $B$. The remaining four masks tolerate its removal whenever required, including on the very first lap by the table.

Consequently, when a sender knows the final threshold, **one bit immediately before tick 16** is sufficient at all stopping distances. It is necessary by then. At $h=10$ the optimum skips one tick from $2,4,8,10,14,15,16$. At $h=12$ no skip is permitted. Waiting any longer makes the two optimum bills incompatible. Without any advance knowledge always buying attains every earliest date at worst excess one, which is sharp. The timing rule for the [other Niven clock](campaign58_walk.md) went the opposite way. Here the surplus of one tight mask tells us exactly when an early message is needed.
