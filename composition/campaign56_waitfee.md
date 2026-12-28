# LVI · When to begin caching with an unknown deadline

[LV tapes](campaign55_cachegroups.md) · [Threshold forecast](fiftysix/continuationfees.md) · [Exact game and schedules](../artifacts/campaign56/waitfee.json) · [Checker](fiftysix/waitfee.py) · [Independent replay](../test_composition56_waitfee.py)

This retrospective extension prices a controller with **no deadline, corpus or expiry signal**. It uses the two twelve-input sets and the first nonsingleton group from LV. Among all deterministic schedules the sharp competitive ratio is $136570/103891=1.31455\ldots$. Among randomized schedules it is
$$
 \frac{39577635211952667757064473}{32905190406550437546646944}
 =1.20277788\ldots .
$$
The first five decisions have a **unique optimal distribution**. It uses exactly six words.

## Information and charges

The environment chooses one fixed corpus (the twelve LIV training inputs or the twelve LV draws), one fixed expiry rule (none, one or four) and any positive integer number of passes. A schedule sees only the pass number and its own random choices. The adversary does not see those choices before selecting the environment. The schedule chooses one of three modes per pass across all recipients.

* 0 uses direct service.
* 1 installs a literal cache on the first nonsingleton group of each recipient.
* 2 installs a projected cache on the same groups.

A mode change discards the old state. Each new nonzero run starts cold and pays seven units for its installed choice on top of the original discovery, setup, lookup, test and tied-output charges. Repeating the same mode preserves its eligible state. Random bits and storing a common control law have no price in this comparison. The benchmark knows all three hidden parameters. Compare expected total cost divided by that benchmark, taking the worst environment. Both sides use exactly these modes. The variable group-size threshold is a separate question.

## Exact charges for all pass counts

For any given recipient and selected group, no cyclic gap beyond expiry means the first pass fills the cache with every required key, and later passes have identical hits. An excessive wrap gap clears the cache on entry. If there is an excessive internal gap, the last such gap leaves a fixed suffix at the end of each pass. Thus even when a group expires during a pass every increment after the first pass costs the same. Add over tapes and include installation. The following entries are intercept and slope of the cost for $h\ge1$ consecutive passes. Derive them from one and two passes, then check against four and eight. The equal entries for no expiry and expiry four are data-specific.

| Corpus | Expiry | Direct | Literal | Projected |
| --- | --- | --- | --- | --- |
| LIV | none or 4 | 0, 58196 | 69193, 20087 | 52857, 25517 |
| LV | none or 4 | 0, 73719 | 81625, 29090 | 60999, 35713 |
| LIV | 1 | 0, 58196 | 37672, 51608 | 34557, 56701 |
| LV | 1 | 0, 73719 | 41085, 69630 | 38034, 78056 |

Each intercept $a$ is nonnegative. For any segment of length $l$ within a horizon $h$, $a+bl\ge(l/h)(a+bh)$. Summing shows the benchmark cannot improve by switching. It buys the least of the three lines at $h$.

With no expiry or expiry four, the two corpora agree at **every deadline**. Buy direct for one pass, projected for two or three and literal for four or more. At expiry one, literal first wins at six passes in training and eleven on the second corpus. Transferring the early switch loses 8,373 units at eight passes. These observations concern known deadlines.

## A five-pass lower certificate covers arbitrary schedules

The best deterministic strategy shared across all six cases makes one direct pass then installs projected service forever. For the upper bound check all integers through eleven, the last benchmark switch, then the limiting slope ratio. A ratio of affine functions with positive denominator is monotone or constant on each remaining interval. For the lower bound even just the first three decisions in the LIV no-expiry case suffice. Both caches lose too much at one. If direct at one and literal at two the ratio at two is $147476/103891$. If direct twice, the cheapest third action remains direct and the ratio at three is $174588/129408$. Otherwise the charge at two is $58196+78374=136570$. This lower bound does not require the controller to stay in the same mode after the third pass.

For the randomized upper bound use the six schedules below, each continuing with its last digit forever. Probabilities shown here are rounded. The archive gives exact fractions as `game.mix`, addressing the schedule by final mode and number of initial direct passes.

| First five decisions | Probability |
| --- | ---: |
| 00000 | 0.057898 |
| 00022 | 0.001047 |
| 00222 | 0.122914 |
| 01111 | 0.218669 |
| 02222 | 0.219828 |
| 11111 | 0.379644 |

Again check every horizon through eleven and all slope ratios. To certify this optimum against arbitrary switching, use the seven exact weights in `game.adversary`. Their support is the first five horizons of LIV with no expiry, plus one pass of LIV and two passes of LV with expiry one. Each weight is positive and their sum is one. Compute the weighted average of the seven cost ratios for **each** of the $3^5=243$ five-action words. The smallest average is exactly the claimed randomized value. This proves a lower bound against all distributions over schedules because every schedule has one such prefix, and the maximum dominates the average.

Seven words attain that minimum, the six above and 22222. Every optimum must be supported on these and meet equality on each of the seven environments. Otherwise its weighted average would exceed the value or one of its environment costs would. The seven-by-seven matrix of ratios on these words and environments has nonzero determinant, computed by exact elimination and saved in the certificate. Thus the six displayed probabilities are forced and 22222 has zero mass. An arbitrary optimizer need not be unique after pass five. Exact sampling from a fixed maximum number of fair bits is impossible because the unique mass of 00000 is non-dyadic. A source allowed to repeat an unbiased draw until it lands in range can realize all the rational weights.

## How to reproduce or falsify the result

The candidate search tries a single installation after zero through five direct passes, or permanent direct, against the short stops and the infinite limit. For its ratio matrix $A$, with environments as rows, maximize $\sum y_i$ subject to $Ay\le1$ and $y\ge0$, then normalize the solution. A rational simplex calculation supplies both distributions. The upper and lower checks above are independent of candidate completeness.

The auxiliary `fits` compare deterministic single-installation policies on each corpus and pair. For a fixed delay $d$, check the benchmark interval endpoints, $d$, $d+1$, one and the limiting ratio. For $d$ at least the last benchmark switch the direct prefix is worst at $d$ and no worse than the next ratio, since a cold launch costs at least a direct pass. The only moving candidate is then
$$
    \frac{(d+1)c+p}{A+B(d+1)},
$$
with direct price $c$, cold excess $p$, and final benchmark line $A+Bh$. This candidate is monotone. With several tapes minimize the maximum by testing the initial endpoint, both integers surrounding the crossing of the increasing and decreasing envelopes if present, and permanent direct. At an infinite delay the permanent direct policy weakly improves the limiting worst cost. The archive records the tested candidates, using stop 0 for an infinite-horizon limit.

This transfers the [common leading minor test](campaign56_doubleface.md) in both directions. Here a nonsingular submatrix forces a distribution over shared prefixes, even when separate services permit many later choices. In the Jones test the same requirement constrains several simultaneous leader changes, even when each replacement has enough neighbors by itself. Disclosing the three parameters reduces the ratio to one and gives the two different expiry-one switches. Next ask whether a single posted return bit identifying one early charge class eliminates one of the six mandatory prefixes, keeping its acquisition price explicit.
