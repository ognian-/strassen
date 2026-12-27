# When partial release creates two intervals

Keep the [three jobs, public prices and four return permissions](campaign54_flags.md). The reference cost is $R=5+p+f$ and the fallback remains available. Distinguish two releases of arm 4.

* **Whole arm.** Charge $p$ again on transition from unused to used. As long as any job occupies the arm, its reservation continues.
* **Job.** The initial reservation covers the initial occupants together. Each subsequent job starting on arm 4 costs $p$, including a returning job whose share was released. Other jobs still using the arm retain their shares. If a commitment is canceled before starting there is no charge.

The prices 2 and 3 of the other arms are still paid once. Strict improvement means that all bills, including the initial answer, are below $R$. Write $a,b\in\{1,2,3\}$ for the limits on moves toward the outsider and on a return. Distinguish a return to the unresolved pair $S$ from a prearranged return to one named member.

## A sharp two-interval result

**Whole release gives exactly the same optimal bill as a purchase paid once** on all these experiments. **Job release can give two disjoint intervals and never more.** Here are exact tests for existence of two intervals for some nonnegative fees at an unresolved return. The pair is written in zero-based positions.

| Permission | Caps | Which pairs can split |
|---|---|---|
| Joint | All | $r=2,\ S=\{0,2\}$ or $r=3,\ S=\{0,1\},\{0,2\}$ |
| Drain | All | Every pair for both duplicates |
| Busy | $a+b\ge3$ | Every pair for both duplicates |
| First | $b\ge2$ | Every pair for both duplicates |

To see the upper bound, ignore injective serving assignments since they already cost at least $R$. A strict policy cannot start without 4 and then use 4. Both 2 and 3 were already bought, and the branch serving with 4 must also incur a mismatch. A partly started outsider job on 4 also occurs on the completed outsider branch. Thus an initially absent 4 only gives lower bounds on $p$. With 4 present initially every branch costs at least one $p$, giving only upper bounds and constant tests. Union over policies gives the two intervals, each adjacent to an end of the price axis. Under whole release a second charge requires dropping 4 entirely before using it again. The middle layout would then have bought both other arms, or in First be an unfinished layout. In either case reusing 4 after buying both makes the final branch too dear. A partial layout using a single remaining arm could evade that argument. The exhaustive test below includes such layouts and proves equality with the old optimum after minimization.

Here is a symbolic slice with one allowable move each way. Use Drain, $r=2$, $S=\{0,1\}$, and $H=h+g$. The entire strict region under job release is
\[
  p<2-f-H-2w\qquad\text{or}\qquad p>1+H+2w .
\]
The two undominated policies are
\[
 (4,4,2)\to(2,4,2)\to(4,4,2),\qquad
 (3,3,2)\to(2,3,2)\to(3,3,2).
\]
Their worst invoices are $3+2p+2f+H+2w$ and $6+f+H+2w$. The first return reuses exactly the share released on the first move. For $f=7/4$ and zero remaining fees the losing gap is $[1/4,1]$, including both ties. At $p=1/4$ the returning branch costs 7. At $p=1$ the initial and returning branches on the second policy both cost $31/4$. For $r=3,S=\{1,2\}$ at the same fees the gap is identical. The low-price return uses $(2,4,4),(2,2,4),(2,4,4)$, while the high boundary is forced on the **outsider** using $(2,3,3),(2,2,3),(2,3,3)$.

## Exactly when First and Busy separate

With the fallback included, **Busy can strictly lower the best bill exactly at an unresolved return with $a\ge2,b=1$**. In these cases First never beats the fallback. Elsewhere the minima agree for all fees, including all prearranged single-member returns. This applies to purchases paid once and both new prices.

Indeed write the initial layout in pair order as $(u,u,v)$. A strict return to the pair cannot use more than two arms in total across its own branch unless the final assignment matches every demand. With First and only one move remaining, changing to the other two-arm layout $(v,v,u)$ is impossible. The original layout would undo a started move. Bringing in a third arm on return needs it on the first started move. If that first move affects a pair member both pair members must change to that new arm. If it affects the outsider the pair cannot change. In either case both the completed outsider and the return have paid for all arms, so both need the same exact demand assignment. Its unique duplicate cannot include the outsider and also be exactly the original pair.

Busy can use $(2,2,4),(2,4,2),(4,4,2)$ in pair order, starting two moves and then moving the remaining job. All branches beat $R$ at zero fees and $p=0$. With one move allowed on each leg neither permission can switch all three jobs. Giving two moves on the return instead lets First finish the switch. This direction of the advantage depends on which cap is scarce.

## Full price certificate

[The enumerator](fiftyfive/releasebill.py) checks 1,944 rule settings. On each branch the coefficient vector $(d,e,c,m,l)$ means $d+ep+cf+mw+h+lg$. Keep a policy unless every row of another policy is coefficientwise bounded by some row of this policy. The minimum over retained maxima, including the fallback, is therefore exact. The [archive](../artifacts/campaign55/releasebill.json) gives 86 distinct coefficient tables. Each case lists table indices in Joint, Drain, Busy, First order, with paid-once, whole and job prices inside each. The named return is a singleton list. The tables decide every boundary by the weak or strict test directly.

Rational linear arithmetic checks price equality by asking whether either side can beat a common bar at most $R$ while the other cannot. To detect a split ask for success at zero and at $q$, with failure at some $0<p<q$ and identical remaining fees. Raising the common initial disclosure fee slightly preserves the two strict wins and opens a gap around any isolated failure. The archive retains all categories and explicit physical paths on both sides of the examples, including active branches. [Tests](../test_composition55_releasebill.py) replay the moves, legal serving times and invoices. As in the [renewal calculation](campaign55_thirdrent.md), the first move is a real time constraint. Summing the two caps misses a strict price difference even when the totals agree.
