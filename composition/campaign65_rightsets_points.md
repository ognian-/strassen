# A larger triple stock lowers both bills

[Forecast](campaign65_rightsets_predictions.md) · [Earlier triple-first frontier](campaign64_rightsets_points.md) · [Joint price program](sixtyfive/rightsets_total.py) · [Physical directions](../artifacts/campaign65/rightsets_total.json) · [Independent replay](../test_composition65_rightsets.py)

Keep the same signed direction candidates. One internal point is missing and one signed direction with all its copies fails. Both are disclosed for decoding. A route is either known already at installation or learned at decoding. The raw readings and terminal tariff remain unchanged. Optimize **total acquisitions first**, then the number external to the available native bank and finally genuine triples. All triples count as external. A native pair has to be available on both routes when installation precedes the choice.

| Terminal | First route | Second route | Joint installation | Earlier joint total |
|---|---:|---:|---:|---:|
|383|24 / 22 / 20|25 / 21 / 20|**27 / 24 / 23**|37|
|577|27 / 25 / 21|27 / 25 / 22|**29 / 27 / 26**|41|
|769|27 / 25 / 22|28 / 24 / 22|**30 / 27 / 25**|41|

Entries give total, external, triple counts in that order. The earlier joint external bills were 30, 33 and 33. At the minimum total even the external purchase count drops by six in every joint instance. Waiting to learn the route was formerly four purchases more than either known-route price. The difference from the larger known-route price is now exactly **two** in every experiment.

## Why this optimization is exact

Use the [weighted cut test](campaign62_rightsets_points.md#which-cuts-must-be-crossed). On a missing column a surviving informative pair or triple meets its support in exactly two positions with the required relative signs. The other coordinates are read directly. Each required cut must have **two distinct installed directions**, since losing any one has to leave a crossing. This suffices by the same graph test after deletion. The independent replay reconstructs the surviving graph and checks connectivity on every column of each route after every single failure. No two purchases of one direction can count twice.

Index cuts jointly, identifying duplicates. For each physical sensor store the mask of cuts it meets. Keep only the two cheapest distinct choices at any mask, since higher multiplicity never helps. Discard a choice if two already retained sensors of no higher price each cover every one of its cuts. If both are already in a feasible list, remove the discarded choice. Otherwise substitute one unused dominator. Processing by decreasing mask size makes the substitutes permanent. At the largest joint instance the 1,410 useful candidates at 113 masks leave 114 directions.

For the remaining exact program a state records two bit sets of cuts already served at least once and at least twice. For each sensor, compare skipping it to buying it, using the old once-covered mask to compute the newly twice-covered cuts. Retain the cheapest partial list at each state. To keep the count small choose one cut, finish processing all sensors capable of covering it, require its second cover, then erase it from both masks. The choice of next cut prioritizes a small set of unfinished active obligations. It cannot change the continuation problem at a fixed state. Peak live table sizes on the three joint instances are 2,592, 13,248 and 2,592. The winning lists, cut orders and counts after each cut are archived.

The converse [pair-only and erased-column controls](campaign64_rightsets_points.md) persist. On a column supported on two entries every informative pair, even allowing other slopes, lies in the same one-dimensional annihilator, which can fail wholesale. Hiding the route even at decoding still admits the matched erased column and residual vector giving different answers. None of the cheaper acquisitions breaks that obstruction.

This also gives a reverse test for [appointment menus](campaign65_rightsets_cold.md). Cheap duplication works when failure erases one card. For a common direction failure a second **address** is needed. A triple can serve as such an alternative on several points at once. In the appointment test one must reopen the actual successor trees before granting the analogous substitution.
