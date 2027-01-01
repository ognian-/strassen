# Consecutive reports and the order of the purchases

[Plan](campaign65_plan.md) · [Predictions](campaign65_movement_predictions.md) · [Anonymous interval proof](campaign65_movement_line.md) · [Knots](campaign65_movement_knot.md) · [Moving heights](campaign65_movement_height.md) · [Waves](campaign65_waves.md) · [Tests](../test_composition65_movement.py)

## Tracing a physical contact backwards before the packing

[Previous two-slot obstruction](campaign64_movement.md#two-dates-cannot-both-be-the-last-free-date) · [Credit ledger](campaign61_movement_backwards.md#ledger-without-the-previous-pre-crossing-surcharges) · [Physical suppliers](sixtyfive/movement_bridge.py) · [Both rosters](../artifacts/campaign65/movement_bridge.json)

**Peak 96 stays sharp through 131 edits** on the exchange of 59 with 78 on each roster, with or without persistence of public service. The six-edit upper witness is unchanged. The new lower argument runs in the opposite direction to the last-contact proof. In particular a singleton bought after the packing cannot spend a credit needed before it.

Keep the [first-late chain](campaign56_firstvacancy.md), the [six nested cuts](campaign61_movement_backwards.md#last-departure-determines-who-has-to-arrive) and the [whole displacement cost](campaign59_servicecost.md#a-second-interruption-on-the-other-side). With peak 95 every date serves a new owner and every mandatory owner is served. At the packed instant a double $O$ or $J$ is at date 79 or 80. Call the dates in this pair which ever lose their original residents the available suffix. There are one or two such dates. No crossing considered below touches the two isolated later residents.

**Trace lemma.** Start at any such double in the packed calendar. Go back to its installation. Pick an owner newly served *at this date* by that installation, i.e. absent earlier in the calendar. Just before the write the owner must already be supplied at this date or a later date. Trace that occupation back to its installation, and repeat to an original resident. Time of installation strictly decreases. In forward order this yields a walk of physical occupations on nonincreasing calendar dates. Consecutive masks share an owner. Consecutive occupations of the same date are consecutive writes there. A link to a different date is a strict step. The unchanged original at the later date, if any, can be the starting resident, but cannot supply a link at the two interior cuts below.

Read this walk from the terminal side to the double. By the actual owner cuts it must pass
$$
 E,\ H=\{0,157,184\},\ G=\{0,211\},\ B=\{78,84,211\},\ F=\{78,147\}
$$
in order, possibly with intervening occupations. Here $E$ is either exit containing 157. In particular the first crossing into the $H$ side uses 157, and entry into $B$ from the $G$ side uses 211. Singleton pauses, if present, must be charged. One way to select the two passages is to stop at the first $G$ and then the first $F$. Before the first $G$, the first arrival at $H$ from the outside must use 157. Before the first $F$, the first arrival at $B$ must use 211 from a predecessor at or after that first $G$. No passage via the other private owner of $H$ or $B$ is possible since its only other supplier is a singleton. The test removes the two masks in turn and computes the reachable owners on the actual rosters.

Each of the two passages needs **a strict step or an additional pre-packing write**. The first is tested from the predecessor carrying 157 through arrival at $G$, the second from the predecessor carrying 211 through arrival at $F$. Their links are disjoint.

* If the first passage has no strict step, it replaces the previous supplier of 157 by $H$ on that very date and must remove $H$ there before or at the first $G$. At entry no earlier date contains 157. The alternative suppliers of 157 are only its singleton and the two exits. Under the old chain credit just one such exit has a paid late appearance before packing, and this is used up as predecessor. Thus there must be another payment by the time $H$ leaves. A second $H$ cannot already stand elsewhere at removal since it is a single physical address. This also covers a singleton as predecessor, which itself incurs the payment.
* Likewise at the second passage $B$ takes 211 from $G$ at the same date, then must leave by the first $F$. The rest of the menu for 211 consists just of $G$ and its singleton. A repeated $G$ or a singleton is necessary. Neither can pay for 157.

Here are the credit checks. Both actual chain crossings at 211 and 157 are compulsory before packing. At 211 there are only $B,G$ and at 157 only $H$ and the two ways out. A chordless shortened path contains 211,0,157 consecutively. At 0 the other branches through 89 or 164 cannot lead to 157 without the same $H$. A walk around the terminal side cannot use *both* exits as consecutive chain edges, since either next owner 170 or 191 goes towards a terminal and the sequence cannot return to 157. Equivalently, on the raw first-late chain once 157 chooses the exit, the other exit would have to lead *into* 157, which is already reached from 0. The singleton credits for 84,184 serve neither 211 nor 157.

The original list of first replacements meets the remaining alternatives only at 191 on the branch ending at 214. Its original 39 had to leave for 191 to become late *before* 157. If the first replacement of 191 is the exit, it cannot be installed late with both 191 and 157 still early. It cannot persist early through the first late service of 191. No such credit can rescue the later passage through $H$. For terminal 170 an intermediate charge for 170 is required **at packing**. With one double neither exit meets the packing. With two doubles equality needs the full three-unit discount, using up the sole exception by suppressing 54 and both private replacements. An exit at packing cannot also buy that discount. The displaced payments for the other resident concern 214,132 or 140. Both fillings of 208 avoid both cuts. The late return $G$ and exit on the other side of the packed instant are still charged separately.

Finally use the [previous tight rows](campaign64_movement.md#two-dates-cannot-both-be-the-last-free-date).

* With one available suffix date the least old bill was 128. Neither interior passage can have a strict step. Thus two pre-packing writes are required. The [single-slot proof](campaign63_movement_mark.md#removing-a-supplier-before-carrying-it-back) already requires two additional payments after packing.
* With two available dates the least old bill is 130, including the two extra charges if a resident ever moved but was restored before packing. At most one passage can have a strict step. At least one new write is needed before packing, and the previous two-slot obstruction needs another afterwards.

The first still possible budget is 132. This proves a necessary condition, without constructing a route at peak 95.

In particular if a singleton 157 or 211 is the predecessor itself the extra write is already visible. Neither singleton is an original or joins distinct owners on the first-late chain, neither meets the selected $C$, and neither could survive through packing on a tight bill. None is a paid displacement of a terminal or a supplier of 208.

## Three comparisons after the unknown reversal

[Ordered thresholds](sixtyfive/movement_turn.py) · [Decision trees and slope enclosures](../artifacts/campaign65/movement_turn.json) · [Earlier no-move game](campaign63_movement_contact.md) · [Shorter protection](campaign64_movement.md#what-survives-a-late-reversal)

Keep $|x|,|y|≤d≤1/16$, $N=37.8+d$, $M=M(N)$ the peak position, $S(c(h)-h,N)=B(c(h)+h,N)=H(h)$. The adversary can independently keep or negate $x$ once after exactly $t-3$ of the $t$ comparisons. One lie anywhere, deterministic tie convention throughout. The **sharp width is $H(d/n)$** for the following capacities.

| Total $t$ | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unchanged horizontal shift | 2 | 2 | 4 | 7 | 12 | 22 | 40 |
| Possible reversal, three protected comparisons | 2 | 2 | 2 | 3 | 4 | 8 | 16 |

On either hidden diagonal law alone with the possibility of reversal, or on their union, three late comparisons already give $U(N)$ by the [previous majority construction](campaign64_movement.md#what-survives-a-late-reversal). At most two late comparisons keep the old one-center answer. The zero-radius case is immediate.

Label $n$ ordered sites, first allowing any preimage. Maintain the sets $C,S_0$ of clean and spent indices. For the threshold whose low side is $L$, its low response gives
$$
 C'=C\cap L,\qquad S_0'=(S_0\cap L)\cup(C\setminus L).
$$
Use the complement for high. Let $U$ be $C$ united with its mirror and $T$ similarly for all possibilities. At $t'$ remaining early questions a necessary inequality is $|T|+(3+t')|U|≤2^{3+t'}$. For each possible final site fix any supporting preimage, preferring a clean history. In the clean case allow a lie at each remaining time. No two different sites may share a transcript, and lying first at different times gives different transcripts. Use every ordered split on both branches. The negative certificate excludes $n+1$ sites by this recursion.

At reversal there is a complete three-query test. With no clean site the only limit is eight. A clean noncentral pair consumes the entire eight and majority between the pair attains it. With only a clean center one can have at most five sites by volume. Five fail as the center travels with at least two of the other four on its true side of the first threshold, requiring at least five remaining transcripts there. Three, comprising a negative index, center and positive index, work as follows. Ask at the upper end of the negative bin. On low repeat and choose negative only on a second low, otherwise center. On high ask twice at the upper end of the center bin and choose positive only on two highs. Pad if necessary. This establishes the terminal recursion exactly.

For the geometric necessity set $y=d$ and take $n+1$ equally spaced $x$ values. Every question then gives a threshold. A larger width forces exact final identification, by the [old good-interval bound](campaign62_movement_contact.md#all-finite-information-budgets-on-a-pascal-section). Sufficiency takes extra care because a measured distance from the ridge does **not** simply change sign. Write
$$
 n_0=37.8+y,\quad \Delta=M(n_0)-M≥0,\quad e=x-\Delta.
$$
Compare $e$ to the boundaries of $n$ equal bins on $[-d,d]$ by probing at $M$ minus the boundary. Clip the lower overflow to the first bin. Let $x'$ denote the final horizontal shift. The old bin or its mirror, as appropriate, has endpoints $[l_i,r_i]$. We have $l_i-\Delta≤x'≤r_i+\Delta$. The post-change observation is $f=x'-\Delta≤r_i$. For spent candidates use binary search for the first candidate bin with upper bound at least $f$. It has index $j≤i$ and
$$
 l_j-\Delta≤x'≤r_j+\Delta.
$$
Use the same threshold with majority for a clean pair. In the three-site rule a clean center can be sent left only if at least one of the two low reports is true. It cannot be sent right since $f$ does not exceed the center's upper end. Spent sites take the first eligible bin. Thus the same two inequalities hold, including lower overflow. Equality at a boundary may consistently count as low, with shared endpoints safe.

Install at $c(h)-z$ with $h=d/n$ and $z$ the selected midpoint. The true coordinate is between $c(h)-h-D$ and $c(h)+h+D$ for $D=\min(\Delta,2d)$, since $|x'-z|≤2d$. Also $D≤3.664(N-n_0)$ by the new ridge enclosure. The old bounds $|B_m|<.0577$, $B_n<-.657$ control the upper endpoint. At the lower endpoint follow the segment to $(c(h)-h,N)$ of slope at most 3.664. Since $S_m>0$ and $-S_n/S_m>4.026$, the value decreases along this segment. The old peak enclosure places the lower segment between $M-3d$ and $M$, inside $[39.875,40.375]$. The upper segment stays in the original rectangle. This proves both inequalities needed for installation.

The slope proof reuses the [implicit boxes](sixty/movement_pascal.cpp) and [ridge enclosure](sixtyone/movement_ridge.cpp), with outward rounding and contraction disabled. A coarse bound on 136 ridge slabs was insufficient. Using 544 slabs of width $1/4096$ on $[37.734375,37.8671875]$ gives $-3.664<M'<-3.403$. On the corresponding 4,352 squares of side $1/256$ for the lower branch, the root-wall margin is positive and the minimum slope ratio exceeds 4.026. The archived decisions include all successful pre-reversal branches and the first excluded size at each total. The threshold recursion predicts a loss even at five despite two early questions. In return, the continuous model shows exactly why an ordered-site proof alone would miss the moving origin in the later thresholds.

## A stationary hidden phase is already sufficient for the adverse receipt

[Integer witnesses](sixtyfive/movement_delivery.py) · [Life and concurrency](../artifacts/campaign65/movement_delivery.json) · [Prior one-change game](campaign64_movement.md#a-receipt-whose-origin-can-drift-once)

**A bound on drift cannot buy back either loss** at steps 23 and 49. In fact for all real steps $h>6.796176$ ms the same exact width supremum holds when the unknown origin in the selected closed interval never changes. It therefore holds also with any intervening bound on one displacement.

Keep both shutdown laws, the upper-bin tie, fees on actual payments and the same life fallback. The three resolving gaps in milliseconds are
$$
 I_0=(26.487028,50],\quad I_1=(93.203824,100],\quad I_2=(98.160879,100].
$$
Schedule A uses the upper ends. If two types have disjoint possible receipts under the schedules then [the earlier masks](campaign62_movement.md#a-sharper-receipt-criterion-than-a-disclosure-date) win even under a drift. Conversely let the allowed interval be $[L,R]$.

* If type 1 is ambiguous, some single origin gives the same bin for both its fees. Indeed for separation at each point one needs the interval to lie in the union of translates $I_1+jh$. The translates have positive gaps and hence the interval would lie in one translate, giving disjoint possible receipts. At the missed origin type 2 is ambiguous on the very same two histories.
* If only type 1 separates, translate the interval so $[L,R]⊂ I_1$. The upper fees at 1 and 2 have bin zero throughout. At schedule B take origin $L$. Its type 2 fee has bin zero because the type is ambiguous. For type 0 its bin is the largest possible B bin. This bin lies within the interval of A bins, since the highest A bin is at least as large and ambiguity puts the lowest A bin at most there. Choose the corresponding A origin once.

Either way we have two stationary schedules with identical receipts on two types, even when both payments occur. Grant immediate identification on all other payments. This still fails by the earlier one-type game. Thus
$$
 W(h)=\max\left(1.839121,\max_j |I_1\cap(I_0+jh)|\right)
$$
is the supremum, with strict inequality required for a closed interval. At step 23 one extremal bad interval uses origins 95.487028 and 100 on B and A respectively, simultaneously hiding types 0 and 2. At 49 take 93.203824 under both, hiding 1 and 2. The widths are 4.512972 and 5.796176 ms. The exact half-nanosecond check retains steps 7 through 601 and both prior failed concurrency fits. No extension of this stationary proof to the smaller steps is intended. The known-phase success set can concatenate different winning masks. The two fixed histories show why phase concealment already breaks that concatenation.

## Pausing a positive rank for a sale

[All installed actions](../artifacts/campaign64/movement_lengths.json) · [Rank replay](sixtyfive/movement_delivery.py) · [Previous Kraft recursion](campaign64_movement.md#billing-individual-rank-lengths)

Permit a positive instruction to be suspended at or beyond the 24th actual test, the seller bit bought, then that cohort's remaining positive rank learned before querying any other cohort. The question cap remains 29. The **minimum number of bills stays 460,800 out of 185,464,547 masks**. This applies to every such contingent purchase, including a change in rank order after the seller announces the expensive group.

Take a node of the rank tree where the purchase interrupts $r$ unresolved possibilities. It costs a bill on every combination of those ranks and the residual board $R$. On each seller reply the resolving binary subtree has a path of length at least $l=\lceil\log_2 r\rceil$. Retain a deepest path's continuation on that reply. The board following positive resolution is the same $R$ for every rank. In particular removing this cohort leaves the same caps for all other cohorts, and the resolving depth $l$ fits the tested cohort even if expensive under one reply. Use a single shortest worst-depth code on these $r$ ranks, buy the seller bit only after that code, and use the chosen continuation for the actual reply. Each path is no longer than its corresponding retained witness. The sale was already admissible at the interruption so shorter ranks need no waiting. Suppress every such interruption. This reduces to the [old exact lower bound](campaign64_movement.md#billing-individual-rank-lengths). The earlier strategy supplies equality.

Can a sale *actually* interrupt an outstanding rank at that depth? Yes. Replaying all selected actions with both cap choices, **91,078,984** masks reach the notice point inside a positive rank with bits still pending. Choose any one such positive subtree and buy at the notice, then e.g. complement the labels of the remaining code on one reply and decode accordingly. This gives a concrete legal deferral with no depth loss. It increases bills on this policy. No such crossing in this policy was billed. The required 18,432 purchases of an entire 25-address board with one positive at depth 24 cannot themselves absorb even two pending ranks on the same board since $2·25>2^5$. All 24 original physical tapes, both ten choices and both tie orders, still use 29 and avoid the bill under the original policy. No unrestricted interleaving of several unfinished ranks is priced here.

## The replacement rule can stay hidden through the first renewal

[Updated ledger](sixtyfive/movement_bridge.py) · [Dated bills](../artifacts/campaign65/movement_bridge.json) · [Definitions of the charges and dates](campaign64_movement.md#two-dates-cannot-both-be-the-last-free-date)

On 136 original seller sets, keep the 16 checkpoints and interruption costs $V$ of the earlier renewal test. The next update date $b>a$ is unknown until it arrives. The first date $1≤a≤13$ and replacement fee $f=0,1,7,11$ are known. Compare holding or changing one membership (flip) with holding or substituting one failed seller (move). Including arbitrary reset as a hidden option with repeat use would simply give the old dominating reset law.

At the first change the actual set $T$ is disclosed. For each law $j$ let $P_j(T,k)$ be its worst residual cost from date $a$ on retained checkpoint $k$, maximizing over the second date and permitted changes and including its optimized second replacement. Use the [old formula](campaign64_movement.md) on each law. At date $a$ itself let
$$
 D(P)(T,k)=\min(P(T,k),f+\min_{l≥a}P(T,l)).
$$
Telling which law applies ahead of this decision costs $\max_j D(P_j)$ when the first move is a hold and either law remains possible. Concealment costs $D(\max_j P_j)$. **The matrices agree in all 113,152 entries.** This includes every checkpoint and set on all 52 date-fee boards and directly rejects the prediction of a premium at this decision. It is an equality on actual costs, not a distributive identity.

For the complete game compare three information patterns. Tell the fixed law at the first replacement. Next allow only inference from observing old and new sets (off-diagonal transitions determine the law). Finally grant an adversarial fresh choice of law at the second step, so no memory of the old set beyond the checkpoint is needed. Take the undisclosed-law maximum before advising at zero and include all interruptions before $a$. The fresh adversary raises **6,102** individual entries compared with inference. Nevertheless the three optimized prices agree in every advice column. Thus no extra information about the old set at renewal is required to attain these prices.

At fee seven, date six, the undisclosed-law price is 84 even with full initial advice, up from 81 under the flip law. At date seven no advice or one named status costs 84, whereas a single arbitrary bit selects between checkpoints 2 and 7 for 82, the full-information price. The one-bit message price itself is separate. This reverses the pressure on the route proof. Just as the timing of the handoff matters there, changing when the adversary chooses the update law changes actual conditional bills here. Price minimization over the advised options happens to erase the latter difference.

## Which partial dispatches preserve the saving?

[Physical orders and recognition masks](sixtyfive/movement_delivery.py) · [Controller](../artifacts/campaign65/movement_delivery.json) · [Service baseline](campaign64_movement.md#when-the-action-itself-identifies-the-leaf)

Keep 116,820 tuples, the [thirteen physical pilots on leaf two](campaign61_movement_leaf.md), both capacities, the existing service and setup terms, and the 66 one-axis recognizer questions. The first commitment must include whether to reserve a repair worker. It may now also include selected parts of the actual order.

**An extra partial instruction preserves the 107,127 saving exactly when it agrees on leaves three and four**, assuming it is determined on each other leaf by the installed policy. The reserve bit alone costs at least 126,513, uniquely forcing 41 first because the next best first-question bound is 157,599. In equality all 9,693 positive answers need a second reading, so the entire 107,127 negative branch receives none. It contains precisely leaves three and four. Conversely ask 16 after yes to 41 and no question after no. This decides the leaf on the positive branch and hence any fixed instruction there. Defer 34 on the negative branch until the complete order is required. If the leaf-two policy already varies by pilot, a dispatch there must be constant across all currently indistinguishable pilots or pay for resolving them. The thirteen pilots do not change either order on the negative branch.

Of the seventeen physical gate assignments, the common positions are **52–55, 59, 61–66**. Exactly $2^{11}$ subsets work, including the empty one. Of 136 pairwise precedence instructions on the labels, exactly 109 agree. All those 109 may be committed together. Even one disagreement destroys the full saving. The first actual gate 50 remains disallowed. Its physical name requires immediate leaf identification.

### When the public prefix triggers the larger instruction

[Full-label demands](sixtyfive/movement_prefix.py) · [Both branches](../artifacts/campaign65/movement_prefix.json)

For each ticket first read public bit $i$. Charge it once. If it has value $s$ request the full leaf, otherwise just the reservation. There is no independent coin, and the same reading can be reused for dispatch. This produces the following **sharp** recognition bills. Service, pilot identification if required and setup retain their old separate terms. No conditioning of the service fee itself is included.

| $i$ | $s$ | Need full leaf | Its extra bill | Other branch bill | Total readings |
|---:|---:|---:|---:|---:|---:|
|26|0|94,470|188,940|24,942|330,702|
|26|1|22,350|44,700|101,571|263,091|
|16|0|76,041|146,196|40,779|303,795|
|16|1|40,779|77,751|0|194,571|
|34|0|103,395|109,857|16,656|243,333|
|34|1|13,425|16,656|109,857|243,333|
|41|0|107,127|107,127|9,693|233,640|
|41|1|9,693|9,693|0|126,513|

For an unresolved set $T$ every first question costs its cardinality. Add the sizes of children on which the requested function varies. The best bound from all 66 choices is attained by explicitly resolving each such child in one further question for every reservation row. For full recognition charge again for unresolved grandchildren, minimizing separately on each child. Prune a first question whenever the first bound is at least $2·\# T$ since 41 followed by 16 or 34 costs at most this much. The minimum now agrees with the exhibited upper bill on every row. At 26 even the best second question on a large unresolved child can leave another compulsory charge.

The last line uses the full-answer request as a free consequence of the earlier optimal dispatch. At 26 a conditional request even on just the smaller branch exceeds the old price of finding every leaf without the compulsory public question. Thus simply multiplying the old saving by a fraction of requests can be wrong in either direction.

## Four outages and a forced second distinction

[Rebuilt forest and calendars](sixtyfive/movement_delivery.py) · [All tickets](../artifacts/campaign65/movement_delivery.json) · [Earlier three-outage comparison](campaign64_movement_names.md#a-third-outage-of-unknown-date)

Keep at most five distinct supplemental addresses with the old lie rule per ticket. Vulnerable addresses are the eight names in $B$. Outages strike unasked vulnerable addresses after the indicated delivered answers, up to exhaustion. Write the numbers lost on successive dates. **The minimum stock is 21 for $(1,1,1,1)$, but 22 for each of $(1,2,1),(1,3),(2,2)$.** In particular one clustered middle date changes the optimum even with a regular opening date.

Install the [old twenty](campaign62_movement.md#charging-the-forced-hits) plus 1420. Of 650 public tickets, 644 still admit responses with ordinary addresses alone. The six remaining tickets are replayed with every answer and subsequent choice of losses, preserving all prior replies. All pass under regular losses. For the other three calendars only 4,294,983,684 fails, and adding 1419 resolves it with opening 1341. The other five trees can ignore the added name, since losing that name can only weaken the adversary relative to those trees. The regular lower bound follows from the earlier three losses.

For the other calendars first consider 4,294,983,684. Even with **all ordinary names** some ordinary opening is compulsory. If at most four vulnerable names are installed then with losses $(1,2,1)$ the adversary can leave a trio containing a designated $j$ after date one. If the second answer uses any vulnerable name remove both others. Otherwise remove the other two leaving just $j$, which must be used third or lost. Fewer stock names only restrict play. The other two clustered calendars allow at most one vulnerable answer, on date two. All three are dominated by the [failed voucher](campaign63_movement.md#a-deadline-on-a-retained-name), which allows any vulnerable on date two or that $j$ on date three, and ordinary addresses throughout. It fails for every $j$ after 5,993 expanded calls each. Thus the stock must contain **five** vulnerable names.

Now the demand-three distance row hitting all of $B$ except 1421 has at least four of its installed hits there. When exactly four, it must receive a fifth outside $B$. Indeed an adversary always removing unasked hits first allows at most **two** distinguishing answers from those four. Even taking one on each of the first two dates leaves none after the second loss event. The original rival histories can split errors to absorb those two. When at least five are installed there already, the row is overpaid by two directly.

Use the [two previous integer price lists](campaign61_movement_outage.md#when-1424-is-present), with [distance row indices](campaign62_movement.md#charging-the-forced-hits). Relative to the old demand of two on $B$ the extra three hits must **also** be charged. These are row prices, so hits on both rows already count against the column cap.

* Without 1424, leaving 19 slots after 1341 and 1425 gives slack $19·360-5920=920$. The two extra charges on the $B$ row and row 1375 sum to $3·234+2·126=954$.
* With 1424, leaving 18 slots gives slack $2584+2·4698=11980$. The corresponding charge including row 1045 is $3·2964+2·1734=12360$.

This excludes every 21-installation at these three calendars, not just the previously selected addresses. It also gives 22 when these four calendars are announced after installation but before the five questions. Arbitrary hidden switches between loss rules were not used.

## Tests between the lines

A temporal rank and a [knot purchase](campaign65_movement_knot.md) both expose a finite instruction with a time-dependent price. The rank comparison predicts that a shortest worst-depth code will let a sale move across unfinished work. It works because **every** rank has the same continuation board. In the reverse test on knots the two answers to the gate carry very different later message sizes. Requiring a common exact prefix price therefore charges for the most expensive descendants, and changing a physical ending can save a bit without changing the feedback dates.

The [unpaired histogram theorem](campaign65_movement_line.md) gives another test of the tree lower bound. Counts and order can suffice to identify an incidence structure. On tree outages, even installing four hits in the relevant distance row is insufficient under clustered losses. The use of a designated name in the lower proof tests whether an anonymous survivor could really serve the next request. The effect reverses for the regular calendar despite identical total losses. In both tests it is essential to preserve multiplicity before comparing prices.

The remaining limits include peak 95 at 132, movement games beyond the specified number of protected comparisons, very fine receipt steps, interleaved positive ranks and the first histogram alone. The [knot](campaign65_movement_knot.md), [height](campaign65_movement_height.md) and [wave](campaign65_waves.md) sections give their own limits.
