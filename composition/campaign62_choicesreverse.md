# Reversing a move and deciding whether to pay for a second sign

[Forecast](campaign62_choicesforecast.md) · [Earlier fork](campaign61_choicesboxes.md) · [Reversal code](sixtytwo/choicesreverse.py) · [Physical words and legal masks](../artifacts/campaign62/choicesreverse.json)

## A paid inverse after the bill

Use the same windows and the same requirement of legal endpoints. At most once, after reaching an allowed placement and fulfilling its bill, the legal operator may pay one move to **reverse the exact transition just used**, continuing from the previous legal placement. That bill remains charged and the intervening placement counts as visited. There is no power to erase a prohibited visit. This is path feasibility with the full word given.

If $U,V$ are the reachable legal sets without and with a spent reversal, $A$ the current symmetric window relation and $M$ the legal part of the current bill, update by
\[
  U'=A(U)\cap M,\qquad
  V'=(A(V)\cap M)\cup(U\cap A(M)).
\]
The extra term takes exactly those old placements admitting a visit followed by its inverse. Omit it on an unbilled transition and keep the prescribed final endpoint. Repeated full-window resets therefore give actual certificates of failure as well as successful reversals.

For $m$ opponents, take **two copies** of the [lexicographic word](campaign61_choicesboxes.md#all-projections-are-forced-by-prefix-geometry), with the original full-window return between them. The original exclusion works with arbitrary legal endpoints across the billed block. At least one of the two blocks must still have no reversal. Neither a reversal in the other block nor a move between blocks changes this. Each proper subfamily still lifts every path via the omitted comparator order. Thus a minimal failure can still require $m!$ different bills. With $s$ reversals use $s+1$ copies. This does not claim that all minimal path failures have that upper bound.

In the opposite direction the single bill with the 390-state certificate is still safe. Pair it with the bill allowing 0123 and 2013. On the original short witness with ceilings 2,1,2, after the first bill only 0213 survives if the operator keeps its move. The inverse instead returns to 0123, meeting the next bill. Two copies of the obstruction joined by a full window defeat one reversal, since the first bill forces legal 0213 and the next legal 0123 even if the endpoints are arbitrary. Thus the original obstruction can be repaired on one path without reducing the family of indispensable bills.

## Return to the signed order on 539

Keep the 176 orders, peak one and maximum run three. Each individual deletion still costs six visits and twelve swaps. The eight shortest words and two common prefixes of length five were [exhausted previously](campaign61_choicesboxes.md#turning-the-path-test-around-on-539). A paid reversal cannot lengthen this common prefix at the same optimal price. Its two-step detour would need to occur in an actual shortest word, and no such word includes one. Moreover at length six an optimal path has already visited a disputed order. Even paying to reverse a now forbidden visit cannot make that legal.

For a separate control let the loss be disclosed after six swaps and apply **only to future visits**. Compare every pair of optimal words agreeing through five and taking different sixth steps. Reverse the sixth and continue on the rival word. The archive charges all visits, including the repeated fifth step, with the original maximum run. Thus future-only loss and loss of permission on the whole path are different contracts.

## A paid sign on the final instrument

[Earlier measurements](campaign61_choicesangles.md) · [Selective reader](sixtytwo/choicesselect.py) · [Training and held decisions](../artifacts/campaign62/choicesselect.json)

At an exceptional tie let $s(Q)$ denote survival on deleting $Q$ jointly. Read $s(D)$ first. On zero stop with no change. On one, read a second mask on $A,B,L$ and predict a change just on one. Use the same exact masks, including each whole descendant union. Pay one per question and ten per wrong prediction. Every second mask ties on the four historic positions. The two targeted layouts eliminate the three nonempty masks missing $L$. The further 400 layouts distinguish **every** second choice that survived this first test.

| Population | Probes | Errors with $L,AL,BL,ABL$ for clade count | Errors for descendant price |
|---|---:|---|---|
| 71 historic ties | 116 | 0,0,0,0 | 0,0,0,0 |
| 124 targeted | 171 | 0,0,0,0 | 0,0,0,0 |
| 1,048 renewed | 1,440 | 0,10,34,44 | 44,34,10,0 |

Thus the same cheap first branch can be kept for both. The selective second purchase can attain exact decisions on this measured population with $L$ for one and $ABL$ for the other. The 1,440 charge buys one specified decision. The [earlier two-decision optimum](campaign61_choicesangles.md) answers a stronger question. The clade simplification uses the measured behavior of $A$ and $B$ and is not asserted on every future layout.

To transfer the timing rule to the signed instrument, fit the branch on a **paid sign** rather than a terminal's survival mask. The two observations need not agree. Use the same 64 training charts under both orientations and preserve each sign tape and all twelve actions at rent seven. Choose a first position on a specified clade. Within each training response decide whether to stop at the best fitted action or inspect a position of the disjoint clade, then take the best fitted action on each subresponse. Ties prefer stopping then the earlier position. Charge every question including a blank. A missing first response defaults to the unconditioned fitted action, a missing second to the first response's fitted action. Freeze the policy before the tests on eight new layouts and two exceptional layouts, with even positions first as a separate training and test order.

### What the selective rule bought

| Order | First clade | Training | Held eight, orientations | Exceptional two, orientations | Extra probes held and exceptional |
|---|---|---:|---|---|---|
| Supplied | First | 3,161 | 434, 542 | 108, 116 | 8, 0 |
| Supplied | Second | 3,148 | 462, 565 | 110, 116 | 4, 0 |
| Even first | First | 3,038 | 378, 481 | 158, 112 | 8, 4 |
| Even first | Second | 3,038 | 453, 519 | 158, 210 | 3, 6 |

Training still prefers no question at all, 3,115 or 3,001. In supplied order the first clade buys the other only when position 3 reports positive, then uses position 11. The second clade first buys the other only after a **blank** at 15. The first strategy costs 976 on the larger held population against 1,102 with only the first question and 1,079 without either. On the exceptional layouts it costs 224 against 220 without either. With the even-first order the first strategy saves 84 on the held eight against no questions. Yet the other trained strategy ties its training bill and loses 110 on the exceptional two. The archive reports every blank, extra probe, missing observation class and branch rule. An exact tie-level test therefore does not imply a predictive gain on aggregate instrument selection.

### Finite reversal checks

Of 30 failed shortest witnesses in the original two-bill comparison, twenty are repaired by one reversal. On doubling each witness with the full-window connection, 24 admit a repair and **six still fail**, with second-bill placement indices $(12,0),(13,3),(14,0),(15,3),(16,4),(17,4)$. A full reset can weaken an endpoint restriction. This is why doubling an arbitrary failure need not preserve it, while the arbitrary-endpoint lexicographic proof works. Single lexicographic words at three, four and five jobs respectively fail, succeed, succeed with the extra move. All three doubled words fail.

On 539 there are sixteen ordered pairs of shortest histories permitting the proposed exchange. Every reversed physical word has **fourteen swaps, six charged visits and longest run three**. Under prospective loss, the two extra swaps are necessary if one has just visited the disputed order that the rival shortest word avoids and requires the actual inverse. The shortest legal words under a retrospective ban still allow disclosure no later than step five.
