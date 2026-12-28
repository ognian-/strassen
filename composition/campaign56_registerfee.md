# LVI · When to write the one receipt

[LV prices and syntax](campaign55_receipts.md) · [Scope](campaign56_plan.md) · [LV checker](fiftyfive/_receiptcheck.py)

## Choice before the run

Keep the four physical questions, total mark limits, path cap 18, all three edit costs, a retrieval fee $t$ and one game disclosure bill $h$. A single initially empty register can save the current receipt after seeing its count and before the next answer. It can replace an old receipt at the same nonnegative fee $u$. Its sole use is a paid redemption at the second reset. Include request 3 in the same tariff, with a separate control where the latest remains available in the reset register. The address and game are public controller data, so charge no extra pointer bits beyond these fees. Compare fixed permissible ordinals and branch-dependent choices, including use of the first answer to decide. Test the original restricted trees, then the unrestricted tree over continuous fees. I predict at least one branch-dependent improvement somewhere on restricted questions, but expect positive write fees to eliminate the unrestricted joint strict region of LV.

## A fixed ordinal always suffices

**No advantage from choosing the ordinal after the first answer**, over all the tariffs and all mark limits $m=0,\ldots,6$. This refutes the first prediction. The best **ordinal** can change between tariffs. The proof compares a fully dynamic register, which can overwrite itself whenever a new answer arrives, with the best of three static rules. In the static rule only one predetermined answer number is eligible. The controller still chooses whether to save it when it arrives. Dynamic choice after the first answer lies between these models. All bills and permissions are those of [LV](campaign55_receipts.md#choice-before-the-calculation).

For fixed instructions, all replacements preserving the child sets, and unrestricted trees, a stronger pricing identity holds. Take the corresponding **named** LV minimum at lookup toll $t+u$. The result exactly equals the minimum with one register and the actual earlier write bill. This holds also under each restriction on permitted edit types, or with only the previous receipt available. Thus in the unrestricted case, the joint strict region where the minimum beats both previous-only access and any single type of edit is
$$
          m=2,\qquad 0<R\le1,\qquad 6<W\le9,\qquad t=u=h=0.
$$
Here $R,W,P$ are respectively the release, waiver and per-flag preload fees. The optimum uses seven edits and can fix ordinal 2. At every such point both restricted competitors fail. Positive installation cost or positive disclosure cost destroys this particular advantage. As in LV the fixed original trees and arbitrary replacements preserving the child sets have no joint strict region.

### The deletion tree distinguishes installation from redemption

With the original instructions or deletion of the compulsory digit preserving the child sets, take
$$
           h=0,\qquad R>1,\qquad R+t+u\le2 .
$$
Add the condition in the table for the corresponding mark budget. These give exactly the three joint strict regions. All use ordinal 1.

| $m$ | Additional condition |
|---:|---|
| 1 | $R+W+u\le2$ or $W+P+u\le2$ |
| 2 | $W+u\le2$ |
| 3 | $W>1$ and either $W+u\le2$ or $(u=0,\ W\le4)$ |

For example, with $R=3/2,W=1/2,P=3$ and one mark, an extra $1/4$ on the lookup preserves strictness at $u=0$. Moving that same charge to installation loses strictness. The principal branch of row 3 in [the archive](../artifacts/campaign56/registerfee.json) has fees
$$
 h+\max(16+R+t+u,\quad16+R+W+u,\quad18).
$$
The second path already bought the receipt it never uses. At three marks the longer interval up to $W=4$ comes from row 23 with an $18+u$ path. A positive write fee of any size removes that row.

## Why this covers the continuum

A successful redemption requires a preceding write. Lower bound its path by charging $t+u$ at lookup and waiving the cost of unused writes. Further relax to a register holding every receipt. This is precisely the old named envelope. Its finite antichain retains the number of marks and edits on the whole tree, allowed edit types, any lookup and any lookup older than the last one. Path charges record all maximal vectors $(b,r,w,p,s)$ for a bill $b+rR+wW+pP+s(t+u)+h$. Disclosure occurs once on every path including early stops. Use the existing [LV enumeration](fiftyfive/_receipts.cpp), which covers all permitted instructions.

For the converse, replay the retained programs with writes at their proper dates. A write of answer $i$ is needed precisely when a subsequent branch in the remaining subtree can request that ordinal. Before the next count the controller already has the current answer and any intervening compulsory disclosure. At a count node immediately following answer two, demands for both one and two in that subtree are incompatible with a single register. At a disclosure before the count these demands may differ between branches. Saving the latest receipt can wait for the leaf instruction. An earlier purchase adds its fee to **all** paths through the point of purchase. The [replay](fiftysix/registerfee.py) computes vectors
$$
 (b,r,w,p,s,y,z),\qquad b+rR+wW+pP+st+yu+zv+h
$$
where $y$ counts writes of one and two, and $z$ writes of three. Take $v=u$ in the principal result. Stored lookup costs of logical instructions are unchanged. Replacing a count by its smaller difference must still produce exactly the prescribed child sets, reversing their order on subtraction.

For each old lower-bound row, on its whole feasible fee region, take the union of the feasibility regions of fixed-ordinal programs with no greater marks, edits or required permissions. In the fixed and child-preserving models no old row even needs ordinal 1 or 2. In the full model 34 out of 668 rows require an older receipt. For the other rows redemption and installation are on the same path exactly when needed. For each of the 34 test the lower-bound conjunction of path inequalities against the **negation** of the union. All 34 are inconsistent over nonnegative reals. In five of them one cannot use just that row unchanged as the fixed-ordinal certificate, including three rows with two ordinal numbers. This step uses exact linear rational inequalities. A single observed optimizer at an integer fee would not suffice.

The old envelope can be strict on the deletion trees. Recompute those by the [independent restricted recursion](fiftysix/registerfee.py) over every permitted mask and flag setting. Keep the ordinal set in the permission bits, so that discarding a dominated subtree cannot create a new demand or an earlier purchase. At a fork add marks and edits, union the permissions and merge maximal path vectors. Add the common write only after merging the child demands. Of 42 retained rows, 30 buy nothing, eight buy only the first receipt and four buy only the last. Thus all are static. The [comparison panel](fiftysix/slotprices.py) tests both directions of the displayed formula by symmetric difference of feasible regions. It also checks the comparison when the previous receipt is already stored for free.

A full unrestricted native re-enumeration was started before this proof. It was retired during a thermal interruption. The antichain argument above replaces that search on the entire requested tariff and policy domain. No exclusion depends on a stopped run.

## Separate control with the latest receipt retained

In this variant $v=0$. The fixed-ordinal comparator may use the retained latest plus **one** chosen older ordinal, the same physical capacity as the dynamic policy. It again suffices. For fixed and child-preserving trees the old antichain contains only no-receipt or latest-receipt winners. For the deletion tree the table above still applies. For unrestricted instructions use [the last-count replacement](campaign55_receipts.md#why-the-enumeration-covers-every-fee). If the older count lacks the compulsory digit, asking its difference from the new instruction directly leaves exactly the same child sets. In the addition case this can remove only dispensable positions. In the subtraction case the difference has no marked digits, so neither the quota nor the other charges increase. Any now-unused save can be suppressed. The first two masks are disjoint. Since the root is fixed, only the first or only the second can contain the compulsory bit on this entire tree. This proves the claimed absence of a selector gain. The unrestricted money minimum in this control is bounded between the old named minima at $t$ and $t+u$. The equality formula above is for the single paid register. We do not derive an exact fee surface for two simultaneous storage locations.

These results separate the information needed to implement a command from the cost of retaining it. Applying the price of a realized lookup to every installation predicts the unrestricted optimum exactly by a change of **whole programs**. Applying it on just one inherited tree can miss the cost of an unused write. In reverse, the retained question itself imposes a global ordinal restriction through disjointness. A useful next test is a fifth instruction with two feasible redemptions, where a newly saved answer may displace a still useful one. Retain the timing and compare a fee on first installation alone with a fee at every write.

[Witness programs](../artifacts/campaign56/registerfee.json) · [Coverage and comparison checks](../artifacts/campaign56/slotprices.json) · [Independent activation tests](../test_composition56_registerfee.py) · [Interior and boundary charges](../test_composition56_slotprices.py). A lifted row ends with its index into the same LV family. Deletion rows contain the complete program. In the fee check, each lifted early row gives its index, number of candidate replacements and whether one must consider a different row or exclude that row for mixing ordinals. Each positive deletion comparison lists existence of a strict point with positive write cost, positive disclosure, positive lookup, a finite rival, and both write and disclosure positive, in that order.
