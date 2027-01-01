# Can two uses share a single purchase?

[Plan](campaign64_plan.md) · [Prediction log](campaign64_movement_predictions.md) · [Checks](../test_composition64_movement.py) · [Six moving intervals](campaign64_movement_strip.md) · [Physical knots](campaign64_movement_rounds.md) · [Unpaired readings and tree losses](campaign64_movement_names.md) · [Displaced spiral](campaign64_waves.md)

## Two dates cannot both be the last free date

[Compulsory order test](sixtyfour/movement_dates.py) · [Both rosters](../artifacts/campaign64/movement_dates.json) · [Ordered costs](campaign61_movement_backwards.md#ledger-without-the-previous-pre-crossing-surcharges) · [The single-slot case](campaign63_movement_mark.md#removing-a-supplier-before-carrying-it-back)

**Peak 96 is sharp through 130 edits** in both versions of the 59 to 78 transfer, on both rosters. Keep the six-write route at 96. This gives another necessary condition on a route of peak 95, still without proving existence at that price.

Use the [nested last contacts](campaign61_movement_backwards.md#last-departure-determines-who-has-to-arrive). The only possible mutable suffix positions for the crossing masks are 79 and 80. The last visits of $F,B,G,H$ and an exit $E$ occur in this strict order. At those visits the masks must introduce respectively $78,211,0,157$ and an owner on the far side. In particular at the last $B$ there is no *earlier* supplier of 211. At that time the later name $G$ may already be present, but only at a **larger date**. Keep the physical suppliers
$$
 F=\{78,147\},\quad B=\{78,84,211\},\quad G=\{0,211\},
 \quad H=\{0,157,184\},\quad E=\{32,157,170\}\ \text{or}\ \{157,191\}.
$$

Consider a tight old bill with both $B,H$ installed at packing and at most one already in the suffix. A packed supplier in that suffix counted as a saved return must stay there to its last visit. If it leaves and reappears the corresponding write was never saved. An early occurrence includes date 78 for this ordering argument. If both additional handoffs are to be free, the only other suppliers of 211 and 157 that can be used after packing are the charged final $G$ and $E$. The singletons would be new payments. A repeated installation of either later name also costs a payment. They cannot be supplied by the purchases of 84,184, or by the change of 208.

1. If $B$ is early, the state just after its first removal must contain $G$. No single write moves the same physical $B$ from one date to another. Without a further payment the same $G$ stays until its last visit. At the intervening last $B$ it must therefore be later, so $G$ occupies **80**.
2. If $B$ is held from packing in the suffix, the previous last $F$ must introduce 78. Thus $B$ is at **80**. When this last $B$ is removed, an earlier $G$ is impossible and there is no later slot. The removing write must install $G$ at 80, or another payment is needed.
3. At the last $G$ the owner 0 is new. A retained late $H$ cannot stand at 79, and 80 is occupied. If instead $H$ was early, it must already have been removed. The same handoff argument forces the charged final exit to be present since that removal. At the subsequent last $H$ it must be later than $H$, so this exit too must occupy **80**. Its occupancy overlaps that of $G$.

Hence at least one handoff requires a new write. The archive enumerates the sixteen position assignments for each possible retention case. It supplies the masks and arithmetical reconciliation with the older bound. The order and continuity arguments supply the necessity.

To see which bills can be tight, take the previous rows indexed by number of doubles $b$, missing residents $m$ and the flag $x$ for $X$ at 78. For $m=2$ the old bound is at least 130. With one double packing requires both names. At most one can be late, since the double is late and $X$ occupies 78 or the other suffix slot. Where the old $u=1$ concession applies, equality also requires a saved suffix installation. If an initial suffix $B$ or $H$ leaves before its last visit, the single free slot cannot also save any other return. With two doubles, reaching 130 already requires the entire discount of three. Missing either $B$ or $H$ would save at most its installation and one private replacement, with no second unit of packing slack. Thus both are early on any remaining equality. At terminal 214 the old 191 replacement, if present, was needed before packing. Neither permitted 208 mask supplies either handoff.

For $m=1$ at 214 the old minimum is already 130. At 170 it is 128. Moving both residents even temporarily adds a singleton and restoration to this last price, **then** the two-date argument applies. With only one mobile suffix slot, both returns at 211 and 157 require new handoffs as in LXIII. The [pre-packing repeat for 211](campaign62_movement_mark.md#the-endpoint-128) applies at a tight 130 because both of these new payments occur after packing. The earlier order test still has no extra late installation to spend before packing, and only $B$ can be supplying 211 at packing. The earlier repeat is therefore distinct even from a later singleton of 211. The minimum surviving bill is at least 131 on every row.

## The second renewal date can stay hidden

[Checkpoint calculation](sixtyfour/movement_dates.py) · [All 156 cases](../artifacts/campaign64/movement_dates.json) · [Original sellers and advice](campaign63_movement_mark.md#initial-advice-and-two-paid-renewals)

At date zero choose the checkpoint with information about the initial failure set alone. If still running at $a$, learn the updated set and choose whether to pay $f$ for a new checkpoint. The next update and replacement option will occur at **some** $a<b≤14$, revealed only on arrival. Use the same one-flip, one-move and reset laws and the same 136 sets, with the old interruption bill $V$. Put
$$
 R_d(F)(S,k)=\max_{T\sim S}\min\big(F(T,k),f+\min_{j≥d}F(T,j)\big).
$$
For each possible second date form
$$
 P_b(S,k)=\max\left(\max_{a≤i<b}V(S,i,k),\,R_b(\max_{i≥b}V_i)(S,k)\right).
$$
The new cost matrix before the initial choice is the pointwise maximum of $\max_{i<a}V_i$ and $R_a(\max_b P_b)$. Moving the maximum over $b$ outside $R_a$ grants earlier notice at $a$. Taking that maximum after optimizing the original advice grants it at date zero. These are different strategy sets.

For all $a=1,\ldots,13$, $f=0,1,7,11$ and three laws the three worst prices coincide in every advice column. The monotonicity explanation in the forecast was too strong. A later update can change both interruption rights and the useful checkpoint range. Here the equality was obtained by the full finite game. For example under a flip with fee seven,

| First date | No bit | One named seller | Arbitrary bit | Full initial set |
|---:|---:|---:|---:|---:|
| 6 | 84 | 84 | 81 | 81 |
| 7 | 84 | 77 | 77 | 77 |
| 8 | 67 | 67 | 67 | 67 |
| 9 | 67 | 65 | 65 | 65 |
| 11 | 73 | 67 | 67 | 65 |

For date six an arbitrary bit selects between checkpoints 2 and 7. A bit restricted to the status of one seller cannot obtain that improvement. Add the separate initial bit price before comparing to the no-advice column. At date eight even the best advice now costs 67, versus 62 when the second update was fixed to eleven. The absence of an extra price for **concealing** an adversarial date does not make the date irrelevant.

## Billing individual rank lengths

[Rank optimizer](sixtyfour/movement_lengths.py) · [Rank trees and policies](../artifacts/campaign64/movement_lengths.json) · [Full-depth control](campaign63_movement.md#choosing-a-common-prefix-to-reduce-paid-notices)

The exact minimum number of bills falls from 2,112,000 to **460,800** among 185,464,547 masks. Retain the single indicated ten, depth 29, all cohort caps, one expensive cohort, mandatory immediate resolution of a positive batch and the seller bit available only after 24 actual questions. Individual ranks can now have different binary lengths. They must be priced on their own path. The earlier 440 clients, 880 baseline, 97 high addresses and 28 storage, T32 failure and separate contracts at 96 and 31 are unchanged.

For $m$ positive possibilities enumerate rank lengths $d_i$ with $0≤d_i≤4$ and $\sum 2^{-d_i}=1$. A full binary tree realizes each sorted list by successive halving. For the lower bound allow waits before the announcement, so a partial tree can have each unary node suppressed and a wait used instead. No useful rank can exceed four since the initial batch test itself costs one of at most five cohort credits. At a board with $b$ questions left, $k$ positives sought, and remaining cohort cap $q$, require every $1+d_i≤\min(q,b)$. The positive cost is
$$
             \sum_{i=1}^{m} C(R,k-1,b-1-d_i).
$$
Here $R$ removes the tested cohort. Add the usual negative price at $b-1$ on the board with that batch removed and one credit paid. Minimize over lengths and batch choices and retain both legal suffixes on a sale.

The previous feasibility exclusion still applies. Any successful variable-length strategy has a positive rank of depth at least $\lceil\log_2m\rceil$. Use its continuation on every rank of the full-depth control, waiting if needed until the seller can be asked. Rank identity changes neither the remaining cohorts nor the seller's possible replies. This applies inductively and preserves the earlier constraint of opening with eight of a nine. As in LXIII, if all positive continuations cost zero, decreasing the size of the batch cannot improve on its negative child. The lower recursion allows waits, yet none occurs in the winning policy.

A shortest-average code works in **every selected action**, including the three-rank profile $(1,2,2)$ when applicable. The two terminal boards requiring purchase are unchanged. Each has 25 remaining addresses with one positive at five questions left. The first test must name at least nine and would overrun a four-credit cohort on its deepest positive rank. Thus every one of the 18,432 arrivals at these boards pays on all 25 possibilities. On the board with two tens, the same earliest-sale argument for a marked ten forces the full fee on a tight path. The worst comparison with the never-advised rule remains $\min(\tau,\max(0,\lambda-2))$ for the [original price convention](campaign62_movement.md#charging-advice-only-on-a-binding-suffix). All 24 physical tapes, including both ten choices and both tie orders, still use 29 questions with no bit. Their stability would miss the strict change in the population price.


## A receipt whose origin can drift once

[Integer lattice check](sixtyfour/movement_charges.py) · [Policies and numerical limits](../artifacts/campaign64/movement_charges.json) · [Disclosure masks](campaign62_movement.md#a-sharper-receipt-criterion-than-a-disclosure-date)

Both the schedule A or B and the initial bin origin $z$ are hidden. The nominal origin lies in a selected interval, and between any two payments it may once be replaced by any other member of the same interval. Report the integer bin $\lfloor(t-z)/h\rfloor$ of the actual fee $t$, retaining upper-bin ties, both blackout rules, posted limits 600 or 570 and true limit 600. Only a paid receipt is informative. Keep the original incurred fees, the same committed fallback, the separate free-notice deadline and all [local ties](campaign61_movement_display.md).

**The exact requirement on life is that at least two of the three immediate prices have disjoint possible bin sets under the two schedules.** Disjointness gives identification after that payment, so the prior winning masks apply. If two price types overlap, grant the third and every other payment as identifying. On the first ambiguous payment choose possible origins giving a common report. On the second do the same, using the single permitted drift if necessary. Each type occurs at most once. On any history reaching an identifying payment the two adversarial histories may separate already. Before that payment the controller's decisions agree on the common reports. This simulates the losing one-type disclosure game. The two hidden schedules need not use the same origin. Each constructed history uses only one schedule with one admissible change. Conditioning the next query on a common receipt cannot defeat this adversary.

In milliseconds set
$$
 I_0=(26.487028,50],\quad I_1=(93.203824,100],\quad I_2=(98.160879,100].
$$
Disjoint sets for a type require some *one* indexed boundary to stay in the corresponding interval for every allowed origin. This follows by comparing the highest possible low-price bin and lowest possible high-price bin. Since $I_2⊂I_1$, the supremum of tolerable interval widths at a chosen step is
$$
 W(h)=\max\left(1.839121,\ \max_{j\in\mathbb Z}|I_1\cap(I_0+jh)|\right).
$$
A closed centered error interval therefore requires radius strictly below $W(h)/2$. Even allowing just one change makes it unsafe to combine different separating masks across phase positions.

| Step | 23 | 49 | 50 | 67 | 100 |
|---:|---:|---:|---:|---:|---:|
| Width | 4.512972 | 5.796176 | 6.796176 | 6.512972 | 1.839121 |

In particular the entire 6.796176 width was attainable at 23 and 49 when each phase was *known*. For hidden phase at 50 the threshold stays 3.398088 for radius. Even a stationary origin can miss both narrow gaps if the allowed width is at least 6.796176 at that step. With a completely unspecified first phase in the fixed fundamental interval $[0,h)$, the only successful positive integer steps through 601 are 1 to 5. At 6, even though a suitably placed interval of width six suffices, that particular interval fails. The numerical test uses exact half-nanoseconds including the immediately preceding bin at an excluded right endpoint. Both concurrency fits still miss the first useful paid receipt under the free deadline even with exact disclosure.

## When the action itself identifies the leaf

[Orders and query prices](sixtyfour/movement_charges.py) · [Action signatures](../artifacts/campaign64/movement_charges.json) · [Physical replay](campaign61_movement_leaf.md#how-far-does-the-rule-transfer) · [Editable recognizer](campaign63_movement.md#a-lower-bound-that-permits-reusing-every-informative-question)

The full service decision is which physical order and repair to run. Retain the same 116,820 tuples, the fixed orders on leaves one, three and four, and all thirteen pilots and both capacity requirements on leaf two. **Removing the old leaf from the output saves nothing.** The installed name of physical gate 50 alone takes values $50,\{63,65\},62,51$ on leaves one through four respectively. Thus every permitted policy already reveals the leaf by this single part of the actual action. There are 42 cross-leaf pairs of full orders and none still collide. This proof assumes the order is committed. A cheaper procedure that only returns two service totals has not implemented the declared physical service.

Every previous lower bound for recognizing the leaf transfers to this earlier observable. Its converse uses the previous optimal script without an extra reading. In particular with unit charge per reached tuple reading and 48 per installation the minimum stays **14,553,976,000** at service vector $(9,189,173,5,135,904)$. The best one-test challenger is 14,553,977,971. The full-depth lower bound and physical rival at reading 26 still give threshold $(3963-f)/5886$ for setup $0≤f≤48$. If the old leaf is requested after installing the order, it costs zero additional input reads. An externally imposed price for transmitting that late report is a separate tariff.

How much could be saved by committing only the **repair reservation** before the full order is needed? The answer is exactly 107,127 early readings. The repair bit is absent just on $41∧16$. Ask 41 everywhere, 16 on its 9,693 yes answers, and defer 34 on the 107,127 remaining tuples. The first stage costs 126,513. For any proposed first question the entire population is charged and each mixed child needs one reading on every tuple there. Over all 66 choices the next lower bound is 157,599 at 16. The displayed script is also jointly optimal whenever a late leaf request is independent with probability $p$. At $p=0$ it meets the early bound. At $p=1$ the original leaf bound is 233,640. The same script meets their linear interpolation. This is a distinction between reserving a worker and actually dispatching the earlier chosen service.

## What survives a late reversal

[Exact comparison counts](sixtyfour/movement_charges.py) · [Corner control](../artifacts/campaign64/movement_charges.json) · [Ordered contact law](campaign63_movement_contact.md#an-exact-scale-when-a-contact-may-be-false)

Use the original independent shifts $|x|,|y|≤d≤1/16$, or the union of the two hidden laws $x=±y$. Keep the price $H(h)$ from the [certified contact rectangle](campaign62_movement_contact.md#all-finite-information-budgets-on-a-pascal-section). The late intervention may keep $x$ or send it to $-x$. The available law after the change is hidden. Up to one contact answer on the complete path may be false. Charge each protected comparison inside the total budget $t$.

**With zero, one or two comparisons after the move, the exact optimum on both models is still $H(d)$ at every total budget.** Take the same prehistory at $(d,d)$ and tell the truth throughout. Both final corners are possible and one lie is still available. Even adaptive binary questions cannot distinguish these two states in two further replies. On the first differing prediction answer on behalf of one corner and on the next difference on behalf of the other. The same argument applies with only one reply. The two-state common transcript forces the one-center bound and the old $c(d)$ attains it. With an already installed list $C$, the sharp value stays
$$
 \max_{c\in C}\min(S(c-d,37.8+d), B(c+d,37.8+d)).
$$
The true installed position and the observed noisy contact are separate. The original two-center list at $d=1/16$ still misses the best single center.

With three protected answers the hidden diagonal problem reaches $U(37.8+d)$ for all $t≥3$ by repeating the single post-move comparison three times. If the lie must occur before the move, a single post-move answer achieves this same result instead. For independent shifts, three protected replies give at least $H(d/2)$ by repetition. The optimum is exactly $H(d/2)$ at $t=3,4$ since the no-change case already has ordered capacity two at both budgets. For more earlier readings this is a bound only.

The [six-component inverse test](campaign64_movement_strip.md) and this comparison both use disjoint sets of *acceptable* answers, with a different lower mechanism for each. Here the demand pair must be separated in the presence of a lie, whereas there 33 different demands cannot share one physical word. Reversing the time of a retained observation can destroy its value without erasing any of the evidence. The two-slot packing and the drift test exhibit the same timing problem with different constraints on replacement.


## Transfers, limits and research omissions

* The [four-block knot optimum](campaign64_movement_rounds.md) required buying two settings together on some histories where merely maximizing admissible next settings was useless. In reverse the [outage game](campaign64_movement_names.md#a-third-outage-of-unknown-date) explains the failure of the first knot forecast. At the point of simplifying the remaining menu one has to show that a distinction has actually been spent. Giving a free match to a history with four units left falsifies the proposed three purchases. On the tree side allowing the third erasure to occur directly after reply two removes the ordinary opening on precisely the tested distance ticket, while preserving the sharp stock of 21.
* The [two unpaired histograms](campaign64_movement_names.md) recover the entire omission system given just which mass is larger. Trying a similar grouping by nineteen price incidences in the tree lower bound admits 126 plausible multisets, none of which have an actual assignment. Requiring a lift *after* pricing cuts the complete exclusion proof below the previous interrupted search. Separately, the digit experiment shows that preserving only a [legal next action](campaign64_movement_strip.md#what-must-a-digit-instrument-report-for-this-action) can require as many calibration messages as inverting the original reading. For actual service the gate name reveals the leaf, whereas reserving the repair worker alone permits a strict saving.
* A common product comparison on the [displaced spiral](campaign64_waves.md) reproduces the angular question about a simultaneous placement. All three pairwise tests succeed while a universal state fails. In reverse the hidden drift of an angular registration can be modeled as a displacement of a physical cut. On an exact choice of seams two and three, no number of fresh repeats helps at one seam, though carrying the changed product restores the missing distinction in one further test. The first calculation in that chapter certifies the signs before transporting the labels. These are deterministic interventions on the named receivers.

Our exact results retain the displayed price and timing conventions. They exclude one more edit budget at peak 95, without proving any finite route at that peak. They preserve the six compulsory Collatz components, both first moves and all their geometric rivals, without optimizing over unrestricted invariant sets or claiming an infinite orbit. The unpaired mass ordering issue and the no-purchase question remain open outside proved and finite cases. The new block lower bounds do not give a six-switch upper construction or price early calibrated adaptive finishes. The failed shortcut and capped *candidate menu* tests are retained explicitly. No call limit interrupted the final grouped price exclusion or the remaining palette-zero search. No new physical core arose, with 174,439 distance roots still open elsewhere. The wave comparison uses the finite forecast and the actual movement rules described there. No statistical inference about zeros, generic dynamics or stronger angular information is claimed.
