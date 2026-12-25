# Campaign LIII · Which costs can we observe before choosing?

## Steering after a burst

The [re-entry rule](fiftythree/reentry.py) has a guarantee for **every prefix** of the stream, including the instant a new tree is bought. It never uses the untracked writes to decide. It does use the number $w$ of writes since the preceding check. We count visits as in LII and expose tracking separately.

Let $n$ be the number of cuts and let $B$ be the sum of the widths of a rounded-up binary tree, from $n$ to one inclusive. Rebuilding every level costs $B$. A scan costs $n$. An installed tree costs $w+u$, where $u$ counts the dirty leaves and their distinct ancestors. Each update marks its changed cut. A dirty path visits at most one node per level, hence

$$
u\le C(n,w)=\sum_{\text{level widths }l}\min(l,w).
$$

Write $g=n-w-u$. While cold set $q=n-w-C(n,w)$, while warm set $q=g$. This gives a one-sided observable lower bound. Keep a credit $x$, initially zero. After serving, update $x'=[x+q]_0^B$ by clipping. If cold, buy for the next check when $x'=B$. If warm, discard when $x'=0$. A direct scan retains both winners on ties by their original cut order. The tree merges two pairs of winners with exactly the same ordering.

**Pathwise bound.** For $m$ purchases, let $E$ sum the positive excesses $x+q-B$ on purchases, and $D$ the positive shortfalls $-x-q$ on discards. Write $X=x_{\rm end}$ if warm at the end, zero otherwise. The policy's excess above optimal physical cost lies in

$$
[H,H+\Gamma],\qquad H=2Bm+E+D-X,\qquad
\Gamma=\sum_{\rm cold}\max(0,g-\max(q,-B)).
$$

For a bound observable without the audit, each summand in $\Gamma$ is at most $\max(0,n-w-\max(q,-B))$ and vanishes if $w=0$. A nonzero write count even guarantees a complete leaf path if each write changes a cut. The estimate can be loose on intense bursts.

To prove this, optimize net saving over always scanning. Let $V$ be the best saving with either final state allowed, $U$ with a warm final state. Start at $(0,-B)$, permitting hindsight an initial build. Free discard and a paid build after a check give

