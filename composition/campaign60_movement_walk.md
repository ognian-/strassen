# A cheaper controller with the same two service totals

[Movement](campaign60_movement.md) · [Prediction log](sixty/movement.md) · [Pilot proof](sixty/movement_pilots.py) · [Full leaf](sixty/movement_walk.py) · [Restoration](sixty/movement_switch.py) · [Checks](../test_composition60_movement_walk.py)

**Exchange labels 52 and 53 on the nominated second-leaf order.** On all 116,820 physical tuples the resulting four-order controller saves **23,685** at exactly the old service totals of 9,189,173 and 5,135,904. Its total is **14,553,987,043**. It uses precisely the old recognition questions 41,16,34. The action is selected for the whole leaf. There is no test for the exceptional pilot.

## Replaying the actual service

Keep [the four-leaf contract](campaign58_movement.md#actual-directed-work-on-all-four-leaves). Charge two tests per tuple, directed arc work, repair work when used, 1,000 per unit at each of the two capacities and 48 per installed order. Retain the old orders numbered 12,15,3 on leaves one, three and four. Keep leaf one raw and repair the other three by the prescribed width-four search starting at advance 18 with budget 2,048. Use canonical gate order 50 through 66 when reading each vector of labels.

The [LIX winner on 1653](campaign59_spiralwalk.md) gave a saving of 19 on that pilot before recognition. Replaying all 5,886 tuples of the second leaf gives this [complete bill](../artifacts/campaign60/movement_walk.json). The first two columns bill operations and the final two record service at the capacities after repair.

| Label order | Walk | Repair | 14 | 15 |
|---|---:|---:|---:|---:|
| Original 14 | 8,382,291 | 4,082,370 | 450,519 | 244,731 |
| LIX pilot | 8,378,175 | 4,061,091 | 450,531 | 244,761 |
| Exchange 51 and 53 | 8,377,383 | 4,063,839 | 450,519 | 244,731 |
| Exchange 52 and 53 | 8,377,467 | 4,063,509 | 450,519 | 244,731 |

The pilot order improves work by 25,395 but raises service by 42. Every individual service change at those capacities is nonnegative. Six records lose at 14 and 24 at 15, with 24 distinct harmed tuples. All sixteen combinations of leaf repair choices were checked. None preserves both totals with this order. The best raises the bill by 16,605.

The [next comparison](../artifacts/campaign60/movement_switch.json) keeps the 1653 path fixed. Try one transposition on its nomination satisfying all its successful physical choice comparisons. Of 75 such swaps, ten restore both service sums on the 24 damaged tuples. Freeze the first two in lexicographic gate order and evaluate each on the whole leaf. The predicted new damage in the **total** fails in both. The second even preserves both raw sums, 475,329 and 266,943. Its label vector is
\[
          (65,51,53,52,61,55,56,57,58,60,50,62,54,63,64,59,66).
\]
The deployed controller still needs four distinct orders, already charged 192. Keeping old order 14 installed as a separate fallback would add another 48. The result claims a strict saving at the two aggregate services. Individual tuple costs need not be invariant, and the other eight screened orders are open.

## A work certificate for all 1,358 pilot paths

The [independent calculation](../artifacts/campaign60/movement_pilots.json) is stronger than the proposed internal split. On **every** comparison cell in all four historical pilots the walk work as well as both services is constant. The following finite argument tests the actual viable successors under all released labels. No order-dependent timing approximation is used.
There is a count correction to the LIX summary. Summing the four archived path lists gives 1,358. The earlier prose reported 1,458. All four original lists enter this test.

A failed lookahead at remaining mask $M$ and depth $d$ explores every allowed arc. Keep the exact set of triples $(M,d,j)$ at which a failed child $j$ is tried. For a failed parent take the union of all child sets plus every such outgoing triple. For a successful parent take all failed trials before its first successful child, their descendant sets and the failed-trial set inside that child. Union pays a memoized query once.

At a successful node ordered by names, if there is a successful fixed gate before 50, its precedence and all earlier failed trials are known. Otherwise, in every reached pilot subproblem **every movable candidate is successful**. All its possible winning children recursively have the same set of paid failures. The program checks this last equality literally on the sets. Thus the failed-trial union is independent of which mobile successor wins. At an external step the primary and secondary scores come first. In the winning score group with a movable winner all other movable gates are viable, verified separately. Lower score groups are wholly failed. Therefore the successful physical path fixes all the failed lookahead work, including sharing of failed descendants.

Only one chain of successful calls is needed behind each external success. A failure cannot have a successful descendant. For ordinary advance $j=1,\ldots,47$ the chain pays $\min(8,47-j)$ arcs. Memoized keys have remaining cardinality minus depth $39-j$, different across advances. The opening is special. The forced four widths are paid, then 19 succeeds in the fourth call and two further successful arcs finish it. The other opening query at 19 or 39 pays six successful arcs. Its set of possible keys is disjoint from the first ordinary tail of two, checked by expanding both separately, and the difference 41 excludes every later query. Pay the root and all external frontier widths separately. This reconstructs the exact directed charges archived for each whole path cell.

| Pilot | Paths | Least work | Greatest work |
|---:|---:|---:|---:|
| 781245 | 18 | 1,283 | 1,285 |
| 1653 | 234 | 1,012 | 1,025 |
| 618 | 388 | 1,006 | 1,022 |
| 123 | 718 | 1,006 | 1,021 |

At 1653 the first ambiguous successful internal choice in the winning cell is reached behind ordinary advance 16 at depth one. Either 53 or 56 wins. Each alternative admits **2,223,046,425,600** legal total orders. Both representatives replay the same outer path, work 1,012, repair 911 and repaired services 75 and 39. Yet changing within that very cell gave the new full-leaf saving. A locally sufficient comparison can therefore fail as a rule for transferring an order to a different tuple.

To reproduce the two native leaf panels, compile [the original single-thread walk](fiftysix/stopwalk.cpp) with a C++20 compiler at optimization level three and pass the executable path with the optional `--bin` argument. Without this argument each panel builds it in a temporary directory. Run `composition.sixty.movement_walk` before `composition.sixty.movement_switch`, which reads its archived damage set. The pilot certificate runs in Python independently.

Next test whether the same failed-trial set is forced on each of the 24 other damaged tuples. In reverse, impose their required choices on the pilot partial order before pricing the other surviving transpositions. This tests whether a local proof can nominate an order for a second population without charging a new classifier.
