# What does it cost to read the moving centre?

[Geometry and Fourier identities](campaign54_flows.md) · [Prospective rules](fiftyfour/compression_plan.md#time-references-punctures-and-outages) · [Geometric replay](fiftyfour/switchprice.py) · [Trees](fiftyfour/_switchreads.py) · [Results](../artifacts/campaign54/switchprice.json) · [Tests](../test_composition54_walks.py)

For twelve switches the complete power spectrum leaves at most two choices. **One binary winding answer suffices after the spectrum arrives. Six answers are necessary in the worst case if we have to finish asking first.** In contrast, the unpadded power has a class with 96 possibilities and takes eleven answers in the worst case in either order. Seven bits would suffice to name a member of any class.

Use the pilot's $k$ successive four-step switches. The sign $s_j$ is the choice of parent at block $j$, counted from zero. The labels are given. On the square board the physical points encode the schedule faithfully. A winding query returns $(s_j-1)/2$. At $r=2$, the marked horizontal coordinate $x_{4j+2}-4j-2$ returns $s_j$, as does testing whether the first two velocities of that block are $(1,0),(2,2)$ for a positive answer. Either is a direct replacement for a dead site at a known address. The full multiset of directed spatial edges already distinguishes every schedule by the elevated points. On the line $S(d)=(d,0)$ every parent choice gives exactly the same points by telescoping. This costs zero to recover physical points and leaves all $2^k$ histories unresolved even at full precision. A separate direct history channel would take $k$ bits.

## Installation versus calls

Early reading means a public adaptive query tree with answers obtained before the side data, then joint decoding. Late reading can use the side data to select the tree. Fixed installations must serve all schedules. Count independently accessible copies, with a reported loss deleting one copy. Set $a=1+$ the maximum number of losses.

| Side information | Intact fixed | Robust fixed | Early worst with all sites | Late worst |
| --- | ---: | ---: | ---: | ---: |
| None | $k$ | $ak$ | $k$ | $k$ |
| Full, $k$ odd | 1 | $a$ | 1 | 1 |
| Full, $k=2m$ | $m$ | $am$ | $m$ | 1 |
| Unpadded, $k$ odd | $k$ | $ak$ | $k-1$ except $k=1,3$ need $k$ | same |
| Unpadded, $k$ even | $k-1$ | $k\lceil a/2\rceil-(a\bmod 2)$ | $k-1$ | $k-1$ |
| All spatial edges | 0 | 0 | 0 | 0 |

For a public tree these are also counts of answer bits on a worst path. If an outside reader must receive an independent fixed-width address each time, add $\lceil\log_2 k\rceil$ bits per call to a logical block, with live copy selection local. A direct physical address instead costs $\lceil\log_2 M\rceil$ on $M$ installed sites. The side data, tree and fault report are given. For a finite uniform source the side class of size $u$ carries $k-\log_2 u$ bits of self-information. Neither the stored tree nor a full spectrum has been charged as a compressed file.

**Proof.** The pilot recovers exactly the orbit of $s$ under negative reversal from full power, and exactly the circular autocorrelation of $s$ from unpadded power. In binary notation the nonzero possible XOR differences for full power are precisely the palindromes with the central bit set if there is a centre. Opposite signs on a reflected pair give no difference and equal signs give two differences. This forces the middle site or one representative per pair. For an early adaptive lower bound answer every second request within a reflected pair by the opposite sign. While some pair is untouched one can make it equal and all other pairs opposite, giving two indistinguishable histories. After disclosure simply select a differing site for each nonsingleton.

For unpadded power, differences with the cyclic shift run over every even word, by solving $x_j+x_{j+1}=d_j$ over the binary field around the cycle. Complementing the shift supplies every odd difference when $k$ is odd. For even $k$, equality of the squared sum of the signs gives equal parity of the number of plus signs. These difference sets also prove that **arbitrary binary linear tests cannot improve the intact fixed prices**. The kernel must avoid the difference set. For the even full-power case that set together with zero is the $m$-dimensional palindrome space. For even periodic power it is the even subspace. For the two odd cases the lower bounds follow from a nonempty difference set and the entire punctured space respectively.

Every singleton obstruction requires $a$ copies. A pair requires a sum of at least $a$ across its two sites. For full power the pairs are disjoint. For even periodic power all pairs occur. Sorting the multiplicities with smallest $u$ gives cost at least $u+(k-1)\max(u,a-u)$, attained at $u=\lfloor a/2\rfloor$. With a different instrument that can transmit a parity of arbitrary readings, one extra parity of an intact minimum fixed panel suffices against one known erasure. Deleting any one reading proves optimality in that linear model.

### Skipping the last reading before the spectrum arrives

All words with one positive sign have identical circular power. An adversary answering negative forces $k-1$ calls. For $k=1,3$ there are classes of sizes 2 and 6 respectively. Even length is already settled by a fixed mask. For odd $k\ge5$, read sites 0 and 1. If equal, leave their midpoint in the cyclic group unread. Otherwise read 3 and skip the midpoint of 3 and its equal partner in $\{0,1\}$. In all cases the skipped site is fresh. At the lag from the midpoint to the equal pair, flipping it changes the correlation by magnitude four. This supplies a decoder even when there are several inequivalent words of equal circular power.

Three possible skipped sites are also necessary for such an early worst-case saving in odd length. Translate any two proposed sites to $0,d$. On the odd cycle generated by $d$ give positions $0,d,2d,3d,\ldots$ signs $+,+,-,+,-,\ldots$. Assign constant opposite signs on each other pair of cosets exchanged by negation. Reflection about either proposed site followed by sign reversal now changes that site alone. On this history neither may be skipped. This is a distinction between the range of an adaptive policy and the length of one execution.

## Pricing a global time reference

For $k=2m$ place symmetric integer weights $w_j=w_{k-1-j}=2^j$ for $0\le j<m$ on the signed offsets of the middle vertices. Negative reversal negates $J=\sum w_i s_i$. This sum is zero exactly for the singleton spectra. Indeed the largest nonzero reflected pair exceeds the sum of all smaller ones in magnitude. The sign of this single global measurement, with a tie assigned either way, works even if every winding sensor fails. The inputs to this instrument include the marked offsets. It is not a local winding.

The maximum absolute value $2(2^m-1)$ is minimal for symmetric integer weights. Two equal subset sums among the first $m$ would give a nonzero signed combination with coefficients $0,\pm1$ summing to zero, realized by the reflected pairs. The $2^m$ subset sums fit an integer interval of width at most the sum of the first $m$ absolute weights. This proves the lower bound. In odd length one middle offset suffices.

## Average calls with a cap on the worst branch

Suppose $k=2m$ and full power arrives late. Stop when every reflected pair has been touched or some pair is fully read and equal. These are precisely the safe transcripts by the same completion argument. On a uniform schedule every second reading in a pair has probability $1/2$ of ending the search. If the all-opposite path takes $x$ such bets then it takes $m+x$ calls. Each bet should precede every first reading it does not depend on, by exchanging them to allow the early stop. Thus trying $x$ pairs in succession and then reading one member of each remaining pair costs on average

$$
4(1-2^{-x})+(m-x)2^{-x},\qquad 0\le x\le m-1.
$$

Even a policy branching on the first signs cannot improve this minimum. Preassign an independent fair sign to the first reading of each pair. Conditional on these coins each policy has a definite all-opposite path and the same independent fair outcomes on the second readings. Bound $x$ by the allowed worst excess and take the minimum. Without an extra cap, $x=\max(0,m-3)$ attains it. With only one installed copy per pair the mean is $m$. With both members installed a single reported loss does not change the optimum, by leaving the damaged pair until last. This argument also applies if only $x$ pairs are fully installed and we cap the number of bets accordingly.

### Exact finite uniform costs

The entries below are **sums over all 4,096 schedules**. The late cap is the minimum possible depth in each separate class. No global installation discount is assumed.

| Twelve blocks | Early minimum | Early at minimum worst | Late minimum | Late at class cap |
| --- | ---: | ---: | ---: | ---: |
| Full | 15,872 | 24,576 | 4,032 | 4,032 |
| Unpadded | 34,144 | 34,144 | 22,268 | 22,268 |
| Unpadded with one known site gone | 34,240 | 34,240 | 22,268 | 22,268 |

At each $k$ through twelve we compute both lag lists from the paths and compare their partitions to the binary formulas. For early selection mark the subcube of agreements of every ambiguous pair as unsafe and propagate to all parents in the ternary cube of blank, minus and plus. Late selection uses the subsets of just one spectral class. For either problem a safe node costs zero. On every other node minimize one plus the larger child depth for worst depth and population plus both child totals for the uniform sum. To impose a budget, descend with one less remaining level and reject an unsafe leaf. In even length all missing periodic sites are equivalent by rotation. The [archive](../artifacts/campaign54/switchprice.json) records the worst depth, two totals and unsafe count in each early row, the first three in each late summary, and the histogram of minimum fixed sizes after disclosure. [Independent tests](../test_composition54_walks.py) enumerate explicit history subsets through six. The periodic mean beyond twelve remains open.

The same order of disclosure will next price [balanced loops](campaign54_walkfaces.md) and [loss of an ordered topological reading](campaign54_walkmenus.md).
