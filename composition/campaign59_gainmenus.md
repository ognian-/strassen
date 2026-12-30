# LIX · The first purchase can be more informative than every starting price

[Gain experiment](campaign59_gain.md) · [Threshold calculation](fiftynine/coefficient.py) · [127 classes](../artifacts/campaign59/coefficient.json) · [Deadline computation](fiftynine/gainmenus.py) · [All drawings](../artifacts/campaign59/gainmenus.json) · [Tests](../test_composition59_gain.py)

Keep the real product normalization, direct linear decoder, distinct commitments and erasure rules of the gain experiment. Let the cap on its coefficients be $c/|\varepsilon|$. Work on the open intervals between limiting thresholds. For each fixed cap parameter in an interval, the following classifications hold for all sufficiently small nonzero $\varepsilon$, of either sign. No uniform assertion is needed up to the open endpoints.

## The exact loss of information

A question gives the vulnerable set $S$ and an already purchased distinct prefix $P$ of length at most six. For the two-erasure case subtract the known surcharge $|S|$ from the optimum additional product count above the first 18. What remains is the number of distinct helpers in the finished installation, including the prefix.

* For empty $S$ we can finish with six if a triple outside $P$ has cleared its threshold. Otherwise seven suffice.
* For nonempty $S$, omission of a pair outside $P\cup S$ gives seven if it has cleared its threshold against **every** vulnerable deletion. Only the unique third site of an exceptional line through the pair can cause a pole, and only if it is vulnerable. Without such a pair the answer is eight if one site is available for omission and nine otherwise.

These rules follow from the plane dimension and the one-extra-helper argument. Each fixed question has at most one switch. The following counts are cumulative, using all 512 vulnerabilities with every prefix up to the indicated length.

| Reported erasures | At start | After one | Through five | Through six |
|---|---:|---:|---:|---:|
| One | 28 | 28 | 28 | 37 |
| Two | 36 | **118** | 118 | **127** |

The [threshold list](../artifacts/campaign59/coefficient.json) includes the first witness for every switch and its multiplicities at each date. The decimal displays are rounded. The ordering uses disjoint rational intervals from [the residues](../artifacts/campaign59/poles.json). Each positive critical value for a pair is specified by its original line, the hit site, the helper attaining the largest residue and whether that helper has three or four phases. The three basic-phase price and the price with a fourth phase can be different even at one and the same hit.

Here is why no intermediate date adds another distinction. For an eligible pair threaten its unique third site. The remaining helpers that are vulnerable have the smaller gain factor $15/44$. Forcing **all** of them to be vulnerable minimizes the peak. With just the pair exempt we test that minimum initially. Any other possible maximum comes from a nonvulnerable helper $h$ with three phases. Keep just $h$ and the pair exempt. Now purchase $h$ first. The pair is the only two-site omission left, and the change to other helpers can only reduce their competing gain factors. Thus the peak that was at $h$ is still attained. Ties with the original minimum are harmless. With one erasure all factors are $5/4$ already and initial tests suffice for every pair. In either case a newly available undamaged exceptional triple requires a length-six query to see its threshold. With four sites still free some triple is already noncollinear. At six one may force that particular triple.

