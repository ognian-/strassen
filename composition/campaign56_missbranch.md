# LVI · Which bound failed on the previous block?

[Forecast](fiftysix/continuationfees.md) · [LV alternatives](campaign55_addresslaw.md) · [Schedules](campaign55_sloperefit.md) · [Stationary and sampled prices](../artifacts/campaign56/missbranch.json) · [Engine](fiftysix/missbranch.py) · [Checks](../test_composition56_missbranch.py)

## Five protocols

On the original two-length storage winners and the three LV refits, retain the previous block index. The test compares the requested address with that block's start, then with the next start unless the first test has already missed. Omit comparisons against public bounds. On a hit, stop. On a miss, the side of the failed comparison is known exactly. Install one full alphabetic tree for lower misses, another for upper misses. No comparison selects between them. Also try paying a full comparison on every miss to route according to a threshold on the previous block. This last policy ignores the side. All fallback trees keep all $K$ leaves, including those of zero weight. Allowing a different reduced tree for each previous index is a different contract.

Each `rows` entry lists stationary expected costs for stateless, previous with original tree, previous with one miss-weighted tree, previous with two side trees and previous with a paid threshold. Those are followed by miss and bit-flip rates, then the actual installed trees (preorder, leaf 0), installation thresholds and observed bills on the two frozen 4,096-call traces. Every charged comparison costs one. The final two sample columns count misses and flips. Both the stationary and empirical tests use the [LV uniform initial predecessor](campaign55_addresslaw.md) and literal shifts $-2,-1,0,1,1,2,7$, with the local branch chosen with probability $7\alpha/8$. The two LV control traces start without an index and choose the first installed tree on the first request.

For lengths $H_i$ and total $N$, count shift transitions $D_{ij}$ on all positions, including wrapping. Both margins equal $7H$. The stationary joint probability is
$$
     \frac{8H_iH_j+\alpha(ND_{ij}-7H_iH_j)}{8N^2}.
$$
Each policy shares the previous test. For a lower miss assign the mass of pairs $i>j$ to leaf $j$, symmetrically for upper. One pooled tree sums these weights. The charged threshold uses each possible previous-index split after removing the diagonal and pays the full off-diagonal probability. For each tree, the weighted path length on an interval is its total weight plus the minimum sum of child costs. This gives exact optima, using the monotone split range for nonnegative alphabetic weights and breaking ties by the first minimum. The tests compare the recurrence against unrestricted splits, including zero weights, and literal operation counts against the entire law on a small layout.

Here is a proof of the split restriction. Let $C$ denote optimal tree costs on half-open intervals with fixed nonnegative weights. For $i\le j<k\le l$,
$$C(i,k)+C(j,l)\le C(i,l)+C(j,k).$$
Induct on $l-i$, choosing an outer split $p$ and inner split $q$. If $p\le q$, use $p,q$ respectively on the left. The charge of the roots sums identically on the two sides. After cancelling identical subtrees it remains to compare $C(p,k)+C(q,l)$ with $C(p,l)+C(q,k)$, a shorter interval. For $q<p$ interchange the candidate splits, leaving the induction on the left subtrees. If the inner interval is a single leaf, use the outer split on whichever left-hand interval contains that split, then apply induction to the remaining comparison. The one root now charged has no greater weight than the outer interval. Equal endpoints are trivial. This inequality says that moving the right endpoint right makes earlier splits weakly less attractive than later ones common to both ranges. Moving the left endpoint right has the same effect. The first minimizing split is therefore monotone in each endpoint, including at ties.

## When does installation pay?

One predecessor index costs $d=\lceil\log_2 K\rceil$ bits, one additional tree $f=2K-1$. Relative to the ordinary stateless tree, pay $d+f$ extra for side routing. Against the pooled miss tree pay $f$ extra. Charge $r$ per flipped bit and $rd$ on initialization. At each sampled law the archive records the first integer lifetime beating both alternatives under $r=0,1/32,1$, or null. A paid-threshold split would also require its own address. The direct expected comparison column for it omits that installation fee.

The continuous `first` test uses zero write price and the two **original** competitors, stateless and previous with its original tree. At lifetime $L$, with per-call expected charges $S,P(\alpha),J(\alpha)$ for those competitors and the side policy, the net margin is
$$\min(S,P(\alpha)+d/L)-J(\alpha)-(d+f)/L.$$
Both original competitors are affine. The new optimum is a minimum of affine functions, hence concave. On each side of the competitors' crossing the margin is convex, so checking the two endpoints and the crossing suffices. The archive reports first the maximum margin in the infinite-lifetime limit and where it is attained, then the first profitable integer lifetime, maximizing law and optimal margins at adjacent integers. Binary search is exact because every fixed alternative pays strictly less installation. This argument would not by itself compare with the fitted pooled tree at every real mixture.

## Results

For every layout there is a profitable installation. At the best law the first integer lifetime against the two original alternatives ranges from **125 through 502 calls** across the 48 layouts. For example the first original layout has 8,253 positions, 11 leaves, and infinite-lifetime crossing $604731208/1272239927$. At 125 calls the maximizing law moves to $77770985288/159029990875$. The exact margins on opposite sides of this lifetime are stored in the archive.

For a stricter comparison choose the best of stateless, original predecessor and the refitted pooled miss tree. Count installed metadata relative to the stateless tree. Each of the 48 layouts receives both independent 4,096-call traces at each law. The decision below is a strict cost improvement by the two side trees over all three alternatives.

| $\alpha$ | Layout wins at zero write price by the exact law | Trace wins at write prices $0,1/32,1$ | Range of observed savings at zero write price |
| ---: | ---: | ---: | ---: |
| 0 | 0 | 0, 0, 0 | −4,715 to −3,195 |
| 1/4 | 0 | 0, 0, 0 | −1,441 to −114 |
| 1/2 | 48 | 96, 96, 0 | 520 to 811 |
| 3/4 | 48 | 96, 96, 96 | 211 to 488 |
| 1 | 48 | 96, 96, 96 | 24 to 162 |

The zero-write decision at each sampled law is unchanged on charging a unit per flip in expectation, except at one half where it reverses on every layout. The first original layout at one half needs 127 calls against stateless and the miss tree at zero write price, 131 at $1/32$ and has no profitable lifetime at unit write price. The 25 excess installed bits there cover one extra tree and the index. Across the 240 layout-law pairs refitting the pooled tree alone changes only twelve expected prices. A charged previous-index threshold never beats all three competitors even before charging its own installation. The same negative result holds on the fresh traces with that threshold installed for $d$ extra bits and writes free. These controls distinguish the useful side already disclosed by the test from a second classification effort.

The [feedback comparison](campaign56_onesignal.md) takes this distinction into the packing search. In reverse it asks whether both outcomes can use the same second cut. Here that is precisely the pooled miss tree restriction. Its comparison cost is optimal among common fallback trees but loses even after pricing the larger installation. The next comparison would allow deleting known impossible leaves on the observed side, charging a rule for every paired pruning operation.
