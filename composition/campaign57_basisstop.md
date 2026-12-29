# A different checkpoint moves the obstruction

[Predictions](fiftyseven/revise.md) · [LVI](campaign56_pivots.md) · [Checkpoint changes](fiftyseven/basisstop.py) · [Promotions](fiftyseven/promotions.py) · [One and two transfers](../artifacts/campaign57/promotions.json) · [Tests](../test_composition57_stops.py)

The revised checkpoint saves four units on the troublesome address 8605. It also introduces a new, more expensive position. The original schedule remains the cheaper choice for guaranteed response, and two promotions already save thirteen combination repairs at the old price.

## Every alternative internal stop

Use the seven-pair calendar of 62 stops and 422 adjacent swaps delivering 429 signed, integral primary readings. The two terminal stops cost twelve more moves. Keep their six additional physical readings, and permit a single internal order to change with the two adjacent batches still spending their old combined number of swaps. Account for all changed windows the same way as in [LV](campaign55_sixanswers.md). An elementary swap changes just the window at its gate, indexed modulo seven. Every swap must deliver a distinct new observation at a stop for this budget to be possible. Hence no gate can repeat within one batch. Keep both batches nonempty.

[Generate](fiftyseven/_stops.py) every relative order through seven swaps with no repeated gate, keeping one expression for each permutation. Alternative expressions have the same gates, verified on construction. For each pair of neighbours try every intermediate order attainable from the left with exactly the remaining displacement attainable on the right, and sum over all splits of the budget. The census includes detours when the two neighbours already admitted a shorter route. Ignore duplicate addresses up to the complementary sign and reject a design with fewer than 429 distinct observations. An alternative complementary orientation only changes a row sign.

The [census](../artifacts/campaign57/basisstop.json) has 191 alternative orders. Of the 76 distinct changed sets of 429, sixteen are unimodular. To see this, express the entrant rows in the old basis. Test the determinant at the vacated columns and, for magnitude one, use the small inverse to eliminate those coefficients from the original observations. For each primary loss the six resulting coefficients in the spare rows must have gcd one. **Only one** of those sixteen changes passes the fixed six-spare test. At checkpoint 10 take words `014569a` and `58769ba` and replace position 70 by 5364. Both batches together realize distance 14. The panel reconstructs the new order list, signed observations and actual full inverse separately.

## Choosing the primaries

Write $G=[C\mid-I_6]$ for the six signed relations. All integral relations are $bG$ for $b\in\mathbb Z^6$ by independence of the primary readings. To recover a missing position $i$ we need $(bG)_i=1$ after choosing the sign. Charge $\|bG\|_\infty$. As in LVI a unit offer from one spare must be served by one spare whenever possible. Charge one combination for every primary requiring more. Loss of a spare costs no combination. The relaxed price permits any number of spare readings at every position.

On the revised square the column for position 267, address 8605, changes from $(3,5,0,3,-3,0)$ to $(2,8,0,2,-1,1)$. The minimum relaxed price drops from thirteen to nine by adding rows 3 and 4 (zero based). Yet the now expensive position is 117, address 5074, with relaxed price fifteen. We verify minimum scalar responses by [bounded relation enumeration](fiftysix/_servicecap.cpp) and check cap twelve independently by inverting a six-column minor. If $B$ is such a minor, then $|b_i|\le12\sum_j|(B^{-1})_{ji}|$. Enumerating up to sign gives 77 and 44 nonzero relations respectively through twelve.

An exchange with spare indices $I$ and outgoing primary slots $J$ is legal exactly when $|\det G[I,J]|=1$. Normalize the relations to negative identity on the new spares by that small pivot and retest every primary. The [pair search](fiftyseven/_frontier.cpp) visits every such minor, and we reconstruct complete policies from the winners. Counts are 897 and 788 legal single promotions, 219,196 and 170,838 legal double promotions.

| Schedule | Promote into slots | Combination losses | Service cap | Relaxed cap | Intact inverse | Composed inverse after loss |
|---|---|---:|---:|---:|---:|---:|
|Original|none|41|13|13|51|443|
||5 to 155|30|14|13|47|421|
||4 to 387|37|13|13|51|500|
||0, 5 to 156, 194|26|16|13|43|456|
||3, 5 to 179, 196|28|13|13|47|500|
|Revised|none|68|17|15|75|695|
||2 to 196|48|16|15|75|695|
||2 to 233|60|15|15|70|698|
||4, 5 to 55, 226|36|16|15|54|695|
||3, 4 to 55, 155|40|15|15|58|695|

