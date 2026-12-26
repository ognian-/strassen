# Campaign LIV · Fixed marked panels, distinct distances and harmonics

[Root questions](campaign54_roots.md) · [Two occupied positions](campaign54_two.md) · [Finite proof](../artifacts/campaign54/rulers.json) · [Harmonic bounds](../artifacts/campaign54/rulerharmonics.json)

With two occupied positions, separate eighth and stem purchases and **fixed** questions, the price for the word is
$$
                       n-\sqrt{2n}+O(1).
$$
Adaptation reduces the leading coefficient to $1/2$. This gap arises even though the same universal profile query at zero can open the two searches. The difference is whether the later marks are chosen after learning the separation.

## 1. The distance condition

Pay for $m$ joint eighth queries. Pay for stem queries at every position outside $U$. A single stem hit determines the word. With no joint queries one may leave only two positions unmarked. Assume $m>0$ and rotate one purchased cut to zero. Form half-open bins starting at those $m$ cuts. The saving relative to $n$ questions is $|U|-m$. The necessary and sufficient conditions are as follows.

1. All positive differences of positions of $U$ **within a bin** are distinct across the entire collection of bins.
2. At even $n$, at most one antipodal pair lies entirely in $U$.

Indeed with no stem hit write the positions in order as $p<q$. The measurement at zero gives $d=q-p$. Outside the antipodal case the other answers specify exactly the purchased cuts in $(p,q]$. If that list is empty both positions belong to the same bin. Equal differences from any two within-bin pairs would collide. Otherwise the list identifies both bins. Two different pairs with the same readings then induce equal positive differences in those bins by subtracting the first endpoints and the second endpoints. For $2d=n$ all cuts give the same reading, which proves the second condition. For example, bins of successive spacings $(1,4,2)$ and $(3)$ at length twelve pass the first test and fail the second. The unmarked set is $\{0,1,5,7,8,11\}$ with both $(1,7)$ and $(5,11)$. The bins $(2,3,4)$ and $(1)$ work at the same price.

## 2. Lower bounds from a forest of paths

List the consecutive differences in each bin. Each positive distance in condition 1 is the sum of an interval on one of these paths. Let $r$ be the number of these gaps, $k$ the number of nonempty paths and $h=r-k$ the total number of adjacent pairs of gaps. A bin with only one unmarked position gives no gaps, a bin with none decreases the saving. Thus a saving of at least $r_0$ requires $r\ge r_0$. With $T(r)=r(r+1)/2$ write $T(r)+\delta$ for the sum of the $r$ individual gaps. They are distinct positive integers, so
$$
                 \delta\ge0,\qquad n\ge T(r)+k+\delta .
$$

Write $H$ for the sum of the $h$ two-gap lengths. Together with the individual gaps they give $r+h$ distinct integers. On the other hand each gap occurs at most twice in $H$. Write $A$ for the set of the largest $h$ gaps. Then
$$
 T(r+h)-T(r)-\delta\le H\le 2\sum_{x\in A}x
 \le 2\big(T(r)-T(r-h)+\delta\big).
$$
Let $t$ count incidences of the $h$ edges with gaps **outside** $A$. At least one such incidence occurs for $h>0$, since $h$ vertices cannot support $h$ path edges. Replacing $t$ of the two copies of each top gap by $t$ lower incidences costs at least $t^2/2$. The cheapest replacements use the two lowest copies above the boundary and the two highest below, then work outwards. For $t=2b$ the loss is at least $2b^2$, and for $2b+1$ at least $b^2+(b+1)^2$. Therefore
$$
 \frac{t^2}{2}\le 2\sum_{x\in A}x-H
 \le D:=\frac{h(2r+1-3h)}2+3\delta.
$$
This integer $D$ is at least one for $h>0$. If $r>3(k+\delta)$, then $2r+1-3h\le-3\delta$ and $h\ge2$, a contradiction. This proves
$$
                       n\ge T(r)+\lceil r/3\rceil .
$$

