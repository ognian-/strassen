# LXI · Where local obligations must be served together

[Forecast](sixtyone/observations.md#two-coordinate-consistency-and-intermediate-disclosure) · [Experiment collection](campaign61_observations.md)

## Two Pappus coordinates beat the one-coordinate barrier

[Exact comparisons](sixtyone/observations_glue.py) · [All omission types, local inequalities and two physical returns](../artifacts/campaign61/observations_glue.json)

On the [same 84 early purchases and 18 compulsory requests](campaign60_observations_design.md#pappus--a-sharper-excess-and-a-limit-on-the-local-method), at asymptotic early rate at most one bit the relative excess of the leaf count above $6^n$ must be **strictly greater than $1/248$**. The former lower bound was $1/252$, with $1/251$ beyond reach of the local mean-budget proof. We keep its exact prices. What changes is the compulsory incidence of expensive slices in another direction.

Fix all requests except one. Retain all leaves serving those fixed requests, counting multiple uses of one omission separately. Let $m$ be their number. Each remaining omission is R, meeting three radius pairs, M, meeting one pair and two exceptional lines, or T, meeting only exceptional lines. Some T meet just one. Let $h$ count M and $u$ count R. An exact six-slice is a partition with no M by the [six-partition theorem](campaign58_reverse.md#the-nine-site-comparison). Call a seven-slice with six M and one R **type I**. It covers each radius pair exactly once and has three units of excess coverage on exceptional requests. Every other slice of size at least seven will be charged separately. On such a slice write
$$
     b_0=m-6,\qquad d_0=h+3u-9,\qquad t=2b_0+2d_0+h .
$$
Here $d_0$ is excess coverage on radius pairs. A request covered by $k$ leaves has $k-1$ excess units.

### A counting inequality on each 18 by 18 plane

Fix two coordinates $x,y$ and fix the other requests arbitrarily. Write $I_x$ for the number of type I slices varying $x$, and $B_x,D_x,H_x$ for sums of $b_0,d_0,h$ over separately charged slices varying $x$. Define the corresponding quantities for $y$.

Of the $3I_x$ excess units on type I slices, at most $3B_y$ lie on a separately charged $y$ slice, since every leaf covers at most three positions. Six-slices contain no excess. At a cell of positive excess on **two** type I slices both requests are exceptional. Every serving leaf must use M on both axes. With $k$ leaves we have $2\le k\le4$, hence $k\ge4(k-1)/3$. This gives at least $4(I_x-B_y)$ incidences of a cell with a serving physical leaf.

For each such incidence follow that leaf to its unique radius pair in coordinate $y$. Its new $x$ slice still contains its M. A six-slice is impossible. The number of type I $x$ slices at a $y$ radius is at most $D_y/3$, because all three of their excess units lie on separately charged $y$ slices at radius positions. They contribute at most $2D_y$ M letters in total, the other charged $x$ slices at most $H_x$. Each retained leaf at its new position can account for at most four original incidences, two choices of exceptional request per coordinate. Consequently
$$
 I_x\le B_y+2D_y+H_x .
$$
Add the reversed estimate and $B_x+B_y$. The total of $m-6$ over both directions is at most the sum of $t$ over the separately charged slices. Summing over planes counts every slice the same $n-1$ times. The inequality holds for all $n\ge2$. In particular the proposed mixture of six-partitions and type I slices alone cannot occur with a positive fraction of the latter.

### Reuse the prices, charge the forced departures

Use exactly the integer prices $r,d,b,a,A,f,F,s$, denominator $N$, six-product $G$ and seven-product lower bound $C$ in [LX](campaign60_observations_design.md#why-the-extra-distinction-helps). Assign each request tuple to one serving leaf. For every separately charged slice its product of eighteen unnormalized prices is at least
$$
              G(C/G)^{m-6}(7/5)^t .
$$

Indeed among $h$ M let $j$ occur under a parent of shape $3,3,0$. At most $y=\min(2j,9)$ exceptional requests can receive $d$. At most $l=h-j$ pairs can receive less than $r$. For $m=7,8$ require $h+3u\ge9$, $2h+3(m-h-u)\ge9$. A lower bound is
$$
      r^{9-l} b^l d^y f^{2k}F^{9-y-2k},
$$
with $k=0$ except for $m=7,h=5$. In this case necessarily $u=2$ and set $k=\max(0,9-y-l)$. If all $l$ cheap pairs cost $b$, at least $k$ of those M must each take both their exceptional requests at product at least $f^2$. If fewer do, the gain from one replacement is at least $s/b>(f/F)^8$ and $k\le4$. The checker compares integer powers for every one of the 95 parameter choices and checks the price tests on all 1,680 individual omissions under actual purchases. For $m\ge9$ use $(bd)^9$ and $t\le 8(m-6)+m\le11(m-6)$. The inequality holds at nine and the comparator decreases.

Combining with the old six and type I bounds and the plane inequality allows $C$ to be replaced by $7C/5$ **on average in logarithms**. For uniform independent requests the mean of $m$ is at most $6(1+\eta)$ when there are at most $(1+\eta)6^n$ leaves, since each leaf covers at most $3^{n-1}$ choices of the other requests. Conditional on the parent word, the entropy of each request coordinate is at most the expectation of minus log normalized price. Sum and subtract from $n\log_2 18$. At $\eta=1/248$ the integer comparison is
$$
         9^{18\cdot248} G^{242} (7C)^6 > N^{18\cdot248} 5^6.
$$
This forces early rate strictly above one, with a fixed margin persisting on a neighbourhood.

**Reverse check.** Take either of the LX physical seven-covers and multiply by the actual six-partition. All 324 joint requests are served by 42 leaves. One direction has eighteen type I slices. The other has fifteen exact sixes and three slices of size twelve. The obstruction is precisely to counting the beneficial direction without paying for the other. The construction bound $2\cdot6^n-4^n$ remains. Improving it would need simultaneous parent assignments, beyond these necessary conditions.

## Revealing just the first retirement type suffices

[Checker](sixtyone/observations_clocks.py) · [Policies and receipts](../artifacts/campaign61/observations_clocks.json)

Use the [same 37 stocks and 148 games](campaign60_observations_dates.md#1-two-messages-one-game). The sender learns only the type $c=0,1$ of the first loss before choosing the second label. The receiver still sees the history. **Every alphabet frontier equals the fully public one.** The previous blind inequalities therefore measure the price of this one distinction.

On an early block of maximal unraised masks with a common feasible no-loss thread, project each mask to categories $1+c,3+4c+j$ for $0\le j<4$. The late alphabet must cover as many distinct projections as occur, separately at each type. Sending the projection works since each first attack of the type has no other possible terminal category. Conversely, if two different projections share the same answer, keep that common continuation after every attack of this type. Use either member's policy on the other type. This realizes its mask enlarged by the other's bits on the first type. For at least one of the two masks the enlargement is strict, contradicting maximality. At no loss the common thread already works on both.

Full public disclosure is a lower bound. If the two historical clocks agree, use the blind policy. At the eight remaining budgets, test subsets of the old attainable early blocks, so a legal common thread is guaranteed. Partition by taking each acceptable subset containing the first remaining mask and minimizing the cost on the rest. The archive gives each subset, a containing thread index by its original block mask, and its projections. All three strict budgets on ABABA moves and all five on repeated ABABA names attain the public bound. Extension from the maxima, the raised cases and the common policy on 144 and 640 are unchanged. The Pappus test above asks if one can use locally cheap choices simultaneously. Here the shared thread makes the two local projection counts sufficient.

## Both ends of the physical walk

Use the actual [LIX end-3 histories](campaign59_calendar.md#physical-order-first), including all 31 losses and forwarding. For $n\ge2$ write $E$ for two-swap parents, $L$ for leaves. The first count is always the optimum $2^n$. All constructions below lift by the same words. The checker verifies disjoint full coverage and physical prefix counts for $n=2,3,4$.

### A second extra parent

At $E=2^n+2$ the exact minimum is
$$
          L=8^n-2\cdot5^{n-1}+3^{n-2}.
$$
The compulsory X,Z words have singleton leaves only. A parent with $k\ge2$ W positions saves at most $(2^k-1)5^{n-k}\le3\cdot5^{n-2}$, while a single W with any X saves at most $4\cdot5^{n-2}$. These bounds already suffice together with the old one-extra saving $5^{n-1}$.

Thus take two parents each with one W and the remaining positions Y,Z only. A child represents an edge on full requests with two ends. The greatest saving is a maximum matching, since singles are available and in any nonempty connected component the number of vertices minus the number of edges is at most one. At equal W positions the parents repeat at least $3^{n-1}$ edges. At different positions there are at least $3^{n-2}$ disjoint pairs of conflicting edges. Choose a common ordinary letter from $c,d,e$ in each remaining position. At the two W positions take the unique compatible choice of $u$ or $v$ from the other parent. Each pair loses one saving. For $WZ\ldots Z$ and $YWY\ldots Y$ exactly those conflicts occur, so taking the first edges and then every compatible second one attains the bound.

### More parents deleted from the seven-letter solution

Let $E=3^n-h$. The following prices are exact.
$$
 L-7^n=
 \begin{cases}
 2h-1&1\le h\le n,\\
 2n+2+4k&h=n+1+k,\quad 0\le k\le\binom n2-\lceil n/2\rceil .
 \end{cases}
$$
Collapse $u,v$ to a star. Group the resulting words by star set $S$, with $m=n-|S|$ ordinary positions. To serve such a word with one leaf, W positions must equal $S$ exactly. A parent covers at most $2^m$ of the $4^m$ words on $a,b,d,f$ there, because X,Y,Z each contain two of these letters. Thus each missing parent from $2^m$ in this group costs at least $2^m$ excess leaves. The positive deficits sum to at least $h$. In an $m=1$ group missing both parents costs at least six excess leaves on the six ordinary letters.

The cheapest deficit is the all-star omission at one, then the first in each of $n$ one-position groups at two, then prices at least four. Once $h\ge n+1$, attaining the resulting bare bound would require absence of the all-W parent and at most one surviving parent in every one-position group. Two leaves covering the all-star word would have to be complementary half-cubes, splitting along the same axis. They require two surviving parents there. This forces the extra unit.

To attain the prices start with X on $abc$, Z on $def$, W on the star. Delete all-W. Delete X in $\min(n,h-1)$ one-position groups. At the second stage delete XX on $k$ pairs, leaving a graph of undeleted pairs covering all sites. A matching and one more edge if necessary ensure this. Assign $c$ to Z in depleted groups. For each missing one-position $a,b$ split a star in an undeleted adjacent pair into $u,v$. For a missing two-position $a,b$ word split any remaining star. All these corrections use surviving parents. Split the all-star word on a complete one-position group if one survives, otherwise into the three parts $v\ast,uu,uv$ in the first two coordinates. Choose their pair among undeleted ones. This costs exactly the stated bill.

The elementary counting test suggested by the short triangle lines thus needs a compatibility correction even on the first complete layer of deletions. Conversely the seven-letter walk gives a reason to require **one simultaneous receipt** from the three triangles before accepting a small independent price.

## What the nine essential parents cannot buy for 49

[Preparation](sixtyone/observations_triangles.py) · [Local recursion](sixtyone/observations_triangles.cpp) · [Every budget count and first surviving vector](../artifacts/campaign61/observations_triangles.json)

The three-triangle endpoint remains **49 or 50** with nine parents. There is a concrete gain on the [190 difficult essential lists](campaign59_interior.md#charging-shared-requests) of LIX. An essential parent has at least one request that no other parent can cover, even before choosing its children. The earlier saved lists in this experiment have total private cost at most 48. We do not assume listings stopped at 48 exhaust every instance at 49.

Keep all 729 joint requests and all 64 possible children under each parent. Assign any selected premium requests to eligible parents first. Compute for each parent the minimum number of children covering its assigned and private requests. If the total is $49-s$, enumerate all $\binom{s+8}8$ allocations of the remaining budget. It is safe to spend all slack since each budget is an upper bound. Test a vector as follows.

1. For each parent at its minimum, keep the union of **all** children participating in some local optimum. A child qualifies iff taking it first leaves a cover one cheaper. In the minimum-cost recursion one may discard a child subsumed on the local requests. When testing eligibility of a first child one must reinstate it, as it may reach a different shared request. With any local slack, give away the entire parent scope.
2. Reject if a local requirement is over budget or a joint request has no eligible parent. If only one eligible parent remains, force that request there. Reprice all new requirements and repeat to stability.
3. On the regular lists of private cost 47 and 48 also take the first five remaining binary choices by request order, or all if fewer. Test both forced assignments separately through step 2. Failure of both for even one choice excludes this budget. Combining successes of separate tests would be unjustified.

This is a necessary test. A local calculation keeps up to the first 64 compulsory requests. When the recursion would grow beyond 10,000 saved subproblems, it instead allows cost zero and the whole scope. Both changes are relaxations. The ledger records how often a relaxation was triggered while pricing each regular list, and cumulatively while sharing the cache across the premium assignments of the exceptional list. A cheaper estimate cannot discard a genuine supplier. In particular a restricted optimum tight at the budget includes every possible first child from a feasible unrestricted purchase. Repeating until no new request is forced terminates since the mandatory sets only grow.

| Regular private charge | Lists | Immediately impossible | More eliminated | Still open by this test |
|---|---:|---:|---:|---:|
| 44 | 3 | 0 | 0 | 3 |
| 45 | 6 | 0 | 0 | 6 |
| 46 | 8 | 0 | 0 | 8 |
| 47 | 103 | 0 | 38 | 65 |
| 48 | 69 | 10 | 25 | 34 |

Across 13,407 budget vectors, 7,034 fail at installation, 3,861 more fail on repricing or the binary checks and 2,512 survive. The ten immediate list exclusions coincide with private price plus the previous independent extra-owner bound exceeding 49. **63 additional lists** are excluded completely. For example on promoted list 569 at cost 47 with two extra owners necessary, the individual owner test allows equality at 49. Of 45 budgets, 39 fail immediately and the remaining six fail on joint constraints.

For the exceptional private bill 39, assign the nine premium requests at the [original tariff](fiftynine/nine.py) in all $3^9$ ways. Under the 36 label and coordinate symmetries preserving the list there are 619 representatives. Split the allowed budgets after these compulsory assignments. Of 15,711 vectors on the representatives, 5,836 fail at installation, 6,522 more on iteration, 3,353 survive. This excludes every budget on 68 representatives, **2,220 labelled assignments**. The orbit calculation restores 108 assignments of charged minimum 47 and 2,112 of charged minimum 48 among these exclusions. We have no inference of feasibility for any of the other 551 representatives.

The reverse test rebuilds both literal controllers, checking that the two-site parent extends to the three-site child in each coordinate and covering all 729. The [nine-parent upper bound](campaign60_observations_design.md) uses 50 leaves. Its fifth parent in sorted order has zero private requests. An exclusion restricted to essential parents could miss it. The [23-parent comparison](campaign59_interior.md) has 29 leaves and exactly 693 requests with one supplier, 18 with two and 18 with three. It retains the sharp leaf price at this parent count. Earlier bounded exploratory searches on the nine-parent instance did not yield a 49-leaf purchase or a global rejection. Coverage, parent counts and joint feasibility are distinct tests here.

The Pappus planes charge unavoidable joint excess across adjacent slices. Here the comparable experiment uses overlapping suppliers under a single budget. The converse next test is to mark a shared request in each Pappus plane, charge its permitted parent before averaging and check whether both one-coordinate bounds can still be tight. On the nine parents take two simultaneous binary decisions, preserving the full leaf lists, and restore lists of private price **exactly** 49 before attempting a global exclusion.
