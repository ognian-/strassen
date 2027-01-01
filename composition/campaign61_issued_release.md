# Can the correction reach an occupied seat?

[Forecast](sixtyone/issued.md#before-reversal-and-corrupted-hints-on-the-complete-releases) · [Earlier games](campaign60_seatcode.md) · [Whole comparison](campaign61_issued.md) · [Perturbed laws](campaign61_issued_warnings.md)

**One corrected prefix can replace five seat changes on the original labels. One physical reversal can replace the last prefix correction after reassignment.** The two bills are counted separately.

## Receiver and tariff

Keep [all 148 games](campaign60_seatcode.md#the-two-decisions), including both tariffs, stock and second-loss information. The sender knows the surcharge mask and sends a prefix. Knowing the game, the receiver installs a base seat. A suffix and possible correction of the prefix then arrive. Only the resulting pair of symbols identifies the policy label. The receiver can replace the seat **once** at an agreed price $\lambda>0$, before service begins. The original service still has to attain the fully informed award. Replacing a seat does not change any original surcharge or service tariff. Sum the auxiliary bill over all games and labels. Multiplying the replacement counts by $\lambda$ gives the price. This measures physical reversals in an ensemble of episodes. It never allows repeated reversals within an episode.

Keep the sixteen original labels. A prefix correction is a change of **symbol** on one such label. A prefix and suffix together must identify it. Each has a private incompatible request, so even the sixteen original full answers need distinct codes. Corrections leave no separately readable report identifying the old prefix. The decision to replace may use the actual occupied seat. Splitting a policy label into several requests with different first prefixes or choosing a different final policy on the basis of an old memory would be a different model.

[Physical tables and checks](sixtyone/issued_seats.py) · [Partition solver](sixtyone/issued_seats.cpp) · [Every attaining code](../artifacts/campaign61/issued_seats.json)

For each label use either all claims the row advertises, or the requests actually assigned by the first-covering rule. Test the latter once with equal row weights and once charging every one of the 2,048 requests. Keep the same feasible sets in the weighted version. For label $i$ and game $g$, let $S_{ig}$ be its allowed seats from the [exact union-of-unraised test](campaign60_seatcode.md#the-compatibility-test). In 124 games the universal seat suffices. The six other columns have multiplicities $1,1,6,6,5,5$ in order. The exact cost of a group $B$ of labels sharing the same first prefix is
\[
 c(B)=\sum_g\min_s\sum_{i\in B}w_i[\,s\notin S_{ig}\,].
\]
A rejected seat must move. Conversely pick a minimizing seat in each game, then after identifying a rejected label change to any of its permitted seats and run the corresponding original policy. In these columns the base seats have codes 1, 2 and 4, for sites 0, 8 and 64.

### First positive prices

* **All claims, equal labels**. The first cost is one on pairs $(0,1),(0,10),(1,7),(7,10)$. There are 25 free pairs.
* **Published assignments, equal labels**. There are 48 free pairs and nine first positive pairs of cost one, including $(0,1)$.
* **Published assignments, equal requests**. The first cost is eight on $(1,14),(10,14),(14,15)$. My predicted pair $(0,1)$ costs 240. Counting requests reverses the ordering.

For pair $(0,1)$ the two all-claim seat words are 242427 and 462577. Intersection is nonempty in every column except the first. There, one requests site 8 and the other 64. One physical decision now has to change although every other component is free to vary. The same test applies to the published pair. This identifies the **actual** single game, the first stock with hidden second loss and the moves tariff.

### Return to the five and six warnings

Use a binary prior with branches labelled 0 and 1 and require a shared instruction. In the first game these two labels require opposite choices on a single component. Return precisely this obstruction to the channels on the [strict-slack A,D pair](campaign61_issued_warnings.md#paying-to-change-one-first-movement). Assign prior 0 to A and 1 to D. These are choices of hidden distribution, not an identification of the original labels with demand symbols. Their five visible masses agree. On A the probability of sending u left is below $2\cdot10^{-9}$, whereas D requires over $.0015$ even with every other early probability optimized separately. Thus for **any** joint implementation, at least $.0015-2\cdot10^{-9}$ of the conditional u decisions have to differ. This is the binary total variation lower bound under a common random seed. A single shared probability plus an arbitrary correction of later reports fails. Six visible labels reveal the a difference and allow the certified common rule. The other control A,B,C on the same slack fiber has all pairs feasible but all three together impossible. Consequently this single-component test predicts a genuine separation on the specified pair, while pairwise detection alone cannot certify larger mergers. Conversely the test of *all* common seats under a prefix is retained in the finite problem even when two rows happen to agree.

## Joint price of prefixes and movement

Each entry gives **prefix writes / paid replacements**. List only nondominated outcomes under these two costs.

| Prefixes by suffix capacity | All claims | Published labels | Published requests |
|---|---|---|---|
| 3 by 6 | 0/21, 1/18 | 0/12, 1/11 | 0/1324 |
| 4 by 4 | 0/19, 1/13, 2/7 | 0/6, 1/1 | 0/408, 1/264 |
| 4 by 5 | 0/13, 1/7 | 0/1 | 0/264 |
| 5 by 4 | 0/5, 2/0 | 0/0 | 0/0 |
| 6 by 3 | 0/6, 1/0 | 0/0 | 0/0 |

For a partition into $k$ first groups and suffix capacity $b$ with $kb\ge16$, the least number of labels rewritten is $\sum_B(|B|-b)_+$. Each excess label must leave and the spare slots of the smaller groups suffice. One may assume all $k$ groups used, since splitting a group cannot increase either cost. The program partitions a subset of remaining labels by choosing a block containing its lowest index. Add the above two bills to the optimal remainder at each exact write count. The first empty choice is forbidden, so no permutations of the groups are needed. All group costs count physical replacements independently of which label fills a spare final slot. In the weighted experiment the code also reports how many requests use its rewritten labels. It still optimizes **label** corrections.

### A control allowing actual requests to move between rows

[Reassignment](sixtyone/issued_flex.py) · [Four-by-four codes](../artifacts/campaign61/issued_flex.json) · [Exclusion with relaxed arrival conditions](sixtyone/issued_removals.py) · [Deletion costs](../artifacts/campaign61/issued_removals.json)

At four by four with unit row weights, [move the sixteen published requests](campaign60_seatcode.md#exactly-what-must-change-in-the-old-code) from 8 to 9 and 15. Use the groups

    0 1 7 10   | 2 3 5 12    | 4 9 11 15 | 6 8 13 14
    2 3 6 8 12 | 0 5 7 14    | 1 10 15   | 4 9 11 13

The first line uses no correction and pays only for label 0 in game 0. In the second line send label 12 to the spare final slot in group three. No seat changes. At least one of these two kinds of correction is indispensable even with arbitrary reassignment by the [LX four-by-four lower bound](campaign60_seatcode.md#why-a-new-code-cannot-save-the-fourth-bit). If only the specified sixteen requests may move, leaving even one on 8 forces its fifth seat to 64. Remove all the other fifteen constraints and ignore every arrival on 9 or 15. Just 83 candidate groups of four can cost at most one. They admit no partition into four with total cost at most one. With one write and zero movement the original four-prefix necessity proof still applies.

### Why even arbitrary reassignment needs sixteen changes

For any row, column and seat compute how many currently assigned requests have to leave. Choose one maximal unraised mask attainable at that seat. Every originally unraised request with bits outside it must depart. Minimize over those maximal masks. Ignore all constraints on where departing requests go. For a group of rows sum this lower bound, minimize over the three seats, then take the maximum over columns. One replacement permits omitting one row from this sum in one of the first two columns only. The other four columns each occur more than once. Even after paying for one occurrence, at least one unaltered instance imposes the full restriction.

Minimizing this bound over groups of four gives only **eight**. With one write instead of a replacement allow groups of three to five with total excess at most one. That gives fourteen, short of the known sixteen. The [sharper test](sixtyone/issued_private.py) disallows departure of any request having only one advertised destination. Price an impossible seat at 17, above the candidate total. At most one replacement and no writes now leave [147 possible groups](../artifacts/campaign61/issued_private.json) through cost sixteen. Repeatedly choose a group containing the least unplaced label, disjoint from all earlier groups, debiting any replacement. The minimum rises to **sixteen**. The first displayed assignment attains it. Thus among assignments to the advertised rows, even allowing **any** request to change its legal row cannot lower that threshold. For one write and no replacement the LX four-prefix argument already forces the same sixteen changes.

## The smallest damaged hint on the test core

[Enumeration](sixtyone/issued_damage.py) · [Failure and deletion witnesses](../artifacts/campaign61/issued_damage.json) · [Return to physical warning menus](campaign61_issued_menus.md#when-two-kinds-of-advice-save-one-letter-separately)

Return to **three** immutable first symbols and no movement, allowing a redesigned code. The receiver knows the game. The sender might learn the first stock or might instead receive a damaged packet certifying membership in a specified set $D$ of games with hidden second loss. All other packet values can name the exact game. The packet specification is public. At the prefix the kind of packet is unknown. Both the first-stock and damaged packet are possible where they overlap. This models alternative announcements about the same game.

With just the first-stock uncertainty, use the [five-letter stock code](campaign60_seatcode.md#the-value-of-knowing-which-fact-will-be-revealed). With just the damaged packet use the five-letter timing code. A single named possible game in the damaged packet adds no restriction to the stock code. In contrast, if both kinds are possible, take
\[
 E=\{0,1,2,3\},\qquad D=\{141,140,5,0,1,133,104,37,36,28\}.
\]
The worst suffix costs **six**, already for these two packet values. The upper bound ignores the announcement. The lower bound keeps real games numbered from zero in stock, hidden/told, moves/names order. Repeated columns collapse to representatives only for testing obligations.

To check necessity, use the 64 possible first-seat triples from LX. In game zero five distinct maximal unraised requests force five labels on the first prefix. Request 167 then eliminates all but the six triples listed in the receipt. For each of these, enumerate assignments of the 24 core requests whose three parts are each coverable by five suffix labels under $E$. In the order of the receipt the surviving counts are 312, 3,822, 1,176, 588, 5,982 and 2,058. A letter's possible sets are the intersections of the maximal allowed sets over all columns for that packet and specified seat. The recursion covers one remaining request by a candidate containing it and deletes the entire candidate. Downward closure justifies this step. No surviving assignment admits five letters also under $D$, even though those letters can be freely renamed and redefined.

This ten-game obstruction is minimal **for that core test**. Deleting any one of the nine members other than 5 from the full fourteen represented hidden columns permits a core assignment. The nine mandatory ones alone also permit one. Hence no smaller set can block by that test. I had expected six extra games beyond $E$. Eight are used here, and all nine mandatory games already require seven outside the first stock. This does not minimize over arbitrary different cores. In the reverse experiment on the 72 loss addresses, erasing one exceptional bit reproduces the one-letter penalty with actual uniquely forced physical lists.
