# Which calibration must be bought early?

[Study guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations.md) · [Earlier joint experiment](campaign59_cohort.md)

## A moving clock loses duration before losing a quote

[Clock calculation](sixty/calibrationsclock.py) · [Certified durations](../artifacts/campaign60/calibrationsclock.json) · [Joint tests](../test_composition60_calibrationsphase.py)

Use the [134-job box](campaign58_calibrations.md#one-sign-can-make-thousands-of-quotes-silent), including the early job 1, the late 12 and 20 comparisons on job 18, all three caps and the closed slab $5\cdot10^{-8}\le a\le10^{-7}$. Let $d$ be the maximum separation in normalized signed displacements. At $d=0$ they agree and at $d=2$ they can vary independently. Let $v=(d-1)_+$. The [earlier guard](campaign59_cohort.md#an-exact-interval-between-common-and-opposed-errors) still applies. The second late allowance ranges from $.003$ to $.0038$, reading 20 has allowance $.264$, and the early departures on 9 and 10 use $\epsilon=10^{-11}$. The late price is strictly monotone in the quote. Both late bounds and the adverse pair 8,10 remain attainable with equal normalized signs. For 8,9 the earliest tie uses relative displacements $(-1,d-1)$, with the old row-10 wall winning through one. The script rechecks the controlling derivative inequality on the continuous box.

For quote $q$ of the informed buyer write $A_q(v)$ for the value of $a$ at equality against 9 with displacements $(-a,v\epsilon)$ in physical units. Let $B_q$ be the analogous tie with 10 at $(-a,-\epsilon)$. Both are roots of affine equations in $a$. The measured silent set consists of those $a$ permitting one common quote. If $q'$ is the next larger capped rational, its contribution has included left endpoint $l_q=\max(5\cdot10^{-8},A_{q'}(0))$. In the initial plateau take the slab start. The next tie is strict. The total measure at **every** $d$ is
\[
 T_N(d)=\sum_q\big[\min\{10^{-7},B_q,A_q(v)\}-l_q\big]_+.
\]
The right endpoint is included only at a physical cap strictly below both ties. The old inequality $B_q<A_q(0)$ holds throughout these lists. A plateau with $B_q\le l_q$ cannot reappear. This gives a finite exact expression in rational functions with an additional moving cutoff. Sum each moving interval before counting. Counting alone would miss a positive loss.

Durations in the following table use units $10^{-8}$. Parentheses give numbers of nonempty silent intervals.

| Cap | $d\le1$ and $5/4$ | $3/2$ | $7/4$ | $2$ |
|---:|---:|---:|---:|---:|
|473,859|2.2628267470 (2,807)|1.4948073849 (1,769)|0.8627014508 (651)|0.6145319080 (314)|
|532,468|1.7798137522 (2,742)|1.0864511959 (1,414)|0.6487637632 (451)|0.4709751428 (242)|
|532,469|1.7798137522 (2,742)|1.0864511959 (1,414)|0.6487637632 (451)|0.4709751428 (242)|

All three first lose length at $d\simeq1.343920182544$ on $192187/398376$. The first entire interval disappears at $1.344428834484$ on $195673/405602$ under the first cap and at $1.344427610283$ on $110423/228891$ under either of the other two. Thus the forecast of earlier loss of measure holds, but $5/4$ itself has lost nothing. On the first cap one plateau still contains the closed upper endpoint at $3/2$. This last clipped cut does not start shortening until about $1.573229380860$. Under the other caps all shortening onsets fit below $1.343920226186$. The halfway point between initial and final durations lies near $1.515039997202$ on the first cap and $1.487749713893$ on each larger cap. These halfway points are about durations and differ from the earlier contact near $1.411711999015$ at one fixed $a$.

**Evidence.** All quotes traverse actual Farey neighbors. The verifier uses the full earlier guard over all 134 jobs and tests the late contacts at the outer shared quotes under both ends of both allowances. In the cleared early equation the coefficients of $1,a$ have degree at most two in each of $q,v$. Interpolate the $v$ terms at $-1,0,1$ with exact rationals. Scale all coefficients by the same positive factor to put the largest magnitude at $2^{256}$ and round down. At $q=m/n$, $v=i/M$, $M=2^{41}$, the error of each cleared numerator or denominator is bounded by
\[
 (m^2+mn+n^2)(i^2+iM+M^2).
\]
Both rational bounds on every evaluated endpoint fit into two consecutive units of $10^{-42}$. Every comparison separates these enclosing intervals. The [archive](../artifacts/campaign60/calibrationsclock.json) stores lower and upper totals in those units and all threshold brackets as adjacent numerators for $v$ over $M$. The half-loss comparison uses the lower and upper bounds on the sum of the two endpoint durations. Every individual $A_q$ decreases continuously with $v$ wherever active. Testing the first and last onset and disappearance of cuts by comparing each quote with the running best bracket uses only monotonicity.

