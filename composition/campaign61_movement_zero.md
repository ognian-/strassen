# One zero is enough to repeat the six

[Movement](campaign61_movement.md) · [Predictions](sixtyone/movement.md) · [Construction](sixtyone/movement_zero.py) · [Charts, integers and prices](../artifacts/campaign61/movement_zero.json) · [Independent replay](../test_composition61_movement_zero.py)

**Before each new block publicly require only that the reference begins with zero. Leave every other digit open.** Offer all compatible words at each date, taking the earliest date and using any tie rule. From either [entrance in LX](campaign60_movement_collatz.md), every prescribed finite number of six-drops is possible. No private steering message is needed. With zero committed letters, the original 16 forces a zero-drop and reaches precisely the frozen 17, whose best next drop is four. Thus one is sharp for this commitment rule.

The subject of the result is the synchronized pair of shortcut orbits. The public rule concerns which hypothetical reference words may preempt a chosen word. Each witness has one actual positive reference and one positive companion. The starts vary with the requested length. Nothing here gives an infinite run on one integer.

## Geometry of the choice

Retain the [same library and thresholds](campaign57_movement.md#a-sharper-calendar-with-a-bounded-loss-of-level) through date 17. A reference word $u$ of length $n$ has cylinder $x_u$ modulo $2^n$, minimum companion weight $t_u$, and open height interval $I_u$. With $s$ ones the limiting height changes as
$$
 h'=(3^s h-q_u)/2^n.
$$
Start $q=0$, multiply by three on a one and add $2^j$ on a zero at position $j$ starting at zero. Write $V=3^k$ at level $k$ and $R$ for the current offset. The companion cylinder is $z=Vx_u+R$ modulo $2^n$. Select $s-t_u=6$ and a cylinder with shortcut weight $W_n(z)=t_u$.

Fix the smaller strip $J=[41/40,161/100]$. Intersect $I_u$ with $h'\in\mathrm{int}(J)$. Delete closed subintervals where even moving all companion ones to the end would cause an earlier stop at a proper prefix. Greedily extend the covered portion of $J$ as far right as possible, using only words beginning with zero of length at most 16. Trim the left edge of each new chart halfway to the already reached endpoint, retaining strict overlap. **25 charts** cover $J$. This step alone would prove only a claim about prefixes.

Here is the competing-word test. In each chart list every other zero-initial $v$ of length $m\le n$ whose interval meets the chart. Require, simultaneously,
$$
 W_m((z+V(x_v-x_u))\bmod 2^m)<t_v.
$$
It suffices to retain $b$ bits of $V$ where $2^b(x_v-x_u)$ is divisible by $2^m$ for every competitor. Take the least such $b\ge3$. At the entrance $k$ is even and each six-drop preserves this. Every possible $V$ is therefore one modulo eight. Try cylinders in increasing order and keep a cylinder whenever it eliminates some unserved residue in that class. The archive gives **197** cylinders in all. At most 12 power bits are needed. Every residue is served on every chart. This also defeats every rival on the last date. No assumption of independence between competing cylinders is made.

This proof does not transfer unchanged to the original strip. Even with length 17 the zero-first prefix test on $[1.01,1.79]$ leaves an open gap from $1610707/1594323$ to $40271771/39858075$. At length 15 on $J$ it leaves a gap after $61097/59049$. The tests use limiting heights. Neither gap refutes other invariant sets. Length 14 **cannot** support all repetitions from these entrances. Before testing any companion, just two candidate sixes of length at most 14 fit after 16 and neither exit admits another. After 17 there are none. Length 15 remains open.

## Actual integers

Keep the prescribed 22 letters, the two failed earlier progression families and the 42 roots modulo $2^{37}$. All roots induce level $7020$ modulo $32768$ at both new entries. After 16 one low bit of $R$ is fixed to zero, after 17 none is fixed. With just the zero commitment, all seven previously prefix-admissible reference words following 16 survive, and three of the five following 17. The other two need exactly two letters. The conclusion agrees for both generator orders and even requiring uniqueness. For example, on the second 15-letter survivor after 17 beginning in zero, there are 16 winning offsets in published order and 81 in reverse order, with 16 common. The earlier forecast that a second block would require more than two letters failed.

| First block | Next reference | Companion | Low offset | Total length with 24 new blocks |
|---|---|---|---:|---:|
| 16 | 01111111011111 | 00101000111010 | 10918 | 393 |
| 17 | 011101111111011 | 000010101000111 | 290 | 386 |

Both first moves return inside $J$. Thereafter choose an applicable chart and a certified $z$, setting $R$ modulo $2^n$ as above. The next offset can again be assigned freely. In detail the [odd numerator argument](campaign60_movement_collatz.md#why-there-is-no-finite-bound-on-the-number-of-chosen-repetitions) gives terminal congruence $P3^k+M=0\pmod {2^N}$. The first 39 bits are fixed by the retained root and forced digit. At precision $j\ge39$ add either zero or $2^{j-2}$ to the initial exponent to fix the next bit. Subsequent choices leave all used powers through 17 bits unchanged. Backwards division forces every chosen companion digit. The true height at letter $j$ is $(P+M3^{-k})/2^j$, with $0\le M\le3^j-2^j$. Raising the exponent by multiples of $2^{N-2}$ makes the corrections smaller than every strict margin on a finite path. Our charts test every competitor throughout an open neighborhood. Entrance comparisons at the two specific heights also have strict margins. The code replays every earlier and same-date offer with a correction bound and every physical guard. The tests independently recover the two shortcut words from $X$ and $(X+5)3^{K_0}-1$ using their first $N$ low bits.

## What the premature stop reveals

Start at frozen 17 and take one earliest stop with the entire menu. Then reinstate the initial zero and require a unique six. Keep all 22 possible pairs of winning reference and drop, allowing every tied stop. The ten reference words determine the ten corresponding sets of permitted next references across drops. Every set is nonempty. The date alone can fail. The price below is the smallest number of instructions when a sender knows the stop and drop and the receiver already has the date. Either specify a reference alone, leaving each history its own lift, or require the same reference **and** low offset on the histories sharing an instruction.

| Date | References | With offset | With offset, published ties | With offset, reversed ties |
|---|---:|---:|---:|---:|
| 4 | 1 | 2 | 2 | 2 |
| 7 | 3 | 7 | 4 | 5 |
| 8 | 1 | 2 | 2 | 2 |
| 9 | 1 | 2 | 2 | 2 |
| 10 | 1 | 1 | 1 | 1 |
| 11 | 3 | 3 | 2 | 2 |

For each stop recompute the new power and entry and run the competing-word test on every candidate cylinder. Record a bit for each history served by an instruction. Remove contained masks and branch on the first unserved history, trying every covering mask. The minimum follows by induction on the remainder. The published-order two-bit prediction succeeds, then fails on reversing the ties. At date seven the reversal alone forces a third bit. This concerns the next block alone. It does not impose a new burden on the public zero rule when each witness may have its own start.

## Returning the test

At the [paid gates](campaign60_movement_collatz.md#charging-a-gate-and-a-stopping-decision) the original 805 matches give savings 207 and 444.6. Forbid a bit throughout the optimal tree and solve again. Losing the shared first question, bit 7, costs exactly 28 at each capacity. Losing bit 1 costs 43.8 at the smaller and zero at the larger. The best starting question need not be the most expensive one to lose.

On the same 1,053 fee strings, restrict the six-sensor control to two schedules steered by **one** measured reading. Require identity of both purchases through that reading. The steering dates 1, 2, 3 and 5 admit respectively 1, 1, 36 and 1 such pairs. No other date works. At the latest date buy $1,2,3,5$ then $6,7$ after no or $7,8$ after yes. Check all six-subsets of dates 1 through 15 against all 1,754 conflicting pairs after conditioning the histories on the steering reply. Both schedules can be padded to six by filling later gaps only when such space exists. The claim is for exactly six purchases on each branch. The old date-three rule is still among the winners.

Return the same initial-letter intervention to the [two signed radial languages](campaign60_movement_collatz.md#widening-follows-the-pair-of-shifts-at-every-horizon). At length five the 228 pasts yield 120 exact states. Restrict both signed lists to suffixes beginning in a fixed allowed alphabet. One letter yields only 68, 73, 75 or 73 states. Either same-parity pair gives 79. **Every mixed pair restores all 120.** Consequently the wider law is predictable for every later length from those restricted five-letter lists. The legal continuation and physical lift are the original ones. These two radial reports together behave differently from a single public zero in the six-drop problem. There the job was to keep one attainable return. Here the job is to preserve every future distinction.
