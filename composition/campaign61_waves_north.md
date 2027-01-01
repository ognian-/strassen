# Two deadlines on the north ray

[Seam checks](sixtyone/waves_north.py) · [Lift records](../artifacts/campaign61/waves_north.json) · [Second mark](sixtyone/waves_mark.py) · [All late menus](../artifacts/campaign61/waves_mark.json)

## A shorter time to mandatory disclosure

In the [LX common-witness problem](campaign60_north.md#every-gap-can-force-a-cut), every grid point needs its own name by a past length of

$$
             (2+\log_2 3)b+O(1).
$$

This replaces the sufficient $11b+300$. The witness uses the original strict bands, a single next report 0, the odd successor ban if requested, and applicability separately at every **real** seam before any sharing is imposed. As in LX, a probe of a shifted band is stronger than observing its union with the opposite shift. Data about the legal domain at this deadline need not supply a common start.

Here is a uniform rounding argument. Write $\beta=2/3$, $H=2^{-b-2}$ and set $q=11$, $\lambda=\beta^q$, $w=2\lambda$. Define $m(u)$ to be the first age $m$ with

$$
 T=\lfloor\log_6(2^m)\rfloor,\quad m-T\ge b+14,
 \qquad D=u2^{m-b}/288\ge4 .
$$

Choose $k=m(w)$ and $j=m(B)$ for $B=w\beta^k$. For any adjacent gap from $pH$ to $(p+1)H$, make the two LX choices within these narrower ranges.

* From clip $+1$ at age $k$ choose $R=\lambda P$ with $9P/4-2=U\in H(p+3/4,p+7/8)$. Require room $w\beta^t$ below its trajectory $t$ dates earlier.
* From clip $-1$ at age $j$ choose $l=1-B(P+N)/2$ with $2-9N/4=V\in H(p+1/4,p+3/8)$. Require room $B\beta^t$ above its trajectory.

For either selection, the target interval of length $\ell=uH/36$ lies within $u$ of 0 or 1. Its odd grid at denominator $2^m$ has at least $D-1$ points. Each has a unique path by the [backward displacement rule](campaign60_north.md#how-many-thresholds-survive). The original clip has ample room and the terminal point satisfies the required clearance. Count possible failures at intermediate dates in two ways.

1. For $1\le t\le T$, propagating the opposite clip along the same final $t$ translations gives a point $c/2^t$, $c$ odd, within $u$ of the target point on a fixed side. Thus the possible values lie in an interval of length $\ell+u$, within $2u$ of the specified integer. Even one requires $2u2^t\ge1$. There are at most $3u2^t$ by odd spacing. For fixed $c$, the scaled terminal numerators differ by multiples of $2\cdot3^t$, since subtracting the propagated clip leaves $3^t$ times an odd integer. This admits at most $1+D/3^t$ target points per $c$. The sum is bounded by $6u2^T+6uD$.
2. For $t>T$, count the possible offending ancestors. At age $m-t$ the boundary strip of width $u\beta^t$ contains at most $u2^m/3^t$ odd grid points, using also the minimum distance to the clip. Descendants of a fixed point differ by integer multiples of $2^{1-t}$ from their translation sums. This gives at most $1+\ell2^{t-1}$ in the interval. Summing excludes at most $u2^m/(2\cdot3^T)+2uD\le3u2^T+2uD$.

Together the excluded count is at most $9u2^T+8uD<D/2$, using $m-T\ge b+14$ and $u<1/32$. This proves both choices exist without a bound on the number of grid probes.

The second path reaches $(l,1)$, the first then takes it to $(-\lambda N,\lambda P)$. The clearances keep the ends, and the two inner ends exclude a second component as in LX. Expand by $q$ zero translations, then split by $\pm2$ to the same last letter 0. Only translation zero works on the next 0. One branch covers $s<U$ and the other $s>V$. They overlap on real seams but neither covers both adjacent grid points. This forces that cut. The past length $2+j+k+q$ has the asserted slope, since $k=(1+\log_3 2)b+O(1)$ and $j=b+k\log_2(3/2)+O(1)$. Padding by initial zeros works as before.

The exact replay propagates complete interval unions, including any earlier split, and checks positive odd integer starts on **both** sides of every tested gap by squared inequalities. At resolutions $0,1,2,3,4,5$ all 126 gaps pass at respective lengths **64,67,71,75,77,82**. The extreme and central cuts at 16, 32, 64 pass at 121, 178, 293. Each lift also checks the next report. The finite demonstration tries a bounded neighborhood of the midpoint. The counting proof supplies general existence, and leaves the first possible past length open.

## Withhold only the second mark

Now use the [four physical switches](campaign60_north_strip.md#the-actual-four-digit-edits) with their exterior obligations. Retain all 3,404 settings selected at precision four and retest that *same* population at five. The encoder sees the four cuts and first optional mark before list 189. Only after that list is the second optional mark supplied to the encoder. Neither message depends on the switches. At the end recover the entire decision table and, if requested, a fitting polynomial for each successful mask. The receiver may retain all the switch values here. The cost concerns the two messages. The nodes of two or more settings must be fitted jointly at each passing corner of any common message. A third, stronger service also preserves the minimum individual degree at **each** corner.

| Precision | Late labels alone with no early message, Boolean | Joint polynomial | Preserve individual least degree | Worst late counts with complete early disclosure in that order | Worst late with one extra degree |
|---:|---:|---:|---:|---|---:|
|4|6|15|93|3, 3, 6|5|
|5|5|15|93|3, 3, 6|4|

The 600 early settings induce 50 distinct menus of four to six possible final node lists. At both precisions 184 early settings need three late labels for joint polynomials even though the Boolean answer only needs two. For exact degree the price is the full number of possible lists at every prefix. Indeed all 93 final lists are pairwise incompatible. For each law group only identical individual tables, including the degree vector under the strongest law. Check each potential identification by applying the [Newton test](campaign60_north_strip.md#what-the-enumerator-certifies) to the entire node union. Under the one-extra law the degree may be at most one above the **smallest** individual one. The solver starts with a clique of pair failures and searches increasing label counts from that bound. It assigns whole feasible blocks, trying one new empty label by symmetry. A failure at a block persists on extension. The extra-degree variant was priced on the 600 early settings only.

**The fifth digit can save a bit.** The eight worst early settings at four digits share menu 68, 71, 72, 73, 74 in the receipt. The switches choose abscissae $86,96,101,151$ in order, and only 101 has nonzero ordinate, 125. The fixed mark is $(253,343)$. Compare the two second marks $(265,0)$ and $(297,0)$, lists 71 and 73. Both answer tables are $abcd$ at both precisions. The union needs degree five at mask 13, i.e. entries 785, 852 of list 189 and 916 of 190 chosen with 809 off. Individually the two degrees there are 3 and 4 at four digits and 4 and 4 at five. The degree-five union becomes affordable with one spare degree. The other fifteen masks already permit the merge under this law, so five late labels become four. Erasing 916 changes that very comparison to mask 5 with degrees 3, 3 and 4 already at four digits. This returns the distinction to a physical edit.

### Where to put the bits

For the strongest service, every early label names a set of possible node lists of size at most the allowed late alphabet $L$. It must contain whole menus. Conversely such a covering gives a code. Here are exact minima at either precision.

| $L$ | 6 | 7 | 8 | 9 | 10 | 16 | 32 | 64 | 93 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Early labels | 40 | 25 | 18 | 15 | 10 | 7 | 4 | 2 | 1 |

The menus split into ten disjoint components of five menus each. The component unions have sizes 8 twice, 9 three times, 10 five times. Enumerate the 52 partitions of five menus in each component and take the sorted union sizes of their parts. A shorter list bounded coordinatewise by the corresponding entries of a longer one dominates it. Pack one surviving list per component, memoizing sorted remaining capacities and rejecting branches that cannot accommodate even the remaining component totals. Different components have disjoint supports. If two parts of one component use the same bin, their union also fits. Conversely a feasible code induces such a partition by its actual early labels. This proves the search exact. The archive checks disjointness and computes the table directly.

Seven fixed bits suffice when four arrive late and three early. The reverse split would give just sixteen early labels and needs eighteen. The prediction that both splits would fail was too strong. A short late alphabet can force substantial duplication even when every final edit and polynomial is unchanged.
