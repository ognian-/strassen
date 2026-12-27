# Can a clock repair a missing point?

[Installation theorems](campaign54_walkfaces.md) · [Exterior measurements](campaign54_punctures.md#ordered-crossings-and-the-first-visible-degree) · [Frozen tests](fiftyfour/compression_plan.md#time-references-punctures-and-outages) · [Code](fiftyfour/walkmenus.py) · [Search](fiftyfour/_walkmenus.py) · [Evidence](../artifacts/campaign54/walkmenus.json) · [Independent replay](../test_composition54_walks.py)

On the 1,680 nine-step walks keep $s$ and $K$ when based, $s$ and $Q=s\wedge K$ when free. Here $s$ lists windings and $K$ sums ordered wedges of signed crossings. A selected point makes all joint entries supported on it and the other selected points available. Data are integral. We count points read together, without charging each crossing, coordinate or arithmetic operation.

The most striking result is that **with the same full power data, loss of a compulsory point has different remedies depending on the starting mark**. For free recovery a single turn count always repairs the pilot panel. For based recovery even the complete table of turn counts can fail. The table forgets the starting time. Measuring the first and third steps suffices.

## How many sites to install

Compare the directed multiset of spatial edges, the full power from exact complex velocity lags, its unpadded periodic version, and edges together with full power. Every comparison uses the same labelled walks. A side observation or time sample is taken on the originally marked representative. For free recovery we allow several outputs of the observations for one spatial cycle, requiring only that *different* cycles never collide. No extra clock is built into $Q$.

| Side data | Target | Pairs still to distinguish | Shared installation | With one failure | Worst when side data arrive first |
| --- | --- | ---: | ---: | ---: | ---: |
| Edges | Based | 972 | 24 | 48 | 4 |
| Edges | Free | 438 | 24 | 48 | 4 |
| Full | Based | 824 | 22 | 44 | 2 |
| Full | Free | 802 | 22 | 44 | 3 |
| Periodic | Based | 14,964 | 40 | 74 | 13 |
| Periodic | Free | 14,430 | 38 | 66 | 13 |
| Both | Based | 28 | 8 | 16 | 2 |
| Both | Free | 6 | 8 | 16 | 3 |

The last column is the worst size of a minimum fixed menu for the announced class, intact and chosen before readings. For instance, for based recovery from edge counts, 360 classes require two, 50 require three and six require four. Single-target classes cost zero. For free recovery the distribution on the 128 unresolved classes is 116 at three, 12 at four. The four-site worst values meet the lower bound against all ordered topological readings. Agreement on nine steps should not be extrapolated to all lengths. The [degree counterexamples](campaign54_punctures.md#why-stopping-at-any-fixed-degree-will-eventually-fail) already start at twelve steps.

## A finite proof with deletion sets

For each pair of histories with common side data and different target, list the singleton, pair or triple supports of entries where their observations differ. Restricting the calibrated cuts to any subset just deletes the other letters. Thus the pair collides exactly when the deleted points meet every distinguishing support. Start at the empty deletion and insert supports one at a time. If the current set misses the new support, branch on adding any one of its members. Discard supersets. Induction gives every minimal bad deletion. Take the union over pairs and discard supersets again. This second reduction matters. In these eight experiments every remaining condition is a singleton or pair.

A sufficient installation meets each such condition. Branching on a member of an unmet condition and recursing on the remaining conditions gives the exact size per class. For shared selection let $a$ be one plus the number of erasures. Each condition needs total multiplicity at least $a$ on its members. The [archive](../artifacts/campaign54/walkmenus.json) lists the minimal bad deletions, a witnessing pair of zero-based walk numbers for each, and a minimum intact site menu. The tests read the selected points again from the paths.

The shared constraints split as follows. In the first three rows the two targets give the same component sizes.

| Side | Compulsory points | Components on remaining involved points |
| --- | ---: | --- |
| Edges | 24 | None |
| Full | 4 | 18 separate pairs |
| Both | 4 | 4 separate pairs |
| Periodic based | 24 | 6 pairs, 2 triangles, 2 complete graphs on four |
| Periodic free | 16 | 4 pairs, 2 triangles, 2 complete graphs on four, 2 copies of a six-vertex complete graph missing two disjoint edges |

Count $a$ per compulsory point and $a$ per separate pair. A complete component on $h\ge3$ vertices costs $h\lceil a/2\rceil-(a\bmod2)$. The last six-vertex component costs $6\lceil a/2\rceil-2(a\bmod2)$ by splitting it into two triangles for the lower bound and discounting the endpoints of a missing edge for odd $a$. These formulas hold for every loss count. The computer also enumerates the optimal multiplicities through three losses, capping each at $a$ since excess never helps.

## Repairing the original 48 sites

Count an incident for each pair and failed point that newly loses the distinction. The following time menus must work across all possible single losses and all side classes. Step and position indices count from one. Turn indices enumerate the nine ordered direction pairs in lexicographic $E,N,D$ order, including the cyclic seam. A turn reading is its occurrence count. A step reading is its direction and a position reading is the vertex after it. These are counts of sensors with different answer alphabets.

| Side and target | Vulnerable points | Incidents | Smallest position set | Smallest step set | Smallest turn set | Sites repairable by one different point |
| --- | ---: | ---: | --- | --- | --- | ---: |
| Edges based | 24 | 1,290 | 1–5 | 1,2,4,5 | Impossible | 0 |
| Edges free | 24 | 1,224 | 1–5 | 3,5,7 | 1,2,4 | 0 |
| Full or both based | 4 | 34 | 1–3 | 1,3 | Impossible | 0 |
| Full or both free | 4 | 12 | 2,3 | 3 | 1 | 0 |
| Periodic based | 32 | 746 | 1–5 | 1,3,4,5 | Impossible | 8 |
| Periodic free | 24 | 108 | 1–5 | 2,4,6 | Impossible | 8 |

The last column allows a replacement chosen once the dead site is known. Intersect every newly unsatisfied condition with the unused cells and take the common intersection. Replacing the same cell at a fresh point always works. A second location inside another already measured triangle conveys no new information in the full topological model. Here a spare means one of the previously unused calibrated cells.

For time repairs take the set of differing coordinates per incident. A minimum hitting set gives the exact repair. An empty set proves impossibility. For example, 26 of the 34 full-power based incidents agree on all turn counts. If the failed point is known before choosing the step, one step suffices for two of the four failures and two are still needed for the other two. If the failed point and the actual full-power class are disclosed first, the repair can be chosen per remaining pair.

The raw records under `losses` give menu size, pre-existing pair misses, incidents, vulnerable points, and control details in that order. Each control records a universal repair, the price histograms per failed site and per failed site with known side data, and the number of incidents immune to that control. A negative price denotes impossibility. These histograms omit cases where nothing was lost. The inner 24 points by themselves already miss 14 full and 30 periodic pairs for either target. For those rows the remedy covers only the additional losses. In contrast all 54 recover every pair while intact. With all 54 the periodic free experiment admits the single universal turn reading 1 after one loss. The `spares` lists are for 24, 48, 54 and the computed shared minimum, with null for an incomplete baseline.

## The linear control

Place the literal gaps $1,3,6$ on a line and return by a closing segment for topology. All such loops contract away from any off-line point. Retain the nine forward steps for power. Their directed spatial edge multiset recovers the order by sorting along the line. Full power leaves 840 classes. The position at time four separates every remaining based pair, whereas a fixed set of individual directions needs four samples. Periodic power leaves 85 classes and requires eight position or eight direction samples in either separate fixed menu. Turn counts alone fail for both powers.

On the square board without punctures, full power leaves 856 classes and needs four positions or four directions. Periodic power leaves 104 classes and needs seven of either. The position and direction prices with both full power and edge counts are three and two. Thus the loss of topological variation on the line can accompany a *decrease* in the price of an extra time reference or an increase, depending on the frequency grid.
