# LVI · How much advice replaces the future cost table?

[Prediction](fiftysix/history_forecasts.md) · [LV interruption experiment](campaign55_primestops.md) · [Panel](fiftysix/advice.py) · [Plans and lower certificates](../artifacts/campaign56/advice.json) · [Independent replay](../test_composition56_advice.py)

**On the 128 LV windows the 69,865-test adaptive result needs exactly 22 profile messages if sent before either interruption.** That takes five bits per window with a public catalogue. If the sender knows the first interruption it needs at most 17 messages, and all 17 are needed at one date. There is no future charge table at the decoder. The catalogue still costs storage and a sender must identify the profile. A decoder which knows the future by its absolute position in the experiment could bypass that contract.

## Clock and comparisons

Retain the given fourteen rules on the one forward register run from 2. Verify each transition independently in integer and register form. Use the same first 8,192 transitions for calibration, the same following 128 windows and a fresh 128 windows starting at transition 24,576. The last event of the new interval occurs at 36,981 with exponent 29. The register widths are still $5,5,5,5,1,1,1,1,1,1$. Use $h=64,128$ on the first $h$ transitions of each disjoint 128-step window. No inference of independence is made.

Use LV's public relative positions. Save a register vector at the origin and a second one at the frozen date $k=33,64$ respectively, before a possible interruption there. Require exactly two losses $0\le i<j<h$. Charge priority tests for replay of erased registers, maximizing over both dates on each window and summing the maxima. The blind score retains the origin only. The midpoint and frozen columns keep the second checkpoint unchanged. Replay between requests, forward setup, storage and advice are separate from that score.

| First transition | Horizon | Blind | Midpoint | Frozen | Adaptive | Adaptive, one arrival missing |
|---:|---:|---:|---:|---:|---:|---:|
|8,192|64|70,353|40,595|40,732|33,942|34,349|
|8,192|128|145,517|81,130|81,130|69,865|70,274|
|24,576|64|70,167|40,308|40,304|33,756|34,166|
|24,576|128|143,041|81,555|81,555|68,516|68,907|

The forecast failed at 64. Date 33 **saved four tests** on the fresh windows, after costing 137 extra tests on the previous group. It has 133 worst interruption pairs there against 128 at midpoint. The date comparison uses no fitted score on the new windows.

## Decision and information timing

A profile is the cumulative test count $P$ of the window, with $P_0=0$. Upon the first loss retain the last available checkpoint at $a=k[\,i\ge k\,]$, cancel any pending save and permit one replacement at $t\in[i,h-1]$. At $t=i$ write after reconstructing the registers. Include $t=h$ as the choice to omit replacement. One missing arrival slot means **one date of this replacement** is unavailable, declared after advice and before the replacement decision. The origin and initial frozen save remain available under the LV rules.

The worst additional replay including the first restart is
$$
 C_i(t)=P_i-P_a+
 \max\left\{\mathbf{1}_{t>i+1}\,(P_{t-1}-P_a),\quad
                 P_{h-1}-P_{\min(t,h-1)}\right\}.
$$
Each term covers a consecutive interval of second losses and uses its latest date. The null action has the same value as $t=i$ or greater when $P_i\ge P_a$. More importantly $t=h-1$ is never worse than $t=h$, so the availability of the null action alone causes no boundary issue.

Let $w=0,1$ be the missing-slot allowance. The best worst charge on this window is the maximum over $i$ of the $(1+w)$-th smallest $C_i(t)$, counting distinct choices even on ties. The adversary can delete the best actual date. Two distinct choices below a proposed ceiling suffice even when one is the null action. For each $i$ the acceptable dates under this optimal ceiling form an integer interval $[l_i,u_i]$ by monotonicity of the two terms in the maximum. Requiring every window to keep its own optimum is equivalent to keeping the optimum sum because none can improve individually.

