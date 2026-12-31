# A bit delivered after swap 28 can cost linearly more

[Forecasts](fiftynine/shiftcaps.md) · [Evidence](../artifacts/campaign59/shiftcaps.json) · [Algorithms](fiftynine/shiftcaps.py) · [Tests](../test_composition59_shiftcaps.py)

Consider the [signed sixteen-site walk](campaign56_highroute.md) with inversion cap thirteen. A controller serves $n$ synchronised boards. Each board requests its own optimal service Q, Z or H, taking 32, 33 or 35 adjacent swaps respectively. Q requires rational recovery. Z requires integral recovery. H requires integral recovery after one arbitrary reading of this trip is lost. No swap is free, even if its answer is zero. Different boards have independent requests. Stopping is visible and a stopped board cannot keep moving for free.

**Give the sender $n$ bits before move five and reopen the channel just after move $t$.** The receiver has no other indication of the desired services. The first four moves can be public. The least total fixed bit budget is
\[
\begin{array}{c|cc}
  &5\le t\le28&29\le t\le32\\ \hline
\text{full request known early}&\lceil n\log_2 3\rceil&2n\\
\text{only Q versus Z/H known early}&2n&2n .
\end{array}
\]
The late transmission can carry the full remaining instructions. There is no charge for a fixed decoding table and no timing signal. The second sender learns the exact requests when the channel reopens. No additional damage to the message is assumed.

## Two choices for the middle service

On [the original board](campaign57_crossing.md), Q and H cannot use the same first five moves. Their shortest routes can share four. Every pattern in $\{Q,H\}^n$ therefore needs its own early address. Each receiver trajectory through $t$ is specified by that address. Final histories distinguish all $3^n$ requests by the stopping lengths alone.

