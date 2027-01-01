# A lost point can leave the terminal sign intact

[Prediction](campaign62_rightsets_predictions.md) · [Literal readings and catalogue](sixtytwo/rightsets_outage.py) · [Cut witnesses, prices and policies](../artifacts/campaign62/rightsets_outage.json) · [Earlier programs](campaign61_rightsets_programs.md)

## Two meanings of hidden routing

Take the three pairs of returns at 383, 577 and 769, with the old gate-name correspondence between gadget orders. Retain the supplied external start $x_0$, the signed residuals $r$ before any aggregation, and the two terminal conditions $x_m=s p x_0$ with $s=\pm1$ at height $h\ge2$. The interior points are units. In each route let $R$ be the gate matrix on actual points with coefficient +1 on the newest point. The path vector $u$ satisfies
$$
 u^t R=(-p,0,\ldots,0,1).
$$
Hence $u^t r=(s-1)p x_0$. Compare different prices of the **same sign decision**. Recovering every lost residual is impossible in the point model. Perturbing the lost point by $p$ leaves every surviving reading unchanged.

If routing is never disclosed, **even the full residuals together can fail**. Write $u,v$ for the two path vectors after matching names. In each pair two coordinates have determinant nonzero modulo $p$. Set $x_0=1$. Solve $u^t z=0$, $v^t z=-2$ modulo $p^h$ on those coordinates using the inverse of that determinant. Use $r=p z$ on both programs. Triangular reconstruction leaves all internal values unchanged modulo $p$ relative to their zero-residual paths, but gives opposite terminal signs. The ledger records the solution modulo $p$, sufficient for height two. The same ambiguity holds under arbitrary deterministic functions of the matched readings. To insist on one point deletion, choose an internal column of $R$ common to the routes, logged for each pair. The failed indices of every linear supplement agree too. This test assumes erased channels are visible by index, with no route-specific name for the damaged point. The start is not an anonymous endpoint measurement.

Now conceal routing **until after installation**, disclosing it for decoding. One internal point fails, erasing exactly the readings with nonzero coefficient at that point. Endpoints remain intact. Charge signed pairs $r_i+d r_j$ with $d=\pm1$. They are read as reduced rows on the points, so an algebraically canceled point does not cause failure. Use the same signed pair names on both routes. A pair costs an external instrument unless its reduced row satisfies the [earlier single-gate test](campaign61_rightsets_programs.md#retaining-pairs-before-the-route-is-known) on every required route.

| Target | Early route, total / external | Late route, total / external | One installation, total / external |
|---|---:|---:|---:|
|383|24 / 17|25 / 17|28 / 21|
|577|27 / 19|28 / 19|31 / 23|
|769|27 / 19|28 / 19|31 / 23|

These are lexicographic minima for this alphabet. Contrast the previous one-reading silence bills 9,10,10. Unlike the symmetric layer marginals, the point geometry can distinguish the order even when prices are compared before any logarithm.

### Which cuts must be crossed

Let $c$ be the column of the lost point, $I$ its support. A helpful pair must join two members of $I$ and have $d=-c_i c_j$. Any other pair touching $I$ is lost. Set $y_i=c_i r_i$ inside $I$. Each surviving pair reads a signed difference of two $y$'s. On a component of this graph reconstruction is possible up to a common translation. The contribution $\sum_{i\in I}u_i c_i y_i$ is therefore determined on a connected graph since $u^t c=0$. No knowledge of the actual value at the lost point is needed.

In these examples **every nonempty proper subset** $D\subset I$ has $\sum_{i\in D}u_i c_i$ a unit, checked up to complement. If some cut is uncovered, translate just that component of $y$ by the multiple of $p$ that changes $u^t r$ from zero to $-2p x_0$. This preserves the unit tests and all surviving answers, proving necessity even for nonlinear decoders. In other instances a balanced component can invalidate the connectivity lower bound. Keeping only ordinary degrees would miss both effects.

For every required point and route take all proper cuts and form the set of helpful signed pairs crossing each. Remove duplicate sets and supersets. On the first remaining obligation try every member, remove all obligations it meets and minimize recursively. An installed pair cannot recur on a surviving obligation. For the simultaneous test there are only 39,43,43 minimal obligations. The selected rows in the ledger hit every original cut. This argument concerns the displayed programs, without extending the 209-program census to arbitrary networks.

## A third helper escapes the obstruction in all 144 windows

Take the [trusted first counts](campaign61_rightsets_windows.md) and their four-call clean base trees. Install backup estimators at each base node other than the first. Each estimator is the parity of at most $w$ physical catalogue questions up to known complement, valid on all sixteen alternatives. One helper list suffices for a silenced support. Add a second list for one arbitrary wrong support and take majority with the base question. Require disjoint supports among the three estimates and a fresh support per path. Different branches may reuse installations. Depth four refers to the original unprotected service. The verification calls under each fault contract are charged in addition.

**Width three is necessary and sufficient at each start.** At width two the earlier alternatives 1,9 obstruction persists even when sharing across branches is allowed. No trusted start separates them. For every separator, the sole two-helper pair if any belongs to its unique triple, so two disjoint estimates cannot exist. Width one offers no distinct complementary duplicate.

List all two- and three-helper XORs with distinct supports also distinct from the estimated index. Exactly two indices, 0 and 43, lack two disjoint estimates. For example all six options at 43 use 62. The old 51 bank used 43. One can retain its path and allow a fourth helper, or change the bank to $80,7,107,9,1,4,12$. Search each trusted half recursively with exactly three remaining base calls. On each chosen base tree enumerate disjoint estimates, excluding every base support and every previously used helper on the branch. Both children are checked before accepting the estimates. The following nested policies work.

| Start | Total installed indices for both stages | Maximum calls with silence service | Maximum calls with majority |
|---|---:|---:|---:|
|51, old tree and width four|49|13|23|
|51, revised and width three|44|13|22|
|78, width three|46|13|22|
|79, width three|36|12|21|

Call the base and first list in silence mode, using the surviving estimate. In majority mode call both lists and the base. The ledger replays every alternative with each of 118 unprotected supports damaged and no fault, on both stages. Erasure of a helper disables its whole estimate. These are constructive costs, without a claim of optimal stock or depth. The stronger lower bound concerns helper width under these local rules.

This transfers the cut test in both directions. A single physical injury determines a family of jointly unusable instruments. Projecting it to a count of lost answers overcharges a cancellation at a return point and undercharges a shared helper on a window. A next test is to cover the same return cuts twice for point failure followed by a lost surviving pair. In reverse allow a window estimator valid only on its current trusted half and check whether 1,9 still force width three.