$$
V'=\max(V,U+g),\qquad U'=\max(U+g,V'-B).
$$

Thus $B+U-V$ follows exactly the clipping recurrence and $V$ increases by the excess above $B$. The same equations using $q$ give a proxy optimum. On cold steps its gain above the online policy is zero except for $B$ plus overshoot at purchase. On warm steps the difference is $x-x'$ plus undershoot. Telescope to obtain $H$. For either recurrence truncating gains below $-B$ leaves the optimum unchanged. Every fixed schedule is monotone and one-Lipschitz in each clipped gain and maximization preserves this. The policy collects the same service gains under both sequences. This proves the interval, without a stationarity or burst-length hypothesis.

The implementation independently runs a minimum-cost recurrence in visit units. At each check it freezes the choice before a separate oracle recovers skipped touches and validates the top two cuts. The [ledger](../artifacts/campaign53/reentry.json) contains the transition indices, prefix extrema and charge decomposition for each of 144 orders per row, plus every check in a representative order. The 121 checks per order include the initial query. The stride schedule repeats, continuing across order boundaries. The same [physical generator](fortyeight/steering.py) handles all rows. Always scanning costs 836,352 per row.

| Checks × stride in a period | Tracked writes | Tree updates | Scans in visits | Purchases | Total | Hindsight | Largest prefix excess on one order |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 120×1 | 14,688 | 102,816 | 13,824 | 144 | 145,152 | 131,328 | 96 |
| 120×5 | 74,520 | 326,088 | 27,648 | 144 | 442,080 | 424,080 | 125 |
| 120×43 | 0 | 0 | 836,352 | 0 | 836,352 | 836,352 | 0 |
| 20×43,20×1 | 30,744 | 84,672 | 456,192 | 432 | 613,080 | 531,072 | 575 |
| 31×43,3×1,3×43,24×1,4×43,7×1 | 64,044 | 131,340 | 477,504 | 768 | 746,616 | 576,000 | 1,312 |
| 2×1,13×43,8×5,5×43 | 58,159 | 108,783 | 704,400 | 658 | 934,510 | 779,040 | 1,297 |

Each build costs 96. The last row loses 98,158 against scanning. It also distinguishes a terminal build shock (maximum 1,183) from the worst prefix (1,297). No timing comparison is implicit in these units. Sorting dirty nodes, counting writes and the audit program are distinct from the visit metric.


## Execution and the information in a pilot

A **four-bit** obstruction occurs with the entire pilot tape held fixed. This is a question about the cost of choosing a date in an already specified execution pipeline. Only evaluation costs and choices of constraint order enter the test.

The [24 new streams](../artifacts/campaign53/batches.json) use stride 23, starting at 53,000. We keep the [physical execution test](twentysix/execution.py), all thirteen dates $6,\ldots,18$ and the seven horizons ending at batch indices 17 through 23. Let $u,v$ be four-row pilot charges before and after changing traversal order, $x,y$ the corresponding service charges on separate batches of 64. Every replay directly checks all truth values. Start the new order only if $v<u$ on the first pilot. A refusal at any step is permanent. An active pilot at positive index continues for $v/u<135/100$ before the date, for $v/u<191/151$ thereafter. Charge one extra on continuation at $v\ge u$ before the date. From index 18 onward there are no pilots and the state persists. Use $y$ on continuation, $x$ otherwise, including at a refusal.

[Independent accounting](fiftythree/permits.py) charges training seven times, the date trigger seven times (six for date 18), and each batch's service, pilot and continuation fee with multiplicity $2\min(7,24-i)$. This reproduces the original sum of the seven horizon bills. Add one for any change of date from the preceding stream, initially from date 15. Evaluate the excess over the best of all thirteen uncharged bills **on every stream**. Report the total saving against fixed 15 separately.

**An inexpensive sufficient condition.** The first disagreement is a still active pilot between indices 6 and 17 inclusive with

$$
191u\le151v,\qquad 100v<135u.
$$

Before that event, all thirteen strategies probe exactly the same packets and use the same service order. Hence those pilots can be read in advance without doing an extra pilot, provided the batch protocol allows that timing. Stop reading at a common rejection or at the first disagreement, whichever comes first. If no disagreement occurs, earlier dates avoid all optional fees from index 6 onward. Date 6 is within one of optimal, with only date 18 potentially saving the last trigger unit. This certifies the ceiling **including** the change and a unit fee for reading the Boolean. The conservative rule at a disagreement chooses 18. It has no such certificate. Each read of that Boolean requires a preview, with the exact charge of that common work recorded per stream. A strictly causal reader with only the first batch cannot assume this preview.

The [frozen test](fiftythree/prospective.md) for the four later strides follows the initial stride-23 finding. The header control chooses 18 exactly at $u_0=220$, otherwise 6, without a preview fee. LII's permit has the full table and guards only exploratory admissions. Each cell below gives net saving, number above three, and worst excess.

| Stride | LII permit | Header | Common pilots |
| ---: | ---: | ---: | ---: |
| 23 | 20, 6, 73,601 | 93,584, 1, 14 | 93,572, 0, 3 |
| 29 | 118, 5, 126 | 504, 2, 14 | 492, 1, 15 |
| 31 | 20, 4, 77,565 | 77,872, 0, 2 | 77,846, 0, 3 |
| 37 | 118, 4, 126 | 504, 1, 14 | 493, 0, 3 |
| 41 | 118, 3, 126 | 504, 0, 2 | 479, 0, 3 |

Of 120 streams there are seven disagreements. All 113 others meet the bound. The sole preview failure is seed 56,261. Date 18 buys an unnecessary continuation fee. [All individual results](../artifacts/campaign53/permits.json) include the switch bill and the preview length. On stride 23 even fixed 6 can lose 303,885 on one stream and 326,565 in aggregate.

**A stronger retrospective rule.** Run the broad threshold until its first rejection or index 17. Among dates that will read that many pilots, the possible dates are those strictly after the last disagreement, including date 18. Write $a=5$ if there was none. Within this class the service charges coincide. A soft continuation at $v\ge u$ after $a$ costs 14 on date 18 and zero on $a+1$. Choose $a+1$ if one exists, otherwise 18 for the trigger discount. This is exact within the class. It needs a broader preview, still paid by the selected schedule. It selects a global optimum on all 120 streams. Charging a unit for that computation and one per date change gives savings 93,586, 518, 77,860, 506 and 495 respectively, worst excess two. This is an in-sample refinement. Its price treats local computation as one operation and assumes access to the pilots. Shipping a date to someone without the tape is a separate problem.

**A sharp obstruction.** Use the training sample and switch times 6 and 23 of seed 53,207. On the intervening mixed stretch the generator permits every individual draw to be late, box or shift. Choose every mixed pilot to contain one late and three box inputs. This gives $(u,v)=(79,104)$ at every such pilot. It always disagrees while active from index 6. Keep these same four-row inputs across all thirteen workloads. For each desired date $d<18$ choose each mixed service batch before $d$ entirely late, and each remaining mixed service entirely box. For $d=18$ use late throughout. The [construction](fiftythree/dates.py) checks 2,736 distinct input rows including the training packets, the common pilots and alternative service packets. All draws obey the support of the same population. They are deliberately prescribed, with no frequency claim.

The [13 by 13 regret matrix](../artifacts/campaign53/dates.json) has a zero diagonal and every other entry at least **18,704**. Its diagonal form has a physical explanation. Continuing one index too early into the box stretch is expensive, while stopping one index before it loses the late saving. All pilots, width, training information and switch locations agree. Prefixes of services agree up through the batch preceding the earlier of two candidate dates. Even a policy allowed to wait until the first divergent decision, without seeing the current service, faces the same conflict.

Consequently any error-free advice sent before the date is chosen, with all pilots as side information, must have thirteen possible values to guarantee regret at most three on this family. Naming the minimizing date attains that alphabet. It needs four bits in the worst case with fixed width or a prefix code. Charging one **per bit** already exceeds three in the worst case, even before switches. A monitor charging one per Boolean on the common path can give the conditional guarantee above. It cannot cover these continuations. This is a direct meeting of the execution, disclosure and fold questions.


## Exchange at an announced horizon

The [path generator](fortyfive/exchange.py) supplies 18,750 physical length-six prefixes for each of 28 graphs. Keep the first of five siblings for one schedule and the other four for the second. The [scanner](fiftythree/extend.cpp) checks the parent identity in each group. Both schedules continue to the full suffix depth, with the physical answers equal to the Campaign L archive. For the timing choice stop counting at the [preannounced](fiftythree/prospective.md) horizons 2, 12 and 20. The [benchmark](fiftythree/_bench.hpp) alternates which method supplies the reference. Each scan verifies the winning witness and the number of viable nonempty candidates read before the exclusion check. Eight keys per path remain active on every round, including negative answers.

Build at most $\lfloor\text{cap}/128\rfloor$ paths, caching keys with multiplicity at least two in that prefix. The peak counts the temporary sorted key pairs and the index array in the first phase, then the index, values and stamps in the second. Each deployed cache has one of these peaks. A shared path order, the physical search and allocator overhead are outside this incremental packed payload. The comparison program cohosts all methods to cross-check them. Each repeated occurrence after the first saves exactly one map search per layer. At equal 2,048-path coverage, sparse actually saves **283,002** searches per layer across all graphs and dense **268,818**. At the large cap sparse saves **605,118 of 840,000**, dense **1,346,996 of 3,360,000**. This reverses the forecast for savings per requested key. The 256-path samples alone give the opposite ordering (18,682 versus 18,992 out of 57,344). Both pass LII's quarter gate in 24 of 28 graphs.

The [billing rules](fiftythree/exchange.py) charge the full pilot for the entire build and both two-round alternatives. Continue with the cache when the two-round timing difference scaled to the horizon exceeds the build. Retain the selected pilot's answers for those two rounds. The other pilot buys 256 paths at 32 KiB and both partial scans, predicts payback of that sample's setup over the remaining horizon, then restarts the full chosen method, charging all pilot work. The table gives sums of milliseconds for the main horizon, initial and repeat. These are lookup and incremental cache measurements.

| Family | KiB | Direct | Always build | Full pilot | Small pilot |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sparse | 256 | 124.8 / 123.9 | 156.6 / 154.0 | 161.2 / 158.0 | 129.4 / 128.2 |
| Sparse | 1,024 | 124.8 / 123.9 | 161.1 / 158.3 | 182.6 / 177.8 | 129.4 / 128.2 |
| Dense | 256 | 456.7 / 445.1 | 505.7 / 492.6 | 523.0 / 507.2 | 460.9 / 449.1 |
| Dense | 1,024 | 456.7 / 445.1 | 551.0 / 533.6 | 601.8 / 581.0 | 460.9 / 449.1 |

Across both the [first](../artifacts/campaign53/exchange.json) and [second](../artifacts/campaign53_repeat/exchange.json) runs, 672 graph, family, cap and horizon cases in all, the small pilot beats the full pilot every time and always rejects. Neither beats direct. Forced building beats direct once, at 20 layers on a sparse graph in the repeat. The full pilot accepts once on a different case. Reuse counts alone are inadequate predictors on this host. The nested observations share work and have no independence interpretation.


## A uniquely priced lottery

The [LII scheduling trial](campaign52_decisions.md#exploration-ceilings-and-lottery-support) observes fifteen orders, two degrees and 512 rotations per window. For a rotation with area scores $A_i$ write
$$
L_i=\frac{\max_j A_j-A_i}{\max(1,\max_j A_j-\min_j A_j)}.
$$
Every group averages sixteen consecutive loss vectors **after** normalization. For weights $x_i$ on orders the criterion is $\max_g L_g\cdot x$. Train on the same 24 windows starting at 3,952 through 4,304 and retain the same 16 held windows starting at 4,336 through 4,560. Add forty windows starting at 4,592 through 5,200, with stride 32 and length 32 throughout, twenty at each degree. No new window shares an index with the earlier population at that degree. The operation being optimized is order selection in a finite price ledger.

Here are the maximum grouped losses and the maximum fresh individual loss. Numeric entries are rounded. [The certificate](../artifacts/campaign53/lottery.json) gives exact numerator and denominator strings for all the winning distributions, prices, responses and active groups.

| Allowed orders | Winning support | Training | Held | Fresh | Fresh individual |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | Any of fifteen | 1 | 1 | 1 | 1 |
| 2 | 2,9 | .861680 | .959063 | .997927 | 1 |
| 3 | 6,11,13 | .742154 | .865949 | .959201 | 1 |
| 15 | 1,2,5,6,7,8,11,12,13,14 | .602283 | .762825 | .766394 | .946921 |

The unrestricted **training optimum is unique** and uses ten orders. For the proof let $I$ be the selected columns and $J$ the tight groups. The [exact recovery code](fiftythree/_lottery.py) uses a numerical proposal only for $I,J$. Solve $L_{JI}v=\mathbf1$ and $L_{JI}^{\mathsf T}w=\mathbf1$ by integer elimination, then normalize each vector by its sum. Check the same value $q$ from both reciprocal sums, all weights nonnegative, every group at most $q$ against the primal, and each eligible order at least $q$ against the dual. This sandwiches the optimum. For the unrestricted solution every dual weight is positive, the five other orders exceed $q$ strictly (smallest difference above .015), and the square system is invertible. Every optimum must vanish on those five columns and have equality on all ten rows. For the smaller support bounds all 15, 105 and 455 possible supports are checked separately with the same rational test. The winning pair and triple are unique on training. The artifact includes the winners' dual rows. The rejected support tests are regenerated by replay.

**The pointwise problem changes again.** The [frozen](fiftythree/prospective.md) fair lottery on orders 0, 6, 13 and 14 has grouped maxima .820596, .831050, .875675 across the three populations. It avoids loss one on all 20,480 earlier rotations but loses that guarantee on 28 of 20,480 fresh rotations. A first failure is degree five, start 4,976, offset 142. Fresh mean loss is about .35135. For a strict guarantee each support must escape every mask of simultaneously worst orders on a nontied rotation. [Exhaustion](fiftythree/lottery.py) gives minimum sizes 3, 4 and 5 on training, held and fresh respectively. There are 119 minimum fresh supports and 28 pooled minimum supports of size five. The pooled list starts with $(0,6,8,13,14)$. This last repair is retrospective. The results are about these order and horizon choices. No assertion about a population beyond the observed windows is needed.
