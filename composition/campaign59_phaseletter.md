# LIX · Opposite phases on one chart, adjacent phases on the other

[Forecast](fiftynine/phaseletter.md) · [LVIII physical endpoints](campaign58_preview.md#a-paid-restart-an-integer-budget-and-the-two-delayed-endings) · [Verifier](fiftynine/phaseletter.py) · [Receipts](../artifacts/campaign59/phaseletter.json)

Suppose a directory has to describe an incoming bit phase $r=0,\ldots,7$ before hearing the client's specification. A client will declare the strip length, fees, budget and ending family. It must choose the entire public prefix including its predictor flag. At the last useful instant for a pending correction, can we do better by showing the phase then?

Count **names**, with fixed-width binary cost the ceiling of their base-two logarithm. All fees are nonnegative half-bit multiples. Regret is measured against the optimum knowing the actual phase, uniformly over all specifications. Under early authorization the client must also decide whether to authorize the edit if the wrong ending occurs. Authorization has to be legal for every phase sharing the name. Under late authorization the actual phase becomes visible before making that last decision. Only the edit can still change. Both cover the same adversarial endings with the same paid tokens.

| Client | Exact, early or late | Half a bit, early | Half a bit, late |
|---|---:|---:|---:|
| Line single | 3 | 3 | 2 |
| Square single or the pilot | 4 | 4 | 2 |
| Line mixed | 8 | 8 | 4 |
| Square mixed | 8 | 8 | 4 |
| Either mixed client, common directory | 8 | 8 | 8 |

At one bit of permitted regret a single name suffices throughout, by optimizing without an edit. Thus the table also gives every intervening regret threshold for these fees. The prediction of a saving from late authorization at **zero** regret failed in all five trials. At half a bit the two mixed directories have the same size, yet the saving disappears when we require one directory in advance of the choice of chart.

## What a crossing can buy

Use the [five previous streams](campaign58_preview.md#a-paid-restart-an-integer-budget-and-the-two-delayed-endings) with the public flag retaining its one-bit charge, the same delayed endings and the terminal predictor restart, no padding. Up to the restart allow singletons in the single game and one-byte preview with singles and pairs in the mixed game. The prefix bytes through the strip are public. The two sides of the flag have at most three bytes each. A fourth byte after one side in a control below stays under the explicit width cap. After the restart use the full old game. The incoming phase counts earlier locked data, whose length is excluded from the price. It adds $r$ to the physical phase throughout.

Let $z=0,1$ select retention or predictor reset at the flag. The shortest bodies through the low prefix have lengths $L_z$, with the flag included. A token each is spent for a reset, for each pair touching the strip of $n$ copies of 255 and for using the edit. The single games have no strip. On the mixed charts compute the lengths again after dropping the last low byte.

| Chart | $L_0,L_1$ | Shortened prefix | Last byte |
|---|---|---|---|
| Line | 28, 22 | 21, 18 | 5 |
| Square | 32, 26 | 25, 22 | 2 |

A pair of that last byte with 255 costs at least 19 and the literal attains it from every state. Separating it costs at most $7+10$ additional bits on the shortest shortened prefix. Even with the best phase change, the last edit can recover at most one bit. Thus **opening this cut never helps**, including at odd lengths and positive pair fees. The replacement spends one fewer token and leaves the rest of the strip payable literally. The flag and terminal cut remain locked.

Now append a single extra 255 to the low prefix, keeping $n$ bytes on the charged side. The two shortest lengths both increase by ten, by the same calculation. Opening this cut lets us pair across the last 255 of the prefix. For $j$ charged pairs the body price is
\[
  T=L_z+10(n+1)-j,\qquad
  0\le j\le \lfloor(n+1)/2\rfloor .
\]
The closed cut limits $j$ to $\lfloor n/2\rfloor$. Opening never helps at even $n$. At $n=1$, three tokens and zero fees, it lowers the line price at incoming phase seven from 43 to 41 bits. One bit is the extra pair and the other is the **newly legal edit**. At phase one there is no gain. The square at phase four saves two as well. This isolates an effect that cannot be inferred just from the number of newly allowed pairs.

## Pricing the last decision

With no appended byte put $T=L_z+10n-j$, $j\le\lfloor n/2\rfloor$. Include $z+j\le B$ in each case. With fees $u,c,p$ for reset, pairs and edit write $A=T+uz+cj$. Before or after the last useful date the optimum is independent of phase, respectively $\min A+1$ and $\min A$. At the date itself a row has price
\[
 A+1-(1-p)_+\,[z+j<B]\,[r+T\bmod8\in G].
\]
Here $G$ is the [set of favorable phases proved from the two actual headers](campaign57_pending.md#4-the-last-useful-date-on-both-liv-endings). Use $G=\{0,3,4,5,6,7\}$ on the mixed line and $\{0,1,6,7\}$ on the mixed square. Single controls retain their old phases and lengths. It suffices to keep shortest bodies at fixed $z,j$. A longer body costs at least a full extra bit and can be replaced simultaneously for all phases by a shortest one with the edit disabled.

To check the lower bounds, assign one mask to each row, containing those phases where the row achieves the stated regret. Early authorization splits the row into two actions, with illegal phases excluded from the edit action. Starting with the full set, intersect the current sets with the masks of each new contract, dropping contained sets. By induction the result lists exactly the maximal sets sharing decisions on all contracts seen. The [receipt](../artifacts/campaign59/phaseletter.json) contains the small witness families. Its contract tuples are $n,B,2u,2c$ with free edit. Masks have phase zero at the low bit. Under exact late choice each mixed phase can even be isolated with $u=0,c=1/2,B=\lfloor n/2\rfloor+2$ at some $2\le n\le12$. In each such trial a phase has a uniquely optimal prefix decision which is suboptimal at all seven other phases.

## Why a finite test suffices at every strip length

For single mode the exact classes of phases of the line are $0123,45,67$, writing the digits of each block together. On the square and pilot they are $01,23,45,67$. These are just the pairs of edit eligibility bits at the two possible prefix lengths. The same classes are forced by early half-bit contracts. Late and at half a bit, the maximal sets are masks $63,207$ on the line and $207,252$ on the other two. Checking budgets 0 to 2 and $2u=0,\ldots,15$ suffices. Any higher fee leaves retention ahead by more than one bit, any higher budget already permits everything. A positive edit fee of at least half a bit lets us use any cheapest unedited row at this tolerance. Exact upper bounds use the two eligibility bits and so also cover arbitrary fees.

For mixed mode the finite tests force singletons at exact price and for early half-bit authorization. With late half-bit authorization they leave **only** the following pairs and their subsets.
* Line masks $17,34,68,136$, the pairs $r,r+4$.
* Square masks $3,12,48,192$, the pairs $2k,2k+1$.

Here is an upper proof for every length and budget, including the two extra cut controls. Assume free edit as above. Write $D=\min A$. Only phases which can edit on a row with $A=D$ require attention. If neither phase can, pick any cheapest row. If just one can, choose that row. The second phase loses at most half a bit since its edited optimum is at least $D+1/2$. Suppose both can. Collect the unreduced lengths $T$ of cheapest rows with a spare token. It suffices to find one length working for both.

For $c\ne1$, the cheapest rows for each reset use the left or right endpoint in pair count. When pairs save money, any row restricted by the token limit has no spare. Thus all eligible cheapest rows use the same $j$, and their lengths are identical or differ by six. In residues they form a single point or two points at distance two. For $c=1$ the eligible rows for each minimizing reset give consecutive lengths beginning at $j=0$ and going down. Their starting residues are even and differ by two when both are present. The union is connected by steps of size at most two on the circle.

On the line the two bad arcs for the opposite phases each contain two adjacent points, with minimum mutual distance three. If there were no common good length the connected set would have to stay in one arc. One phase would have no working row. On the square translate by the even first phase. The two good sets are $6,7,0,1$ and $5,6,7,0$. Without a common length one must hit both 1 and 5 while avoiding $6,7,0$. A single point or two at distance two cannot do so. For $c=1$ no descending interval can reach 5, since its start is even and the preceding point 6 is forbidden. This proves the matching upper bounds.

The two families of pairs intersect only in singletons. A common directory must therefore recover the whole phase even at this tolerance. In the reverse direction, merging two opposite phases preserves all line decisions to half a bit but guarantees a square contract with a full bit of regret. This gives a physical case where equal sizes and equal prices do not predict which observations transfer.
