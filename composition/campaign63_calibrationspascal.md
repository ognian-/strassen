# LXIII · When a five-setting stock returns

[Predictions](campaign63_calibrations.md#predictions-before-the-fresh-tests) · [Earlier envelopes](campaign62_calibrations.md#the-sweep-price-on-a-frozen-and-a-refittable-stock) · [All pairs](sixtythree/calibrationsstock.py) · [New prices and actual assignments](../artifacts/campaign63/calibrationsstock.json) · [Continuous schedules](sixtythree/calibrationsreturn.py) · [Hull witnesses](../artifacts/campaign63/calibrationsreturn.json)

Let $F_j(p)$ be the minimum content bill at stock cap $j$ for the twelve files. Price bytes plus $p$ times the word sweep, and pay $jf$ for a stock of size $j$ at fee $f>0$. Keep every original [physical restriction](campaign61_calibrationspascal.md#why-these-are-complete-comparisons), including the reserved escape ordinal, pinned last record, missing initial shift, rank among all legal schedules, block counts and directory. A stock is installed before file assignment and does not have to use every purchased slot. The total is unchanged by the two original traversal orders since switching is uncharged. This charge does not allow swapping the stock on a late hit. In particular it leaves the [independent dates and fixed offsets](campaign61_calibrationspascal.md#the-owner-of-a-dormant-place-matters-only-on-certain-orders) prices 1,266,392 and 1,266,344 at cap eight with one late spare unchanged.

Compare the entire 1,326-pair search with freezing **just the sets of installed length pairs**. In the latter contract at each cap choose any of the eleven sets installed at that cap in LXI. Once chosen the assignments and physical schedules can change. Keeping even the assignment and schedule frozen would instead give the [earlier contact 199](campaign62_calibrations.md#the-sweep-price-on-a-frozen-and-a-refittable-stock).

## A return before three and another disappearance

The unrestricted five-setting stock **already wins at three**, loses at 48 and wins at 64. Conversely at 48 frozen settings win and at 512 frozen settings lose while unrestricted wins. Even the sign of the comparison can reverse. Some exact lower and upper fee thresholds are below. Both inequalities for a strict win are open, so a reversed or coincident pair means no such fee exists.

| Sweep price | All length pairs | Frozen settings |
|---:|---:|---:|
|2|88, 76|88, 76|
|3|73, 76|39, 355/2|
|4|56, 64|44/3, 104|
|48|328, 328|620/3, 268|
|64|368, 376|764/3, 908/3|
|199|901, 944|833, 944|
|512|2056, 2484|2588, 2484|
|1024|4104, 5044|4876, 5044|

The all-pair calculation uses the [physical program](sixtyone/calibrationsweight.cpp) with new price multipliers. Minimize over every block setting, shift, path and final rank at the posted prices, retaining sweeps to break ties and bytes at sweep-only. At each price minimize each possible one-setting cohort, then partition the files using at most $j$ cohorts. At the two shared endpoints the entire twelve-row byte and sweep lists match the earlier results. The radix $2^{24}$ for secondary costs remains ample. Even $12$ full files of 65,535 records with 46 bits per record, 48 blocks, the largest new multiplier 1024 and this radix stay below the $2^{60}$ unreachable marker. All pair and stock identities use zero-based labels.

## Bounds between prices on the unrestricted search

Write $s=p-2$. In the order $4,5,6$ the prices at two are
$$
   2\,179\,056,\quad2\,178\,980,\quad2\,178\,892
$$
with slopes $754622,754658,754696$ on the selected schedules. The optimum for five at three is 2,932,640. The first strict return above two is bounded by the following sharper statements:
$$
 \text{loss for }0\le s\le1/125,\qquad
 \text{win for }1-3/751<s\le1 .
$$

Indeed for five an alternative with initial excess $e$ and slope saving $r$ satisfies $r\le998+e$ by the quote at three. Each byte count is a multiple of four. Thus $e$ is even, $e=0$ implies $r\le0$ by the tie convention, and $e=2$ forces $r$ odd, hence $r\le999$. The two rival schedules suffice to exclude a win unless $-12+2s>2(e-rs)$. Even at $s=1/125$ the right side for $e=2$ is at least the left side, and larger $e$ cannot help there. For the other direction use each rival's chord between two and three as a lower bound by concavity. Use the actual five-setting optimizer at three, sweep 753,292, as an upper line. Intersect all inequalities
$$
   (k-5)F_j+(5-j)F_k>(k-j)F_5,\qquad 1\le j<5<k\le12 ,
$$
for the existence of a fee. The binding pair is $4,6$, with surplus $3-751(1-s)$. All smaller-size bills exceed five in this interval. These are bounds, not a unique threshold for the unrestricted problem.

**A much earlier guaranteed tail.** For **every** $p>1754$ the same fee $5p-546$ works on both contracts. Use the sweep-only upper $(749632,737518)$ for five. For each rival write $(b,z)$ for the sweep-only choice with least bytes and $(B,Z)$ for the 1024 choice with least sweep. Then
$$
 F_j(p)\ge \min\{b+pz,\;
 B+1024 Z+4\,\mathbf1_{Z>z+1}+(p-1024)(z+1)\}.
$$
For the second branch a schedule with slope $z+1<Z$ cannot tie at 1024 and must spend at least four more there. A schedule with greater slope might tie there. The same lower bound for such a schedule holds for $p\ge1028$ because it pays at least $p-1024$ extra in slope. The test only needs $p\ge1754$. Adding the fee at 1754 gives the following lower margins against the feasible five, listed in size order omitting five:
$$
      75126,\ 8448,\ 3562,\ 0,\ 0,\ 1392,\ 3966,\ 10612,\ 18824,\ 27040,\ 35264 .
$$
All line differences have nonnegative slope. Both touching lines have positive excess slope. Using the full search for the rival lower bound and the old sweep winner for five proves the frozen-settings claim simultaneously. This improves the earlier guaranteed tail above 45842.

## Exact first contact with settings fixed and schedules free

On $2\le p\le3$ a strict five-setting win in this contract occurs **exactly for**
$$
                        \frac{568}{255}<p\le3 .
$$
At contact the fee is $18956/255$. The participating sizes are four, five and six. This advances the first return from 199 in the schedule-frozen comparison. We used the 73 different stocks in the earlier menu, containing 51 different pairs in all. A union of two stocks without charging the additional settings is not allowed.

For the proof put $s=p-2$. Keep a point $(c,z)$ for a legal bill $c+sz$, with $c$ the charge at two. At any vertex of the [earlier graph](campaign61_calibrationspascal.md#why-these-are-complete-comparisons) keep the lower envelope over $0\le s\le1$. In order of increasing $c$, breaking ties with smaller $z$, omit every line no better at the right endpoint than the previous one. When the last two consecutive intersection parameters are not strictly increasing, remove their intervening line and repeat. This works since prior lines have larger slopes. Endpoint-only ties can be discarded for this strict price question. Each path extension adds the block envelope pointwise, then takes a lower envelope with earlier paths to that vertex. Legal endings use the actual opening charge including schedule-rank length. Each file may choose any pair in the fixed set. Sum their resulting envelopes for an installed stock before taking the minimum over the candidate stocks at that cap.

The [complete retained lists](../artifacts/campaign63/calibrationsreturn.json) contain respectively $9,14,13,11,14,15,12,14,14,15,14,14$ points at sizes one through twelve. For every interval of consecutive breakpoints across these lists, intersect the 32 linear strict inequalities above and require that each smaller cap costs more than five before installation. Check ties between intervals before taking their union. At contact the local lines on four, five and six are
$$
 2179064+753960s,\quad2179014+753853s,\quad2178906+754001s .
$$
The second difference $-58+255s$ gives the reported boundary. Repeat the two endpoints independently on the full integer-tariff search restricted only at the final stock choice. All twelve caps agree.

**Return.** The framed settings are not a prediction of which five pairs a free optimizer would keep. Their value is to test where early commitment changes the **decision**. The first fixed-schedule contact used sizes two, five, eight. Allowing only local rescheduling within a fixed bank moves both the contact and its witnesses. Conversely the full search predicts the late failure of the smaller set at 512 by changing which alternatives can save sweeps. For the next comparison put the unrestricted four-, five- and six-stock cohort costs on a common path hull, retaining the remaining sizes as independent checks at each potential contact.