The decoder sees the horizon, $k,i,w$ and the unavailable date. It receives one profile symbol from a sender with the profile. The decision rule cannot branch on the absolute window number or use an extra side channel from a test or a register value. Spend a message once per window if sent in advance. A common message for a group of profiles works precisely when the boxes
$$
                  \prod_{i=0}^{h-2}[l_i,u_i-w]
$$
have a common integer point. Indeed at each $i$ the intersection of the original date intervals must have length at least $1+w$ in integer points. With $w=1$ the only possible exception would be an intersection consisting solely of the null action, impossible by the preceding boundary property. Given a common point use its $i$th date or the next one if blocked.

## Exact number of signals

| Start | Horizon | Before, complete | After $i$, complete | Before, one missing | After $i$, one missing |
|---:|---:|---:|---:|---:|---:|
|8,192|64|17|13|13|13|
|8,192|128|22|17|18|18|
|24,576|64|17|13|16|16|
|24,576|128|25|22|20|20|

For the before column the archive partitions the 128 profiles into boxes with a common point per group. It also gives as many pairwise disjoint boxes as groups. Hence the number is optimal. The code used a greedy colouring of the disjointness graph and an independent greedy disjoint family. **Agreement is checked** for each case. No general optimality of the heuristics is assumed. The after column permits a sender to see $i$ first. At each date take the least remaining right endpoint, delete every interval it hits and repeat. The intervals furnishing successive right endpoints are disjoint, proving equality. The largest count occurs at $k-1$ in all eight cases.

A literal common catalogue of $g$ plans uses $g(h-1)\lceil\log_2(h+1)\rceil$ bits including the optional null action. For the 22-plan case that is 22,352 bits plus 640 profile bits for all 128 windows. A single chosen arrival reads eight bits. Register saves still cost 26 bits each. One can precompute the signal by finding its group during training. A sender for a new window has to acquire its profile or prove another predictor adequate. Holding the LV catalogue fixed, the exact full-window optimal ceiling remains achievable by an existing plan on 89 and 67 fresh windows at 64 and 128. With a missing write these counts become 103 and 80 against the new, higher ceilings. These are transfer tests, separate from refitting the partition on the fresh profiles.

## A tape without rule indices

Encode each transition by the ten-bit mask of registers changed, without direction, and retain the origin vector. Twelve rules have unique masks. Rules 10 and 11 exchange the same two tokens in opposite directions. On a correct mask stream a single read of the sixth register selects 10 if positive and 11 otherwise by priority. This suffices to reconstruct every rule in order. Apply its signed changes and inspect the register vector after each step for arrivals. The panel checks the exact ordered exponent and time pairs on all 256 windows.

At 128 steps this layout costs 1,280 bits plus 26 at origin, versus the 512-bit LV literal rule word plus its origin. On the fresh population the ambiguity costs 442 extra register reads, with 53,825 token updates and 163,840 register checks for a full event scan. The LV population had 588 ambiguous masks and 53,582 changes. The masks admit a smaller alphabet code, but this experiment charges a raw physical change mask. Net changes alone have just 96 and 118 distinct vectors on the two groups, both with 128 distinct rule words. Starts 24,960 and 25,600 give the same total and different words. These collision counts concern the projected totals alone. The origin plus voluntary full priority replay can always regenerate the run.

Chronological order is essential. On [the first failed radial join](campaign55_ringhistory.md#a-higher-order-failure-returned-to-rdic) the impossible residue vector $(3,2,1,3,0)$ passes every pairwise check at the given public prefix and centre two. Its cyclic shift $(2,1,3,0,3)$ occurs literally from start 8,464 on both clocks. Allowing a cyclic rotation of the answer would incorrectly restore feasibility. On the actual register tape a rotated full list of transitions with their states has a false join between the last endpoint and the initial state. The panel verifies all 40,961 states distinct. This is a direct falsifier of the proposed freedom to rotate a chronological record while retaining transition labels and endpoints.
