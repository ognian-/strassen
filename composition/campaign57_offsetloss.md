# A displacement can first hide a different gap after ten known losses

[Forecast](fiftyseven/fivecuts.md) · [Earlier six-loss argument](campaign56_fourlost.md) · [Finite proof and paths](fiftyseven/offsetloss.py) · [Results](../artifacts/campaign57/offsetloss.json) · [Five losses](campaign57_fivecuts.md)

Use the cyclic gap profile $g$ of a public binary weight $s\ge2$ on $n$ dates. An arc of length $a$ contributes $a$ copies of $a$, ending on its final occupied date. Let $Q=\sum g_i$ and $R_i=Q+n^2-2ng_i$. Suppose the surviving dates are known and nonempty. How many dates have to be lost before two records can agree on all surviving displacements yet have unequal surviving gaps?

| Length | Without endpoint | With a common endpoint |
|---|---:|---:|
| through 11 | impossible | impossible |
| 12 | 11 | 11 |
| 13, 14 | 10 | 11 |
| 15, 16, 17 | 10 | 10 |
| every length from 18 | 11 | 11 |

These are minima over the common weight, with both profiles nonconstant. Consequently the six-loss argument extends through **nine** everywhere, and to ten on all but five lengths. A single observed gap fixes the offset if its displacement is also known.

## Strip out the matched arc lengths

In a comparison with unequal totals, interchange the records if needed so that $g_A-g_B=h>0$ on every surviving date. Then $Q_A-Q_B=2nh$. Match as many whole arcs of length $a$ on side $A$ as possible to arcs of length $a-h$ on side $B$, separately for each length and without using positions yet. Write $c$ for the number of matches. At least one survivor implies $c\ge1$. Let the unmatched lengths form lists $A',B'$ of the same size $k$, with sums $x,y$. The residual lists cannot be empty since $y=x+hc$.

**At least $x$ dates were lost.** If length $a$ has $p$ copies on side $A$ and only $q<p$ possible matches on side $B$, at most $(a-h)q$ of its $ap$ dates can survive when $a>h$. For $a\le h$ they all fail. Summing gives the claim. In fact there is an extra $hq$ at each positive deficit with $q>0$.

Every matched pair contributes zero to the difference of the modified moments $a(a-h)$ and $b(b+h)$. The complete modified moments are equal since each side has total length $n$. Therefore
\[
  y=x+hc,\qquad
  v=\sum_{a\in A'} a(a-h)=\sum_{b\in B'}b(b+h),\qquad
  y^2+khy\le kv .
\]
This reduces an unbounded problem to a small enumeration in the loss budget. For $x\le10$ take $1\le k,h\le x$, each partition of $x$ into $k$ positive parts, then $c=1,2,\ldots$ until the last bound fails. Enumerate partitions of $y$ with the required moment, omitting any remaining match. The bound on $h$ follows from $v>0$. No pairs survive below ten. At ten there are exactly three, all with $c=h=1$.

| $A'$ | $B'$ | Matched $B$ length at cost ten |
|---|---|---|
|1, 9|5, 6|5 or 6|
|1, 1, 8|2, 4, 5|2, 4 or 5|
|1, 1, 1, 7|2, 3, 3, 3|2 or 3|

At equality the additional match of lengths $t+1,t$ must have $t$ already in $B'$. Otherwise the dates of length $t+1$ alone cost at least one more, by the deficit argument even if $t+1$ also occurs in $A'$. Thus $n=11+t$. This also proves $n\ge12$ at **any** cost because $x\ge10$ and the matched length on side $A$ is at least two.

The [enumeration](fiftyseven/offsetloss.py) now tries each of the seven full length pairs in every order and rotation. Duplicate occupied sets are counted once. Joining records by a date and its displacement counts exactly the agreements, including pairs with one survivor. For a common endpoint retain equal
\[
               B(t)=\sum_{i=0}^{s-1}3^{s-1-i}2^{t_i}\pmod{3^s},
               \qquad t_0<\cdots<t_{s-1}.
\]
This gives precisely lengths 15, 16 and 17 at the common endpoint. The archive includes every step of one positive incoming path on each side for those three lengths. The controls rerun the six-loss exclusions at lengths five through ten.

## One endpoint proves all the remaining upper bounds

Put $y=n-11\ge1$ and take occupied triples
\[
                     (y,y+9,y+10),\qquad (y-1,y+5,y+10).
\]
Their arc lists are $(y+1,9,1)$ and $(y,6,5)$, with squared length difference $2n$. Thus dates $0,\ldots,y-1$ have equal displacements and gap difference one. Their incoming numerators differ by
\[
          2^{y-1}(9+3\cdot64\cdot15)=27\cdot107\cdot2^{y-1}.
\]
The first numerator is $2^y(9+3\cdot512+1024)\equiv2^n\cdot26\bmod27$. Hence both paths can end at **26 for every length**. Equivalently, take the two positive length-12 paths in the archive and prepend $y-1$ zero steps, repeatedly doubling their starts. This last description verifies positivity without a size-dependent choice of endpoint.

The displaced and physical prices separate even on these tiny residual lists. Length 13 admits the ten-hole layout before fixing the endpoint. A common endpoint then costs one more erasure. By length 18 that premium is gone because ten holes fail even before the endpoint is prescribed.
