# LX · Buying a generator before an erasure or an origin disclosure

[Forecast](sixty/instruments.md) · [Enumeration and integer verifier](sixty/instruments_lifts.py) · [Proof trees](../artifacts/campaign60/instruments_lifts.json) · [Physical ledgers](sixty/instruments_sites.py) · [Starts, cuts and detector terms](../artifacts/campaign60/instruments_sites.json)

**After one lost physical start the minimum is 759 records per reflection side, even if the representative of the order-21 generator may be chosen after the loss.** Four lost starts and a fixed labelled request give a different date problem. The first of the new bands accepts 665 before 680, while the other accepts both before the old 1,029. A shared physical inventory depends on whether it is addressed by the local chart or by the integer itself.

## An adaptive choice cannot save the 759th record

Keep the [14-site observation](campaign57_supply.md). Let $A$ be the 113 rows of the reflection-paired integral population matrix on the 22 coordinates and $v$ the recorded generator of the dual congruence kernel of the 15-bit lag pair 2,8. Up to negation use the six classes $u\equiv kv\bmod21$, $k=1,2,4,5,8,10$. A lift with $y=Au$ requires $|y_i|$ distinct records on **each** of the two opposite necklaces in pair $i$. Extra cancellations cannot lower this. A record supplies its whole set of cyclic starts. Use the same signed integer law as before.

Write $P_i$ for the smaller of the installed capacities on the two necklaces. For any erasure obligation it suffices to study $P$. A loss from a smaller stock causes the greatest damage to this pair, independently of the other capacities. It is harmless for the worst case to equalize the larger stock downwards. Set
\[
             r_i(k)=\big|((Akv)_i+10\bmod21)-10\big|,
\]
where the residue is taken after adding ten. The nearest absolute residue is the distance to zero in the cyclic metric. For any two lifts $y,z$ in classes $k,l$, the 21-periodic distance to zero as a function of $|y_i|$ is 1-Lipschitz. Thus
\[
 \sum P_i\ge\sum_i\max(|y_i|,|z_i|)
 \ge\frac{\|y\|_1+\|z\|_1+\|r(k)-r(l)\|_1}{2}.
\]
The six classes have minimum pairwise folded distance 284. The earlier unconditional 665 floor now forces at least **807** if two distinct classes are usable, even before a loss.

Suppose the bill is at most 758. Only one class can be available. Losing one record anywhere with positive $r_i$ must still permit some lift in this class. Hence every initially usable $y$ satisfies
\[
 \sum_i\max\{|y_i|,\ r_i+[r_i>0]\}\le758 .
\]
This test still permits one lift to cover a loss that disables another. The exact enumeration leaves the following complete list.

| $k$ | Tree nodes | Candidate costs before insurance | Cost with one loss if forced |
|---:|---:|---:|---:|
|1|93|665|759|
|2|9|none||
|4|3|none||
|5|121|680|773|
|8|15|none||
|10|3|none||

Each nonempty class has only one candidate up to sign. It needs one spare at **every** nonzero coordinate, including multiples of 21. This contradicts the budget. The lift of cost 665 has support 94. Buying those spares attains 759, or 1,518 total. This is a price in the unlimited inventory model. A specific date still has to supply it.

### Integral exclusion and replay

