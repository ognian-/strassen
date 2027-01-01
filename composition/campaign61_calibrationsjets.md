# Changing two survivors and changing two decisions

[Predictions](sixtyone/calibrations.md) · [Earlier cap and purchase controls](campaign60_calibrationsjets.md) · [Calculation](sixtyone/calibrationsjets.py) · [Exact masks and receipts](../artifacts/campaign61/calibrationsjets.json) · [Independent checks](../test_composition61_calibrationsmoves.py)

## An extra parity hidden by the two individual promises

Keep both withdrawals, all integer inverse and physical role tests of the [earlier address game](campaign59_addressjets.md). Declare **two prefix positions** before choosing the primary bits. After any zero, one or two withdrawals, each new budget may demand that those surviving positions both change from the last reply. Consecutive budgets differ. Extra bit changes are allowed within the cap. A plan always flipping the required survivors serves demands on any subset too. A new arbitrary pair at every date is a stronger requirement and already fails by the earlier hidden singleton result.

At full cap, for each withdrawal project every budget's admissible replies onto the remaining named positions. An initial word works indefinitely iff **it and its complement belong to every such projection**, restricted to the surviving coordinates. A first demand forces the complement, two demands ending on the same budget force the original pattern. Conversely either projection can be filled from the physical list, alternating forever. This proof includes the empty projection on zero surviving names. It applies to any declared subset size and at least two budgets. A different cap can make the cost of the other bits decisive.

For smaller caps use the LX backward recurrence on the same four budgets. In the predecessor of an admissible set require a single legal reply with one on every required position of the XOR and at most the cap many ones in all, after dropping withdrawn coordinates. Start from the physical lists. After one update this prices two dates and at convergence it prices indefinite continuation. Intersect the permitted initial masks across withdrawals. These are counts of prefix and pair choices, with indices internal to the ordered prefix.

| Prefix family | Pairs tested | Viable once by increasing edit cap | Viable twice or indefinitely |
|---|---:|---|---|
|Direct|444|0, 0, 306, 306|0, 0, 0, 0|
|Single supplier|204|0, 60, 172|0, 0, 14|
|Best in both|18|0, 16|0, 0|

The entire masks agree for two dates and for eternity, including at the smaller caps. At each cap, the surviving pairs are exactly the pairs with two individually indefinite promises from some common installation. My expectation of losing a pair or paying more edits was too strong. A sharper obstruction is visible **within** the fourteen successful purchases. Every one uses the first two positions. Each singleton by itself works from all eight initial patterns. Joint change works from exactly indices $1,2,5,6$ in low-bit-first numbering. Thus the functional equation on the initial declarations is $x_0+x_1=1\bmod 2$. For instance on $(19,28,30)$ the individually unconstrained choices $000$ and $110$ both fail. This coincidence of two-date and infinite masks at small caps is experimental, unlike the general full-cap argument.

## A third whole permutation has two values

Use the [same two catalogues](campaign60_calibrationsjets.md) and the $7\times7$ ordinary [overlap table](../artifacts/campaign58/calibrations_decoder.json). The divided role stays fixed. Each permutation earns the sum of its seven overlaps, at most 390. Score a play by the minimum across three successive permutations. The adversary forbids any $k$ current correspondences before each change. In the permanent game both withdrawals count at the last move. In the renewable game only the newest ban applies then. Compare advance purchase of three complete permutations, with adaptive choice among them, to unconstrained refitting.

| $k$ | One change, refit | Permanent twice, refit | Permanent, three stocked | Renewable twice, refit | Renewable, three stocked |
|---:|---:|---:|---:|---:|---:|
|1|279|272|141|279|255|
|2|276|174|141|272|204|
|3|226|141|141|220|204|
|4|204|141|141|204|204|
|5–7|204|141|141|204|204|

The one-change advance comparator is 204 at every positive $k$. Zero losses allow 390. With no common labels the score stays zero, and banning the irreplaceable divided role prevents service.

* With permanent losses, both remaining stock permutations must avoid every possible first ban. Otherwise the only available backup is lost at round two. Hence both are disjoint from the initial permutation. They must be mutually disjoint too, since an adversary can hit a shared correspondence next. These conditions suffice. An optimal triple scores $166,142,141$.
* For renewable $k=1$ the stock must have no correspondence common to all. This also suffices indefinitely, even from an arbitrary member. The winning triple uses permutations $1023456,0132456,0123564$. Its scores are $279,277,255$. For $k\ge2$ if the initial permutation intersects both alternatives, a single ban can hit both. A disjoint pair suffices by alternating, recovering 204.

For reproducibility test a score threshold on all 5,040 permutations. Filter to the qualified set $S$. For each possible initial choice and first ban, form $T\subseteq S$ avoiding it. A member of $T$ works iff for every second ban relative to that member the permitted pool contains a permutation avoiding the new ban. That pool is $T$ in the permanent game, $S$ in the renewable game. Intersect bit sets to perform the tests. Binary search the sorted scores. For each winning initial choice the receipt gives each first ban, a reply and the minimum over second bans of the best final score. A separate stock test intersects disjointness sets or excludes triple intersections exactly. No sampled damage enters these prices.

**Return.** Under renewable losses the transition from two to three stocked permutations is governed by a triple intersection invisible to pairwise tests. Project the surviving prefix game onto triples next, requiring only two out of three flips with the customer choosing which two. Conversely, require the last bank to restore a marked parity relative to the first. The prefix witness predicts loss of installations before loss of the best score. Test against the same permanently disjoint triple and keep fresh revocation as the control.
