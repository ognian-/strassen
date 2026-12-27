# LV · A count receipt at the second reset

[Three prices](campaign54_renewals.md) · [Client and original rules](campaign53_renewals.md) · [Scope](campaign55_plan.md)

## Choice before the calculation

Follow all four original reads, the first two disjoint. Only reads three and four can reset. At the second reset, let the last logical count on $x$ use one earlier **paid count** on $y$. Both questions must satisfy the original splitting and variable-position restrictions where they occur. If $y$ is a proper subset of $x$, only count the difference $z=x\setminus y$, then add the registered $y$ answer. If $x$ is a proper subset of $y$, allow subtraction by counting $z=y\setminus x$ on ordinary positions. In both cases $z$ must itself be a legal varying count, with the original compulsory digit exception, and must be smaller than $x$. Charge $|z|$ instead of $|x|$ contacts. Setup, quota, certificates, overlap and mark prices remain on the logical instruction $x$. Thus a receipt authorizes a repeated request without pretending to have read a new position twice. Reading exactly the same mask again would have only one answer on that branch.

Compare no receipts, the previous receipt alone (its address is still in the reset register), and any named receipt. In this last model a node may select the old instruction by its ordinal in the route. Count the disclosure between the two games at zero, then one unit at its actual branch. Compare receipt retrieval tolls zero through two, the last covering a fixed-width ordinal. The controller already sees the answer history and all installed instructions. The only new right is to have a named paid answer honored by the physical reader. An anonymous token entitling the user to redeem *any* of three past answers for free would already confer this right.

Use the original masks, the one-digit deletion, all masks giving the original child sets, and unrestricted trees. Test all seven mark allowances and the old release, waiver and preload prices under the original 18-unit path cap. Seek the first nonnegative integer tariffs in LIV order and check continuous boundaries. I expect at least one price change upon reuse in the full model. Identity of a pre-reset count might matter even if a last-answer receipt costs nothing. Any stronger operational interpretation would require its own read and storage rules.

## Exactly where the older address changes the answer