**Physical consequence.** Couple the early and late pairs to the [index 66 bank](campaign59_cohort.md#a-disclosed-pair-as-the-bank-observation). At four jobs and total budget 4,374, a sale after one dispatch requires a sign attempt before launch precisely on the nonsilent part, allowing one visible erasure. Otherwise one first dispatch is affordable before attempting the sign. Thus the set of starts still permitting that extra dispatch has measure $T_N(d)$ on this slab. The seven earlier erasure controls survive. If a sale is conditioned on a fixed $a$, use the individual plateau test. If the two signs are independent, observing one cannot supply the other.

## Exactly two purchase rights separate two 37-leaf designs

[Design search](sixty/calibrationskits.py) · [Kits and tariffs](../artifacts/campaign60/calibrationskits.json) · [Rights test](sixty/calibrationsrights.py) · [Replacement receipts](../artifacts/campaign60/calibrationsrights.json)

Keep the eight [36,995 starts](campaign58_calibrations.md#redesign-after-the-second-loss), the 3,377 cap, simultaneous basis tests, five-name outside kit and 37 second leaves. On each leaf the installer may privately take **any** admissible kit member. Reveal up to $r$ possible messages about that choice before the next loss. The receiver must produce a public eight-row delivery from the leaf, this message and the final one. The next loss can be the spare itself. The installed basis is in place at the second leaf. Charge every new delivery row on the final wire. The [59-leaf and 45-leaf address controls](campaign56_sparebits.md) retain their original information and service.

A purchase right means one specific earlier lost pair and one admissible outside address for that pair on its installed leaf. The two questions give different sharp answers at **each** start.

| Earlier messages $r$ | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Preserve every earlier purchase right | 25 | 17 | 9 | 9 | 9 |
| Redesign the leaves with all options on the resulting leaves | 22 | 15 | 9 | 9 | 9 |

Both rows give terminal alphabet sizes. Every bound holds with at most two final replacements, and every upper bound takes at most one. Two early messages now suffice to reach four terminal bits. The best trade at fixed earlier bit fee $u$, final bit fee $v$ and row fee $w$ changes from $w+\min(5v,2u+4v)$ to $w+\min(5v,u+4v)$. Exactly two of the original 90 rights must be retired to get its first two prices. The guess that losing one would suffice fails.

### Why there are only two relevant leaf prices

A triple $T$ of omitted old rows must meet the marks $H=\{5,7\}$ and cannot be $\{5,7,9\}$. There are 36 ordinary pairs and the pair $H$ needing their own leaves. The remaining 18 marked–ordinary pairs attach one or two at a time to an already compulsory leaf, and each requires both its endpoints in $T$. A grouped leaf with $s$ serviceable spare names costs $1+8\lceil s/r\rceil$. Each outside loss leaves seven old rows in common, forcing the eighth to be that spare, and the spare loss needs its own all-old solution. Inside losses reuse the old delivery. This is the [earlier common-answer proof](campaign59_cohort.md#when-the-installer-privately-chooses-a-spare).

For an ordinary singleton leaf omit its pair and a mark $z$. Its cost is exactly $1+7\lceil s/r\rceil$. To see necessity, losing an additional ordinary row forbids an all-old basis. Two additional ordinary losses cannot use a common spare answer. Indeed omitting four ordinary rows leaves seven old rows with no affordable simultaneous extension, checked on every such four-set in both systems. Thus seven different receipts are forced per private address in a message class, and there is a separate all-old receipt for a lost spare. For sufficiency, on every eligible kit the seven extra ordinary losses give legal spare replacements after omitting **either** mark $z$. This is tested for every affordable spare accepted on that private pair. The all-old answer omits the other mark instead of $z$. It covers loss of that mark and of the spare. The seven replacements already omit $z$ and thus also cover its loss. Each answer changes only one delivered row. The remaining singleton $H$ admits only spare 31 and costs at most nine by the eight outside repairs and the old delivery. The earlier improvement of eight to five on that singleton under two replacements is real, but some grouped leaf is compulsory and costs at least nine. Thus replacing its cap by nine does not alter the worst price.

### The coverage proof

For each of the $\binom{21}5$ kits retain a kit only if it hits the private simultaneous-extension mask for every earlier pair. Such a mask permits all-old answers where available and otherwise requires an actual seven-row extension on each possible next old loss. This leaves 132 kits on each start. On a grouped leaf the admissible mask intersects the eight forced extension masks. For each compulsory pair this mask is independent of which allowable third omission is chosen, a finite equality checked before the search.

Fix the terminal cap. Each compulsory leaf beyond that cap as a singleton must take an attachment. A leaf affordable in grouped form may choose one omission and accept a nonempty subset of its two eligible marked pairs. Solve the resulting finite cover exactly. Branch on a compulsory attachment or on an unmet marked pair with fewest choices, using that physical leaf once and removing its chosen obligations. Allow serving just one endpoint even when both could fit. This matters when another leaf would be unaffordable as a singleton. At exhaustion of all 18 pairs reject if any forced attachment is missing. Try the individual cost breakpoints in order. Among the 132 kits, 84 have the second price row above and 48 have $29,15,15,9,9$.

### The price of a change of rights

The earlier 90 rights use each of their five kit members respectively 10, 13, 14, 23 and 30 times, in increasing order of multiplicity. A redesign losing at most two rights must therefore keep the entire original kit. The pair $(4,7)$ is forced to be on a grouped leaf and had three rights. Keeping all three forces 25 or 17 final messages under one or two earlier choices, respectively, and the old layout attains both. To improve either bill its new grouped leaf can have at most two options. Enumerating all eligible omitted triples containing $(4,7)$ shows that **at most one** of those three old options then remains. Requiring all other old rights and keeping one on this pair still leaves a legal cover at 22 and 15 with the original kit. The receipts identify each changed option and the new 37 deliveries. No right was removed by forbidding a still-legal purchase on its selected leaf.

## A changed date after four unchanged populations

[All-horizon certificates](sixty/calibrationsphase.py) · [936 installations](../artifacts/campaign60/calibrationsphase.json) · [The two old groups of 37](campaign59_cohort.md#aggregate-deadlines-at-arbitrary-population-size)

Keep a common pair of prefix books across $h$ jobs. The bank is common, replies independent conditional on the bank, and $j$ first questions have gone out when the bank is revealed. All later questions and the remaining $h-j$ first questions may use that information. Allow the same per-job refitting as in LIX. For every installation we ask if changing $j$ can change a peak-versus-total frontier, at **any** strictly positive population.

| First population seeing a date difference | Installations | Within the 37 contrary peak tests |
|---:|---:|---:|
|1|94|0|
|5|4|4|
|8|2|2|
|13|6|6|
|Never|830|25|

The 37 cases where waiting raises the minimum **total alone** are among the 94. The other group of 37 came from adding two separately maximized peaks. The earlier refitted frontiers at three and four jobs agreed at every date on that group. Twelve acquire a date requirement later. At the smallest such population, five jobs on index 349 already need a choice before the last first request.

### A closed form for the twelve

Let $P$ be the integer peak cap and $d=20h-P$. For $19h\le P<20h$ the minimum total is
\[
  \min \big\{ uh+qd,\quad vh+sd\ \text{if }d\le h-j \big\}.
\]
Below this peak interval service is impossible. At and above $20h$ even the fully delayed controller can match every early optimum. The following rows cover all twelve.

| Example | Multiplicity | $u$ | $q$ | $v$ | $s$ | First strict difference |
|---|---:|---:|---:|---:|---:|---:|
|79|6|1,240|7|1,227|166|13|
|349|4|1,486|11|1,435|238|5|
|924|2|1,844|10|1,820|201|8|

At an installed book pair keep triples $(x,y,c)$ of bank-specific peak costs and total cost. The [earlier recursion](campaign58_calibrations.md#exact-partial-release-with-a-common-bank) gives the lists $E,D$ of available early and delayed triples before taking any maximum across banks. Only three pairs have $\max(\min x,\min y)<20$ in $E$. One is already delayed with a price line $uh+qd$, obtained by using its peak-19 option $d$ times and its peak-20 option otherwise. A one-bank supporting inequality proves the lower bound. Another is strictly dominated by this choice on the interval. On the last pair orient the banks so the first coordinate always costs at least 20 on $D$ and at least 19 on $E$. Thus $d\le h-j$ is necessary. It is sufficient by using $(19,19,v+s)$ on $d$ early jobs and $(20,20,v)$ elsewhere. The verifier checks the latter is delayed and the lower bound
\[
 c\ \ge\ v+r(20-x)+(s-r)(20-y)
\]
on every early triple with $0<r<s$. Both book pairs and the actual lists are stored. Comparing at $d=1$ gives the first failure at $1+\lfloor(s-q)/(u-v)\rfloor$.

This also prices a hidden release history. At index 79 with $h=13,P=259$, the early bill 16,117 and the fully delayed bill 16,127 require **different installed books**. An early request is necessary on the first pair and its policy cannot meet the cap at final release. If $j$ is hidden until after installing the books, the common feasible choice pays ten extra on early histories. A one-bit distinction sent before installation suffices and is necessary to attain both optima. The common release of the sign still takes place on its own schedule. If one sign attempt can be erased before a reliable final announcement, a strict second-line gain requires the first attempt by $h-d-1$, reserving the next gap for a retry. The late price at a clock can bring that deadline forward again.

### Certificates for every population

It suffices to show that fully delayed service matches every attainable early pair of bounds. Then any intermediate date can use the same single delayed installation. We test every early book, allowing a different delayed book for a different early installation and peak cap. Three certificates suffice.

* In the simplest case exactly the same triples are available under a delayed book.
* Otherwise allow each delayed peak to be bounded by a fixed convex combination of the two early peaks. For each $(x,y,c)$ choose a delayed triple at cost at most $c$ satisfying $x'\le\alpha x+(1-\alpha)y$ and $y'\le\beta x+(1-\beta)y$. Every choice gives a rectangle in the unit square. Intersect the unions over all early triples. A surviving point gives one common matrix for the whole population. The two inequalities add before taking the maximum. This certificate never mixes actual observations fractionally.
* A costly outlying early triple can prevent those local tests from working. Use an integer threshold $k$ and split the **aggregate** cap at $P=kh$. Above or at the split choose a delayed replacement $(u,v,m)$ for each early $(x,y,c)$ with
\[
  u\le\max(k,x),\quad v\le\max(k,y),\quad
  m+\lambda[(u-x)_++(v-y)_+]\le c.
\]
There must also be a second delayed triple at the **same books** costing at most $m+\lambda$ with peaks at most $\min(u,k),\min(v,k)$. Here $\lambda\ge0$ is common. The first substitution can overload a bank by at most the sum of its positive increases. As long as its peak sum exceeds $P$, some individual contribution exceeds $k$. Switch one such job to its second triple. This relieves at least one unit without increasing the other bank. The prepaid charge covers every switch and the actual triple is valid on the individual job.

Below $kh$ test integer strips $th\le P\le(t+1)h$ down to the necessary per-job bound $\max(\min x,\min y)$. A delayed book attaining prices $a,b$ at $t,t+1$ can attain $ha-(a-b)(P-th)$ by sending exactly $P-th$ jobs at the second setting. Find $r,s\ge0$, $r+s=a-b$, with $c\ge a+r(t-x)+s(t-y)$ on all early triples. Summing proves the comparison. A second certificate uses just the lower setting and the bound $c\ge a+r(t+1-x)$ or the analogous bound in $y$. These simultaneous comparisons verify the claimed universal agreements including the high-cap part on the twelve exceptions. In the 94 immediate cases it suffices to retain the actual two different one-job frontiers. We do not infer a gap at every higher population from one such failure.

### Charging the hidden date on totals

For any books let $(x,y)$ be the minimum one-job totals early and delayed, and $a,b$ the respective optima over all books. The total optimum at a known date is the earlier $\min\{(h-j)x+jy\}$ over the books. The verifier retains the nondominated pairs and compares them with the complete earlier sextuples at all 936 installations. For one installation chosen **before** learning the date, the sharp worst excess over these optima is
\[
 h\min_{(x,y)}\max\{x-a,y-b\}.
\]
Indeed the difference between one line and the minimum of the lines is convex in $j$, hence its maximum is at an endpoint. Both endpoints are legal. The records store a minimizing book pair as well as the regret coefficient. The joint peak example above shows why this reduction does not decide the simultaneous frontier.

Among the 936, precisely 899 have zero unknown-date excess. The other 37 pay between 1 and 26 per job. On 66 the efficient pairs are $(1070,1116)$ and $(1101,1101)$. Holding the first costs at worst 15 extra per job. Holding the second would cost up to 31 extra.
