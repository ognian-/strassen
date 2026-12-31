# Can a paid intervention restore two different services?

[Forecast](fiftynine/servicecost.md) · [Calculation](fiftynine/servicecost.py) · [Evidence](../artifacts/campaign59/servicecost.json) · [Checks](../test_composition59_servicecost.py)

The [fold](#charging-a-pair-of-hosts-locally) and the [calendar](#paying-for-the-unused-seat) share a useful test. First find a small collection of physical states whose interpretation has to change. Then count writable transitions or replacement dates **inside that collection**. Counting every possible consequence of an edit independently can charge one change twice. Conversely a replacement that would do two jobs in the projected graph can be absent on the date when both are needed. Both tests retain the physical direction of each edge.

## Charging a pair of hosts locally

Take any $r\ge2$ of the 28 two-host root drops in the [positive insertion experiment](campaign56_oneslot.md). Permit the initializer and answers to change. Both possible first letters can repeat, and all 25 contexts have to work on every arrival. **Even with writable destinations on arbitrary letters** the minimum remains
\[
           r-1+\mathbf1_{\text{both partial letters represented}} .
\]
This settles the [remaining mixed case](campaign58_rightsets.md#fold). It uses the actual local answer constraints. An arbitrary abstract labelling of a nine-letter automaton would need its own test.

Use the [tight host lower bound](campaign55_otherorigins.md). Every state has an initializer, carries just one fibre label in that service, and preserves this label on the two phase letters $p=2,q=256$. At each two-host fibre still intact there is a root side $R$, with root and one partial, and a completed side $C$ with the other partial and completion. The partial letter loops at $R$, its opposite goes to $C$, and both loop at $C$. Indeed the allowed full-name groups in order root, first partial, second partial, completion are the singletons and exactly the pairs coded by 3 and 12 or by 5 and 10. A repeated first letter permits testing either next letter while still on the same partial. Thus a partial arrival cannot sit on the wrong side. Completion has only one host there. The reduced fibre after a drop has just one host.

**Local charge.** In any one service every intact selected pair must contain the source of a writable entry. Suppose neither row at $R,C$ is mutable and the label here is $x$. Inspect the service dropping $x$. The arrow from $R$ to $C$ still forces them into a common fibre $y\ne x$ and the two-step phase composite at $C$ still certifies completion there. All nonphase letters present in $x$ loop at $C$, so $x\subseteq y$ as bit sets. Take $t\in y\setminus x$. The old $t$ arrow at $C$ goes to a third state, since it inserted a missing bit. This third state now also hosts completion at $y$.

Only the twelve three-host fibres can have two completed hosts. In each, the only nonsingleton allowed groups are 10 and 12. There must be a singleton root host, and it cannot loop on either phase. Such a loop would serve a root and its partial, including both single-letter continuations by the repeat rule. But the three available states are already exhausted by $C$, the third host and $R$ which has a phase loop. None can be that root. This contradiction works even if every other transition in the automaton is writable. It avoids assuming that an arbitrarily distant test word at $C$ remains immutable.

**Equality.** For $r-1$ paid entries there is exactly one source in every intact selected pair, and every source is in such a pair in every service. If a paid source ever serves as $C$, it has an immutable incoming arrow from its partner $R$. In every other service that partner must remain in the same pair and must still be the root because it has a fixed outward phase arrow. Hence the paid source always serves as $C$ and has a constant partial type. Any other paid source always serves as $R$ and one fixed phase arrow determines its type by whether it loops. The type counts therefore cannot change when varying the drop, which excludes mixed equality.

The [phase construction](campaign58_rightsets.md#fold) gives attainment. Arrange the selected roots in order of type and delete the one requested. Only one position can change type across the deletion choices. The checker rebuilds all 28 services under repeated first letters. The 221 common rows never enter a movable side. Starting at the completed bottom in those rows, the forward and reverse orders of the required nonphase insertions reach the requested completion along edge-disjoint routes for all 120 labels needing at least two insertions. For one insertion both orders coincide. The bottom is already present. The lower proof needed a different argument because other installations could move some of these edges.

## Paying for the unused seat

For both rosters in the [59 to 78 transfer](campaign56_firstvacancy.md), peak 96 stays sharp at every allowance **six through 115**. The three steps below raise the floor for peak 95 to 113, 115 and finally 116. Public coverage may even lapse in the lower argument. The [six-edit construction](campaign56_latepacking.md) maintains it.

Keep the ordered transfer charges and the [four further payments](campaign58_movement.md#where-another-late-backup-is-compulsory). The only paths still relevant at 112 end with $211,0,157,170$. The arriving connections at 0 include the joining edge $\{0,211\}$ and the original $\{0,157,184\}$ at 32. The two original dates 31 and 32 both have to be displaced. Their other owners 89 and 184 already occur in the first-replacement charges. The fresh mask $\{32,157,170\}$ can pay for the last section of the chain. Here 32 inside braces denotes an owner.

Look immediately before 208 first becomes late. The crossing $X=\{22,208\}$ must serve 22 and must have another occurrence of 22 later. Slots 81 and 82 are isolated. At least one of slots 79 and 80 **currently** lacks its original resident. Otherwise this later occurrence is impossible. The 83-owner packing has two possible doubles $O,J$. If both are present the crossing and the two doubles occupy all three late slots. If only one is present then every slot except the crossing and the double must hold one packed owner.

* If 80 is displaced now, its exclusive 214 needs the original installed elsewhere, the singleton, $\{26,132,214\}$ or $\{140,214\}$. An original moved off its address is an extra payment. In the chain ending at 170 no selected first replacement uses either fresh mask. An edge meeting 214 cannot be an earlier chain step because 214 is itself an original late owner. If such a step were used to move toward that terminal side, its least first late time would be zero, contradicting the selected endpoint 170.
* Otherwise 79 is displaced now. Its exclusive 170 needs the original installed elsewhere, the singleton, or $\{32,157,170\}$. With both doubles this fresh mask has no late address. With one double it contains **no** packed owner, so it cannot be present anywhere. In particular any earlier use of that mask as a joining edge cannot now supply 170. Even if present early with both doubles, its early installation requires a separate payment.

These writes are distinct from the original charges for restoring displaced addresses and supplying 87 and 112, and from the extra payments on the $208$ through $211$ section. To see the separation in the tight case with just one displaced date and $O$ alone, subtract this write first. The remaining three extra charges would still have to pay the two post-crossing replacements of 155 and 166 and the earlier backup at 78 or 147. None of the suppliers of 170 and 214 serves 22, 45, 78, 84, 147, 155, 166 or 211. Thus the same two-slot [contradiction](campaign58_movement.md#where-another-late-backup-is-compulsory) still applies. The certificate checks the mask lists against both rosters and the chosen exclusive sets, and records the bounds by path. The path ending at 214 does not receive this argument automatically.

### A second interruption on the other side

The preceding 113 is an intermediate bound. There are two further costs exposed by looking **both ways in time** at the full packing. For a terminal 170 the two arguments below raise the LVIII surcharge of four to at least **seven**. For 214 keep the previous bound. This gives a first possible improvement to peak 95 at **115** on both rosters.

First suppose just one double is present at the chosen instant. Each date in $\{79,80\}$ missing its original now costs **two** additional writes, on top of the original LVIII count. Recall that LVIII already paid the restoration at each displaced date and its first singleton of 87 or 112.

1. If its original is at a different address, pay that installation. The exclusive owner 87 or 112 lies in the packing and hence has only the original as supplier now. Its previously paid singleton cannot have persisted. To remove the original from this other address before returning it to its own, another singleton has to be installed. The original is unique, each edit acts at one address, and every other supplier of this exclusive owner is a singleton. This gives the second payment.
2. If the original is absent completely, 79 is impossible since neither alternative supplier of 170 meets the packing. For 80, the supplier of 214 must use the packed owner 132 or 140. Pay this supplier as above. Every original containing the packed owner must now be absent. At least one such original exists on a date outside the already charged restorations and outside 59 and 78. Pay its eventual restoration. The [checks on both rosters](../test_composition59_servicecost.py) test all shortened paths ending at 170 and both possibilities for this additional displaced owner.

These payments are distinct if both dates are missing their originals. In that case the four suffice. If there is a sole double and only one date missing its original, $X$ must currently occupy 78, preceding that double. With both doubles present there are at least six surcharges already, two for the second displacement, one for the late $J$, and at least three for supplying the four exclusive owners after the crossing. In this case too $X$ must occupy 78.

Finally suppose $X$ occupies 78. A tempting shortcut would say that the only predecessor of 208 on the far side is the original $Y=\{114,208\}$ at date 19. The [full incidence check](../test_composition59_servicecost.py) rejects this. There is also the fresh $Y'=\{62,114,208\}$. This makes it necessary to follow **one more** compulsory step of the actual transfer.

Here the far side is the complement of the [44 owners](campaign56_latepacking.md) containing 22, with the two isolated owners also omitted. The only bridge is $X$. Hence the first owner on this far side to become late must be 208. The owner losing its last earlier occurrence must already have been covered late by a mask then introducing an owner on the near side.

Every shortened chain includes $69,114,208,22$ in this order. A joining mask entering 114 cannot contain 208, whose first late time is smaller than that of 114. Thus this edge uses $Z=\{69,114\}$. The edge leaving 114 uses $V$ equal to $Y$ or $Y'$. It must select 208 by the minimum rule since 208 is the first owner on this side ever to be late. The charged late occurrence of $V$ is present immediately before 114 first becomes late, and the charged late $Z$ is installed still later since it has to introduce 114 with 69 still early.

Assume that no further payment to supply 208 is needed through this installation of $Z$. Any such payment would be separate. No mask containing 208 meets the selected $C$ and the joining edges paying for 208 are $X$ and $V$ only. The early supplier of 114 without 208 is a different write. On the other side the LVIII possible extra supply of 22 in the two-slot argument was needed **before** the crossing. An early final restoration of the original 19 could not precede the late $Z$, since it would prevent 114 from being introduced there.

At the crossing there is no late mask on this side other than $X$ and 208 alone on this side becomes late. Until the new $V$ is installed, no other owner on this side can become late. Indeed the first such transition would require a late mask introducing a previous late owner on this side, or another crossing. The previous late owner could only be 208. This requires another supplier of 208. In particular 62 and 114 are both still early at installation of $V$. Hence $V$ must introduce 208. With $X$ at 78, $V$ can do this only by replacing it right there. Removing $V$ to permit $Z$ to introduce 114 at or after 78 requires new coverage of 208. This contradiction proves the extra payment even with the three-owner alternative.

The archived list of path prices records the intermediate 113 calculation. The second step uses the full masks checked separately, including the additional backups at original dates 39 and 50 and both routes through 114.

### A repeated owner outside every shortened path

The packing forces an intervention away from either side of the apparent transfer. With a sole double immediately before the crossing, **every** packed owner occurs once. Packed owner 185 originally occurs at both dates
\[
                        60:\{62,185\},\qquad 61:\{33,144,185\}.
\]
One of these two must lose its original and pay a restoration. Neither date occurs among the earlier charged restorations on **any** of the eight shortened paths. Neither restoration supplies 208 or any of the charged backups on the terminal side. Even if the three-owner alternative covers 62, restoring 60 or 61 still requires its own separate write. This gives at least eight surcharges on the terminal-170 paths in the sole-double case.

The inspection identifies the missing original exactly. For each of $144,117,198,211,172$ the only supplier meeting the packing is the original from date $61,66,68,75,54$ respectively. In the sole-double case all five masks must therefore be present somewhere at this instant. This excludes the original from 60 by uniqueness of 185. Likewise the original from 65 must already be absent since it shares packed owner 207 with the one from 66. The latter displacement already had its own charge.

With both doubles at the crossing all three movable late positions are occupied by $X,O,J$. As above there are at least six surcharges. Moreover owners 170 and 214 must now each be supplied **early**, in distinct masks. Neither supplier can be a final restoration at its own address since the original addresses are both late. Neither is a charged first replacement in $C$ or serves any of the four exclusive owners of the doubles. Neither is the previously charged **late** edge to 170. They therefore give two more writes even without charging the separate payment on 208.

The [repeat check](../test_composition59_secondstart.py) reads the original positions on both rosters. For 170 add eight to the [ordered first-replacement bound](campaign56_firstvacancy.md) of 108 or 109. For 214 the previous four already suffice above 112 or 113. Thus **116** is the first remaining possibility for peak 95. This is a lower bound. No path at that allowance is asserted.

## Time of the advice error

Keep the [13 workloads](campaign56_causalcode.md), three advice bits, at most eight consultations and the eleven cuts 6 through 16. The exact efficient frontier of the two maximum duplicate bills **conditional on the target being 11 and 18** is
\[
                        (122,389),\qquad (114,444).
\]
The global worst remains the [forced 444](campaign58_rightsets.md#execution). Thus the least maximum across the two named targets is 389. One can give up eight units at 11 to save a full 55-unit question at 18.

Use counts $m_w$ of advice centres and $L_w=2m_w+\sum_{v\sim w}m_v$ including the three Hamming neighbours. The two dates lacking a cut, 17 and 18, require disjoint radius-one balls. Normalize their words to 0 and 7. Every possible receipt has a late candidate. By the [causal question formula](campaign56_causalcode.md#recover-a-decision-in-time), $L_w\le9$ is necessary and sufficient. The checker enumerates all multisets of words on the eleven remaining dates. Only 104 pass.

At a receipt of date 18 the duplicate bill is $4+55(L_w-1)$ in the worst case, with a possible trivial singleton exception that cannot maximize here. At a spent receipt the earlier candidates each need one or two negatives according as they are spent or clean. At a clean receipt the adversary can spend the error on the final required negative at the last earlier candidate. This forces an additional consultation there. The bound is attained by always asking about the first candidate until only one remains. Maximizing over the four receipts of 18 gives 389 on four multisets and 444 on the other hundred. All four improving multisets have a single 7. Moving the first omission earlier would force every subsequent date to have the centre of 18, excluding that improvement even if advice were refitted. With fixed advice either exhibited optimum additionally fails at **every** relocated omission. The archive lists the colliding receipt for each date.

For 11 choose the multiset $p$ on the first five dates and its own word $t$ among remaining assignments. Let $K_w$ be the same weighted load formula on $p$. There is always a later rival. At a spent receipt $w$ the earlier questions cost $55K_w$. One true reading at 11 can be reused. A later clean candidate requires one more positive reading, costing eight. At the clean receipt $t$ with $K_t>0$ the adversary spends its error on the last earlier vote as above. The extra 55 dominates at most two repeats at 11. An earlier erroneous positive can add at most one earlier question, since all other survivors then spend the error. With $K_t=0$, a false negative at 11 forces a repeat, and a later clean candidate forces a second repeat. Thus the raw bill to add to four is the maximum of
\[
  55K_w+8[m_w>p_w]\quad(w\sim t),\qquad
  \begin{cases}
  55(K_t+1)&K_t>0,\\
  8(1+[m_t>1])&K_t=0 .
  \end{cases}
\]
Taking every submultiset of the indicated size and every available $t$ is sufficient, since no order within either side enters the formula. The two witnesses in date order are
\[
 (0,1,1,3,5,6,2,2,4,5,6,0,7),\qquad
 (2,5,6,6,6,1,0,0,1,3,7,0,7).
\]
Every damaged reply and advice branch is replayed on these words.

**Permanent inversion.** Replace the transient reply error by an inversion of all answers at one cut, still sharing one error with advice. The exact minimum width is five. Identical centres fail as [before](campaign58_rightsets.md#execution). Adjacent centres also fail. At the earlier action one case reaches the other's centre by an advice error, the other inverts the entire distinguishing cut. Earlier answers can coincide. A binary cube of dimension four has independent sets of size at most eight by a coordinate matching. At five use thirteen different even words, assigning 0 and 15 to the two omissions. Every even receipt identifies the target without questions. Every odd one has spent the fault and requires at most four truthful comparisons. The proof uses a single shared fault. An independently damaged advice word **and** an inverted cut define a different game.

### Independent inversion and hardening the installed cuts

The [address neighbourhoods](campaign59_shiftcaps.md#when-the-message-itself-can-lose-a-bit) lead to an exact extension. Keep all thirteen dates and the same eleven installed cuts. Allow a damaged advice bit **plus** an independent permanent inversion at one unprotected cut. The designer may harden selected installed cuts before assigning advice. Charge one unit per hardened cut and count consultations separately. The following two minima are attained **together**.

| Advice bits | Fewest hardened cuts | Fewest worst-case consultations |
|---:|---:|---:|
| 3 | 11 | 6 |
| 4 | 11 | 4 |
| 5 | 9 | 2 |
| 6 | 5 | 1 |
| 7 | 0 | 0 |

Two or fewer bits are impossible even with all eleven cuts protected, since the omitted dates 17 and 18 need disjoint radius-one balls. Thus independent inversion without hardening raises the minimum width from five to seven.

For any pair of dates with intersecting advice balls, the earlier date requires a hardened cut. Otherwise the adverse receipts and all replies can agree until the earlier decision closes. The adversary only needs to invert that date's cut in one history, regardless of repeats. Conversely, if this condition holds the earlier candidates of every received list can be tested truthfully in order. With $m$ candidates at a receipt the last one forces $m-1$ questions. Missing an earlier candidate's own comparison would leave no test distinguishing it in time. No list convention or sharing of advice can beat the mean load bound
\[
                \lceil 13(n+1)/2^n\rceil-1
\]
on the number of questions at width $n$.

All dates without a hardened cut, including 17 and 18, therefore form a distance-three code. At three bits it has at most two words. At four bits even three words would require nine total pairwise differences while each coordinate supplies at most two. At widths five and six append parity, raising minimum distance to four. For $r$ codewords count differences to obtain $4\binom r2\le(n+1)r^2/4$, giving $r\le4,8$ respectively. This proves the hardware lower bounds.

Harden an initial segment of the dates of the displayed length. Each of the following assignments ends in the required distance-three code and meets the mean load bound.

* At three bits take two of each word and remove one occurrence each of 0, 7 and 1. Every ball loses at least one entry. Reserve 0 and 7 for the last two dates.
* At four take thirteen distinct words including the final 0 and 15.
* At five take thirteen distinct words with even parity on the first three bits. Each ball in the full five-cube contains exactly three words of that parity, by flipping one of the first three bits when parity is odd or retaining the word or flipping one of the last two when it is even. Place $00000,11010,10101,01111$ last.
* At six evaluate the eight binary linear forms on the first six nonzero three-bit vectors in numerical order. Two distinct forms differ on at least three. Prepend a second copy of the first five words.
* At seven take thirteen words from the kernel of the binary matrix with columns all seven nonzero triples. The kernel has dimension four and no nonzero vector of weight one or two.

The [direct replay](../test_composition59_secondstart.py) checks every possible receipt, actual date and inverted cut against each construction. The price counts protected cut positions, independently of any monetary rate for installing one. Every controller respects eight consultations. The previous conditional bills concern the original shared error.

## Which early address matters?

Keep the [153 client pairs](campaign56_clientmenus.md), all five domains, the separate two-bit answer price and every count partition. A late selector already has the saved bin and the loss. Compare withholding the client until final decoding with giving the selector the pair too. Entries are minimum numbers of first prescriptions. A dash means some pair is impossible regardless of the number installed.

| Site | One failure, withheld / known | Two, withheld / known | Three, withheld / known |
|---|---|---|---|
| None | 4 / 3 | – | – |
| 0, 2, 3, 4, 5, 8 | 4 / 3 | – | – |
| 1 | 4 / 3 | 4 / 4 | – |
| 6 | 1 / 1 | 1 / 1 | 3 / 2 |
| 7 | 3 / 3 | 3 / 3 | 3 / 3 |
| 9 | 4 / 2 | – | – |

For example, at two losses site 4 misses only the pair $(22,135)$ while 5 misses only $(48,135)$. At three losses protection chosen by client **before** the first read allows a common first read 887. Save whether its count is at least four. Protect 6 except on the exceptional $(137,172)$, who may protect 0. The words of successful clients with sites 6 and 0 are respectively 1,572,863 and 2,064,384 in [lexicographic active-client order](../artifacts/campaign59/servicecost.json). They cover all 21 obligations. No single site suffices with one prescription, even under joint dispatch. This early selection requires two site choices, hence one bit between installed alternatives. In the original four-bit site-address format there are still two different physical installations.

For the proof use the [physical count predicate](fiftyeight/_rightsets_clients.py) on all active and inactive games. For each permissible second command represent its answers by a set of client pairs and separately by all subsets of the six games served together. Union over surviving commands, intersect over loss patterns and intersect over saved branches. For a one-bit branch an unprotected client family must have successful singleton choices in at least $h+1$ domains, since exactly any $h$ can fail. The null and protected commands can survive every loss. The two endpoint splits are tested directly. Only after these operations may a simultaneous set of games turn back into all its covered pairs. This recovers every old maximal game set independently. Minimize the menu count by covering the first uncovered pair recursively. The archive gives every maximal joint word, the uncovered obligations if any, and a covering construction with the count bins. Even allowing every site in the same library leaves the cost in **distinct pairs of prescription and site** at two with joint dispatch and three without it at horizon three. The common first read saves distinct count hardware. It does not erase the site instruction.

## A price at the first event

Keep the [joint stationary count](campaign58_rightsets.md#steering) and the [physical stoppable account](campaign56_swapsafe.md). The opening is five per schedule. Grant a reliable callback just before processing the first actual event of a retained record. At that point the account can retire the pair, or pay a fee $f$ for renewal and increase its credit by $x$. A retired record always takes a full scan. An active record still accepts exactly zero or one edits, even with one lost register update. A swap and its inverse still count twice. No external tick number, edit address, number of writes at resumption or notice of which update failed is supplied.

**The first tick cannot finance its own full validation under the old credit rule.** With opening five, unit copy price and unit query fee, four remain. The callback cannot yet tell one event from a later inverse. If renewing, four attempts must still be secured. The withheld debit rule also requires the quote outside this lock. The least gross increase is therefore $x=1+f$ at unit tariff. For any posted upper query price $q$ replace one by $q$. An earlier effective counter update or a balance exposed on resumption would be a different instrument. In particular with $x=0$ no nonnegative renewal price works for the one-edit service.

The panel records the alternative that pays for an interruption and retires the record when the full quote cannot be secured. An uninterrupted quiet record is validated if credit covers the quote. Compare charges $f=0,\ldots,4$ with the original no-callback policy. On the first acquired record all 144 schedules of each tape actually trigger the event. The forecast of quiet use fails. With either tariff all seven callback profiles have terminal excess $144(1+f)$ and zero successes. The baselines, in order, cost 432, 720, 720, 720, 624, 678 and 432. Thus a three-unit interruption beats the baseline on the two unequal streams and loses on stride one. The number of retired records that could have supplied a correct one-edit answer is 144, 0, 0, 0, 48, 21 and 144. Retirement does not constitute a successful validation.

For the other action, pay **one** and add two units of nonrefundable credit only on this first callback. Every unit-tariff account now agrees from that point onward with the old opening-six account, since the initial pair has already been bought. The [direct check](../test_composition59_servicecost.py) runs the seven schedules from five, debits the callback and includes all subsequent automatic copies. On stride one the 14,688 successful validations give excess $-29,664$ after the callback fee, and the post-service balance from the first intervention onward stays at least five. On stride five no validations succeed and the excess is 1,008. The latter exceeds the old credit on every schedule. This is a priced extension of the account with explicit extra funds. It would be invalid as a loan repayable at every stop. Stopping before the event incurs no callback fee.

## Refusing a checkpoint or protecting its name

Revisit the [16-option service](campaign58_movement.md#the-second-interruption) with a single name guaranteed in advance against two refusals. Unconditional service forces protection of 14 or 15, since only these survive as possibilities on the last branch. At any earlier response date the worst attainable minimum is the lesser of the third ordered cost and the protected cost. The adversary can remove any two cheaper unprotected options. At 14 use the protected cost. The [complete table](../artifacts/campaign59/servicecost.json) includes the maximizing date, selected name and cost for each start.

| Right | Best cost | One best initial choice |
|---|---:|---:|
| No loss | 63 | 4 |
| One refusal | 64 | 4 |
| Two refusals with a compulsory survivor | 84 | 6 |
| Protect 14 against two refusals | 74 | 5 |
| Protect 15 against two refusals | 84 | 6 |

Against the promise that some final option survives, paying to secure 14 is worth ten units, and securing 15 has zero value. Against unrestricted two refusals each gives a finite bound where the unprotected problem is impossible. The same distinction explains why a successful choice of reserve site in the client game cannot be charged simply as another loss report.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

A guard concentrated at the **source** of an action is the common feature here. In the fold proof, guarding all transitions at one pair of hosts fixes the existence of that pair even when distant memories are rewritten. In the owner transfer, a late backup cannot simultaneously play a previously credited role when the packing is tight. Return this criterion to execution by protecting the inaccessible stop dates. It predicts that a fixed missing cut moved earlier will expose a collision against one of the late balls. The complete receipt lists confirm every such collision. In the other direction the calendar suggests charging each host locally even when the most obvious downstream test is no longer available. This yielded the unrestricted mixed-bank lower bound.

The 116-edit case at peak 95, the cheapest commands at every mixed site tariff and a replenishable credit facility with partial repayment remain open. The grouped client prices count early prescriptions and do not infer a total message cost for every separate late-channel convention. The temporary launch under a colliding panel name ended before execution. The restored panel and its forecast use the unique name [servicecost](fiftynine/servicecost.md).
