# The wire menu from three spares to six

[Design](fiftyseven/dropfive.md) · [Second question](fiftyseven/nestedwire.md) · [Physical contract](campaign55_forced.md#one-lost-reading-on-the-ten-bit-physical-decoder) · [Last campaign](campaign56_wirepivot.md) · [Tests](../test_composition57_wirebills.py)

**Three spares are necessary and sufficient on the entire ten-bit menu.** The minimum number of primary changes falls from six to one as we add spares. A different optimum appears if an individual answer must be restored by a single spare. Across these budgets the buyer can acquire seventeen common readings before disclosing the budget, or sixteen if both multiplier prices under the single-spare rule must stay optimal.

Every installed address is paid. We require direct recovery of all sixteen directions from surviving addresses after any one loss, including a spare. We also price the smallest number of old primary addresses to replace so that the designated sixteen alone form an integral basis when intact. This is a choice before installation. There is no adjacency requirement on this menu. Costs of finding the physical readings by movement belong to the separate signed-matching experiment.

| Spares | Changes | Minimum-change installations admitting a unit basis | Basis choices | All scalar losses singly | Scalar cap | Full cap by substitution | Independent full cap |
|---:|---:|---:|---:|---:|---:|---:|---:|
|3|6|344|2,408|2,408|1|12|12|
|4|3|160|528|236|2|8|3|
|5|2|524|1,146|524|2|6|3|
|6|1|343|457|198|2|12|2|

At each row keep minimum changes. For the middle price columns require a single surviving spare to replace each lost primary, minimizing first the scalar cap then the full cap by substitution, including spare losses. The last column optimizes each direction at each erasure freely across all minimum-change lists. A change of procedure can beat the cheapest single-supplier rule by a large amount. Additional primary changes give further possibilities, including the [six-spare, two-change solution](campaign56_wirepivot.md#exact-repricing-of-one-installed-frame) with scalar cap one.

## Why three, and all equality cases

Use zero-based indices $0,\ldots,15$ for the original primaries, then $16+j$ for old offer $j$. Reconstruct the binary words and every original, ordinary and divided reading. An ordinary row has physical scale 49 and the lifted row $7g$ equals $49(g/7)$. Of 66 addresses 23 give zero. Copies at 7 and 52 read direction 15, and 8 and 53 read direction 14. Every other row has equal entries at directions 0, 14 and 15. In the new coordinates $x_0+x_{14}+x_{15},x_1,\ldots,x_{13},x_{14},x_{15}$ the last two directions therefore require both copies in each pair. The remaining 39 useful addresses act on fourteen coordinates. At least fifteen are needed for robustness. At equality the fifteen rows must give a basis upon any deletion, so the sole relation has all entries $\pm1$.

The [binary enumeration](fiftyseven/_wirecircuit.cpp) sweeps all $2^{25}-1$ nonzero binary relations, changing one basis vector at a time. A proposed relation must have weight 15 and the corresponding submatrix rank fourteen. It must still be a full circuit modulo three.

| Test | Surviving sets |
|---|---:|
| Binary relation of size 15 | 1,527,765 |
| Rank fourteen | 42,624 |
| Full ternary circuit too | 4,176 |
| First fourteen rows have index one | 2,016 |
| Every deletion gives index one | 2,016 |

The other first minors have magnitude five on 576 and seven on 1,584. In the [integer checks](fiftyseven/wirecycle.py) write $C$ for the first fourteen rows and $u$ for the last. For the successful sets take
\[
           f=(uC^{-1},-1),\qquad L=(C^{-1}\mid 0).
\]
Each erasure $j$ forces the unique projected answer $L-L_{*,j}f/f_j$. The code verifies every product at scale 49. The duplicate component contributes at most one to each coefficient. It cannot change any coefficient on the first component after a loss there. This proves the independent bound too.

The [complete list](../artifacts/campaign57/wirecycle.json) has 344, 896, 400, 320 and 56 sets missing respectively six through ten old primaries. For example install
\[
   1,3,4,5,6,10,13,14,16,25,36,37,43,57,65,\quad 8,7,53,52
\]
with spares $57,53,52$. The intact cap is six. An erasure can force twelve. All individual lost readings have cap one, including the promoted ones.

## Why the first cheaper budgets work where they do

Let $s$ be spares after the two compulsory copies and $m$ the count of old projected rows omitted altogether. Buy $t=s+m$ new projected addresses. To test a budget first add all $t$ to the fourteen old ones. In either residue field an installation is deletion-robust exactly when it spans and the relation kernel has a nonzero entry at each address. These properties persist under enlargement. After deleting a proposed old address take the kernel of that coordinate on the relation space. Reject if full rank is lost or any remaining coordinate becomes identically zero. This [two-field search](fiftyseven/_wirechanges.cpp) visits every possible omission in increasing order and uses no choice of primary basis.

No list with $t<4$ survives both fields. At four new addresses exactly 20, 45 and 22 survive for four, five and six total spares respectively. The [full deletion indices](../artifacts/campaign57/wirebills.json) show that each has a loss of index seven. Thus in each case at least five new projected addresses are necessary. At the minimum $m=5-s$ changes every retained old row must stay primary. For each of the 1,150, 3,433 and 2,587 residue candidates at five, try every placement of $m$ new rows into the omitted positions. The order of assigning them does not affect price. With original projected basis $B$, write $T=6VB^{-1}$ for the whole projected menu $V$. Changing the positions $J$ to rows $I$ gives determinant of magnitude
\[
                |\det T_{I,J}|/6^{m-1}.
\]
Use the unit changes only. Check the actual inverse. The spare coordinates $F$ then have to give gcd one in every column for direct integer service. A single supplier must have a unit in the lost position. Among available unit suppliers at the scalar price minimize the substituted full cap separately for each loss. The [panel](fiftyseven/wirebills.py) stores a concrete winning inverse procedure for each realized scalar price, with integer replay on the complete unprojected problem.

## The full price without a prescribed intermediate

For a fixed projected menu in unit coordinates put $G=(F\mid-I_s)$. Each answer to one query is
\[
                   l+bG,\qquad l=(e_i^\top C^{-1},0).
\]
With proposed cap $t$ the negative identity block forces $|b_j|\le t$. An answer at a loss must vanish there. If columns $G_k,G_j$ are proportional, erasure of $j$ already fixes the answer's coefficient on $k$. Use this obstruction first. Then try the full integer box once per row, requiring a zero on each possible lost address somewhere among bounded solutions. The [test](fiftyseven/freewire.py) finds exactly **8, 86 and 24** installations meeting the respective minimum caps three, three and two. The [certificates](../artifacts/campaign57/freewire.json) include a lifted example per price. For a loss on either duplicate pair the other copy is used and the projected part may take any one of its deletion solutions.

## Testing the matching obstruction on the wire

The [private-column requirement](campaign56_pivots.md#a-test-independent-of-the-primary-designation) makes a sharp distinction on the early installations. Enumerate all cap-one relations from $G$ up to sign. A single supplier uses a relation meeting the spare set in exactly that one coordinate. Several such relations must have one private unit each. The size of their support union less one per supplier bounds how many primary losses they can serve. Even if this count suffices, the private choices must still extend to the same set of $s$ spare coordinates. Test each possible spare set meeting this requirement, including all addresses absent from every cap-one relation. Its minor in $G$ must have determinant of magnitude one. This test is also sufficient since the relation then has a unit at the supplier and every primary it meets.

With four spares, at most ten of sixteen projected addresses even occur. With five, **eight** of 524 installations cover all seventeen independently. All eight fail simultaneous supply after every possible reassignment. With six, eight of 343 cover all eighteen independently. Four still fail. Each of the other four admits 96 projected assignments and needs at least two changes. This recovers the 384 unprojected assignments on the earlier example by the four independent choices of duplicate role. See the [pricing code](fiftyseven/privatewire.py) and [coverage records](../artifacts/campaign57/privatewire.json).

## Last common acquisition

For a disclosed budget keep only designations with the minimum changes in the first table. Require no repeated address. For a common unordered read list retain the full set of possible completions per budget. Every order of a common set is legal here. Test all subsets of the minimum three-spare lists in descending size, retaining the four compulsory copies. The first success gives an exact last date. The last column below instead counts three-stage paths through the budgets 4, 5, 6 in that order. At each step add a reading, retain all earlier ones, and change precisely one primary. Both endpoints must be legal. There is no requirement to branch from the three-spare program in this path test.

| Requirement | Last date across 3–6 | Sets at last date | Nested paths with one change |
|---|---:|---:|---:|
| Direct integer recovery |17|64|1,828|
| Each scalar singly |17|48|716|
| Each singly at both best caps |16|12|24|

Thus the caps cost an earlier commitment even with the same four service prices. The [enumeration](fiftyseven/nestedwire.py) and [common examples](../artifacts/campaign57/nestedwire.json) store projected masks by the 39-address table. These deadlines concern free order. Requiring adjacent swaps on a different board calls for a separate experiment.
