# A change of angular loss erases the fourth clade

[Predictions](sixty/choices.md) · [Data and fitting](sixty/choicesangles.py) · [Physical loss specialization](sixty/choicesangles.cpp) · [Scores](../artifacts/campaign60/choicesangles.json) · [Transfer](sixty/choicesmix.py) · [Exceptions](../artifacts/campaign60/choicesmix.json)

## Three different prices for one damaged hierarchy

Take the [sixteen-leaf Steiner experiment](campaign58_choices.md#a-direct-calculation-on-the-clade-hierarchy). Its terminals are $0,p,q,x$, up to simultaneous complement. Consider the 76 choices of chart, position and fourth clade on 276 and 277. At every tested $x$ with the two marked distances eight retain the equal-cost comparisons. Before binning, the old counts, common counts and signed totals agree in all 76 cases. On either side there are four distinguished labels, two exchanged clades, a common leaf and one more four-leaf clade. The old reading is the least number removed so that no **original minimizer** survives, zero if none of the allowed removals works. We now also remove all descendants of each chosen clade. Charge either the number of chosen clades or the number of lost labels in the union of their closures.

| Population | Sides at an equal-cost terminal | Changed least number of clades | Gained some disjoint blocking pair |
|---|---:|---:|---:|
| All 76 fourth-label choices | 248,502 | 155,519 | 139,513 |
| The 28 KEY choices | 89,858 | 53,873 | 48,155 |

Each side counts once per tested terminal and fourth label. All 76 old signed totals were nonzero. Charging the number of clades makes **all 76 zero**. Charging all the lost labels instead gives 72 positive and four negative totals. It reverses 35 of the old signs. For the 28 selected choices there are 26 positives, two negatives and twelve reversals. These two revised prices still have a common defect. Both are independent of which fourth clade is used within that position.

Here is the reason. Relative to the all-zero terminal, at least one of $p,q$ is mixed on at least one of the two exchanged clades, throughout this population. If all internal transitions of such a clade vanish, changes at a surviving ancestor can only complement its entire restriction. Toggling a disjoint clade leaves it alone. Neither operation creates a mixed pattern from a constant pattern. The damaged graph is disconnected between those terminals. Thus a single chosen clade blocks **every** connector. In particular the two exchanged clades themselves are a fixed disjoint blocking pair.

In the full binary hierarchy deleting a clade of size $m$ loses $2m-1$ labels. The exchanged clades have size three on the left and two on the right, while the fourth always has size four. Only losing the common leaf alone could improve on losing a mixed exchanged clade. For $h$ equal-cost terminals let $u,v$ count how many original left and right minimizers respectively are completely blocked by deleting that leaf, counting terminals. Then the left-minus-right weighted total is exactly
\[
                  5h-4u-(3h-2v)=2h-4u+2v.
\]
There is no fourth-coordinate dependence. The code checks losses simultaneously at every minimum with sixteen feasibility bits. At an edge, forbid each damage subset that includes a chosen ancestor of the edge. Intersect along a path or join, union over equal-price options. The [old corner transform](fiftyeight/_choicessector.cpp) needs just this single change to its edge input.

The returned test checks the mixed-terminal hypothesis on 128 layouts at fourteen positions on both sides. It explains 1,790 of 1,792 left cases and 1,692 of 1,792 right cases. The other **102** are real exceptions to the hypothesis. The next test resolves all of them.

## A paid pair genuinely supported on disjoint clades

Under the **original** damage rule, two sign previews in KEY bins on the same chart always refer to the same fourth clade. To test disjointness use the two four-leaf clades present at every one of its fourteen positions, one being KEY. They are disjoint, checked on every chart. Index both tapes by the KEY bins and order. The old fitting data are the 32 permutations on charts 242–305. Hold out the distinct 32 permutations on 354–417, which have the complete second-clade tape. Both macro choices of a permutation stay together. The two orientations of each chart also stay together and orientation is hidden during selection. This is a fixed-panel transfer using historic withheld measurements. The [LIX new draws](campaign59_spiralangles.md#a-third-question-turns-the-training-comparison-around) had only the first-clade signs archived.

Keep the same twelve fitted instruments with rent seven, error cost ten and unit fee for downstream purchases. Precommit to zero, one or two previews from the ten first/second bin positions per tape, charging one even for a blank and **no reuse credit**. For each answer tuple buy the training-optimal fitted action, using the zero-pilot choice on unseen tuples. Enumerate the 100 disjoint pairs, all 45 pairs on each single clade and all singletons. Break training ties by position sequence. Each held column includes 64 tests.

| Order | Fixed class | Training total | Held forward | Held reverse |
|---|---|---:|---:|---:|
| Supplied | None | 3,115 | 2,440 | 2,248 |
| | One KEY | 3,172 | 2,363 | 2,257 |
| | One other | 3,167 | 2,226 | 2,243 |
| | Two KEY | 3,201 | 2,453 | 2,308 |
| | Two other | 3,214 | 2,341 | 2,307 |
| | Disjoint pair | 3,221 | 2,339 | 2,324 |
| Even first | None | 3,001 | 2,311 | 2,375 |
| | One KEY | 3,044 | 2,280 | 2,400 |
| | One other | 3,060 | 2,312 | 2,404 |
| | Two KEY | 3,099 | 2,304 | 2,484 |
| | Two other | 3,092 | 2,305 | 2,477 |
| | Disjoint pair | 3,074 | 2,536 | 2,496 |

At fee one neither order buys any pilot on training. The best **mandatory** disjoint pair costs 25 less than no pilot on the supplied held population, but one other-clade preview alone saves 219 there. The even-first held penalty of the disjoint pair is 346. Neither behavior establishes an out-of-sample benefit for disjointness.

There is an exact change of regime if only the preview fee $t$ moves. On the supplied order a disjoint pair always loses on training to a two-KEY pair. Even-first has best training costs
\[
       3001,\qquad 2916+128t,\qquad 2818+256t.
\]
The disjoint pair wins strictly below $183/256$ and the single preview is never strictly optimal. Yet on the held charts the pair costs $4776+256t$ against 4,686 even without the preview fee. This is a second failure of transport. Disjoint physical coordinates give neither independent observations nor guaranteed savings. The 102 exceptional sides below give a more selective population for the next paired acquisition.

## On four of 3,584 sides the fourth choice comes back

[Exceptional cases](sixty/choicesexception.py) · [Literal graph and all optimal deletions](sixty/choicesexception.cpp) · [All residual terminals](../artifacts/campaign60/choicesexception.json)

Of the 102 exceptions, 98 have **every** available fourth clade mixed on an old terminal. Any such fourth deletion blocks even a new connector. Hence each has price one when buying clades. When paying for all labels, every deletion including this clade costs at least seven. Removing that clade alone costs seven and suffices. Any cheaper alternative uses only the first three choices and is equally available regardless of the fourth one.

The other four sides are all on the right. Each has one exceptional fourth clade $D$ constant on both $p,q$. Let $A,B$ be the two exchanged clades. Here $B$ is a proper subset of $D$. A new terminal $x$ mixed on $A$ or $B$ already blocks by one deletion at cost three. A mixed $D$ forces the seven-label cap as before. Thus a change can occur only if $x$ is constant on $A,B,D$. Only **30** of the 2,450 candidate terminals per exceptional side have this property. Keep the original equal-cost condition.

| Chart | Position from zero | $D$ | Ties of 30 | Changed ties | Signed total change, clades | Signed total change, labels |
|---:|---:|---:|---:|---:|---:|---:|
| 258 | 8 | 18500 | 20 | 8 | +2 | +32 |
| 259 | 8 | 18500 | 20 | 12 | +12 | +84 |
| 298 | 10 | 2880 | 17 | 12 | −12 | −18 |
| 299 | 10 | 2880 | 14 | 13 | −15 | −39 |

The change is from any mixed fourth clade to $D$ in the left-minus-right score. Only the right side can contribute. On 258 at $x=24300$ both connectors have size ten, but the right deletion goes from $(1,7)$ to $(2,8)$. On 259 at $24173$ both have size eleven and **every** permitted loss still leaves some minimum after choosing $D$. The recorded price then falls to $(0,0)$ by the original convention. The larger loss on 299 includes two transitions from $(1,7)$ to $(3,11)$. Contrary to the last forecast, no change is confined to the label price. Each of the 45 changed ties changes both prices.

### Why checking the smaller graph is exact

Restrict to states constant on $D$. The resulting graph has $2^{16-3-1}=4096$ vertices after simultaneous complement. This restriction preserves the entire minimum test. Pick one leaf of $D$ and replace every restriction to $D$ by its value there, repeated four times. This commutes with complement and fixes all terminals. A clade outside $D$ still acts as before. A permitted flip of an ancestor was at a constant restriction so remains legal. A flip inside $D$ maps to a loop or to a flip of all of $D$, which is a legal corner transition. With whole-descendant deletions it cannot turn an allowed flip into a forbidden one. A deletion forbidding $D$ would already have forbidden every interior flip. Consequently every allowed connector retracts without extra length. Inclusion supplies the converse.

Build the literal quotient edges. For each nonempty subset of $0,p,q$ store the minimum cost to join those terminals to a free vertex and every damage mask admitting that minimum. Start the singleton at its terminal. For a larger set take all two-way splits at each possible vertex before propagating outward in unit distance layers. This works by splitting an optimal tree at the first branch seen from its free end, allowing that branch to be a terminal. Conversely the union of two connectors and a connecting path costs at most their sum. Intersect allowed masks on each join and take their union over ties. Evaluate the full subset at $x$. To switch from $D$ to a mixed fourth, invalidate every mask containing the fourth coordinate. Prices of masks omitting it are unchanged, and among masks containing it only the singleton can be needed to attain either minimum price. This last step would fail for a tariff that did not charge whole descendant sets.

The contraction explains how a side may be exceptional without yet needing a new reading. It gives a cheap test for the next campaign. Select training and held calendars by the presence of a constant fourth before fitting, then ask for the last date at which a paid sign can exploit these 45 cases. Compare to the untargeted split above.
