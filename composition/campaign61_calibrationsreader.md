# LXI · One spare call attains the second-subtree constant

[Forecast](sixtyone/calibrations.md#before-checking-the-independent-formal-chart-and-five-loss-reserve) · [Reader](sixtyone/calibrationsreader.py) · [Faults](../artifacts/campaign61/calibrationsreader.json) · [Independent checks](../test_composition61_calibrationsreader.py)

For either of [the prefix masks 6650 and 7164](campaign56_roundlimit.md), at $2h+7$ replies and up to one flipped or invalid reply, the least worst number of batches satisfies
$$
 \boxed{R(h)=\frac{2h}5+\frac{\sqrt{8h}}5+O(\log(h+2)).}
$$
In particular the [LIX second-subtree bound](campaign59_branchprice.md#recover-a-full-prefix-before-each-new-parity) has the sharp coefficient. Its displayed quadratic inequality with $b=0$ gives the lower bound with bounded error. The same coefficient still holds if allowing the stated $o(\sqrt h/\log h)$ adaptive affine calls, with remainder $o(\sqrt h)$ in that version. Our construction uses none. The [previous upper](campaign60_calibrationsreserve.md#a-cheaper-rollback-brings-the-coefficient-below-one) had $\sqrt{24}/5$.

The reverse test explains why a third surviving subtree cannot raise the coefficient. At the critical moment the reader can *force* a decision between two effects. A positive in the next two positions resolves the old ambiguity for one unit of slack. Three proposed letters save three units. That saving pays for the worst chain needed when all the spare calls have been used.

## The skew batch

Use the [previous meaning of pending](campaign60_calibrationsreserve.md#a-reserve-spent-at-the-remaining-depth). At tentative length $t$ after $q$ calls put $s=2t-q$, with $d$ pending letters. This suffix consists of the most recent unconfirmed one and trailing zeros, or only pending zeros. A batch advancing $l$ letters on $k$ calls is charged $5+k-4l$ in units of one fifth of a round, after removing the change in reserve. Indeed cumulative charge is $5r-2t-s$ after $r$ rounds.

When just **one to four** spare calls $s-d$ remain, ask for membership of the following four continuations after the tentative prefix. Every one ends in 1. Accept exactly the rows shown.

| Advance | 1 | 01 | 001 | 11 | Charge | Change in $s$ |
|---|---:|---:|---:|---:|---:|---:|
| 10 | 1 | 0 | 0 | 0 | 1 | 0 |
| 11 | 1 | 0 | 0 | 1 | 1 | 0 |
| 01 | 0 | 1 | 0 | 0 | 1 | 0 |
| 001 | 0 | 0 | 1 | 0 | −3 | 2 |
| 000 | 0 | 0 | 0 | 0 | −3 | 2 |

On the all-negative row $d$ rises by three, so the gap falls by exactly **one**. A full two-level search also consumes one unit there but buys two letters at charge zero. A zero chain of length two can be used without any spare calls but the first-position positive charges three. This table is the missing middle choice. The last query 11 supplies the second letter even if the first is positive.

## Complete reader

Recompute $m=h-t$, $b(m)=\sqrt{m/2}$ and $B=\max(6,\lceil b(m)\rceil)$ after each step. Fix the partial-check length $L=64$. Begin at $s=d=0$.

1. With $m<L+6$ check the pending tests oldest first in chunks of at most $L$, then take paired individual tests for all remaining letters. In the main loop, if $d\ge B+L$, check the oldest $L$ pending tests. Agreement reduces both $d,s$ by the checked count. Reset the zero chain after a check.
2. While $s<B$ use the old bootstrap. Take singles to reach $s=2$, then full depth two if $d<s$ and a zero chain of length two at equality.
3. For $s\ge B$ and $d\le s-5$, take full depth two at $s=B$, full depth three otherwise. For $s-4\le d<s$ use the table. At $d=s$ take zero chains in sizes $2,3,6,6,\ldots$, resetting on any positive or on leaving this mode.

Full depths use all one-child cylinders down to that depth and require the complete pattern. A zero chain of length $k$ tests $0^{j-1}1$ for $1\le j\le k$. Accept $k$ zeros or advance $j$ letters through its unique positive. The old verification rule carries over. Each advanced bit has its direct one-child question. After a genuinely false bit, a later truthful positive along the proposed path is impossible. A positive within any accepted batch certifies all preceding letters, since if it was itself the fault its earlier direct replies were true. If an earlier position of that batch is wrong, a truthful later positive contradicts the wrong position. A second agreement in verification certifies the repeated positions starting at the first pending letter. Obligations after the prefix still use four truthful or seven protected suffix calls.

The invariant $d\le s$ holds throughout. A full three-level negative consumes four units of gap and cannot reach equality from gap five. A full two-level negative consumes one. A positive in either leaves $d\le3$. During bootstrap even a full two-level positive leaves $s\ge3$. At a chain positive in position $j$, the change in $s$ is $2j-k$. Prior all-negative batches in that chain have supplied at least $k-2$. Thus $s\ge B$ persists after bootstrap, also across agreeing partial checks since $s\ge d\ge B+L$ before one.

An invalid or impossible main reply spends the fault and leaves the prior prefix correct. Indeed the only possible pattern on an already false prefix with the fault spent is all negatives. The rejected batch cost at most $s+1$, so allow one truthful single and complete as below. On disagreement when checking $g$ tests restart truthfully at $t-d$ with $m'=m+d$ letters left. The calls to save relative to twice this length are
$$
                         k=\max(0,2d-s+g).
$$
Here $k\le d+g\le m'$ since at least $L$ letters remain after the last advancing batch before checks. For any positive deficit $k$ use $\min(k,m'-k)$ truthful depth-two batches and the remaining savings as singles. Both save one call apiece. Fill remaining letters by depth pairs $2,3$, then bounded singles. This also applies to the single saving after a rejected batch. A disagreement on a final paired question uses truthful singles from there. A last paired disagreement can therefore cost one excess prefix call since the current bit is asked once more. On any detected fault the four truthful suffix calls free three of the original seven, covering this excess.


## Accounting for checks at fixed length

The following estimates are uniform on the accepted path until the fault is detected, including a plausible but false suffix.

* Bootstrap costs $O(\log(h+2))$ adjusted charge. Full depths charge zero. A two-question chain proposing two letters charges $-1$. A first-position positive charges three but resets $d=1$ while keeping $s$. To return to equality during bootstrap at least $s-1$ full-level steps must intervene and increase $s$ by at least that much.
* The raw chains of sizes $2,3,6,\ldots$ ending at the first positive have total charge at most $3,3,2,\ldots$ respectively. Indeed negative batches charge $5-3k$ and a positive charges at most $1+k$. Each further negative six saves thirteen. Each negative skew batch saves three, including the last one before entry into a raw chain. A full batch in the main loop cannot reach equality, so a raw chain begun without a preceding negative skew batch must follow bootstrap or a check.
* At large $m$ one always has $s\le B+74$. Bootstrap exits within two of $B$. Before any skew or chain step $s\le d+4<B+L+4$, and the step gains at most six. The ceiling falls by at most one over six advances. Full depth three lowers $s$ by one, depth two starts at equality with $B$ and gains one, and an agreeing check lowers $s$. These bounds prove the estimate by induction. All changes on the bounded final interval cost $O(1)$.

We spell out why a successful partial check pays for itself even if followed by a fresh raw chain. Consider a large remaining length and a check trigger $d\ge B+64$. Look back over the last $B/2$ advances, rounding out to whole batches. No positive can intervene. The ceiling changes by at most one. After the last bootstrap or check reset within this period the reserve was at most $B+11$, and full depths thereafter keep it within that bound. With no reset, if all those steps were full depths, either they would enter depth two near $B$, or they would lower reserve by at least $B/6-O(1)$ from at most $B+75$. Both preclude the trigger. Once a negative skew or chain starts there is no return to full depths before a reset. Thus the check is preceded by an uninterrupted stretch of negatives in these modes.

At the start of this stretch $d\ge s-4\ge B_{\rm start}-4$. The **same** look back there over $B_{\rm start}/2$ advances rules out a large starting reserve. No positive could intervene. After any last bootstrap or check reset in the period the bound $B_{\rm start}+11$ holds, and with no reset the preceding steps are full depths and give the same bound. The stretch has length at most the final $d\le B+74$, hence $B_{\rm start}\le B+1$ for large $m$. It supplies at least $64-12$ negative advances. At most four skew negatives and the first two chain sizes consume $12+5$ of these. The remainder supplies at least $35\cdot13/6>72$ savings. This pays $5+64$ for the check and three to cover a fresh raw-chain positive afterwards. No other charge claims any of these same advances. A failed check is billed separately. All assertions using large $m$ are independent of $h$ since $B\sim\sqrt{m/2}$.

## Sharp coefficient and late disagreement

Apart from the initial and bounded charges, only a two-letter positive in the skew batch can cost a unit. Before each such advance the $d\ge B-4$ pending letters are settled by that positive. Their address intervals are disjoint, including across agreeing checks. Even if a fault is later discovered, only the last pending suffix can require rollback. Charging the unit back over these addresses bounds total charge before cleanup by
$$
          \int_m^h\frac{du}{b(u)}+O(\log(h+2)).
$$
Indeed the $d\le B+74$ earlier addresses have $b(u)\le b(m)+O(1)$ at the moment of settlement. The difference from $1/(B-4)$ costs $O(1/u)$ per address for large $u$.

For a failed check at large remaining length $m$, $k=O(\sqrt m)$ so each call saving can be a truthful depth-two batch. Its *unadjusted* cost above two fifths per letter is one fifth. Restoring reserve potential, the round for the check, rollback and the truthful savings add at most
$$
                      s+5+2d+k\le 4b(m)+O(1)
$$
in fifths. If $k>0$ the expression is exactly $5+4d+g$ and $g\le64$. Rejection of a main batch adds only $s+O(1)$ in fifths. The no-fault path and paired ending have bounded terminal reserve and cost. Since $4b'(u)=1/b(u)$, adding the integral gives $4b(h)+O(\log(h+2))$ fifths on **every** path. This proves the claimed upper bound.

The replay checks 4,068 single flips and the same number of invalid readings, including skew, partial and final checks on the short probes. A separate intervention at $h=8,192$ advances by 01 at skew batches until three quarters of the length and then takes zeros. The first partial trigger is $t=6,238$, $s=d=97$ after 12,379 calls. Change the oldest pending letter and suppress that change on its first direct test at zero-based address 12,248. The whole transcript through that trigger stays in place. The failed 64-test check now requires saving $161$ calls on $2,051$ letters. The repair completes in 3,371 prefix rounds and 16,380 prefix calls including the failed test. The archive includes the no-disagreement control and the earlier and later stopping controls. The finite counts illustrate the mechanism. They do not predict finite optimality.

**Return to the lower bound.** An extra branch can affect the price of confirming specific letters. It cannot raise the square-root coefficient in this contract. The gap yet to probe is the logarithmic remainder. In a long series of skew positives the exact gap before each skew step ranges from one to four. Its drift, and the initial positive resets in bootstrap, are now visible candidates for an additive correction. Conversely test a model in which 11 is unavailable from a changing subset of prefixes. The two-level signed response is the first place the construction needs that precise purchase.
