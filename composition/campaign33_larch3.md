# Campaign XXXIII · Which exteriors can win?

[Results](campaign33.md) · [Earlier joint study](campaign32_larch3.md) · [Reproduction and input pins](thirtythree/protocol.md)

## A complete directed answer on the 18-class menu of d6 box 125

Both retained regional filters give the same answer. Let $T$ be one legal interior, $p_i(T)$ the attachment price of pooled exterior $i$ and $W_i$ the set of interiors where $i$ attains the least price, including ties. Any interior score added in common to these eighteen comparisons cancels. This is a question at a fixed interior. We do not condition the input family on attaining the global score 853 or change that score.

The twelve distinct price functions of XXXII induce four sets of winning interiors. Denote the classes by $A=\{1,2\}$, $B=\{3,4\}$, $C=\{9,10\}$ and $D$ for the twelve other IDs. Every member of a class has the same winner bit.

| Class | Winner sets containing this class | Winner sets always containing it whenever the row wins |
|---|---|---|
| A | AB, ABC | A, B |
| B | B, AB, BC, ABC | B |
| C | C, BC, ABC | C |
| D | None | A, B, C, D |

Consequently $W_A\subsetneq W_B$ and $W_C$ is incomparable with both. For a caller allowed to return any one minimizer, **two representatives suffice and are necessary**. Take 3 and 9. There are realizations where each group alone wins. For all named ties, retain the group membership and emit exactly one of five sets. Returning the best price or the original label multiplicities imposes different obligations.

### Why there are at most five answers

Use the [previously checked 45 weighted pair marginals](../artifacts/campaign32/stems.json) on the ten variable sites of each mode. Enumerate the product of their single-site supports. Remove each tuple that violates a pair support. All actual interiors survive this operation. Evaluate the 17 differences from ID 1 on each remaining tuple with precisely the archived constant terms. The [outer approximation](../artifacts/campaign33/winners.json) has 808 AB, 264 ABC, 148 B, 26 BC and 40 C tuples. These are counts of tuples in a relaxation. They carry no topology weights.

For the comparison of 1, 3 and 9 only eight sites remain. We formed [the simultaneous child menus](thirtythree/closure.py) below the 18-way cut, then joined sets of states over every unordered bipartition. With bans relaxed at that cut, children of identical menus can be counted by multiplicity. For a nonempty multiset, take the Fitch join of each state of a proper nonempty submultiset with each state of its complement. This is exact for unconstrained binary resolutions by splitting at the top vertex. Each mode used 16,128 multiset addresses including the empty one. [The resulting 269 states](../artifacts/campaign33/closure.json) in each mode give 167 AB, 47 ABC, 43 B, 6 BC and 6 C projected states after the pair checks. Forgetting the other two coordinates is safe once the first calculation excludes D.

### Why all five occur on actual trees

The [canonical comb construction](thirtythree/stems.py) fixes the regional choices and varies the end of one comb without sampling. It supplies [three legal trees](../artifacts/campaign33/stems.json). The two missing outcomes are the interesting direction of the test. The 67-tip child admits nine projected states. We obtain seven by changing the regional choices together and enumerating the last two branches of its 30-child comb. We then condition on a nonnegative difference $p_3-p_9$. The [multiset traceback](thirtythree/trace.cpp) recursively selects a realizing split and two states. Its [physical replay](thirtythree/trace.py) restores actual child IDs, adds every interior clade, tests the bans and required clades and recomputes all 18 prices. Regional charts are retained by both filters. The [second witness archive](../artifacts/campaign33/trace.json) includes the following realizations.

| Winning groups | Archive row | Price 1 | Price 3 | Price 9 |
|---|---|---:|---:|---:|
| AB | stems 0 | 301 | 301 | 302 |
| ABC | stems 1 | 300 | 300 | 300 |
| B | stems 2 | 302 | 301 | 302 |
| BC | trace 1 | 303 | 302 | 302 |
| C | trace 2 | 302 | 302 | 301 |

