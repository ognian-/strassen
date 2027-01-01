# LXIV · Two upgrades that cannot be priced apart

[Prediction](campaign64_calibrations.md) · [Frozen choices and earlier bounds](campaign63_calibrationspascal.md) · [Calculation](sixtyfour/calibrationsstock.py) · [All supported charges and assignments](../artifacts/campaign64/calibrationsstock.json) · [Checks](../test_composition64_calibrations.py)

Keep the twelve files, all 1,326 length pairs, and the [physical layout](campaign61_calibrationspascal.md#why-these-are-complete-comparisons) including the escape ordinal, first shift restriction, final pinned record, schedule rank, block charges and directory. Install $j$ pairs in advance. Then assign files to installed pairs and choose their schedules. Let $F_j(p)$ be the minimum of bytes plus $p$ times the word sweep, before the stock fee $jf$.

On $2\le p\le4$ a **strict** win for five at some $f>0$ occurs exactly on
$$
 (32/13,60/19)\ \cup\ (60/19,4].
$$
There is an isolated failure between three and four. Even a dense tariff grid missing that one rational point could suggest a single interval. The first return is later than the [fixed-settings contact](campaign63_calibrationspascal.md#exact-first-contact-with-settings-fixed-and-schedules-free) at $568/255$. The reason for the isolated failure can be seen with only two upgrades once their addresses are known.

## Why two different transitions occur

Write $s=p-2$. In the table, $c,z$ price a cohort at $c+sz$. Rows with two choices give the charges just before and after the contact. File and pair numbers start at zero.

| Contact | Cap | $(c,z)$ locally |
|---|---:|---|
| $32/13$ |4|$(2179110,753779)$, $(2179146,753701)$|
| |5|$(2179052,753748)$, $(2179088,753670)$|
| |6|$(2178970,753769)$|
| $60/19$ |4|$(2179544,753182)$|
| |5|$(2179432,753218)$, $(2179454,753199)$|
| |6|$(2179342,753235)$|

The local fee interval is $F_5-F_6<f<F_4-F_5$. All other caps give slack at these contacts. At the first one its width switches from $-24+52s$ to $-60+130s$, crossing zero at fee $940/13$. A winning four-cap assignment stays
$$
 (19,19,19,93,285,34,93,93,34,93,285,285)
$$
while changing its schedule. The five-cap witnesses change from
$$
 (22,22,22,22,22,34,43,43,34,190,190,729)
 \quad\text{to}\quad
 (19,19,19,190,285,34,43,43,34,190,190,285).
$$
Thus the extra setting is accompanied by a reassignment, without retaining every chosen pair from four.

At the second contact start from
$$
 (18,18,18,18,18,34,43,43,34,190,190,190).
$$
There are two independent upgrades.

* Give file 11 pair 194, saving $112-36s$.
* Give files 0,1,2 pair 19, saving $90-17s$.

The six-cap witness takes both and saves exactly their sum. The five-cap witness takes the larger saving. Thus the available strict fee width is the absolute difference $|22-19s|$. At $60/19$ both savings are $1336/19$. A common linear fee then induces zero or two purchases, or a tie. Charging the same fee per upgrade cannot select exactly one strictly. In reverse, coincident prices on disjoint file groups predict a missing tariff **provided** no other coupled assignment undercuts them. The full hull check confirms that proviso here. At the first contact the absolute-difference prediction would be wrong.

## Complete check, including the other nine caps

At each path vertex retain the lower envelope of all $(c,z)$ on $0\le s\le2$. The [earlier schedule algorithm](campaign63_calibrationspascal.md#exact-first-contact-with-settings-fixed-and-schedules-free) applies with the right endpoint changed to two. At each pair and each nonempty subset of files sum their individual envelopes by taking all pairwise sums of supported lines and pruning at each addition. Minimize over the pair to give $G(S)$, the best one-setting cohort. A shortcut skips a candidate only if an existing single feasible line wins weakly at both endpoints against its minima. Indeed the candidate is concave, hence lies above its endpoint chord. This pruning may discard a tied witness while preserving all cost values.

With $T_j(\varnothing)=0$ and $T_0(S)=+\infty$ for nonempty $S$, use
$$
 T_j(S)=\min_{U\subset S,\ \min S\notin U}\{G(S\setminus U)+T_{j-1}(U)\}.
$$
The cohort containing the least file accounts for one pair. Repeated settings can be merged, and unused settings are allowed. Thus this covers precisely stock caps. At the full set the twelve envelopes have $26,39,36,41,49,49,49,51,57,59,57,62$ supported lines. For each line take the mediant of the supporting endpoints, then reverse both the cohort choice and setting choice, checking exact equality of both intercept and slope. This recovers the [assignment witnesses](../artifacts/campaign64/calibrationsstock.json). At $p=2,3,4$ all twelve prices agree with the independent [integer-tariff program](sixtythree/calibrationsstock.py).

Finally compare
$$
 \max\left(0,\max_{j>5}\frac{F_5-F_j}{j-5}\right)
 <
 \min_{j<5}\frac{F_j-F_5}{5-j}.
$$
Use the union of all twelve breakpoint lists, intersect every linear strict inequality on each interval and test the breakpoints themselves. At four the fee interval is $(56,64)$. All prices here apply in either traversal order because the bill is additive with one stock. The separate late-spare tests at cap eight still charge 1,266,392 with independent dates and 1,266,344 with fixed offsets under their earlier contract. This calculation does not allow free stock replacement or interpolate the later failures at 48 and 512. The common guaranteed tail above 1754 from LXIII is unchanged.
