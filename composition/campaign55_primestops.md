# PRIMEGAME · Two losses and a late choice of answer

[Protocol committed before scoring](fiftyfive/incoming_protocol.md) · [LIV controls](campaign54_chronology.md) · [Calculation](fiftyfive/primestops.py) · [Certificate](../artifacts/campaign55/primestops.json) · [Literal checks](../test_composition55_primestops.py)

The frozen checkpoint saved work on every aggregate, but the improvement from fitting date **33** instead of **32** reversed on the later 64-step windows. The answer needed at a cut matters separately. In the later 128-step windows, two 8-bit times per window suffice for any arrival-time interval question. The same records cannot serve an exact rule request.

## Population and retained controls

Use only the original fourteen priority rules run forward from 2. At every transition compare both the full integer interpreter and the ten given register updates. The integer **825** is reached after two steps. Rules 5, 11 and 14 are enabled, so only 5 runs. Across the 24,576 transitions the complete list of (arrival transition count, exponent) is
$$
 (19,2),(69,3),(281,5),(710,7),(2375,11),(3893,13),
 (8102,17),(11361,19),(19268,23).
$$
The first two 4,096-step blocks reproduce the LIV priority, read, write and arrival counts. Sorting each block's 3,969 complete 128-rule suffixes gives maximum common prefix plus one of 92 and 99 by adjacent pairs. The minimum uniform clipping cap separating all starts is 13 and 17. On these same cohorts the demands for rules 1, 1, 12 at offsets 0, 2, 4 still have zero common starts and pair populations $(12,11,454)$ and $(3,3,540)$ in deletion order. This test preserves the whole named trajectory.

Take consecutive **disjoint** 128-step windows. Train on 64 through transition 8,191, then test on 128 through transition 24,575. For shorter $h$ use only the first $h$ transitions of each window. These are dependent observations on one trajectory. The sole fitted choice used on later windows is the position selected on training. The window oracle is labelled separately.

## Checkpoint before knowing the interruption

Let $P_t$ be cumulative priority tests through $t$ transitions in one window. Each increment lies between 1 and 14. The initial register vector is available. If $0<k<h$, save the complete vector also at $k$, before a possible loss there. An interruption at position $i<h$ destroys volatile registers. Its **extra** replay charge is
$$r_i=P_i-P_{k[\,i\ge k\,]}.$$
Zero or an unreachable $k$ means only the origin. At two distinct interruption dates $i<j$ use $r_i+r_j$. Serving the intervening and final segments is charged separately. Each reset segment has strictly increasing residuals. Hence for $d=1,2$ it suffices to retain the last $d$ dates of each and take the largest sum on $d$ dates, counting **all** ties. Equivalently, combine the two ordered lists by trying each division of the losses between them. For a late horizon maximize over $h=16,32,64,128$ within each window. Count date and horizon ties jointly. At fixed $k$ the worst cost is nondecreasing in $h$, so this maximum always equals the largest horizon, even though its multiplicity can change.

Sum per-window maxima, then prefer fewer worst cases, then the earliest $k$. Each training winner was unique even at the first criterion. The table gives sums on the **later** windows. Oracle means a separate position per window with its charge profile known before losses.

| Losses | Horizon | Frozen position | Origin | Midpoint | Frozen | Oracle | Worst cases at frozen |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 16 | 8 | 8,671 | 4,520 | 4,520 | 4,110 | 186 |
| 1 | 32 | 16 | 17,928 | 10,203 | 10,203 | 8,759 | 143 |
| 1 | 64 | 32 | 35,465 | 20,577 | 20,577 | 17,545 | 131 |
| 1 | 128 | 64 | 73,028 | 40,851 | 40,851 | 36,325 | 128 |
| 2 | 16 | 8 | 16,775 | 8,693 | 8,693 | 8,034 | 129 |
| 2 | 32 | 16 | 35,285 | 19,909 | 19,909 | 17,209 | 129 |
| 2 | 64 | 33 | 70,353 | 40,595 | **40,732** | 34,758 | 132 |
| 2 | 128 | 64 | 145,517 | 81,130 | 81,130 | 72,324 | 129 |
| 2 | Late | 64 | 145,517 | 81,130 | 81,130 | 72,324 | 178 |

At $h=64$ and two losses, moving from 32 to 33 saved 20 tests on training but cost **137** on test. At one loss and late horizon the cost at 64 stays 40,851 with 179 worst cases. For the first later full window two interruptions at 62 and 63 attain 667 extra tests. The archive retains the distribution of oracle positions and the count of worst cases at each compared policy. A prediction of improvement over the midpoint on new data would have failed.

### Why the best location moves

For $h\ge3$ put $T=P_{h-1}$. Across positive increments at most $b$, the two-loss optimum lies in $[T-b,T]$. For any interior cut the last dates of the two segments give $T-(P_k-P_{k-1})$. Origin alone costs at least $T$. Choose $k$ where $P$ first crosses $T/2$. Both segment maxima are then at most $T/2$. In fact at any optimum each segment maximum is at most $(T+b)/2$, by putting both losses in that segment when it has two dates. A singleton has maximum zero. Thus both the location and an explicit error bar in cumulative work are available independently of a cohort. At unit charges and even $h$ the unique optimum is $k=h/2$. Equality in the lower bound demands that the two segment maxima differ by at most one. This gives a moving family without using a new program input. With arbitrary increments in $[1,14]$ no fixed location can remain optimal as the horizon diverges on an indefinitely continued stream.

