# Changing the installed Jones readings

[The old three-loss test](campaign61_triples.md) · [Wider trades](sixtytwo/jones.py) · [Census](../artifacts/campaign62/jones.json) · [Local changes](sixtytwo/exchanges.py) · [Triple checks](../artifacts/campaign62/exchanges.json) · [Four losses](sixtytwo/four.py) · [Minor checker](sixtytwo/four.cpp) · [Repairs](../artifacts/campaign62/four.json)

Retain the signed 72 readings, unknown total, every physical setting available, integer-linear decoder and disclosed losses in **any** positions. All indices are zero-based. The first new effect is a change in the *number* of repairs needed even at the same obstructing prime. The second is a transfer from integral failure to a simultaneous cover of linear incidences over three finite fields.

## Three failures

On FIRST buy

`0345 0534 3104 3425 5104 5423 O0134 O0145`.

Here $J_{abcd}$ costs one physical setting, denoted `abcd`, and $O$ is a dimension setting. As in LXI, the first two relation rows are the old signed trade and a second relation. Append rows expressing each new setting via the fixed old integer section with a negative unit at its own position. These form a basis, since eliminating the new pivots leaves an old relation. Signed triple recovery is equivalent to index one for the restricted columns of this check matrix. Indeed a row span on the surviving measurements is all of the integer dual exactly when the missing coordinates can be prescribed by relations.

The binary test passes. Integrally only three triples fail. They are $(9,44,77)$, $(13,14,20)$ and $(28,68,74)$, all of index three. Compare the earlier 82 failures, 78 through a single pair. Here a single `O0124` repairs all three. Losing this new address leaves at most two losses on the 80 and all pairs pass. Equivalently, the integer test on all 85,320 triples succeeds. Both signed installations now have price **80–81**. A common inverse height guarantee for a given section and checks is given below.

### How broad was the search?

Take two different four-element supports with one $O$ and one $J$ on each. Add two unordered pairs of different $J$ settings, requiring only that the two roles in each pair have common four-element support. Require all eight settings distinct. This contains the two common-triple trades of LXI. Hash the sums of the first two groups modulo two on the 70 actual configurations. Query the table with every combination of two pairs. There are exactly 201,600 zero-sum decompositions, counting different groupings. This is a restriction on physical settings, stronger than merely asking for an adequate panel.

For each trade the new eight bits of every old column have constant parity within each of the two second-bit classes. Indeed the binary section is linear and the sum of the eight readings is zero. Thus distance at least two within each class is equivalent to separation on the first seven bits. The first bit of every old column is one and the new columns are coordinate vectors after the initial two rows. Therefore this distance condition is necessary and sufficient for no nonempty dependence of size through three. Prefixes whose tied group exceeds the remaining seven-bit capacity can be pruned. Exactly **two** distinct sets work on FIRST and **one** on ADVANCED. Between them they include both earlier constructions. None works integrally.

Drop any two of the eight additions in each design. Try **all** replacements from the 910 settings with the final eight distinct, without requiring the trade relation. Every permutation of a pair of purchases is equivalent. Old words at distance zero must be separated by both cuts, and those at distance one by at least one. On all three installations the sole answer is the original set. Thus a different integral 80 with eight distinct additions needs **three or more** edits from any of these designs. A direct search can delete their entire radius-two neighborhoods. We have no exclusion for arbitrary trades or repeated supplements.

Precisely 250 single settings fix the three new failures. For each, the signed 81 has an integer decoder through three erasures. For the exhibited one, deleting a single original address still ruins binary three-loss protection by the [72 four-set witnesses](../artifacts/campaign62/exchanges.json). This distinguishes a new power to **repair** from a new power to retire inventory.

## Four losses with the same physical prices

Even starting over, the empty sum, all check columns and all pair sums must be distinct modulo two. Hence $1+n+\binom n2\le2^{n-70}$, requiring at least 82 addresses. Keeping either signed 72 forces at least **83**. In the $s$ additional bits there are $\binom{34}2+\binom{38}2=1264$ within-class differences to store. The first two bits cancel on these sums. They must be distinct and avoid all weights zero through two, since those are already used by the new spares. For $s=10$ only 968 remain.

Now keep the **actual 81** of ADVANCED from LXI. Eleven disjoint pairs, including one pair of spares, have identical sums on this stock, as listed in the [archive](../artifacts/campaign62/four.json). Any further $t$ readings must separate their sums in $t$ bits, requiring at least four further readings. This count assumes no special trade on the new purchases.

On this same stock, seven new settings suffice for **integer** repair.

`5723 2456 3647 5106 2536 0617 1423`

This gives the interval **85–88** for both binary and integer repair on the fixed 81. Here is the full calculation.

* Of $\binom{81}4=1,663,740$ four-sets, 2,118 have index two, 87 have index three, 11 have index four and three have index five. All others have index one. Eliminate missing spares by their unit columns, then pivot on the signed first relation for one remaining old column. Cases with zero or one old loss already pass. Otherwise take the gcd of all maximal minors in the remaining one, two or three columns, stopping at one. Signed 128-bit arithmetic suffices by the asserted bounds. For each quadruple the older three-loss property makes the first three Smith factors one.
* At every failed set there is one relation up to scalar modulo its unique obstructing prime. Every coefficient is nonzero since all triples pass. A new measurement hits that set exactly when its row in the old section, padded by zeros on the old spares, evaluates nontrivially on the relation. At index four this still suffices since a surviving maximal minor odd modulo two removes the entire obstruction. At other primes an old minor suffices.

* Choose a setting covering the most remaining failed sets, with ties in dictionary order. The residual counts are $1026,471,203,80,29,7,0$. With binary failures alone the corresponding counts are $992,460,198,77,22,4,0$ and the purchased list differs. No claim of optimality for either list. If any of the seven is lost then at most three old readings are lost, already covered by LXI. If all seven survive, the cut argument applies unchanged. This converts the newly installed measurements into genuine vulnerable settings.

### The same height accounting

Count peak absolute inverse entry throughout. Let $m$ be the original section height and $M$ the check height on the final installation. Put $r=n-70$. With only spare losses use the original section. Otherwise pivot at one missing old address. Remaining inverse and check entries are bounded by $2m$ and $2M$. For $k$ further losses there are $s=\binom{r-1}k$ maximal minors of size at most $D=k!(2M)^k$. Their gcd is one. A Bézout vector can have sum of absolute values at most $sD$. Reduce all but the largest minor's coefficient modulo that minor to absolute value at most half its magnitude and adjust the last one. This costs at most $(s-1)D+1$ in all.

Weight the adjugate corrections by these coefficients. Each adjugate entry is at most $(k-1)!(2M)^{k-1}$. A single maximal-minor correction multiplies the $k$ inverse values by that adjugate and the $k$ selected check rows. Thus a common upper bound is
\[
           2m+4k^2mM\,(k-1)!(2M)^{k-1} sD.
\]
Use the largest $k$ of interest, padding with additional losses as needed. For $k=2$ this gives the earlier $256s mM^4$ correction. For $k=3$ it gives $13824s mM^6$.

The signed three-loss and four-loss prices use the same height convention. These coarse constructive bounds permit very large coefficients. No optimum at a fixed smaller cap follows.
