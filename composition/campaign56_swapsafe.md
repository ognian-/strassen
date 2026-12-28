# LVI · A missed update between two physical steering checks

[Rule before launch](fiftysix/reuse_plan.md) · [Initial two-step tests](../artifacts/campaign56/swaptwo.json) · [Fresh legal obstruction](../artifacts/campaign56/swapfault.json) · [All ledgers](../artifacts/campaign56/swapsafe.json) · [Tests](../test_composition56_swapsafe.py)

**On all 185,976 legal two-edit continuations from the 144 initial schedules, the old one-edit certificate still returned the correct answer.** None of the initial schedules met our stronger sufficient condition. Both predictions failed there. At check 15 of the fresh first stride a two-edit certificate appeared. At check 66 two legal moves broke the one-edit rule. Checking the initial schedules alone would miss both effects.

## Geometry with no disclosure of the edit address

Retain one ordered local pair from an eight-cut block that was completely read. On resumption use the original [one-edit construction](campaign55_guardpairs.md). An inverted ordering means to read the two retained scores again before merging with the five freshly scanned blocks. Cut zero is immutable. A legal adjacent swap changes only the cut between those operations. Neighbouring scores differ by at most one.

To certify the same two winning addresses after up to two edits, take the paid block and its immediate neighbours only where their blocks were read. Include changes at either observed neighbour. For each pair of susceptible positions $i,j$, keep every other reading as an anchor. The possible new score at $i$ satisfies
$$
\max_k(V_k-|k-i|)\le W_i\le\min_k(V_k+|k-i|),
$$
with $k$ ranging over anchors. Use the analogous bounds at $j$, and require $|W_i-W_j|\le|i-j|$. These inequalities suffice for an integral one-Lipschitz extension by the minimum of the upper cones. Permit unchanged values at both positions, so testing pairs includes single edits. The [checker](fiftysix/swaptwo.py) accepts if the winning address set is constant, and allows skipping both rereads only when the ordered scores also stay fixed. This is exhaustive for the local metric relaxation. Actual gate dependencies further restrict the attainable changes.

The [new first schedule](fiftysix/swapfault.py) first gives a strong pair at cuts 40,41 after eleven physical swaps. At the later failing check the retained cuts 16,17 both score 18. Swap at zero-based positions 18,19 then 17,18. The paid one-edit procedure reports cut 7 with 19 and cut 5 with 18. Cut 18 has in fact risen to 19 and must replace 5. The archive gives every preceding edit. Both unseen writes can be reported as one if the counter loses an increment.

## One additional bit can suffice if the update is acknowledged

The service attempts to track every write until its invalid threshold is reached. One attempted register update may fail to take effect during a retained record. Both failed and successful attempts are charged. The reader receives only a paid validity response and the released balance after service.

* **Ideal** has a reliable count saturated at two. Accept counts zero and one with the original certificate. Lock two visits.
* **Zero** accepts only a recorded zero. Under one loss there has been at most one actual event. Stop tracking at recorded one and lock two.
* **Two** uses the stronger geometric certificate. Accept recorded zero or one and lock three. At most two real events can be hidden behind acceptance.
* **Acknowledged** attempts a count increment and one additional saturating bit update per tracked event. The bit accumulates any failure acknowledged by the counter. If the main increment fails, the bit succeeds since this is the only loss. A missed bit update alone cannot hide a missed increment. The sum of the two states is therefore the exact number of events through saturation at two. Lock four. No address is exposed.

The last hardware assumption matters. Suppose both registers receive only a common tick with a simultaneous update, without seeing whether the other update took effect. Require exact acceptance on zero and one tick and rejection on two, despite one missed register update. Both registers must change on the first successful tick, or one loss could leave the initial state. On the second tick the extra saturating bit cannot change again. Losing the other update leaves the accepted one-tick state. This impossibility concerns a single monotone auxiliary bit without acknowledgement. It excludes neither a richer counter nor a self-checking write.

Use a swap followed by its inverse. In the first plan, even when both edits leave all final scores unchanged, ideal and acknowledged validation expire. A two-edit certificate could still work with one missed update and two physical changes. With initial reserve 48 the no-fault two-check bills over scan, including the final copy, are 5 for Ideal, 7 for Acknowledged, zero for Two because the stronger certificate was absent. The [two earlier third-check examples](../artifacts/campaign56/swaptwo.json) remain as controls. With opening reserves 8 and 16, edits at 1 and 6 give excesses 8 and 9. Two edits at 12 give 8 and 2. A larger reserve can induce a more expensive renewal.

## Paid renewals and the worst stopping branch

Pay a copy price $p$ only when that and the full tracking lock fit. Ask for the validity bit at price $q$ only when affordable outside the lock, before seeing the tracking debit. A successful response saves seven or five visits against the 48-cut scan after charging retrieval and any rereads. No stale score is reused on a failed or skipped validation. Only fully rescanned blocks may be recertified. We keep the original schedules, the LV schedules and the [new physical tapes](../artifacts/campaign56/swapstreams.json) with all their multiplicities. Use reserves 0,3,8,16,48. The changing prices cycle through $p=1,3,6,2$ and $q=3,1,2,4$.

[Track every attainable state](fiftysix/swapsafe.py) by balance and retained pair. A loss before reaching saturation is equivalent to losing the first update, since counts have no address dependence. A late ineffective loss gives the ordinary trajectory. A fresh fault is allowed per retained record. Merging equal states is exact since accumulated excess over scan is the opening reserve minus current balance. Taking the smallest reachable balance after each final copy bounds each stop, even if a fault makes future savings larger. Every balance stays nonnegative. This returns the display rule to a physical edit problem. Both a delayed quote and a tracked certificate can expire after paying to acquire them. Reserving the full possible debit before the fee arrives prevents overdraft without requiring access to the hidden event.

The table reports aggregate worst terminal excess over 836,352 visits on the fresh seed, with opening reserve 48 per schedule. Negative entries save work. The first four columns use unit charges. The last two use changed prices.

| Stream | Ideal | Zero | Two | Acknowledged | Two changing | Acknowledged changing |
|---|---:|---:|---:|---:|---:|---:|
| 1 | −42,192 | 6,768 | −10,152 | −29,808 | 3,672 | 6,552 |
| 5 | 6,912 | 6,912 | 6,912 | 6,912 | 6,912 | 6,624 |
| 43 | 6,912 | 6,912 | 6,912 | 6,912 | 6,912 | 6,624 |
| Equal bursts | 6,912 | 6,912 | 6,912 | 6,912 | 6,912 | 6,624 |
| First unequal | 6,768 | 6,912 | 6,912 | 6,744 | 6,816 | 6,576 |
| Second unequal | 6,870 | 6,912 | 6,912 | 6,765 | 6,912 | 6,687 |
| Reactive | −42,048 | 6,768 | 432 | −29,808 | 6,552 | 6,552 |

Acknowledgement won against the two-edit geometric remedy on fresh stride one under unit costs, and lost to it under changed prices. At unit prices Two saved 9,288 on the oldest reactive tape, saved 14,688 on LV and lost 432 here. All three are local pair policies without a global fallback. The reactive schedules respond to the original waiting reader. We keep the resulting physical tape identical across all alternatives. Storage, bill and validation are logical visits. No throughput inference or independent-sample interpretation is made.
