# Exchange before searching for ten new columns

[Overview](campaign60_rightsets.md) · [Prediction](sixty/rightsets.md) · [Reductions and reconstruction](sixty/rightsets_rank.py) · [Joint search](sixty/rightsets_ten.cpp) · [Ledger](../artifacts/campaign60/rightsets_rank.json) · [Controls](../test_composition60_rightsets_rank.py)

## Scope and answer

Use walk 19 over the binary field, exactly fifteen nonzero terms, counting lists up to reordering. Retention means the same $yz^\top$ column of one of the [132 original thirteen-term lists](../artifacts/campaign52/split.json). Its first label $x$ may change. The price attached to a known list is a separate question.

**The 387 known lists are complete with at least five retained columns.** Equivalently, on this tensor every binary fifteen-term lift with five or more retained columns lies in the nine previously reached residual spans after the compulsory term is removed. The classification is an exhaustive computation using the three earlier reductions. It leaves open lifts farther than this and other fields.

## A basis change eliminates 5,400 of 5,511 tests

Apply three earlier results, retaining their original hypotheses.

* [LVII](campaign57_rightsets.md#five-retained-columns) excludes any span of at most fourteen actual dyads containing the target slices and five original dyads. Hence the fifteen columns have to be independent.
* [LIX](campaign59_gocstep.md#a-compulsory-isolated-term-beyond-the-known-components) forces the isolated term $(195,32,6)$ and puts every other term on $\eta(y)=\xi(z)=0$ with binary masks 54 and 4.
* [LVI](campaign56_sevenlabels.md) lists all 322 solutions retaining six or more. [LVIII](campaign58_rightsets.md#ten-independent-columns) gives 57 plus eight additional lists by flips. Keep all 387 in the comparison.

Remove the isolated term from the target. Write $Q$ for the eight-dimensional span of the nine remaining slices. On each original list remove the isolated **column**, retaining the set $G$ of twelve independent columns. Choose four $B\subset G$. There are 5,511 distinct such sets in the union of the 132 choices of $G$. Set $H=Q+\langle B\rangle$. In 5,400 cases **some** $G$ containing $B$ has another column $d\in H$.

Suppose a solution exists. Its fourteen unmarked dyads span a space containing $H$. If $d$ is missing, expand it in this basis. Since $G$ was independent, the expansion contains a dyad outside $B$. Exchange it for $d$. Solve for all first labels afresh and restore the isolated term. This gives at least six retained dyads. A zero first label would allow deletion of a column while retaining at least five, violating LVII. Thus the new list is among the 322, with exactly the **same residual span** as the original solution.

That observation would fail for a search that priced only the first basis found. Here exhaust the entire span. Among all 387 controls there are just nine distinct fourteen-dimensional residual spans. In each, inspect the $2^{14}-1$ nonzero vectors for matrix rank one, form every independent fourteen-element subset and recover the unique first labels. These nine complete searches together give exactly the 387 lists again. No change of basis inside these spans can add another list. All counts use canonical binary row spaces and the actual unreduced target. The test also allows replacing several members of $B$ at once by testing all $G$ against every $H$. It gives the same 111 exceptions, comprising four distinct spaces at dimension nine and 73 at ten.

## Exhausting the exceptional cases

On the 111 remaining sets $B$, the quotient $H/\langle B\rangle$ has dimension five for four sets and six for 107. Each needs ten new independent columns modulo the retained four. One cannot take a different rank decomposition for each requested sum.

First one may project bit 8 of $z$ to zero, numbering bits from zero. The target and all retained dyads are unchanged. Any dependence after projection again violates LVII. In the $y$ kernel, bit 5 is determined by the others. In the $z$ kernel bit 2 is zero. Deleting these coordinates gives an eight-by-seven matrix calculation. The check on undoing projection is essential. On **every** accepted list, including the isolated term, the fifteen columns $x\otimes y$ are independent. The removed tensor slice was zero, so all fifteen coefficients in bit 8 of $z$ must have been zero. Hence the projected enumeration also determines the original lists.

### Filtering rows before adjoining columns

Choose an ordered basis of the quotient and enumerate its nonzero linear combinations $u$. Put
\[
 r(u)=\min_{b\in\langle B\rangle}\operatorname{rank}(\tilde u+b)
\]
using all sixteen representatives. The hypothetical coordinates $a(u)$ on the ten new columns are binary words of length ten. By independence they depend linearly on $u$. Every combination needs $|a(u)|\ge r(u)$. Every address is read at least once, since otherwise the new column would have zero first label and could be removed. By permuting the addresses order the vertical strings of selected bits lexicographically.

To add a basis row, try the 1,024 binary words. On previously tied adjacent columns allow leading ones then zeros. Check every XOR with the earlier rows against the corresponding lower rank. On the final row require the union to use all ten addresses. The ledger contains **65,393** surviving label arrays over the 111 sets, counted before the common placement test. This is the first point at which the weaker column-count test ends.

### Testing a common placement

Subtract each chosen new column from every reading requesting it, retaining the original four-column quotient. An empty reading has to give zero. A nonempty one cannot lie in the span of already assigned columns modulo $B$. If the least rank now exceeds the number of unfilled requested slots, reject.

For a tight row of weight $j$, examine every minimum-rank representative $M=UV^\top$ with both factors of column rank $j$. A dyad in a length-$j$ decomposition necessarily has the form
\[
                 (Ua)(Vb)^\top,\qquad a^\top b=1.
\]
Indeed its column and row belong to the two images by equality of ranks. Removing it must lower the rank of the identity in this factorization by one. This is equivalent to the displayed pairing by the rank-one determinant identity. Conversely that pairing leaves a rank-$(j-1)$ matrix. Reduce the candidate dyads modulo $B$, intersect their lists for a common address, and branch there. The code can defer a filter when another small list is already available. All residual sums are still checked down to the empty reading. If no tight reading directs the choice, all $255\cdot127$ possible nonzero dyads are available before projection modulo $B$.

At each surviving leaf, lift each of the ten distinct cosets in all possible ways, retaining only actual rank-one matrices. Append the retained columns. Determine all first labels by exact binary elimination and restore $(195,32,6)$ before comparing the full tensor. Compare the hit set for **each** retained set to all 387 prior lists containing it. The first exceptional set alone gives 5,404 label arrays, 21 unordered coset lists and 120 actual lists, all previously known. An extra, already settled four-column set independently tests positive recovery.

| Dimension after quotienting | Retained sets | Label arrays | Unordered coset lists | Lifted incidences | Sets with a lift |
|---:|---:|---:|---:|---:|---:|
|5|4|21,370|48|228|3|
|6|107|44,023|18|60|6|
|Total|111|65,393|66|288|9|

The 288 incidences are **184 distinct lists**. All of them already occur among the 387. No fallback to the full dyad domain was required. The positive control outside the exceptions gives 137 label arrays, three coset lists and exactly 20 old lifts. Of the original nine spans, four have 18 dyads with 72 bases each, three have 17 with 27 bases each and two have 16 with nine bases each. The total is $4\cdot72+3\cdot27+2\cdot9=387$. This gives two complementary descriptions of the same region. The label test is a negative certificate outside the nine spans, and the basis test reconstructs every list inside them.

## What does an intermediate inspector buy?

Return to [row 26](campaign59_gocstep.md#a-third-slot-saves-four-even-without-cancellation), one birth per product and eight free output initializations. With two live slots the 44-XOR implementation has one temporarily wrong push. Forbidding repeated hits of a product at an output raises its minimum to 45. Row 51 still attains 44 under that stricter rule. A third slot attains the proven 41 on row 26 without any repetition. Each of these scripts is replayed with the physical contents of the registers.

Now allow the producer to choose the date of the defect, preserving the 44 bill. Split the old 46-instruction script into blocks of lengths $3,5,2,5,3,12,16$. Run a subset of the first six in their original order, then the last block, then the rest in order. **All 64** reorderings are legal. In each, if the first subset has length $h$, the only incorrect bit is mask 8 of product 14 after dates $h+7$ through $h+14$, numbered from zero. There are 25 possible offsets.

In this family four inspection dates are necessary and sufficient for certain detection. Offsets $0,8,16,24$ have disjoint windows. The dates $14,22,30,38$ meet every window. For $k$ hidden inspections chosen before delivery the exact minimax detection probability is $\min(k/4,1)$. Choose uniformly among $k$ of those four dates for the lower bound when $k\le4$. The producer's uniform mixture of the four disjoint windows gives the other bound. This assumes the inspections cannot react to other side information. Any three **announced** dates can be avoided at cost 44. This statement concerns this explicit family. It gives no universal four-date inspector against arbitrary alternative circuits.

The [32-block detour](campaign60_rightsets_matrix.md) also uses a temporary displacement and exact restoration. Ask there whether testing a single intervening right label at one specified cut removes the 44 route. In the other direction, a future register search should allow repeated use of one unresolved defect and charge the maximum number outstanding at any date. These tests distinguish a bound on the number of temporary events from a bound on simultaneous exposure.