Use [game 14](campaign53_renewals.md#physical-rules-and-edits), 162 candidates, one-reset certification, compulsory quota three, total marks at most $m$, and worst height 18. Minimize edits on the entire reachable tree. Write $(R,W,P)$ for release, waiver and per-flag preload fees, $t$ for redeeming a count and $h$ for disclosing the game. All five are nonnegative real numbers. Every path discloses once. Let $N$ denote the minimum with named receipts, $A$ the minimum with only the previous receipt, and $P_N$ the minimum allowing named receipts but at most one type of edit. Take the empty minimum as infinity. The joint question asks where $N<\min(A,P_N)$. This requires both the older address and mixing.

**With unrestricted questions the entire strict region is**
$$
 m=2,\qquad 0<R\le1,\qquad 6<W\le9,\qquad t=h=0.
$$
$P$ is arbitrary. Seven edits suffice. Every previous-only policy and every pure named policy fails. There is **no** unrestricted strict comparison in which both sides are feasible. The first integer triple in order of maximum, sum and lexicographic value is $(1,7,0)$, or $(1,7,1)$ for three positive prices. The continuous infimum of the maximum fee is six, unattained.

In [the programs](../artifacts/campaign55/receipts.json) use `rules.full.plans` row 303 counting from zero. On answer histories $(1,1,1),(1,1,2),(1,2,2)$ the first three masks are $528,262,898$. The fourth asks $406$ by adding the paid count on $262$ to a new count on $144$. This saves three contacts each time. The same logical program with fresh contacts has height 21 at zero fees. Four releases and three waivers give the new height
$$
 h+\max(9+W,\ 17+R,\ 18+t).
$$
Hence even an arbitrarily small fee on disclosure or redemption defeats **this** program. At $R=0$ row 224 uses three releases, and for $W\le6$ row 266 uses six waivers, both without a receipt when $h=0$. The exclusion of all other winning regions uses the finite calculation below.

The two separate conditions give different answers. At $(2,4,1)$ with two marks and free disclosure and redemption the older address buys four edits against five, but a pure policy also attains four. At $(1,5,0)$ the mixed minimum is four against five for pure, even with only the last receipt. At four marks and $(0,1,0)$ with $h=1,t=0$, a named pure edit beats two last-receipt edits. Thus disclosure does not kill every use of a receipt.

## Restricted trees

Keeping the original masks, or allowing every replacement preserving the child sets, yields **no** joint strict region. With only deletion of the compulsory digit allowed among replacements preserving the groups, impose
$$
 h=0,\qquad R>1,\qquad R+t\le2.
$$
Add the condition from the table. These give exactly the three nonempty cases. The integer comparison in the last columns sets $t=h=0$.

| Marks | Additional condition | First $(R,W,P)$ | Edits $N$ versus $A$ there |
| ---: | --- | --- | --- |
| 1 | $R+W\le2$ or $W+P\le2$ | $(2,0,0)$ | 6 versus 8 |
| 2 | $W\le2$ | $(2,0,0)$ | 5 versus 7 |
| 3 | $1<W\le4$ | $(2,2,0)$ | 5 versus 7 |

Pure policies fail throughout these regions. Above one mark even the previous-only policy can fail, for example at $(2,2,2)$ for two or three marks. At $R=3/2,t=1/2$ the same edit comparisons as in the table still hold with the indicated $W,P$. Every integer $t\ge1$ eliminates the strict gain. This is a genuine difference from the unrestricted threshold at zero. In rows 3, 11 and 23 of `drop`, after $(2,1,3)$ both revealed games use the first receipt on $784$ and subtract the count at $16$ to deliver $768$.

**A fixed name suffices.** Across all strict regions an optimal policy can always redeem from a *single* designated address, the second on unrestricted trees and the first on deletion trees. No runtime ordinal selector between old addresses is forced. One must still have access to that particular count. If identity means a dedicated route bit that changes from one redemption to another, this test gives a negative result. Restricting redemption to the latest address and discarding the earlier answer history altogether would be different constraints. The controller here knows the history in all cases. A lower bound against all encodings of anonymized histories remains outside this model.

## Why the enumeration covers every fee

In an unrestricted last question, an older receipt $y$ without the compulsory digit is dispensable. Replace the logical instruction $x$ by $z=x\mathbin{\triangle} y$ and skip redemption. The old count is constant at this node, so the new count gives exactly the same child sets, possibly reversed. In the addition case every digit of $z$ belonged to $x$. In the subtraction case $z$ has no distinguished digits. The quota decision therefore stays the same and required flags cannot increase. The old instruction was a reset, so any change of reset status can only save marks. Retain exactly the needed flags on this last read. A release or preload cannot help there. This replacement can fail under restricted instructions, where we try all ordinals.

Only one of the first two masks can contain the compulsory bit $256$. The [unrestricted recursion](fiftyfive/_receipts.cpp) remembers that mask and its ordinal until the third question either rules out a second reset or leaves it as a possible receipt. If a noncompulsory bit of the saved mask becomes constant, neither legal $x$ nor legal $z$ can contain it. Later candidate sets can only shrink. The third receipt, when eligible, already equals the used mask. This proves the sufficiency of the stored data. For any legal redemption the bare count on $z$ also certifies the old last-read floor ignoring quota, warmth and marks. Its setup cannot exceed that of $x$. Hence the [penultimate pruning](fiftythree/renewals.cpp) remains valid. Pair conflicts only eliminate candidates. Every surviving terminal must serve the whole set.

At each continuation keep total marks, total edits, a permission mask, a complete preorder program and the maximal path vectors $(b,r,w,p,s)$ giving height $b+rR+wW+pP+st+h$. The permission bits are 1, 2, 4 for the three edits, 8 for any receipt, 16 for a pre-reset receipt. At a branch add the counts, union the permissions and combine the path lists by union. Add the common charge to each path. Nonnegative fees allow erasing any path dominated coordinatewise by another. A competitor using no more marks or edits and a subset of the permissions can replace a program when each of the competitor's paths is bounded by some path of that program. These comparisons persist through any parent or sibling. This computes the minimum and retains witnesses. It does not enumerate every tied program. Program words use zero for a terminal, $-2$ for disclosure and $4096j+4x+k$ for ordinal $j$ (zero for a fresh read), logical mask $x$ and retained flags $k$.

The unrestricted search has 3,751,032 memoized continuation states and 19,516,889 last-question sets with stage. An [independent replay](fiftyfive/_receiptcheck.py) reconstructs the logical and difference count buckets from the original observations, checks the constant redeemed answer and recomputes every path charge. It also solves the three restricted programs independently in Python. The [tests](../test_composition55_receipts.py) strip the ordinals, run the old scan, then apply the credits back to the actual histories.

| Tree class | LIV plans | Current plans without redemption | All retained |
| --- | ---: | ---: | ---: |
| Fixed | 9 | 9 | 13 |
| Deletion | 31 | 30 | 41 |
| Same groups | 92 | 86 | 90 |
| Unrestricted | 510 | 410 | 668 |

After collapsing the earlier before/after permissions, every old row has a weakly cheaper row without redemption and conversely. This restores all [LIV three-fee regions](campaign54_renewals.md) at $h=0$, including the two-mark four-edit threshold $10/3<W\le6$ and the five-edit threshold $5<W\le6$ with their respective release and preload conditions. A common positive disclosure charge just tightens the cap.

For each eligible mixed plan with $e$ edits and an older receipt, [exact linear arithmetic](fiftyfive/receiptfees.py) intersects all its path inequalities with the condition that each previous-only or pure plan of at most $e$ edits violates some inequality strictly. The union is exactly the joint strict region, since any optimal strict plan has these properties and a cheaper named plan cannot undo strictness. Checking the symmetric difference with the displayed regions includes all boundary faces. Across all qualifying rows the sole unrestricted row is 303 and all qualifying deletion rows redeem only the first address.

The [integer table](../artifacts/campaign55/receiptfees.json) also tests all triples through 19, which already disables a charged edit. Each nonempty entry lists $t,h,m$ and six comparisons in order. These test $N<A$, $N<P_N$, both, both with no advantage of mixing under the last-only rule, improvement by a last receipt over none, and both with $A$ finite. Each comparison gives the number of triples, first triple, five bills (named, last, none, pure named, pure last) and a winning row. A bill of 999 is impossible.

The [loss experiment](campaign55_savedcount.md) varies when the first reply reaches the later selector. Here the reply is known but its physical use can lapse. In reverse, the redemption rule motivates charging for a saved address in the loss test. Site 3 there admits a feedback advantage even though the same reserve is installed on every path. Both tests thus separate the price of an address from the value of conditioning on its answer. The next comparison would give a single receipt register a write cost *before* one knows whether its named count is going to help.
