# LVI · Minimal impossible histories of unbounded arity on one guarded ray

[Prior finite criterion](campaign55_ringhistory.md) · [Prediction](fiftysix/history_forecasts.md) · [Intervals](fiftysix/radialjoins.py) · [Certificates](../artifacts/campaign56/radialjoins.json) · [Direct checks](../test_composition56_radialjoins.py)

**On either clock, at either centre and already modulo four, there are arbitrarily large lists of radius requests such that every proper sublist is realizable on an actual positive trajectory but the full list is impossible.** The address can be fixed to all ones through the entire test plus two extra shortcuts. The infinite all-ones ray is understood in the [finite observation closure](campaign55_ringhistory.md). Every finite prefix passes guards 70 and 94. There is no assertion of a positive integer with all odd shortcuts forever.

## Coordinates on a common path

Observe after $2j$ shortcuts, or $4j$ ordinary steps. Write $n_j$ for that integer. Since $n_j+1=(9/4)^j(n_0+1)$ and there are at least two more odd shortcuts, $n_j\equiv3\bmod4$. Neither $n_j$ nor $n_j-1$ is an odd square. Thus for centres one and two the radius is exactly the nearest integer to
$$
          S_j=\sqrt{n_j+1}/2=(3/2)^jS_0 .
$$
Indeed the chart rounds $\sqrt{n_j-c+1}/2$ with half ties downward. The change to $n_j+1$ crosses no odd square and cannot end on one. In particular **no exceptional finite starts** can invalidate this test.

Use integer radii $r_j$, readings $h_j=r_j\bmod 4$ and errors $\theta_j=r_j-S_j\in(-1/2,1/2)$. Between two readings the complete transition is
$$
 \delta_j\in\{-2,-1,0,1,2\},\qquad \delta_j\equiv2h_{j+1}-3h_j\bmod4,\qquad
 \theta_{j+1}=(3\theta_j+\delta_j)/2 .
$$
Take the union over compatible steps, clipping to the open interval each time. This gives both necessity and sufficiency for **any** finite set of observations. To prove sufficiency first fill in the omitted residues using a successful branch. Fix an interior initial error $\theta_0$. With $L$ observations including all skipped dates choose $r_{L-1}$ modulo four and solve
$$
       r_j=(2r_{j+1}-\delta_j)/3
$$
backwards, gaining one bit of precision on each lift since three is odd. This fixes $r_0$ modulo $2^{L+1}$. Every representative reproduces the chosen residues and admits integral forward steps. Take $r_0$ arbitrarily large in this progression and choose $n_0+1$ the first multiple of $4^L$ strictly above $4(r_0-\theta_0)^2$. The new initial error is perturbed by $O(4^L/r_0)$, so every open inequality survives. This positive start has at least $2L$ consecutive odd shortcuts. In particular the finite interval criterion also gives exactly the cylinders above the all-ones point in the calendar closure. To extend to an arbitrary longer all-ones prefix increase the starting modulus before making the choice.

## The odd readings cannot have finite memory

On the observation alphabet $\{1,3\}$, the residue 1 followed by an odd letter forces $\delta=-1$ and $\theta>0$. Residue 3 forces $\delta=1$ and $\theta<0$. These conditions suffice. Thus an odd block of $L$ symbols is permitted precisely when its first $L-1$ symbols code the signs along
$$
                T(x)=\tfrac32 x-\tfrac12\operatorname{sign}(x),\qquad
                -\tfrac12<x<\tfrac12 .
$$
The last odd letter is free. Ignore zero and its finite preimages in finite sign tests. On any nonempty sign cylinder of length $s$ the map $T^s$ is increasing with slope $(3/2)^s$. Such cylinders are open intervals of length at most $(2/3)^s$.

Follow the right limit from $c_0=-1/2$ and set $c_{j+1}=T(c_j)$. The reduced denominator of $c_j$ is $2^{j+1}$ because the next numerator is odd. Hence no iterate is zero and all are distinct. For every $j$ the sign prefix followed by this endpoint is realized just to its right. The image interval after those $j$ steps has lower endpoint $c_j$ and nonzero width. Two such intervals have different sets of finite sign continuations. Indeed their difference contains a nonempty open interval, and a sufficiently long sign cylinder fits inside it by taking a point avoiding all partition preimages and using the diameter estimate. Appending one arbitrary odd letter converts this sign test back into a reading test. The two prefixes therefore have distinct future rights.

