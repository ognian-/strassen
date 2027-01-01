# A paid delay has two different marginal prices

[Predictions](sixtyone/choices.md) · [Earlier dispatch lower bounds and geometry](campaign60_choicesdispatch.md) · [Physical replays](sixtyone/choicesdispatch.py) · [All date loads, both orders](../artifacts/campaign61/choicesdispatch.json)

Keep cap 1,017 from corner 1 to 2. Require peak 26, minimize physical edits first and among those minimize total service. A lookahead $h$ requires protection at a date if a presently active address stays active up to a critical use within the next $h$ steps, including the present date. Write $R(h)$ for the LX minimum sum without the peak constraint. At finite integer horizons put
\[
 e=2\max(0,\lceil(h-15)/2\rceil).
\]
**Exactly $58+e$ edits are necessary.** For $h\le15$ the sum is $R(h)$. For $h\ge16$ the exact sum on these shortest peak-feasible paths is
\[
 632+26(31+e)-
 \begin{cases}
  8 &h\text{ odd},\\
 22 &h\text{ even}.
 \end{cases}
\]
Thus two successive increases of the horizon can cost 38 and 14, although every added **edit** at the limiting peak costs at most 26 on its own date. The extra charge includes altered alerts at earlier dates.

| Lookahead | Length | Least sum here | $R(h)$ | Penalty |
|---:|---:|---:|---:|---:|
|15|58|1,430|1,430|0|
|16|60|1,468|1,444|24|
|17|60|1,482|1,454|28|
|18|62|1,520|1,457|63|
|19|62|1,534|1,459|75|
|20|64|1,572|1,461|111|
|21|64|1,586|1,462|124|

After 21 the unconstrained price stays at 1,462. The second switch order through B,B has a release at 29 and is impossible here. True persistence is still impossible. I do not minimize the sum over arbitrarily **longer** peak-feasible paths.

## Where the first and last alerts can be placed

Use the [ten release triples and actual gains](campaign60_choicesdispatch.md#the-physical-release-graph). On saturation only the two G releases have load at most 26. At either release the retained G must have all ten effective addresses present, since a missing single would give gain five at most and force at least 29. Both common names must have their full gain too. A missing gain unit there forces both the retained single leaves and at least one of the common unit-loss addresses in addition to the 26, or makes release infeasible. The five neutrals on each G are a different matter.

Choose consecutive opposite switches. Between them there are $n$ edits and dates $0,\ldots,n$ with both G names installed. Outside there are at least 14 moves at either end, including a switch and thirteen edits clearing or replenishing B. Take the last completion $m$ of the incoming six core addresses before the release at $n$. At $m-1$ incoming gain is zero, so the outgoing effective G must be full and the immediate load is 26. Let $j$ be the first subsequent date when outgoing gain drops below five. At least eight of its effective addresses are then still active since up to the preceding instant at most one single could be gone. All six incoming cores are critical at $j$, continuously active from $m$ on. Consequently
\[
 m\ge6,\qquad j\le n-8,\qquad j-m\ge h .
\]
If no leaf was present at $m$, the load then includes twelve common addresses of loss eight, six of loss three and six outgoing cores. The incoming alert cannot yet be due and $j-m\ge h+1$. If there was a leaf then $m\ge7$. This proves $n\ge h+15$.

A two-switch path has even length by parity of the address changes. More than two switches require an additional exterior step. Thus the least possible total is at least the claimed even number, using also the 58 mandatory edits. On a path of the claimed length, for $h\ge16$ the middle count can only be $n=h+15$ or $n=h+16$. A spare exterior step can be a switch or relocate a neutral edit. A completed extra active-address excursion outside would need two. In particular neither initial nor final section can lose and restore a common effective address. The two exterior bills are at least 364 and 268. For departure the fourteen compulsory dates retain all 26 release addresses as the release fits the horizon. For arrival maximize B gain after every addition, taking core then singles then neutrals as before. Each extra date costs at least twelve.

## A pointwise lower bound inside the release interval

Write $b=n-h$ so $b=15$ or 16. Here $j-h\le b-8$. From $j-h$ through $j$ all six incoming cores have to be protected. The twelve common addresses of loss eight are individually indispensable at every date since the maximum spare gain is seven. The final eight or nine steps after $j$ include at least eight obligatory outgoing removals.

By $n-6$ the outgoing arm has at most six effective addresses and gain at most one. A remaining effective deficit on the incoming G or a common name would leave at most five outgoing addresses and hence zero gain, contradicting peak 26. Thus all six common addresses with loss three are critical at $n-6$. Both incoming paired leaves are critical by $n-5$ since the outgoing gain is then zero.

For $t\ge b-6$ the six common three-loss addresses cannot escape their alert by an interruption. If one were absent before $j$ in this interval, take the last date with any such absence before $j$. At most one can be absent on that last date. Indeed restoration takes one edit and only one spare edit can remain after $j$ if the absence lasts that far. The absence costs at least three gain, making the outgoing core critical, since even with the incoming arm full the allowed excess without the outgoing core is only one. The other five common addresses stay active to their requirement at $n-6$ (a new interruption after $j$ would take two edits). The resulting load is at least $12+6+6+5=29$. There can be no new absence exactly at $j$ because that edit takes place on the outgoing arm. This excludes every outage. The six common addresses must therefore be protected throughout the interval starting at $b-6$. In particular, before $j$ the incoming arm must have gain at least five there, else the outgoing core pushes the load to 30. Both incoming paired leaves are thus present and cannot subsequently be toggled off and back after $j$. From $b-5$ through $n$ the full 26 are compulsory.

The remaining early bounds are as follows.

| $b$ | Dates 0–5 | From date 6 through $b-6$ | Every later date |
|---:|---:|---|---:|
|15|26|24, 24, 24, 24|26|
|16|26|24, 18, 24, 18, 24|26|

Before six the incoming core is incomplete. At six it is either incomplete or has no leaf. At seven and eight the incoming gain is below five, so six outgoing cores are charged along with the twelve indispensable addresses. Add the incoming six as soon as $t\ge b-8$, which at these dates is no later than $j$. At nine the incoming cores alone with the twelve suffice for the 18 lower bound. At $b-6$ add the six common alerts. Summing gives deficits from a constant 26 of eight and 22. For an even horizon using the shorter middle piece saves 26 but gives back 14 in earlier warnings and costs at least twelve for the extra exterior move. This proves the claimed lower bound even then.

## Returning the warning to the installation

Insert $e$ toggles of neutral address 903 immediately before its original removal in the [earlier middle-six word](../artifacts/campaign60/choicesdispatch.json). It still spends no gain. The middle completes the incoming core on date six, adds three leaves, removes an outgoing single, adds the last incoming leaf and performs all neutral edits. At $n-8$ it drops the outgoing gain below five by removing the other single. The next two edits remove the paired leaves, the remaining six the core. Thus incoming core, common and incoming paired alerts begin at $b-8,b-6,b-5$ respectively. Intersect with active addresses and current critical uses to get precisely the table. Both exterior prices are attained. The earlier smaller-horizon witness is unchanged. The archive checks through 25 and selected larger horizons, including 115 and 116, against all physical holdings and actual gap lengths.

For a reverse test move one 903 edit to the very beginning of the 60-edit word, still removing 903 an odd number of times overall. This shortens the middle by one without changing the total or final state. The same test reaches 1,482 with peak 26 at 16 but 1,496 with peak 30 at 17. The early edit costs 26 instead of the relaxed twelve. Thus matching the count of delays and even the final installed addresses misses their decisive position.
