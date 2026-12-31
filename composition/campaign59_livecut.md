# LIX · Which changes can be observed and then acted on locally?

[Prediction](fiftynine/livecut.md) · [Checker](fiftynine/livecut.py) · [All supports and prices](../artifacts/campaign59/livecut.json) · [Tests](../test_composition59_livecut.py)

Use the [local gate contract](campaign58_observations.md#singletons-and-reliable-pairs). At a fixed split, an independent enable allows an action conditioned only on the current incoming list. Keep the overlap charge of the completed computation. There are two different experiments.

## An exact test when the flip requires the original list

Fix one offered flip $x$ at the read address. Activate it when enabled and the incoming list is unchanged. Skip otherwise. This covers any nontrivial deterministic local original-list-only gate. Use the actual pairwise legality and charge theorem of [LIV](campaign54_patchclosure.md). Let $S$ run over nonzero legal charge coefficients $c_S$ **containing** $x$. Let $B$ be any set of offers at earlier sites which individually change the incoming list at $x$. Keep $(S\setminus\{x\})\cup B$ only when it is a legal set at distinct addresses. Then the greatest degree involving the enable is precisely
\[
        \max_{S,B}(\#S+\# B)
\]
with zero if there is no such term. The associated signed coefficient is $(-1)^{\# B} c_S$.

Indeed the original-list indicator on a legal predecessor cube is the product of $1-w_i$ over its earlier blockers. This uses the LIV proof at **each** address, including the absence of restorations by several changes. When the gate can act, the marginal is the old charge derivative in $x$, of degree at most two. Any selected later offer must remain compatible with $x$ in a legal controller cube, as seen by switching off all earlier offers. Multiply the derivative by the indicator and the enable. The surviving monomials have a unique split into blockers and compatible terms. Conversely take the cube with exactly this baseline support. All baseline subsets are legal, and all corners with the gate acting are legal by compatibility with $x$. Thus the displayed maximum is attained. This yields a criterion on any of the original diagrams without enumerating controllers.

Test it on the **unmarked component 10854,11319,11754**, using the [complete physical mask record](../artifacts/campaign54/maskreplay.json) with one cheapest script per packet class, in scheduler order. There are 47 singleton, 182 directed pair and 150 rooted triple terms before blockers. Adding one, two or three blockers gives 331, 2,080 and 4,224 terms, all from singletons. The sharp degree is **four**, reached at sixteen representatives. The strongest example here uses gate 165, incompatible with each of 7,12,29, which are mutually legal. Its enable changes the bill by 14 on the empty corner alone, hence the fourth difference is $-14$. This uses the historical packet and refusal certificate, including its replay through subset size three. No physical flip is requested on a changed list. The prediction of a further downstream interaction at the same address fails in this component. Nonminimal scripts within a class can change only a singleton charge. All the axes with blockers have at most three independently enabled by the [nonsink support bound](campaign56_jointread.md). The degree conclusion therefore holds for the full original menu there.

## New flips on changed lists

Now use the two [physical cubes of LV](campaign55_contingent.md) and their [eight full lists and proper flip menus each](../artifacts/campaign55/contingent.json). The original-list-only control, enabling menu rank zero on the unchanged corner alone, costs one there and zero on the seven refusals, yielding $-1$ on either cube. In this experiment instead require one live flip on every enabled corner. Compare two installation rules. A literal script must be one and the same valid group and colour operation on all eight lists. A numeric rank must be a valid position on all eight, and can indicate different operations. All eight lists differ within each cube. Every historical completed marginal equals the local charge change at that list, an equality checked separately on every offer. Thus a local controller suffices to realize the following prices.

For a proposed common action $a$ on a set $B$ of hidden lists let
\[
            f(B,a)=\sum_{i\in B}(-1)^{3-\#i}\big(C_i(a)-C_i(\mathrm{skip})\big)
\]
where $\#i$ counts enabled predecessor edits. Sending a label from $k$ choices to the actuator permits exactly a partition into at most $k$ sets, each assigned an action. Maximize the sum of the block maxima of $f$, or of $-f$. Recursing on the block containing the first remaining corner exhausts the partitions. The resulting curves stop at first full recovery. Each entry gives the greatest signed fourth contrast in the requested direction, starting at **one** label.

| Predecessors | Common menu | Positive | Negative |
|---|---|---|---|
| 75,135,176 | 12 scripts | 0,4 | 0,4 |
| 75,135,176 | 16 ranks | 0,52 | 1,53 |
| 21,100,274 | 19 scripts | 0,4,5,6,7 | 0,4,5,6,7 |
| 21,100,274 | 32 ranks | 4,43 | 1,40,43 |

For the first live-rank cube only parity matters. The maximizing two messages partition the lists by masks 105 and 150 in the original binary order. Hiding an unlike pair loses 13, while any like pair is free. On the second live-rank cube parity suffices in the positive direction. In the negative direction three messages are necessary and postponing one split costs three units. One optimal refinement separates the empty corner from the other even corners.

This gives a reverse test for [shared decisions](context/README.md). On the second literal-script cube, both signs have 17 costly unordered pairs out of 28. Recovering a full contrast needs five labels in both directions. The positive live-rank control needs two. For a common physical installation one must decide whether its stored item is a command or a menu position before treating a low message count as evidence for cheap actuation. The counts charge only communication after seeing the list. Neither menu storage nor computing the observed rank is free in the original scheduler.

The sharp degree for arbitrary fresh flips across every setting remains open. The old support bound of eight and achieved fourth contrasts persist. A pooled exploratory regeneration was stopped during catalogue construction under the shared thermal limit. The reduced component and the two literal tables above were fully checked from their archived physical records. Next apply the support test directly to the other diagrams when available, and at the first new affected split build one signed action table per actual list. If several histories yield that list, aggregate their signed charges **before** maximizing a common action and reject actions illegal on any of them.
