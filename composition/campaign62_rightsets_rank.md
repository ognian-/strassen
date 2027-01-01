# The last 26 triples and the last usable push

[Predictions](campaign62_rightsets_predictions.md) · [Enumeration](sixtytwo/rightsets_rank.py) · [All arrays and lifts, counts per triple](../artifacts/campaign62/rightsets_rank.json) · [Delivery and transport](sixtytwo/rightsets_delay.py) · [Scripts and prices](../artifacts/campaign62/rightsets_delay.json)

## Four retained columns determine the whole census

On binary walk 19 **exactly 387 fifteen-term presentations retain at least four columns from one of the original 132 lists**. Columns are the actual dyads $yz^t$ and first labels may change. The distribution by maximum number retained, including the marked one, is

| Retained | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|
| Lists |8|57|138|136|48|

The [LXI proof](campaign61_rightsets_rank.md) already forces independence, the term $(195,32,6)$, and both kernel conditions on every remaining column. Its exchange argument, using all bases of nine spans, leaves only 26 possible triples $B$ of retained unmarked columns, in twenty spaces. Its ten-address test there excludes dependence. To test completeness take **eleven** addresses on these same triples, dropping bit 8 of $z$ and the two determined coordinates as [in LX](campaign60_rightsets_rank.md#testing-a-common-placement). Projection preserves the four retained columns and target. Dependence afterward contradicts the same LXI bound.

For each of 63 nonzero quotient readings use the minimum matrix rank over eight representatives modulo $B$. Each combination of six binary label rows on eleven addresses must weigh at least that much. Sort the vertical label strings lexicographically by permuting addresses. No address may be unused. Retain all label repetitions. For a tight rank-$j$ residual $UV^t$, a summand on a selected address has the form $(Ua)(Vb)^t$ with $a^tb=1$, since subtracting it must lower rank. Intersect these choices over affected tight readings, allowing all minimizing representatives. Subtract the chosen summand from every affected reading, imposing the residual rank bounds again. This is the earlier simultaneous search changing only the number of addresses. No branch needed the unconstrained fallback.

There are **641,477** admissible label arrays, yielding **66** unordered lists of cosets. Triples numbered 0,1,6,7,24,25 admit eight each and triple 20 admits eighteen. Take every actual dyad lift over each coset, solve the first labels again and check the whole tensor. The union gives 164 known lists, including every known list through any of the 26 triples. It adds none. All fifteen $x\otimes y$ are independent on every lift, forcing all coefficients on the omitted zero slice to vanish. Among the accepted lists counted with their triples, 36 pairs with repeated first label have **different** second and third labels. Merging one would need a common ruling. Dropping first-label coincidences alone would discard genuine solutions.

The next unproved boundary is three retained columns, beginning with dependence. The preceding two-axis projection no longer automatically reduces to a solved dependence case when only two background dyads survive.

## An inspector needs four, five or six dates

Keep the [row-26 clock and charges](campaign61_rightsets_inspect.md), including two registers, zero-based dates, no idle time and inspections just after each operation. Vary when a free-in-time output push may be made. Continue charging pushes and the same eight free initializations. Use one fixed rule throughout a script.

| Last permission | Compulsory dates at birth $h$ | Fewest dates forcing 45 | Minimal-size panels |
|---|---|---:|---:|
| At creation | $[h,h+7]$ |4|5|
| At a date whose resulting register still holds it | $[h+1,h+7]$ |5|147|
| Immediately before the overwriting operation | $[h+2,h+7]$ |6|624|

In all three rows the two-register minimum is 45 if every such interval over the [same set of starts](campaign61_rightsets_inspect.md) is hit, and 44 otherwise. Hidden nonadaptive inspection at $k$ dates has value $\min(1,k/r)$ against cost 44, where $r$ is the third column. The controls remain 45 for clean service on this row, 41 with three registers and 44 clean on row 51 with two.

To prove necessity move every push to creation while ignoring inspections. This preserves price, operations and final outputs. Thus every cost-44 script still has a possible birth $h$ of product 14 in the old set, and one of the 326 necessary local recipes. Each owes bit 8 from 14 alone and must form $13+14$ with future mask 201. Each earliest possible correction is at least eight dates after birth, even granting pushes on surviving forms as early as creation. At birth both registers hold products. The unique sum operation must be next because the next incoming single needs its own fresh input slot and the sum must survive. At $h+1$ at most one slot still holds 14 alone. The first input XOR at $h+2$ must consume this last possible slot. This gives both new lower bounds, including the boundary distinction when the write precedes a charged overwrite.

For sufficiency replay the 64 block scripts and the extra two realizing 16 and 28. In each, product 14 enters slot zero, the next sum goes to slot one, then the input $16\oplus32$ overwrites zero. Move that one push to the indicated last permission. Only the leading inspected errors disappear. For the panel counts, choose a date in the first unhit interval and recurse on intervals starting strictly later than this date, retaining shortest solutions. Any minimal panel has exactly one date needed on that first interval, since any earlier of two there could be removed. Greedy disjoint windows at starts $(7,15,23,31)$, $(7,14,21,28,35)$ and $(7,13,19,25,31,37)$ meet the panel sizes. Mix uniformly on those disjoint scripts for one game bound and inspect a uniformly chosen subset of an optimal panel for the other.

## Bringing a table home

Apply the inspector's question to the [247-host bank](campaign61_rightsets_service.md). When does a changed source have to be available? Keep the 26 resident slots, 221 core, all 25 contexts, and both phase columns writable on every slot. Start with any given table. For a prescribed walk of $m$ adjacent two-loss exchanges returning to the same loss, let $\pi$ be the final permutation under forced single-row transport. Exactly

$$
m+26-\#\text{cycles}(\pi)
$$

source changes suffice and are necessary to return the actual table, counting fixed points. **At most two per step suffice**, and one per step works just when $\pi=1$.

Indeed compare a step to replacing the newly missing name by the returning name in place. Relative to this forced replacement the change of $k$ sources adds a permutation supported on at most $k$ slots, costing at most $k-1$ transpositions. This gives the lower bound. For attainment label the forced slots and carry a permutation from forced slots to physical slots. At the first replacement in forced slot $i$, swap its new occupant into the physical position that the *final* resident of forced slot $i$ needs. This never disturbs any previously fixed assignment of positions. Untouched slots already end where required. On the permutation still to correct each nontrivial exchange splits off a fixed point and increases the cycle count by one. Both changed rows can be written simultaneously because the replacement's row is itself one endpoint. The ledger checks both triangle types and cycles moving one through 26 residents. The previous prices 6 bits with incoming table for the forced move, 89 bits without it at a given final loss, and the zero, one or two replacements to accommodate triples remain distinct. The construction uses the prescribed future. A rule choosing one table per service has different constraints.

**With twelve dedicated slots per type and two dual slots, the sharp peak for a fixed table per service is four changed sources.** This uses the 28 writable phase entries of the earlier bank. Give twelve names per type dedicated homes. Use its two remaining names as ordered replacements for missing homes of that type. Place the surplus in two dual slots, one per type for mixed loss. With both surplus names of one type present, keep the second in its own dual slot and put the first in the other. The ledger tests all 19,656 oriented exchanges. Exactly 3,432 use four rows and five phase writes.

Suppose three rows always suffice. For fixed $b$ of type B let $F_a$ denote the twelve dedicated A entries at loss $\{a,b\}$, and $p_a$ the one A name in a dual slot. Call $a,c$ good if $c\ne p_a$, $a\ne p_c$ and $b$ occupies a dedicated B slot at loss $\{a,c\}$. For some $b$ there are at least $91-14-13=64$ such edges. The first exclusions cost at most fourteen per $b$ and for the last, two of fourteen B names are excluded at each of 91 targets. Each good move to that target must change a dedicated A, a dedicated B, and a dual slot. Hence replacing $c$ by $p_a$ in $F_a$ gives exactly the same dedicated table as replacing $a$ by $p_c$ in $F_c$.

There can be no good triangle $a,c,e$. The position of $e$ agrees in $F_a,F_c$. If $p_a=p_c$, the positions of $c$ in $F_a$ and $a$ in $F_c$ coincide, yet in $F_e$ they must be different by the other two good edges. So the three surplus names differ pairwise. In $F_e$ the position of $p_a$ must now be that of $e$ in $F_a$, and likewise for $p_c$ and $F_c$. This is impossible. A triangle-free graph on fourteen vertices has at most 49 edges. This proves sharpness under the fixed-table rule. It leaves the prescribed-walk price with 28 entries open.
