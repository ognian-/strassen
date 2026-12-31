# A damaged second warning can lose its entire value

[Transfer](campaign60_lag.md) · [Physical lists and clean bit frontier](campaign60_upgrade.md) · [Price bounds](sixty/lagwarning.py) · [Odd erasure case](sixty/lagpure.py) · [Packings](../artifacts/campaign60/lagwarning.json) · [Conditional tests](../artifacts/campaign60/lagpure.json)

Keep FIRST or ADVANCED and its prescribed six supplementary readings. After the first old reading is lost the sender knows its address. Send $n$ binary symbols. Permit up to $f$ substitutions and $e$ known erasures anywhere in the word. Buy a subset of the six spares before learning the precise loss. Require integer linear recovery after one further arbitrary loss. The decoder at reconstruction learns both erased addresses. All the purchase menus remain legal choices, including different replies to different damaged versions of a single sent word.

For each of the 72 first failures take the **worst** number bought over its damaged words, then sum these 72 bills, as in the [clean calculation](campaign60_upgrade.md#more-purchase-options-and-more-warning-bits) at $f=e=0$. Define

$$
D=2f+e+1,\qquad L=\left\lceil\frac{3D}{2}\right\rceil .
$$

| Available warning length | FIRST | ADVANCED |
|---|---:|---:|
| $n<D$ |432|432|
| $D\le n<L$ |397|392|
| $n=L$ |371|366|

**At every nonzero damage budget, preserving the best bill at $D$ forces that same bill at $L$ or worse. Preserving the best bill at $L$ forces 432 at $D$.** The two calls use a common prefix. Purchases at the calls may be redesigned freely. Charge either the call after the first $D$ symbols or the call after all $L$. The sender cannot anticipate which one is made. The best isolated late bill saves 26 purchases over the best isolated early bill on each of the two panels.

There is a sharp change at zero damage. For $D=1,L=2$ the [clean first bit](campaign60_upgrade.md#more-purchase-options-and-more-warning-bits) loses only five late purchases, while keeping the best clean second call still forces 432 early. Treating a damaged warning like a clean label with a transmission surcharge would miss this change.

## Convert the integer requirement to a finite test

For each old column multiply by its signed trade coefficient, then drop the first entry. Subtract the normalized columns of the two lost old readings, keeping the second check and only the rows of the purchased spares. Their gcd must be one for each possible second old loss. This is the unit-pivot test in [the upgrade proof](campaign60_upgrade.md#a-decision-after-the-first-loss). A second loss of a new position is already covered by the original installation. The replay derives the feasible customers of all 64 menus from the two actual lists of integer relations. Address 14 forces all six readings on both instruments.

For each customer make two demands, one for paying at most five, one for paying at most four. Each demand is worth one saving. Keep the set of cheap menus fulfilling that demand, a subset of the 21 useful options. A word guarantees the saving if every received version selects such a menu. Empty sets are impossible. If the second saving is secured so is the first.

Normalize the forced client's word to zero. A guaranteed demand needs weight at least $D$, since otherwise a common report is possible. Any two guaranteed demands with disjoint menu sets also need their words at distance at least $D$. The test is sensitive to the *cost* of the common response, not only to whether both failures can be repaired.

## Prices at a single date

Before $D$ no saving is possible. Before $L$ three words pairwise at distance $D$ or more are impossible. Each binary column contributes at most two to the sum of those distances. With zero already forced, guaranteed demands therefore have pairwise intersecting menu sets. The maximal families of such demands number 211 and 251. Their largest sizes are 35 and 40, each uniquely attained by all the demands for menu 62 and 59 respectively. Each of these menus costs five. To attain this price at $D$ or later, repeat a binary signal choosing that menu or all six.

Here and below the clique calculation groups identical nonempty supports and joins two different supports whenever they meet. Starting with all supports available, choose a pivot among the available and already excluded vertices with the most available neighbors. Each maximal clique avoiding excluded vertices contains the pivot or one of its nonneighbors. Branch on the first such available choice, restricting both lists to its neighbors and excluding earlier choices. Return the union of the demands in a maximal clique. This gives bounds for arbitrary reporting, without having to reconstruct a lost address.

At length $L$ five pairwise distant words are impossible. Ten pairs would require $10D$ differences, but at most $6L$ are available. For $D=2$ or $D\ge4$ this gives a strict contradiction. For $D=3$, append a parity bit, requiring $40$ differences in six columns with room for $36$. For $D=1$ only four words are available. Thus the guaranteed demands cannot include four pairwise disjoint menu sets alongside the forced client.

Here is the finite bound using this restriction. Let $I$ be the set of distinct menus appearing as **singleton** supports of guaranteed demands. Its size is at most three. Freely count every demand touching $I$ toward an upper bound. Outside this group only supports of size at least two can contribute.

| Size of $I$ | Largest saving bound on FIRST | Largest on ADVANCED | Check on the remaining supports |
|---:|---:|---:|---|
|0|58|63|At most three per disjoint family|
|1|61|64|At most two per disjoint family|
|2|61|66|A single pairwise intersecting family|
|3|61|66|No remaining support|

For the first two rows, process supports by increasing size and assign each to the first bin whose sets are all disjoint from it. Retain the better bound from sorting the tied lists of menu names lexicographically or first adding one to each name modulo 63. The [receipts](../artifacts/campaign60/lagwarning.json) give the bins for every $I$. Each bin supplies at most $3-|I|$ additional savings. There is no assumption that the binning is best possible. For the third row intersect the full maximal families above with the residual list. For the fourth examine every triple of cheap menus.

The upper bounds are sharp overall. Choose masks $31,51,61$ for FIRST or $31,46,59$ for ADVANCED, plus 63 in both cases. Name these four actions at distance $D$ by repeating $\lfloor D/2\rfloor$ copies of the three-bit even parity code and, for odd $D$, appending two plain name bits. Each client chooses its cheapest eligible option. This spends exactly $L$ bits. The proof allows coexisting menus beyond the four named by the construction.

## Keeping the best early decision

Now assume $D\ge2$. Every early saver has prefix $1^D$, the only possible word at distance $D$ from zero. The unique largest family consists entirely of customers guaranteed the five-reading price. Every received version of this prefix must thus select a five-reading menu covering that entire group. Such a menu cannot also cover an outsider, by maximality. Any late saver needs at least one initial 1, since the suffix has length $L-D<D$. Its prefix can then produce a common report with $1^D$, so it must belong to that same group.

Within the group all prefixes coincide. The remaining suffix cannot give distance $D$ to any two words. All late savings must therefore lie in a pairwise intersecting family. This proves the claimed price. Ignoring the suffix attains it.

## Keeping the best late decision

Suppose even one first loss $z$ saves a reading early. Its word starts with $1^D$. Let $H_i$ consist of all five-reading menus serving both $z$ and customer $i$. Four-reading menus can be enlarged to five without losing feasibility. Every late saver has nonempty $H_i$, since its prefix can produce a common early report with that of $z$. If two prefixes can produce a common report together with $1^D$, their two $H$ sets must meet.

When $f\ge1$, two such prefixes that are not complements admit that common report. For the three words use one agreeing coordinate for each pair, retaining these at most three coordinates among any $2f+1$ surviving symbols. Every pair distance is then at most $2f$, so the [three-word test](campaign60_lag.md#the-decision-date) applies. For pure erasures with even $D$ each late saver must have at least $D/2$ prefix ones, hence two such prefixes share a 1 unless they are complements. In either case group the prefixes by their first bit. Each group has pairwise intersecting $H$ sets.

For every possible $z$, form unions of two maximal cliques on those sets. Keep inclusion-maximal unions across the choices of $z$. These give 68 possible upper sets on FIRST and 180 on ADVANCED. None contains a saving pattern attaining equality in the last two rows of the table. With $|I|=1$ only $I=\{51\}$ on FIRST can still tie. Repeating the disjoint bin test on each of its 68 restrictions gives at most 56. This excludes every positive early saving.

### When a single early bit survives

The remaining case is pure erasure with odd $D=2r+1\ge3$. Then $L=3r+2$. Each late saver has at least $r$ prefix ones. Those with at least $r+1$ share a 1 pairwise, so their $H$ sets intersect pairwise. Those with exactly $r$ must send the whole suffix as ones, and their full words have pair distances at most $2r$. Their *late* menu sets must thus intersect pairwise. The [separate check](sixty/lagpure.py) uses the union of one early clique and one late clique for this partition. It rejects all full equality patterns from the last two rows of the table.

To check the remaining equality case $I=\{51\}$, start with the demands still allowed for an anchor $z$. Delete other singleton supports, then apply the bin bound. If it is inconclusive, either of these triples is forbidden.

* Three disjoint $H$ sets with at least two disjoint late supports among them. Three pairwise disjoint prefix supports of size at least $r$ require $3r\le2r+1$. Thus $r=1$ and all three are in the small group, contradicting the late disjointness.
* Three pairwise disjoint late supports all missing the forced option 51. These would give a fourth disjoint support with the singleton.

Branch on dropping any one of the three demands and retain each distinct remaining set once per anchor. The first and second rules apply at fourteen nodes each. The bin bound stops 93 nodes. The only other leaf has exactly 61 demands and fails the union of one early and one late clique. This completes the proof at every nonzero budget. Using the optimal long code and always buying all six in the event of an early call realizes the reverse endpoint.

The proof concerns deterministic worst charges for the specified six spares and the actual two lists. The intermediate trade between deadlines, larger stocks, corrupted addresses at reconstruction, and replacing these guarantees by expected prices remain open.

## Exactly when does waiting first help if the early price is fixed?

The suffix argument for keeping the early optimum applies at **every** $n<2D$ after the early call. At $2D$ the best bills retaining that optimum are 376 and 371 respectively. Thus the first gain is exactly 21 on either list at that date.

Indeed the prefix of every early saver is all ones. Every other customer has the all-zero prefix, since any other prefix shares a possible report with the group and would need to fit its unique cheap menu. On the zero side one client spends six regardless. Choose its suffix to be zero by complementing columns. Any customer saving there must send suffix $1^D$, so one common cheap menu gives the upper bound. On the all-ones side split the customers by the first suffix bit. Within each part all pair distances are below $D$, so the guaranteed savings there lie in a pairwise intersecting family. Restrict the maximal families of the single-date proof to those customers, and take the largest union of two. Here are the [resulting maxima](../test_composition60_lag.py), each attained by ordinary menus.

| Installation | Zero side saving and mask | All-ones side saving and masks |
|---|---|---|
|FIRST|15 from 31|41 from 62 and 60|
|ADVANCED|16 from 61|45 from 59 and 27|

Repeat the early bit and then the choice within the selected group $D$ times each. For one substitution at six bits, an installer free of the first call instead pays 347 or 345. This follows from the [full response curve](campaign60_lagcurve.md). Eight names at distance three fit by puncturing the seven nonzero linear forms on three-bit names. Appending a parity bit shows nine cannot fit, since $36\cdot4>7\cdot20$.
