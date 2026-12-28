# LVI · Buying ancestor pages and marked routes together

[Forecast](fiftysix/history_forecasts.md) · [LIV pages](campaign54_cuts.md) · [LV recorded paths](campaign55_inbank.md) · [Joint optimization](fiftysix/mixbank.py) · [Purchases and bills](../artifacts/campaign56/mixbank.json) · [Exhaustive small check](../test_composition56_mixbank.py)

## One service and three menus

For every start $x$ and $n=1,\ldots,14$ shortcuts return the minimum positive predecessor at that deadline reaching the same integer $y$ with the same ordinary count $n+s$. Every method first computes the current word and $2^n y=3^s x+B$. The incoming key is $(n,s,B\bmod3^s)$. The largest legal offset gives the answer. The panel verifies this by the first occurrence of $(y,n,s)$ in ascending start order **before** filtering.

Keep the [original predecessor tree](campaign55_inbank.md). Entering a key costs one visit, even for an empty subtree. Stop at weight zero. At each internal key remove the last bit and try the legal children. Installations can use any combination of the following options.

* A page for $(m,t)$ stores all $3^t$ residues at width $\operatorname{bitlen}(3^m)$ each. It suppresses every descendant of a hit, even on an empty residue. Construction costs $\binom mt$ words. Pack the payload across page boundaries and round once to bytes.
* A marked record at a **query root** stores an initial sequence of winning fork decisions. Follow those decisions without entering the siblings, until the record is spent or a page intervenes. A forced step still costs one visit. A record applies only to questions beginning at that key.
* A literal at the root stores the winning offset, leaving just the root visit. At most one root record, literal or marked, can be installed per key.

Each record costs 35 header bits plus the actual route length or the literal width, rounded up jointly per record to whole bytes. Charge the full unindexed root traversal once per construction, including when a page could help in building the record. This is the same trusted install contract as LV. The primary metric excludes dictionary reads, design, common forward work and the final witness walk. Exact replay compares the returned offset with the full-tree optimum at each queried key. No cross-query reuse is allowed except through installed entries.

Every menu pays the same fixed $512+112+8=632$ bits for the active reserve, page mask and termination byte. The baseline uses no index. At cap 1,024 the payload therefore has **392 bits**. The first menu allows only broad pages, the second adds marked fork decisions and the third also allows literal records. These reserve rules are held fixed even if the purchased record list is empty. Dropping the terminating byte would restore the older paid page cap of 400 payload bits.

## An integer certificate of global optimality over these menus

Mark every visit of every root tree with the set $M$ of **strict** ancestor pages that would save it. For the same visit record the index $j$ of the first fork at which its branch departed from the winning path, or zero if it never departed. Each query occurrence contributes unit weight. Thus a route of length $l$ saves exactly the weights with $1\le j\le l$ and $M$ disjoint from the installed pages. A literal saves every nonroot visit with that disjointness. This is an ordinary union, including on branches which will have no surviving leaf. In particular crediting both a page and a route for the same occurrence would overstate the benefit.

For fixed pages take each record's savings before installing any page and deduct its overlap with those already chosen. Subtract the root's full build visits once. At any one record width the longest offered route dominates shorter ones for this tariff. Discard nonpositive gains. With $b$ bytes still available at most $q=\lfloor b/5\rfloor$ records can fit. At each width it suffices to keep the $q$ highest gains on **distinct** roots. A solution using a lower one has at most $q-1$ other occupied roots, leaving a retained substitution at the same width. Ties are arbitrary. A dynamic program on roots and byte capacity takes the maximum of omission and each one-record purchase. This proves the residual optimum. It also gives an upper bound when computed **without** any selected page, since later pages can only decrease each root gain.

For page selection start with the entire unserved list of ancestor masks. At a search node the marginal gain of page $i$ is its still-uncovered weight minus its whole build cost. The code counts each binary place of the aggregated weights by bit-set intersections. Discard negative or zero marginal pages and unaffordable pages. For each remaining record allowance, bound further page savings by fractional knapsack on these marginals in the leftover bits. Marginals can only decrease under further selection, so this is an upper bound even when the pages overlap. Sort by decreasing gain per bit. Sizes are at most 856, so unequal densities differ by at least $1/856^2$. Scaling by $2^{30}$ and flooring preserves their order. Round the fractional gain down since the objective is integral.

