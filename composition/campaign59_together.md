# LIX · When two angular experiments share one transmitter

[Predictions](fiftynine/together.md) · [Operation receiver](campaign57_nivenwalk.md) · [Weighted knot receiver](campaign58_weighted.md) · [Joint schedules](fiftynine/together.py) · [Evidence](../artifacts/campaign59/together.json) · [Timing](fiftynine/clienttime.py) · [Evidence](../artifacts/campaign59/clienttime.json) · [Tests](../test_composition59_together.py)

## What changes when the calendars meet?

Keep two independent subjects. On the 24-clock we require the point up to reflection, the transported binary action, or both. On the 30-clock we require the name 21 versus 22 from the installed labelled knot measurements. Each candidate uses its own unknown translate and unit stride. Use the fixed 17-tap product, one report, 16 ordinary product gates. The 21-tap encoding and the full vector have the same distance tests. No free origin, time reset or second sender is allowed. At each positive tick buy at most **one** report on the two clocks combined. A slot of one instrument cannot double as an observation of the other.

Require both requested answers with at most $L$ erased and $E$ arbitrary false reports at unknown values, with erasure locations revealed. Put $h=1+L+2E\ge2$. The distance requirement is $h$ separately on each task. Necessity follows by fixing the other subject and sufficiency because disjoint reports cannot decrease distance. All plans here are made before readings, with the option to disclose the client identity later. Fix the old common horizon $T=6h-3$ for attaining the separate Niven price minima. There may be earlier feasible horizons if simultaneous optimality on the three Niven clients is dropped.

