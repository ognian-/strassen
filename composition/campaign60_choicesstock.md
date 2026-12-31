# Word 538 · An address lost a step before the last signal

[Advance predictions](sixty/choices.md) · [Interior reading](sixty/choicesstops.py) · [All 34 shortest returns](../artifacts/campaign60/choicesstops.json) · [Signed actions](fiftyfour/_signed.py) · [Two simultaneous obligations](#two-outstanding-signed-labels) · [Unrestricted entrances](#the-first-payment-at-the-fifth-call)

Keep the compulsory first auxiliary opening, the sixteen fixed calls with greedy progress, exact inventory, signed operands, projection to unsigned columns, the date and the multiset of midpoint loans. A successful complete itinerary must end at the actual 31-term inventory with empty debt and **each signed pair balanced**. It pays one unit per auxiliary join, including the first. A payment closes the physical loan on its result but can split that result on another pair. A label means the unordered pair of signed operands and the result they determine. An exterior label uses at least one signed term outside the 129 old ones $S$.

## Measuring a repayment, once

Reach an actual slot of the [65-join program](fiftysix/_paid538.json). Slot $j$ is just before auxiliary action $j$, counted from zero. Insert a physically reversible loop on [the 630 labels](campaign59_loops.md), with unchanged fixed date and no exterior midpoint loan. Keep the aggregate serial rule from that experiment. Until both the result and operand totals of the active exterior term settle no other exterior term may be used. At the physical return, supply a single bit if needed to choose a successful suffix. The bit must be read from one interior stock at a precommitted time.

When two such loops end with different signed pair balances, **no common suffix can work**, even with free extra actions. Conversely the reverse of a loop followed by the regular suffix works for every return with that balance. Thus pricing a sufficient reading is a concrete decision problem.

Ask for the shortest return with nonzero exterior ledger at each of the three large anchors. The [LIX physical edge table](../artifacts/campaign59/loops.json) includes all edges back toward the root from distance through twelve. Each auxiliary step changes the loan count by one, so adjacent distances have different parity and differ by exactly one. Every arc here has its legal inverse. Enumerate nonbacktracking half-walks to depth five and match two at a common vertex. No shortest nonzero loop can contain an immediate retrace. For each match with exterior residual, also replay the original program with this return and its inverse in place.

| Anchor | Fixed date | Half-walks at five | Shortest returns | Nonzero ledger choices | Live term after 3 or 7 | Live term after 4 or 6 |
|---:|---:|---:|---:|---:|---:|---:|
|30|5|340|12|2|775963|775955|
|44|6|1,224|12|2|772635|772627|
|76|8|1,613|10|2|770331|770323|

All shortest lengths are **ten**. Each return spends five joins, then undoing it spends another five. At each anchor exactly two ledger vectors occur, opposite in sign, also opposite on the exterior. The predicted extra ambiguity of the old coordinates failed on this population. The sign of the smaller nonzero exterior label suffices to tell the two cases apart. Looking for the first exterior payment instead would miss both signs at 44, where it can be on a label cancelled by the end.

* At times 3, 4, 6 and 7 one bit suffices. Read whether the indicated term is live. At 3 and 7 the whole debt multiset would also suffice.
* At time 5 **all returns at that anchor show the same physical state**. Debt alone also fails at 4 and 6.
* At every other time, including 8 and 9, some pair at the same physical state still requires opposite suffix corrections.

The last possible read is therefore time seven, with a gap in the middle. If an unknown time can be reflected from $t$ to $10-t$, reversal keeps exactly the observed state and flips the required answer. And with two successive loops a single chosen snapshot cannot recover the sum of orientations. Vary only the loop outside that reading. With $m$ loops at a known anchor there are $m+1$ possible corrections, but every loop needs at least one read on any exact adaptive execution supplied only successive physical snapshots. An unobserved loop could be reversed without changing a previous or later observation. One bit at time four of each loop and an accumulator for the current number of positive returns attain this. The terminal message alone would cost $\lceil\log_2(m+1)\rceil$ bits.

### Does the calibration travel across the three anchors?

Drop the middle address from the term in the table. Use packed coordinates of the [signed dictionary](fiftyfour/_signed.py) starting at zero. The first column of probes has positive sign and coordinates $(27,b,47)$, the second $(19,b,47)$, with $b=46,20,2$ respectively.

Ask a **single Boolean** question about the live set, using any middle coordinate. At time four the presence of a positive $(19,*,47)$ tells exactly that the smaller exterior label has positive residual. At time six negate the answer. This works even if the anchor is disclosed only afterwards. A physical implementation restricted to literal named lookups would have to provide the OR operation or pay for the lookups. The same test with 27 at time three or seven fails. Even OR over just the three marked addresses fails at 30, where both signs can have a positive term. This is a loss of the last opportunity on that probe, by **one step**. Compare [506](campaign60_choicesgates.md), where forgetting which of two dates was read preserves the separation on the repeated debt.

## A six-action obstruction and its geometry

At other reachable physical stocks **six** is sharp. Consider any loop with no fixed advance. Loan restoration forces equal result multisets on joins and payments. Restoring inventory then forces equal input multisets too. Cancel common labels. If any remain, pair red joins with blue payments by result. Two decompositions of the same result sharing even one input are identical by cancellation. Match the input occurrences by value between colors. These matches give a bipartite graph of degree two on each side, with the result diagonal forbidden and no repeated edge. A repeated edge would identify two entire operand pairs. This already requires three pairs.

At equality the graph is the alternating hexagon. Write $x_{ij}$ for the occurrence shared by red pair $i$ and blue pair $j$ with $i\ne j$. The result equations become
\[
           x_{12}-x_{21}=x_{23}-x_{32}=x_{31}-x_{13}\ne0
\]
in the additive group of signed tensors. Each indexed term represents its actual tensor. Equality of signed pure tensors here identifies their normalized signed terms. This is a displaced matching of three pairs. The geometry is necessary. It does not by itself supply an ordering of legal column operations.

For example, start at 44 and take the stem $177,286,-102$ in the [ordered dictionary](fiftyseven/outwalk.py). Either execute
\[
       -67,\quad 99,\quad -591,\quad 585,\quad -101,\quad279
\]
or take the inverse. Return on the inverse stem. Both six-action cores return to the same physical state. Exactly two exterior balances remain, on 585 and 591. The live test on 770075 distinguishes the orientations after one, two, four or five steps of the core. Even the whole physical state fails halfway. The [table](../artifacts/campaign60/choicesstops.json) includes three stem lengths 7, 3 and 3, both orientations and the literal restoration checks. Two exterior obligations suffice in these witnesses.

With only **one** exterior label outstanding, even over arbitrary signed operands, the exterior ledger is zero on physical return from an old anchor. Indeed any nonzero exterior label must affect at least one aggregate exterior input or result, both of which are forced by the inventory and debt. An old ambiguity remains. At slot 1 the six steps $-135,211,-309,140,-214,305$ and their inverse give a realized pair. This distinguishes which information is needed for an exact repair from the amount of freedom needed to save even one join.


## Sending the choice of two actual payments

[Fresh splits, reverse replay and prices](sixty/choicesstock.py) · [Surviving orders](../artifacts/campaign60/choicesstock.json) · [One-label control](campaign59_anypair.md)

Return to the old paid slot 18, at fixed date two. Keep the two owed results 852281 and 3280697. Make both payments by splitting each result into two entirely fresh operands, outside
\[
        B=S\cup\{\text{initial, protected and fixed terms}\}.
\]
Then restore both old loans by rejoining those operands on the same labels, resume the 130 original actions and end with all balances settled. Both payment orders and both restoration orders are allowed.

There are 39 choices for each payment. All 156 fresh signed terms are distinct. One pair of payments shares an unsigned column and cannot coexist. The other **1,520** work in all four orders. In each trial the fixed call still lacks an input, all columns remain legal, every restoration sees the required operands and none of them is borrowed, required or protected. The inserted block preserves inventory, debt, date and all signed counts. The price is now 67 joins. Conversely, in the old program the reverse replay undoes every one of the 130 actions and each intervening fixed call, comparing the original stock before each action. No equality just of final multisets is used.

Suppose a message must let the customer name the two restoring joins for this installed detour. The customer cannot inspect stock except at the single purchased stop. Distinct choices require distinct replies. **Without a stock read** a joint table takes 11 bits, separate tables $6+6$. Each name really occurs with every partner except possibly one. A look only at physical debts sees neither choice. Reading the fresh names after one payment leaves 38 or 39 possibilities and needs a further six bits in the worst case. After two payments those names identify both joins. After the first restoration they identify only the surviving one. Thus for the complete pair the second stop is both necessary and sufficient on this menu. For the last outstanding join alone the third stop remains useful. At four both have disappeared. An audit also asking for both orders needs two more bits at the middle stop, where none of the four orders can be inferred. Even a free quote of the total cost is useless here. Compare the physically selected [one-bit quote on 506](campaign60_choicesgates.md).

## Two outstanding signed labels

[Graphs](sixty/choicesstock.cpp) · [First uses](sixty/choicesstock.py) · [One shared hidden position](sixty/choiceslinked.py) · [Linked test](../artifacts/campaign60/choiceslinked.json) · [Prior serial proofs](campaign59_serial.md)

The restriction is now on the **number of exterior labels with nonzero signed count**. An active term may occur in multiple labels. Require at most two on every prefix. Keep the original signed dictionary and permit a newly chosen payment before its corresponding join. Repeated actions count with multiplicity. There is no bound on how many different exterior labels are used over the whole word.

First keep the old 630-label alphabet and name every term exactly. Add to the physical state two signed registers giving the exterior labels and their nonzero counts. Enumerate every legal action, update the corresponding count, remove zero registers and advance all compulsory fixed calls. A disjoint version forbids a second label using the same exterior term as the first. The comparison with a common term matters because several signed balances can be present at one term even when that term appears physically settled.

### Arbitrary new operands

To scale beyond 630, name every term of $B$ and hide all others. $B$ has 158 terms. With all exterior counts settled, all live terms are in $B$ and all loans in $S$, by the [physical count identities](campaign59_loops.md#which-part-of-the-ledger-is-physical). Therefore the next label starts with two unprotected visible operands or a payment on $S$. There are **5,591** exterior candidates in the [original enumeration](fiftynine/anypair.py), plus 310 old labels.

For two disjoint exterior supports the second begins in the same catalogue. Any hidden term now present is used by the first label and cannot be shared. Any debt outside $S$ also belongs to the first. For the graph also allowing overlap in visible $B\setminus S$, a possible complication would be a debt there when the second label starts. The only possible opening on unprotected $B$ with such a result is
\[
                     71454+2162974\longrightarrow2164254
\]
where the numbers designate terms. None of the three is initial. No other first-use candidate touches them. In the fixed calls the result is produced on call 14, split on 15 and the first operand required on 16. The displayed opening can never occur since 71454 would be required immediately. This argument concerns a **first** label. If a later linked action creates a visible debt, its exact updates remain in the physical state.

When only one label uses a given hidden term, the term is present just when that label is outstanding. A hidden result is a debt, while a hidden operand is a free term. The signs in those cases are positive and negative respectively. The signed magnitude is one by physical occupancy. This follows also by counting all increments at the term, whose nominal count is zero. Keep the following information per label.

* Retain the unordered input positions and the result, with blanks only outside $B$.
* Retain exactly the mask of fixed calls whose output columns meet the hidden columns. Greedy progress cannot ignore this hazard. A forced call may otherwise wrongly bypass the date of the next legal action.
* Record the set of visible signed terms whose columns the hidden positions would forbid. Within a group with identical visible positions and mask one may replace this set by a **subset**. This weakens visible collision tests but does not force any additional fixed call, since its output mask was preserved.

One obtains 628 classes. When two different labels have the same class their two registers can still coexist. The disjoint relaxation omits collisions between hidden columns of distinct labels and can thus give a negative certificate only. Retaining column collisions against other visible actions is essential for the strength of the calculation. An exploratory version omitting even these collisions except at fixed outputs gave a shortest price 137, a reduced graph with 622,410 vertices and an unfinished list at 4,000,001 entries. That was inconclusive.

### When the second uses a hidden term of the first

Let $r$ be shared and hidden. It cannot be created twice on the same column at the second opening. A result of the first is owed, so it can only serve as the result of a payment. A free operand revealed by the first can only serve as input to a join. Thus $r$ has **the same role** in the two labels, and their opening signs are opposite. A hidden result permits all its other splittings. A hidden operand permits a pairing with any eligible visible term. The two hidden operands of the first would determine that same first label if combined, and an output landing on the other live hidden term would be blocked. Hence there is exactly one shared hidden position. All second candidates can be enumerated on the concrete first label before forgetting it.

Choose the initial signs as orientations of parent and child. Let $a,b$ count the net number of uses in these orientations. While both are active
\[
                      \mathbf 1_{r\ {\rm live}}=a-b .
\]
This stays zero or one and neither sign can change without hitting zero. In particular **the parent cannot settle before the child**. The first label present at the onset of a new overlap can always be treated as an ordinary singleton from the original catalogue. This follows inductively. A second label with no shared hidden position already belongs to that catalogue. A linked second label cannot be left as a singleton. The same reasoning applies to a new child immediately after release of a previous one.

Keep the child positions, signs, the indication for each label whether it also has an unshared hidden term, and the two masks and collision sets for the common term absent and present. An unshared hidden term still forces its signed magnitude to be one. Otherwise enumerate all counts consistent with $a-b$. No third exterior letter can enter until one settles. At release forget the child and relax to the original parent class. In particular a different concrete representative could be selected at the next child. This is safe because every genuine trajectory has the option of keeping its old representative. Since each physical state update, greedy mask, debt update and action on visible terms survives the projection, a negative answer still excludes every actual itinerary under the two-label rule.

### Price and split

Use the graph through 128 actions, including the first compulsory join. A word with at most 64 joins and full balance must fit that limit. Even if a projected state was reached earlier by an invalid relaxed path, its earliest depth still leaves at least as much room for every true suffix. A true suffix has at least one payment per visible loan. Keep the exact two signed registers in the 630-label trials. In the enlarged trials identify all exterior **price and balance** coordinates with 311 after building the physical graph. Registers controlling legality are kept as above.

Apply [the bank inequalities](fiftyseven/_bank.hpp) first with costs one, then $2-z_i$ for joining and $2+z_i$ for paying on label $i$, with the [previous signed tariff](campaign59_anypair.md#excluding-all-cheaper-walks) adjusted to $-5,-8$ on 142 and 259. A balanced path spends at most 128 then 256. The tests compute arrival and departure bounds with at least 128 passes, enough even for signed prices on every path of the trial length. Drop over-budget arcs and labels without an opposite and repeat. Recompute the final suffix bounds, verifying every surviving edge inequality. The [two lists](fiftyseven/_bankcut.cpp) go forward at most 70 and backward at most 58. A shorter complete path can split at the end if necessary. A true path must match at a common vertex with cancelling deviations from twice the lengths and cancelling additive residues of the signed counts. Collisions can only weaken this test. Within a common vertex, deviation and residue keep the shortest record, which can only lower the bill.

The ceilings are 2,200,000 vertices in the first graph, strictly fewer than 30,000 in the reduced graph, and four million records per list.


| Signed candidates and overlap | Reached vertices | Arcs | Two live labels | Vertices after both cuts | Arcs after cuts | Forward and reverse records | Matches |
|---|---:|---:|---:|---:|---:|---:|---:|
| 630 disjoint | 214,025 | 767,308 | 90,401 | 7,741 | 27,337 | 307,334 and 457,779 | 0 |
| All disjoint, projected | 448,144 | 1,701,022 | 258,736 | 16,572 | 61,039 | 413,727 and 689,883 | 0 |

In both cases the unsigned shortest length is 48 and the bank floor is 248 against 256 allowed. In neither case is that scalar bound conclusive. The empty intersection is conclusive. **The minimum is 65 with arbitrary signed operands and two simultaneously unsettled exterior labels on disjoint exterior supports.** The reverse program above provides the common upper bound. Even in the projected graph the 258,736 double states include 220,790 with both counts negative, 36,462 mixed, and 1,484 with both positive. The test did not require a physical opening first.

Dropping disjointness on just the old 630 candidates hit the vertex limit at depth 67. There were 2,200,001 vertices, 1,988,955 next in processing order and 8,300,548 arcs. The larger trial considers 23,631 concrete ordered contacts with a common hidden term, retained as 8,855 descriptions. In this trial too the ceiling intervenes, at depth 66 with 2,200,001 vertices, processing index 2,003,008 and 8,329,422 arcs. Neither capped result closes 64. One physical obstruction to a saving can be derived independently of the size limit.

### Any useful hidden overlap has to interact

In a shortest balanced solution with at most two nonzero exterior labels, consider a linked child from its first appearance through its release. On that interval the net parent change is zero, since immediately before and immediately after, the child is zero and the sole parent's hidden position is present. The net child change is zero too. Let $C$ be the set of all unsigned columns touched by either letter. A **necessary** condition for this interval is at least one of the following.

1. An old action during the interval touches $C$.
2. A fixed call crossed or tested anywhere from the start through release, including a stalled call, touches $C$.

Indeed if neither holds, delete every parent and child action in that interval. Live terms and debts off $C$ do not change relative to the old and fixed actions. Every permission concerning a next fixed call is unchanged, including the missing-input, forbidden-operand and output-column rules. Greedy progress takes the same calls, and at the end even the stock and balances on $C$ agree. The registers are no larger in number than before. This would strictly shorten a balanced word at fixed endpoints. This deletion uses the inventory law with no additional bound on the number of hidden names in storage. If peak live storage were also capped one would have to check the intervening peak after deletion.

In the 630 catalogue the only exterior term already in $B$ is 2164243. For each of the other 92 possible exterior terms, split its labels by role. There are just 72 ordered pairs of distinct labels sharing the term as a result and 596 as an input, obtained by summing $r(r-1)$ over the separate role counts. Thus **any** beating word with at most two labels on this alphabet has to overlap on 2164243 or use one of those 668 ordered contacts in a genuinely interacting interval. Ordering by role alone would lose the distinction between an active repair and a deletable episode. A next test is to retain a bit for whether the first contact in such an interval has occurred and prune its unproductive releases before the bank test.


## The first payment at the fifth call

[Unrestricted first arrivals](sixty/choicesbound.cpp) · [Control and suffix price](sixty/choicesbound.py) · [Each individual bound](../artifacts/campaign60/choicesbound.json) · [33 without restrictions](campaign59_freecut.md)

Remove the two-label condition. For this section a join costs $1+z_i$, a payment $1-z_i$ with the different, [897-entry tariff](fiftyfive/_returns538.json) used in LIX and zero for unlisted pairs. All costs are nonnegative. They total exactly twice the number of joins on a fully balanced itinerary.

Stop at the first state with at least five fixed calls completed, retaining the whole inventory and loan multiset. The unrestricted closure up to that stop has 138,192 physical states including **103** possible entrances, all with exactly five calls complete. Solve for the minimum tariff charge $d$ to each entrance. Also keep shortest physical length and minimum sum of length and charge. The shortest physical prefix of length 21 has charge at least 42 and thus every one of its steps costs two.

Next charge the journey to the first execution of call six. For each entrance run a shortest nonnegative walk, sharing bit sets on equal states at equal prices but retaining suffix costs for each entrance. Whenever the same state recurs for that entrance a higher price cannot help, because we dropped accumulated signed balances for this lower bound. Keep zero-price moves even at the last layer. If the enumeration ends partway through a price, report a lower bound of one above the last completely processed price for each unresolved entrance.

The LIX reverse [price table](../artifacts/campaign59/freecut.json) reaches date six first at seven. This applies even to trajectories where progress would have skipped that date. In elementary steps they still pass a state just after call six. The reverse search explicitly includes the free fixed inverses. Thus if $D$ lower bounds the combined price through this call, a complete itinerary via that entrance needs
\[
                        J\ \ge\ \left\lceil(D+7)/2\right\rceil
\]
joins, as well as the separate unconditional floor 33. A positive computed price is exact only for the corresponding physical problem, which has relaxed signed balances.


### What the next charge rules out

| $d$ | Entrances | $D$ through six at the joint cutoff |
|---:|---:|---|
| 42 | 6 | at least 48 |
| 44 | 11 | at least 50 |
| 46 | 42 | at least 52 |
| 49 | 1 | 55 |
| 50 | 14 | 56 once and at least 60 on the other thirteen |
| 52 | 13 | ten at 55, one at 57, two at least 60 |
| 54 | 16 | one at 57, fourteen at 58, one at least 60 |

All 59 cheaper entrances paid at least six more. That trial finished the extra-cost layer five and stopped during six at 300,001 visits. For the other 44 entrances the common cut at total 59 closed after 234,928 visits. Sixteen require at least 60 including the sixth call. The attempted move of their joint cut to 61 stopped at 450,001 visits during 60. Thus at **sixteen** of the 103 possible entrances even 33 joins fail, since $60+7>66$. This is conditional. Others could still admit 33. Chronology matters already below this cut. Some entrances priced 52 need only three more, whereas every entrance at 46 needs at least six.

The real 65-join program passes entrance 119073 on auxiliary step count 30 with charge 52. It reaches the sixth call on step count 44 at 69. The physical entrance itself can be reached in 28 actions. Continuing to the sixth call can cost only five additional units in the relaxed experiment. The same schedule still pays 130 when followed to full balance.

### Inventory and date leave three different debts

[Debt test](sixty/choicesdebt.cpp) · [Literal path checks](sixty/choicesdebt.py) · [Reachable layers](../artifacts/campaign60/choicesdebt.json)

Among the 103 first arrivals just one live inventory repeats. From the paid live set at step 30 remove 2871097 and 2873145, and put back 2869817. This identifies the inventory, without asserting an intervening operation is legal. It occurs with three different single debts. Their entrance tariffs are 44, 52 and 54, and their shortest prefix lengths 23, 31 and 35. Each has a shortest physical prefix attaining the best tariff too, since the separate minimum of length plus tariff equals their sum.

A debt of 3282608 is currently visible and can be paid immediately in [45 ways](../test_composition60_choicesproofs.py), including the split to 1185418 and 3282562. The other possibilities, 2868793 and 2871097, are both absent from the live stock. This is a genuine distinction before any question of a suffix's total signed balance. All three obligation amounts are one. Sending the **obligation name** on this disclosed set of entrances takes three alternatives. Sending just immediate payability takes two. A single price quote at its *minimum* would identify the entrance, but a price at an arbitrary prefix need not be that minimum. Since identical actions change the debt multiset by identical increments, no two of the three can use the same complete suffix to empty debt. We do not assume there is a successful suffix on each of them.


### The more expensive entrance actually releases sooner

Keep the same signed actions and zero-price moves. Stop immediately after passing the sixth fixed call, including any consecutive free calls. For the two absent debts this is a finite **exact** minimum through the next release. For the complete itinerary we only have lower bounds.

| Entrance | Debt | Entry price | Further price to six | Combined | Conditional join floor from this cut |
|---:|---|---:|---:|---:|---:|
| 63739 | 3282608 | 44 | at least 7 | at least 51 | 29 |
| 132356 | 2868793 | 52 | 14 | 66 | **37** |
| 137714 | 2871097 | 54 | 8 | 62 | **35** |
| 119073, paid control | none | 52 | 5 | 57 | 32 |

Apply the unrestricted 33 floor as well in every row. Each new single-source pass settles states in increasing integer price, closing all zero moves before moving to the next layer. The 10,000-visit pilot reached the first full eight-unit lower bound at 137714. With 100,000 visits available at each absent debt both searches finish. The 40,000-visit test at 63739 stops in layer seven with 141,051 discovered states. The paid control needs only 1,592 visits before its first qualifying arrival. The [archive](../artifacts/campaign60/choicesdebt.json) contains the actual optimizing paths, and an independent Python inventory replay checks their columns, debt, tariff and greedy progression.

Between the absent alternatives, **eight is also the first price at which a continuation distinguishes legal actions**. The first eight whole layers, at prices zero through seven, expand respectively $1,1,42,14,589,40,1540,212$ states on either side. Through those layers neither possible debt name is ever live. The guards use a debt only on a live term, so by induction the available histories agree through the end of price seven. This proves equality of all such continuations independently of equality of layer counts.

At price eight take the following common word. Each row joins the first two operands to its midpoint and pays by splitting it on the last pair.

| First | Second | Midpoint | Returned | Returned |
|---:|---:|---:|---:|---:|
|722451|2672147|2868755|772627|2867219|
|772627|2869817|772635|772251|2872603|
|771611|2872603|771995|770331|2871323|
|772251|2871323|773915|773907|2871097|

After this identical eight-action word the live set and date still agree. Now pay on 2871097, producing 770361 and 2867257. This has **zero additional tariff** and forces call six. The move is illegal when the debt was 2868793. Even allowing every possible different opening from the original entrance, that second customer needs fourteen. Thus pricing only entry selects the *wrong* winner, and the decision separates on a move that costs zero under the tariff. A physical implementation still performs the split. Compare the [interior 506 quote](campaign60_choicesgates.md), where losing the same one-bit distinction changes the paid tariff itself.

A useful next step is to determine whether the two individually optimal releases can share even their last payment before the differing question. Keep the 37 and 35 conditional floors distinct from the **unrestricted 33–65** interval. Raising the latter still requires handling the other entrances, at every allowed charge and with the resulting signed balances.
