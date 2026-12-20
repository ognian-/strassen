# Campaign XXVI · Where the price first changes

[Register](campaign26.md) · [Frozen choices](twentysix/protocol.md) · [Prior price laws](campaign25_prices.md)

## Simultaneous Jones decisions

[Width and IX driver](twentysix/representations.py) · [Orders and full bills](../artifacts/campaign26/representations.json) · [Additional paired test](twentysix/coupled.py) · [Residual pairs](../artifacts/campaign26/coupled.json)

For the exact [XXV addition alphabet and final $R_{32}$](campaign25_prices.md#a-shorter-simultaneous-jones-separation) the shortest pre-edit history per side lies in **[199,431]**. The common counts in order $R_0,R_1,R_2,R_4,R_8,R_{16},R_{64},R_{128},E$ are
$$
 (3,92,24,0,36,16,94,34,4).
$$
A local exploratory search perturbed counts from the previous witness. The certificate is the short vector itself and an unrestricted optimal-order replay on all fourteen tests. As before the two parity halves of 128 retain identical moments through degree seven.

| Law | Initial on either side | Edited even | Edited odd | Best combined | Excess |
|---|---:|---:|---:|---:|---:|
| Width | 1,133,324 | 1,276,858 | 1,184,006 | 2,504,182 | 43,318 |
| IX | 3,062,177 | 3,087,660 | 3,087,359 | 6,175,320 | 301 |

Both initial combined optima have zero excess. The edited individual optimum counts are 720 and 120 for width and 5,040 and 120 for IX. The tests retain the 532 and 461 controls. The [marked experiment](campaign26_history.md#chiral-ordered-readings-and-a-single-reset) also uses this new history.

### Sharing the count of $R_0$

Apply the [XXV prefix reduction](campaign25_prices.md#a-necessary-prefix-bound). Normalize away any test rejecting no surviving row. Among the eight toggles, either auxiliary Q5 or Q6 may also be used before Q13. The plain and augmented full prefixes total 403,200. Stopping before the eighth toggle has parity-independent bill. Separation requires one side to beat every such stop strictly. Use the same signed price inequalities for deletions, delays, advancing a later test and blind completions. A floating-point proposal for multipliers only improves a bound through exact signed integer recombination.

It suffices to consider at most 303 common additions. Write $z$ for the number of $R_0$.

1. With $z\le2$, before insertion every odd width optimum must be full. For each of the 765 possible unfinished subset masks with at most one auxiliary, the archive gives an order completing the remaining toggles. If $d$ is its bill minus stopping now, the upper bound $d_{\rm odd}+2(d_0)_++303\max(0,\max_{j\ne0,32}d_j)$ is strictly negative. This includes masks where the auxiliary and Q13 have already occurred. A common optimum would therefore have to be a full even optimum too. Run the pre-edit width inequalities with **weak** comparisons throughout and no fixed insertion. Only 184 odd orders survive, no even one. Hence $z\ge3$.
2. After insertion the strict width screen leaves 368 full candidates. Each has no auxiliary and ends at toggle index five. Dropping that test gives candidate minus competitor bills $35888(1+z)-100282+12n_E$ and $35888z-200564+12n_E$. For $z\ge6$ both are positive. Hence $z\le5$.
3. Insert the fixed count into each IX price column on both sides and set the free $R_0$ column to zero. Apply the strict screen anew. The residual common-count lower bounds for even and odd respectively are $(96,68),(120,91),(185,151)$ for $z=3,4,5$. Thus at least $128+3+68=199$ initial rows are necessary.

Finally intersect the width and IX necessary comparisons on the *same* remaining counts. For each surviving width order retain its inequalities on its designated side. Scan IX orders with a current lower-bound incumbent, trying joint multipliers only when a separate bound can improve the incumbent. The 2,788, 2,715 and 638 pair tests leave the three minima unchanged. These are lower certificates, with no assertion that a minimizing relaxed pair has an integral realization. The exact threshold remains open.

## Integer completions and the price dimension

[Local starts](twentysix/variations.py) · [Expansion](twentysix/power.cpp) · [Certificates](../artifacts/campaign26/variations.json)

Repeat the ordinary and symbolic controls in both price laws. Project in order through the prior 7,265 directions and **insert the 1,592 ordinary pivots before** measuring the locality quotient. An exploratory run without that second elimination gave 489 apparent independent rows. That number mixed the two spaces and is discarded. The final ranks in the last quotient are both 360. The [98,305-dimensional certificate](campaign22_prices.md) stands.

For every retained mask, try one earlier frame per available exponent at most nine. Scan $0\le h<5,0\le j<7,0\le w,g<4$ in product order with exact failure checks. End each scan at the first changed start satisfying $g+2h+3j+w=1\bmod7$, or exhaustion. Adding 2,898 starts to the previous common basis **does not reduce the 57 symbolic rows**. Literal counts remain 4 at the zero level and 86, 168 and 45 at exponents 4, 5 and 6. This is a bounded negative result.

In the second square completion double the Pell pair from power $16a$ to $32a$. The same norm, divisibility and Q11 equations are checked on full integers at all three exponents. For $e=6$ the bit lengths of $(c,d,r,u)$ grow from $(171349898,97914209,24478504,24478557)$ to $(342699801,195828439,48957061,48957115)$. These coordinates do not affect the retained charges. Using the alternative increases literal working sizes.

## Last uses and the order predictor

[Assignments](twentysix/compiler.py) · [Forward verifier](twentysix/order.py) · [Search](twentysix/order.cpp) · [Schedules](../artifacts/campaign26/order.json) · [Prediction and mistakes](../artifacts/campaign26/steering.json)

Rebuild the 41,472 XXV assignments and 246 attached menus. Preserve signs and every product identity, using the existing immutable live-set convention. Work inside the best arithmetic strata for rates 1 and 32. The first, reverse search stops at 3,000 states per cap. It finds 144 schedules at 18 and 2,448 at 19, with a lower bound of 15. Only the subsequent forward search closes the gaps.

Given the pending operation mask, previously computed values still used by a pending operation or output are determined. If a ready operation releases an input at its last use, it can move before the next steps without increasing peak. Until its old position that released value would have been live, and the newly produced value takes at most its place. All other operations keep their dependencies. Otherwise every available step increases the count by one. Exhaust such choices with memoization. Every cap failure used here exhausted its states. The limit of 250,000 per cap was never binding. Across all caps the forward solver visits 1,135,836 states, gives 6,912 infeasible caps and 2,448 improved certificates. Rename the signed operands in each new schedule and recheck the full polynomial table and backwards live count.

| Products | Adds | Best arithmetic charge | Minimum peak | Assignments |
|---:|---:|---:|---:|---:|
| 18 | 28 | 46 at unit rate | 18 | 288 |
| 17 | 31 | 575 at rate 32 | 17 | 864 |
| 17 | 31 | 575 at rate 32 | 18 | 1,440 |

This optimizes schedules on those fixed graphs. The older peak 22 and [570 comparator](campaign25_prices.md) retain their original menus.

The [learner](twentysix/steering.py) centers each feature and target within its menu, scales by training root mean square with floor one and fits negative price by ridge regression with penalty one. Inputs are exact product and signed-input reuse, earlier peak and peak gain, total, maximum and squared operand lifetimes, and negative operands. The data are available after constructing the graph. The score is a ranking experiment, with no claim of cheaper generation. Train on the first four masks for the last two. For attachments train on row hosts below 27 only. Thus the last column split below holds out both the axis and host. Every missed improvement is recorded. No decision prunes a menu.

| Held fixed-block menus | First regret | Live rule | Capacity rule | Learned | Learned misses |
|---|---:|---:|---:|---:|---:|
| Last two masks, rate 1 | 3,456 | 6,880 | 5,440 | 0 | 0 |
| Last two masks, rate 32 | 3,456 | 63,424 | 44,128 | 212 | 212 |
| New rows, rate 32 | 0 | 2,772 | 2,772 | 0 | 0 |
| New columns, rate 32 | 42 | 1,914 | 1,916 | 0 | 0 |

For [boxes](twentysix/boxes.py) vary output and child order independently, restoring signed operand indices and replaying the literal Walsh outputs. All 28 variants of the seven programs retain peak 1,600. Every variant has nine offset checks with wrap and sign counts. The [archive](../artifacts/campaign26/boxes.json) includes the XXV continuous-corner totals with all 17,824,528 tour multiplicities and a fresh whole-stream replay for each face.

## Supports and evictions

[Packed index](twentysix/comparisons.py) · [Exact work](../artifacts/campaign26/comparisons.json) · [Times](../artifacts/campaign26/comparisons-seconds.json)

A mask belongs to the OR closure exactly when every bit in it is covered by some present support contained in it. For each of 14 bits store bit-sliced counts over the 16,384 masks. Inserting a support increments the counters on all supersets for its bits. Deletion reverses this with borrow. Hence the closure can shrink and recover without a fresh subset construction. A changed price dirties exactly the live supersets of a changed support for recomputation under the same planner rule. Sum popcounts for actual outgoing counts.

At seed 26023 keep all three thresholds 256, 4,097 and 7,681, both laws and four overlap sizes. Eight steps each give 64 controls. Removing the smallest support drops one state and two edges on every run. The two-support-size case goes from 6,145 to 6,144 states. Check every index against a new packed closure and every solution against a cold planner, including tie counts and the relevant dense controls. The initial counter build is slower here, about 27 ms over eight cases versus 12 ms for rebuilding. The small-support deletion costs about 2 ms versus 9 ms. These are shared-machine timings.

[Probe policy](twentysix/execution.py) · [Streams](../artifacts/campaign26/execution.json) · [Rebuilds](../artifacts/campaign26/execution-seconds.json)

Train only on XXV. Require the last interval of the segmentation to start at batch 23, charging its probe. On fresh seeds 26001 through 26024 repeat actual training on eviction from the same 16 calibration samples and check that the order is identical. The older three missed returns and 3,969 loss stay in the archived baseline. With both loss and warm penalties one the previous learned policy probes through batch 22, misses three returns losing 6,151 and costs 1,073,651 before loss. The protected policy probes every batch, costs 1,075,658, has no missed returns or rebuilds and saves 4,144 on the combined objective. The protected fit ignoring both penalties costs 1,035,218 before 30,874 of loss and 714,240 of eviction charges. Its 120 real rebuilds took about 4.89 s. Penalty choices matter.

## Stopping anywhere in the last quarter

[Breakpoints](twentysix/primes.py) · [Raw windows and curves](../artifacts/campaign26/primes.json) · [Times](../artifacts/campaign26/primes-seconds.json)

The division budgets remain 9,000,000 and 200,000,000. For each of five lists in three traversals admit a hit only on completion of its candidate. Charge the unfinished last candidate up to the stopping point. Sort all cumulative completion prices, including both endpoints of the last quarter. Every curve is constant until the next breakpoint. Within each degree select a single method on the two XXIV training windows by minimum worst hit regret, then total regret area in division units, then menu order. Both training worst regrets are two. Preserve the [XXV schedules and 206, 203, 210 controls](campaign25_prices.md) and check the three older stopping fractions against literal scores.

| Degree | Selected rule | Old starts 1296 / 1328 | Fresh starts 1360 / 1392 | Hindsight minimum on each fresh window |
|---|---|---|---|---|
| 4 | Pair list reversed within each base | 3 / 4 | 3 / 1 | 2 / 1 |
| 5 | Union list forward within each base | 2 / 4 | 3 / 1 | 2 / 1 |

The entries are maximum hit losses against the best of the fifteen traversals at that same fraction. The fresh windows agree on a miss of one above the best fixed regret at 1360 and no miss at 1392. Ranking and pricing times remain separate from division budgets.
