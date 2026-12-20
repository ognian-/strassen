# Can the same products realize two spanning sets?

[XXVI register](campaign26.md) · [Starting populations](campaign25_matrix.md) · [Projection argument](campaign23_matrix.md#why-these-projections-work) · [Ledger](../artifacts/campaign26/ledger.json)

Each question concerns one labelled fifteen-product window on one of thirteen hosts, over the binary field. Can fourteen products give its tensor? Eight and nine refer to the largest cut dimension. **2,744 further rank-nine windows are excluded.** At rank eight every unforced representative has a conflict between its saved bases, but a change of basis is still possible. Keep all 1,043 windows open.

## When two quotient directions share a product

[Forced selection](twentysix/matrix.py) · [Unforced selection](twentysix/outer.py) · [Pair test](twentysix/cross.cpp) · [Forced records](../artifacts/campaign26/matrix.json) · [Unforced records](../artifacts/campaign26/outer.json)

A decomposition can be projected into the active subspaces, so the factors on each leg span its active space. Choose basis directions from these factors. If $x$ on one leg and $y$ on another occur on distinct terms, projecting away their two lines kills at least two terms. Thus a certificate that the double quotient needs more than twelve products forces those two directions, **if both chosen**, to occur on a single common product. This also prohibits either direction from being repeated. Join these pairs by edges. The entire connected component of any chosen direction in the induced graph must be realized by a single term. Two distinct directions on the same leg in that component are impossible. For instance, two failed edges to different directions of the same leg give a forbidden triple, even though neither edge alone prohibits the pair.

For 664 representatives collect the actual three bases saved in XXIV and XXV. Check independence and span again. Test each of the three pairs of legs on that single host. Of **127,248** pairs, 15,681 have direct covers at twelve or less. The [inner test](twentythree/forced.h) rejects 103,918 as choices on distinct terms. It tests a rank-eight cut after the two projections. On one of its other legs the directions surviving a further quotient at eleven must span. A direction dropping that cut's rank is granted passage. If the others still leave a proper span, the required cover is impossible. The 1,328 positive planted tests pass. All 664 saved triples of bases violate the component rule.

On each of the 121 forced representatives first take its saved forced projection, reducing the allowance to thirteen. In the remaining seven-dimensional leg the basis directions are distinct and require distinct products. Test all $\binom72$ pairs at eleven. Of 2,541 pairs, 1,436 have direct covers. Fifty exclusions, allowing a further forced projection at ten, hit **31** bases. Separately take the first saved second direction, then seek a spanning set of third directions. Test points outside the current accepted span until it fills the six-dimensional quotient or the 63 points run out. Every quotient reaches six, after a total of 564 rejected individual directions. This supplies no further window exclusion.

### How many basis vectors could be kept?

[Subset enumeration](twentysix/retained.cpp) · [Basis order](twentysix/retained.py) · [All counts and maximizing masks](../artifacts/campaign26/retained.json)

A post hoc search prices the conflict itself. Add vertices in increasing index order. Reject a branch if the newly joined component meets one leg twice. The condition persists under adding more vertices. Each surviving subset is visited once, including the empty set. On the forced leg a failed pair already repeats a leg. On three legs both direct and transitive conflicts count. The 7,073,766 surviving subsets give the following exact maxima **under this necessary test**.

| Saved directions | Largest compatible number | Representatives in that order |
|---:|---|---|
| 7 | 6, 7 | 31, 90 |
| 23 | 16, 17 | 8, 7 |
| 24 | 8, 9, 10, 11, 12 | 189, 219, 165, 59, 17 |

The archive includes the number, one example, intersection and union of all maximizing masks for each representative. Bits run in saved basis order, by leg. For 189 representatives retaining just a single full leg already attains the best total of eight. Thus changing a single direction would miss the obstruction by a wide margin. A surviving subset is not a decomposition.

[Independent replay](twentysix/verify.cpp) rebuilds the tensor and forced directions. For each cross-leg rejection it projects **every** direction on the recorded side and recomputes the allowed span using the slower [cut test](twentythree/replay.cpp) without the search index. The [check](../artifacts/campaign26/check.json) and [join](twentysix/ledger.py) cover all 103,968 pair certificates. There are 13,172,050 single directions in the cross-leg replays. The 50 forced certificates use budget eleven in 44 cases and ten in six cases. For each of 258 transported copies the join verifies the fifteen-term permutation, leg permutation and all three full row codes. The population remains 1,514 excluded, 222 sensitive and 821 automatic open.

## Rank nine

[Sampling](twentysix/nine.py) · [Fresh addresses](../artifacts/campaign26/nine.json) · [Lower pairs](../artifacts/campaign26/lower.json) · [Forced spans](../artifacts/campaign26/forced.json) · [Path replay](../artifacts/campaign26/replay.json) · [Continuations](../artifacts/campaign26/revisit.json) · [Outside directions](../artifacts/campaign26/outside.json)

Extend the original shuffle to 448 per host and rank triple, stopping at stratum exhaustion. Verify the census and each earlier sample prefix through 384. Of 3,264 new addresses the primary test excludes 1,228 by code 2, 45 by code 6 and 11 by code 8. On the remaining 1,980 the lower scan visits 12,868 pairs with 6,079 direct covers at twelve. It excludes 516. Of 918 survivors with nontrivial lower pairs the forced stage excludes 776. Replay those **1,292** lower and forced failures at their original addresses.

Give the 142 eligible new survivors and 332 older survivors the [next unused forced direction](twentysix/revisit.py) under the XXV preference. For 98 older cases there is none left. Of 376 trials, 208 give a spanning set and **96 fresh plus 72 older** give a separating functional. Reconstruct the accepted basis and test every point outside each separating hyperplane. This requires 15,872 outside directions and 2,107,764 fresh trials. The 3,622 plant checks stay separate.

Join by host and original mask. Exclusions at different stages are disjoint. There are **4,660 sampled open** and **5,918,895 open overall**. Unevaluated branches remain open. No sampling frequency enters the totals.

## Lifting the retained paths

[First sweep](twentysix/direct.py) · [Witnesses](../artifacts/campaign26/direct.json) · [Extended sweep](twentysix/splits.py) · [Every saved path](../artifacts/campaign26/splits.json)

A path fixes two projected directions and a **specific** expression in the double quotient, obtained by combining terms sharing the other two factors. Keep its $n$ products, choose arbitrary lifts of their factors, and fill the remaining tensor with at most $k=14-n$ products. A failure only rules out this particular route.

First take all 111 older and 95 fresh size-eleven expressions. Lift the second quotient, try all $2^{11}$ choices for these products and split the residual slice by binary elimination. For slice rank $r\le3$ try all $2^{11+r}$ first lifts of the enlarged expression. The 78,979,072 final inspections give 88 best costs of fifteen and 118 of sixteen under this procedure. Every retained upper witness reproduces the original tensor. These costs need not be globally optimal.

We then extended the test to **all 3,149** retained primary paths with a nonzero path count, a passing primary screen and $11\le n\le14$ in XXV and XXVI. This includes some addresses subsequently excluded by other tests. The next two arguments allow arbitrary residual decompositions within budget.

| Source | Projected legs | 11 | 12 | 13 | 14 |
|---|---|---:|---:|---:|---:|
| XXV | Same | 87 | 402 | 528 | 67 |
| XXV | Different | 24 | 168 | 292 | 9 |
| XXVI | Same | 68 | 423 | 543 | 63 |
| XXVI | Different | 27 | 170 | 268 | 10 |

**[Same leg](twentysix/splits.cpp).** Write the erased vectors as $u,w$ in projection order. Use the representative of $w$ with zero at the pivot of $u$. Each of the $n$ retained factors has independent choices of both binary coefficients. The residual is $w\otimes A+u\otimes B$. Vary each mask independently by Gray code, retaining only slices of rank at most $k$. Only 41,177 pairs survive. A projection fixing $u,w$ permits the residual factors to be taken in their span.

Each of $A,B,A+B$ must have rank at most $k$. If any two ranks sum to at most $k$, just split those two slices in the corresponding basis. Conversely, if one has rank $k$ and a decomposition exists, every term must contribute to that slice. The two other slices then partition those terms, so their ranks sum to at most $k$. As $k\le3$, the only unresolved case has $k=3$ and all three ranks two. Each rank-one term contributes to exactly two slices. Each slice must receive at least two, hence exactly two. In particular $A,B$ share a rank-one term $R$. In a minimal split of $A$ its factors belong to the column and row spaces of $A$. Try their nine nonzero pairs and require $A+R,B+R$ both of rank one. This is also sufficient.

**[Different legs](twentysix/direct.cpp).** Fix the lifts of the $n$ products. Write the residual as $A$ on the first quotient and last leg, tensored with $w$ on the second leg, plus $u\otimes B$. Use a fixed complement of $u$ to identify quotient vectors. Put $r=\operatorname{rank}A$. The minimum remaining length is
$$
r+\min_{v\in\operatorname{row} A}\operatorname{rank}(B+w\otimes v).
$$
Indeed, a decomposition must contain $r$ first factors independent modulo $u$, since projecting the first leg gives a flattening of rank $r$. Contract by a covector equal to one on $u$ and killing those factors. The resulting matrix is of the displayed form and uses at most the remaining terms. Conversely split $A$ minimally. The last factors span its row space. Choosing which of the $r$ first factors to shift by $u$ realizes every $v$, after which the remaining matrix can be split minimally. Thus the original elimination procedure is already complete at this threshold on different legs. It makes 87,719,936 final inspections across 968 expressions.

**No retained expression lifts within fourteen.** The [tests](../test_composition26.py) compare the residual algorithms with literal enumeration of rank-one sums on all 256 binary two-by-two-by-two tensors and all 64 mixed residuals of that size. The next freedom is to change the quotient expression itself, for example by replacing two products whose common factor permits a different rank-two split.
