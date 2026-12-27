# Three directed purchases and two different small-toll limits

Keep [the registered crossing and physical receipts](campaign54_licenses.md). There are 214 nonterminal sites, 73 absorbing delivery sites and a required first crossing $11\to3$. The offers cost one step plus a nonnegative traversal toll. Pay each license fee only on first use and each inventory fee only on first entry. The three offers use bits $1,2,4$ in that order. When reporting one optimum choose the smallest mask.

## Every proper subset can be useless

Fix $A=3\to11$ and extend the earlier series pair by $C$ sharing an endpoint. As before each candidate shortcut spans two native steps. The largest numbers of gains requiring all three occur with the following choices, using the earlier site indices and breaking ties lexicographically.

| Moves | B | C | Further receipts | Native and every proper subset | All three | Number of such legs |
|---|---|---|---|---:|---:|---:|
| Separate | $11\to9$ | $1\to3$ | $1,0$ | 5 | 4 | 43 |
| Coupled | $11\to0$ | $13\to3$ | $13,0$ | 4 | 3 | 1 |

The columns of lengths concern the single leg between those receipts. For fees $1/5$ each, zero tolls and inventory price two, the complete best bills fall from 21 to $103/5$ and 17 to $83/5$ respectively. The full routes are
\[
 0,9,10,11,3,2,1,3,11,9,0,9,10,6,5,1,214
\]
and
\[
 0,10,11,3,2,13,3,11,0,9,5,1,214 .
\]
Thus the gain survives the fixed fees, the opening obligation, the actual inventory and delivery.

Of the 242 and 502 possible third offers sharing a site, 34 and two have a leg shorter with all three than with any proper subset. Count each offer-leg occurrence separately. The savings over native travel on those legs are distributed $(96,592,37)$ and $(2,0,0)$ at one, two and three steps respectively. Only the first coordinate means **all proper subsets save zero**. Replacing just one traversal by its native path always costs at most one extra step. Extending the earlier parallel offers in the same way finds zero such strict occurrences among 340 and 538 possibilities.

[The computation](fiftyfive/threepasses.py) updates each directed distance matrix by
\[
 d'(i,j)=\min(d(i,j),d(i,a)+1+\tau+d(b,j))
\]
for a new arc $a\to b$. Positive costs ensure a shortest path uses it at most once. The last column minimizes over first terminal entries. For the selected offers the [records](../artifacts/campaign55/threepasses.json) include all leg types, their multiplicities, 32 direct distance checks per triple and whole-route searches with the actual inventory, receipt index and paid mask in the state. Consecutive repeats are tested both free and with a fresh entry. The latter costs two steps since every nonterminal has a same-order native neighbor.

## Exact structure of a series gain

Let $S$ denote the available licenses. Each leg contributes a sum of units indexed by required sets $K$ with price
\[
 [K\subseteq S]\left(1-\sum_{i\in K}\tau_i\right)_+.
\]
Only $A,B,C,AB,AC,ABC$ are required. The table counts legs excluding delivery, which never gains here.

| Unit or units on a leg | Separate | Coupled |
|---|---:|---:|
| A | 269 | 98 |
| B | 142 | 18 |
| C | 213 | 18 |
| AB | 880 | 3 |
| AC | 558 | 1 |
| ABC | 43 | 1 |
| A and B independently | 113 | 0 |
| A and C independently | 71 | 0 |

Subtract lower-subset contributions in the eight exact distance columns. This gives the table. On a single-unit leg any shorter route requires every license of that unit, and a route exists using exactly those licenses once. For the last two rows the two-step saving requires both and each one-step saving uses at least one of the corresponding singles. This proves the toll formula for all nonnegative prices. Subtract the fees in $S$ once from the entire gain. Taking the maximum over subsets automatically removes unused offers with a positive fee. A tie among zero fees may still name unused available offers.

A list using only the order of site 3 can deliver with one inventory kind at the optimum, including its C gains. The direct distances restricted to that inventory agree on all those legs. Visiting the free order of 11 requires a second paid kind for eventual delivery since none of the new exits leaves that component toward delivery under the one-kind restriction. A request using the third order requires it immediately. Deleting the extra inventory and testing reachability verifies both statements for all eight masks. Positive tolls preserve the one-kind result because the only shorter one-kind legs use C alone.

## A uniform sharp stability theorem

Use fixed fees $(2,1,1)$, $\tau_A=\tau_C=0$, $\tau_B=1/N$ for integer $N\ge2$. The same argument applies to real $\tau_B$. **Below $1/5$ the selected set on every series history is exactly the zero-toll answer.** At $1/5$ this already fails. The full collection of tying sets can change at arbitrarily small positive tolls.