Archive row indices are zero-based. Exterior IDs begin at one. The directed tests index the concatenation of the three combs and three tracebacks. In each mode 214 ordered inclusions hold and 92 fail with physical witnesses. The clade membership bits at decimal masks 24, 75497472 and 77594624 separate all differing answers on those six trees. Two binary questions cannot name five outcomes. Sufficiency of those three tests on all unseen interiors is open. The old d2 moment cancellations, d10 weighted counts and the earlier two-tree identification result are unchanged. The related [A16 experiment](https://github.com/ognian-/ogi-phylo/blob/754e53873a27af78cb3ea85c6acebdeb7c4094af/publication/A16-stems.md) identifies price functions after a different prior filtering step.

### Implications before pair scoring

On a binary site let a signed score be $1,0,-1$ according as the chosen singleton, both alternatives or the other singleton is present. The Fitch join takes the sign of a sum. This operation is monotone and odd, so $x+y\le0$ propagates from every child configuration to the parent. From $x+y\le0$ and $-y+z\le0$ infer $x+z\le0$. Use opposite orientations only at the same site. The [deletion and closure replay](thirtythree/winners.py) leaves 132 of 324 inequalities at box 125 on reroot, 124 of 306 on palette. It recovers 192 and 182 tests respectively by implication. These are savings on a replay using the retained generators. The discovery pass used the original complete graphs. Inequalities alone do not compute weighted frequencies, so all 45 marginals per mode remain in the score certificate.

## Streaming the display tests

[The builder](thirtythree/display.py) starts at the top. When the parent group has just one owner and its own feasible family is not requested, every productive sibling slot admits that same owner. No sibling owner family needs to be materialized for that group. Mark demanded child tables by reverse dependency, then construct the marked ones. This relies on productive slots of the supplied graphs. A second simplification deletes a test that is a union of retained subtests. Intersecting that union with a candidate owner set gives a nonempty result exactly when at least one subtest does. Intersection with sibling constraints distributes over union. This explains why the reduced probes also work one level down. A strict subset alone would be insufficient.

[The archive](../artifacts/campaign33/display.json) checks exact arithmetic counts, all support rows and 96 additional generated controls. The optimized case retains 13,582 states and 8,545 supports. The identified prefix still has width 255. In one traced run of the optimized family the new, prior and truth-table implementations took 77.52, 63.82 and 28.80 seconds with peak traced bytes 48,491,644, 48,455,828 and 67,559,072. On guard-8 the new method used 605,992 against 908,576 prior bytes. These measurements include tracing and concurrent load. They do not establish a general speedup. No reserve shortcut is applied to an unproved common suffix menu.

## Adjacent actions

[The action experiment](thirtythree/temporal.py) uses the same pinned 105 starts and 30,948 orders. For the graph at the third distinct quote or the last available quote, measure shortest paths with a common auxiliary hub joined to every site at cost two. For a named edge and every two other vertices, sort the three opposite-pair sums. Record the maximum and sum of the gaps between the largest two, before and after removing the edge. Collapse identical edges and reuse the table in reverse order. Add both signed adjacent gains and the zero second-gain indicator. This is the same statistic as in [the arithmetic contact experiment](thirtythree/contact.py).

The full graphs require 28,980 pair distances and their edge deletions another 4,472,028. Duplicating the graph edges leaves every distance unchanged. The [held-lineage totals](../artifacts/campaign33/temporal.json) are 12 for quote, 13 for direct readings, 13 with four-point measurements, 13 with the adjacent window, 12 after permutation and 13 with duplicate features. No proposed feature improves on direct readings even before charging all pair distances. The search found no equal action-labelled summary with disjoint best sets and opposite status of that action. We have no independent prospective evaluation on new founders in this pin. Conclusions about other lineages remain open.