Call the early choices zero and one on a single board. At zero begin with [FIRST](campaign56_highroute.md#when-must-the-observer-know-the-arithmetic) and retain Q or Z through 28. For Z use the actual replacement ending $4,3,1,2,10$. At one begin with [the H route](../artifacts/campaign57/crossing.json) and retain H or Z through 33, stopping there on the Z request. Both paths begin with $0,1,3,2$. On the laboratory construction the H reading that eventually fails is **never** needed to choose the movements. Its address can be supplied later for decoding. The checker verifies the two possible Z completions and all 35 possible lost dates of H. Thus for $t\le28$ a Z request may be assigned to either early address.

Give every ternary request unit mass and split it fairly over each of its Z letters. This loads every binary prefix by exactly $(3/2)^n$. Let $B=\lceil n\log_2 3\rceil$. There are $2^{B-n}$ tail slots under each prefix. Any set of requests has at least its cardinality in neighbouring slots because its mass fits there. An integral matching therefore exists. No shared random coins enter the installed policy. The [small independent construction](../test_composition59_shiftcaps.py) actually assigns all requests for sizes one through seven. This is the [binary controller](campaign59_binary.md) experiment with a different physical right, the ability to reroute the middle letter.

For $t\ge29$ the [complete earlier exclusion](campaign56_highroute.md#when-must-the-observer-know-the-arithmetic) rules out a common Q and Z path. The Q positions of each request are now fixed by its early address. The all-non-Q address has $2^n$ requests, so it needs $n$ more bits. The sender who initially knows only Q versus Z/H already has this restriction at the earlier dates. The same two physical paths attain the bound. The first strict timing gap is at $n=3$, where the total rises from five to six.

**Reverse prediction.** Allow $b\ge n$ early bits and $B\ge b$ total, with an informed sender. Through 28 the only extra condition is $2^B\ge3^n$, since any already planned tail digits may be issued early. From 29 onward the exact criterion becomes
\[
 \sum_{i=0}^n \binom ni\left\lceil 2^{i-(B-b)}\right\rceil\le 2^b .
\]
Each fixed pattern with $i$ non-Q positions needs its own early words, and splitting its $2^i$ requests into blocks of the permitted capacity suffices. For example $n=3,B=5$ needs four early bits here. Three immediate bits force six in total, while four early permit five.

## Keeping the geometry of the tape

The timing result uses old exact service lengths. To test whether changing the published schedule can help elsewhere, separate the moves below edge seven from those above it, on trips that avoid seven. These act on disjoint halves of the physical line. Fix their internal orders. At a grid point $(i,j)$, the prefixes of lengths $i,j$ determine the order and hence the height. Any merge is a directed path in this grid. Remove heights above the cap and states with no path to the endpoint.

The physical endpoint alone cannot decide recovery. Crossings at $e,e+8$ commute as permutations but read opposite boundaries of the **same** window. Reordering two such steps replaces one signed row. Neither the [unchanged reading order](campaign57_origins.md) nor a single [braid relation](campaign58_resets.md) accounts for arbitrary changes of this kind. Read the actual window after every step. The calculation expands the signed diagram basis directly, identifying each nonzero row with its negative for lattice tests. Relative signs inside the row remain fixed.

At a grid point store the set $S$ of row classes already seen. For one-loss service store also $D$, the classes seen at least twice. For any continuation these determine every one-row deletion span. A class in $S\setminus D$ can disappear, while one in $D$ survives. Thus a repeated measurement may be indispensable even if it gives no new direction. Two paths reaching the same point with equal stored sets have identical possible future recovery results and may share a representative.

Before extending a class, bound the number of additional distinct rows by both the remaining nonzero steps on a longest path and the union of possible future rows. A rank of 30 is required. With one-loss service, when fewer than 30 distinct directions have been retained a potential last direction must also survive one deletion. Even with 30 classes already retained, any spanning set of exactly 30 classes with a singleton fails if all remaining steps are needed for duplicates on other classes. The archive reports the best rank on **surviving terminal states** if exhaustive, zero when none reach that test. It gives no rank upper bound for paths pruned for a different reason. For rational tests the calculation uses primitive integer elimination when the binary rank does not already suffice. Failing a binary test rules out integral service only.

For a positive robust control, eliminate the integer observation matrix by unimodular row operations while carrying the identity alongside. Unit pivots give a basis $K$ of the integral relation module from the rows ending in zero. The index after deletion of reading $j$ is the gcd of column $j$ of $K$. Indeed modding out the other rows leaves a cyclic group generated by that reading, and exactly the entries in the projection of the relation module annihilate its class. Gcd zero means loss of rational rank. This is a reverse use of the [cyclic replacement criterion](campaign58_resets.md#why-this-is-a-one-row-experiment). It checks every loss on both original H tours by one reduction per tour.

## What arbitrary merging can and cannot change

The [earlier unfinished traversals](campaign58_resets.md#what-the-open-search-establishes) stopped at forty million visits. Retrying them from the start would overlap the old searches. The following complete exclusions concern specified tape populations. Each number of schedules counts **physical merges**, which can be much larger than the number of stored signatures. Two ways to delete identical letters giving the same pair of tapes are counted once.

| Original service | Tested service | Different tape pairs | No path under cap | Physical merges within cap |
|---|---|---:|---:|---:|
| 37 open, peak 11 | Q in 35, peak 11 | 589 | 292 | 459,014,621,239 |
| 37 open, peak 11 | Z in 36, peak 11 | 35 | 20 | 55,308,934,177 |
| 44 open, peak 10 | Z in 43, peak 10 | 41 | 25 | 2,982,402,236,683 |
| 42 closed, peak 12 | Q in 42, peak 11 | 1 | 0 | 23,694,875,823 |
| 42 closed, peak 13 | Q in 42, peak 11 | 1 | 0 | 95,425,634 |
| 42 closed, peak 14 | Q in 42, peak 11 | 1 | 0 | 71,695,106 |

Every comparison in this table with a target cap of 11 is excluded for the named service, even allowing arbitrary switches between the tapes after deleting the specified number of open actions. In particular all 23,861,996,563 closed schedules fail rational recovery. No complete prefix survives even the count bound on these three closed populations. Among subsequences of the two published 37-step tapes the sharp integral length under this cap is 37, using the [global lower bound](campaign57_earlycaps.md#single-start-symmetry-and-the-remaining-intervals) against lengths below 36. A successful shorter Z path, or a 35-step Q path, must change at least one internal order or introduce a letter outside these subsequences.

The initial open screen used a ceiling of 2,400 accumulated signatures per tape pair. At peak ten the result excluded twelve of the sixteen physically feasible tape pairs. Four reached the ceiling. The [supplement](fiftynine/secondstart.md) treats the survivors separately. The [extra tests](../test_composition59_secondstart.py) also change both one-deletion comparisons from integral service to rational service. This change is necessary because two rows equal modulo two may still span two independent rational directions.

### Hiding the arithmetic for another move

Allow one extra swap over the optimal 32, 33 and 35. Keep Q optimal and the [existing common prefix](campaign57_earlycaps.md#five-early-choices-at-one-extra-move) through five on the 36-step H route. Z can still be obtained in 34. Require H to share six moves with that actual Q word, allowing arbitrary reordering between the two H tapes. There are **63,773,955** legal merges. The best binary rank surviving all single losses is 29, so none suffices. Through seven movements there are 36,128,414 legal merges with the same obstruction. From eight to ten the prefix itself cannot occur. Only 4,508 signatures are visited for length six and 3,790 at seven. The two H controls verify integral service after each erasure, 35 for the four-action prefix and 36 for the five-action prefix.

Thus the [interval from 5 through 10](campaign57_interleave.md#local-calculation) cannot be improved from below simply by bringing the low tape's first few requests forward in this example. The extra move lost to a withheld decision is a statement about orders of measurements. Neither physical reachability nor lossless terminal rank suffices.

## Alternative origins on a common schedule

At grid position $t$ with physical order $P$, starting again at identity relabels every site by $P^{-1}$. On a closed schedule a later point $v$ with order $Q$ is seen as $P^{-1}Q$, including after wrapping through the end. Its inversion count is the size of the symmetric difference of the two sets of inverted **label pairs**. Every grid point on a path through $t$ is comparable with $t$ in the two coordinates. Removing incomparable points and imposing the second inversion budget therefore gives all and only the eligible merged paths. Exclude positions within one swap of the original date in either direction and points with the same physical order as the initial one.

For each remaining origin, first test the height budget on both readings of the same path. Where a path exists, collect the union of possible restarted rows over **all** such paths. Reject fewer than 30 distinct classes, then reject deficient rational span of the union. Origins count grid positions, since the budget and legal continuations depend on both prefix lengths.

| Peak of source | Cap at both starts | Incompatible heights | Too few classes | Deficient span | Passed these bounds |
|---:|---:|---:|---:|---:|---:|
|12|12|0|429|10|0|
|13|12|25|351|4|0|
|14|12|0|365|0|0|
|12|13|0|437|29|0|
|13|13|0|414|23|2|
|14|13|0|404|1|0|

Only positions $(2,0)$ and $(15,24)$ on the peak-thirteen source remain, with 34 and 37 possible restarted classes respectively. They admit 1,932,702,822 and 155,951,449 common paths before imposing recovery. A point surviving the union test need not admit a single path generating that union. The [second calculation](fiftynine/secondstart.py) retains both sets of classes along **the same** history and compares [its two physical replays](../artifacts/campaign59/secondstart.json).

Neither of the two remaining positions survives. Only 35 and 11 noninitial signatures respectively occur before the joint count inequalities empty the frontier. Thus **all 2,494** nonadjacent positions on these tape pairs, counting the two caps separately, are excluded even for two rational starts. The larger origin test shows why a relaxed union of apparently available measurements can be misleading. The two feasible height budgets must be realized without changing the route between experiments.

The four interrupted open comparisons also finish under a higher ceiling of 150,000. Deleting positions 14, 20, 21 or 22 in the concatenation of the low and high tapes, numbered from zero, leaves 7,202, 4,647, 6,410 or 6,410 visited signatures. The best binary ranks among surviving terminals are 28, 29, 29 and 29. This completes the integral exclusion in the 43-step line of the table.

## When the message itself can lose a bit

Subject the **binary channel** to one additional indicated erasure, independent of any loss of a physical H reading. Keep an informed first sender, fixed width, no feedback, and send exactly $n+1$ early bits. A full transmission must still determine the request upon loss of any one bit. This is possible with a parity bit on each of the two blocks. At a deadline just after swaps 29 through 32 the exact minimum is $2n+2$. Indeed each early prefix must unambiguously indicate the Q positions even with one erased bit. Different such sets require pairwise distance at least two. To see the limit, take one codeword per Q pattern. The largest independent set in the $(n+1)$-cube has size $2^n$ by matching along one coordinate. Equality forces one parity class. All edges from the independent set meet its complement and account for every edge by regularity, so the two sets give the unique bipartition. Every other early word would conflict with an adjacent pattern. Thus all $2^n$ requests with no Q use one early word. The tail alone must permit one erasure on those requests, taking $n+1$ bits.

At dates five through 28, put $B=\lceil n\log_2 3\rceil$. The universal counting lower bound for the full stream is $B+1$. Separate parity blocks attain $B+2$. For the usual systematic early coding of Q/H patterns, with their $n$ choices followed by one parity, the exact answer is
\[
  B+1\quad(n=1,2),\qquad B+2\quad(n\ge3).
\]
It also holds for arbitrary early labellings through size six and at several larger sizes.

For the lower bound choose the $2^n$ Q/H requests. As before their early words occupy one parity class. A request using an early word of the other parity has to be compatible with **every neighbour**. Erasing the differing bit makes the two early strings identical. In the systematic labelling these neighbours include a Q/H vector and every single-coordinate flip, so such a request must have Z everywhere. Even without assuming systematic labels, a request with $k$ occurrences of Z matches at most $2^k$ Q/H patterns, so it needs $2^k\ge n+1$ to use the other parity.

Let $N$ count the requests that must remain in the original parity. Each early word with $p$ late bits accommodates at most $2^{p-1}$ such requests due to possible late erasure. Therefore $N\le2^{n+p-1}$. In the systematic case $N\ge3^n-1>2^{B-1}$ for $n\ge3$. The strict inequality holds since $3^n-1$ is never a power of two then. For odd $n$ it is twice an odd integer greater than one. For even $n$ it is the product of two even integers differing by two, the smaller larger than two. In the general case use
\[
 N\ \ge\ \sum_{2^k<n+1}\binom nk 2^{n-k}.
\]
This gives $20,72,192,4864$ at sizes three, four, five and eight. Each exceeds $2^{B-1}$, so $B+1$ bits cannot suffice.

For one board assign Q, H and Z the words 000, 110 and 011. For two boards assign the systematic early codes to the corners QQ, QH, HH, HQ. Use suffix 00 for each corner and 11 for the request changing the differing coordinate to Z on the edge to its successor, cyclically. Use 00101 for ZZ. The total words have even parity and correct every indicated erasure. An erased early prefix mixes a corner only with the all-Z case or a client already admitted by its branch. The [checks](../test_composition59_shiftcaps.py) group histories separately for every erasure and verify both physical compatibility and uniqueness.

A stronger estimate follows by counting which neighbourhoods can **fit** a ternary request. If the $n+1$ extreme neighbours of an opposite early word vary in $d$ locations then all $d$ have to be Z. Necessarily $d\ge r=\lceil\log_2(n+1)\rceil$. For exactly $k$ occurrences of Z, that early word admits at most $\binom{n-r}{k-r}$ requests. The other coordinates are forced. Taking the union over every opposite word gives
\[
 N\ \ge\ \sum_{k=0}^n\max\left(0,\binom nk2^{n-k}-2^n\binom{n-r}{k-r}\right),
\]
where binomial coefficients with negative lower argument vanish. At six this gives 592 against a capacity of 512, while the first bound of 496 was insufficient. Through size 59 this argument forces two redundancy bits exactly at the following sizes in the sense that the estimate itself exceeds capacity there,
\[
 3,4,5,6,8,10,11,13,15,17,18,20,22 .
\]
The next comparison treats the first size left unresolved by this bound. Passing the counting test alone would not demonstrate feasibility.

## Seven boards save one bit by changing the labels

Seven is the **first** size at which relabelling helps with a lost bit. At dates five through 28 the full request count $3^7=2187$ forces at least 13 total bits. Eight must arrive early. Systematic early labels require 14. We now construct a 13-bit controller.

Identify the Q/H choices with the 128 corners of a seven-dimensional binary cube. A request is a face. Its Z positions are its free coordinates. Every corner of that face can serve it physically through move 28. With a one-bit erasure possible in the five-bit tail, each of the 128 early addresses of even parity holds at most 16 requests. Hence at least $2187-128\cdot16=139$ requests must use an odd address.

Select the sixteen odd eight-bit words obtained by writing the truth tables of affine Boolean functions on three bits, then reversing their first bit. Two distinct tables differ in four or eight entries, so their sets of eight even neighbours are disjoint and partition the even words. This is a translated extended Hamming code. Label the eight neighbours of each selected odd word by all corners of one three-dimensional face. Use sixteen disjoint faces partitioning the seven-cube. A request containing the entire face can be given that odd word. If one early bit is erased, choose the even completion of the damaged prefix. It is an admissible corner of every possible originating request. When an odd word arrives intact, select any corner of its face.

Parallel three-faces release only $3^4=81$ requests. Instead, subdivide the seven-cube by a full binary decision tree of depth four. Number its tested coordinates from zero, list nodes in preorder and always visit the zero child first. Use
\[
                 0,1,2,3,4,5,2,6,3,4,5,6,6,1,2 .
\]
There are now **148** requests containing a whole leaf face. To count them, in each leaf take every subset of its four fixed assignments, removing repeated results. By number of fixed assignments from zero through four the counts are $1,14,61,56,16$. Assign these requests to any contained leaf. No leaf can receive more than sixteen.

### Fitting the other 2,039 requests into 2,048 places

Give every corner sixteen seats. For any set of $s$ corners, count requests all of whose permitted corners lie in this set. This count must be at most $16s$ for every set, and by Hall's criterion that suffices. For $s=128$ the bound holds by the total above. For $s=127$, the omitted corner belongs to its own vertex request and seven edge requests, none released to the odd addresses. This removes eight, leaving at most $2031<2032$.

For smaller $s$ bound even the original number of faces wholly inside the selected corners. Put $U_0=(0,1)$, and for each split from dimension $d$ to $d+1$ take
\[
 U_{d+1}(s)=\max_{i+j=s,\ 0\le i,j\le2^d}
 \left(U_d(i)+U_d(j)+\min(U_d(i),U_d(j))\right).
\]
Indeed every face extending across the split must be a common face of both selected halves. These seven short rows suffice. The last three entries of $U_7$ are $1995,2059,2187$ and $U_7(s)\le16s$ for $s\le126$. This proves the matching. It also shows why the assignment does not depend on choosing a particularly favourable order of the released requests.

Finally number the seats at each early word using four bits and append the parity of all twelve transmitted bits. Every full message now tolerates one erasure. The [independent assignment and replay](../test_composition59_shiftcaps.py) inserts all remaining requests into actual seats and checks every possible single erased position on every resulting message, including the movement prefix selected from damaged early data. The H controller uses the same physical erasure-tolerant schedule as before. After swap 28 the next possible deadline requires $2\cdot7+2=16$ bits regardless of labels.


## Why nine fails and twelve succeeds

With one erased bit, $n+1$ early bits and final disclosure from five through 28, the exact price through thirteen boards is $\lceil n\log_2 3\rceil+1$ for **1, 2, 7 and 12**, and $\lceil n\log_2 3\rceil+2$ at the other sizes. Only seven and twelve require changing the early labelling to obtain this saving. Here are the two additional arguments and their [finite checks](../test_composition59_secondstart.py).

### Nine boards and a second incidence count

With 16 bits, ten early, at most $512\cdot32=16,384$ requests can remain in the parity class of the Q/H patterns. Call these the even addresses, complementing a bit if necessary. The ten extreme neighbours of an odd address label ten distinct corners of the request cube. Let $g$ count odd addresses whose labels span a minimal face of dimension four, and write $b=512-g$. The others need dimension at least five. A request going to any odd address must contain its whole minimal face. Thus at least
\[
                   12,800+4,032-g
\]
requests with up to four Z entries stay even. There are also 2,016 requests with five Z entries. Each four-face extends to just five such requests and each other address fits at most one. These demands would give a weak bound if we counted extensions with multiplicity.

In a four-face on ten labels, at least twelve pairs have distance three or four. Among all sixteen corners there are forty such pairs. Removing six vertices loses thirty minus the number of long pairs among those six. There must be at least two among six. Indeed six points of diameter two are impossible. Translate one point to zero. The other supports are singletons and mutually intersecting pairs, each pair containing every singleton present. Three or four singletons prohibit pairs, two permit at most one, and with at most one singleton there are at most three pairwise intersecting pairs. Conversely if only one long pair existed, the other four points would lie within distance two of both endpoints. For endpoints differing in four places the possible other points are six middle points, forming three antipodal pairs. For endpoints differing in three places the possible points lie in their common three-face and are again three antipodal pairs. Choosing four forces another long pair.

Each long pair also belongs to one other odd address neighbourhood, obtained by reversing both of the differing address bits. At most $45b$ of the directed incidences can point to the other $b$ addresses, since there are $\binom{10}{2}=45$ pairs per address. The rest, at least $12g-45b$, point between four-faces. Such two faces cannot coincide. Their ten-element label sets intersect in exactly two points, so their union has eighteen corners. Their varying coordinates overlap in at least three, and the faces meet. Hence they lie together in a **unique** five-face. Each such incidence marks a duplicated extension.

How many multiplicities can one five-face absorb? If it contains $s$ qualifying address neighbourhoods, the 32 corners have total multiplicity $10s$. The sum of squared multiplicities is at most $10s+2s(s-1)$ by pairwise intersections of size at most two. Cauchy's inequality gives
\[
                 (10s)^2\le32(10s+2s(s-1)),\qquad s\le7.
\]
For $s\ge1$ this face accounts for at most $s(s-1)\le7(s-1)$ directed incidences. Thus at least $\max(0,\lceil(12g-45b)/7\rceil)$ candidate extensions are duplicates. Counting through five Z entries forces at least
\[
              18,848-6g-b+\max(0,\lceil(12g-45b)/7\rceil)
\]
requests staying on even addresses. Take the larger of the two lower bounds and minimize over $b$. The result is **16,401**, exceeding capacity by seventeen. This proves the 17-bit price. The test enumerates every ten-corner subset of the four-cube and the 513 choices of $b$.

### Twelve boards by changing just one more axis

Use 21 bits, thirteen early. Every early word has 128 tail seats. On the thirteen early positions numbered 0 through 12, take all odd words for which the bitwise exclusive-or of the selected positions is zero. These are five independent binary equations including parity, since positions $0,1,2,4,8$ give independent columns. There are 256 selected odd words. Their mutual distances are at least four since two different positions cannot have zero exclusive-or. Their thirteen-element neighbouring sets are disjoint.

Partition the twelve-cube of extreme requests into 256 four-faces. Three coordinates always vary freely within a leaf. On three further coordinates $(a,b,c)$, use leaves
\[
                  (0,*,j),\quad(1,j,*),\qquad j=0,1 .
\]
Fix the remaining six coordinates arbitrarily on each leaf. Associate a selected odd word to every leaf and assign its thirteen even neighbours to thirteen of the leaf's sixteen corners. Match the other even words to all remaining corners. Decoding an erased prefix again uses its even completion.

Sending requests that contain an entire leaf to its odd word releases $11\cdot3^6=8,019$ requests. Indeed the three common free coordinates must all be Z. On $(a,b,c)$ there are three possibilities with $a=0$, three with $a=1$ and five with $a=\mathrm Z$. In this last case at least one of $b,c$ must also be Z. Parallel four-faces would release only $3^8=6,561$ where at least $3^{12}-4096\cdot128=7,153$ are needed.

Split each released request equally among its contained leaves and each remaining request equally among its corners. The symmetries flipping individual coordinates other than $a$, and flipping $a$ while exchanging $b,c$, are transitive on leaves and on corners. Thus the loads are constant at
\[
              8,019/256\quad\text{and}\quad
              (3^{12}-8,019)/4,096,
\]
both below 128. This suffices for integral assignment, as in the first matching argument. Send the seven-bit seat address followed by total parity. This gives the count optimum. The independent checks enumerate the syndrome class and its disjoint neighbourhoods, then verify both fractional loads on the three varying axes. The all-request assertion uses the matching proof.

## Two geometric bounds on arbitrary labels

Write $r=\lceil\log_2(n+1)\rceil$. With $M$ opposite early words, their total capacity to accept requests is bounded by the number of faces they can possibly serve. As above, this gives at most
\[
  W_n(M)=1+\sum_{k=r}^{n-1}\min\left(2^{n-k}\binom nk,\left\lfloor M\binom{n-r}{k-r}\right\rfloor\right).
\]
We separated the unique all-Z request. The bound will also be useful with nonintegral $M$.

### At fourteen, disjoint address neighbourhoods cannot suffice

A saving at fourteen requires $3^{14}-2^{22}=588,665$ requests on the opposite class. Using disjoint neighbourhoods of fifteen addresses each permits at most $\lfloor 2^{14}/15\rfloor=1092$ choices and $W_{14}(1092)=467,769$. The first permissible count by this face test is **1,779**. The late block has nine bits and must handle an erasure, so each used address can hold at most 256 requests. This imposes the stronger condition
\[
                  M\ge\lceil588,665/256\rceil=2,300 .
\]

In fact at least **10,032 pairs** of the occupied opposite neighbourhoods must intersect. Delete the parity bit on both classes. On the fourteen-cube put $f$ equal to the indicator of the occupied opposite words and $D$ equal to its sum over each closed neighbourhood. The counts $D$ are the multiplicities of common-class addresses. Distinct centres share either zero or two neighbours, so if $E$ pairs intersect then $\sum D^2=15M+4E$. In the orthogonal basis of Boolean characters, summing over closed neighbourhoods multiplies a character supported on $i$ bits by $15-2i$. This has absolute value at least one, and equals fifteen on the constant function. Hence
\[
    15M+4E \ge M+224M^2/2^{14}.
\]
The resulting bound on $E$ increases from $M=2300$, where it already exceeds $10,031$.

### At sixteen, each balanced cut consumes capacity

Identify both address parity classes with the binary $n$-cube by deleting the parity position. An odd word over point $x$ has as its even neighbours the **closed** cube neighbourhood of $x$, since the parity bit itself could be flipped. Label the even words by the extreme requests in any order whatsoever. Each request coordinate partitions the cube into two equal parts. That bit varies on the neighbours of an odd word exactly when its point is in both closed neighbourhoods of the two parts.

We need an elementary lower bound on these intersections. Put $B_d(j)=\sum_{i=0}^j\binom di$ and define $P_d$ by piecewise linear interpolation through
\[
 (0,0),\qquad (B_d(j), B_d(j+1))\quad(0\le j\le d).
\]
It is increasing in the weak sense, lies above the identity and is concave by the consecutive binomial ratios. A set of $s$ vertices in the binary $d$-cube has closed neighbourhood of size at least $P_d(s)$.

For the proof use induction, starting with the dimension-zero identity. If the two halves contain $a\ge b$ points, put $P=P_{d-1}$. The closed neighbourhood contains at least
\[
                    P(a)+\max(a,P(b)).
\]
Indeed the second half must include all $a$ neighbours from across the cut. For $s=a+b\ge d+1$ relax $a,b$ to real values. Up to the crossing $a=P(b)$, increasing $a$ decreases $P(a)+P(b)$ weakly by concavity. Thereafter $P(a)+a$ increases. Hence the minimum occurs at the crossing. There $b$ ranges from 1 to $2^{d-1}$. As $b$ traverses successive layer intervals, $a=P(b)$ runs along the next intervals, possibly constant at the last. Both $a+b$ and $P(a)+a$ interpolate linearly. At $b=B_{d-1}(j)$ they are precisely $B_d(j+1),B_d(j+2)$ by Pascal addition. This proves the claimed bound on this range.

For $1\le s\le d$ use integrality. If $b=0$, the bound $P(s)+s$ exceeds $P_d(s)$ by $(s-1)/2$. If $b\ge1$, concavity gives $P(a)+P(b)\ge P(s-1)+P(1)$, exceeding the requirement by $(d+1-s)/2$. The empty set is immediate. The [checks](../test_composition59_secondstart.py) compare every split through eight dimensions and the actual layer values at sixteen.

At $n=16$ the half-cube bound is $P_{16}(32768)=44,923$. Thus each request bit varies on at least $2\cdot44,923-65,536=24,310$ odd words. If $d_y$ counts the coordinates varying at odd word $y$, this forces
\[
                       \sum_y d_y\ge16\cdot24,310 .
\]
For $k<n$, the number of $k$-faces containing that neighbourhood is at most
\[
 \binom{n-d_y}{k-d_y}\le \binom{n-r}{k-r}\frac{n-d_y}{n-r}.
\]
Indeed, conditional on including $r$ given coordinates, the probability of including the other $d_y-r$ specified coordinates increases up to $k=n-1$, where it equals the displayed fraction. Thus in $W_n$ we may take $M=\sum_y(n-d_y)/(n-r)$.

Using $r=5$ at sixteen gives
\[
  W_{16}\left(\frac{16(65,536-24,310)}{11}\right)=9,463,102
                   <3^{16}-2^{25}=9,492,289 .
\]
The exact price is therefore **28 bits**. The simpler count $W_{16}(65,536)=9,836,353$ misses this obstruction. The geometry of sixteen balanced cuts has changed the information bound. Combined with the preceding tests, among sizes through eighteen the only ambiguity left here is fourteen.

### Returning the neighbourhood bound to fourteen

If exactly 2,300 opposite words are used, **at least 1,600** of their neighbourhoods must each fit into a single four-dimensional face of the request cube. Here an address sees fifteen distinct corners, so fitting forces occupation of all but one corner of its face.

Indeed, only 275,577 requests have eight or more Z positions. Of the 588,665 that must go to opposite addresses, at least 313,088 have at most seven. A four-dimensional neighbourhood hull permits $1+10+45+120=176$ such requests. A larger hull permits at most $1+9+36=46$. Thus with $t$ four-dimensional hulls,
\[
                 313,088\le46\cdot2300+130t,
\]
forcing $t\ge1595$. Count a duplicate whenever a new hull covers a request covered earlier. Two intersecting neighbourhoods with four-dimensional hulls have two distinct common corners. The hulls must share a free coordinate and be consistent on all coordinates fixed by both. Their union therefore fits in one face with at most seven free coordinates. Traversing a spanning tree of each component in the intersection graph, parents before children, gives a fresh duplicate charge for each non-root hull. With $c$ components, subtract $t-c$ from the bound above.

Closed neighbourhoods of different components are disjoint in the address cube. If there are at least 1,000 components, group them into 1,000 nonempty families without separating any component. The bound $P_{14}$ above and concavity give a combined volume of at least
\[
         999 P_{14}(1)+P_{14}(1595-999)=999\cdot15+1723=16,708 .
\]
This exceeds $2^{14}$. Hence $c\le999$ and $313,088\le46\cdot2300+129t+999$, giving the claimed requirement. More generally the same argument applies with $2300$ replaced by $M$ whenever $t\ge1595$. This constrains possible label geometries while leaving the total at fourteen open between 24 and 25 bits.

## Returning from arithmetic to the tape

The independent rational rerun excludes all 15 height-feasible one-deletion tape pairs from 37 and all 16 from 44. Thus the original 37 at peak eleven is sharp even **rationally among its merged subsequences**, using the 35 exclusion and the global lower bound. At ten this only excludes deleting exactly one move. Losing more moves can change the observed rows, so no monotonicity in deletion count is assumed.

There is a second way to see which rewrites can help. Let $A$ send the coordinate generator of each old reading to that signed row in the lattice, and suppose $A$ is onto. Let $K$ generate its kernel over the integers. For a set $J$ of dates to change, predict the replacement rows by replaying only the corresponding local reorders. Choose any integral lifts $u_j$ through $A$ of those new rows. Then the exact cokernel of the changed list is
\[
  \mathbb Z^{J}/\bigl(\pi_J(K)+\langle \pi_J(u_j): j\in J\rangle\bigr).
\]
Indeed quotient the old coordinate space first by its unchanged generators. Eliminating the old relations imposes exactly the projected kernel, and the changed rows impose the remaining relations. Replacing a lift does not affect the quotient. A single projected entry gives back the [cyclic defect](campaign58_resets.md). Several entries permit a changed row to repair a direction lost at a different date. Apply this criterion **before** replaying any edited walk to every nonempty selection of mutually disjoint consecutive opposite pairs in the three original closed schedules. Each pair changes just its first reading. Disjoint edits leave every intervening physical order unchanged.

### The loss polynomials

For a selection $J$ let $d(J)$ be the lost rational rank, in other words 30 minus the changed rank. The [complete replay](../test_composition59_shiftcaps.py) gives the same loss modulo two on each individual selection. Include the empty selection in the enumerators.

| Original peak | Available pairs | Nonempty selections | $\sum_J z^{d(J)}$ |
|---:|---:|---:|---|
| 12 | 7 | 127 | $(1+z)^7$ |
| 13 | 6 | 63 | $(1+z)^3(1+5z+2z^2)$ |
| 14 | 11 | 2,047 | $(1+z)^5(1+3z)^3$ |

Every single pair fails. The forecast of full joint repair fails across **all 2,237 nonempty selections**, irrespective of the edited peak. But the loss can be strictly subadditive. On the first tour any $k$ changes cost $k$ directions. Indeed each individual swap costs at most one by the common-row argument and taking all seven costs seven, forcing equality at every intermediate set. On the last tour at most eight directions can be lost even by changing eleven pairs.

### Reading the dependency graph back from the polynomial

In fact the coefficients above determine the **shape of the projected maps**, up to named positions, reversal and nonzero weights. Let $k$ count the available changes, pairwise disjoint in each of these examples. Each affected old row must be irreplaceable even over the rationals. Otherwise the list excluding that row would still have full rank, contradicting the single-change failure. Hence every relation has zero in each affected coordinate. Projection of the kernel disappears integrally. Put $B_{ij}$ equal to coordinate $j$ in any lift of the replacement at $i$, restricted to the $k$ possible changes. The diagonal is zero by the same individual failures, and
\[
             d(J)=|J|-\operatorname{rank} B[J,J].
\]
Every entry is integral and every nonzero entry is odd, by the two-date rank comparisons. There cannot be opposite nonzero entries $B_{ij},B_{ji}$, as those two changes together would succeed.

Write $F$ for the loss polynomial. Draw an arrow $i\to j$ for each nonzero entry. If there are $q$ arrows, then
\[
        k-\deg F \ \le\ \operatorname{rank} B\ \le\ q\ \le\ [z]F-k .
\]
The left inequality uses all changes simultaneously. On the right every arrow contributes another two-date set of loss one in addition to the $k$ singletons.

* For peaks twelve and fourteen the endpoints agree. Thus no two arrows share a source or a target, by full use of the $q$ entries for rank. A directed path of two edges would give a three-date submatrix of rank at least two, hence an extra set of loss at most one. That would contradict the coefficients of degree zero or one. So the graph consists of isolated vertices and disjoint directed edges, with three edges at fourteen.
* At thirteen there are one or two arrows. Just one could give only seven sets of loss one, since triples would still lose at least two. Two disjoint arrows give maximum loss four, and a directed path gives an extra triple of loss one. The two arrows therefore share their source or share their target. This leaves three isolated vertices.

Each directed star with $m$ leaves, all arrows oriented towards or away from its centre, has polynomial
\[
                 (1+z)^m + z + ((1+z)^m-1).
\]
The terms count omission of the centre, centre alone and centre with some leaves. On the last class its only nonzero Smith factor is the gcd of the retained arrow weights. This gives the two nontrivial polynomial factors above at $m=1,2$ and explains how to recover the integral defect from the actual weights. The reverse prediction is checked by [independent integral covectors](../test_composition59_secondstart.py) taking value one on the designated old row and zero on every other old row.

Number reading dates from zero and normalize each signed row to the lexicographically smaller of itself and its negative. At peak twelve there are no arrows. At thirteen the two nonzero entries are $B_{13,36}=B_{32,36}=1$. At fourteen they are $B_{16,24}=B_{27,32}=1$ and $B_{34,5}=-1$. Thus every nontrivial star has a unit pivot in every selection retaining at least one arrow. The integral defect is **free of rank $d(J)$** for all selections on these three words. In particular every prime gives the same loss as the rational calculation. The coincidence at two alone could not have excluded odd torsion.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

A family of **available continuations** can be sufficient for one task and insufficient for another. For separate service, Q with Z and H with Z each admit a common movement prefix. Routing the overlapping Z requests between those prefixes realizes the count bound. Conversely, when the erased message leaves an entire neighbourhood of possible extreme requests, each paid name must work on a joint family. The [group question test](campaign59_paidguards.md#an-exact-gap-even-for-a-single-exception) suggests changing the subdivision axes while keeping the numbers of leaves fixed. That operation changes an early parity label from unusable to valuable on seven boards. In the reverse direction, compare theoretical capacity with retained context. Naming five productive cohorts for free still leaves a depth of 28 in the temporal problem. Counting bits without paying attention to the available questions would miss that price.

The two-origin comparison also gives a direct counterexample to a tempting relaxation. At two positions one can collect a full-rank set by taking the union over compatible height paths. Requiring the actual two-start service eliminates both immediately. This returns a test for searching with partial contexts. Require a continuation serving all outstanding observations under the same earlier decisions, even when each decision by itself sees a large feasible set.

### Remaining physical comparisons

All movement exclusions here are confined to the stated tape pairs. They leave the [unrestricted intervals](campaign57_earlycaps.md#single-start-symmetry-and-the-remaining-intervals) and nonadjacent origins outside this family open. In particular removing two internal actions can produce a useful reading absent after a single deletion. At peak ten we only checked one deletion. The cap-eleven 35 and 42 questions and the six-swap shared-prefix question call for changes **within** a tape. The projected defect provides a way to select simultaneous changes, before testing height and the order in which the observations arrive. The earlier floor traversals were left at their recorded limits.
