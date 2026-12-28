# Four-gap paths reduce the overhead for fixed weight-two panels

[Measurement rules](campaign54_rulers.md) · [Earlier three-gap construction](campaign55_halfprice.md) · [Forecast](fiftysix/ruler_extension.md) · [Packing and checks](fiftysix/fourwidth.py) · [Archive](../artifacts/campaign56/fourwidth.json) · [Tests](../test_composition56_fourwidth.py)

A fixed saving $r$ means recovering two occupied positions on a circle of $n$ dates with $n-r$ purchased readings. Keep separate prices for cuts and stem marks as in [LIV](campaign54_rulers.md#1-the-distance-condition). Let $T(r)=r(r+1)/2$. For every $r\ge8000$ it suffices to have
\[
             n\ \ge\ T(r)+5r/12+260 .
\]
This reduces the previous sufficient linear overhead $r/2$ by $r/12$ asymptotically. The previous constants still apply on small calendars. The proof treats even calendars explicitly.

## Construction

A path of gaps $(g_1,\ldots,g_s)$ means a bin with $s+1$ unmarked dates at the cumulative positions starting with zero. Its width is $1+\sum g_i$. Use the individual gaps $1,\ldots,r$ exactly once. It suffices to make all nonempty consecutive sums distinct over all paths, and to avoid antipodal unmarked pairs on an even calendar.

Let $q\ge r/5$ be least with $q=5\bmod6$. Write $q=2m+1$, so $m=2\bmod3$. Take the first $q$ gaps as singleton paths. For $1\le i\le q$, put $j=i+m$ reduced into $1,\ldots,q$, and take the list
\[
       a=q+i,\qquad b=4q+i,\qquad c=3q+j,\qquad d=2q+j-1.
\]
At $j=1$ replace $d$ by $3q$. Now each of the four blocks of $q$ consecutive integers is used exactly once. Break the lists with $j=1$, $i=1$ or $b>r$ entirely into singletons, omitting values above $r$. This affects at most 31 lists.

For the other lists split off the last gap as a singleton if
\[
       b+c+d\ge11q+2\quad\text{and}\quad b+c+d\text{ is odd}.
\]
Here is the arithmetic that makes so few splits sufficient.

1. The outside sums are $5q+2i$ and $5q+2j-1$. The inside sums are $7q+i+j$ with $i+j$ filling $m+2,\ldots,3m+2$ once by alternating parity across the wrap. Hence the pairs are disjoint, above $5q$ and at most $8q+m+1$.
2. Put $e=0$ before the wrap and $e=1$ after. Triple sums have the two forms
\[
     A_e=8q+3i+m-eq,\qquad D_e=9q+3i+2m-1-2eq .
\]
All exceed the largest pair. Within each family residues distinguish its two stretches. For the cross comparisons $D_1-A_0,D_0-A_1,D_1-A_1$ the constant parts are $-m-2,5m+1,m-1$, all nonzero modulo three. The ranges of $A_0$ and $D_0$ only touch at $10q+1$ and the latter endpoint used the discarded $i=1$.
3. Totals $10q+2(i+j)-1$ are distinct odd integers starting at $11q+2$. Both $A$ stretches and $D_1$ end below this. The remaining $D_0$ ends at $11q+m$. Its steps have size three, so odd values in the offending range have spacing six. At most $\lceil m/6\rceil$ splits remove them.

These comparisons continue to hold if paths are shortened or split, since every retained interval occurred before the split.

## Packing without antipodes

The following details justify a uniform constant, including the possible asymmetry near a wrap. Group surviving lists by wrap, parity of $i$ and split decision. In each of the at most eight groups pair successive lists, breaking an unmatched last list entirely into singletons. Within a group the indices differ by two between partners, since the decision changes at most once in each parity stretch and the discarded indices are at ends. Pair like parts of split lists. Corresponding gaps now differ by two in the same direction. Put all exceptional singletons above $q$ aside. There are at most $4(31+8)=156$ and at least one. The number of bins is at most
\[
   2q+\lceil m/6\rceil+3(31+8) \le 5r/12+131.
\]
The right side uses $5q-r\le29$.

Let $H$ be the sum of widths of the exceptional singletons. Choose the least odd $k\ge41$ with $T(k)+k\ge H$. Then $41<k\le q$ since $q\ge1601$, $H>q$ and $H\le156(5q+1)$. Put the large exceptions in tail A and the singletons $1,\ldots,k$ in tail B. Their width difference $D=T(k)+k-H$ is less than $2k+1$. When $D>2$ move $\max(1,\lfloor D/2\rfloor-1)$ to the very end of A. The tail widths then differ by at most two.

Pair the remaining small singletons consecutively. Place all paired bins in two lists by assigning the longer bin of each pair to the shorter list, ignoring offsets. The width difference stays at most eight. Within each pair it changes monotonically, so starting B twelve later than A puts every corresponding hole in B between four and twenty sites after its mate in A. The only other adjacent spacing smaller than 42 on either list is the unit step between bins, with no two consecutive unit steps. Thus no other hole can coincide.

Start A's tail 24 sites after its regular part. Begin B's tail immediately. In every $k+1$ consecutive positions there are at most three holes from A's tail, since each large singleton exceeds $q$ and the only possible short singleton is last. With B's next position $u$ free and more than six gaps remaining, choose a remaining $j$ with both $u+j$ and $u+j+1$ free. At most six choices fail. For each of the last six gaps slide both ends forward by the least amount avoiding A. Among seven consecutive shifts at most six fail, so at most 36 sites are added in total.

Before adding blank sites the lists differ by at most ten. The larger addition is at most $12+36=48$. Thus twice the larger final width is at most $T(r)+5r/12+131+10+96$, within the stated bound. Use opposite half-calendars for even $n$. On an odd calendar concatenate with the same offsets and pad. Every path has a paid cut at its first hole. Buying stems everywhere outside the holes gives exactly the claimed saving.

## A sharper necessary condition

Keep $h$ two-gap intervals and let $b$ count just paths with at least two gaps. Such paths contain $h+b$ gaps, of which $2b$ are endpoints and $h-b$ internal. In the sum $H_2$ of adjacent sums these occur once and twice respectively. If the total of the $r$ distinct individual gaps is $T(r)+\delta$, monotone assignment shows
\[
 H_2\le2(T(r)-T(r-h)+\delta)-b^2.
\]
Indeed on consecutive integers the ideal double copies of the top $h$ lose one copy of each of the lowest $b$ and gain one copy of each immediately below. This loses $b^2$. Extra displacement contributes at most $2\delta$. As $H_2\ge T(r+h)-T(r)-\delta$ this gives
\[
 b^2\le D=\tfrac12 h(2r+1-3h)+3\delta.
\]

For completeness this improves the asymptotic lower correction too. In the regime of [the LIV harmonic argument](campaign54_rulers.md) with $h\ge10^4$ and $\delta\le h$, suppose $D/h^2\le\epsilon=10^{-7}$. Use **all** the nonsingleton paths. Now $b/h<1/3000$. Form $S_j$ from all individual gaps and all interval sums of two through $j$ gaps on those paths, with $J=r+(j-1)h$. The number of missing terms is at most $T(j-2)b$ for $j\ge2$ because the two-gap count is exact. The sum of the $i$-gap lengths is at most $iH_2/2$ for $i\ge2$. Each internal gap appears at most $i$ times and each endpoint at most once. Hence, as in LIV, the excess over $T(J)$ is bounded by $T(j-1)D$.

At frequency $3\pi/h$ compare a cosine sum on $S_j$ with the one on $1,\ldots,J$. After division by $h$, the Lipschitz bound and missing count give the error
\[
 F_j\le10T(j-1)\epsilon+(10j+6)T(j-2)b/h
\]
since $r/h\le1.5+\epsilon$. For $S_1$ and the one-gap sum of the active paths take $F_1=10/h+b/h$. The latter sum includes $h+b$ gaps, which need not be the top $h$. To justify the replacement, the total difference between the top $h$ gaps and the $h$ largest active ones is bounded by $D$. Indeed the degree assignment bound applies to the actual active list with its bottom $b$ endpoint replacements, giving $H_2\le2\sum_{\rm top\ active}x$. Thus add $10\epsilon$ to $F_1$ to cover the possible displacement.

Use the same seven-term sum of squares as in LIV, with ideal cosine bound $-0.21$ at each lag. There are now $h+2b$ marks, so the normalized upper bound on the nonnegative square sum is at most
\[
 -1.82+5256/3000+(2100+220)\epsilon+220/10000<0.
\]
Thus $h<(2r+7)/(3+2\epsilon)$. If $\delta>h$, the calendar overhead already exceeds $r$, and bounded $h$ only needs the elementary estimate. This improves the necessary linear coefficient to $1-2/(3+2\cdot10^{-7})$. There remains a gap to $5/12$. The computation tests the sufficient side through every truncation at the first scale and on a sequence ending at a saving of 100,000. It checks every distance and both lists directly.
