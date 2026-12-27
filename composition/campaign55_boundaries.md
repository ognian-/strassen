# LV · Two boundary cases for schedules and directories

[Panel](fiftyfive/boundaries.py) · [Witnesses and byte tails](../artifacts/campaign55/boundaries.json) · [Independent checks](../test_composition55_boundaries.py)

## Four lists

The [seven-move minimum with forbidden occupancies](campaign55_squares.md#smallest-failure-for-three-lists) depends on having three lists. With four lists **six moves suffice**.

Take lists of lengths $2,2,1,1$. A schedule is a permutation of AABBCD, with each letter advancing its list by one. Write each occupancy as its sorted prefix. Forbid A, BC, AABC and ABBCD. Allow every adjacent exchange of distinct letters that leaves the schedule legal.

Both CABBAD and CABDAB are legal. The four possible exchanges from CABBAD encounter exactly the four forbidden occupancies in order. Of 180 words, 52 survive. The 51 survivors besides CABBAD form one component. Replace the common prefix CAB by BAC, reaching the same occupancy. Now nine legal exchanges suffice.

~~~text
BACBAD BABCAD BABACD BAABCD BAABDC BAADBC BADABC BADACB BADCAB BACDAB
~~~

Give each directed step a value in any group, with equal products around the two forward sides of every legal exchange square. The path gives equal products. Cancel BAC on the left, then prepend CAB to recover equality for the original disconnected pair. The panel also sums the nine oriented square boundaries and checks equality with the original path difference in integral arc coordinates.

For minimality, suppose the schedule length is at most five. Assign distinct integers $F$ to the exchange components. At each occupancy $x$ on a legal schedule fix a legal prefix $P_x$ and suffix $S_x$. Give step $e:x\to y$ the charge
\[
 F(P_x e S_y)-F(P_x S_x).
\]
Replacing $P_x$ by the actual prefix preserves this charge. Through rank two any two legal prefixes ending there connect by at most one swap. At larger ranks any two legal suffixes connect instead, so the charge is zero. Summing along a schedule $w$ telescopes to $F(w)-F(S_{\varnothing})$. Every legal swap preserves this sum and hence its two local sides have equal charges. Thus even integer addition separates every pair of components through five moves.

## Rounding the initial directory

The [two-append byte guarantee](campaign55_doublebook.md#contract-and-counts) covers every originally **bit-optimal** directory. A directory tying only after rounding can lose on the second append.

Use the [LIV contract](campaign54_bookupdate.md#contract) on the ordered census $0,\ldots,65535$. For its [3,405 active entries](liv_pilot/bytebook.py) $A$, choose $T\subseteq A$ with 12-bit addresses. Put $J=T+\{-1,0,1\}$ and give $L=A\setminus J$ 13-bit addresses. Fix $S=4|T|+2|L|=12,418$. A tagged literal costs 17 bits. An address costs one tag bit plus its length plus a correction of one bit at zero, three at distance one and at least five farther away. Hence the savings are 3 on $T$, 2 on $L$, 1 on $J\setminus T$ and 0 elsewhere.

For total saving $G$, maximize $6G-5S$ by choosing membership bits of $T$ in order, forcing zeros off $A$. Each triple of bits determines the middle site's saving and load contribution. With zero boundaries, retaining the best score per last two bits is exact because every future contribution depends on the past only through those bits. The full sweep gives 29,512 attained at load 12,418, agreeing with the panel's separate sweeps across gaps of at least three. Thus the fixed-load maximum saving is 15,267 and the minimum length is 1,098,845 bits.

Append records cost 14 to 17 bits. At one and two appends both extremes added to this minimum round up to the same respective byte prices of 137,358 and 137,360. Even a complete rewrite needs at least the lower extremes. Keep the directory and all emitted bits, reopening only terminal padding.

Now take the [LIV substitutions](../artifacts/campaign54/bookupdate.json) for requests 3 and 83 together. They act in disjoint groups. The [witness](../artifacts/campaign55/boundaries.json) lists both old and new short sets. Direct counts give the following local values.

| Group span | $(\lvert T\rvert,\lvert J\rvert,\lvert L\rvert)$ before | After | Load | Saving |
|---|---|---|---:|---:|
| 2–79 | $(24,72,8)$ | $(25,73,6)$ | 112 | 136 → 135 |
| 82–134 | $(16,48,7)$ | $(17,49,5)$ | 78 | 94 → 93 |

Append zero twice. Since $\min A=2$, each costs 17 bits under every directory. The panel emits and decodes all six files.

| Appends | Original bits | Bytes | Revised bits | Bytes |
|---:|---:|---:|---:|---:|
| 0 | 1,098,845 | 137,356 | 1,098,847 | 137,356 |
| 1 | 1,098,862 | 137,358 | 1,098,864 | 137,358 |
| 2 | 1,098,879 | 137,360 | 1,098,881 | 137,361 |

These two checks refine the scope of the cited studies. No priority claim is made.