Indeed the score at zero is supermodular in $S$. An indicator of containing a fixed $K$ is supermodular, and fixed fees are modular. Hence maximizers are closed under union and intersection. Let $S_0$ be their least set. If $T$ omits any member of $S_0$, the gain in passing from $T$ to $T\cup S_0$ is at least that from $T\cap S_0$ to $S_0$, strictly positive after fees. Write $M$ for the added fees, at most four. The extra units before fees number at least $M+1$. They still beat $M$ when $\tau_B<1/5$. Thus every new maximizer includes $S_0$. An extension of $S_0$ cannot improve its relative score by increasing a toll. Its equality persists at a positive toll precisely if it was tied and gains no extra B-dependent unit. These observations prove both uniform statements.

Five isolated ABC legs gain five at zero, requiring the full set. At $1/5$ they give four, tying no purchase. Four such legs already break the full tie under any small positive toll. To isolate an arbitrary sequence of leg types, route the receipts through a neutral site before and after each example. Sites 6 and 5 respectively have neutral incoming and outgoing rows, including the initial approach. They also allow independent repetitions of every single-unit type.

## Exact minimum storage

The observer reports the purchase decision after any requested receipt prefix, including delivery if stopping now. The second version reports every optimal available set. The optional inventory bit reports whether the minimum physical inventory is two.

| Series toll | One winner, separate | All ties, separate | One winner, coupled | All ties, coupled |
|---|---:|---:|---:|---:|
| $1/2$ | 15,599 | 15,599 | 1,543 | 1,543 |
| $1/3$ | 9,901 | 10,603 | 969 | 1,035 |
| $1/4$ | 8,211 | 9,417 | 808 | 919 |
| $1/5$ | 7,069 | 8,213 | 697 | 800 |
| $0<\tau_B<1/5$ | 6,489 | 7,691 | 637 | 746 |
| Zero | 6,489 | 6,489 | 637 | 637 |

Add 159 and 14 respectively for inventory. To compute these numbers, cap each unit counter at the first count paying strictly more than the sum of its required fees. Once there, enlarging any deficient license set by those licenses always improves it. Further units cannot affect decisions or ties. Minimize this finite additive machine by refining output classes with the color of each successor until stable. For each resulting class count the distinct rows of next classes across possible last receipts. Every class is possible at every receipt by the neutral site and independent unit legs. Distinct count classes can be separated after a neutral reset. Distinct rows in one class admit a receipt leading to distinct classes, and identical rows agree on all future words. This proves minimality. With inventory, a reset also certifies the high-inventory case. Count additional rows attainable from site 3 using only sites of its own order, by direct reachability. [Tests](../test_composition55_threepasses.py) independently check the least-set theorem and actual routes.

## Returning the test to competing offers

Retain LIV's parallel pair using $B=4\to12$ or $2\to11$. Use $C=6\to3$ or $209\to2$ respectively. Select a third offer with gains disjoint and additive across all subsets, unchanged delivery, no new one-kind exit and a neutral reset outside the one-kind inventory. Of 87 and 270 eligible offers these maximize the private leg count, breaking ties by larger site indices. There are 390 and 24 C legs. The old competing counts remain 201 and 34. Here the exact counts for one winner and for all ties agree.

| Toll | Separate | Coupled |
|---|---:|---:|
| $1/2$ | 1,022 | 611 |
| $1/N,\ N\ge3$ | $204N+323$ | $120N+188$ |
| Zero | 611 | 362 |

Add seven and six for inventory. The private C count caps at two and is independently pumpable. For $N\ge3$ take the [six projected row types](campaign54_license_states.md#a-discontinuity-at-equal-tolls) of A and B with multiplicities $1,2,1,4,2N,4N+3$. For saturated C the row counts are $(1,3,8,8,8,8)$ and $(1,3,3,5,4,6)$. For either smaller C count they are $(6,8,13,13,13,13)$ and $(3,5,5,7,6,8)$. Summing gives the formulas. The same count classes suffice for ties. In LIV notation, at $v=2$ the tie occurs at $u=0$. For smaller $v$, while the empty flag holds, only A can tie the empty set and equality is read from the recovered counts. Otherwise the A and B tie is at $u=N$ or 1 for $v=0$ or 1. C ties precisely at count one. Choosing the least mask then recovers the single-answer lower bound. Before the second inventory is reached no gain is possible, so the extra rows are exactly the initial projected rows at the low-order sites.

The two families distinguish two sources of memory. A signal based only on the approach of the two prices predicts divergence in both. The decisive difference is whether one sale displaces another. The [arm release problem](campaign55_releasebill.md) gives a reverse test for future offers. If an earlier commitment can be charged again, the modular fixed-fee argument may fail even without competing legs.