**An explicit failure of reconstruction.** Set $c=5.64$ or $5.70$ in the two-erasure experiment. The only intervening threshold is $5.652630\ldots$. The two contexts agree on **every** informed price at the start. With $S=adefi$ both permit omission of $bh$. Commit $h$ as the first helper and that choice is gone. Of the remaining pairs only $bc$ can meet the larger cap and none meet the smaller. The distinct price falls from eight to seven between the two caps, so the complete product count changes from 31 to 30. There are exactly four distinguishing one-purchase questions. This is the earliest possible separation. The [measured fault](campaign59_gain.md#did-the-literal-product-predict-the-paid-fault) identifies why that helper enters.

There is even a failure of monotonicity for the distinct price. Take $c=6$. With $S=cdefghi$ the pair $ab$ succeeds at threshold $5.63947\ldots$. Exempt $f$ as well. Even though $ab$ is still a potential omission, the third phase at $f$ must now carry more of the cancellation. Its threshold rises to $20.67807\ldots$ and neither alternative $af,bf$ succeeds. The distinct price increases by one. Counting the vulnerable repeat restores a tie in total cost. The unpriced [flat inverse](campaign57_flatmenus.md) remains valid under its original hypotheses.

**Adaptive diagnosis.** Each query returns a constant or one binary cut in the ordered list. Every cut occurs. Consequently 126 nonadaptive questions are necessary and sufficient to identify the two-erasure class if all dates may be probed on fresh copies. Adaptive ordered bisection requires exactly seven in the worst case. If only the starting table is available, a single class of that observation can conceal further thresholds no amount of repeated starting-price interrogation will distinguish. The bisection protocol uses fresh trials with the context held fixed. A one-way controller already committed at date six could not replay the earlier tests.

## How much of that information must actually be sent?

At a fixed cap the sender knows $S$ before it commits to the first three helpers, and can send a second message before committing to six. After six disclose $S$ for the remaining purchases. Compare the smallest message counts at dates three and six separately, then the least six-date count with its actual earlier history included when the three-date count must be minimal. This comparison need not recover the whole table of prices.

Write $k$ for the number of cross-radius pairs whose **minimum** threshold has cleared. The first six such pairs in the two-erasure case are $bc,hi,ab,gh,ac,gi$. In the one-erasure control they are $ab,gh,bc,hi,ac,gi$. In spite of this discrepancy the two complete tables agree as functions of $k$.

| $k$ | At three | At six | At six, retaining the optimal prefix |
|---|---:|---:|---:|
| 0–2 | 2 | 6 | 7 |
| 3–4 | 2 | 7 | 7 |
| 5 | 2 | 7 | 8 |
| 6–9 | 3 | 8 | 8 |
| 10–15 | 3 | 9 | 9 |
| 16–19 | 3 | 10 | 10 |
| 20–21 | 3 | 11 | 11 |
| 22–23 | 3 | 12 | 12 |
| 24–25 | 3 | 12 | 13 |
| 26 | 3 | 12 | 14 |
| 27 | 3 | 12 | 15 |

The premium for retaining a prefix can vanish and reappear, twice. Both contexts in the first-purchase counterexample have $k=3$. Even the entire row of the message table conceals that change in the price of a concrete action.

### Reduction and lower checks

A prefix must leave a pair free on each of the nine internal pair requests, on each of the $k$ open cross pairs and on each exceptional triple with no open pair. To force a particular pair take just that pair exempt. To force a line take it exempt. Its internal pairs have no vulnerable third site. Conversely take any request with informed price seven. A successful pair either has its third site exempt, so that keeping a pair on that line suffices, or must have cleared at least its minimum threshold. In the latter case the minimum-pair test needs a qualification. If the threshold rises on this particular request, the pair originally chosen as **successful** is still a successful choice whenever it is left free. Requiring coverage of every minimum-open pair includes a prefix leaving that very pair. Internal pairs are automatic instances of this argument. Single omissions follow by extending to an internal pair through that site. With $S$ empty use a terminal triple containing an internal pair, which cannot be collinear. This proves equivalence for a common menu.

For the first count directly try every pair of triples and keep the feasible ones. A single nonempty purchase can be defeated by an internal pair. Three whole radii always suffice. At six choose one actual edge per surviving demand, selecting a pair on each unmarked line. These edges are distinct. If there are $m$ demands and $o$ odd-degree vertices, a union of $q$ triangles with multiplicity must obey $3q\ge m+o/2$ by even degrees. Enumerate the representative pairs when the parity correction matters. This meets the plain upper witnesses everywhere. At $k=19$ a preliminary solver stopped at its conflict budget without deciding ten. The parity condition forced representative $df$ on $def$ and repeated edge $gh$. The repaired list has twenty decompositions in the discovery search and one archived nested witness already attains ten.

When the two-parent test could attain the plain count at $k=0,1,2,5$, the demands are exactly three times that count. For each surviving pair of early purchases enumerate exact covers by compatible triples serving three outstanding demands apiece. None exists. At $k\ge24$ every vertex has at least six mandatory pair neighbors. Two early triples meeting at a site would force all three sites of the third triple to be nonneighbors of that site, impossible. Membership in all three is already excluded. Thus the prefixes are a partition into three classes. A terminal omission must avoid one class. It can cover at most two cross-class edges for just one pair of classes. With all 36 edges this costs $3\lceil9/2\rceil=15$ and deleting one edge saves at most one. Charge $15-(36-m)$, with the representative of the remaining line included in $m$. That gives the last three entries.

All upper witnesses consist of actual triples with a compatible real parent, separately checked against the direct threshold tests. Several exploratory SAT cuts near the top ran out of their 15,000-conflict allowance. The degree and color arguments and archived witnesses resolve all of those cases. The final calculations require no solver for the claimed menu minima.

**Open.** Optimize a continuously selectable phase library under fixed input normalization. Price information supplied to the sender about the cap itself when it may be supplied only between purchases. Test the first counterexample against the same physical receiver with two simultaneously noisy, unlocated products.
