# Can the signal wait until the exposure?

[Movement](campaign63_movement.md) · [Plan](campaign63_plan.md) · [Forecast](campaign63_movement_predictions.md) · [Checks](../test_composition63_movement.py)

## Making the knot decision with actual replies

[Gain and lie test](sixtythree/movement_twentyone.py) · [Branch counts](../artifacts/campaign63/movement_twentyone.json) · [Delayed exposure](sixtythree/movement_late.py) · [Answer sets](../artifacts/campaign63/movement_late.json)

**Twenty-one uncalibrated readings are necessary and sufficient at five changes and four lies per history.** One can wait through fourteen, use one bit to choose the next two settings and finish with at most four further feedback blocks. This closes the old 21–22 depth gap. The least worst number of blocks after that wait is between three and five by the [five-of-seven obstruction](campaign61_movement_nineteen.md#why-no-two-blocks-suffice).

Keep the [four 202-crossing knots](campaign60_movement_phase.md), the actual marked area exponents $Q_a(p)$ at 13, the fourteen available projective settings, and the unknown nonzero multiplier for each history. Give **each** history up to five hidden changes and four lies. As before replace any zero reply by one and normalize all replies by the first working reply. Neither operation invalidates an admissible explanation. All directions here are indexed by $i$ for $(i,1)$, with 13 denoting $(1,0)$. Physical statements are within this marked measurement model, with the original knots and opponents. They concern no laboratory apparatus or recognition of arbitrary knot diagrams.

At twenty the [no-change ambiguity on ten](campaign61_movement_nineteen.md#model-and-lower-bound-on-readings) still defeats every adaptive uncalibrated policy. Absorb ten more replies by making one rival match the other, paying one change each time with at most five per rival. The central question is sufficiency at 21. Keep the [one-bit choice](campaign62_movement_knot.md#one-bit-at-the-fourteenth-reply) after
$$
 W=(0,1,4,2,11,7,13,6,9,3,8,0,1,4).
$$
Append 2,11 by default and 10,11 on the 25,488 specified normalized reports. Call the resulting sixteen-probe openings $A,B$. The direction at sixteen can be issued without reading the fifteenth response. After these sixteen probes no pair has more than four units of combined reserve in lies and changes.

### Listing the failures of a default tail

After $A$ try the fixed list $L=(0,1,4,2,11)$. For any pair write $C=Q_a/Q_b$. At least thirteen of the 21 dates must be truthful on both sides, requiring $C=h/g$ for gains $g,h$. Only ten successive changes of ratio are affordable. Thus at least two consecutive pairs of jointly truthful dates have equal ratio. Their open intervals are disjoint and every intervening date uses at least one lie. List all such equal-endpoint intervals and every ordered pair with total interior cost at most eight, allowing a shared endpoint. None permits a third interval at that cost, by direct comparison of all later endpoints on all six ratio strings. Therefore there are **exactly** thirteen joint truths, eight other dates with one lie each and ten changes. Each change of ratio consumes precisely one of the ten gain changes.

Complete the eight other dates arbitrarily subject to these intervals and endpoints. Between consecutive joint truths of different ratio choose the exact date of the change, including the later truthful date as an option. On each choose a side without exceeding its five payments, and on each lie choose which truthful answer to use, with four lies each. Given the first truthful ratio and a common scaling the gains are then forced. The implementation can project this enumeration at sixteen, since every remaining switch and lie has a free choice of paying side and the two capacities have the required sum. Assignments giving a spurious extra equality could not lead to the required ten ratio changes. They are also checked by the independent prefix calculation.

In pair order the counts of joint-truth sets are $289,825,74,66,9,128$, with $897,2649,123,109,9,230$ placements of changes respectively. There are **4,651,772** different normalized sixteen-reports. Of these **4,587,522** have not already switched to $B$. Every other report on branch $A$ can safely use $L$. On $B$ take all $25488·12^2=3,670,272$ extended reports, even formally impossible extensions.

### Checking a proposed tail against all histories

Use the [separate prefix recurrence](campaign61_movement_nineteen.md). At each knot, each possible final gain and each of the 30 pairs of individual caps, retain the bitmap of reports still feasible. An honest step requires the current prediction, a lie spends one credit, and either may follow a gain change paid on that same explanation. Intersect feasible reports of two knots, only then combining the remaining credits. For a required $s$ changes and $e$ lies try each split between histories. Keep the terminal ratio $v$ and a separate union over all ratios.

At $d$ remaining dates the invariant is $s+e≤d-1$. In a fixed continuation, delete $e$ replies on which a lie is paid. Count changes among the surviving ratios with $v$ prepended. This is both necessary and sufficient on that pair by [realizing each change or lie on a side with credit](campaign61_movement_nineteen.md). The verifier uses two equivalent tests.

* If the internal changes plus deletions already equal $d-1$, the head must equal $v$. With $e$ deletions it suffices to find $v$ in one of the first $e+1$ positions. Delete the others there and spend at most $d-1-e$ changes afterwards. This gives a fast obstruction mask for each direction and position.
* Also enumerate every surviving subsequence where internal changes plus deletions are at most $d-2$. If the head differs from $v$, charge the additional change. These complete the obstruction test. One can spend fewer than all available credits.

Try the twelve indicated leading lists (default and the earlier eleven choices) first at depth five. Then use lists with no equal ratio at separation one or two at depths five and four, asking at depth five for all five distinct ratios on at least two pairs. Use the complete alphabet at smaller depths. All comparisons use the same reported history. If the fixed menus fail, an individual next direction is unsafe whenever a top reserve $d-1$ can match its ratio for free. Avoiding these directions preserves the invariant after the reply, since every remaining pair has spent at least one credit or already had at most $d-2$. Try the first admissible direction and branch on **all twelve** possible answers. This is a sufficient policy search. Failure of its selected first admissible move would not exclude all others.

### The two branches close differently

The [calculation](sixtythree/movement_twentyone.py) works in groups of 256 reports, with a second implementation in Python checking the first twelve menu tests on a systematic sample. This avoids forming the full space of possible strings of twenty-one reports. At sixteen the menu contains 3,024 lists, ordered by the twelve historical choices then by the reversed word. On shorter suffixes keep the same reverse ordering with the old three-letter proposals first. On a given response use the **first** safe list. If none works use the **least** direction avoiding a free immediate match, ask once and repeat. The reviewer can reproduce the actual choice from the individual cap calculations, with no search over policies.

| Prefix and remaining length | Incoming reports tested | Solved by a fixed list | Need the next report |
|---|---:|---:|---:|
| $B$, five | 3,670,272 | 3,670,272 | 0 |
| $A$ exceptions to $L$, five | 4,587,522 | 4,584,612 | 2,910 |
| $A$ descendants, four | 34,920 | 33,134 | 1,786 |
| $A$ descendants, three | 21,432 | 20,936 | 496 |
| $A$ descendants, two | 5,952 | 5,952 | 0 |

The three individual choices on the first residual are settings 0,3,5 for 2,506,364,40 reports respectively. Every row below it expands all twelve replies on the previous residual. No skipped prefix, unresolved leaf or untried reply is used to infer success. The verifier retains a size guard on each residual queue. It never binds. A prior unbatched exploratory run was stopped before a larger allocation. Only the repeated, bounded calculation supports this result.

The branch choice bit need not be the only feedback. After the opening block the controller keeps all observed exponents, including the two new ones, to choose each later list. The [earlier universal fifteen-prefix obstruction](campaign62_movement_knot.md#one-bit-at-the-fourteenth-reply) shows that the first bit cannot be deferred past the first changed setting if **all** feedback is withheld until then. It also shows why observing a reserve of only four is not itself a decoding certificate. A future equality at zero cost still defeats some lists. The count 2,910 describes the residual of these menus, without asserting necessity of feedback for every one.

With one ordinary reading priced at one and a nonnegative surcharge per calibrated replacement, the nominal 21-exposure budget needs **zero** reference payments whatever the hidden tariff. The fixed ordinary list still needs 22. Its one-reference comparison is $21+\min(τ,1)$ with the reference decision after twenty ordinary exposures. Thus zero, one and a hidden high price give different fixed-list results, while one feedback policy reaches 21 throughout. Among uncalibrated protocols this is sharp, and among fixed 21-exposure protocols with feedback it minimizes the surcharge. These arguments do not exclude an earlier adaptive finish with discounted calibrated exposures. For the separate price on changing the first adaptive setting, starting with 2 and paying for at most one substitution remains sharp at depth 21 after the fourteen-question wait.

### The exposed fourteenth answer matters

The bit above is an instruction about the next physical direction. Could one send it before seeing the newest reading? Keep the same two choices and the same requirement of reserve at most four after sixteen. The fourteen-exposure setting is $(4,1)$, with raw exponents $(3,5,11,8)$ on the four knots. At the normalized thirteen-report history
$$
 (1,2,1,6,10,7,11,8,7,12,7,6,2)
$$
the fourteenth working reply **10** makes the default $2,11$ unsafe and **6** makes $10,11$ unsafe. All other nonzero replies leave both safe at this history. A wrong choice admits a pair with at least five spare units, enough to maintain ambiguity throughout five further ordinary probes. Distinguishing those two physical replies by one bit suffices here. Delaying that bit even one setting defeats this gate.

To check completeness, project the 25,488 exceptions onto the thirteen replies. Outside that projection the default is always safe. Inside are 22,928 distinct histories, of which **15** also have an extension defeating the alternative. The [delayed test](sixtythree/movement_late.py) counts a joint expenditure of 11, 12 or 13 at date thirteen. A smaller expenditure would require two equal-ratio intervals already on the prefix, excluded even through date fourteen. A larger one cannot leave five spare. For each of the six pairs and every feasible split, append the three actual directions $4,i,11$ and compute the minimum change cost of the surviving truthful ratios as above. The total including the prefix must be at most thirteen. For the displayed witness the verifier independently expands all twelve replies and applies the complete fourteen-reply test. This obstruction concerns the two instructed extensions with common sixteenth direction. It does not lower-bound every strategy allowed to change that direction.

## The unpaid distances at a short seam

[Three local recursions](sixtythree/movement_join.py) · [Results and literal controls](../artifacts/campaign63/movement_join.json) · [Prior palettes](campaign62_movement_knot.md)

Switch to palette 0 of type $4,4,17$ on 572 positions. The two short paths fix a root. Expose eight letters at each end of the remaining seventeen. First require disjoint local long sums and pay every newly reached adjacent sum. Second require the sole remaining letter to pay exactly the two unpaid adjacent sums at its two sides. Third require all three length-three sums containing it to exceed 33, be mutually distinct and avoid every previously paid distance. In inward order, if the final two letters on each side are $a,b$ and $c,d$, and $v$ remains, these are $a+b+v,b+v+d,c+d+v$. They are necessary even if all longer chains are ignored.

Keep 20,000 calls per local question per root. On the first 512 roots there are 174 failures at the first test, 12 more passing the first and failing the second and **one** passing both and failing on the three new distances. Six passing both reach the third cap. Another 19 pass only the first before caps, and 300 reach every cap. There is no positive through all three recorded here. These are three separate searches. Their call counts including cutoff signals are 8,961,005, 9,300,747 and 9,367,571.

Independently run the [complete forest recursion](sixtyone/movement_fours.cpp) on this palette, comparing **all** distances, with budget 4,500,000 and a separate interrupt marker. Of 25,029 roots, 6,316 finish with no core, including the first 512. The 155 prior exclusions leave **6,161 new**, hence **193,152** open over all palettes. The next root remains open. No new layout reaches the physical check. The program still requires both the 285 endpoint and 286 antipode conditions, checks all 163,306 pairs together on a surviving layout and replays the [earlier literal controls](../artifacts/campaign60/movement_physical.json). This is another negative result for the proposed local shortcut. One more triple can catch a false local pass, yet the complete recursion on a much larger prefix still makes fewer calls.

In the reverse direction, two equal-ratio intervals give a small necessary description of the gain collision. Only the exact dates, paid sides and common physical replies turn them into a usable failure witness. In the layout test the corresponding distinction lies between individual end attainability and simultaneous attainment after adding a single intervening letter.
