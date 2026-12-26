# LIV · A replacement after one named erasure

Keep [LIII's two eight-dimensional residual spaces](campaign53_boundaries.md#every-normal-and-every-erasure-count-on-the-variation-panel), the 352 fixed rows and the same 66 individually priced additions. Indices below are positions on that panel. Install a spanning bank $B$ of distinct rows. Allow $q$ erasures in all. After the first loss $x$ is named, buy at most one row, with the remaining $q-1$ losses allowed to include this purchase. There is no later recourse. Charge acquisition plus the worst branch, without credit for the lost row. In the **return** market one can buy $x$ again or switch to an unused label. In the **fresh** market only unused labels are available. No second live copy is permitted.

## Optimum at every loss count

| Total erasures $q$ | Initial rows | Minimum total units | Initial minimum tariff | Return bill | Starts | Fresh bill | Starts |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 8 | 8 | 26,885 | 26,885 | 4 | 26,885 | 4 |
| 1 | 8 | 9 | 26,885 | 30,248 | 7 | 30,248 | 5 |
| 2 | 9 | 10 | 30,258 | 33,631 | 2 | 33,635 | 2 |
| 3 | 11 | 12 | 36,995 | 40,370 | 8 | 40,610 | 8 |
| 4 | 14 | 15 | 47,375 | 50,988 | 48 | 50,992 | 48 |
| 5 | 18 | 19 | 60,820 | 64,433 | 12 | 64,435 | 12 |
| 6 | 22 | **23** | 74,538 | 78,152 | 16 | 78,155 | 16 |
| 7 | 25 | 26 | 84,920 | 88,537 | 6 | 88,538 | 12 |
| 8 | 28 | 29 | 95,769 | 99,387 | 6 | infeasible | 0 |

Counts of starts refer to the displayed optimum bills. The total units column charges one for each acquisition under either feasible rule. The same [initial examples](../artifacts/campaign53/normals.json) attain all three minima in each row. Always repurchasing $x$ on that particular bank attains the return optimum. Other starts can tie by switching. At $q=1$ the seven optimal starts include banks costing 26,886 and 26,887. At $q=7$ six fresh optima spend **84,921** and pay 3,617 for the worst repair. The other six spend 84,920 and pay 3,618. Comparing initial prices alone loses half the answers.

### The residual certificate

For $q\ge1$ every post-purchase bank must have at least $q$ hits on every nonzero normal. So must $B$. Each mask $M$ already has an installed hit by spanning. Erasing such a hit and adding one can never increase its count. A tight mask has $|B\cap M|=q$. When $x$ is lost, the exact purchase list is

$$
\left(\bigcap_{M\ni x,\ M\text{ tight}} M\right)\setminus (B\setminus\{x\}),
$$

deleting $x$ as well in the fresh market. If there is no such mask, doing nothing works. The intersection enforces simultaneous repair in both spaces. Mask 6 has only eight labels. At eight erasures **all eight** must be installed, so a first loss here forces repurchasing exactly that label. At nine erasures neither market can work.

At $q=6$ the [parity certificate](../artifacts/campaign54/returnbanks.json) still applies to every initial bank and to each post-purchase bank. For clarity, LIII's weighted ten masks require 318 units in width 21. The two exceptional loads of 17 and the others at most 15 give capacity at most 319. Every multiplier is at least two, so all ten counts must equal six. Five of those masks have exclusive-or the entire panel, contradicting the odd installed width. This forces 22 before the purchase. With no purchase on any branch the bank needs $q+1$ hits, whose static minimum is 25. One purchase brings the attainable total to 23. The same lower argument with the other static widths gives the whole unit column. Thus parity moves the exceptional width to **six** actual losses, one later than in the static game.

### Exact tariff search

[Recheck the six adjusted price bounds](fiftyfour/returnbanks.py) with their integer multipliers $a_i$, $d_j=2p_j-\sum_{i:j\in M_i}a_i$ and sorted prefix sums. Every $q$-hit bank of width $w$ costs at least $(q\sum_i a_i+\sum_{j\le w}d_{(j)})/2$. For $q=1,2$ check the cheap banks directly. Increasing the initial width and paying for a replacement is already too costly on that branch, by the next adjusted entry or the cheapest $w+1$ raw prices. Never buying needs the next static minimum, also too costly. This leaves only the minimum starting widths.

1. For one and two losses enumerate all banks up to the claimed bill less the cheapest possible purchase. At three losses the two disjoint masks 80 and 6 require three each. The three pairwise unions 0, 1, 51 of the remaining disjoint groups require group counts permuting $1,2,2$ at width eleven. This gives **846,917** starts through the fresh ceiling. Screen by the 119 original normals and five additions, then compute the repair intersections and their least maximum prices.
2. At larger loss counts use the largest installed price $p_x$. Its erasure leaves a $q$-hit bank $A$ after repurchase. On this branch the bill is exactly $p_x+\operatorname{cost}(A)$. For $q\ge5$, mask 6 forces $p_x$ at least its $q$-th price. At four losses the group counts must be $4,4,2,2,2$. Every one of the 381,024 choices with all prices below 3,613 fails a displayed mask. So $p_x\ge3613$ here. Enumerate the cheap post-purchase banks by the adjusted prefix bound, undo one swap in every possible way and include $A$ itself. Recheck all first losses. This proves exclusion even if a different purchase would be made at each loss.
3. [Sweep all proper flats again](fiftyfour/returnflats.py), using their 4,183,798 maximal members for the final decisions. The two rank censuses, size histograms and 266 cheaper banks match LIII. This tests each surviving candidate, including all ties. The [archive](../artifacts/campaign54/returnflats.json) gives the winners and every maximal hit mask relevant to a veto, indexed by its 66-bit integer. Any smaller proper flat extends to a maximal one. Extending preserves a veto because the hit mask shrinks. For a feasible bank a tight mask can only shrink away from its installed hits.

Every optimal initial and post-purchase policy above simultaneously minimizes the number of purchased units. Hence an arbitrary common nonnegative fee per acquisition added to a positive multiple of these tariffs preserves the optimum starts. With only equal fees there may be more starts. Also each exhibited minimum **initial** bank attaining the displayed worst bill remains optimal if only the replacement price is multiplied by any $\lambda\in[0,1]$. The bill is a convex combination of the initial cost and the full bill. This argument makes no assertion for a surcharge $\lambda>1$.

## How many normals have to be retained?

Require exactly the legal choices, including the decision to skip a purchase, for both markets on **all** price-optimal starts. Each forbidden action after a given loss supplies the set of normals that would veto it. Remove duplicate sets and supersets. [Branch on a remaining obligation](fiftyfour/_hitmenus.py), using any one of its columns and deleting all obligations hit. A dominated column can be suppressed for the minimum. Restore all columns that preserve this minimum to count all unordered ties. A normal can be replaced by a maximal-flat representative without losing any of its vetoes. Thus the minima are over all rational or real normals. Tie counts enumerate distinct maximal-flat hit masks.

| $q$ | Minimum | Ties | Additional to LI's 119 | Additional to LIII's 124 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 23 | 1 | 14 | 13 |
| 2 | 9 | 546 | 0 | 0 |
| 3 | 8 | 93 | 2 | 0 |
| 4 | 11 | 49 | 4 | 2 |
| 5 | 11 | 33 | 4 | 2 |
| 6 | 8 | 1 | 1 | 0 |
| 7 | 7 | 3 | 1 | 0 |
| 8 | 7 | 1 | 1 | 0 |
| Together | **34** | **24** | **17** | **15** |

The joint problem has 1,991 distinct obligations, only 51 minimal. [Thirty-four of them have pairwise disjoint veto sets](../artifacts/campaign54/returnmenus.json). Thirty-one singleton sets force exactly the same masks across all 24 minimum menus. These 31 alone reject **every** one of the 266 cheaper static banks. The old three-bank obstruction is still present. Every pair of the 266 shares some rejecting normal but the [three named banks](../artifacts/campaign54/returnflats.json) do not share one. The best single mask rejects 264 and there are 38 covering pairs. A small certificate of price optimality can therefore be inadequate for certifying the choices a controller can make after deployment.

## How much of the first loss must the installer see?

At a fixed installed bank one message means one actual purchase decision. Minimize the number of messages over the tariff-optimal starts for that market. Each entry gives **legal messages / lower bound from separate normal tests**. The first pair of columns keeps the optimal price. The other pair allows every tariff at the same starting banks. In the relaxation a message can be selected afresh for each affected normal at the same loss.

| $q$ | Return | Fresh | Return, unrestricted price | Fresh, unrestricted price |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 2 / 2 | 2 / 2 | 1 / 1 | 1 / 1 |
| 2 | 6 / 4 | 2 / 2 | 2 / 2 | 2 / 2 |
| 3 | 10 / 6 | 8 / 4 | 8 / 4 | 8 / 4 |
| 4 | **10 / 4** | 7 / 4 | 7 / 4 | 7 / 4 |
| 5 | 12 / 8 | 8 / 4 | 8 / 4 | 8 / 4 |
| 6 | 12 / 9 | 6 / 3 | 6 / 3 | 6 / 3 |
| 7 | 12 / 10 | 6 / 3 | 6 / 3 | 6 / 3 |
| 8 | 14 / 11 | — | 14 / 11 | — |

The fresh columns have their own optimum bills. For example, at two losses a return policy can also use just two messages if it pays four more. The [complete changes](../artifacts/campaign54/returnadvice.json) on each optimal return bank there are six, three, two messages at replacement caps 3,373, 3,375, 3,377. The [cover search](fiftyfour/returnadvice.py) solves both the actual and relaxed questions.

### A stronger result for arbitrary restrictions and setup fees

Across the **111** distinct optimal $(q,B)$ there is always an elimination order of losses with this property. When removing a loss, the sets of still present losses served by its admissible actions are nested by inclusion. [Each order is recorded](../artifacts/campaign54/nestcost.json). It survives deleting arbitrary actions or losses, including removal of every private repurchase. One must still check that every retained loss has an action.

This gives a direct solution with **any nonnegative setup fee per action**. Pay once per distinct action used. With unit fees it minimizes the message count. Number the remaining losses in elimination order.

1. Process losses in order. Raise the current loss's dual price by the least residual fee on an incident action, subtracting this amount from all its incident residuals. Record a tight action containing the loss, choosing the lexicographically largest incidence word read from the **last** loss to the first, with one preferred.
2. Visit the losses backwards. Buy the recorded action if the loss is still uncovered.

All dual prices are feasible. Bought actions are tight. If a positive-price loss $h$ were covered by two purchases recorded at $i<j$, then $h\le i$, since earlier tight actions would have prevented the increase at $h$. The action for $j$ misses $i$ or the reverse pass would have skipped $i$. Nestedness at $h$ then puts the $j$ action strictly inside the $i$ action on that suffix. The $i$ action was tight and available at $j$, contains $j$ and wins the reverse lexicographic comparison. This contradiction proves that every positive dual price is charged exactly once. Primal and dual bills agree. With unit prices this also exhibits a matching number of losses with pairwise disjoint action sets.

The [algorithm](fiftyfour/_nest.py) and the cover recursion were checked at all 4,368 combinations of market, optimum bank and price cap. Of these 1,222 are feasible. The [tests](../test_composition54_variations.py) verify the weighted dual and chosen actions directly. This proves a transferable sufficient condition for compressing a shared decision in the search and RDIC lines. It depends on whole sets of histories served by actual actions.

### Where nestedness fails

For one erasure take $B=(0,1,2,3,4,5,14,16)$ costing 26,894. On three losses and three fresh purchases the true response matrix is

| Lost | 7 | 18 | 15 |
| ---: | ---: | ---: | ---: |
| 0 | 0 | 1 | 1 |
| 2 | 1 | 0 | 1 |
| 4 | 1 | 1 | 0 |

No row can be eliminated first here. Every pair shares a purchase, and even in the full catalogue no purchase serves all three. Two messages are necessary. On this three-action restriction half a unit of each label is a fractional cover of cost $3/2$, sharp by summing the three constraints. Thus the obstruction affects actual integrality.

**First failure.** If starts are ranked by optimal return bill, the first whose unrestricted list fails nestedness costs **30,257**, nine above optimum. If the alternatives themselves must fit in the budget, the first failure is at **30,267**. Both use this unique bank. The same thresholds hold in the fresh market because deleting private options preserves nestedness and this witness works there too.

[Enumerate the 153,258 eight-row price candidates](fiftyfour/nestbreak.py) through the larger limit after reserving the cheapest purchase. The old mask relaxation leaves 26,925 to check. For each of the 8,637 simultaneous bases, express all 66 rows in each basis by exact integer numerators and a common nonzero denominator. A replacement works precisely when its coefficient on the missing row is nonzero in both bases. Check every possible affordable tariff cap, starting with the entire action list. Removing any currently nested loss preserves the property for a smaller family, so getting stuck certifies failure. Wider banks cannot afford a purchase in this range. A wider bank robust without a purchase has the universal skip action. [The resulting histogram](../artifacts/campaign54/nestbreak.json) exposes both thresholds separately.
