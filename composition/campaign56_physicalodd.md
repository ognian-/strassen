# When the signed diagrams occur on actual integers

[First protocol](fiftysix/integer_contract.md) · [Predictions before the new census](fiftysix/physical_contract.md) · [Panel](fiftysix/physicalodd.py) · [Counts and labelled witnesses](../artifacts/campaign56/physicalodd.json) · [Checks](../test_composition56_physicalodd.py)

**On either new band a single dated shortcut observation realizes every oriented primitive direction. Across all arithmetic progressions, all centres and all scales, individual binary digits cannot realize even one.** The date is measured from the first split of the progression. Prime marks yield the same diagrams on extended bands, including the first response nine adjacent moves away from the original clock.

## What counts as a witness

Take $N=2m$ sites, each carrying a bit. Use the [LV integral columns](campaign55_oddmotion.md#integral-coordinates-for-the-odd-part) $C$ supported at weight $m$. They are invariant under rotation, odd under reflection, with every marginal of order below $m$ zero. Every nonzero orbit on these two boards has period $N$. A physical record supplies **all** its cyclic starts once. For a difference $Cu$ take $|(Cu)_x|$ records of each least orbit representative $x$, placing them on the side given by the sign. Use the first records in the corresponding labelled list, each stored as radius, start and actual low-bit-first word. Different tests may reuse the same data. The two sides of any one test are disjoint.

At radius $r$ divisible by $m$, let $h=4r/m$. Test all $j=1,\ldots,h$ and both $c=1,2$ with labels
\[
 (2r-1)^2+c+j-1+ih,\qquad 0\le i<N.
\]
The same list on a line realizes exactly the same ordered observations. Reversal exchanges the signs. For prime marks the two centres have identical word histograms. They shift the starts by one, with the last exchanged word all even at both ends since $h$ is even. Each band is independent. A record is an observation of supplied integers, without an inference of angular causation.

## Why depth cannot repair the digit

Any bit of a progression tests membership of $a+ib\pmod1$ in the half-circle $[1/2,1)$. For fixed $b$ the half-open cells of $a$ are sampled by their left endpoints $-ib,1/2-ib$. Their order changes only at $b=j/(2d)$ for $1\le d<N$. The panel uses every such value and a midpoint of each gap, with integer arithmetic. This even admits non-dyadic steps. The union gives 43 and 56 middle orbits out of 80 and 246. Set each forbidden coordinate of $Cu$ to zero. On each board those equations have full column rank, proving impossibility even with arbitrary mixtures of single-bit records. This test permits a different bit on each record, fixed across the sites of that record.

For the shortcut $T(n)=(n+(2n+1)(n\bmod2))/2$ set $q=v_2(h)$. The first $q$ branches agree across all sites. After them the progression still has constant stride $3^e h/2^q$, odd, where $e$ counts the odd branches. Thus modulo $2^{s+1}$ all bases and odd strides bound the attainable parity words after $q+s$ steps. The panel computes this ideal bound and then checks the actual labels at every $0\le s\le10$ directly. Before $q$ all bits at the relevant dates are constant.

| Slots | First ideal positive $s$ | Ideal rank there | Physical rank, first and second bands | First full named basis on both |
|---|---|---|---|---|
|12|6|2|2, 2|6|
|14|6|17|17, 15|7|

These numbers hold for both centres. The first and second bands are 4096–4351 and 5120–5375. At fourteen and $s=6$ only three individual columns fit on the first band and **none** on the second. [Changing the basis](campaign56_witnessbasis.md) attains the stated ranks. The four predictions of first full date and the strict improvement over all digits survive.

## Prime observations and their multiplicities

| Slots | Radii | Starts | Weight $m$ | Middle orbits | Support rank | Named columns fitting |
|---|---|---:|---:|---:|---:|---:|
|12|4096–4351|121088|90|47|0|0|
|12|5120–5375|146916|99|52|0|0|
|12|6144–12287|6289408|3082|80|2|2|
|12|12288–24575|25161728|8675|80|2|2|
|14|4096–4351|86904|40|35|0|0|
|14|5120–5375|107928|36|29|0|0|
|14|6144–12287|4623548|954|232|12|1|
|14|12288–24575|18483660|2627|245|22|19|
|14|24576–49151, filtered|693000|997|244|20|1|
|14|49152–98303, filtered|2814000|3016|246|22|22|

Only filtered bands restrict $210\mid h$. Missing orbits on these bands constrain only the filtered population. Support rank allows unbounded multiplicities, while the last column uses the actual counts. Both twelve-slot predictions hold. At fourteen the first large band **already** supports the last column, earlier than forecast. It is the only named column that fits, though column 18 would work with enough repetitions. At the second large band all directions exist integrally by a basis change. To attain every originally named column the panel follows the registered extensions.

## The first response and the reverse test

All lower inclusion–exclusion queries vanish. For $|S|=m$, the complementary union has response $-g(S)$ on a signed population $g$, since the only middle set missing $S^c$ is $S$. The walk product $\prod_{i\in S}(2x_i-1)$ has response $2^m g(S)$ by expansion. Hence the least possible interaction order is $m$ for each witness. The [shortcut identity](campaign54_bridge.md#which-coordinate-does-an-offset-read) gives $4^{m-1}g(S)$ when the last half in the new clock is $S$. The code also computes offsets by running through every positive representative of the parity itineraries. These are independent of whether the marks themselves came from primes.

| Slots, column | Records each side | Zero-based indices of successive adjacent swaps | Start cut | Offset | Union | Walk |
|---|---:|---|---:|---:|---:|---:|
|12, 0|12|7,8|9|−1024|1|−64|
|12, 1|18|3,8,9|10|1024|−1|64|
|14, 0|46|3|11|4096|−1|128|
|14, 21|9|2,4,3,8,10,9,12,11,10|11|−4096|1|−128|

Every unmoved clock cut gives zero. Minimizing the distance to the supported halves by the [exact LV formula](campaign55_oddmotion.md) excludes every smaller motion radius. All four geometric predictions therefore occur with actual labels. The second row also realizes the missing residue of the [two-scale index five](campaign56_radiallag.md). The last row shows that even a large first motion cost can come from very few physical records. A natural reverse experiment prescribes a direction from a prime deficit first, then minimizes the number of records under a cap on motion.
