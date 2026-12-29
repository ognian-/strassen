# A knot comparison on a translated 30-clock

[Original geometric question](campaign57_niven.md) · [Walk](fiftyseven/nivenwalk.md) · [Vulnerable chord](fiftyseven/nivencost.md) · [Switching wire](fiftyseven/nivenshift.md) · [All lengths](fiftyseven/nivenpositions.md) · [Checks](../test_composition57_nivenwalk.py)

The [signed Alexander equality for 21 and 22](lvii_pilot/niven_knots.md#a-different-failure-at-order-30) survives on all eight primitive thirtieth roots. Walking from a known zero, one labelled site distinguishes at tick two. The product over all sites needs ten. The following experiments compare these same two targets under a common unknown translate.

## Which part of the clock should a receiver keep?

Let $U=(1,7,11,13,17,19,23,29)$ in physical order. The hidden start $s$ is arbitrary and the hidden stride $g$ a unit. At each tick $j$ the receiver may purchase a product
\[
          \prod_{a\in M}|\Phi_n(\zeta_{30}^{s+jga})|^2
\]
on an installed mask $M\subseteq U$. The empty mask conveys nothing. The hidden pair is fixed throughout a run. A competing target can have a different pair. Each product costs one report, $|M|$ elementary taps and $|M|-1$ product gates. All cursors advance together. An optional origin chord at zero reports $2-2\cos(2\pi s/30)$ at a charge of one report and one tap. The schedule and any mask changes are chosen before the data. A lost report is identified after the schedule. Closing the route costs $30-j$ further ticks on the first lap. No inverse moves are needed. Reversing the traversal interchanges $g$ and $-g$.

Here are the first frontiers in (time, reports), with fixed mask and no origin mark. The four interval rows use one representative per unit orbit. The indices are the possible first indices of the actual four-site intervals in $U$, starting at zero. Unlabelled mask rotations by a **unit** preserve the game. A general cyclic shift of the interval need not.

| Retained addresses | No loss | One lost |
|---|---|---|
|All eight|(10,3)|(25,6)|
|1|(4,2)|(5,4)|
|1,29|(2,2)|(6,4)|
|All except 13 and 17|(2,2)|(3,3)|
|1,7,11,13 (indices 0,4)|(10,2)|(25,4)|
|1,7,17,23 (indices 1,3)|(4,3), (5,2)|(5,5), (6,3)|
|1,7,23,29 (indices 2,6)|(2,2)|(6,5), (7,4)|
|1,7,11,29 (indices 5,7)|(3,3), (8,2)|(7,5), (9,4)|

The first reflection half contains one from every opposite pair. At the named zero its product is the positive square root of the full product. This explains its failure to advance the deadline there. With hidden start, **108** of 255 masks succeed by tick two. A pair of opposite labels is smallest. Exactly **four** masks protect the earliest possible time three under one erasure. They are the complements of the four opposite pairs. A dropped tap of a multisite product is not the loss of one complete report studied here.

### Pricing the origin

[The fixed bank census](fiftyseven/nivenclock.py) gives [all 39 unit orbits](../artifacts/campaign57/nivenclock.json), the exact witnesses and the frontiers at a fixed zero, for a supplied mirror class of the origin, and with no calibration. [The paid census](fiftyseven/nivencost.py) gives [the schedule with every purchased mark exposed](../artifacts/campaign57/nivencost.json).

At a known zero the full bank needs one report at 10 or two at 10 and 15 with a loss. With hidden start and a **supplied** chord its robust frontier is (25,5), (30,4). With a **paid vulnerable** chord it is (25,6), (30,5). Buy the chord and product dates 5,10,15,30 for the second point. If the mark is lost the four products suffice. So the prediction that the entire saving would disappear fails at the completed lap. Over the whole board an optional paid chord changes the time/report frontier on 42 masks without loss and 45 with a loss. A second paid copy changes neither frontier further. A second lap never strictly improves either bill on this board.

These are finite exhaustive results. First express the even Laurent polynomial in $c=2\cos(2\pi/30)$ by $D_{i+1}=cD_i-D_{i-1}$, $D_0=2,D_1=c$. Reduce products modulo $c^4+c^3-4c^2-4c+1$. The tests also reduce directly in $X$ modulo $\Phi_{30}$. For each pair of opposing histories record the dates where they differ. Every record must be hit at least $1+L$ times to withstand $L$ erasures. Keep only the inclusion-minimal records, truncate to a deadline and branch on **every** available date of an unmet record. Each branch adds a purchase. Stop a branch when it cannot improve the best bill. For the paid game add a distinct mark coordinate when the two starts differ up to sign. If two pairs give the same mask on the product dates, the pair with equal origin classes imposes the stronger condition. Keep at most $1+L$ copies of any column with the same effect, in time order. Periodicity makes two laps exhaustive for one loss. Every first-lap problem here has a solution. There is no permanent equality of a pair of opposed traces to repair.

## The physical price of changing a mask

The entries below count elementary taps, including any origin marks. The fixed lower bounds use the cheaper of the uncalibrated minimum and one plus the minimum with a supplied origin class. These lower bounds are attained here even with vulnerable marks. The changing-mask optimum at time three was substantially better than anticipated.

| Loss | Deadline | Fixed mask | Change allowed | One optimal changing schedule |
|---:|---:|---:|---:|---|
|0|2|4|2|1 at tick one, 11 at tick two|
|0|4|2|2|1 at ticks 1,4|
|1|3|13|7|1,29 at 1 and 2, then 1,11,29 at 3|
|1|4|12|6|1 at 1, 11 at 2, 1,7,11 at 3, 1 at 4|
|1|5|4|4|1 at 1,2,4,5|

For the first robust entry a fixed choice buying the vulnerable mark and all three dates on 1,7,13,17 needs 13 taps. Without the mark the six-site design costs 18. The changing schedule buys three reports and four product gates. One change and three physical wires suffice. These are simultaneously minimal **at raw price seven**. At time four the six-tap optimum instead uses two gates and requires a change at every step. A controller restricted to a single carrier moving at a fixed step only has the singleton row in the earlier table. The schedule switching from 1 to 11 accesses two already advancing cursors.

The [enumeration](fiftyseven/nivenshift.py) keeps the 3,600 paired hypotheses remaining after the common Galois action sets the first stride to one and independent reflection reduces the second to four choices. Both operations preserve equality at every date. A common unit multiplication of **all** selected masks can normalize the first mask. Maintain the pairs with zero or just one difference after each purchase. A paid mark counts by the same rule. No single product even with a supplied origin class works at any one date, by the preceding census. Thus $2+L$ product dates are required. Try all date lists and mask assignments in increasing total tap price with this lower bound, pruning a prefix only if the residual number of differences is impossible. The [archive](../artifacts/campaign57/nivenshift.json) records every attaining combination of gate count, installed masks, changes and installed addresses, with one schedule each. If instead each product has an independent fresh translate, every mask on every date has a tied pair for **each** relative stride. Thus arbitrary lists fail with those resets and no attached mark. Common translation carries operational information.

## An all-length law on a single cursor

[Forecast](fiftyseven/nivenpositions.md) · [Integer calculation](fiftyseven/nivenpositions.py) · [Four maximal types and 30 residues](../artifacts/campaign57/nivenpositions.json)

Keep only singleton taps, no origin mark, and count $N$ purchases including repeated offsets. Write $a=\lfloor N/2\rfloor,b=\lceil N/2\rceil$ and
\[
 m(N)=\max\left\{
 a-\lfloor a/3\rfloor+\lceil\lfloor b/3\rfloor/5\rceil,\quad
 b-\lfloor b/3\rfloor+\lceil\lfloor a/3\rfloor/5\rceil
 \right\}.
\]
**The maximum guaranteed Hamming distance between the targets is $N-m(N)$.** It increases by 19 for every 30 extra taps. This applies even to arbitrary singleton offsets on the installed bank. On a single advancing cursor the earliest horizon attaining the optimum is $N$, except for residues 2, 3, 4 modulo 30, which require 2, 1, 1 extra ticks respectively. Thus the loss of a single report cannot be insured by three singleton taps, even if the addresses can change freely and one can wait indefinitely. The [same damage criterion](campaign57_nivenwalk.md#arbitrary-damage) gives the answer for false readings as well.

For the proof label the first position zero by translation. Enumerate the sets of offsets at which two opposed hypotheses agree. Up to affine changes of offset the inclusion-maximal sets have representatives
\[
 \{0\}\cup\{j:j\equiv\pm1\bmod6\},\
 \{0,1,6,12,16,18,24\},\
 \{0,1,11,15\},\
 \{0,5,10,20\}.
\]
They have 30, 60, 120 and 30 translates and unit images respectively. The calculation uses just the same real quartic operations on the 3,600 alternatives. Two distinct offsets separate exactly for differences $3,9,21,27$. Thus the graph of separating pairs consists of three copies of $K_{5,5}$ with one matching deleted from each. In particular it has no triangle. The first two-tap success above uses offsets 1 and 22, of difference 21.

Suppose at most $M$ purchased positions can agree. Let $E,O$ be the counts on the two parity classes. For opposite residues $r,r+3$ modulo six, with $r$ even, let $x,y$ be their respective counts. The first maximal set gives
\[
     M\ge E-x+\lceil y/5\rceil,\qquad
     M\ge O-y+\lceil x/5\rceil .
\]
Use the heaviest single position in one residue and all the positions in the two neighboring residues. Taking five times the first inequality and once the second, then choosing the least $x$, gives
\[
       30M\ge 5N+12E+8(E\bmod3)
\]
and likewise for $O$.

For clarity the complete remaining integer check is small. Write $N=30q+n$ with $0\le n<30$. Test $M=11q+m(n)-1$, since $m(N)=11q+m(n)$. Subtract $15q$ from each parity count. The larger remainder $j$ lies from $\lceil n/2\rceil$ to $\lfloor(30(m(n)-1)-5n)/12\rfloor$. Test both $j,n-j$ in the displayed bound. The sole survivor is $n=9,j=6$. Take $O=15q+6$. The weighted inequality before minimizing $y$ forces each $y\ge5q+2$, hence all are equal to that value. Now $M\ge O-y+\lceil x/5\rceil$ requires every $x\le5q$, inconsistent with $E=15q+3$.

Use $q$ complete rounds then the first $n$ positions. At residues 2,3,4 replace the last partial round by positions $(0,3),(0,1,3),(0,1,3,4)$ respectively. Direct intersection with **all 240** maximal sets gives at most $m(n)$ in the partial round and each full round adds at most eleven. For a shorter horizon in the exceptional cases, intersect its entire prefix with the heaviest eleven-site translate and subtract the number of skipped dates. The residual still exceeds $m(N)$, as recorded with each of the three rows. This proves both optimality and the calendar claim without extrapolating from a finite horizon.