For a uniform upper construction take $n\ge T(r)+10r+1$. Put each gap $j=1,\ldots,r$ in a block of width $j+1$. Buy an eighth reading at its start and leave its two endpoints unmarked. At odd length simply concatenate and pad at the end. At even length assign blocks successively to the shorter of two lists. The width difference is at most $r+1$, so each fits in a semicircle with at least $4r$ positions to spare. Pack the first list tightly. On the other side, slide each new block forward until neither endpoint has an unmarked antipode. Each forbidden coordinate on the second side can block a left endpoint once and a right endpoint once. Thus at most $4r$ extra positions are used. Buy stem readings on all remaining positions. No gap crosses a chosen cut in its own bin interior. This proves the claimed $O(1)$ accuracy in the optimum saving.

## 3. A harmonic obstruction to approaching one third

The elementary bound cannot be asymptotically attained in its linear term. In fact
$$
          n>T(r)+\left(\frac13+4\cdot10^{-9}\right)r-3 .
$$
The small numerical margin pays for explicit estimates. The point is strictness. Near equality the successive layers of consecutive distances would each look almost uniform on an interval of the same width. A squared norm rules that out.

It suffices to treat $k+\delta\le r$, so $\delta\le h$. Suppose $h\ge10^4$ and $D/h^2\le\epsilon=10^{-8}$. Retain the $h$ largest gaps $A$ in their uninterrupted runs. Write $P$ for the number of these runs. They have $h-P$ internal edges. Hence $P\le t$ and $P/h\le\sqrt{2\epsilon}<1/7000$. Also $r/h\le2$ by the definition of $D$.

### Nested lengths

Take all the original individual gaps together with sums of two through $j$ consecutive gaps inside the retained runs. Call this set $S_j$ and write $J=r+(j-1)h$. All lengths are distinct. A run loses at most $i-1$ starting positions for length $i$. Thus
$$
 0\le J-|S_j|\le T(j-1)P.
$$
For $j\ge2$,
$$
\begin{aligned}
 \sum_{x\in S_j}x
 &\le T(r)+\delta+(T(j)-1)\big(T(r)-T(r-h)+\delta\big)\\
 &=T(J)+T(j-1)D+j(2-j)\delta\\
 &\le T(J)+T(j-1)D.
\end{aligned}
$$
Therefore the sum in excess of $T(|S_j|)$ is at most $T(j-1)(D+JP)$. In sorted order every coordinate exceeds or equals its rank starting at one. Thus this excess is exactly the total displacement from the initial integer interval of the same size.

Let $\omega=3\pi/h<10/h$. For any phase $\phi$ compare the sum of $\cos(\omega x+\phi)$ on $S_j$ with that on $1,\ldots,J$. After dividing by $h$, the absolute error is at most
$$
 F_j=T(j-1)\left(10\epsilon+(10j+11)P/h\right),\qquad j\ge2.
$$
Indeed use the Lipschitz bound on the displacement, then pay one per missing position and $J/h\le j+1$. For $S_1$ take $F_1=10/h$ from the displacement $\delta\le h$. This bound also applies to the top $h$ positions alone.

### Incompatible correlations

For $1\le j\le6$ let $C_j$ be the sum over all consecutive $j$-gap windows in the retained runs of $\cos(\omega(x-jh))$, with $x$ the window length in positions. Subtract the previous nested set to compare with the $h$ integers ending at $J$. Put $F_0=0$ and use the top $h$ directly for $j=1$. The ideal cosine sum divided by $h$ is
$$
 \frac{-\cos(3\pi(2r+1-3h)/(2h))}{h\sin(3\pi/(2h))}< -0.21.
$$
The phase has absolute value at most $3\pi(\epsilon+3/h)$ by the formula for $D$. Use $\cos x\ge1-x^2/2$, $\sin x\le x$ for $x\ge0$ and $\pi<22/7$. Hence $C_j/h\le-0.21+F_j+F_{j-1}$.

On each retained run form the complex sequence
$$
               v_i=\exp\big(\mathrm i\omega(x_i-ih)\big)
$$
at cumulative positions $x_i$ starting with $x_0=0$. Pad by zero outside the run. Sum the squared absolute values of its sliding sums of **seven** entries over all translates and runs. The diagonals count $h+P$ marks. Each lag $j$ has multiplicity $7-j$. Consequently
$$
 \begin{aligned}
 0&\le 7(1+P/h)+2\sum_{j=1}^6(7-j)C_j/h\\
  &\le -1.82+11137/7000+2100\epsilon+220/10000<0 .
 \end{aligned}