**A second decision after the first loss.** Retain the origin and the frozen position until $i$. Now cancel a pending save or keep the current checkpoint until replacing it at some $t\in[i,h-1]$. Write $a=k[\,k\le i\,]$. The worst remaining charge equals
$$\max\{P_{t-1}-P_a,\ P_{h-1}-P_t\},$$
with the first term set to zero when $t\le i+1$. If $t=i$ save after reconstruction. Minimize over $t$, add $r_i$, then maximize over $i$. The aggregate later sums are **7,943, 16,731, 33,942, 69,865** in horizon order. This can beat even the static oracle. The adaptive control uses a known window profile. At $h=128$ a literal action table costs $128\cdot127\cdot7=113,792$ bits for the later windows, one seven-bit position read per first loss and up to one additional write of 26 bits. Generating it takes the stated enumeration on the known prefix sums. No benefit for an unknown future stream follows.

## What was paid when the question arrived late?

At a pair $(i,j)$ the two segments requested are $[i,j)$ and $[j,h)$ of the transitions, with arrival dates shifted by one. Keep four targets separate. They are existence of any event, ordered event exponents, arrival dates in the window, and the exact ordered rule word. At all possible single suffix starts in all later full windows these give respectively 2, 3, 3 and 13,854 different answers. Timing and exponents can have equal class counts without a generally valid conversion. At earlier blocks the [observed class counts differ](campaign54_chronology.md#how-many-register-values-must-persist).

All register fields fit in 26 bits on this run, five bits for each of the first four and one each for the last six. A checkpoint therefore writes 26 bits per reached window and each restart reads 26 bits using a public position. One common position costs seven bits if sent once. A per-window oracle position costs seven per window. The origin costs another 26 bits per window in every register comparison. These widths describe the run in evidence. A longer run needs its own range proof.

For every pair of dates, charge priority tests, register requirement reads with no short-circuiting inside a rule and changed coordinates. A date appears $h-1$ times as either interruption, and $h-1-i$ times as first interruption. This gives all three exact totals by prefix sums. At $h=128$ over 1,040,384 later window-pair requests the bill is

| Work | Blind extra | Frozen extra | Required service after the starts |
|---|---:|---:|---:|
| Tests | 590,543,650 | 297,342,306 | 403,230,168 |
| Requirement reads | 1,078,946,153 | 543,465,385 | 736,438,426 |
| Changed coordinates | 433,068,984 | 213,580,472 | 292,216,422 |

For an event readout use a fixed full scan of ten registers on each served transition, or 894,730,240 further reads on this population. The event, exponent and date contracts can all use the same scan. A rule request skips it. The repeated-service totals are an experiment over independent requests from the same saved windows. They do not charge a million failures to one execution.

* **Literal rule tape.** Store 512 bits per complete window, four per transition. The two requested words read 357,892,096 bits in all. To reconstruct event answers from this tape alone with origin registers, replay the known updates for $j+h$ transitions per request including both lost prefixes. That gives 221,601,792 tape transitions, four bits each, no priority tests, and one coordinate read and write per change, 725,285,406 of each. Add the event scans on served dates.
* **Projected arrival table.** At most two events occur per 128-step window, checked on both populations. Store two eight-bit offsets with zero for empty, adding five bits per exponent if requested. This costs 16 bits for event or date questions and 26 bits if exponents must also be available. Check both slots per segment. Two segments read 33,292,288 or 54,099,968 bits in aggregate with no priority replay. The code checks every suffix against the literal arrivals. This table alone cannot supply the rule words. For instance all empty windows agree in the table while their rule suffixes differ.
* **Choice before disclosure.** If zero test replay and direct readout of all four are required, both tables together cost 538 bits per window under these layouts. The tape plus origin suffices if replaying known updates is allowed. A projected table plus origin uses 52 bits with exact rules obtained by full priority replay. These are explicit service points, without an unrestricted lower bound on packing. All public offsets, labels and window positions are charged once or treated as query inputs. A known interval can cost less than the full-window layout.

Building any table on the later run requires the forward transitions once, **73,598** tests, 134,438 register requirement reads and 53,582 coordinate changes. Add 163,840 register reads if recording the event stream and the specified writes for the chosen layout. The prefix through 8,191 is already supplied by calibration. Starting from 2 afresh also pays those earlier transitions.

### A filtered request must pay for its group

The following additional filters are diagnostics. Try successive complete later windows until the suffix starting at 32, 64 or 96 contains an event, contains an exponent above 17, has an arrival date congruent to one modulo four, or begins with rules $(1,2)$. Return the complete named suffix answer even on each rejected attempt before applying the filter. This fixes the stopping convention. The first three filters each take **25** attempts for every cut. Their common first match starts at 11,264. Blind replay from available origins uses 14,735 tests, 26,699 requirement reads and 10,389 writes plus the suffix scans. With projected records the selection reads 400 or 650 bits including all misses. Literal replay uses 12,800 tape bits. Ignoring unlike bit and register costs, the projected table's full construction first saves priority tests over blind replay on the fifth repetition of this workload.

The ordered-rule filter takes 26, 26 and **50** attempts. The last uses 28,956 tests or 6,400 direct tape bits. The event projection has no such ordered readout. A filter that knows the successful window in advance would suppress up to 49 failed attempts. This is the same distinction between reaching a group and answering inside it that appears on [predecessor trees](campaign55_inbank.md). In reverse the three incompatible rule observations give the [whole-mask test](campaign55_ringhistory.md) a case where every pair is supported and the cost of a failed full join must still be paid.

Run `python -B -m composition.campaign55 primestops` and `python -B -m unittest test_composition55_primestops`.
