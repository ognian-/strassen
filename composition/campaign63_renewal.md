# LXIII · What does one irreversible decision buy?

[Prediction](campaign63_renewal_predictions.md) · [Earlier timed sender](campaign62_renewal_live.md#timing-as-a-second-phase-observation) · [Gain plates](sixtythree/renewal.py) · [Exact prices](../artifacts/campaign63/renewal.json)

## Same pilot, one alphabet, no date stamp

Keep the four physical knots at 13 with columns 4 and 5, and eight links at 17 with the repeated columns $0,5,5,7,11$, both orientations and every hidden origin. Add the named pilot $ag$ at fixed amplitude $a$ with nonzero gain $g$. Observe an anonymous bag after at most one erasure. The sender sees the first live pilot. It can issue one irrevocable symbol now or wait and, on survival, use the surviving named pilot. On absence the delayed sender has no memory. All symbols must fit **one alphabet**. Compare three ways to count.

* On the [earlier tariff](campaign62_renewal_live.md#timing-as-a-second-phase-observation) a visible date gave two separate copies of the alphabet.
* If date and value must fit one alphabet, reserve disjoint subsets for early and late. Optimize their sizes, allowing either to be empty.
* If the recipient gets only the value, the two subsets can overlap. Answer from value and bag, with no free clock signal or enforcement of timing by the recipient.

The last distinction matters even though the same date choice is allowed. At 13 both new prices always equal the better fixed date. At 17 the disjoint price also always equals the better fixed date. **Hiding** the date and sharing symbols strictly improves on both fixed dates exactly at 7, 11 and 12 on that plate.

| Plate and amplitude | Fixed early | Fixed late | Visible date free, per date | Disjoint total | Value only | Value only, sign blind |
|---|---:|---:|---:|---:|---:|---:|
|13, 1|3|4|2|3|3|3|
|13, 5|4|3|2|3|3|3|
|17, 3 or 14|2|3|1|2|2|2|
|17, 7|8|7|4|7|6|8|
|17, 11|6|5|3|5|4|Impossible|
|17, 12|8|7|4|7|6|8|

Here is a test with no time variables at all for the hidden date price. Use the actual directed ratio lists $R$ for a clash between two surviving pilots, $M$ for a clash from surviving to absent. They already include every simultaneous gain rescaling. No two absences clash. Normalize the absence symbol to zero and colour each gain by the symbol $c(g)$ used on survival. Require a proper colouring for $R$. Write $Z=c^{-1}(0)$. Then also require
\[
         c(g)\ne c(gm)\qquad
                  (m\in M,\quad gm\in ZM).
\]
Indeed every gain in $ZM$ must issue early, because a surviving zero could otherwise face a delayed absence with the same symbol. Conversely issue early precisely on $ZM$. For a survivor matched with a deferred absence the survivor cannot have colour zero. These conditions suffice. In particular with $M$ nonempty the hidden cost is either $\chi(R)$ or $\chi(R)+1$, since an extra absence symbol permits deferring throughout. This gives a direct criterion for reusing an existing colour. For sign blindness identify opposite gains in both decisions.

The solver retains independent date variables so the recovered colour and the dates are checked separately. For a live gain $g$ and an absent rival at $gm$, forbid both equal colours with early $gm$ and a zero live colour with deferred $gm$. For the disjoint trial require delayed colours below a proposed split and early colours above or at it. If the split is zero there is no delayed absence. Enumerate widths and splits, reducing only interchangeable colours in first-use order. Replay each winner on every physical bag including the undamaged case. The [tests](../test_composition63_renewal.py) separately enforce the condition on $ZM$. At 17 and amplitude 11 one optimum uses
\[
         c(1),\ldots,c(16)=(1,2,0,2,2,3,3,2,1,2,1,3,3,1,3,0).
\]
Here $M=\{3,5,16\}$ and the shared alphabet needs four names. The ability to reuse a symbol after a different first choice is the additional resource.

## Green calibration reverses the order of the prices

For a continuous test use the [sixteen Green bins](campaign62_renewal_live.md#a-second-range-of-legal-green-attenuations) with loss of one pilot and its name. Write $a=g$, $b=g\rho$ for $1/2\le g\le1$, $1/8\le\rho\le1/3$. Buy $A=a v$, $B=b v$, $C=(a-b)v$, now with **unit** attenuation. The sender's live reading is $A$. Require recovery of the calibration itself and the names of the surviving pilots. Again a delayed sender has only the named $A$ value or its absence. All claims here concern exact values.

**Early alone requires four symbols. Late alone and either adaptive convention require exactly two.** A late sender need only distinguish whether $A$ survived. Without $A$ the larger member is $C$ and the sum gives $A$. With $A$ the smaller-to-larger ratio separates $B$ and $C$. In both cases reconstruct $M=T+(Y-aT)/b$ as before. The replay uses all sixteen physical bins, nine gain and lock combinations and all three omissions, retaining the old $5/9$ tolerance and independent clipping failure.

For necessity compare a surviving $AB$ against a surviving $BC$. The latter ratio is $\rho/(1-\rho)\le1/2$, so it can never match $AC$. It matches an admissible $AB$ precisely on $1/8\le\rho\le1/4$ whenever the two gains fit. The larger gain belongs to $BC$. The graph for an early label in $\log(2g)\in[0,L]$, $L=\log 2$, therefore forbids **every** separation in $[a_0,b_0]=[\log(8/7),\log(4/3)]$. Every such clash has the indicated physical realization. At least two symbols are necessary even with adaptive choice.

Since $2a_0<b_0<3a_0$, colouring successive half-open intervals of length $a_0$ periodically with four colours works. To exclude three choose $u$ strictly between $a_0$ and $\min(b_0/2,(L-a_0)/2)$. For every $x\in[0,L-2u]$ both $x+u,x+2u$ are forbidden neighbours and differ by a forbidden distance. Thus $x$ and all sufficiently nearby points in the interval would be forced to the same third colour, independent of measurability assumptions. This would give a constant colour over an interval longer than $a_0$. Contradiction. With $5/9$ attenuation instead the old inverse needs no additional symbol. Thus a physical change to the menu can replace the timing decision. A common amplitude choice in the knot plate plays the same role, with the mixed-ratio graph giving a test in the other direction.

## Static conflicts, a veto, and renewal

Keep a finite list of constraints, each admitting a nonempty set of actions. A static solution uses one common action. Let $k\ge2$ bound the sizes of inclusion-minimal static failures. A single such failure ceases to obstruct either deletion of one constraint or a change of action at a chosen interior cut. But the new minimal failures have two different **sharp** size bounds.

**One irreversible change of action in a given order.** The whole order is announced. A failure means a first incompatible prefix ending at $j$ and a last incompatible suffix starting at $i$ exist with $j\le i$. Otherwise place the change after $i$, or use a single action if possible. Extract minimal failures from those two segments. In the retained subsequence their orders still obstruct every cut, with at most $2k$ positions. For sharpness use a $k$ by $k$ grid of actions. First prohibit each row in order, then each column in order. Both full lists fail. Delete a row prohibition and one can serve the residual row list and the first column prohibition together, then all remaining column prohibitions. The symmetric cut works after a column deletion. Hence $2k$ positions are needed. The minimal static failures are just the two complete lists.

**One optional deletion.** The static minimal failures form a hypergraph. Feasibility after at most one deletion requires a common vertex of its edges, unless there are no edges. An irredundant family $E_1,\ldots,E_p$ witnessing empty intersection supplies for each $i$ a vertex in all edges except $E_i$. These $p$ vertices are distinct, leaving at most $k-p+1$ others per edge. The union already obstructs every deletion, so the sharp bound is
\[
           \max_{2\le p\le k+1} p(k-p+2)
                    =\left\lfloor(k+2)^2/4\right\rfloor.
\]
Use exactly those $p$ common-except-one vertices and $k-p+1$ private ones per edge. Deleting any one private vertex removes its edge and leaves a common vertex. Deleting a common-except-one vertex leaves just one edge. To realize the family by genuine action sets take actions to be maximal subsets containing none of the edges, and let each constraint admit the actions containing it. In particular for $k=3$ both bounds are six. At $k=5$ deletion already allows twelve while renewal allows ten. These compare minimal obstructions on the **same static model**.

In [the directed path game](campaign63_horizons.md#two-permanently-eligible-answers-suffice) a veto instead removes a branch before the next observation. The prefix is not announced in advance. A hidden binary clash can be repaired by one veto, while two successive compulsory hidden choices defeat it even when the intervening answers are observed. This is precisely where a static conflict bound stops being a decision algorithm. The Green gain interval gives another reverse test. Every finite predecessor can be priced by graph colouring there because all ratios are fixed in advance. A second free reply on the same hidden history would require a new set of conflicts.

## What changes if the old proof transcript is read first?

[Actual installation and typed observations](campaign62_renewal_clients.md) · [Conditional buyer](sixtythree/renewal_clients.py) · [Physical names by received word](../artifacts/campaign63/renewal_clients.json) · [Independent replay](../test_composition63_renewal.py)

Take the earlier S and T proof panels, eight noisy names each, one wrong bit allowed over all old and new **noisy** purchases together. After the old transcript $y$ becomes available choose one fresh reliable membership and a set of further noisy names. The suffix is fixed once $y$ is known. Compare with choosing the reliable membership before $y$ while delaying the suffix in the same way. All purchases on a path must be distinct. Count suffix names separately from the reliable one.

| Panel | Ambiguous old words | No reliable membership | Any single typed check 48, 16 or 32 | Fixed fresh reliable | Fresh after $y$ |
|---|---:|---:|---:|---:|---:|
|S|9|4|4|2|2|
|T|4|1|1|0|0|

For client $i$ with old word $w_i$ the remaining error allowance after seeing $y$ is $r_i=1-d(y,w_i)$. Discard negative allowances. Two remaining clients with equal reliable answers need suffix distance at least $1+r_i+r_j$ by disjointness of the remaining Hamming balls. Conversely meeting these demands suffices simultaneously, since every received word then identifies at most one client. Each submitted mask reduces every separated demand by one. Recurse on any positive edge over fresh names that cross it. Names commute for this fixed-prefix problem. The archive retains the exact reliable name and complete noisy purchases at each ambiguous transcript.

On S the received byte 3, least significant bit first by purchase, retains clients $3,6,7$ with remaining allowances $0,1,1$. This realizes the original triangle of demands $2,2,3$ on a **single transcript**. With no useful reliable bit at least four noisy purchases are compulsory. With any one reliable bit two rivals still coincide and cost at least two. The fixed fresh masks $64,128,170,186,191$ attain two. On T all four ambiguous replies give two clients with both errors already spent. Mask 128 cuts all, but if the choice can wait one can use 64 on bytes 144 and 160 and 34 on bytes 184 and 240. This exhibits new choices with no gain on the worst bill. On S an optimal policy after disclosure uses zero further names on five of nine ambiguous words, one on three and two on the last.

These are actual memberships and occurrence tests on the [frozen eight selections](../artifacts/campaign59_verification/gln/supports.json). The common occurrence at the tpu client has mask 48, the two changed body edges 16 and 32. Membership of the name ending in `step1_reduced` has mask 34, distinct from the typed 32. No new export, check or verdict is inferred, including for qbalt. The [earlier checker boundary](campaign62_renewal_clients.md#proof-status) stays in force. In reverse, the retained triangle explains why the gain-plate savings cannot be predicted simply by counting available dates. The obstruction must be tested **after** the actual first response and with its remaining errors. On the gain plate the mixed rivals can be routed to different symbols. On the S proof plate every attempted routing still encounters one common high-demand transcript.
