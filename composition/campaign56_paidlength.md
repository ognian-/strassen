# Campaign LVI · When to stop asking, when to stop reading

[Protocol](fiftysix/fee_predictions.md) · [LV installed trees](campaign55_stopaddress.md) · [Search](fiftysix/_datescope.cpp) · [Books and all paths](fiftysix/_datescope.py) · [Panel](fiftysix/paidlength.py) · [Certificates](../artifacts/campaign56/paidlength.json)

Keep the eight acquisitions, equality queries with repetitions, two possible service caps revealed later and private interrogation. Add the named deletion measurement in the last row only. A single error may change an equality or named reply, a payload bit, or, in the exposed convention, a header bit. The sender sees no damage flag. The receiver first learns **the length from the header alone**, then the payload, then the cap. Empty payloads count. The decision must work for every original client explaining the received transcript. Optimize the worst actual path cost of interrogation plus payload, adding $\lambda b$ for a $b$-bit length field.

## Exact over arbitrary adaptive interrogations

Columns beyond each displayed list stay constant. The reliable menus have at most $2^b$ lengths.

| Service | Separate reservations, reliable, $b=0,1,2,3$ | LV joint, installed | Joint optimal, reliable | Joint optimal, exposed, $b=0,\ldots,5$ |
|---|---|---|---|---|
| 4,4 | 11, 10, 9, 9 | 11, 10, 8, 8 | **11, 9, 7, 7** | **11, 11, 9, 9, 8, 7** |
| 4,4 with named deletion | 16, 15, 14, 14 | 16, 14, 13, 13 | **16, 13, 12, 11** | **16, 16, 14, 13, 12, 11** |

At positive fees the reliable intact optimum changes from $b=2$ to 0 at $\lambda=2$, with 1 tying there. The exposed intact transitions are $5\to2\to0$ at $2/3,1$. For the named game the reliable optimum changes $3\to1\to0$ at $1,3$, with 2 also tying at 1. Its exposed optimum changes $5\to0$ at 1 where 2, 3 and 4 also tie. For separate reservations under exposure, use the reliable columns for one, two or four lengths according as $b<3$, $3\le b<5$, $b=5$. The protected length count bounds that reservation from below and ordinary protected books attain it.

**Reverse test.** Grant shorter replies only on transcripts impossible for every honest client, requiring one protected length on all honest paths. Even with arbitrarily many such discounts the respective bills stop at 9 and 14. A single truthful length needs width 5 or 7, and some forced honest path needs depth 4 or 7. Both bounds are attained with just one additional length. This explains why rearranging queries helps but spending the error alone does not achieve the full gain.

If the actual payload boundary is supplied publicly, an exposed header can be ignored. Keeping a cap of $2^b$ publicly indicated lengths then gives the reliable column. A reliable scheme also withstands an ignored header flip. Conversely the revealed length replaces the header in the reliable menu convention of one address per length. This comparison gives no price to the additional end signal and forbids using redundant addresses as a second payload.

## Why the books suffice, including a damaged stop signal

Every length used on any truthful path needs a header whose closed radius-one ball is disjoint from those of all other such lengths. A length used only after a certified lie needs a distinct address outside those balls. These conditions are necessary by decoding before the payload. They suffice by assigning one address per length. In particular with one exposed bit no additional length fits, with two only a single length can be protected, and with three two protected lengths exhaust the address space. Four bits allow two protected lengths plus six spent-only ones. Five allow four plus eight.