The two prices are Niven precision levels and the total number $K$ of knot reports. Put $s=\lfloor h/2\rfloor,r=h-s$. The [earlier exact chart](campaign57_nivenwalk.md#physical-receiver) gives the following cost triple for positive multiplicity with two-adic valuation $e$.
\[
        (a,b,c)=(2,3,4)\text{ for }e=0,\qquad
        (a,b,c)=(e+3,e+3,e+4)\text{ otherwise}.
\]
In particular $\max(a,b)<c<a+b$. Define
\[
  z=2h-K,\quad y=(2z-h)_+,\qquad K_0=\lceil4h/3\rceil .
\]

**Joint theorem.** Every client requires at least $K_0$ knot reports. The following are the exact minima with a knot allowance $K$ from $K_0$ through the last column. A larger allowance gives the same price as the last column.

| Niven answer | Earlier separate price | Exact addition | Last useful $K$ |
|---|---:|---:|---:|
| Point | $r(a+b)+sc$ | 0 | $K_0$ |
| Action | $2hc$ | $y(a+b-c)+(c-a)[z+y=h]$ | $2h-s$ |
| Both | $r(a+b)+(s+h)c$ | $(c-a)(z-s+1)_+$ | $2h-\max(1,s-1)$ |

At $h=2,3$ the both-client addition stays **positive** for every allowance. The minimum uses every odd tick on the separate board. The 30-clock then lacks just one usable date for an indispensable distinction. Moving a report to even time costs two levels on odd multiplicities and one on even multiplicities. At larger $h$ the premium eventually vanishes. At the left boundary the action surcharge includes a different term exactly when $3\mid h$. Thus the information about the competing client needed for a price prediction includes the *type of spare time*, even with a common erasure rule and public starting clocks.

## Proof by the physical incidence table

The operation chart gives $A,B,C=A+B,D=C+u$ for the two point bits and the hidden action $u$. At U dates (odd and prime to three) it can buy $A,B,D$ at $a,b,c$. At Q dates (odd multiples of three) it can buy $C,D$ at $c$. The only useful even choice is $A$ at $c$ on dates congruent to 2 or 10 modulo 12. The six [minimal directed difference sets](campaign58_weighted.md#a-single-bit-by-tick-16-for-arbitrarily-many-laps) for the knot are ordered as in the original evidence. Their six incidence bits for one purchase give the following exact table for a complete period. The last two columns of patterns matter when time is reassigned.

| Dates | Ordinary | Multiple of five |
|---|---|---|
| U | 011111 | 011101 |
| Q | 111011 | 101000 |
| Even, prime to three | 101111 | 101110 |
| Multiple of six | 110111 | 010100 |

No tick hits more than three of the first four demands, so $K\ge K_0$. The second and third demands together can earn two units only at a U or Q date away from 15 modulo 30. This requires at least $z$ odd dates. The first three together earn three only on Q away from 15, forcing at least $y$ such Q. These restrictions apply even if we spend less than the allowance. The second demand has only $h-1$ available even dates. At least one odd tick is always needed.

With $i,j,l,d$ operation purchases of $A,B,C,D$ respectively, the three exact distance requirements are as follows.

* Point requires $i+j,i+l,j+l\ge h$.
* Action requires $d,i+l,j+l\ge h$.
* Both requires all four.

For point the minimum is uniquely $(r,r,s,0)$. At fixed $l\le s$ both $i,j\ge h-l$ and the price decreases up to $s$. For $l>s$ the total $i+j$ cannot fall below $h$ and the cheapest reassignment between $i,j$ saves at most $\max(a,b)$ on the first step, less on subsequent steps. More explicitly, on the line $i+j=h$ with $h-l\le i,j\le l$, increasing $l$ changes the minimum linear price by at most $|a-b|$. This proves the claim including equal early fees. For both, add $h$ copies of $D$. This needs at least $3h-s$ Niven reports by adding the first three inequalities and rounding. Each $A$ on an even tick adds exactly $c-a$ above the earlier law on the same row counts. With only $3h-1$ odd dates in total the client needs at least $x=(z-s+1)_+$ even purchases. When $s=1$, use $\max(z,1)$ in this expression.

For action, reserving $y$ Q dates forces $l\le h-y$, hence $i,j\ge h-l\ge y$. Lowering $l$ from $h$ costs $a+b-c$ per step. At least $2h+y$ Niven purchases are needed, so at least $x=(z+y-h+1)_+$ must use even time. Since $z\le\lfloor2h/3\rfloor$, this is precisely the indicator in the table.

### Attainment

Use $q=h-z$, so $K=2q+z$. Buy $q$ reports of each even kind on the knot clock and split its $z$ odd purchases across U and Q. Use only dates not divisible by five. Buy $y$ Q on the action task and $z-y=\min(q,z)$ Q otherwise. Neither kind of odd purchase exceeds $q$, so all first four masks receive at least $K-q=h$ hits, and the last two receive every hit.

On the Niven side use the minimizing counts above. For action these are $(y,y,h-y,h)$, and for the other tasks they are the earlier minima. Place exactly $x$ of the $A$ purchases at even dates before allocating the other even slots. For point $x=0$. Place the remaining $A$ and $B$ in U and $C$ in Q, then fill $D$ anywhere still free among the odd dates.

Here are explicit capacity checks. There are $2h-1$ U, $h$ Q, $2h-1$ even dates prime to three and $h-1$ multiples of six. At least $h-1$ dates allow an even $A$, and $x\le r\le h-1$. Of the U and the even dates prime to three there are at least $h$ each away from five (in each complete six-tick block at least one per kind, plus the final date if needed, or count directly by residues modulo 30). On the even dates $q+x\le h$. There are at least $r$ clean Q and $h-1-\lfloor(h-1)/5\rfloor\ge q$ clean multiples of six at every tabulated choice. For the latter use $z\ge\max(1,s-1)$ and check $2\le h\le5$ separately.

The odd allocations leave room for the first two Niven rows. For point and both they require $2r-x$ U while the knot uses $y$. For action they require $2y-x$ U while the knot uses $z-y$. In the first case $2r+y\le2h-1$ and in the second $z+y\le h$. The Q constraints are built into the split. Total odd capacity follows from the chosen $x$. This gives the entire table without any division of a physical report. [Calendar replay](../artifacts/campaign59/together.json) checks every price through $h=30$ on the actual 24 and 30 clocks at valuations 0, 1 and 7, with explicit charged sequences on nine distances.


## The latest two messages

Now take $h=3k$, $K=4k$. Let $U_j,Q_j$ be the $j$-th dates of their kinds, and let $E^{-j}$ denote the $j$-th **from last** eligible date for an even $A$ up to $18k-3$. Take the Niven client as hidden from the receiver. An informed sender must enable all the preceding individual optima, with purchases common through a prefix until the next message. Use $s=\lfloor3k/2\rfloor,r=3k-s$.

The following are exact **first ticks requiring distinct decisions**. Each message can arrive immediately before its tick.

| Clients kept together | First forced difference |
|---|---|
| All three or point and action | $\alpha=U_{3k}$ |
| Point and both | $\min(U_{2k+r},Q_{s+k+1},E^{-(2k-s+1)})$ |
| Action and both | $\beta=\min(U_{4k+s},Q_{s+k+1},E^{-(2k-s)})$ |

For the first four values of $k$ the three rows give $(7,10,13),(17,19,26),(25,31,45),(35,41,58)$. The latest final message uses action and both as the pair. The two dates $\alpha,\beta$ can be attained **simultaneously**.

To prove this, each of the first four knot demands can lose exactly $k$ of the $4k$ readings. Every purchased date must hit three of them. Thus dates 15 and 30 modulo 30 are forbidden for the knot. The four kinds must contribute exactly $k$ each. The two remaining masks permit this even when every U and every even date prime to three used for the knot is divisible by five. One of those kinds can lose the fifth mask, the other the sixth.

Optimality fixes the following additional Niven counts. The two rightmost clients fill every available odd tick.

| Resource | Point | Action | Both |
|---|---:|---:|---:|
| U for $A,B,D$ | $r,r,0$ | $k-1,k,3k$ | $k-1,r,k+s$ |
| Q for $C,D$ | $s,0$ | $2k,0$ | $s,2k-s$ |
| Even $A$ | 0 | 1 | $x=2k-s+1$ |

On U and Q a pair including a fully occupied client can share at most the sum of the common individual capacities, including the $k$ knot purchases. On the even dates the last $x$ or $x-1$ must accommodate any surplus, giving the other two bounds. The table implies the first row for all three as soon as the pair bounds and construction are established. To compare the three minima, use $U_j=3j-1-[j\text{ odd}]$, $Q_j=6j-3$, and the even sequence $2,10,14,22,\ldots$ of period two with increment 12. The even list has $3k-[k\text{ even}]$ terms. Substitution for $k$ modulo four orders the three dates strictly.

Here is an attaining controller.

* For the knot use the first $k$ U, the first $k$ Q away from five, the first $k$ clean multiples of six, and the first $k$ dates congruent to 4 or 8 modulo 12. All three clients agree on every knot purchase.
* On the remaining Q buy $s$ copies of $C$, then $C$ for action, $D$ for both and nothing for point. For both use the last $x$ even $A$ positions. For action use just the first of those positions. Point buys no even reading.
* On the remaining U, first buy $k-1$ of $A$ and $k$ of $B$. Separate point now. Point finishes with $r-k$ more $B$ and $r-k+1$ more $A$. Both and action continue with $k+s$ of $D$. Action finishes with $D$, both with $B$. To attain the point/both comparison alone, move the extra $B$ purchases of both immediately after the common start.

The first $s+k$ Q contain at least $k$ clean Q, so neither the Q order nor the last even purchases force a premature split. This returns the physical cost to the earlier [two-message question](campaign58_walk.md). The knot schedule itself can stay public. What changes the value of time is its compulsory occupation of *each* of the four kinds. [Replays](../artifacts/campaign59/clienttime.json) check the controls through $k=64$. The next comparison [removes a date or an address](campaign59_lateknots.md) from the knot instrument.