Consequently even on this ray the exact continuation test requires infinitely many retained states. Countably many suffice online for finite reports, since the finite prefix or the resulting rational intervals and current letter suffice. The answer remains the same under either positive calendar discount in LV. A wrong finite prefix has positive separation in both metrics. This decision statement differs from the Hausdorff dimension of the entire metric space.

## From consecutive forbidden blocks to arbitrary deletion

There are arbitrarily long minimal **consecutive** forbidden odd blocks. Otherwise membership would be decided by the absence of a bounded list of local patterns and a bounded suffix would suffice, contradicting the preceding proof. Here taking a consecutive subblock of an achievable block preserves achievability by the interval criterion.

For each such block choose a smallest impossible sublist of its named positions, allowing all four residues at omitted dates. It must include both ends. To see that the sublist sizes are unbounded, suppose a fixed number sufficed along an infinite sequence of lengths. Pass to a subsequence of constant size and fixed letters such that each successive gap is fixed or tends to infinity. Group bounded gaps into clusters. There are at least two clusters. Each cluster by itself is feasible, and its span and required readings are now fixed.

A feasible cluster on dates $0,\ldots,m$ accepts an open interval of $S_0$ and all sufficiently large translates by $4\cdot2^m$. Multiplication by $(3/2)^j$ converts that translation to a multiple of four at every tested date. From the first cluster take one such interval. A sufficiently large gap dilates it enough to contain a full translated interval for the next cluster. Repeat over the bounded number of clusters, always retaining an open interval of fixed positive length at the most recently attached cluster. This realizes the combined demands as strict real rounding conditions and therefore as genuine starts by the lifting argument. Contradiction. Removing any one position from an inclusion-minimal failed sublist thus leaves a legal path, and the number of such indispensable positions grows without bound.

In the language of [piecewise RDIC](campaign54_maskreplay.md), every face of the failed set can pass a different physical history. Pairwise comparison, and even any fixed bound on the arity of an intersection test, can fail at a fixed residue precision. The reverse test uses legal future continuations to distinguish intervals even when their current signs coincide. A common positive witness for the full failed list would disprove that reduction.

## Explicit witnesses and finite prices

The certificate follows the first 48 iterates of the left endpoint. At a positive iterate try to append the opposite sign, with a final free odd letter set to 1. Retain the failed words whose one-letter prefix and suffix deletions pass, then try omitting positions from left to right. Restore a position only if its omission makes the remaining requests feasible. Monotonicity of feasibility under dropping a request proves inclusion-minimality, without asserting minimum cardinality among failures at that horizon.

At 49 sample dates the selected pattern has **38 indispensable requests**. The second test module runs a different backward elimination, working on twice the error with denominator a power of three. It checks impossibility, then reads the 38 displayed deletion witnesses with literal integer trajectories. With the initial residue fixed as public, the [additional phase test](campaign56_publicray.md) reestablishes the remaining 37 deletions at a single complete public tuple, simultaneously for both clocks and centres.

For the price of an **online continuation decision**, fix a number of past readings and a horizon for further readings. Take as legal any fully specified prefix of residues in $\{0,1,2,3\}$. Charge one retained name to a class of prefixes admitting exactly the same set of future strings of that horizon. Distinct classes need different names by a distinguishing string. A class name suffices because the legal choices and next classes for one fewer step are its four child entries. Every legal shorter prefix extends by some letter using an interior error. Equivalently one can ask for lengths up to the stated horizon. The invalid prefix has its own rejecting state if needed.

| Past readings | Legal past strings | Distinct interval records | One further | Two further | Four further | Six further |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 64 | 52 | 3 | 12 | 51 | 52 |
| 6 | 2,476 | 528 | 3 | 15 | 318 | 528 |
| 10 | 223,504 | 8,272 | 3 | 15 | 669 | 5,098 |

The verifier propagates the exact unions of open intervals, coalescing overlaps. It interns each ordered tuple of successor names, retaining multiplicities of past strings separately. The table uses dyadic integer numerators for twice the error with denominator $2^{16}$, sufficient because each step needs one extra bit at most. A successor with reading $j+2$ has the same new interval as reading $j$, although their next choices need not agree. At one remaining step the mask of two parities suffices. The finite table has been limited to ten past and six future readings for computation cost. The unbounded conclusion above is independent of the table.

Run `python -B -m composition.campaign56 radialjoins` and `python -B -m unittest test_composition56_radialjoins`.
