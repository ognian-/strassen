# LVI · Paying the calendar against accumulated displacement

[Forecast](fiftysix/history_forecasts.md) · [Previous bounds](campaign55_deadline.md) · [Controller](fiftysix/hysteresis.py) · [Positive starts, levels and calendars](../artifacts/campaign56/hysteresis.json) · [Independent replays](../test_composition56_hysteresis.py)

Use the [LV synchronized positive-integer problem](campaign55_deadline.md#definition-and-joint-bounds). Each pair has the same number of shortcuts and odd departures and reaches the same terminal integer. $N(D,\eta)$ minimizes the ordinary calendar over decreases of at least $D$ with isolated zeros in the reference and backward height at most $10+\eta$. Put
$$
 E=\log_2(1/\eta),\quad a=\log_2 3,\quad u=a-1,\quad
 r=u-\tfrac15,\qquad r_*=(5u-1)/4.
$$
For $D\ge1,\ 0<\eta\le1$ the new bounds are
$$
 \boxed{\quad
 5\log_2(D+1)+(5/a+2/u)E-O(1)
 \ \le N(D,\eta)\le\
 5\log_2(D+5)+\frac{127}{4r_*}E+O(1).
 \quad}
$$
This narrows the coefficient on $E$ from about $3.419$ through $264.584$ to **6.573671 through 65.980453**. The sharp coefficient and whether the asymptotic ratio has a limit are open here. The coefficient on the first logarithm stays sharp. Near 70 the guaranteed rate for the **least** accepting level rises to **0.04962320 bits per ordinary step**. The two problems charge displacement differently. We prove both claims first with the simpler control at $r$, then use [three further bits of state](#a-further-improvement-by-observing-three-low-bits) to reach $r_*$. The [joint real and low-bit cover](campaign56_macroblocks.md) builds on these proofs to attain **47.625** and **0.05147755**.

## The peak after the last block gives an extra charge

Recall $q(W)=(B(W)+2^m)/3^s$ for $m$ shortcuts, $s$ ones, and $2^m T^m(x)=3^s x+B(W)$. Write $M(W)$ for the maximum over suffixes, including empty. By [the last violating suffix argument](campaign54_guard.md#a-suffix-giving-strict-failure), the prefix through that violation costs at least $5\lceil\log_2(D+1)\rceil-14$ [ordinary ticks](campaign55_deadline.md#two-disjoint-charges). It ends with a reference zero. The new starts satisfy $y'=x'+4$ because the difference is at least four, even, and at most $5+\eta/2-1$. The two remaining weights agree. At every later date the remaining reference weight exceeds or equals the candidate weight.

Use the state $y=3^k x+R$ with $k$ this remaining weight difference, $h=(R+1)/3^k-1$. For reference letter $b$ the candidate letter and updates are
$$
 c\equiv b+R\bmod2,\qquad
 k'=k+c-b,\quad 2R'=3^cR+c-3^{k'}b,\quad
 2h'=3^b(h+3^{-k}[c=0])-(1-b).
$$
For actual remaining words $A,C$ we have
$$
             z=q(A)-1-h=3^{-k}(q(C)-1)\ge0.               \tag{1}
$$
Initially $k=0,\ h=4$. From a block boundary with $h=4$ and preceding reference zero, the next letter must be one on both paths. Then $h=6$ and $R=7\cdot3^k-1$ is even. If the second letter is one, both paths now have height parameter $h=9$ for the relation and $R=10\cdot3^k-1$ is odd. A third reference one would give $h'\ge13.5$, impossible by (1). Thus the block must be $110$ against $111$, restoring $h=4$ and increasing $k$ by one. None of these intermediate states is terminal, since terminal equality requires $k=R=0$.

Consequently, for some $K$, the suffix is $(110)^K A$ against $1^{3K}C$ where $A,C$ begin $10$. The last zero **before** $A$ gives $2q(A)\le10+\eta$. Equivalently
$$
               \eta\ge 2\cdot3^{-K}(q(C)-1).
$$
Using the height at the very start of the repeated word would lose a factor $(8/9)^K$. The first two candidate letters force $q(C)-1\ge2/3$. With $m=|A|,\ s=|A|_1,\ t=s-K$, the [zero-sum bound](campaign54_levels.md#selecting-from-the-entire-level-set) also gives $q(C)-1\ge(2^m-2^t)/3^t\ge2^{m-1}/3^t$. Therefore
$$
          E\le aK-\log_2(4/3),\qquad E\le as-m\le u(m+s)/2 .
$$
Pay for $5K$ and $m+s$ independently, proving the new lower bound. At $\eta=0$ the first inequality excludes the decrease outright.

This also isolates the remaining sharp-coefficient problem. Let $T(\eta)$ be the minimum of $5K+m+s$ over words $A$ beginning $101$ without consecutive zeros, with $M(A)\le10+\eta$, $2q(A)\le10+\eta$, accepting the initial state $(K,5\cdot3^K-1)$ by the exact recurrence above. A prefix ending $10$ at the split cannot terminate there because the affine offset is still positive, so the third letter one is forced. The argument just given and the positive entrance below show
$$
  5\lceil\log_2(D+1)\rceil-14
   \le N(D,\eta)-T(\eta)\le 5\lceil\log_2(D+5)\rceil.
$$
For the upper implication each preceding $110$ against $111$ uses one level. Its height action $q\mapsto5+(8/9)(q-5)$ never creates a larger peak than $2q(A)$ since $q(A)>5$. Thus optimizing the coefficient involves only one exposed tail with level-dependent costs. Optimizing over earlier positive pairs can change the answer by at most a bounded additive term at a given $D$.

## Two controls sharing one height state

For the converse start at $K\ge32,\ R=5\cdot3^K-1$. Emit $101$ near ten and $01$ near 70. Both enter a decision with last letter one, $k_0\in\{K-1,K\}$ and $0.03\le h<5.45$. Use $m,s$ **from this decision** for shortcut and one counts, $f=m+s$ for ordinary time and
$$
 G=as-m,\qquad d=k_0-k,\qquad S=G-rd.
$$
$G$ is the logarithmic discount in the reference. $S$ records whether the discount has kept up with the consumed levels. It can be measured by the integer comparison $3^{5(s-d)}$ against $2^{5m-6d+5L}$ for threshold $L$. Negative exponents on the right always pass. Initialize $S=0$ in control H.

* **H.** At a decision emit $1$ below $h=1.01$ and $01$ at or above. Go to L at the first decision with $S\ge36$ and $h\ge0.03$.
* **L.** Use exactly the [LV rule](campaign55_deadline.md#a-faster-uniform-bound-on-the-remaining-path). Go back to H at the first decision with $S\le0$.
* Stop at the first decision of level 24. If necessary append ones to reach $h\ge0.30$, then use [the earlier finite completion](fiftyfour/spacing.py). At most eleven ones are needed, leaving $13\le k\le24$. The completion length is uniformly bounded because there are only finitely many possible entrance states.

The H decisions have $0.0075\le h<5.45$ and a zero leaves at least $0.005$. The L bounds are inherited since L starts at $h\ge0.03$. The tail never uses adjacent zeros. All heights are below ten by the backward envelope $q\le1.19h+1.11$ of LV and the terminal control. Indeed for a zero the propagated additive term is $1.03+1.19\cdot3^{-k}[c=0]$ and for a one it is $(2\cdot1.11+1)/3+1.19\cdot3^{-k}[c=0]$. Both are below $1.11$ here. Include the short entrance, where even the first one of $101$ gives only $h=6$. Thus $q<6$ initially. Once completed, (1) gives $q>5$ by the early candidate zero.

### A finite library of changing block lengths

Inside H consider peaks just before zeros. After at most three initial zeros these peaks lie in $[1.01,1.516)$. Indeed $01$ maps $h$ to $\tfrac34(h-1)$ plus at most $(9/4)3^{-24}$, and a single one from below threshold cannot overshoot this range. Between regular peaks the words are
$$
                 01^j,\qquad 4\le j\le14 .
$$
At the largest starting peak three ones are insufficient, and starting at $0.005$ after the zero, fourteen suffice. More strongly there is a $j\ge6$ between any two fours. A four ends below $1.31$, a five from there stays below $1.31$, and another four from there cannot reach threshold. Each comparison remains strict adding $3^{-24}$ inside every individual update, as checked by exact rationals in the tests. This is a finite collection of **variable** blocks, with an unbounded controller state. A single fixed repeating block with bounded end pieces is [insufficient](campaign55_deadline.md#why-a-fixed-recurring-tail-fails).

In every prefix of H with $s$ ones and $b$ zeros we therefore have $s\ge5b-25$, allowing the three initial zeros, one unfinished block and one extra four. Since $d$ increases by at most $s$, this gives
$$
               \Delta S\ge-5,\qquad \Delta G\ge0.16\Delta f-7.   \tag{2}
$$
The second bound follows from $(u-0.32)s-1.16 b$. The same bounds hold for a piece restarted at any H decision. The [LV finite inequalities](campaign55_deadline.md#conversion-to-heights) give $\Delta G\ge0.06\Delta f-4$ for a segment of L between decisions and duration at most $(107/4)k+64$ from any decision of level $k$ until leaving L. For this last bound one may extend the L segment by its own rule down to level 14.

### Every prefix and suffix are controlled

At the end of one L decision $S$ has dropped by at most $0.8$. Thus it is at least $-6$ at all decisions by (2). In H, a one increases $S$ by at most $u$ at cost two and $01$ increases it by at most $u-1+r<0$. A complete H visit reaching the upper threshold must spend more than 120 ticks. If it crosses while $h<0.03$ a few further ones suffice. Throughout H, $S\le40$.

For any segment between decisions we have
$$
                    \Delta G\ge0.06\Delta f-O(1).             \tag{3}
$$
Pair each complete H visit with the next L segment. Its extra $0.10\Delta f$ exceeds the two losses 7 and 4. Incomplete ends cost an absolute constant. The same argument applies from inside a single $01$ at bounded additional cost. These are inequalities on **all finite segments**, so no termination assumption has been made.

For any segment from a decision at level $k$ to an H decision at level $k'$ (including a decision just ending H),
$$
         0.06\Delta f\le r(k-k')+O(1)
$$
by the bounds on $S$. This limits the time to the last H decision, or excludes an infinite sequence of such decisions. The L bound proves termination in the remaining case. Moreover $k'\le k+O(1)$ and $r/0.06<107/4$. Charging the final L segment and bounded completion gives
$$
      \text{remaining ordinary time}\le (107/4)k+O(1)          \tag{4}
$$
at **every** decision. With no remaining H segment this follows directly from L.

### Two simultaneous exponents

Let $F$ now be the ordinary duration of the entire constructed tail, including its entrance and completion. For either initial choice its initial excess satisfies
$$
          0<q-5=O(2^{-rK}),\qquad q-5=O(2^{-\rho F}),
               \quad \rho=4a/107 .                            \tag{5}
$$
Indeed $z=3^{-k}[c=0]+(2/3^b)z'$ at a shortcut in (1). Thus through the controlled part a correction at level $k$ has weight at most $2^{-G-ak}$, with bounded changes inside $01$ or on the short entrance. The terminal term at level 24 is bounded before discounting.

For the first bound $G+ak\ge rk_0+(a-r)k-O(1)$ by $S\ge-6$. At any fixed level $k$ compare each visit to the first, using (3). The additional discounts have bounded sum by a geometric series in the time difference. Now sum over $k$ using $a-r>0$. This removes any logarithmic overhead. For the second bound use $G\ge0.06f-O(1)$ and $ak\ge\rho(F-f)-O(1)$ by (4). Here $0.06>\rho$, so the sum over time converges uniformly too.

## Calendar consequences on actual starts

Near ten take the tail $A$ beginning $101$. Put $l=\lceil\log_2(D+5)\rceil$, and choose a positive integer $b_0$ so $3^{2l}b_0-5$ has word $(110)^K A$. The required power-of-two residue exists since three is odd. Start the reference and candidate at
$$
           2^{3l}b_0-5,\qquad 2^{3l}b_0-2^l .
$$
The [positive entrance](campaign55_deadline.md#positive-starts-attaining-the-upper-bound) gives synchronized paths and peak $10+2(q(A)-5)$. By (5) take $K=E/r+O(1)$ rounded up with sufficient additive margin. Their ordinary cost is $5l+5K+F$ with $F\le(107/4)K+O(1)$ by (4). This proves the claimed upper bound.

Near 70 take the tail $W$ beginning $01$. Let $j$ be the **least** accepting level. Since $K$ accepts, $j\le K$. The [actual minimum construction](campaign53_guard.md#pricing-a-zero-discrepancy-exactly) has gap $(1024/81)(8/9)^j(q(W)-5)$ and duration $16+5j+F$. Thus for $x=j/F$ and $t=\log_2(9/8)$ the limiting inferior of gap bits per ordinary step is at least
$$
 \min_{0\le x\le1/2}\frac{\max(\rho,r x)+tx}{1+5x}
    =\frac{\rho+t\rho/r}{1+5\rho/r}
    =0.04826302737\ldots .
$$
The decreasing and increasing pieces meet at $\rho/r$. The previous general upper bound $0.16843111$ [still applies](campaign54_levels.md#an-upper-bound-for-any-such-high-lag-meeting). Here the gap to ten costs no factor $(8/9)^j$, whereas the gap to 70 does. This difference is essential to the proof.

| Seed | Bits over ten | Ordinary deadline at decrease 123 | Least level near 70 | Bits over 70 | Ordinary deadline |
|---:|---:|---:|---:|---:|---:|
|32|15|341|30|17|305|
|64|51|682|64|49|606|
|128|94|1,257|118|104|1,167|
|256|156|2,339|182|180|1,977|
|512|301|4,686|390|347|3,951|

Bits mean the integer part of the logarithm of reciprocal excess. The two high-seed rates $180/1977$ and $347/3951$ beat $143/1756$ and $322/3702$ in LV. In these examples H can hand over to L. None needs a second H interval. The construction permits repeated switches and uses them in the bound. Applying the inadmissible substitution of the seed for the **least** level on each of the four rows where they differ leaves lag two for the actual minimum. The archive retains these failures and checks both equalities on all physical pairs. It also checks each of the three named predecessors at each of the eight [94 controls](campaign53_collatz.md#shortening-the-initial-block-at-94) against both terminal readings.

## Displacing a changing rotation calendar

Take the [first LIV order-sensitive contact](campaign54_renewal.md) on the quarter grid, two expiries, two spares. For the two period orders $(1,3,1)$ and $(3,1,1)$ let $t$ be the accumulated clipped advantage **in quarter units**, evaluated from the terminal end. The missing half-grid contact costs one extra period for the second order. The cumulative readings through two periods are
$$
             0,3,4,5,8,9\quad\text{and}\quad 0,1,4,5,6,9 .
$$
The totals agree. Only the second visits $t=6$, a half-integer below the budget in unscaled units.

Install an actual comparison at each boundary by prepending $t$ copies of $110$ to the [LV level-24 word](../artifacts/campaign55/deadline.json). Its accepting set is $\{24,25\}$. By [the displacement identity](campaign55_deadline.md#why-a-fixed-recurring-tail-fails), at the new boundary it is exactly $\{24-t,25-t\}$ for the observed range. Thus testing simultaneous acceptance of 18 and 19 detects $t=6$ exactly, and 22 and 23 detect $t=2$. These are all the half-integers in the admissible range. The panel recomputes each **entire** accepting set with direct positive integer paths. It recovers the running half-grid correction using the two pairs and the parity below budget. The converse predicts a specific pair failure at the fifth boundary, where the second order passes 18 and 19 and the first passes 16 and 17 instead. Measuring just the final common set would miss it.

This experiment uses a distinct repeated block per quarter unit as an explicit conversion. It prices no physical rotation by Collatz steps. It shows precisely when the stored displacement suffices for a local test and why a record of earlier contacts is needed by the calendar.

Run `python -B -m composition.campaign56 hysteresis` and `python -B -m unittest test_composition56_hysteresis`.

## A further improvement by observing three low bits

The preceding construction never consulted the candidate inside H. Returning the [changed-level tests](campaign54_levels.md) to this arm gives a stronger result. Use
$$
                     r_*=(5u-1)/4=0.48120312590\ldots .
$$
**Both bounds (5) remain valid with $r_*$ replacing $r$.** Thus the improved upper coefficient on $E$ is **65.980453** rounded up, and the guaranteed rate near 70 rises to **0.04962320** rounded down. Use $r_*$ in the same rate formula, since $r_*<a$ and $t<5\rho$. The lower bound near ten and upper bound near 70 are unchanged.

Use $S=G-r_*d$ and change the upper switching threshold from 36 to 64. To compare $S$ against $L$ compare $3^{4s-5d}$ and $2^{4m-6d+4L}$ by clearing possible negative powers. At a regular H peak $1.01\le h<1.516$ delay the zero by a single one, emitting $101$ in place of $01$, **exactly when**
$$
                         R\equiv2\cdot3^k\pmod8 .
$$
The three transient peaks above this range, if present, still use the original rule. Switch arms only at decisions, so a delayed triple is never interrupted.

Write $V=3^k$. For an ordinary peak the first three reference letters of its complete block are $011$. All three companion bits vanish exactly when the test above holds, by two halvings and the level recurrence. Thus a regular undelayed block always gives at least one companion one. In the delayed case the first companion bit is one, with new offset $(5V+1)/2$ modulo four. For even $k$ this offset is odd, giving another companion one immediately. For odd $k$ it vanishes modulo four since $V\equiv3\bmod8$. The second bit is then zero and the third one. A delayed block always gives at least **two** companion ones.

Group from a regular peak through the ones preceding the next decision at or above threshold. A short block has one zero and $j\ge4$ ones. A delayed block has one zero and $3\le j\le5$ ones including the initial extra one. Indeed immediately after the delayed zero the parameter lies between $0.2575$ and $0.638$, so two to four further ones are needed. Both kinds finish below $1.516$ by the threshold test. All height and terminal envelopes still apply. In particular a delayed triple can never leave a decision below level 24, since it starts at level at least 25 and uses at least two companion ones.

For $t$ companion ones the slack gain is
$$
                 (u-r_*)j-1+r_*t.
$$
Write $v=u-r_*>0$. For a short block this gain is at least $v(j-5)$, while a delayed block gains at least $r_*-2v>v$. Every short four followed after short fives by another short four would violate the peak estimates proved above. So on complete regular blocks the total gain is at least $-v$. Allow three transient $01$ decisions and an unfinished peak block, each costing at most one unit of slack for its zero. This proves $\Delta S\ge-5$ again.

Every complete regular block satisfies $\Delta G\ge0.10\Delta f$ by $j\ge3$. The three transient $01$ decisions each lose less than $0.72$ on this inequality and a partial block at most $1.1$, so $\Delta G\ge0.10\Delta f-4$ on H segments between decisions. A complete H visit reaching 64 has more than 218 ordinary ticks since each one gains at most $u$ on slack and each zero loses slack. Its extra $0.04\Delta f$ pays both constants of four from H and L. Therefore (3) still holds on every segment. Inside H use $S\le68$ in the remaining-duration proof. The same coefficient follows since $r_*/0.06<107/4$. This proves (4) and (5) with the improved rate exactly as before.

### Why the local guarantee has a limit

The new coefficient $r_*$ is sharp for a **uniform H-interval estimate from arbitrary entering states** of this rule. Consider $l$ copies of $011111$ against $100000$ repeated $l$ times. The control in the limit of vanishing $3^{-k}$ corrections maps the height by $h\mapsto 243(h-1)/64$ per block, fixing $243/179$. This height is above threshold but its next five interior values are below threshold. The first companion one ensures the delay test fails, so a block contributes $G=5u-1$, drops four levels and restores exactly the starting slack.

For literal paths choose $K=8l+32$. The two prescribed finite words fix two starting residues modulo $2^{6l}$ and hence fix one offset residue $R$ in $y=3^Kx+R$. Choose $R$ in that class within $2^{6l}+1$ of $3^K(1+243/179)-1$. Throughout the word $k\ge K-4l$. The maximum perturbation in $h$ is at most
$$
 (3/2)^{6l}\left((2^{6l}+1)3^{-K}+3\cdot3^{-(K-4l)}\right),
$$
by summing the geometric one-step errors. It is below $10^{-10}$ for every $l\ge1$. This preserves all decisions. Append the finite termination control at the ending state, choosing the positive reference start for the full word. This preserves the prefix and gives a genuine endpoint equality with the stipulated **initial level difference $K$**. The check includes $l=1,4,16$. Arbitrarily long neutral runs preclude improving $r_*$ with only a bounded additive term on these H intervals.

The initial offset in this obstruction is free, while the actual entry problem prescribes $5\cdot3^K-1$. Reachability of long nearly neutral blocks from that prescribed start is an extra question. The local sharpness result gives no matching lower bound for the global calendar coefficient.
## New paths with the three-bit intervention

Use the same seeds, the same decrease of 123 near ten, and the same meaning of bits. The two delay counts are the actual numbers of interventions in H.

| Seed | Delays near ten | Bits over ten | Ordinary deadline | Delays near 70 | Least level | Bits over 70 | Ordinary deadline |
|---:|---:|---:|---:|---:|---:|---:|---:|
|32|2|19|348|0|30|17|305|
|64|1|53|693|0|64|49|606|
|128|7|121|1,398|9|126|141|1,349|
|256|3|191|2,500|9|228|232|2,352|
|512|8|320|4,737|4|368|399|4,010|

Every changed path has a higher ratio of these full bits to ordinary time than the corresponding earlier path in this study. At the two smallest seeds near 70 the intervention is never used. At the larger three seeds both clocks of the respective pair are checked across one H to L handover. All four changed-level controls near 70 again have lag two when the seed is used in place of the least accepting level. These individual prices neither attain nor bound from above the sharp asymptotic rates.
