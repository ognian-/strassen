# The fifth change and the last paid pilot

[Movement](campaign62_movement.md) · [Prediction log](campaign62_movement_predictions.md) · [Tests](../test_composition62_movement.py)

## One bit at the fourteenth reply

[Separate ledgers](sixtytwo/movement_fifth.py) · [Results and controls](../artifacts/campaign62/movement_fifth.json) · [Four-change result](campaign61_movement_nineteen.md)

Retain the four marked 202-crossing knots, the fourteen directions and their nonzero exponents modulo 13. Each rival can make five concealed changes of unit gain and give four false answers. We ask about approaching depth 21, the lower bound obtained by adding ten changes to the earlier ten-query obstruction. All twenty-two fixed probes of the [upper construction](campaign60_movement_clashes.md) remain available.

At a prefix a pair of rivals has **reserve** equal to its combined remaining changes and lies on one pair of explanations of the reported data. A reserve at least the number of questions left defeats *every* continuation. At each step spend either a lie or a change to agree with the other rival.

After the fourteen fixed directions
$$
 W=(0,1,4,2,11,7,13,6,9,3,8,0,1,4)
$$
**exactly one bit is necessary and sufficient to choose a block of two probes ruling out the automatic reserve obstruction through 21**. The second probe is always 11. Use 2 first except on precisely **25,488** normalized prefixes permitting that obstruction with this choice. There use 10 first. This reverses an earlier test. On all 36 old hard histories 2,11 succeeds at this task while 10,11 fails.

Replace zero responses by one and normalize all responses by the first, as in LXI. For directions $p$ and a pair $a,b$ write $C(p)=Q_a(p)/Q_b(p)$. A joint truth forces $C(p)=h/g$, the two gains in reverse order. In $N$ readings with $l$ single lies, $m$ double lies and $s$ total changes, at least $N-l-m-1-s$ successive intervals between joint truths have equal endpoint ratios and no changes. Their disjoint interiors cost at most $l+m≤8$. In $W$ no two ordered equal-endpoint intervals (endpoints may touch) have that total cost. Thus every pair has paid at least twelve by fourteen.

To have reserve five after 2,11 requires total expenditure $s+l+2m≤13$ by sixteen. The two new ratios differ on every pair. At least one unit must be spent on them. Therefore expenditure is exactly twelve after $W$, one more across the block. The test on the sixteen positions needs at least $2+m$ stationary intervals. All affordable ordered interval pairs coincide with those on $W,2$ and end at position fifteen, costing seven or eight interior sites. Thus $m=0$ and exactly two such intervals occur. There are exactly six possible interval pairs across the six rival pairs, all on two of them. The last reading at sixteen is either a lie or requires a change, so the first fifteen have spent exactly twelve. Equivalently a reserve of six after 2 is already fatal.

The program enumerates the two forced gaps on those fifteen readings. Allow seven or eight lies, including all interior dates. Every transition between successive joint truths of different ratio consumes one change. The two equal ratios account for all saved changes. Enumerate the changing side and date on each other transition and assign the lies, at most four per side. Normalization removes the common initial scale. This gives 43,680 assignments before merging duplicate prefixes. No side can spend more than five changes in this enumeration. The second test keeps bitmaps of feasible histories by **individual** gain, change count and lie count. It reconstructs the ambiguity on every generated prefix.

At cost twelve a final ratio $v$ spoils a proposed two-probe block with distinct ratios $x,y$ exactly if $v=x$ or if $v=y$ and a lie remains. In the first case match the first and absorb the second, in the second pay a lie on the first. Otherwise both require payment. Testing all pairs and feasible balances gives zero residuals with the replacement.