Use the unimodular pivot submatrix and integer annihilator $C$ of [LVII](campaign57_supply.md#proof-of-the-minimum). The equations $Cy=0$ and the specified residues are necessary and sufficient. Trim $[-758,758]$ to each residue, splitting intervals between adjacent grid values. An exclusion leaf stores integer multipliers $w$ with
\[
 \sum_i\min_{y_i\text{ in its interval}}
 \left(2^{23}\max\{|y_i|,r_i+[r_i>0]\}+(wC)_i y_i\right)>758\cdot 2^{23}.
\]
The linear addition vanishes on the simultaneous equations. For the minimum it suffices to check both endpoints and the nearest signed representative and its two neighbours clipped into the interval. The discovery solver adds both segment lines incident at the nearest grid value to the earlier absolute-value relaxation. The verifier uses just integral arithmetic, reconstructs the forced pivots at every accepted leaf and checks the full intervals and residue. The multiplier strings follow the earlier split convention. The catalogue used to choose the two competing diagrams and the new proof of exhaustiveness under the floor test are separate.

## A charged simultaneous request

Use each radius divisible by seven in the 256-ring bands starting at 11,776 and 12,800. For $h=4r/7$, $q=v_2(h)$ the seed at local position $t=1,\ldots,h$ and chart $c=1,2$ has integer addresses
\[
       (2r-1)^2+c+t-1+ih,\qquad 0\le i<14.
\]
Use the parities after $q+s$ ordinary shortcuts. Accumulate starts over all rings **before** comparing the two signs. At $s=0,\ldots,6$ the [earlier universal missing pair](campaign57_supply.md#motion-and-true-observation-dates) 191,253 has value 14 modulo 21 on the generator. Hence every admissible order-21 unit fails there.

For a fixed request use $m_i+4[m_i>0]$ on each necklace, concentrating four losses for necessity and picking the remaining records after disclosure for sufficiency. Alternatives take a maximum first, simultaneous independent obligations a sum first, as in [LIX](campaign59_spiralfield.md#a-late-unit-and-two-actual-integer-diagrams). The following margins take the smaller over both charts. The first two columns are per-side prices and the other four are limiting surpluses in **starts**.

| Demand | Clean | Four losses | 11,776 at 7 | At 8 | 12,800 at 7 | At 8 |
|---|---:|---:|---:|---:|---:|---:|
|Last axis|9|45|21|69|22|93|
|665|665|1,041|16|64|14|86|
|680|680|1,052|−9|49|10|74|
|Old lift|1,029|1,417|11|41|−25|76|
|Last or either of the first two|985|1,361|−9|49|10|74|
|Last and both|1,354|1,730|−10|48|8|71|
|Any axis or either|1,012|1,460|−9|49|10|74|
|All 22 axes and both|2,612|3,060|−16|39|−21|61|

The positive forecast for 680 is met on the second band. The simultaneous three-request deadline is exactly eight on the first and seven on the second. Even the more expensive old representative fits at seven in the first, where 680 has a deficit at pair 22 before insurance. The two bands reverse this ordering. The last-axis column alone makes no claim of an earliest date before seven. The tests preserve the [LIX counterexample](campaign59_spiralfield.md) and ask a separate four-loss question.

### Chart indices or actual integers

Buy positions before hearing $c$. One of the two charts is activated, then up to four positions are lost and the authorized demand arrives. If a stored position is **a literal starting integer** with its radius, the next chart shifts its local number down by one. Except for the first and last positions, the records, signs and orbit labels coincide. Count the interior starts in each necklace and share as many as possible. On every feasible row of this panel all the insured starts can be taken from this intersection.

If instead a stored position is **$(r,t)$**, its two possible parity words can be different. Make a bipartite graph with one vertex per signed necklace on each chart and a distinct edge per position connecting its two possible records. Nonparticipating records are allowed for one-sided purchases. Set vertex capacities to the insured demand $d$ and parallel-edge capacities to their actual counts. Let $M$ be the maximum integral flow between these two lists. The minimum installed count is
\[
                         2\sum_i d_i-M ,
\]
where $d$ now includes both signs. Indeed the positions chosen for both charts by any feasible plan form such a flow after selecting exactly the required numbers in each chart. Conversely, use a maximum flow and fill every remaining slot separately. Any extra simultaneous use of an edge would augment the flow. Each individual chart has enough stock whenever its margin is nonnegative.

| Band and request | Same integers | Same local chart slots at 7 | Same local chart slots at 8 |
|---|---:|---:|---:|
|11,776, 665|2,082|2,210|2,120|
|11,776, old lift|2,834|3,234|3,077|
|12,800, 680|2,104|2,185|2,105|
|12,800, last and both|3,460|3,739|3,534|
|12,800, all axes and both|6,120|infeasible|6,595|

The price can be just **one** additional chart slot. Every reported flow is checked against an equal capacity cut. The archive gives full chart assignments for the largest feasible tested demand at each date, with records $(r,t,w_1,w_2,b)$ where $b$ is a two-bit use mask. The replay iterates the original integer shortcut independently, checks rotations, distinct physical positions and all 226 concentrated losses. The remaining rows use physical counts, cut values and the same monotone loss criterion.

## Which slopes must actually be read?

Retain the [29 installed annuli](campaign58_horizons.md#two-deaths-in-one-annular-installation). They generate the integral observations after any two withdrawals by the preceding full-coordinate result. A cheaper task is to detect a single declared axis by a unit response, or to obtain one reading giving both a unit on the last axis and an order-21 unit on the two generators. Each narrow annulus charges its two endpoints.

Only slopes 69, 79, 109 of the 75 nonzero slopes meet the common test directly, and only 109 is installed. Adding 69 and 79 is necessary and sufficient to retain a **direct** witness after two withdrawals. By contrast, even all 75 give just one direct integer unit on zero-based axis 19, namely slope 69. The 29 give none there.

For each of the 406 withdrawals of two from the 29, try each surviving slope and then each sum and difference of distinct surviving slopes. A signed combination of **at most two** always suffices for every declared single-axis test and for the common last-axis and generator test. For axis 19 two are always necessary. For the common test two are necessary in exactly the 28 pairs withdrawing 109. The certificate stores a short covering list of the actual slope terms, including signs. This applies to one requested detector at a time. It does not compress an unknown 22-component vector to two numbers.

## Return to information retention

The [overlapping windows](campaign60_instruments_windows.md) force different locations to share a name by exhausting a common palette. Here a cut prices the reverse permission to reuse one installed location for two different future chart meanings. Next disclose the origin on a bounded number of radii before the losses and price that communication against the cut. In the adaptive problem move from one loss to two, retaining the mixed-class distance test separately from the local floors. The one-loss theorem alone gives no optimum in that larger experiment.
