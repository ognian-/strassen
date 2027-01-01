# Two physical bit changes buy two dates for 24 service units

[Prediction](campaign65_choicesforecast.md) · [Earlier schedule](campaign63_choicesroute.md) · [Different extra-switch contract](campaign64_choicesstep.md) · [Two toggles](sixtyfive/choicestwo.py) and [physical traces](../artifacts/campaign65/choicestwo.json)

Keep the cap 1,017, peak 26, corner 1 to 2, two switches and horizons $k\ge15$. Let $B(k)$ be the [shortest-path invoice](campaign61_choicesdispatch.md). Allow up to two extra bit changes beyond the optimum length and at most $\Delta\ge0$ extra service over $B(k)$, for each client. Require common paid prefixes, including the initial charge. For any menu with at least two distinct horizons, minimum $h$, the maximum number of common edits is
\[
              h+20+[\text{all even}]+2[\Delta\ge24].
\]
The two additional changes must come together by bit parity. A third switch has its own effect at price 26 in LXIV and is not one of those bit changes. **Any** path with exactly the two extra bits needs the additional 24. A neutral installation after the last switch is sometimes essential to attaining the common prefix without changing the early charges.

## Upper bound even with effective interruptions

On the [actual release graph](campaign60_choicesdispatch.md#the-physical-release-graph) only the G,G order survives peak 26. The alternative reaches 29. Write $d$ for edits through the first switch, and $n=k+b$ for edits strictly between switches. At either end at least fourteen exterior moves are needed. With two extra bits put $a=23$ on odd horizons and $24$ on even ones. Then
\[
 d\ge14,\qquad 15\le b\le a-6,\qquad d+b\le a+8 .
\]
Use the [last completion argument](campaign61_choicesdispatch.md#where-the-first-and-last-alerts-can-be-placed). On the middle clock $0,\ldots,n$ the incoming six core addresses are continuously active from $m\ge6$ through the end. On $m-1$ that core is incomplete, five addresses are already active and the instantaneous bill is 26. At the first later outgoing drop below five, $j\le n-8$, the incoming core is critical. Write $q$ for its first critical date from $m$ onward. This allows temporary deficits elsewhere to force an **earlier** critical use. Peak requires $q\ge m+k$. Therefore
\[
 m\le b-8,\quad j\ge k+7,\qquad Q=d+q\le k+a .
\]
The bound on $j$ uses the date-six bill if $m=6$, as before.

If a longer client shared edits through $Q_h$ of the shortest, compare the charges on date $t=Q_h-h-1$. All alerts due then for $h$ are witnessed by the common edits. At least five incoming addresses have been active continuously from $t$, with no critical use from $t$ through $Q_h-1$, even when $t=d+m-1$. The longer client has these extra alerts. Thus no such prefix exists. This proves the claimed upper bound except when the shortest horizon is even and some later horizon odd.

In that case to share $h+23$ we must have $Q_h=h+24$, hence $t=23$. The longer odd horizon $k$ has $d+m\le23$ and $Q_k\le k+23$. All incoming cores therefore persist from 23 to this requirement. Every shorter-horizon alert on 23 is witnessed by common actions through $h+23$, yet these incoming requirements are additional. Again the charges differ. Removing both extra bits reduces both values of $a$ by two and gives the original bound by the identical argument.

## The marginal invoice

Extend the [pointwise estimates](campaign61_choicesdispatch.md#a-pointwise-lower-bound-inside-the-release-interval) to $b=17,18$. The middle has $n+1$ charged dates. Each of its first six and all dates after $b-6$ cost 26. The intervening lower bounds are

| $b$ | Dates 6 through $b-6$ | Deficit from constant 26 |
|---:|---|---:|
|15|24,24,24,24|8|
|16|24,18,24,18,24|22|
|17|24,18,18,18,18,24|36|
|18|24,18,18,12,18,18,24|50|

Here are details controlling the new slack.

* Twelve high common addresses are always necessary. At date six either the incoming core is incomplete or there are no incoming leaves. At seven and eight the incoming gain is still below five, so outgoing cores are charged. Incomplete incoming forces 26. From $b-8$ to $j$ charge the incoming cores by anticipation. From $j$ onward the release at $n$ itself fits the horizon.
* At $n-6$ outgoing gain is at most one. A remaining effective deficit on any retained arm would also use up one of the six edits before release, leaving that outgoing gain zero and violating peak or feasibility. Thus all common three-loss addresses are required at $n-6$, and the incoming pair is required by $n-5$.
* If any common three-loss address were absent between $b-6$ and $n-6$, take the last date of any such absence. Exactly one is absent, since the next edit restores all. Both core groups are critical by the lost three, with the other five common addresses continuously present to $n-6$. Both core groups must be complete because one G alone supplies at most six against a requirement of eight. This gives at least $12+6+6+5=29$. There can be no later such absence either. Thus six common charges are due from $b-6$.
* Between $b-6$ and $j$ the incoming gain must be at least five. Otherwise six outgoing cores would be required on top of the twenty-four. At $j$ only an outgoing address changes. After this drop there are at most three edits beyond eight compulsory outgoing deletions. Interrupting and restoring an incoming paired leaf would use two. While that leaf is missing the incoming gain is at most four, and the same peak argument forces outgoing gain back to five, requiring another addition and later removal. This exceeds the slack. Thus both paired leaves are protected from $b-5$.

Arrival costs at least 268 plus twelve per extra date. Take the first occurrence of each B count. The maximal gain order in LX dominates any actual restoration. A critical retained address even at that maximal gain and full retained stock cannot be absent or become dispensable at lower gain. Each remaining date still costs twelve.

Departure costs at least 364 plus twelve per extra date. If there is no interruption, all 26 release addresses are due throughout except possibly date zero when $d=k+1$. Then there are at least two extra dates. Otherwise at most one effective release address can be interrupted, since $d\le17$ and this costs two spare bits. It must return by $d-2$ at the latest. An empty B before the final restoration would leave the effective release deficient already. From date one through $d-1$ the release is within the horizon, so at most $d-3\le14$ individual charges can escape there. Even allowing another fourteen saved on the starting date, $14(d-14)\ge28$ covers both discounts. These sums count the two release dates **inside** the middle.

Increasing $b$ by one adds 26 less fourteen in the table, exactly the twelve required by an extra exterior date. Summation gives $B(k)+24$ at length plus two, in every distribution of the extra edits.

## Put the parity charge in the suffix

Use the [LXIII construction](campaign63_choicesroute.md#paying-for-the-loose-date-at-the-other-end) with two more neutral toggles of 903 just before disclosure. In a mixed menu keep the same rule for 755. On even clients its last installation is **after** arrival, on odd clients it is already present before the drop. The effective dates before the middle delay are unchanged. The drop, the last six outgoing removals and the paired requirements move two steps later. Thus alerts start at $b-8,b-6,b-5$ respectively, attaining the displayed charges with $b=17$ in the mixed family or $17,18$ on the separate parity families. The two toggles add no gain. The common prefix through the extra two edits agrees in all charges. The verifier checks the actual word, terminal addresses, legal changes, peak and each bill at both parities, including neighbors and separated horizons.

Replacing the inserted neutral pair instead by two consecutive changes on **any** of the six common three-loss addresses after edit 34 on the base path costs 1,539 and reaches peak 31 at horizon 15. Thus an extra pair cannot be treated simply as free writing space. Conversely, as in the [odd-distance construction](campaign64_horizons_delay.md#one-suffix-bit-can-suffice), an unpaid parity difference in the common prefix may already be settled by a suffix entry. Here shifting 755 to arrival pays twelve instead of an extra early 26, offset by fourteen in alerts. A single physical change cannot be billed at both ends.
