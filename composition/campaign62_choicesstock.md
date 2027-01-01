# What counts as a different execution on 538?

[Predictions](campaign62_choicesforecast.md) · [Prior price and obligations](campaign61_choicespayments.md) · [Baseline signed repair](campaign61_choicesrepair.md) · [Earlier timed offers](campaign61_choicesexpiry.md#return-to-a-real-expiry-on-538)

These are three contracts on the signed stock. The first prices a prefix without imposing terminal balance, the second tests a whole balanced program, and the third requires a reversible excursion from the paid word with its exact inverse. The moves and debts are physical in each. Success in one does not authorize an exchange between the contracts.

## Prefix sharing at the two debts

[Producer](sixtytwo/choicesshare.py) · [All optimal arcs](../artifacts/campaign62/choicesshare.json)

Take entrances 137714 and 132356 after the fifth fixed call. Their caps at the individual optima are eight and fourteen. Build the minimum-price graph at each cap without a secondary length preference. Follow every physical successor and the forced fixed calls until advancing past five, when the edge goes to a single artificial sink. For an edge from $u$ to $v$ of price $a$ retain it exactly when the shortest prices obey
\[
             d(u)+a=d(v)
\]
and its endpoint can reach the sink through such edges. This is necessary by optimality of the whole path and sufficient by telescoping. Reverse propagation from the sink handles **all** equal-price ties, including zero-price edges. Vertex 1 is the given entrance and 0 the sink.

On the product graph synchronize only the same action, identifying the two listings of its unordered operands but retaining its sign and result. Any prefix followed by individual optimal completions must be a path in the reachable product. Conversely a product path can be extended independently because of the reverse propagation. A reachable cycle would allow arbitrary delay on a prefix at no extra price. The recursion explicitly rejects that possibility before applying longest-path recursion.

## Moving a fixed appointment

[Producer](sixtytwo/choicesredate.py) · [Changed relative dates](../artifacts/campaign62/choicesredate.json)

Keep the compulsory first action. Select the old subsequence, move any one retained old action to any fixed-call date that preserves subsequence order, then permit disjoint adjacent swaps of disjoint signed actions at one assigned date as before. Insert the same two arbitrary exterior labels in either direction with full stock, loan, guard and terminal balance constraints. Each may be used repeatedly. The old action may cross several fixed calls. A move after the last fixed call can only be a payment.

It suffices to revisit the [335 overlapping contacts](campaign61_choicesrepair.md#why-this-search-is-small) and at most 124 retained actions. The unrestricted disjoint bound already excludes a repair using at most one label. Balance needs at least four inserted actions when using both. For each shifted index, record the fixed calls crossed which meet one of its three terms. Changes across disjoint calls leave all term histories unchanged, so the former Boolean tables still apply to those records. For each new nonempty crossing pattern choose its nearest destination. All old occurrences whose date order is inverted even at that nearest destination must have been dropped. Require the shifted occurrence, and reconstruct its three signed-term tables. This local calculation orders events by their changed dates. The forced deletions ensure all retained old actions preserve their order there, and swapping disjoint actions afterward does not change any one term's history.

Now omit the tables touched by either exterior label. Propagate both ways on every remaining table and on signed count equality at each old label. For every complete record, release **all** date checks in the subsequent physical replay. The actual greedy fixed calls determine every date and disjoint swaps become available even across originally distinct dates. This is a relaxation allowing the same record reached at different shifted indices to be checked just once. It preserves stock, demand, loan and balance conditions and the 128-action cap. The archive reports initial case or shifted index, representative date, crossed calls, mandatory deletion mask, number of complete records, number still new, visited physical states and furthest progress. The original feasible word and the full reverse check remain the price-65 control.

## Which losses destroy a whole offer?

[Producer](sixtytwo/choicesdates.py) · [Counts, withdrawals and reservations](../artifacts/campaign62/choicesdates.json)

At a fixed date $t$, an offer is a **physical prefix**, with the set of customers still having minimum-price completions through it. Keep the singleton fallback. A selective withdrawal forbids exactly this prefix and every completion of it. Equal states after different signed prefixes are separate spellings. A protected purchase retains its own right to announce at 42 even if announcements for the remaining requests have to wait. Rights are priced as separate demonstrations.

For any finite offer population, the downward closure of the surviving masks determines all subset prices. Indeed these subsets have price at most one and every cover by such subsets can be replaced by actual offers at that price. Conversely a missing nonempty subset of the closure has a different one-offer test. Thus losing a single spelling is equivalent on all requests to deleting its entire mask class precisely if it is the last spelling **or** the mask remains contained in another allowed offer. For a fixed early purchase first remove the protected demand from every mask and from the target universe. The criterion then applies to those projections, including masks that vanish or coincide only after projection. This is the same restriction that turns the unique singleton colors of the [punctured rim](campaign61_choicesexpiry.md#why-these-are-the-real-offers) into protected or expired classes. A withdrawal of one physical coloring does not remove a pivot while another spelling remains.

To count spellings, keep all shortest predecessors in the [original reversible network](fiftyseven/_outwalk.cpp). At distance zero retain every occurrence on the 130-step installation. At each higher layer add predecessor multiplicities at every start. Backward propagation gives the exact mask of customers with optimal suffixes. A vertex at distance $h>0$ contributes that mask once per prefix starting at $j$ at date $j+h$. A trunk prefix at $t$ still allows departures at all $j\ge t$. Count its union once. Departures cannot return to the trunk on a shortest path because every trunk slot has distance zero. The checker compares the complete maximal nonsingleton mask family on every date against the prior deadline reduction, then permits **dominated** fallbacks again after selective losses.

### Outcomes on the paid word

For retiming, 183 nonempty crossing patterns remain in addition to the baseline. Over 335 overlapping contacts there are 14,357 occurrences of complete term records and 5,259 distinct records with their label pair. Of these 3,831 occurred at the fixed dates. All 59,033 replay states together yield **zero completions through 128 actions**. Thus 65 is still sharp for this enlarged deletion and retiming class, including the 63 test. The answer also excludes arbitrary time changes whenever the retained record still belongs to this tested family. It leaves unrestricted overlapping histories open.

For the prefix purchases, 301 vertices contributing to optimal suffixes give 212 nonsingleton date-mask entries. The first date with a duplicated **maximal** mask is 44. Offer indices below are those of the [earlier list](../artifacts/campaign61/choicesexpiry.json). Prices in the middle are for removing the whole named mask at the specified date. The last column counts changed subset prices on the six marked clients.

| Date | Removed | Spellings | Full 64 | Six | Changed subsets |
|---:|---|---:|---:|---:|---:|
|42|none| |7|1|0|
|42|65|1|8|2|31|
|42|61|1|57|1|0|
|43|none| |7|2|0|
|43|64|1|8|2|3|
|43|63|1|7|2|7|
|43|62|1|7|2|21|
|43|61|1|58|2|0|
|44|none| |9|3|0|
|44|57|2|9|3|0|
|44|60|1|10|4|16|
|44|59|1|9|3|0|
|44|58|1|59|3|0|

Only 57 in this table admits a selective single-prefix loss without withdrawing its whole class. A single loss leaves **every** subset price unchanged there. Removing both still does not change either headline price, but its own mask loses its one-offer cover. At 43, by contrast, withdrawal of the one 61 prefix takes the full bill to **58**. The earlier posted-list retirement of label 61 alone took it only to eight because later rights from the same physical prefix were still on sale. At 42 forbidding the physical 65 prefix changes 31 subset prices, whereas waiting to 43 permits alternative departures and changes only 21. A purchased right at 42 with unlimited choice of one protected offer reduces the worst full price under one such withdrawal to seven at 43 and eight at 44, **if the withdrawn offer is known when reserving**. The archive retains the bill for each fixed reservation before taking those minima, permitting the order of the two decisions to be checked independently.

In fact a **single fixed** protected right before the withdrawal forces totals 8, 8, 9 respectively at dates 42, 43, 44. Only 61 attains all three minima, and it is uniquely optimal on each date. This is obtained by taking the maximum over withdrawals at each fixed reservation before minimizing. The two maximal choices at 42 dominate every other purchase including singletons. Relative to the informed reservation price, the information about the coming loss is worth exactly one on each date. The whole six-client test alone would have given no reason to protect this particular offer.

The fifth-call comparison also closes exactly. At caps eight and fourteen the forward graphs have 11,198 and 70,129 states excluding the sink, shrinking to 39 and 205 active predecessor states. Only 38 synchronized state pairs are reachable and the **longest simultaneous optimum prefix is seven moves**. Thus a customer can delay disclosing the debt through seven operations, but the eighth shared operation would force a surcharge even before asking for a common final payment. This conclusion includes repetitions and free operations. No arbitrary signed suffix is inferred from the prefix optimum.