Conversely every fixed fifteen-prefix already has two affordable intervals by the [complete earlier test](campaign60_movement_clashes.md). Delete eight dates leaving the two adjacencies, realize the remaining at most four changes of ratio with at most two per side, and split the lies four each. Six units remain. Thus **any** default first direction requires some feedback history to change it. With an unknown nonnegative fee for substituting a direction before issuing the block and the reserve target mandatory, worst cost is exactly one substitution. The test also retains both 803-state failed initial orders and all eight admissible fourteen-openings. The [five-of-seven obstruction](campaign61_movement_nineteen.md#why-no-two-blocks-suffice) still excludes committing three probes on every branch. The two extra changes increase the reserve there by two, exactly the increase in remaining length.

This result concerns the first two adaptive settings. Four units of remaining reserve can still be enough if some future ratio matches for free. We have no full depth-21 uncalibrated policy from this argument.

## A paid physical reference at 13

[Schedule checker](sixtytwo/movement_supply.py) · [Prices](../artifacts/campaign62/movement_supply.json)

Now permit a different instrument. A paid reference corrects the true unit gain of that exposure. A lie can still corrupt the resulting answer. Reference readings do not reset the hidden gain. The model supplies **only the corrected exponent**, with no extra raw gain report for later readings. Interleaving calibrated dates consumes no compulsory changes. All settings are fixed except for choices based on a tariff notice. Use direction 4 for calibrated exposures, with actual exponents $(3,5,11,8)$, four distinct residues.

| Exact calibrated count $q$ | 0 | 1–4 | 5–8 | 9 |
|---|---:|---:|---:|---:|
| Minimum total exposures | 22 | 21 | 20 | 9 |

The zero column is the earlier fixed result. For $1≤q≤8$ a collision on the proposed calibrated direction costs at least $q$ of the eight combined lies. On ordinary dates repeat the complete block $(0,1,2,4,11)$, whose ratios are distinct on every pair. Each equal adjacency between surviving truths requires deleting at least four intervening dates. At total length 21 there are at least 13 ordinary truths, with at most one equal adjacency when $q≥1$. More than ten changes would be needed. At length 20 and $q≥5$ there are at least twelve ordinary truths, with no equal adjacency affordable. Nine calibrated answers alone suffice by majority.

The converse allows arbitrary interleaving and arbitrary calibrated directions. Spend up to one lie on each calibrated date, then delete $8-q$ ordinary dates. At total 19 this leaves eleven ordinary truths, covered by ten changes of ratio. For $1≤q≤4$ at total 20 it leaves twelve, but the first six ordinary probes have a repeated ratio for some pair by the [complete-set exclusion](campaign60_movement_clashes.md). Delete its at most four interior positions first, preserving both endpoints. Again ten changes suffice. Assign the changes to the two rivals, five each at most, and distribute the at most eight lies, four per side, independently. Calibrated errors need no additional change. A shorter script can be padded to the failed length. Any eight readings can be tied just by splitting the errors.

Charge $1+τ$ per calibrated exposure and one per ordinary exposure. With just one available replacement the exact bill is $21+\min(τ,1)$. Both schedules can wait through twenty common ordinary probes before deciding whether to pay. With unrestricted purchases the price instead becomes
$$
 \min(22,9+9τ).
$$
The intermediate options never beat that envelope. If $τ\in[0,L]$ is disclosed **after the first purchase**, the exact worst additive regret is
$$
 \min(1,\max(0,\min(9L-13,L-1))).
$$
Starting ordinary loses at least one at zero tariff, attained by retaining that probe and buying nine if needed. Starting calibrated leaves the three choices of one, five or nine calibrated readings at their displayed lengths, all achievable with a common first calibrated direction. The excess is largest at $L$ when the separate optimum is 22, and the five-calibration choice cannot improve it. In contrast with the [conditional cohort tariff](campaign62_movement.md), unknown price here may require disclosure before even the first reading. This conclusion uses the fixed list contract.

## A terminal reference at 17

[Physical readings and token check](sixtytwo/movement_pilot.py) · [All offsets](../artifacts/campaign62/movement_pilot.json) · [Earlier locator](campaign61_movement_keep.md#at-17-the-first-input-must-sometimes-come-first)

Retain the 32 actual histories, both travel senses and arbitrary rescaling per ordinary reading. On $A$ the zero is at $j$, on $B$ absent for a forward history and at $j±1$ for reverse. This time require **all** of location, label and sense. Permit ordinary binary readings until the location is forced, then charge $1+τ$ per calibrated answer. The lower bounds still hold if ordinary readings are allowed after location. The same $e$ wrong answers are shared throughout and $r$ flagged erasures may strike the paid pilot itself. Exact worst price is
$$
 r(1+τ)+\max\{8e+8+τ,\ e+7+(2e+1)(1+τ)\}.
$$
At every $j$ the true $A_{j+1}$ responses across the four alternatives are $6,7,8,10$ in some order. A calibrated answer at that location distinguishes all four.

For an upper bound repeat flagged questions. Use the [greatest-token locator](campaign61_movement_keep.md#balancing-the-location-credits) on $A$, starting each of eight positions with $e+1$ tokens. Delete one token on each contradiction. When $x$ tokens remain on the sole survivor buy $2x-1$ references at $A_{j+1}$. Each positive answer while all eight positions remain saves six units above a single debit. At least $x-1$ such positives occurred. Indeed a negative answer at a greatest count never increases the spread above the larger of one and its old value. A positive increases it by at most one. At the first deletion compare with the new zero. This bounds the eventual survivor by one plus the number of positives through that deletion. Thus the bill before erasures is at most
$$
 8(e+1)-x-6(x-1)+(2x-1)(1+τ).
$$
The endpoints $x=1,e+1$ give the claimed maximum.

For necessity use the forward family. The old negative-answer adversary forces $8e+7$ ordinary readings and leaves the two forward senses identical. A paid answer is compulsory. Alternatively answer negatively seven times, then use an unasked forward location truthfully. Another location has received at most one negative on its own $A$ site. It can still agree through $e-1$ further replies when $e≥1$. The location cannot be declared before $e+7$, and the selected forward location has spent **no** lies. Its two senses need $2e+1$ paid readings in the worst case by splitting all disagreements. A $B$ reading can always be given the same forward response for free in these lower tests. Erase the first $r$ paid readings in either case. The adverse history changes at $τ=5/2$ for positive $e$. The old prices with no sense requested and the order reversed remain separate controls.

## A third loop with orientation

Return the two [actual loop matrices](campaign61_collapse_cycles.md#returning-the-marked-measurement-to-a-braid) $X,Y$ to the marked pure receiver. Use the conjugate $Z_q=X^qYX^{-q}$. It has entries $(1-4q,8q^2,-2,1+4q)$ in row order. For the histories $XY,YX$, respectively, the absolute determinants of $I-MZ_q$ are
$$
 8(2q^2-2q+1),\qquad 8(2q^2+2q+1).
$$
Thus the second minus the first is $32q$. Every nonzero winding distinguishes the order. Reversing the winding exchanges the two responses. Modulo 32 the distinction vanishes. The common support of the two loop actions makes this an actual calculation on the rank-two sublattice, without a saturation claim.

In reverse on the braids append the additional two crossings $ba$ to force genuine knot closures. Their determinants at $q=-1,0,1$ are $(3,7),(15,3),(21,15)$. Even the equality at zero disappears. The code checks all fifteen windings from $-7$ to seven directly on braid words. This final operation is an additional receiver on the knot side. No realization of $ba$ on the geometric family or identification of its two loops with unsquared generators is assumed.

## Eight letters at both ends of a 572-site placement

[Starts and complete runs](sixtytwo/movement_eight.py) · [Results and controls](../artifacts/campaign62/movement_eight.json) · [Earlier four-letter test](campaign61_movement_fours.md) · [Original unfinished populations](campaign60_movement_forest.md#completing-the-distance-search)

Use the same marked measurement on all pairs of sites, saving 33, with eleven paths of which three have gap lengths 4,4,17. On palettes 6 and 7 take the **next 256** short path pairs from each of the earlier traversals, one-based indices 2,251–2,506 and 1,792–2,047. The complete lists have 24,767 and 18,099 entries respectively. Retain the canonical orientation of the small paths and their ordered gap trials.

An eight-letter start at each end of the long path leaves one unassigned gap. Interleave the two extensions. Never repeat a gap or an adjacent payment. Reserve the entire palette for these payments. On adding a gap, every new longer sum on that side must be fresh against the two short paths, both starts and the reserved sums. The first test stops at that point. The second additionally requires the last two payments to be realized by inserting the forced gap in the middle. Neither local test compares the longer distances through the middle. They are necessary conditions. Each test has a separate allowance of 20,000 calls per root.

| First test, second test | Palette 6 | Palette 7 |
|---|---:|---:|
| Both reject | 83 | 73 |
| First passes, second rejects | 3 | 4 |
| Both pass | 3 | 1 |
| First passes, second reaches cap | 16 | 17 |
| Both reach cap | 151 | 161 |

The new starts alone therefore reject at least **156** roots, and requiring both remaining adjacent payments excludes another seven known to pass the first test. The 345 capped second tests remain undecided **as local tests**. Four positive examples still fail the complete test. An eight-letter exposure is a useful necessary condition here, though its direct enumeration is costly.

Separately from both capped tests, run the [complete forest recursion](sixtyone/movement_fours.cpp) on these roots. It checks every newly formed distance across the joining edge, including those longer than the local words. It uses 195,924 and 195,232 calls with no interruption, rejecting **all 512**. Compare this total with over nine million calls for the first local experiment alone. Of the 199,825 unrejected two-four roots from LX, **199,313** remain open. No new core reaches the common placement check. The replay retains the earlier 285 end and 286 antipode tests and the literal positive placements, where each of the 163,306 pairs at 572 must use the same physical layout.

This suggests a reverse test for [gain ledgers](#one-bit-at-the-fourteenth-reply). Two nearby stationary intervals tell us when to try the replacement block. Simultaneous realizability on a single gain history must still be checked. On the distance side, test grouping two short starts by the unpaid gaps and distances, then retaining the outer endpoints too. Whenever that grouping loses the price of an extension, record the shortest continuation separating its members.