$$
This contradiction gives $D>\epsilon h^2$. Since $\delta\le h$, it follows that $h<(2r+7)/(3+2\epsilon)$, which implies the claimed length bound. For $h<10^4$ use the elementary bound for $r\le20000$ and $k=r-h$ above it. The [exact check](fiftyfour/rulerharmonics.py) expands the surplus identity, verifies the rational margins and audits the nested runs on the finite witnesses.

The harmonic test uses the same discrete lengths as the cut problem. It does not impose periodicity or assume the bins lie on a homogeneous grid. The cuts select the runs, and the zero padding retains all boundary terms.

## 4. Every length through 571

For $3\le n\le571$ the exact fixed saving at weight two is the largest of 2 and the integers $r$ from 3 through 32 for which
$$
     n\ge T(r)+\lceil r/3\rceil+[r\in\{9,12,21,24\}].
$$
In particular 32 savings first occur at 539. Their eleven paths may have the following non-singleton lists of gaps, with every unused integer from 1 to 32 forming its own singleton path.
$$
\begin{gathered}
 (3,31,21,19,30,18,32,12),\qquad (9,29,16,27,26,20,17,24,15),\\
 (10,25,22,11),\qquad (13,23,28,14).
\end{gathered}
$$
Within each bin start with one unmarked position and append positions at the indicated distances. The next bin starts just beyond the last. Exact bin orders and reversals at each length appear in the [ledger](../artifacts/campaign54/rulers.json). The [replay](fiftyfour/rulers.py) verifies both criteria and the actual answers for every pair of occupied positions at every length. With a stem hit it recovers the other endpoint directly. On the surviving pairs it checks injectivity of the internal distance and the cut-membership mask, blanking the latter at antipodes. This includes each padding length separately. A proof only at the first fitting length would miss possible new antipodes.

**Impossibilities.** At the putative first length of each exception, the bound in Section 2 forces exactly $r$ gaps, $k=r/3$ and $\delta=0$. Indeed substituting any smaller $k$ and $\delta\le r/3-k$ gives $D<1$. Thus the alphabet is exactly $1,\ldots,r$. Two searches exclude this case even before the antipodal check.

* [Path search](fiftyfour/rulers.cpp) starts with isolated vertices labelled by the gaps. Add edges in strictly increasing order of their endpoint sums. A sum must exceed $r$. Both ends are free, in distinct components. Adding the edge creates exactly the rectangle of sums of nonempty prefixes seen from its ends. Check every such length against all previously used lengths and its siblings. The least possible sum of the remaining edge labels cannot exceed the sum of the largest remaining endpoint slots, with multiplicity two minus current degree. Every legal forest has an ordering considered by this search.
* [Degree and sum search](fiftyfour/rulercover.cpp) first enumerates degree vectors in $\{0,1,2\}$ of total $2h$ and the $h$ distinct edge labels above $r$ whose sum equals the weighted degree sum. Each vertex needs its specified number of different neighbors. Cover each label by one pair, using residual degrees to force choices. Paths may merge only without cycles and without reusing any interval sum, including labels reserved for future edges. The degree enumeration discards the all-even case when $h>0$ because a nontrivial forest has leaves.

| Saving | First length | Path nodes excluded at the preceding length | Degree vectors | Label sets | Cover nodes |
|---:|---:|---:|---:|---:|---:|
| 9 | 49 | 108 | 8 | 9 | 100 |
| 12 | 83 | 1,086 | 15 | 19 | 980 |
| 21 | 239 | 1,602,096 | 85 | 155 | 2,173,951 |
| 24 | 309 | 26,764,440 | 135 | 276 | 44,215,147 |

The [prospective target](fiftyfour/prospective.md#beyond-sixteen-positions-with-two-occupied) was twelve. The first strict saving against the nominal $\lceil r/2\rceil$ overhead at $r\ge6$ occurs at six, with paths $(1,6,4,5,3)$ and $(2)$ in length 23. The nominal comparison counts two gaps per path. Such pairings need not meet distinctness. For instance with an even number of gaps $1,\ldots,r$ the mean pair sum would be $r+1$, impossible for several distinct sums all exceeding $r$.

For larger positive instances the generator directly verifies [saved paths](fiftyfour/_rulerlayouts.py). The slower search orders are unnecessary for replaying an upper certificate. The exact length above 571, sharper harmonic margins and the best asymptotic linear correction remain open.
