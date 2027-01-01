# Can a paid angular reading travel to a new layout?

[Commitments](sixtyone/choices.md#paid-angle-protocols-on-fresh-layouts) · [Earlier prices and quotient](campaign60_choicesangles.md) · [Fresh paired tapes](sixtyone/choicesangles.py) · [All measured signs and decisions](../artifacts/campaign61/choicesangles.json) · [Orientation replay](sixtyone/choicesorient.py) · [Split totals](../artifacts/campaign61/choicesorient.json) · [Further check](sixtyone/choicesreturn.py) · [New damage masks](../artifacts/campaign61/choicesreturn.json)

Two uses of a purchased reading behave differently. At an exceptional terminal the one survival bit chosen on historical ties costs 174 on 124 new ties against 820 for the training-optimal constant. On the full instrument selection problem a pair of previews on disjoint clades costs more than a single preview under both orders in both new panels. Both statements retain the original one-unit fee on each question.

## The paired population

Keep the first 64 charts and both orientations for training. Freeze the [twelve instruments, bins and tariffs](campaign60_choicesangles.md#a-paid-pair-genuinely-supported-on-disjoint-clades). Starting after the 106 historical permutations, take the next eight eligible layouts with seed 612021. For a separate panel take the next two layouts with an exceptional right position, leaving the intervening layouts unused. Both selected exceptions were found within 27 fresh eligible layouts. No angles or sign outcomes enter that selection. The chart numbers used here refer only to this extended permutation list.

Each layout gives two macros, each with fourteen positions and two disjoint four-leaf clades. The [original transform](fiftyeight/_choicessector.cpp) evaluates all 560 entries. Both clade tapes use the first clade's bin addresses. A held observation is a chart and orientation. Keep the orientation undisclosed when choosing the probes, pay even for a blank and give no reuse credit. Under the alternative order put even-indexed positions in each bin first. For each of the 211 probe menus choose the cheapest fitted instrument on each training observation class. Fall back to the training-optimal no-probe instrument on an unseen class. Select the least training bill with position tie-breaking, separately for each menu type.

The first two columns are training sums over 128 observations. The other columns are held sums, 32 for the untargeted panel and eight for the exceptional panel.

| Menu | Training | Even first | Eight | Even first | Two exceptional | Even first |
|---|---:|---:|---:|---:|---:|---:|
| None | 3115 | 3001 | 1079 | 943 | 220 | 258 |
| One first | 3172 | 3044 | 1102 | 985 | 224 | 262 |
| One second | 3167 | 3060 | 1023 | 969 | 226 | 260 |
| Two first | 3201 | 3099 | 1114 | 893 | 232 | 266 |
| Two second | 3214 | 3092 | 1053 | 1046 | 234 | 270 |
| Disjoint pair | 3221 | 3074 | 1133 | 1055 | 232 | 372 |

Training still chooses no preview. Among **mandatory** choices, the one second-clade preview saves 56 on the untargeted panel in supplied order. Two first-clade previews save 50 even first. The same choices lose on the exceptional panel. This is a fixed transfer without a refit on the held layouts. The earlier aggregation routine stores both held orientations in a single bucket when the new population has fewer than 32 charts. The [separate replay](../artifacts/campaign61/choicesorient.json) recomputes the two orientations by chart, checks the combined costs and compares all training menus to LX.

## A more selective purchase

Now compare deletion of a mixed fourth clade with deletion of an available constant one $D$. On the right keep the two exchanged two-leaf clades $A,B$ and the common leaf $L$. Require the first three terminals to be constant on $A,B,D$, and a candidate $x$ to satisfy the two old distance constraints and be constant there as well. Insist on equal original connector costs. Use the [literal 4096-state quotient](sixty/choicesexception.cpp) with simultaneous damage masks and the original costs of removing a clade or its entire descendant set. An answer is the event that the **right price changes**. This question is about one terminal before summing signs.

Fit a Boolean answer at each response, paying one per queried survival bit and ten per wrong answer. Break ties toward no change and resolve unseen responses by the best constant. Choose among all fifteen single masks or 105 pairs. The four historic exceptional positions have 71 eligible ties, 45 changes. The first targeted layout has one constant fourth clade at position 12 on both macros. The second has **two different constant fourth clades** at position four on both macros. These give 124 tests when the tied $x$ and the proposed $D$ are both marked. Each tariff changes on 42 of them.

| Training choice | Training charge | New charge | New errors |
|---|---:|---:|---:|
| Constant change | 260 | 820 | 82 |
| Survival after deleting $D$ | 71 | 174 | 5 |
| Survival after $A$, and after $D$ | 142 | 298 | 5 |

For example, on chart 479 at $x=32253$ with $D=401$ the survival mask is 783, indexed by all subsets of $A,B,L,D$ in low-to-high order. Removing $D$ alone still leaves an original minimum. Yet removing $L$ already blocks all minima, so the two prices remain $(1,1)$. The other four errors all have mask 3855 and the same cheaper alternative. This explains why the survival bit can err even while the two tariffs agree on the change event.

## Which questions would certify the change?

Let $s(U)$ say some original minimum survives deletion of the chosen set of clades and all their descendants. The full answer is decreasing in $U$. In the mixed control every set containing the fourth clade fails. The other bits are unchanged. Thus
\[
 \begin{aligned}
 \text{clade change}&=s(A)\,s(B)\,s(L)\,s(D),\\
 \text{label change}&=s(ABL)\,s(D).
 \end{aligned}
\]
Indeed the mixed control already has clade price one. A constant fourth changes this just when every single deletion survives, counting the no-blocker code zero as a change. For labels the first three together cost at most seven. If any of their subsets blocks, no deletion containing the four-leaf fourth can improve that price. Otherwise the mixed price is seven. A deletion containing $D$ of the same price would remove exactly its own seven labels, so it blocks precisely when $D$ alone does. The formula requires the full descendant tariff.

Every label change therefore changes the clade price. The reverse requires a joint test. A clade-only change would exhibit four survivable singleton losses with the combined $ABL$ loss blocking. On the first 195 tests neither tariff changes alone. The extra survival condition $s(L)$ repairs the initial five errors, but the formulas identify its possible failures, too.

## The two tariffs really do separate

The [further return](sixtyone/choices.md#returning-the-failed-preview) used a new permutation stream with seed 612051. Take the first 400 eligible layouts, avoiding the historical set, from 637 candidate draws. Twenty-eight layouts have at least one exceptional right side. The two macros contribute 56 such positions and **1,048** eligible ties in all. There are 314 clade changes and 270 label changes, with **44 genuine separations**.

The first separation in this stream occurs at draw 78 counting from zero, chart 342, horizontal position nine. The old terminals are $31489,17800$ and the new one $21358$. The costs before damage are both eleven. Take $A=68,B=10240,L=1,D=102$. The right survival mask 831 says all four singletons survive. Yet losing $B,L$ together already blocks the original minima for four labels. Thus the price $(1,4)$ moves to $(2,4)$, changing the clade event alone. Chart numbers here belong to this fresh stream.

Test survival after $D$ first, asking the second question only if the answer is positive. One positive is enough to declare change for the single-question rule. With two questions declare change only after two positives.

| Decision | One test on $D$ | Errors | Second test | Combined price | Reversed price |
|---|---:|---:|---|---:|---:|
| Clade | 1828 | 78 | $L$ | 1440 | 1861 |
| Label | 2268 | 122 | $ABL$ | 1440 | 1762 |

Both two-step tests make zero errors. The simpler rule for clades works here because $s(A)$ and $s(B)$ hold on every measured tie. Its general formula still has four factors. Using the clade rule for labels, or the label rule for clades, costs 1880 each and misses exactly the 44 separated cases.

The [retrospective optimum](../artifacts/campaign61/choicesorient.json) lets every nonempty subset be a possible next probe. Group equal masks, retaining multiplicity. On each current group take the lesser of stopping with the most frequent response, if allowed, and paying its cardinality plus the two child optima over all splitting subsets. The minimum exact bill separately is **1440** for each decision. For both at once it is **1562**. Ask $D$ on all 1048, $ABL$ on the 392 positives and $L$ on the 122 still unresolved. With error charge ten per wrong response, taking both answers as one response when requested together, the minima are unchanged. Only the formulas and the listed fixed tests preceded this draw. The optimal tree bills concern this actual panel.

A next transfer is to buy this information at the last terminal of a bin instead of paying to see an earlier sign. In reverse test whether the same two early clade readings can stand in for the one joint damage question. Equal marginal change rates alone cannot authorize that substitution.
