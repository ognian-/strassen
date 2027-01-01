# A truthful name can buy a different list

[Forecast](sixtyone/choices.md) · [Earlier hidden replacement](campaign60_choiceswalsh.md) · [Code](sixtyone/choicesrenew.py) · [Lists, roots, slopes and tariffs](../artifacts/campaign61/choicesrenew.json)

Keep the [four physical posted ORs](campaign53_interfaces.md#computing-the-walsh-choice), both stale postings allowed to be wrong simultaneously, and one shared lie over all raw reads and exposed writes. After date one with public suspect $j$, let $a$ services use one hidden outsider and $b$ use a fresh outsider $k$. Both lengths are positive and $k$ may equal the earlier name. Retain the same ordered list at every service on fresh words. A replacement boundary is public. The new receipt identifies $k$ truthfully, before the first posting with that new name. The receipt is external to the error budget. With $n$ writes per date, $N=1+a+b$ and price $p$ per write, minimize $r+Nnp$ over the following $(n,r)$ pairs.

| Four dates | Time alone, either boundary | Name at replacement, $1+2$ | Name at replacement, $2+1$ |
|---|---|---|---|
| Exact verified | 0,39 · 1,33 · 4,17 | 0,39 · 1,31 · 4,17 | same |
| Exact exposed service | 0,39 · 2,31 · 4,26 · 8,17 | 0,39 · 1,33 · 5,23 · 8,17 | same |
| Exact exposed with final certificate each date | 0,39 · 2,33 · 8,17 | 0,39 · 2,31 · 8,17 | same |
| Unit verified | 0,15 · 2,9 | 0,15 · 1,11 · 2,9 | 0,15 · 2,9 |
| Unit exposed with or without final certificate | 0,15 · 4,9 | 0,15 · 2,11 · 4,9 | 0,15 · 4,9 |

Thus **at most two raw reads** are saved in exact service by revealing the actual name at the replacement. The bound is attained at $p=4/3$ verified, $p=1$ exposed and $p=2/3$ exposed with end certification. The unit objective saves exactly one at most at the earlier boundary and nothing at the later one. Requiring certificates before *any* raw reads at each date triples the verified list lengths. Date two before renewal still permits each address to be the only stale one. Two exposed copies cannot resolve the [same two physical words](campaign58_choices.md#certifying-the-refreshed-ors-changes-the-entire-exposed-tariff). Giving away honest writes proves the remaining lower bound.

## How long does the naming effect last?

For **exact service** at every $N\ge3$, the four-date equality of the two renewal schedules holds at all splits. Verified candidates are
\[
 (0,10N-1),\quad (1,8N-1),\quad (4,4N+1).
\]
Exposed candidates are
\[
 (0,10N-1),\quad(1,8N+1),\quad
 (4,6N+2),\quad (5,6N-1),\quad (8,4N+1).
\]
Only **five** of the two middle list lengths four and five is strictly supported at $3\le N\le5$. From six onward only four is supported. At five the four-slot point lies exactly on the segment from one to five. At six the five-slot point is already above the segment from four to eight. This change is absent when just the calendar is announced.

To verify necessity, keep each list individually. As in [LX](campaign60_choiceswalsh.md#lower-bounds-holding-the-list-fixed), use $T$ for the least truthful depth among policies valid on the whole population with one possible lie, $L$ for robust depth. Record the first truthful depth $A$ and the hidden all-outsider block lower bounds. With a fixed new $k$, include the old one-stale subgames on $\{j,k\}$, keeping all list counts there. For end certification add the raw roots on which both names may be wrong. On a given return the truthful clients agree with every single exposure. One contrary response leaves a spent alternative. Give doubles the favorable interpretation of verified values. Require each singleton OR in addition to the service on these roots. The archive maps these physical populations back to the [exact raw recursion](campaign60_choiceswalsh.md#the-two-lists-that-determine-the-final-certificate).

Charge the first and all hidden services with the reply error reserved. For $a=1,2$ their combined lower bounds are $A+T(\mathrm{all})$ and $A+D_2$ with the [honest block recursion](campaign60_choiceswalsh.md#lower-bounds-holding-the-list-fixed). Then add
\[
 \max_k ((b-1)T(\{j,k\})+L(\{j,k\})).
\]
The two names can be chosen independently, and keeping the possible error for the final service remains legal. Eliminating dominated lines gives the displayed prices for each of the four physical $j$. For all-size service use the [LX slope](campaign60_choiceswalsh.md#lower-prices-per-repeated-and-replaced-date) for the hidden block. The same $k$ attains both final maxima on each tested list. Write $(n,c,h,t)$ for a bill of at least $c+h(a-1)+t(b-1)$.

| Exact service | Remaining lower rows |
|---|---|
| Verified | $(0,29,10,10),(1,23,8,8),(2,21,8,8),(4,13,4,4)$ |
| Exposed | $(0,29,10,10),(1,25,8,8),(2,23,8,8),(3,21,8,8),(4,20,6,6),(5,17,6,6),(8,13,4,4)$ |

The extra verified two-slot row lies on or above the chord between one and four. Exposed two and three lie on or above the chord from one to five for $N\ge3$. Full refresh dominates any list at least as large as the last entry. Repeated copies beyond three cannot do better since the first three already certify a bit and a discrepancy identifies a spent error. All multiplicities, after that cap, are checked.

## Physical policies matching the lower bounds

Keep the [single-half procedures](campaign59_renewals.md#certify-the-hidden-address-only-on-the-long-paths) and [full-list policies](campaign60_choiceswalsh.md#constructing-the-upper-policies). A depth pair below is an honest and a robust bound on the same procedure.

* Without renewals of the instrument, the zero-list costs $8,9$ initially and $10,11$ ignoring later postings. Full verified or doubled exposed lists cost $4,5$ always. Four single exposures give $6,8$ as in LX. A single overrun proves the error spent, and at most one overrun needs the extra two rather than one.
* Refresh just $j$. The initial service has $4,5$ verified or $6,7$ exposed. The hidden block has eight per date plus at most one truthful surcharge of two, since a truthful longer path identifies the outsider. Once identified use $8,9$. After the named boundary this latter policy is immediate. If a date exceeds eight without a valid certificate, the error is spent. The earlier twelve-read bound then fits by saving at least two on the next service with the six-honest fallback. There is always a next service during the hidden block. Truthful service with a valid certificate uses at most ten, and a longer service similarly proves the error spent. These charges yield $8N-1$ and $8N+1$ respectively.
* With five exposures, double $j$ and expose each outsider once. At the first date use the double for $4,5$. During the hidden block use $6,8$ on the selected half. On the final block a confirmed public value leaves just the known outsider suspect with one exposure, costing $6,7$. A disparity on the public double can be repaired with two honest reads and two placement reads. Any hidden date exceeding six proves the lie spent. Thereafter only the two placement reads are required. The sum is at most $4+6(N-1)+1$.
* For end certification at four dates use doubles of the verified lists. A public disparity costs at most two to recover, with the other reads now honest. On the one-address list after recovery at most six honest reads suffice immediately, and no later service needs to reserve a lie. At unit loss take an intact half for $2,3$ at date one and use $4,5$ on an unrestricted hidden service. A verified $j$ leaves an intact half as soon as the other name is known. A double has the same effect, including a possible discrepancy where two honest recovery reads and one honest placement read suffice. This proves the new unit vertex when the first block has length one. Other unit vertices are the old zero-list and fully refreshed half.

## The same receipt **before** choosing the list

Now supply $k$ before installation, retaining the same list throughout and still hiding the earlier outsider. On **four-date exact service**, $2+1$ has no further saving. At $1+2$ the new exact supporting points are

| Mode | List length and raw bound |
|---|---|
| Verified | 0,39 · 2,23 · 4,17 |
| Exposed | 0,39 · 1,33 · 4,23 · 6,19 · 8,17 |

Even the single case $k=j\mathbin{\mathrm{xor}}1$ forces these values on both schedules by the same individual-list lower test, placing $k$ outside the minimization. For attainment a verified pair or two doubles at $j,k$ costs $4+10+4+5=23$, ignoring the entire posting on the hidden date. The new six-slot answer uses those two doubles and singles on the remaining addresses, giving $4+6+4+5=19$. An overrun of the second service up to eight leaves both later services with two honest reads each. The largest extra savings relative to disclosure at replacement are $10/3$ at $p=7/6$ verified and $5/2$ at $p=5/8$ exposed.

As a reverse test, hide just part of the future name until renewal, allowing **one arbitrary protected bit** about that name before installing. At $p=1$ verified, any two names still possible force 33, attained by all four writes. Full advance naming gives 31. At $p=5/8$ exposed, pooling the two opposite names forces $69/2$, and pooling either with the mate forces at least 35. Announce whether it is the mate. For the opposite pair expose $j$ and the two opposites. The initial bound is six truthful, the hidden date has one or more exposures in either selected half for eight truthful, and once $k$ is named each suspect lies alone in its half with its own exposure. Six truthful and seven robust then suffice. The raw total is 27 and three slots give $69/2$. For the mate use the preinstalled optimum of 33. At this fee a single bit therefore improves $71/2$ to $69/2$, and complete advance naming gives 33. This distinction between an identification and a usable earlier action returns directly to the [release path test](campaign61_choicesboxes.md#turning-the-path-test-around-on-539).

The preinstallation comparison above concerns exact service alone. Supplementary per-name certification and unit lower rows are retained as lower bounds. The all-size argument for the named receipt does not settle those objectives, forced changes to a different outsider, or a fresh lie per service.
