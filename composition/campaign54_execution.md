# LIV · Paying for the service that changes a decision

[Protocol](campaign53_online.md#execution-and-the-information-in-a-pilot) · [Predictions](fiftyfour/prospective.md) · [Physical streams](../artifacts/campaign54/strides.json) · [Individual bills](../artifacts/campaign54/latepilot.json)

## Fresh orders

We replayed all 24 streams at each of the five new strides. Each of the thirteen dates changes when the more restrictive pilot threshold begins. All horizons end at indices 17 through 23. Every service answer was checked physically and the seven total bills were independently rebuilt [from prefixes](fiftyfour/latepilot.py). Reset the previous date to 15 at each stride, pay one to change dates, and measure excess over that stream's best date before fees. Units saved are relative to charging fixed 15 throughout.

| Rule | Switches | Other added costs | Saved | Worst excess | Above three |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed 15 | 0 | 0 | 0 | 28,290 | 26 |
| Fixed 6 after initialization | 5 | 0 | −1,449,493 | 300,203 | 11 |
| First header only | 40 | 0 | 30,208 | 41 | 5 |
| First disagreement | 21 | 120 | 30,092 | 42 | 4 |
| Last disagreement | 38 | 120 | 30,241 | 2 | 0 |
| First service comparison supplied | 39 | 131 | −175,558 | 205,790 | 1 |
| First service comparison by trying both | 39 | 22,246 | −197,673 | 207,453 | 11 |
| Best date supplied free | 38 | 0 | 30,361 | 1 | 0 |
| Best date at four bits | 38 | 480 | 29,881 | 5 | 120 |

The header sees only the first pilot. It chooses 18 at first frozen-order charge 220 and 6 elsewhere. It is the relevant nontrivial control where forward access is impossible. The other pilot rules assume that the pilot tape can be read in advance. The last rule reads until the broad continuation rule fails or the pilots finish and chooses a date paying for that entire pilot prefix. Rejected paths cannot use this information for free. Before each decision charge one unit for permission to preview, then use the selected schedule's pilot work in full. At all 109 streams without a disagreement the common prefix suffices. The last rule also found a minimizing class at all eleven disagreements. This success is empirical. All aggregate comparisons include the misses.

The counterexample to the service refinement is **66,376** at stride 47. At index 11 the pilot costs are 82 and 104. On the contested service the frozen order costs 1,604 and the learned one 1,664. A local saving of 60 plus a continuation fee would trigger a permanent rejection. But from index 12 the late regime resumes, saving 1,856 on every subsequent service when active. Even with the additional pilots at 324 each through 17, the difference between selecting 6 and 18 is

$$
14\cdot6(1856-324) + (12+10+8+6+4+2)1856 - 14(60+1) + 1=205787.
$$

Add the switch and both permissions. Running both orders on the disputed packet reuses the selected service, displaces the one-unit service flag and wastes 1,664. A correctly measured local preference can still reverse the best continuation decision.

## Exactly when a reading helps

[Rebuilt 2,736 distinct rows](fiftyfour/dateadvice.py) · [Letters, bit strings and packets](../artifacts/campaign54/dateadvice.json)

Take the separate LIII support example with the same calibrated order, training cost 5,952, headers, switches and full pilot tape across thirteen workloads. Index them by the unique correct date $d=6,\ldots,18$. The smallest off-diagonal charge is 18,704. Any ceiling below this needs exact recovery before adding the information fees. The first mixed service of type box occurs at $d$ for $d<18$. Date 18 keeps all services late. For every single input in the mixed stretch, a frozen evaluation costs 8 on box and 55 on late, a learned evaluation costs 26 on both. All 64 inputs have the same prices. This identifies the least nonempty sample that distinguishes the two types under this observation. Neither the truth value nor arbitrary fields of the input are an extra observation here.

* With the pilots alone or a single learned-order price, thirteen advice letters are necessary.
* With a public frozen-order reading at $j$ in 6 through 17, disclosed before all decisions, the minimum is $\max(j-5,18-j)$. Later mixed readings through 22 give the same split as 17. All other dates are constant. On the larger side all advice must differ. Pairing across sides attains the bound. Dates 11 and 12 need seven letters.
* With a freely designed reading date per advice letter, one binary observation still allows at most two workloads per letter. Pair consecutive dates and read at the lower date, leaving 18 alone. Seven suffice even if a reading is available only at the current decision. A single public date with that timing needs **twelve** letters at best. The earlier of any two paired dates must equal the reading date, since earlier observation cannot distinguish them and later observation arrives too late. One such pair is possible.
* Without current-service access at the first differing decision, all earlier services agree and thirteen letters are again necessary.

Dates in the codebook are preinstalled. With twelve distinct informative positions a fixed-width index for an independently announced position costs four more bits. An issuer with private knowledge cannot convey the answer by choosing a costless public position. The conditional protocol derives the position from the paid advice alone.

### Alphabet, bits and reuse

In equal weight over the thirteen workloads, using $q$ nonempty letters with $7\le q\le13$ forces $13-q$ pairs and $2q-13$ singleton letters. A cheapest prefix code for these weights uses $23+2q$ total bits (the [independent partition recurrence](../test_composition54_dates.py) also checks the optimum). Charge the observation one bit when used. Query only on paired letters and the total is **49** for every $q$, exactly the direct prefix price. A compulsory query after advice costs at least 50 at the optimum $q=7$. Query first at the public middle cut, then send a conditional suffix, and $13+16+20=49$. These equalities concern summed prices. The minimum worst transcript length is four, by the number of leaves. With a unit switch from date 15 the minimum worst bill is five. A ceiling $B$ would require binary Kraft mass at least $(12\cdot2+1)2^{-B}$ and a direct four-bit word suffices at five. An advice letter charged as one unit and one Boolean are a different tariff, which can meet three including a switch.

A physical frozen read can be reused on the rejecting branch. Every split pair wastes 55 on its late member, or 3,520 if paid in whole packets, since the *chosen* order there continues. This is both a lower bound and achievable, with total waste $55(13-q)$ or $3520(13-q)$ respectively. Even a single such pair defeats three if the fee is physical. A supplied Boolean and a computed Boolean thus have sharply different guarantees.

## When errors are allowed

[Interval and protocol search](fiftyfour/datefront.py) · [All thresholds and actual commands](../artifacts/campaign54/datefront.json)

For each tolerance $x$, take the interval of acceptable actions at each workload. Both endpoints are nondecreasing. This is checked at every distinct entry of the loss matrix, hence at all thresholds. Stab the first interval at its right endpoint, remove the intervals containing that point and repeat. The first interval of each group is disjoint from all later first intervals. Consequently the number $g(x)$ of points is the minimum advice alphabet without service. Moreover these groups are consecutive. With one binary price available before commitment, the minimum becomes $\lceil g(x)/2\rceil$ even with a **single fixed date** optimized for $x$. Cut after the middle group and pair the two sides. Each letter can cover at most two of the disjoint witnesses. With one group simply skip the query. This argument extends to any ordered interval family with both endpoints monotone and available cuts between successive rows.

For the other tariffs we enumerate each command (date of question, two returned actions) and each constant command. A causal command with two different actions must ask no later than their minimum. When a physical reading is used, debit it only if the action continues at that index. At a given price each command covers a subset of the thirteen workloads. Minimize letters by covering the first uncovered workload recursively, discarding dominated masks. [A second enumeration](../test_composition54_dates.py) unions acceptable sets separately on each side and tests infeasibility one unit below every reported entry. All prices below exclude the cost of sending the letter itself.

| Service access | 1 letter | 2 | 3 | 4 | 6 | 7 | 12 | 13 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None, raw loss | 168,336 | 93,632 | 56,112 | 37,408 | 23,408 | 18,704 | 18,704 | 0 |
| Advance, raw | 93,632 | 37,408 | 23,408 | 18,704 | 18,704 | 0 | 0 | 0 |
| Current, raw | 103,923 | 56,112 | 23,408 | 18,704 | 18,704 | 0 | 0 | 0 |
| Advance flag and switch | 93,634 | 37,410 | 23,410 | 18,706 | 18,705 | 2 | 2 | 1 |
| Advance one physical row and switch | 93,633 | 37,464 | 23,409 | 18,759 | 18,704 | 56 | 55 | 1 |
| Advance packet and switch | 93,633 | 40,929 | 23,409 | 22,224 | 18,704 | 3,521 | 3,520 | 1 |
| Current one row and switch | 103,979 | 56,113 | 23,464 | 18,759 | 18,704 | 56 | 55 | 1 |
| Current one row fixed at 11 and switch | 103,979 | 93,521 | 56,112 | 37,409 | 18,705 | 18,705 | 55 | 1 |

With two letters, waiting for the real decision costs exactly 18,704 in the raw minimax problem. At seven letters the timing difference disappears if the date can depend on advice. This suggests testing which ordered compatibility problems keep the same halving law when a paid observation has a restricted time window. The early service reversal and the thirteen-workload support example should both remain controls.
