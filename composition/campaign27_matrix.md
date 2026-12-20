# Campaign XXVII · Changing the quotient expression

[Register](campaign27.md) · [Pair test](campaign26_matrix.md) · [Projection argument](campaign23_matrix.md#why-these-projections-work) · [Updated ledger](../artifacts/campaign27/ledger.json)

The question is local to a labelled fifteen-product window over the binary field. Can its tensor be expressed with fourteen products? A conflict conditional on a chosen basis, and a failed lift conditional on a quotient expression, leave other choices open.

## Rank eight

[Exchange generator](twentyseven/matrix.py) · [Projection tests](twentyseven/exchange_basis.cpp) · [Addresses and failures](../artifacts/campaign27/matrix.json) · [Third and fourth subsets](../artifacts/campaign27/retained.json)

Use the original host, mask, forced direction where applicable, basis order and the actual maximizing subset from XXVI. Verify each new vector is outside the retained span of its leg. A failed projection of two directions on different legs requires a common product. A connected component can therefore contain at most one direction per leg. Two distinct directions on one leg must occupy distinct products. These conditions apply to directions taken from an actual decomposition after restricting the factors to the active spaces.

**Forced queue.** First project out the forced term, giving allowance thirteen. In the 31 failed seven-dimensional bases keep every compatible six-subset of the saved basis. There are 48 such subsets. Replace the missing vector by its sum with each nonempty subset of the six. Of the 3,024 exchanges, 2,892 fail the single additional projection at twelve. Among the rest 58 fail a pair test at eleven, allowing an additional forced projection at ten. **74 complete bases pass on 20 representatives.** Each pass uses all six pair tests against the retained directions. The original 90 bases without a failed pair remain available.

A larger test gives a further obstruction. In each of the 164 passing bases take every three-subset and four-subset on the same leg. These distinct terms can be projected away jointly for allowances ten and nine respectively. Update the remaining vectors after each pivot. A cheap explicit cover passes. Otherwise use the [cut tests](twentyseven/retained.cpp) at ranks where the certificate applies. There are 39 reported failed triples on 25 bases, seven old and eighteen new. The four-subset test finds no further failure. There are **139 surviving bases on 103 representatives**, including 56 new bases. The other 18 representatives might still work with different bases.

**Unforced queue.** On each of the 664 representatives keep the archived maximizing set. For every omitted vector, try adding its sum with the first different vector of that leg in the saved order. Test against retained vectors on other legs and extend the component of the new vector after each failed projection. Stop on a repeated leg. Among 8,951 trials and 19,037 tested pairs there are 17,623 failed projections. **Sixteen trials on fourteen representatives** extend the prior maximum by one under this rule. This is a fixed elementary search. In particular it does not exhaust the choices of the summand or the prior tied maxima.

The [packing comparison](campaign27_recovery.md#from-edges-to-whole-families) explains why a different calculation is needed beyond the edge dual. The [prior replay](twentyseven/check.py) runs the independent span checker on all 103,968 prior failures. The [new replay](twentyseven/outer.py) reassembles all 20,573 reported failures on the exchanged vectors, checks all points in the indicated active spaces for span failures, and recomputes components independently. The [ledger](twentyseven/ledger.py) verifies the three row codes and original product permutation on every copy. **All 1,043 windows stay open.** No basis-dependent rejection is transferred as an exclusion.

## Rank nine

[Sampling](twentyseven/nine.py) · [Primary](../artifacts/campaign27/nine.json) · [Lower](../artifacts/campaign27/lower.json) · [Forced](../artifacts/campaign27/forced.json) · [Replay](../artifacts/campaign27/replay.json) · [Next directions](../artifacts/campaign27/revisit.json) · [Outside the accepted span](../artifacts/campaign27/outside.json)

Extend the original shuffle to 512 per host and rank triple, stopping at exhaustion. Recheck the census and each earlier prefix through 448. Of 3,264 new addresses the primary test excludes 1,256 by code 2, 34 by code 6 and 16 by code 8. The 1,958 remaining cases use 13,250 lower pairs, including 6,413 direct covers. This excludes 480. Of 898 eligible survivors another 757 fail the forced screen. Replay all 1,237 lower and forced failures.

Continue from the 141 eligible new and 306 old survivors, skipping all previously used directions. In 106 cases there is no further direction on that list. Of the 341 actual trials, 171 give a spanning set and **96 fresh plus 74 older** give a separating functional. Reconstruct the accepted basis and test all 14,912 points outside the reported separating hyperplanes, using 2,170,253 fresh trials. The 3,355 plant checks are separate.

Join by original host and mask. The disjoint stages exclude **2,713 additional windows**, leaving **5,211 sampled open and 5,916,182 open overall**. The totals count addressed exclusions. They do not extrapolate frequencies to the untested population.

## A different rank-two decomposition before lifting

[Generator](twentyseven/resplit.py) · [Residual test](twentyseven/resplit.cpp) · [Every path](../artifacts/campaign27/resplit.json) · [After recombination](../artifacts/campaign27/shorter.json)

For each saved path fix its double quotient and first verify the displayed expression. For two products with a common factor, suppress that factor and replace
$$
 a\otimes b+c\otimes d
 \quad\text{by}\quad
 (a+c)\otimes b+c\otimes(d+b)
$$
in both orders. These and the original are the three unordered decompositions obtained by changing the basis of a rank-two binary matrix. Pairs with a second factor in common have already been merged. Check every transformed tensor in the original coordinates of the quotient. Process length eleven first, including all 206 prior controls.

| Length | Original XXV–XXVII paths | Ordered replacements |
|---:|---:|---:|
| 11 | 320 | 1,314 |
| 12 | 1,756 | 9,094 |
| 13 | 2,398 | 14,574 |
| 14 | 221 | 2,522 |
| Total | 4,695 | 27,504 |

The 4,695 include all 3,149 old failures. **None of the 32,199 expressions lifts within fourteen.** In an additional pass 2,758 replacements shorten under the same deterministic merging rule. After deduplication within an address, test 106, 758 and 515 expressions of lengths eleven through thirteen. All 1,379 also fail. An arbitrary second change of basis is still open.

### Two independent masks, one interaction

Each quotient product receives either lift on each of its two affected coordinates. Write $k=14-n$. For two directions on the same leg use the [three-slice criterion](campaign26_matrix.md#lifting-the-retained-paths), including the exceptional three rank-two slices. On different legs write the two vanished lines as $u,w$ and the remaining space as $E$. Fix complements. The residual after lifting has three parts
$$
 A\otimes w,\qquad u\otimes B,\qquad u\otimes w\otimes c,
$$
where axes are restored to their original order, $A,B$ use the respective complements and $c\in E$. The first two depend on separate binary masks. Only the last vector uses their overlap, adding the $E$ factor of every doubly changed product. Traverse both lists by Gray code, retaining only ranks at most $k$.

For fixed masks let $r,s$ be the two matrix ranks, and $P,Q\subseteq E$ their last-factor spaces. The exact residual price is
$$
 r+s+\mathbf1_{c\notin P+Q}.
$$
For an upper witness split the two matrices minimally and add the vanished directions on the complementary legs to absorb any chosen vector in $P+Q$. A remaining vector takes one product. For necessity, in any rank decomposition choose $r$ terms whose first factors project onto a basis of the column space of $A$ after projecting the ambient first space down to that column space plus $u$. A functional equal to one on $u$ can kill those $r$ first factors. Contracting leaves $B$ with the extra row $c+p$ for some $p\in P$. Its rank is at least $s$ and is $s+1$ when $c\notin P+Q$. This also explains why independently taking the two smallest ranks would be insufficient. The implementation verifies the entire original tensor before accepting any proposed fourteen-product expression.
