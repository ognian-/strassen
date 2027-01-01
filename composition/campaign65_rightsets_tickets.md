# Two final purchases and disjoint rounds

[Prediction](campaign65_rightsets_predictions.md) · [Quote and matching replay](sixtyfive/rightsets_tickets.py) · [Complete results](../artifacts/campaign65/rightsets_tickets.json) · [Independent order checks](../test_composition65_rightsets.py)

## What can one waiver buy?

Retain [all 144 tapes](campaign64_rightsets_steer.md), including failed validations, resumed quiet tapes and the original edits. Test every ordered pair of final quotations $a,b\in\{1,2,3,6\}$. Announce a release at or after the third paid validation, subject to the same gross-face limit. At this release replace the earlier single terminal purchase by **two consecutive offers**. When no purchase is enabled neither is offered. On each enabled offer, buy if affordable, unless exercising the one cancellation. The second offer is tested even if the first was unaffordable or canceled. No revenue comes in between. The two purchases share the four units of required collateral, retained throughout and reserved after the last if either was bought.

At pre-face balance $e$, face $f$ and accumulated payments $s$, an offer $h$ is compulsory if $e+f-s\ge4+h$. After both offers the exact permanent grant is
$$
          \max(0,s+4[s>0]-e).
$$
An offer that is unaffordable consumes no cancellation. A release at a later validation replays every intervening obligation. The archive checks both orders, each date still affordable at the original face, and all three cancellation choices where available.

| Face | Tests | Above grant seven without waiver even with full disclosure | Above seven with one waiver |
|---|---:|---:|---:|
| Eight, actual promises | 2,304 | 504 | 72 |
| Nine, posted ceiling | 2,304 | 648 | 72 |
| Two, constant unit | 144 | 0 | 0 |

**The only failures with a waiver are the 72 edited tapes at $(3,3)$.** There $e=-1$ after the third validation. Either quotation alone is affordable at both faces and the first purchase that survives cancellation already requires eight. The paid tape has no later admissible date. Thus one waiver cannot restore seven even with complete foresight. A second waiver restores it. The paid price eight is sharp uniformly with one waiver.

In the opposite direction the following policy achieves all 2,232 remaining variable-price cases **without knowing either fee at release or the second fee at the first offer**. On the edited balance release at three. Cancel the first fee if it is three. Otherwise pay when due and retain the waiver for any second payment that would raise the total above two. On the quiet balance $e=1$ at face eight release at three. The first six is unaffordable. Every other first fee is at most three. Cancel a second payment that would push the total above four. At face nine wait until four on the quiet branch. The new balance is $-7$ with no affordable terminal payment. These rules also preserve the original single-offer controls and unit results in the replay.

Order matters before allowing cancellation. On an edited tape at face eight, $(3,1)$ buys three whereas $(1,3)$ buys one, requiring eight and six respectively. On the same tape at face nine, $(3,2)$ buys three and $(2,3)$ buys two. With the waiver the **minimum** permanent grant after full fee disclosure is order independent across all cases tested. The symmetry follows because the cheaper of two individually affordable offers can always be retained alone and the other canceled. If only one is affordable it can itself be canceled. This argument uses the shared collateral and unchanged intervening balance. It does not imply a causal decision realizes every order-specific minimum.

## Equal attendance on perfect matching rounds

Use the [actual six active games and competitor masks](campaign64_rightsets_joint.md). Require each round to be a perfect matching, allowing the same pair on different dates. A projected exception buys one entire edge. Physical exceptions pay separately for its appearances. Test both initial commitments at all three horizons.

**The first discrepancy still occurs at degree four**, even if the rounds themselves have to be distinct. The graph count changes. Enumerating all fifteen possible matchings and their round multisets gives the following figures, with round permutations identified.

| Degree | Round multisets | Distinct active graphs | Graphs separating the fees |
|---|---:|---:|---:|
| 1 | 15 | 15 | 0 |
| 2 | 120 | 120 | 0 |
| 3 | 680 | 670 | 0 |
| 4 | 3,060 | 2,895 | 244 or 291 |

The larger count occurs at horizons two and three under immediate commitment. The corresponding multiset counts at four are 251 or 301. In the 1,365 four-round sets with no repeated matching, the [independent count](../test_composition65_rightsets.py) finds 130 or 157 discrepancies. The following four distinct rounds work in every regime. Each row partitions the active games.

| First pair | Second | Third |
|---|---|---|
| 22,48 | 89,135 | 137,172 |
| 22,48 | 89,137 | 135,172 |
| 22,135 | 48,137 | 89,172 |
| 22,137 | 48,135 | 89,172 |

One projected exemption suffices and two physical ones are necessary. The previous arbitrary-regular lower bound still rules out earlier discrepancies even when inactive partners may be used, and one can append an inactive perfect matching to each row. When every active pair is compulsory, degree five has no repeated edge. At six add $(22,89),(48,135),(137,172)$ to the complete graph, yielding two versus three. Exactly two of the fifteen extra matching choices work. When every one of the 153 pairs is compulsory, degree seventeen is simple. At eighteen add the displayed matching and any disjoint matching on the remaining twelve. A complete graph on an even number of vertices admits the cyclic decomposition recorded at eighteen. For either size, relabel this decomposition so the extra matching is absent if all rounds must differ. This is possible because there are more perfect matchings than rounds and relabeling acts transitively on them.

When the requested client remains hidden, the replay rebuilds the feasible commands for the entire six- or eighteen-game support. At three losses mask 1011 can promise domain three before the bin, while 887 requires observing the bin. Their distinction on 137 and 172 survives the new schedules. Thus the round requirement changes the family of projected incidence graphs while leaving both the three onset prices and the hidden-domain decision intact. Conversely the [one-bit command test](campaign65_rightsets_cycles.md) asks what the receiver actually needs to know when two different physical histories share a paid label.