For each pair of rows reporting two promotions the two displayed points give the whole nondominated frontier of combination count and service cap for **exactly two**. Whole costs are for the specified policy. Choose the first cheapest direct supplier if one exists, otherwise the recorded minimum relation. Substitute into the intact inverse $Y$ by $Y-Y_{\cdot i}(bG)$. Check its lost column vanishes and its action on the physical primaries is preserved. The last column charges the largest entry over all such substitutions. A different choice among tied responses or a joint redesign could improve it.

## A bound for any reassignment

On any reassignment with price through twelve, an expensive position must be a spare. All cheap direct suppliers vanish there. Indeed a direct supplier only uses its one spare with a unit, which would otherwise restore that expensive position. In addition every supplier needs a separate spare on which its row is a unit while all other chosen rows vanish. These private columns are the same constraint used for [physical wire decoders](campaign57_wirebills.md).

Filter relations by these properties. For a family of $r$ rows, the union of their unit positions minus $r$ bounds the number of primaries having direct service. [Enumerating](fiftyseven/_donors.py) all families yields at most 364 or 347 such primaries. Thus any cap-twelve redesign would need at least **65** combinations on the original schedule or **82** on the revised one. These are necessary bounds with fixed physical readings under arbitrary promotions. The conclusion depends on the single-supplier rule.

## All designations at the next prices

[Families with private addresses](fiftyseven/_private.cpp) · [Basis verification](fiftyseven/direct.py) · [Certified assignments](../artifacts/campaign57/direct.json)

Here the private-column bound becomes exact. Choose any set of at most six signed supplier relations, one representative per overall sign, with distinct private unit positions. For each partial family keep the set of possible private positions of each row. When adding a row, remove its support from every earlier set and its predecessors' combined support from its unit positions. An empty set can never recover. Otherwise the surviving private positions of different rows are automatically disjoint. The recursion tries every ordered-by-index combination once.

Let $B$ be the six-by-six matrix of multipliers of a family of six, and $J$ the six chosen private positions. Then $B G[:,J]$ is a signed permutation matrix. As both factors are integral, both are unimodular. Declare $J$ the spares. The remaining columns are a valid integral primary basis, and all direct offers are realized by these very rows. For the other primary losses use the unrestricted restoration. It fits the cap by the independently checked scalar bounds here. Thus if six rows attain the largest net unit coverage among **all** sizes, the lower bound is attained. This last condition is checked separately in every row below.

| Schedule | Cap | Nonzero relations up to sign | Six-supplier families | Largest net coverage through five | With six | Minimum combination losses |
|---|---:|---:|---:|---:|---:|---:|
|Original|13|123|57,201|399|407|22|
||14|195|211,103|399|410|19|
||15|298|473,422|399|410|19|
||16|444|1,174,376|399|410|19|
|Revised|15|169|26,190|392|400|29|
||16|248|87,424|392|400|29|

At cap 13 promote all six original spares and demote slots 24, 63, 156, 194, 196, 397. This attains 22 combination losses and prices 47 intact and 471 composed. At 14 use slots 63, 85, 147, 156, 196, 427, giving 19 combinations and prices 86 and 738. An improvement in service does not imply cheaper eventual reassembly. On the revised schedule at price 15, promote all six into slots 26, 85, 192, 196, 226, 384. Its selected policy pays 207 and 2950. These certificates use the same fixed terminal readings as above.

## Closing the six-supplier search at travel twelve

[Enumeration](fiftyseven/_terminal.cpp) · [Physical replay](fiftyseven/twelve.py) · [All attaining tickets](../artifacts/campaign57/twelve.json)

Allow all 1,716 unoriented terminal masks as proposals. Choose six distinct masks. Every affected coordinate must have an odd supplier. Branch on the first selected eligible mask covering a missing coordinate in increasing order of supply, deleting just the earlier alternatives in this branch. When all are covered, complete the set in order. This partitions the eligible sets without duplication. Require exact gcd one and count positions with no unit contributor. Then apply the [LV two-stop test](fiftyfive/_sixanswers.cpp), excluding assignments with an impossible triple at a stop and minimizing over both orders and every permitted orientation. Reprice the accepted paths separately.

* The original schedule leaves 20,601,932 sets after parity, 12,777,649 after the integer check and 1,952,472 after the triple filter. **Exactly two** fit in twelve moves. The old six give 41 combinations. Replacing 6501 by 6025 gives 45. Its paths are `04321439` then `ba9b`.
* The revised stop has 25,604,429, 15,274,765 and 2,335,538 respectively. **Only the old six** fit. They need 68 combinations. The common path is `432439` then `ba987b`.

These prices fix the primary slots. The promotion results above concern the named six, with primary slots allowed to change. Reassignment on the other physical six is a separate question.
