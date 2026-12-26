# Campaign LIV · When a shorter test changes which earlier key matters

[Question families](campaign54_unlabelled.md) · [LIII traffic](campaign53_search.md#hits-versus-work) · [Short predictions](fiftyfour/prospective.md#short-reversals-before-running-the-affected-addresses) · [Pricing convention](fiftyfour/prospective.md#an-offline-bound-before-examining-the-full-live-bills)

On two orders of the same keys, splitting storage can be better on one and worse on the other. The smallest reversal by a single adjacent exchange takes **171 requests** at the old 96-seat control. Screening by a single algebraic identity can destroy the reversal by removing 23 distinct marked keys. There is also a negative result on the whole measured menu. At an access fee of one probe, **skip the index** in each mixed ordering, for every nonnegative price of a new entry.

## 1. Sharp small reversals at 96 seats

Take 24 marked keys $H_1,\ldots,H_{24}$ and 73 ordinary keys $C_1,\ldots,C_{73}$. Start empty. Compare shared least-recently-used storage with banks of 24 and 72 using that same rule. In this section score by the difference in hits, split minus shared, on these exact alphabets. The [two address lists](fiftyfour/orderflips.py) reproduce the LIII controls then take disjoint keys of the same kinds. The second list tests the predictions. No algorithm is allowed to see the addresses' generating names.

* A gain requires a marked repeat with all 96 other keys intervening. A loss requires an ordinary repeat with the 72 other ordinary keys intervening and at most 95 different intervening keys overall. This follows by counting distinct predecessors more recent than the previous use. All ordinary hits in the reserved cache also hit in the shared one because at most 24 other marks can occur.
* Two streams with the same multiplicities and opposite strict preferences must therefore use all 97 keys and repeat a key of each kind. **99** requests suffice. In one order put $H_1$ at both ends and repeat $C_1$ consecutively among the others. In the other use $C_1,H_1,H_1,C_2,\ldots,C_{73},C_1,H_2,\ldots,H_{24}$.

For an adjacent exchange only hits **ending** or **starting** at the exchanged keys can change. Indeed other reuse intervals see both or neither. Consider the ending intervals. Swapping the order of two distinct requests can change the total hit count by at most one. A change occurs if one of them is the oldest resident and the other is absent. The key that could gain from going first is necessarily the more recently seen of the two. When they belong to the same bank this comparison of recency is common to both policies. Thus the changes of the two hit counts cannot have opposite signs. The difference changes by at most one here and by at most another one for starting intervals, by reading backwards. Strict reversal needs both.

1. For a cross-bank exchange the bank orders are unchanged, so both sides must change a shared hit. This requires at least 96 distinct preceding and 96 distinct following keys. A swap of two marks has the same lower bound because the marked bank never loses a repeat. The cross-bank minimum is **194**.
2. With two ordinary keys, on each side either the 72-seat bank must be at capacity or the 96-seat shared cache must be at capacity. Either requires 72 distinct ordinary keys on that side. Counting the exchanged two gives at least 146 ordinary appearances. A gain in one of the streams also requires at least 25 marked appearances. The ordinary minimum is **171**.

Write $H_{i:j}$ or $C_{i:j}$ for the indicated consecutive list. The parentheses enclose the only two positions exchanged.
$$
\begin{aligned}
&H_1,C_1,C_{2:72},H_{2:12},(C_{73},C_1),H_{13:24},H_1,C_{2:72},C_{73},\\
&C_1,C_{2:73},H_{2:24},(H_1,C_1),H_{2:24},C_{2:73},H_1.
\end{aligned}
$$

The [exact replay](../artifacts/campaign54/orderflips.json) gives the following differences. In each row the first column of answers is before the exchange or reorder. On this second cohort the first reduced test rejects all but one marked key and no ordinary key. Values after one test stay the same through the full six before lookup.

| Requests | Full, first | Full, second | Filtered, first | Filtered, second |
|---:|---:|---:|---:|---:|
| 99 | $+1$ | $-1$ | 0 | $-1$ |
| 171 | $-1$ | $+1$ | $-73$ | $-71$ |
| 194 | $+1$ | $-1$ | $-73$ | $-73$ |

On the 171-request example the reserved cache writes 170 records and then 168 after the swap. Its two-byte link writes change from 1,283 to 1,269. On the first presentation, screening shrinks those numbers to 147 and 1,143. Shared storage now writes only 74 records and 739 links. Thus a single screen can reduce physical writes while making an apparently useful choice of bank much worse. The shortest-length result concerns these two policies and this alphabet.

## 2. A prefix before lookup, then a suffix on a miss

Keep the LIII delayed thin order and the two mixed orders of 188,160 queries on the same 95,312 keys. There are 96, 283 or 2,331 slots. The split uses $\lceil c/4\rceil$ marked slots at capacity $c$. The marked feature tests for at most two physical row words. It is unchanged by an invertible basis change on the slices.

A prefix is a set of reduced tests with a fixed order. Only requests passing the prefix reach the index. On a hit retrieve the final answer. On a miss finish with the remaining tests of a sufficient panel, or with all fifteen original product tests. Insert the verified answer and evict if necessary. A prefix cannot destroy a hit on any **surviving** key. Both occurrences survive and there can only be fewer different intervening keys in its bank. It can remove hits by removing a key entirely and create new hits on other keys. The [distance audit](fiftyfour/screenstacks.cpp) replays every one of the 127 proper subsets of seven tests and verifies this monotonicity on each reuse. It records misses by exact answer mask, gained and removed hits and marked hits. These audit tables are unavailable to the live policies.

For a fixed prefix $P$, the surviving order, misses and access counts are independent of the order inside $P$. Minimize the number of early tests by the [prefix recurrence](campaign54_unlabelled.md#3-transfer-to-new-keys). For the suffix use a second dynamic program on the **miss** histogram. From any set $S\supseteq P$ of size below six, pay the number of misses passing $S$ and choose one additional direction, stopping at six. We also evaluate paying fifteen tests on each miss. The [price generator](fiftyfour/charttariff.py) retains skipping the cache altogether. These are exact optima within this class of fixed two-stage policies. They use retrospective stream counts.

**A weak return from a more precise order.** Changing the suffix from the best order on all survivors to the best order on misses saves zero tests over every prefix and both banks at 96 and 283 slots. At 2,331 only one of 254 cases improves in each mixed order. The largest gain is four probes among 642,658. That case has the quarter split and no prefix at all. The [independent price comparison](../artifacts/campaign54/chartlimits.json) uses the lexicographic first optimal continuation on all survivors as the control.

## 3. Two prices reveal a missed prediction

Let $D$ be the no-index minimum in reduced questions. For a cached program with $P$ questions, $A$ accesses and $M$ new entries compare
$$
                     P+\alpha A+\lambda M
$$
with $D$. Take nonnegative prices. At fixed $\lambda$ the largest competitive access price is the upper envelope of $(D-P-\lambda M)/A$, clipped at zero. This also characterizes the entire region where no index can improve the bill. The [envelope](fiftyfour/chartlimits.py) uses rational breakpoints. The following entries are **maximum** break-even prices, at free writes.

| Capacity | Thin | Interleaved | Grouped | One policy, sum of both mixed bills |
|---:|---:|---:|---:|---:|
| 96 | $11/5292$ | $215/1944$ | $5929/15552$ | $2143/10368$ |
| 283 | $1/2$ | $11027/32256$ | $3551/9072$ | $3053/9072$ |
| 2,331 | $1/2$ | $2213/4032$ | $3085/4536$ | $6371/10368$ |

Thus the forecast of a useful partial lookup at the registered $\alpha=1$ fails for **all** write prices if the index can be skipped. The [full curves](../artifacts/campaign54/charttariff.json) also include mandatory lookup and the direct-miss alternative. At $\alpha=\lambda=1$ the two mixed orders each cost 719,040 without the index. Requiring lookup at capacity 283 raises them to 868,468 and 871,140, respectively. Their cheapest prefixes then agree on $4,6,5$, but the first wants a split and the second wants shared storage.

For comparison set $\alpha=0$. At capacity 283 on interleaved data, use $4,6$ before lookup up to write price $1599/14408$, $4,6,5$ until $33081/85741$, then no index. At a breakpoint both adjacent bills agree. With both fees zero, restricting the two streams to the same frozen policy costs 24,125 extra questions in the sum. The dynamic programs include every order. None of these tariffs attempts to predict the exact processor cost of a probe.

## 4. Physical replay and the last unused update

[Runs](../artifacts/campaign54/chartstream.json) · [Repeat](../artifacts/campaign54_repeat/chartstream.json) · [Cold windows](../artifacts/campaign54/chartalternating.json) · [Cold repeat](../artifacts/campaign54_repeat/chartalternating.json) · [Checks](../artifacts/campaign54/chartbillcheck.json)

Use the [packed index](fiftyfour/chartstream.cpp) with the earlier generator, tree and rank test [imported directly](fiftyfour/_chartstream.py). Count 128 persistent control bytes and 14 per slot. Each inserted record writes five key bytes and one answer byte plus the counted two-byte link assignments. Each cold start includes zeroing the payload. Heat tests, sample generation, key normalization, incremental equations, row cancellations, idempotent image tests, comparisons, evictions, discards and every actual miss are included in the live job where used. Link counts exclude control registers such as the root. Statistics, test harness, external stream and transient workspace are outside the payload. A general linear panel can also run after adding the second physical row to the first, which kills invertibility there because both fix the common vector.

For each of two invocations take the median of three job orders. The entries below are local milliseconds. The six, grid and ten use the frozen orders and no cache. The last column uses four early probes and the remaining two on a miss, at 283 slots with a quarter reserved.

| Stream | Direct | Six | Nine | Ten | Four before lookup |
|---|---:|---:|---:|---:|---:|
| Thin | 4.10 / 4.10 | 5.25 / 5.27 | 36.82 / 37.13 | 39.22 / 39.63 | 9.06 / 9.02 |
| Interleaved | 19.45 / 19.57 | 22.73 / 23.12 | 170.56 / 171.85 | 182.39 / 184.15 | 41.59 / 41.75 |
| Grouped | 18.56 / 18.60 | 22.19 / 22.48 | 163.63 / 164.83 | 175.52 / 177.37 | 41.35 / 41.73 |

Both invocations have identical work counters across 210 main and 208 cold configurations. The [bill audit](fiftyfour/chartbillcheck.py) reconstructs the ordinary probe, miss and hit counts with the independent distance method on 195 jobs. On the other 15 it checks the answer totals in the changed chart. The live solver checks each answer against the physical generator. It verifies all cold counts against separate ordered dictionaries. No timed cache variant wins over direct checking on either mixed order. For example, on the interleaved split at 283, early depth four reduces insertions from 183,756 to 83,053 and raises hits from 4,404 to 11,027. The probe count increases from 697,992 to 702,362 because hits have paid for the prefix.

**Credit after screening.** Alternate the 4,096-request windows of [LIII](campaign53_search.md#paid-decisions-and-failed-transfers) four times in both phases. Each starts cold. Use first the 97-key cycle, then its 73 ordinary keys only. Reproduce the earlier hit pairs $0,1006$ and $4023,0$. Repeat with the disjoint set. A policy starts with no credit. Each surviving marked hit adds one, and 24 credits buy a split for the next window. The policy reads only its **actual** hits. Charge the question, access and new-entry tariff at unit prices, then report additional control work as one per flag on surviving requests, one per marked hit update, one decision per window and one debit per activation. The initial reserve is zero. Credit debits model a grant of permission and are not another batch of 24 arithmetic operations.

For the original alternating sequence with one early question, the first window produces 126 marked hits. The remaining seven run split, ending with 336 credits. The tariff alone costs 215,934 against 65,508 for constant shared, 233,892 for constant split and 65,508 with hindsight per window. Add 29,683 control events for the credit rule. Starting in the other phase gives 191,796 plus 29,682, including 126 unused updates on the final window and 360 ending credits. With no early test the credit rule never activates here. Screening can create convincing hit evidence for a reservation that makes the final bill much worse. The [ledger](../artifacts/campaign54/chartbillcheck.json) retains all seven depths and both phases on both cohorts.