Each forced action $i$ needs one protected payload word on each truthful path to it. Keep the shortest such length $p_i$ for the lower bound. On every truthful forced path of depth $t$, $t+p_i\le C$ where $C$ excludes the fee. At any one length the selected words need disjoint radius-one payload balls. This argument assumes the same address for a length. Distinct addresses for the same length, if used as additional payload, would change the channel. The [LV capacities](campaign55_stopaddress.md#certificate) at lengths zero through seven are $1,1,1,2,2,4,8,16$. A length $l$ with $k$ centers leaves at most $2^l-k(l+1)$ other raw words outside their balls. A spent-only path can also reuse its own protected word.

Every admissible interrogation must reach depth $D=6,9$ respectively by the [LIV depth tests](campaign54_swaps.md). At least two distinct raw messages are needed with length at most $C-D$. Indeed prune the interrogation at every node whose surviving clients already have a common decision. The deepest remaining question has depth at least $D$ counting the reply. Its parent has no common decision. Thus in the original protocol at least two distinct undamaged transmissions occur at this depth or later. In particular $C\ge D+1$. A fixed length needs width at least 5 or 7 respectively, giving 11 or 16 exactly.

### Exact deadline tests

Index the actions from zero in the archived order. Normalize each other action to one accepted on a superset of clients. The intact lower test keeps a fifth option $(1,5)$ to make this valid, dropping it only for constructions. The named game has nine actions and each client has exactly one normalized answer. In both tests each main action is uniquely required on some original client.

The recurrence keeps all possible clients $X$ and the subset $U$ possible honestly. On reply agreeing with mask $Y$ the successor is
\[
((X\cap Y)\cup U,\ U\cap Y).
\]
Stop if one action serves all of $X$ and fits its remaining budget. Otherwise try every question nonconstant on $X$ and require both successors to win. A constant question can be replaced by simulating the truthful reply for free. For a test limiting only truthful clients forced to specific actions, the recursion may also stop when no such client remains in $U$. For the intact weighted **lower** test charge the required protected length only when $U$ contains a forced client, letting other transmissions be free. For named weighted lower tests, a bound on all paths to a normalized action can be imposed directly. Full construction tests charge the protected length whenever $U$ is nonempty and the chosen spent length otherwise.

Two exact prunings keep the search finite in practice. For a forced client of type $i$ with an incompatible rival still present, its faithful future must last at least one more step, two if some rival remains honest. An honest $i$ can itself spend a lie to force one more step by imitating the rival once. This works even if planned questions agree on the two clients, since the adversary can answer identically for that step without spending a lie. Also, with $t$ remaining slots and minimum terminal charge $m_i\le p_i$, a still honest forced representative consumes at least
\[
2^{p_i}+(t-p_i)2^{m_i}
\]
leaves of the complete depth-$t$ tree. A faithful finish after $d\le t-p_i$ leaves $2^{t-d}$ slots there and $d$ disjoint branches for a lie, each using at least $2^{m_i}$. Minimize at $d=t-p_i$. An already spent type consumes $2^{m_i}$. Sum over distinct forced actions only. The panel retains the rejected deadlines, call counts, winning trees, headers, words and path histograms. It replays every legal lie and flip against **unnormalized** acceptable sets and intersects them for each received message.

### Exhausting the smaller bills

**Intact.** The rejected single-action tests force truthful depths at least $(4,3,4,3)$. With two lengths and $C\le8$ the shorter is at most 2. At most one protection fits there so the longer must be at least 5, impossible for both hard actions. The same lower bound applies with three exposed bits since either a single length is protected or there are just two lengths total. With four exposed bits and $C=7$, two protected lengths of at most 4 must fit all four protections. Necessarily they are 3 and 4, both saturated. Actions 0 and 2 require the shorter one. The relaxed weighted test rejects $(3,4,3,4,0)$ even with every spent transmission free.

**Named deletion.** Every normalized label requires truthful depth at least 6 and labels 4, 6, 7 require at least 7. Hence $C\le10$ would put nine protections into seven places at lengths through 4. With only two lengths and $C\le12$ the shorter is at most 3 and the longer at least 6. The three hard labels cannot fit the shorter one. With two exposed bits a single protected length forces $C\ge14$, with three the two-length argument gives 13 and with four $C=11$ would require nine protections at two lengths through 5 where at most six fit.

For the last reliable lower bound suppose four lengths attain $C=11$. Nine protections through length 5 require exactly $\{l,3,4,5\}$, $l\le2$, all capacities full. At $l=0,1$ there is only one possible undamaged message of length at most 2. So $l=2$. Then at most four labels can use any reply of length at most 3, counting even the single spare raw word at 2. At least five labels must always finish their interrogation by depth 7. None of those five can have a required truthful depth of 7. Indeed in the pruned tree the last parent on a longest truthful path to that label retains an incompatible rival. Lying on the last answer keeps both possible and forces another query. All other paths have depth at most 9 since the minimum length is 2. The six possible five-element subsets of $\{0,1,2,3,5,8\}$ all fail these paired deadlines.

This is a finite service and stopping theorem. More general framing where payload bits help identify the boundary, multiple addresses per length, or a separately corrupted address and interrogation remain open.