Add the unconditional record optimum at that allowance and the gain already earned. Only the first allowance attaining each new record value is needed. If no such bound improves the incumbent, prune. Otherwise try including and excluding the first page. When no useful pages remain, recompute the exact residual record optimum. An optimum using no literal transfers to the fork menu, and a purchase of pages alone transfers to the most restrictive menu. Zero search nodes in the archive indicate this transfer of a proved optimum.
## Filtered bills

Run the [LV workload](campaign55_inbank.md#actual-deadlines-versus-a-filtered-workload) first. Use all starts 1 through 4,096 and all fourteen request lengths, without a terminal cutoff. For the old filter take starts 4,097 through 8,192 and require $y>4096$. For the fresh filter take starts 8,193 through 12,288 and require $y>8192$. The three cohorts have respectively 57,344, 20,321 and 17,986 requests on 6,103, 2,756 and 2,580 distinct keys. No kept request in either filter has an optimal predecessor below its start interval. The unindexed bills are 2,217,629, 417,769 and 367,972.

The frozen policy below fits the full menu on the original cohort. It buys **only pages** at all three caps. Reuse the indicated purchases and pay their original build charge again on each filtered batch. The three right columns optimize anew on the test requests, respectively using pages, including marked routes too, and allowing all records. Values include construction and visits.

| Filter | Bits | Original optimum | Frozen | Pages | With routes | Full |
|---|---:|---:|---:|---:|---:|---:|
| Old | 1,024 | 1,219,186 | 297,142 | 283,803 | 283,803 | 283,803 |
| Fresh | 1,024 | 1,219,186 | 267,550 | 254,409 | 254,409 | 254,409 |
| Old | 1,424 | 1,057,609 | 280,255 | 262,254 | 261,999 | 261,999 |
| Fresh | 1,424 | 1,057,609 | 253,654 | 235,603 | 235,218 | 235,092 |
| Old | 1,488 | 1,045,360 | 274,469 | 261,834 | 261,433 | 261,298 |
| Fresh | 1,488 | 1,045,360 | 248,023 | 235,299 | 234,455 | 234,455 |

The [predeclared comparison](fiftysix/history_forecasts.md) on the fresh batch gives a **13,141** loss against refitted pages at 1,024 bits. The initial six pages cost 34 to build. The replacement seven cost 21, using 1,008 total bits. On the original batch the extra termination byte costs 5,275 against the LV page optimum even with no record installed. The two higher caps are exploratory. We looked for budgets where the specialized records could matter after buying pages.

### Why the larger optimum returns to route decisions

On the fresh filter, at the two higher caps the displayed full-menu optima use the same nine pages
$$
 (1,1),(2,1),(2,2),(3,2),(3,3),(4,3),(5,1),(5,2),(5,3).
$$
At 1,424 a six-byte literal on $(8,5,149)$ beats the five-byte route there by 126. With the same installed pages the route takes four visits, the literal takes one, and there are 42 hits. At 1,488 **three five-byte routes** fit on $(8,5,r)$ with $r=149,176,179$. One six-byte literal and two such routes would exceed the cap on these pages. The route optimum has build 130 and visits 234,325, with 129 marked requests.

Each route stores five winning fork bits, all one, coded with a leading one as 63. At 149 and 176 the first three moves follow odd children into the installed $(5,2)$ page. At 179 they visit $(7,4,17)$, take a forced even move, then reach $(5,3,22)$. In each case a page ends the run before the last stored bit is needed. The tail bits cost nothing extra within that byte. This is a joint optimum even though some stored bits have no marginal value. The archive gives one optimum per menu and makes no uniqueness assertion.

The 844-unit saving over every page-only bank at that cap allows a direct reverse test. A charge $c$ per marked hit still leaves this bank strictly better than page-only service when $129c<844$. A positive directory surcharge on **every** request would instead need to obey $17986c<844$ for that same guarantee. These thresholds apply to these purchases. Reoptimizing with a new tariff may change them. The overlap count describes which gains can coexist, and the request tape determines how much a measurement of that overlap is worth.

Run `python -B -m composition.campaign56 mixbank` and `python -B -m unittest test_composition56_mixbank`.
