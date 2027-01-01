# The exact price of postponing a common charge one more day

[Forecast](campaign64_choicesforecast.md) · [Earlier common bill](campaign63_choicesroute.md) · [Pointwise alerts](campaign61_choicesdispatch.md) · [Physical replay](sixtyfour/choicesstep.py) and [full date charges](../artifacts/campaign64/choicesstep.json)

Keep the transfer from corner 1 to 2 under cap 1,017 and peak 26. Announce a menu containing at least two different horizons, with minimum $h\ge15$. At each horizon allow **at most one edit beyond its minimum length**. Require identical edits and charges through the disclosure date, counting the starting charge too. Even allowing any additional service sum within those limits, the maximum number of common edits is
\[
  \begin{cases}
  h+22&\text{all horizons even},\\
  h+21&\text{some horizon odd}.
  \end{cases}
\]
This gains exactly one edit over LXIII. The exhibited common optimizer costs exactly 26 more in total service than the original length-first bill. With minimum length compulsory, allowing any extra service alone cannot gain this edit.

## The additional edit is a switch

Use [the two admissible releases](campaign60_choicesdispatch.md#the-physical-release-graph). Both retain a full effective G. Between a consecutive incoming and outgoing switch the number $n$ of intervening edits satisfies
\[
   n=k+b,\quad b\ge15,\quad m\ge6,\qquad
                   k+7\le j\le n-8,\quad m\le b-8 .
\]
Here $k$ is the actual horizon, $m$ the final incoming core completion in that stretch and $j$ the next outgoing drop below five. In particular at $m$ or later up to just before $j$ that incoming core stays continuously active. At $j$ all six are critical. They are noncritical while the outgoing gain is at least five and common gains are full.

At least 26 exterior bit edits are required, plus the two switches and $k+15$ middle edits. A change of switch side in this direction requires a new such stretch. Repeated changes of side would more than exhaust the allowance. The total number of bit edits is even by the endpoints. Hence a minimum-length word has two switches, and spending the additional edit forces three. For clarity, at odd $k$ there is no slack over $26+2+k+15$ before taking the extra edit. At even $k$ the minimum length is the next even number. Four switches with the extra edit could ostensibly fit the count only at even $k$, but would give an odd number of bit edits. Thus there are two runs, with the possible extra empty release on one run. A B,B intermediate order is excluded even on saturation, with load 29.

Consequently $b=15$ at odd $k$, and $b\in\{15,16\}$ at even $k$. The stretch starts after $d\ge14$ exterior edits. At most one extra exterior bit date can occur, in the even case $b=15$, besides the additional switch. On a shared prefix of the proposed length $d$ is visible and common. The last incoming switch must precede all six effective core additions, none of which can survive a further release of that arm. Its date is at most 16. The outgoing switch cannot be that early. The outgoing gain stays at least five after the last completion until the defined drop. Both completions are by middle date eight since $m\le b-8$.

## The first differing alert without any minimum-sum assumption

When the shortest client is odd it has $d\le15$ and drops by $h+22$. Any later client drops strictly later on that clock. With every client even the shortest drops by $h+23$, strictly before the next client's earliest drop. Here use $d+b\le31$ even when the spare date is taken outside. Sharing through a distinguishing drop would require the same outgoing gain change at both clients once both incoming cores are complete. This proves the claimed upper bounds in those two cases.

Suppose the shortest horizon is even and a later one $k$ odd. Then $d\le15$ by the odd client. Sharing through $h+22$ would include the entire middle interval up to and including $h+7$. The odd client first drops at $k+7$. On this client **the first critical use of any of the continuously retained incoming cores cannot precede $k+7$**. In fact $m$ is six or seven. At $m-1$ incoming gain is zero and immediate load is 26. At least five of the incoming cores then persist through the drop. A critical use of any core from $m$ onward makes all six critical together, so none can be due by $m-1+k$. If $m=7$ this proves the claim. For $m=6$ there are no leaves yet. The instantaneous twelve common high addresses, six common medium addresses and six outgoing cores already cost 24. Charging the six incoming cores too at $m$ would exceed 26. Thus in either case the first critical use is exactly $k+7$. This also rules out disguising the drop by a temporary loss of common gain.

Now look at the common charge on middle date seven. The even client sees the shared prefix through $h+7$, and therefore **cannot** yet see this incoming use. The odd client sees the longer interval through $k+7$, including the use. It retains all the even client's alerts as well. This contradicts equal charges. Without the extra switch the identical proof reduces all three bounds by one, since $d+b\le30$ and the odd client's $d$ is fourteen.

## The additional invoice

Use [the released neutral construction](campaign63_choicesroute.md#paying-for-the-loose-date-at-the-other-end) unchanged except for splitting the first switch
\[
  (16,343,319)\quad\longmapsto\quad(16,343,148),(16,148,319).
\]
The changed arm is empty throughout. The retained effective addresses are unchanged and both release charges are 26. Inserting that duplicate state may shorten an earlier alert's reach, but all 26 release addresses are continuously present through departure and the first release date is unchanged. Charges after the duplication are simply shifted. The test replays the entire installation including legality of the intermediate name, each bit edit, cap, target, every warning interval and full common bill. This realizes the extra date on every menu. Splitting the second switch instead via $(64,124)$ also costs 26 more on the checked schedules and recovers no extra common date.

There is no finite service bound or single finite completing word independent of the horizon. The length bound itself diverges and **each** middle date charges at least twelve. This is compatible with an online family that keeps inserting neutral pairs until disclosure. It does not make an infinite-delay completion feasible.

In reverse, the [stock prefix test](campaign64_choicesstock.md) can skip many candidate schedules after an irreversible divergence. Here the same move at the same time does not certify matching observations, because the future can force a different bill today. The incoming alert at seven identifies a specific extra condition on a context that proposes to merge these two prefixes.
