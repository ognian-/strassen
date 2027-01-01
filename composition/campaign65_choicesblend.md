# Letting the first reply decide whether two fits must be shared

[Prediction](campaign65_choicesforecast.md) · [Earlier four-way test](campaign64_choicesguard.md) · [Fit](sixtyfive/choicesblend.py) and [all paid branches](../artifacts/campaign65/choicesblend.json)

Keep both orientations, both external orders and the same five bins per clade. The first pilot address must be chosen without knowing which of the four panels is in force. Its single answer, including a blank, now selects the **fit**, the order of the two instruments in every bin, and the optional second question in the other clade. Only the choice of action index can depend on that second answer. No question can be silently dropped on a blank. The external protocol can be used to realize its previously installed local fit but never as a selector input.

Charge $\lambda\ge0$ per installed collection of action fits at the batch level. One collection includes the two instrument orders. A common model takes one, the separate models take two and the installation permitting a first-answer choice takes three. Training bills already include every actual pilot. Minimize the maximum of the four training bills, then sum for ties, fixing each policy before opening the holdouts. The exact [four-dimensional recursion](campaign64_choicesguard.md#exact-selection) applies by taking a union of four choices of fit and order at a fixed first reply, before combining the different replies.

| Permitted service | Separate only | Common only | First reply can select |
|---|---:|---:|---:|
|No pilot|1563|1604| |
|Exactly one|1587|1602|1584|
|First compulsory, second optional|1583|1599|1581|

In the last column the first clade by itself gives 1,585 with either pilot convention. The second clade wins overall. Its decisive reply is **a blank** at position 15 of the full zero-based tape. With a nonblank, exchange the two instruments and use the local fit. Choose action 10 on zero, 3 on negative and 5 on positive. With a blank, retain the original instrument order and the common fit. If stopping choose action 7. Otherwise pay for position 4 in the first clade, choosing 7 on positive, 8 on negative and 0 on blank. The projected branches are checked against the actual training records, and any unseen continuation defaults to action zero.

Thus with a compulsory first pilot and optional second, the three prices to compare are
\[
           1581+3\lambda,\qquad1583+2\lambda,\qquad1599+\lambda.
\]
The mixed policy wins below 2. At 2 move to separate fits, then at 16 to common fits, with ties at those endpoints. For exactly one pilot the two thresholds are 3 and 15. When pilots can also be declined the entire mixed region disappears. Use separate fits without a pilot through $\lambda=36$ and the common fit with the optional second pilot thereafter. These thresholds price the specified collections, excluding partial purchase of selected actions.

At the compulsory first pilot the mixed winner costs **570** and **156** on the worst held and exceptional panels. These equal the corresponding figures for the separate winner. When the second is forbidden the figures become **568** and **156**. The first-clade mixed rule gives **688** and **158**. The first-answer gain is therefore a real training reduction, with no strict improvement on either holdout in the main comparison.

This is a reverse test for [when a common choice replaces the observation](campaign64_choiceslast.md). On the same data a policy that can ask about installation but must first buy a pilot has a strict advantage over both fixed choices. Once the buyer can refuse the pilot before disclosure, that information no longer reduces the minimax bill. The physical observation has identical cost and content in the two games.
