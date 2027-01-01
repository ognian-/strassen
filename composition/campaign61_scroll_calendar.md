# Buying physical shifts before the target is disclosed

[Results](campaign61_scroll.md) · [Integral vector and two recipes](campaign61_scroll_lattice.md) · [Cycle enumeration](sixtyone/scroll_calendar.py) · [Witnesses and deadlines](../artifacts/campaign61/scroll_calendar.json)

Buy addresses $j\in\mathbb Z/33$ of **one** signed family of primitive scroll lifts. Coefficients on the purchased addresses can be chosen after an intervention, including a target announcement. A distinct address costs one irrespective of coefficient size. This is a question about supports of linear combinations. The [section degree](campaign61_scroll_support.md) and the [observed intersection measurements](campaign61_scroll_contacts.md) are different prices.

## The same legal zero sets on the polygon and on the surface

Label edge $j$ of $K_{3,11}$ by $(j\bmod3,j\bmod11)$. Integral linear combinations with coefficients $f_j$ and $f'_j$ give the same primitive class exactly when
\[
 f'_j-f_j=R_{j\bmod3}+C_{j\bmod11}
\]
for integer row and column constants. Indeed $\sum f_j\xi^j$ determines the class since $u_\epsilon\ne0$. All row and column additions vanish and have rank $3+11-1=13$, the rational kernel dimension. For an integral difference in this kernel choose the potentials integrally by fixing one row constant zero and propagating along a spanning tree. The same proof works with rational coefficients.

If edge $j$ is unbought, make its corrected coefficient zero. This can be done simultaneously exactly when the alternating sum on every cycle of the unbought graph vanishes for the requested list. For universal production in the **one-family lattice**, the unbought graph must be a forest. One alternating unit assignment witnesses failure on any residual cycle. In the converse measurement model the orthogonal complement to row and column additions consists of arrays with zero row and column sums. A nonzero such array supported on the missing edges exists exactly when there is a cycle. Thus the same obstructions transfer to [integrated readings](campaign61_orbit_lattice.md).

Return to a marked first-return polygon by sending $j$ to $(\xi^{jt})_{t\in(\mathbb Z/33)^\times}$. These are the conjugates of the same column, so the exact zero-set rule and deadlines carry over to rational sums of the marked positions. If the twenty observations are added before any future request the character sum is
\[
 (3[3\mid j]-1)(11[11\mid j]-1).
\]
There are only four values, with $j=1,2$ already indistinguishable. At a fixed marked frequency $t=1$ the two positions differ. Summation loses the calendar even before taking magnitudes or logarithms.

## Chronological and freely chosen addresses

All simple cycles are the $3\binom{11}2=165$ rectangles and $11\cdot10\cdot9=990$ six-cycles. A purchase resists $e$ erasures exactly when every cycle has at least $e+1$ purchased edges. The [full prefix test](../artifacts/campaign61/scroll_calendar.json) gives the chronological costs. The free order column is the independent comparison with the orbit work.

| Erasures after purchase | Any addresses | Prefix starting at 0 |
|---:|---:|---:|
| 0 |20|20|
| 1 |21|22|
| 2 |32|32|
| 3 |33|33|

For one erasure the 21-purchase design has missing edges the two disjoint stars of sizes ten and two. Every cycle uses at least two more edges. The first 21 consecutive addresses still meet the cycle $(12,23,32,21)$ only once. The earlier guess of 30 for two erasures failed. Two missing edges always fit in a common rectangle, leaving at most two purchased corners. Four or more erasures cannot be resisted on a single copy of each address. These deadlines are unchanged by translating the start.

## A target with a cheaper program and a costly continuation

For the specific class $v=1$ the alternating sums of the [two initial recipes](../artifacts/campaign61/scroll_normal.json) each vanish on **no** rectangle and exactly 35 six-cycles. The first recipe already uses 19 out of the first twenty positions. The second uses all twenty. The 33-address freedom gives 19 as the exact minimum for both.

To prove optimality take a maximal set of zero coefficients. It must connect all vertices, since the free potential of one component could otherwise add a zero on a joining edge. A forest has at most 13 edges. A six-cycle uses all three row vertices, with each pair already sharing one incident column. Each other column can attach by at most one edge, since otherwise a zero rectangle appears. None of the cycle's own columns can have a third zero for the same reason. Thus at most $6+8=14$ zeros are possible. Conversely, use any balanced six-cycle and attach one edge in every other column. Each of the resulting $35\cdot3^8=229\,635$ choices gives a different minimum schedule with unique coefficients. There is no improvement from rational reassignment.

If only the uncorrected surfaces $T_\epsilon$ may be purchased, with no separate ambient section, the coefficient sum must vanish. Given a balanced cycle fix the three row constants, normalizing the first to zero. At each column the three adjusted values $f_j+R_{j\bmod3}$ give the possible constants to subtract so at least one entry vanishes. On cycle columns insist on both mandated zeros. Subtracting $c$ changes the total at that column to the sum of the three values minus $3c$. The [integer recurrence](sixtyone/scroll_calendar.py) accumulates this one-dimensional sum with multiplicities. At zero **2051** choices remain in each family, so 19 still suffice. The witnesses have zero sum and are checked in $E$.

Now disclose a second target $\xi^k$, while retaining every previous purchase. In the primitive model a common support of size 19 requires a six-cycle balanced for both lists. Conversely any such cycle, with any eight single attachments, suffices. For $k=1$ the overlap is empty. The optimum is 20 and every initial 19 can be extended by one, breaking the sole cycle of missing edges. The prediction that this first continuation forces regret was false.

For $k=3$ there are **eight** common cycles. Now the optimum with redesign is 19, but a minimum purchase based on any of the remaining 27 cycle types needs a twentieth address. Both families give this result. The [witness arrays](../artifacts/campaign61/scroll_calendar.json) include one successful and one unsuccessful initial choice per family and every overlap count. This is a geometric instance of the timing distinction in [the context protocol](context/README.md). Identical present cost and exact present recovery can give different continuation costs. This last comparison allows the ambient correction separately.
