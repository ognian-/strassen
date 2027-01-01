# Lost disclosures at an irreversible dispatch

[Forecast](sixtyone/calibrations.md) · [Earlier histories and strip proofs](campaign60_calibrationsphase.md) · [Checks](../test_composition61_calibrationsmoves.py)

## One cut through the clock

[Calculation](sixtyone/calibrationsclock.py) · [Every dispatch budget](../artifacts/campaign61/calibrationsclock.json) · [Underlying continuous bounds](campaign60_calibrationsphase.md#a-moving-clock-loses-duration-before-losing-a-quote)

Keep the 134 physical jobs. Reading 8 has allowance $a$ on the closed interval $[5\cdot10^{-8},10^{-7}]$, 12 has allowance between $.003$ and $.0038$, 20 has $.264$ and other readings have $10^{-11}$. For a named pair let $d$ bound separation of the two errors in units of their own allowances. At zero errors share a displacement, at two they may vary independently. Let $T_N(d)$ denote the earlier measure in $a$ of service with a **single** quote, at fixed denominator cap $N$. Strict comparison at a tie is retained, including the earlier convention for a clipped upper endpoint.

**For any exogenous job profile $(d_j)$ the duration is exactly**
\[
 T_N\left(\max_{j\in E}d_j\right),\qquad
 E=\{1,3,6,10,42,60,64,68,72\}.
\]
It suffices that each job can realize the allowed errors of its named pair. Different adverse comparisons need not be attained together. The common quote must pass all of them. The [uncoupled shield](campaign58_calibrations.md#one-sign-can-make-thousands-of-quotes-silent) covers the whole box. Extract $E$ by matching the first twenty physical columns of job 1. These jobs all have the same early guard. The adverse pair 8,10 is attainable with common displacements, as are both late contacts on job 18. For 8,9 the [strict derivative inequality](campaign59_cohort.md#an-exact-interval-between-common-and-opposed-errors), rechecked here on the full slab, makes $(-1,d_j-1)$ critical. The row-10 wall already wins up through $d_j=1$. The tightest row-9 guard comes from whichever early job allows the largest separation. All early guards for a disclosed late pair are unchanged. These observations give both sufficiency and the indicated adverse witnesses on the same closed domain. They apply even to errors constant within a segment, given the same single-job marginal possibilities. A simultaneous sign reversal preserving equality within each pair also leaves the common result unchanged.

For an actual change strictly between the early and late groups, use the early law alone. My prediction of a loss before the quote changes is true when the change reaches the early group and passes the first shortening near $1.34392018$. Changing the late law alone costs nothing. For a cut after $t$ dispatches in the original order, common followed by independent keeps the common duration iff $t>72$. Independent followed by common does so iff $t\le1$. With hidden adversarial orientation the order-independent guarantee remains the independent value for any fixed cut.

| $N$ | Common then independent between groups | Intermediate early $7/4$ | Independent then common between groups |
|---:|---:|---:|---:|
|473859|2.2628267470|0.8627014508|0.6145319080|
|532468|1.7798137522|0.6487637632|0.4709751428|
|532469|1.7798137522|0.6487637632|0.4709751428|

Units are $10^{-8}$. The archives combine the [directed length bounds](../artifacts/campaign60/calibrationsclock.json) at scale $10^{42}$, with counts and closed-end counts retained separately. The independent column has 314, 242, 242 intervals and the common column has 2807, 2742, 2742.

### When does the job order have to be bought?

As a separate controlled test allow physical reordering and evaluate the mean silent duration over the 135 possible cuts, including both constant laws. This scores the duration for each realized profile. No buyer can average over a hidden adversarial choice to certify one quote. Allow disclosure of orientation after $t$ jobs are placed irreversibly and before placing the rest. The cut remains independent and unknown while ordering. A good cut means every member of $E$ gets the common law. With the original order there are 62 good cuts forward and two backward. The optimal guaranteed counts, against an orientation fixed before the scheduler's private coin, are
\[
  U(t)=\max(126-t,63),\quad
  V(t)=126-\frac{125r}{125+r},\qquad r=\min(t,125)
\]
for a deterministic and randomized schedule respectively. Multiply $T_N(0)-T_N(2)$ by the count divided by 135 and add $T_N(2)$. In particular one irreversible dispatch costs one favorable cut deterministically, even when it carries no critical measurement.

For an order with first and last critical indices $l,r'$ numbered from zero the pair of counts is $(134-r',l+1)$ and its sum at most 127. With no critical job in the fixed prefix, available only up to $t=125$, the two completions attain $(126-t,126)$ by moving all nine critical jobs to the start or end of the remaining list. With at least one critical job already present and some still to come, if $j$ are in the prefix the best first critical index is at most $t-j$ and the best last index at least $t+8-j$, even with separate completions. Their sum of good counts is again at most 127, also immediate if all nine are placed. A block beginning at 62 attains a minimum of 63. This proves the deterministic law. Up to 125 the upper convex boundary needed to balance the two coordinates is supported by $(126,1)$ and $(126-t,126)$. Put the critical jobs first with probability $t/(125+t)$ and otherwise use the empty critical prefix strategy. After 125, mix two centered orders to attain $127/2$. This proves the second law, with an explicit convention about when randomization is exposed.

## One of two bank bookings can fail

[Full population test](sixtyone/calibrationsphase.py) · [Book indices, costs and masks](../artifacts/campaign61/calibrationsphase.json) · [Earlier aggregation](campaign59_cohort.md#aggregate-deadlines-at-arbitrary-population-size)

Retain one pair of installed prefix books and the bank common to all $h$ jobs. Use distinct booked observation gaps $1\le j<k\le h$ measured in dispatched first questions. An adversary can withdraw one booking after the first dispatch. No replacement booking or book change is allowed. Learn the failure at the first missed booking, receive the sign at the first remaining one. All replies and later first questions may refit after sign disclosure. Delay to $h$ is the reliable final-announcement control. Use the same peak cap $P$ and total objective as before.

Two distinct questions have different answers.

* **Minimize the guaranteed worst bill.** Withdrawal of the first observation forces the known-$k$ optimum. Following a known-$k$ policy by ignoring any early sign realizes it. This argument only needs that one can ignore the information, including if the second announcement itself is lost. For the twelve late cases the [two-line law](campaign60_calibrationsphase.md#a-closed-form-for-the-twelve) therefore holds with $j$ replaced by $k$. A retry at the next gap retains the strictly cheaper second line exactly when it was strictly cheaper and $j+1\le h-d$ for $d=20h-P$. In particular even with a retry the early 16,117 on index 79 is attainable at $h=13,P=259$ through first booking 11. Booking 12 with the same retry pays 16,127 in the worst case.
* **Attain each history's own optimum.** For the 830 stable installations the [linear and strip certificates](campaign60_calibrationsphase.md#certificates-for-every-population) already produce a fully delayed policy for every attainable cap and early optimum. It works at every booking. On each of the 106 other cases rebuild all 39 pairs of books, retaining the actual common root labels separately. The two bank lists have exactly **one** jointly available first question on each pair of books. This comes from intersecting the feasible root lists before optimizing cost. Thus fixing the books suffices for the unanswered first $j$ questions to agree. On either history the later actions in an optimal policy for those books can still be taken. Revealing the failure immediately after dispatch one would make no difference here.

For fixed books $B$, let $F_B(i,P)$ be the minimum cost at first received sign $i$ and $m_i$ the optimum over books. At any cap feasible on both histories the exact smallest worst excess is
\[
  \min_B\max\{F_B(j,P)-m_j,\ F_B(k,P)-m_k\}.
\]
An empty intersection of minimizing books makes this strictly positive. To compute $F_B$, sum $i$ triples from the delayed list and $h-i$ from the early list. Keep the two bank peaks separate until after aggregation. Discard triples dominated on all three coordinates at each addition. Charge the largest peak and sweep every breakpoint over all books and dates. Between breakpoints costs and attainability are constant. The archive's `split` and `worst` witnesses store cap, two dates, two optima, regret, zero-based book index, two attained costs and the two masks of minimizing books. The `ends` field tests dates 1 and $h$.

| Jobs | Some feasible dates lost by waiting | Price change on feasible dates | Incompatible optima | Of these with zero old total regret |
|---:|---:|---:|---:|---:|
|2|12|93|37|16|
|3 or 4|12|93|49|16|
|5|12|97|53|20|
|6|12|97|55|20|
|7|12|97|57|20|
|8 through 12|12|99|59|22|
|13|12|105|65|28|

Counts are installations among 936, with a possibly different cap in each column. At index 15, two jobs and cap 39 give optima 2669 and 2691 on different books. The best common purchase costs 2669 and 2696. Total-only regret was zero there. At index 79 the 13-job optima in the earlier example require different books and cost ten extra on the earlier branch if the last booking is indispensable. The largest two-date excess through 13 jobs at population 13 is 436 at index 726, cap 259. No test through 13 exhibited pairwise agreement without a common optimum over all feasible dates. In fact whenever the feasible dates lacked a common minimizing book, their two extremes already disagreed. This stronger finding remains a finite test.

### A last change at 62 on totals alone

For fixed books let $x,y$ be the one-job total minima early and delayed. The total at date $j$ is $(h-j)x+jy$. The excess over its optimized value is convex on the date interval, so endpoints still control all hidden-date regret. Removing date zero changes one endpoint to date one. Put $b=\min y$ and $a=\min_{y=b}x$. A common optimum for all positive dates must attain $b$ at the final date. Among these the pair $(a,b)$ minimizes every earlier price. It works iff
\[
    (h-1)(a-x)\le y-b
\]
for every competitor. The first incompatible population is thus $2+\min_{x<a}\lfloor(y-b)/(a-x)\rfloor$, infinite for an empty minimum. Actual first differences occur at 2, 3, 5, 6, 7 and **62** on 15, 12, 2, 2, 2 and 4 installations, respectively. All other 899 tolerate every population. For example index 351 has pairs $(1551,1612)$ and $(1552,1552)$. Their first-date totals tie at 61 jobs. Only the first wins there at 62 jobs, while only the second wins at the final date.

**Return.** The clock's first irreversible action can cost a cut even when that job has no early wall. In the bank population an action shared across histories shifts the total-only decision boundary as far as 62 jobs. Test whether the two-extreme-book property still holds at 62 with peak limits restored, then allow an alternative first root with identical one-date totals. In reverse make the clock respond on the initial prefix, so an uncovered early job can signal a change before all remaining jobs are bought.
