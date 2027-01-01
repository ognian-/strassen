# Four lies and four renewals require three rounds after the latest opening

[Movement](campaign61_movement.md) · [Plan and forecasts](sixtyone/movement.md) · [Program](sixtyone/movement_nineteen.py) · [Ledger](../artifacts/campaign61/movement_nineteen.json) · [Independent replay](../test_composition61_movement_nineteen.py)

For the [four 202-crossing knots at 13](campaign60_movement_phase.md), the **minimum number of readings at four lies and four hidden gain changes is nineteen**. A fixed list needs twenty. One can wait through fourteen fixed questions and then buy at most three blocks of questions. A block means deciding its length and contents together from the replies so far, with no new feedback or stop option until its end. At depth nineteen **every** policy waiting through fourteen needs three blocks on some branch. The first can always have length at least two. On the hardest branches it cannot always have length three. All results about blocks refer to that particular wait and that form of commitment.

## Model and lower bound on readings

Ask any of the fourteen directions $p=(i,1)$ for $0≤i<13$ or $(1,0)$ for label 13. For original braid $a$ let $Q_a(p)$ denote its [marked area exponent](campaign60_movement_phase.md). The reply is the exponent multiplied by a hidden unit, except on up to four corruptions. The initial gain and up to four changes are independently allowed on each rival history. The reply on the original words is never honestly zero. Replace zero by one throughout, then divide by the first nonzero working reply. Neither operation worsens the caps. Erased questions, when allowed separately, are repeated. An adversary can spend all erasures first, so each costs exactly one additional adaptive reading. Statements on the length of the initial wait use nonerased readings.

