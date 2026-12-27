# LV · A directory for two consecutive appends

[Prediction](fiftyfive/instruments.md) · [LIV rule](campaign54_bookupdate.md) · [Classifier](fiftyfive/doublebook.py) · [Kernel](fiftyfive/_doublebook.cpp) · [All pairs by type](../artifacts/campaign55/doublebook.json) · [Tests](../test_composition55_doublebook.py)

The conjectured larger obstruction fails. For two sequential requests on all two-byte words, **three** is still the sharp maximum size of a minimal incompatible family of individually serviceable requests. Yet a second arrival alone disqualifies another **6,479,156 ordered pairs** in which some old optimum could take the first arrival.

## Contract and counts

Start with the LIV census costing 1,098,845 bits in the reduced pilot at fixed Kraft load 12,418. A request is an ordered pair $(x,y)$ with repetition allowed. Use one old optimal directory for the census and both appends. Keep the original body bits and every bit of the first appended record. Each time reopen only the final padding. A directory qualifies if it attains the best complete re-encoding price **at each prefix**. Costs exclude the installed dictionary, public framing and computation throughout. Re-encoding supplies the price benchmark. It is never executed as part of this online service.

| Bit criterion | Ordered pairs |
|---|---:|
|Every old optimum qualifies|4,208,506,169|
|Some but not every|73,493,907|
|First already impossible|6,488,064|
|Second impossible after a possible first|6,479,156|

The entries sum to $2^{32}$. At byte precision every originally **bit-optimal** directory qualifies every time. [A directory tied only after byte rounding](campaign55_boundaries.md#rounding-the-initial-directory) can fail at the second append. Each new record costs 14 through 17 bits. Even a challenger must pay at least the old optimum and those lower bounds. The extremal first lengths round to 137,358 bytes and the extremal second lengths 1,098,873 to 1,098,879 both round to 137,360 bytes. The old 3 padding bits are reopened. On $(6,17)$ a qualifying stream has 5 padding bits after 6 and 6 after 17. Its tail from zero-based byte 137,355 changes from `f8` through `fc0060` to `fc007bf9c0`. The archive includes the emitted records, canonical choice of the changed local subset and physical replays with a full decoder, also for $(0,0),(3,3),(4,7)$.

## Pricing a challenger

Keep 3,405 active words. The 12-bit subset $T$ induces the radius-one union $J$. The remaining active entries outside $J$ receive 13 bits. Savings against 17 are 3 on $T$, 2 on these long entries, 1 on $J\setminus T$ and 0 otherwise. Write $G$ for the sum, $S$ for load and $U=6G-5S$. The LIV maximum 29,512 for $U$ splits over 2,695 groups with 34 distinct shapes, separating gaps of three or more. Every local old optimum has the same load within a given group and the product has $G=15,267$. There are 56,371 words outside these extended intervals. They have zero saving even for a challenger.

For each shape, query position pair and load, maximize $U+6(g(x)+g(y))$ locally, omitting a term when its position is elsewhere. Membership in $T$ is binary and forbidden off the active sites. The previous two bits and next choice determine the middle site's exact contribution. Sweeping with zero boundaries and keeping only the best per load and last two bits proves exactness by induction. Subtract the old optimum score and load and combine groups by maximizing summed scores at each summed load change. A loss above 36 in unaugmented score cannot tie an old optimum since new rewards sum to at most six. Nonpositive unaugmented changes also justify early truncation of the convolution at $-36$. Extract the best value at zero load change and divide by six to get net saving relative to appending literals to an old optimum. Do this for one and for two requests. Repeated shapes reuse the table with multiplicities for identical and distinct physical groups.

Test the first benchmark on the product of old ties. Keep all achieving the maximal first saving, then maximize the second on that restricted set and compare the combined saving to the second benchmark. The archive gives frequencies of both benchmarks in `joint_gain` and triples of old maxima for first, independent second and conditional second in `conditional` among successes. On $(6,17)$ both individually offer 14 bits. After a successful 6 the best 17 costs 15, with 840 of the first group's 21,840 old plans surviving the pair. One cannot independently pick a new old optimum between requests.

## Why triples still suffice

A column is the set of old optima surviving a particular demand. Every nonempty ordered-pair column is an intersection of old single-request columns. Here is a finite proof.

* Across groups surviving the two prices requires the two independent old maxima. The bit sets for each such maximum occur among the serviceable single columns or equal the full set, checked even for individually impossible singles.
* Inside a group enumerate all successful sequential columns on the actual local optimum family. For each column intersect **every** serviceable single column containing it. This is the least representable superset, so equality decides the claim. The first two large groups give 1,459 and 188 distinct proper sequential columns, respectively, compared to 61 and 24 single columns. Every shape gives zero failures. The `local` rows record first site, multiplicity, old plans, proper single columns, proper sequential columns and failures.

Expand any incompatible family this way. The [LIV certificate](campaign54_bookupdate.md#precisely-where-pairwise-decisions-stop-working) finds at most three single columns with empty intersection. The at most three containing demands are already incompatible. Conversely 0 has no effect on a comparison, so $(257,0),(260,0),(262,0)$ embed the old minimal triple. This embedding and the intersections also preserve the whole family of attainable intersections. Consequently the 143-bit fixed selector price for all jointly serviceable alternatives and the 146-bit identity price survive. A catalogue covering one disclosed pair is a different question. The old six slots for individual words alone do not prove an upper bound for it.

The transfer from union obstructions to temporal search is reversible here only after verifying the closure calculation. Changing the number of local columns by an order of magnitude left the maximal obstruction size fixed. A third arrival, a change of load or a change of dictionary could break that equivalence.
