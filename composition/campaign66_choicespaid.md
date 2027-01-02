# The smallest effective cap and two clocks that cannot wait

[Forecast](campaign66_choicesforecast.md) · [Charged dispatch paths](sixtysix/choicesdisclose.py) · [All 72 checks](../artifacts/campaign66/choicesdisclose.json) · [Equal and unequal unadjusted paths](../artifacts/campaign66/choicesheld.json)

## Who forces the first difference?

Take at least two distinct integer horizons $k\ge15$, minimum $h$, under the [same two switches](campaign65_choicestwo.md), peak 26, cap 1,017 and full equality of actions **and charges**. Give each $k$ an allowance of $e_k=0,2,4$ extra changes. Put
\[
             a=\min_k(22-[k\ {\rm odd}]+e_k).
\]
The sharp common length is **$h+a-1$**. In particular with four extra changes it is $h+24$ on mixed menus and $h+25$ on all-even menus. Repairing an effective outage cannot buy another date. The result remains sharp with a heterogeneous invoice cap at least the old horizon optimum plus $12e_k$ on each client. The invoice-free upper bound does not require the separate claim that every length-four supplement must always pay 48.

Use the [last-completion proof](campaign65_choicestwo.md#upper-bound-even-with-effective-interruptions). For client $k$ let $d$ be its first switch, $n=k+b$ the middle length, $m$ the final incoming core completion on the middle clock and $Q_k$ the first absolute incoming critical date from $d+m$ onward. The other switch order still exceeds peak 26. The previous bounds
\[
       d+m+k\le Q_k\le d+n-8\le k+22-[k\ {\rm odd}]+e_k
\]
do not use the invoice. The first uses the full charge at $d+m-1$, with five incoming core positions continuously present thereafter. The second uses the first subsequent outgoing drop and its eight outstanding removals. The last uses the fourteen required arrival edits. In particular $d+m\le26$ even with temporary outages.

Suppose the prefix through $h+a$ is common. If $Q_h$ is in it, compare date $Q_h-h-1$. The longer client has additional incoming alerts there while the shorter one's charges are all witnessed by the shared path. Otherwise choose a client attaining $a$. It must be longer, has completed the incoming core by $a$, and charges that core on $a$ because $Q_k\le k+a$. But the shortest client's last completion is by $26<h+a$ and its core is continuously active from $a$ through $h+a$ in the common path. Hence its last completion is already by $a$, with no critical use from there through $h+a$. All its other charges on $a$ are shared and the incoming ones are extra. This contradiction includes the case where a later, cheaper client forces earlier disclosure.

For attainment let $t=h+a-1$, use the [base word](campaign63_choicesroute.md#paying-for-the-loose-date-at-the-other-end) through its first $34+(t\bmod2)$ edits and insert enough toggles of 903 to reach $t$. Continue on client $k$ with $k-h$ more toggles, replacing the last by 755 if that number is odd. Execute the old suffix after position 35 and install 755 at the very end if $k+a$ is odd. All blocks of 903 have even length. The earlier neutral 755 is active exactly when the terminal addition is not needed. The drop is at $k+a$ and the three alert starts are $a,a+2,a+3$ in absolute dates. As in the preceding construction a two-step neutral delay adds 52 and saves 28 in earlier alerts. Deferring the single neutral to the far end replaces 26 by twelve and restores fourteen in alerts. Thus the active lengths and invoices fit, including at the parity change. For example $h=15$ with four extra dates and $k=17$ with none stops at 35, whereas equal allowances of four permit 39. The actual charges on date 23 are recorded separately.

## One reversed signed precedence

[Term histories](sixtysix/choicesheld.py) · [Changed orders](sixtysix/choicesreversal.py) · [139 replays](../artifacts/campaign66/choicesreversal.json)

Start with the intact 538 paid word. Keep the compulsory opening. On its signed-term order consider every reversal of **one** dependent pair on exactly one shared term with no intervening chain of dependencies. These are precisely the reversals possible in a linear extension without reversing another such relation. From the earlier occurrence scan to the later, retaining the transitive closure of contacts with the earlier one. If the later one meets this closure via an intermediate occurrence the reversal would create a cycle. Otherwise put the untouched intervening letters before the pair and the reachable ones after, reversing the pair. This is one explicit representative per inversion. The verifier counts the actual reversed incidences, then retests the greedy clock, debt, old calls, protected inputs and unsigned aliases.

All 139 representatives fail, 42 involving a fixed-call contact on the shared term. For the other 97 the failure extends to every choice of linear extension on the intact word. On a shared term with no exterior insertion or call, consumption and production must alternate, starting from the actual opening stock. Exchanging two consecutive accesses reverses their required signs. More generally on a deleted subword where just this term order is reversed, the two retained occurrences must originally be an odd distance apart in the term projection. At least one earlier and one later access on the term must be deleted, by the alternating initial and final conditions. The [57 relevant histories](../artifacts/campaign66/choicesheld.json) retain the original signs. This necessary condition is new information for a full cutoff test, but deleting letters or using either exterior label on the same term can invalidate the intact exclusion. The unrestricted 65 question with one reversal remains open, as does optimizing the 42 cases over other extensions.

## The first-version clock has a hard stop

[Strict common replay](sixtysix/choicescommon.py) · [All accepted steps](../artifacts/campaign66/choicescommon.json)

The fixed one-version prices $(3,96,121)/1009$ make the first non-strict update at **604**. The first 603 steps admit 58 full-rank stopping times including 25, after testing strictness and the unit continuation. Every proposed common history retaining these actual fees must stop by 603. Requiring complete repetitions at versions one through five is impossible outright. Periods 3,5,7,10,12 require a common multiple of 420, and at the only admissible multiple 420 there are just two cells, with derivative rows $(0,0,0),(559,559,558),(1,1,2)$. Through six add period 14, and through seven period 17 already makes the least multiple exceed the stop.

For partial last repetitions use the [installed prefix](campaign65_choiceschain.md) through six. Versions one and two share eleven accepted times, starting at **160**. Adding three leaves none. Four through six reach no qualifying time before the first-version stop. This explains why the previous independently stopped positive certificates cannot simply be synchronized. At every update the verifier groups the shifted entries by integer part and transfers the full fee derivative to the unique interior carrier. Repeated positions are folded onto the same column, and every success requires rank modulo 101 equal to the period both before and after the unit continuation. Other second and subsequent entries remain possible. Version ten with a shared partial stopping time is open.