The [two failed first orders](campaign60_movement_phase.md#why-the-fourth-lie-is-different) force more than ten questions with no switches. On any such ten-prefix choose two consistent explanations, then absorb eight more adaptively chosen questions, alternating which gain adjusts. The [fixed-list result and wait bound](campaign60_movement_clashes.md) give twenty without feedback and exclude waiting through fifteen. Indeed any fixed fifteen requests already permit two disjoint-interior equal-ratio intervals with total interior size at most eight. After eight deletions one needs at most four changes of ratio on the seven survivors. Realize these with at most two switches per history. Four remaining switches cover all further questions through nineteen.

## The constructive policy

Keep the successful opening at two and three renewals,

$$
 W=(0,1,4,2,11,7,13,6,9,3,8,0,1,4).
$$

For each extension test whether **any** two different braids on the current replies could agree for the entire proposed fixed list. Take the first safe list. Keep the actual gain and lies by braid before issuing any new block.

1. At fifteen test the default $11,2,0,1,4$, then the eleven other complete lists in the [ledger](../artifacts/campaign61/movement_nineteen.json). Exactly **788** normalized prefixes still fail. They include all 36 [previously hard at three switches](campaign60_movement_clashes.md#the-next-switch-needs-a-second-decision-on-this-prefix). On these 788 issue just $2,11$.
2. At seventeen, from all $788·12^2=113472$ histories, try $(0,3,7),(1,3,4),(3,7,3)$. Only **134** remain. Ask 7.
3. At eighteen, among $134·12=1608$ histories only 134 defeat $(0,3)$. Each of these accepts $(1,2)$. This last choice needs one bit. Infer the unique possible label from all the replies.

The controller computes its choices from the reports. The count of rounds charges neither internal storage nor a message from outside. Menus are certificates of sufficiency. Their cardinalities have not all been minimized.

### Exhausting the first failures

For a pair $a,b$ write $C(p)=Q_a(p)/Q_b(p)$. On joint truths this must equal $h/g$, the second gain over the first. On the default nineteen requests each equal-ratio interval has at least two interior positions. Any two ordered intervals allowed to touch at an endpoint cost at least six interiors, and three cost more than eight. The program checks this on every pair. If both histories explain the list and $m$ positions are lies on both, there are at least $11+m$ joint truths. At most eight of their successive intervals contain switches. Removing these and at most $m$ more containing double lies leaves at least two stationary intervals. All these counts must be tight since a third is impossible. In particular each double lie must occur in a separate interval with no switch. Two surviving intervals require at least six single lies. Even one double lie would exhaust the budget while its own equal-ratio interval needs at least two interior positions. Thus there are eleven joint truths and exactly eight changes of ratio between them.

Enumerate the 551 choices of pair and joint positions, picking a switch date and paying side for each change. Normalize at the first joint truth, assemble both possible predictions through date fourteen, then assign four of the other eight positions to each side. Renormalize by the first report. The 106,400 paths represent $106400·70=7448000$ assignments and give exactly **549,884** distinct prefixes. Testing the default against them independently confirms each fails. Outside this list it is safe.

### Testing fixed tails

Keep for each braid a bitmap of prefixes feasible at each final gain and each of the 25 separate switch and lie cap pairs. For each new setting and gain, take the previous bitmap or any bitmap with one fewer switch, then intersect with the reports agreeing at that gain. Also include the corresponding predecessors with one fewer lie without requiring agreement. For a pair of rivals intersect these independently obtained sets. Only then pool their remaining $s$ switches and $e$ lies. Record the possible final ratios $v$ at each such reserve. No reserve after $W$ can exceed $s+e=4$. Otherwise the total paid by the pair is at most eleven and the fourteen-prefix contains at least two stationary intervals with total interior at most eight, excluded on $W$. Appending questions cannot increase this total reserve.

A fixed tail is ambiguous exactly when one can delete up to $e$ positions and see at most $s$ changes on the retained ratios with $v$ prepended. Realize each change with any side that has credit and pay each deletion by reporting the other side's answer. Conversely retain just the joint truths. To test the minimum number of changes after each number of deletions, retain all heads of minimizing subsequences. Prepending $v$ adds either zero or one, so no more expensive interior subsequence can improve this test.

A short obstruction proves every remaining prefix really defeats **all** fixed lists of the current length $d$, even allowing repeats. Suppose $s+e=d-1$ and on one pair all but at most $e$ possible ratios can each be the final ratio with that much reserve. If $s=0$, require additionally that some history have one switch and $e-1$ lies left. If one of the first $e+1$ proposed ratios belongs to the available set, pay lies on the other $e$ and switches on the remaining $s$ probes. Otherwise two of the first $e+1$ have the same ratio. Use one switch to match them and pay $e-1$ lies on the others in that group. Spare switches and lies can absorb any remaining requests. Testing this criterion gives precisely the two residuals of 788 and 134. It is a sufficient certificate that happens to be sharp on these populations.

## Why no two blocks suffice

The [eight possible fourteen-prefixes](campaign60_movement_clashes.md#delaying-the-first-decision-forces-a-second) remain the only candidates. Two affordable intervals leave six joint truths after deleting eight, with at most three changes of ratio. The five switches left can then absorb all further questions. The verifier repeats the horizon-fourteen search.

On each of the eight openings choose the pair $a,b$ and the first two gains of $a$ as follows.

| First direction | Pair | Gains |
|---:|---|---|
| 0 | 0,1 | 5,6 |
| 2 | 2,3 | 8,11 |
| 4 | 0,1 | 8,9 |
| 11 | 2,3 | 5,3 |

Through the tenth question report $a$ truthfully, taking gain one from the third. Set $h=C(p_{10})$ and thereafter report $b$ with gain $h$ through fourteen. The ten initial reports admit $b$ ending at $h$ under **both** cap pairs $(4,2)$ and $(3,3)$ for switches and lies, checked separately on actual gains. Questions ten through fourteen have five different ratios among just seven possible.

At this common history, any of the five ratios may be the final one with a combined reserve of four units including at least two lies. Take the $(4,2)$ realization of $b$. For $a$, either keep gain one throughout the last four, or switch once at the desired match, paying lies elsewhere. Kept gain gives two switches and two lies left. A single switch gives one switch and three lies.

* If a controller commits to at least three new requests and one of the first three ratios is among the five, match it and pay lies on its predecessors. The remaining credit covers the entire rest of the game. If none belongs, two ratios among three must coincide. One switch and one lie suffice for these three, leaving two units. No future feedback can repair either case.
* Therefore the first block can have only $t=1$ or 2 questions and its ratios must be distinct and outside the five. Give $b$'s truthful reports at gain $h$ throughout this block. Now on $a$ change twice to match two of the $4+t$ questions after ten, paying $2+t$ lies. The second match can be anywhere among the last $3+t$ ratios, all distinct. Pairing with $b$'s $(4,2)$ history leaves $4-t$ lies. Its $(3,3)$ history instead leaves one switch and $3-t$ lies. Thus all but $4-t$ of seven ratios are available, and the obstruction just proved defeats every fixed final block of $5-t$ probes.

This proves necessity on all eight openings without assuming which settings are tried first. The same lower bound of three blocks holds for any attempted depth $2s+11$ after this wait at $s≥4$. Restrict the proposed blocks to the first nineteen questions and use the extra $2(s-4)$ switches on the rest. The corresponding sharp **upper** bound beyond four switches is open. At five, test whether the same two-probe first commitment survives the next two gain changes. Return the actual dangerous prefixes to the [price-disclosure problem](campaign60_movement_cohort.md), distinguishing a new bit computed from reports from a bit supplied by the seller.
