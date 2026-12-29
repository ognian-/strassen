# A calendar with multiplication and no addition table

[Calendar and symmetry proofs](campaign57_calendar.md) · [Blinded addition tables](fiftyseven/names.py) · [Ledger](../artifacts/campaign57/names.json) · [Tests](../test_composition57_pinned.py) · [Price of marks](campaign57_pinned.md)

**A complete anonymous cyclic grid determines the multiplicative relation on supplied slots.** This includes deciding that no supplied result exists. No numerical sizes, counts of points in layers, external dates or pinned generators are needed. It still need not determine the additive relation. On the 308-clock all product answers survive the exchange of the 7 and 11 axes. Precisely $4+7=11$ and its reversal cease to hold.

For each layer $u$ combine the twofold and threefold sum supports of $u$. This gives the full lower interval $D(u)$, by the [incidence proof](campaign56_returnlayers.md#primality-with-boolean-incidence-only). Every proper multiple of an atom along a single axis has just that atom below it. The entire chain on an atom consists of all layers with just that atom below them, preceded by the identity. At each chain take the largest layer below $u$. These coordinates distinguish the layers because each is the join of its coordinates. This works also for a finite divisor-closed board, including a numerical cutoff. All intermediate layers in the support computation lie below $u$.

To test a product $uv=w$, at each axis require the coordinate of $u$ to lie below that of $w$, and compare the interval from the identity to the coordinate of $v$ with the interval from the coordinate of $u$ to that of $w$. They must be isomorphic as chains. Indeed the lengths in edges are respectively the exponent of $v$ and the difference of the exponents of $w$ and $u$ on that axis. This proves necessity and sufficiency. A paired traversal of successive covers can check same length, stopping together. This method uses the **whole table and a chain comparison**, and can repeat over all supplied $w$. No new polygon is constructed. The independent [two-position controller](campaign57_twolaps.md) only receives three steps.

## The cost of comparing chains

The unbounded comparison cannot be replaced by one fixed first-order formula in the anonymous incidence language, even with the two endpoints named. Consider one odd prime axis of height $H$. There $T$ is definable from the order alone. If the two inputs are different the larger is forced, otherwise any layer at most that input works. In a chain, after naming finitely many ordered constants, formulas of quantifier depth $d$ cannot tell intervals apart if their numbers of interior elements are equal or both at least $2^d-1$. Prove this by induction. A new named element near a side can be matched at the same offset from it. With room on both sides choose a point leaving at least $2^{d-1}-1$ on either side. Equal intervals are copied. At depth zero the equalities and orders already agree.

For $H=2r$ sufficiently large compare two equal input slots at rank $r$ with both at rank $r+1$, in both cases proposing the top. The intervals to both endpoints satisfy the bound. Only the first product holds. This excludes uniform bounded quantifier depth. It does not impose a limitation on a verifier allowed to traverse the whole finite table.

## Exposure and damage

Each board had two independent shuffles of the points and layer names. Every entry, including every absent triple, is preserved by each reported table action. A separate observer recovers dates from first laps on all steps. Another adds the origin counts over each lower interval. A count of the pairs in $E_d^2$ summing to zero equals $|E_d|$ because the second point must be the negative of the first.

| Clock | Incidence true / false | Order / table symmetries | Supplied products | Supplied sums | True ordered sums lost under the nonidentity table action |
|---:|---|---|---:|---:|---:|
| 36 | 120 / 609 | 2 / 1 | 36 | 18 | none |
| 60 | 250 / 1,478 | 2 / 2 | 54 | 32 | 24 |
| 70 | 100 / 412 | 6 / 2 | 27 | 6 | 2 |
| 308 | 250 / 1,478 | 2 / 2 | 54 | 10 | 2 |
| 1,225 | 144 / 585 | 2 / 2 | 36 | 0 | 0 |

At 36 an equal height does not hide two because the atom cannot sum to itself. At 60 the exchange takes $3+3=6$ to $5+5=10$, still true, and $2+3=5$ to $2+5=3$, false. At 70 the lost pair is $2+5=7$ and its reversal. At 308 the full permutation also exchanges 14 with 22 and 28 with 44. At 1,225 it exchanges 5 with 7, 25 with 49 and 175 with 245. The last board has only odd supplied lengths. Even adding **all** on-board sum and product answers leaves this exchange intact. A request to materialize an absent sum would add a new operation.

Through 64 direct incidence gives 1,223 true triples and all nine generator swaps in the three equal-count blocks, hence 60,480 symmetries by the [cutoff theorem](campaign57_calendar.md#which-names-survive). Deleting 2 from the four-clock gives the same visible table on 1,4 as on 1,2. A more damaging example deletes 9 from the 27-clock. All entries on 1,3,27 now agree by rank with 1,3,9 on the nine-clock. The middle layer squared is the largest on only the latter board. Even the product relation loses identifiability if completeness is withdrawn.
