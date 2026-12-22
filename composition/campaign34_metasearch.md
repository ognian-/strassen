# Meta-search assessment · Which child should go last?

22 December 2026 · [XXXIV plan](campaign34_plan.md) · [XXXIII findings](campaign33.md) · [Pilot](metasearch_pilot.py) · [Evidence](../artifacts/campaign34/metasearch_pilot.json) · [Tests](../test_metasearch_pilot.py)

**I recommend a separate recurring `metasearch` assignment.** Keep the 51 registered questions. The new question is whether changing the program that searches a fixed problem can reduce the cost of obtaining a verified answer. The most promising addition to the proposed edits is to let a program recognize a named object across local numberings. A single such observation changes the optimum on the Larch3 example.

The assessment concerns the 22 December handoff `metasearch.md`. The finite checks below extend the proposal. They do not measure native speed, establish a prospective success rate or show that topology is a better steering signal than a direct rule.

## 1. What the proposal establishes

The [A17 study](https://github.com/ognian-/ogi-phylo/blob/baf9151c8be88748e043e5122aceae8ee0857e47/publication/A17-stems.md) already exhibited two common attachment templates. The handoff adds an exact recognition panel and the geometry of the entire feasible family. I reproduced its appendix on the pinned tables. I also recovered those tables from the named child subtrees, masks, bans and price comparisons, enumerating all 720 suffixes on each of 308 selected menus. Palette and reroot observations on the same box are paired.

Let a program try two permutations in order until the completed tree separates all required attachment price classes. Require one legal separator on each archived task. Ranks are one-based in the permutation order of `543210`. For palette box $j$ write $P_j$ for the successful ranks. Put

$$
 A=P_{12}\cap P_{14}\cap P_{162}\cap P_{201},\qquad B=P_{15}.
$$

Each of the four intersected sets is disjoint from $B$. Therefore any pair passing the five tests needs one rank from each family. Testing their product gives the converse on all 308 tasks. An independent scan of all 518,400 ordered pairs gives exactly the same 3,360 feasible pairs. There are 14 choices in $A$ and 120 in $B$.

The respective failure sets of $(62,373),(10,181),(3,10),(1,10),(155,181)$ have sizes 5, 5, 10, 10 and 81. They are nonempty and pairwise disjoint. They meet the specified panel in distinct singletons, so deleting any test admits a false positive, and **no four tests suffice**. This concerns exact recognition of *all* feasible fixed pairs. It does not imply five probes are needed to find one good program.

The cheapest 1,680 pairs by attempt count are $A\times B$, with 448 attempts. With full attempts and free prefix reuse there are fourteen minima at 2,128 attachments. Each $a\in A$ ends in `30`. Its matched fallback $a+1$ ends in `03`. Every $b\in B$ ends in `3`. The largest possible common prefix has length four and the matched fallback is unique. The direct prefix rule already optimizes that model.

## 2. A public observation changes the program family

The [native tail selector](https://github.com/ognian-/ogi-phylo/blob/baf9151c8be88748e043e5122aceae8ee0857e47/src/topology_family_stems.hpp#L430-L462) chooses the six child IDs before searching their order. The archived suffix lists them in winning order, so reading that list as priorities would leak the result. Invert the order field to recover the original priorities. The selector below uses only that pre-search map.

On every retained native bank, the two-tip clade with bit mask **`0x80400000000`** occurs at priority 0 or 3. Let $H$ mean it is at position 0. No box ID, success bit or price is an input to $H$.

| Location of this clade | Only 9 succeeds | Only 10 succeeds | Both succeed | Total |
|---|---:|---:|---:|---:|
| 0 | 157 | 0 | 11 | 168 |
| 3 | 0 | 140 | 0 | 140 |

For *every* $a\in A$, its success set is exactly $H$. Every $b\in B$ succeeds off $H$. Thus for all 1,680 programs in $A\times B$ the observation tells us exactly which attempt will return. On these inputs one can go directly to that attempt, preserving even the selected tree of the corresponding pair. This skips the failed-attempt transcript. The statement would fail for a caller requiring that transcript.

**An especially simple implementation** puts the marked child in slot 0 by exchanging labels 0 and 3 when needed. Run order `542130` and verify. On the original 308 menus this executes exactly the successful branch of (9,10). In a deployment, retain the full conditional fallback for missing marks, illegal prefixes and failed price tests.

There are exactly fourteen universal templates after this renumbering. Indeed, if $w$ works everywhere after renumbering then $(w,\tau w)$ covers the original panel, where $\tau$ exchanges digits 0 and 3. The second template must work off $H$, so it cannot be in $A$. The product result forces $w\in A$. Conversely every $w\in A$ works because $\tau w$ is its matched fallback in $B$. The same fourteen vertices and seventeen shared edges now appear as **ordinary adjacent edits of one renumbered template**. This explains a change in connectivity without invoking a new invariant of the trees.

The pilot checked all selected rank-9 or rank-10 trees against the physical bans and all retained exterior prices. Against A17's original first-success traversal, the new choice reproduces the same named tree on only **113/308** tasks and the same full price vector on **238/308**. These numbers compare two different programs. All 308 satisfy the separator contract. The first changed named tree is box 2 in each mode. A17's retained separator problem is also distinct from [XXXIII's all-ties question](campaign33_larch3.md) on eighteen pooled exteriors at box 125.

## 3. What the cost model hides

A forbidden clade is rejected before doing its Fitch join. In the first template of (9,10), 128 of the 140 failed attempts stop after just four joins. Twelve finish legally and fail separation. Counting a completed vector once whenever all six joins finish, the following are exact local counts for this check order. Shared prefixes remain live for free in the retry rows.

| Program | Attempts | Proposal's full-attempt count | Completed joins | Complete price vectors |
|---|---:|---:|---:|---:|
| (9,10) | 448 | 2,128 | 1,872 | 320 |
| (9,62) | 448 | 2,548 | 2,292 | 320 |
| (10,9) | 465 | 2,162 | 1,968 | 368 |
| (62,9) | 453 | 2,573 | 2,379 | 356 |
| Marked choice of 9 or 10 | 308 | 1,848 | 1,848 | 308 |

The 140 avoided attempts save **24 completed joins**, twelve completed prices and 128 failed legality probes relative to (9,10) with a retained prefix. This is the right comparison for paying for the new observation. In a simple additive model with join cost $j$, per-attempted-join legality cost $g$ and complete price cost $v$, the saving before observation and cache charges is $24j+152g+12v$. An implementation that predicts bans earlier, fuses joins or short-circuits prices changes these counts. Measure the actual checkpoint, verification and memory costs. A17's unchanged moment audit alone accounts for over 92% of stem work in either mode.

The exhaustive single-template edit graph still has 14, 10, 4 and 1 components at successive merger levels. The original costs are 2,128, 2,408, 2,548 and 2,688. Under completed joins the levels are **1,872, 2,152, 2,292 and 2,432**. The components on optimal representatives agree. The common initial word is constant along any path on which that many common positions are compulsory. It supplies the lower obstruction while the graph search attains the counts. Allowing shared swaps connects the fourteen optima immediately. One square and three complete braid hexagons fill a disk. The tests verify each attachment arc, including the last path 51–9–15–75.

## 4. A changed bank and an exact failure-price threshold

The [A17 control choices](https://github.com/ognian-/ogi-phylo/blob/baf9151c8be88748e043e5122aceae8ee0857e47/tests/topology_family/a17_stems.py#L128-L167) reuse the underlying regional subtrees and select different six-child banks. I reconstructed all four, checking the aggregate legal orders and successes against the published controls. An order is counted successful only if it is legal and separates the classes. The first rule abstains outside slots 0 and 3. The exploratory extension swaps the marked child from **any** of the six slots into slot 0, abstaining if absent. Fractions below report successes over applicable menus. The other columns use all 308 tasks per row.

| Selection | Some legal separator among 720 | Fixed pair (9,10) | Slots 0 or 3 | Any slot, rank 9 |
|---|---:|---:|---:|---:|
| Native | 308 | 308 | 308/308 | 308/308 |
| Combined | 308 | 299 | 299/299 | 308/308 |
| Carriers | 206 | 159 | 157/159 | 160/162 |
| Shuffle | 144 | 36 | 20/32 | 40/78 |
| Rarity | 78 | 3 | 3/52 | 4/195 |

On combined selection, eight missing cases have the clade at slot 4 and one at slot 5. All fourteen renumbered native optima and **only those fourteen** work on every combined menu. Simply moving the marked child to the end of rank 9 while preserving the other five relative positions also gets 308. This is a strong direct control. On carriers, box 42 in each mode already refutes the universal rule. The mark is in slot 0, both 9 and 10 fail and rank 1 succeeds. A missing mark and a bad prediction are distinct failure modes. These are retrospective tests with related inputs. Future assessment needs new child banks or independently retained grammars and a frozen rule.

### A second control for the geometry

Restrict the following experiment to the 308 native, 308 combined and 162 carrier menus with the mark available. On these 778 instances normalized ranks 9 and 1 together always provide a verified fallback. On other inputs the ordinary conditional search is still required. For each of 720 normalized first orders charge one unit for failure in the first two groups and $w>0$ per carrier failure. This scalar loss is an experimental tariff. It does not measure native work.

The full nondominated list of first-failure triples is

| Native | Combined | Carriers | Orders | Example | Loss |
|---:|---:|---:|---:|---|---:|
| 0 | 0 | 2 | 14 | 9, `542130` | $2w$ |
| 10 | 3 | 0 | 16 | 7, `542310` | $13$ |

Thus the optimum switches at **$w=13/2$**. With the three groups separately weighted the wall is $2w_c=10w_n+3w_b$ for positive weights. At equality there are six adjacent edits between the two optimal sets, including 9 ↔ 7. Either side alone has no first homology after complete square and braid fillings.

At equality the induced complex has 30 vertices, 43 edges, 15 polygons and a single three-cell. Attach a cell only for a complete orbit of a set of adjacent transpositions. The edge, polygon and volume boundary ranks over the binary field are 29, 14 and 1. Consequently the graph has fourteen independent cycles. The polygonal complex has zero first Betti number and **one second homology class**. The complete complex has trivial reduced homology. The apparent void is the boundary of a hexagonal prism, generated by $s_1,s_2,s_4$ with one-based adjacent positions. The two hexagons are joined by six commuting squares. All twelve orders on its vertices have the same weighted loss and the same fallback contract.

This computation gives a specific higher-dimensional control for [operation links](campaign33_proofs.md#schedules-links-and-periodic-controls) and the Work2 line. Check whether a common cache budget and legal restoration can realize these same relations. In reverse, return the first failing physical edge or face to the search grammar. The filling here is in the space of permutations. It makes no claim that Fitch operations commute or that every physical execution path realizes a three-cell.

## 5. What to include in Campaign 34

1. **Meter algorithms under a fixed contract.** Compare A17 traversal, (9,10), (9,62), recomputation, retained prefixes, marked renumbering and stable move-to-last. Include attempted legality checks, candidate generation, live versions, verification, any fallback, cold setup and repeated use. Preserve a strict named-output control separately. Use the same input bank in each paired test. Cross shared storage with coordinated edits to isolate their effects.
2. **Transfer a certified skipped computation to tree search.** In [the existing search](thirtythree/search.py) all six clades of a seven-leaf ordered tree include the common root. If an edge can change at most $S$ clades, the clade bound is at most $\lceil5/S\rceil$. Skip it at the goal and whenever the closure bound already reaches this cap. Pairwise checks confirm the maximum is identical for every ordered pair. This can skip 1,960 shared, 132 rotation-only and all 17,424 TL-only comparisons, **19,516 of 52,272** dense table entries. Skipping the entire TL mask installation additionally requires a cheap certificate for the cap and closure separation. Reprice setup and probe placement. Independently compare both queues, shortest distances, all shortest predecessors and a strict trace on 36,802 tasks. Return any change of tie order to the program equivalence checker.
3. **Transfer a certified shared calculation to the signed compiler.** Keep the signed DAG, barrier, dates and peak objective identical. Compare recomputing deadline ancestry per bound with retaining the cumulative masks already used by [the exact solver](thirtytwo/peak.py). Try a second candidate ordering under active deadlines. Reuse an unconditional retirement shortcut only where proved. Check positive certificates by signed replay and negative cases against the original solver. Include the 144 ties and tight and impossible dates. Send any discrepancy back as a smallest invalid rewrite. Solving faster at the same peak advances this line independently of matrix rank.
4. **Defer predictive claims to a budgeted test.** Freeze family splits before tuning, keep both modes of each box together, and avoid treating the old larger-tree replay as unseen. Include direct clade identity, overlap, structural role, prefix length, graph degree, uniform proposals, equally large random neighbourhoods and a verified local descent. Expose only paid observations. Compare spectral or Walsh proposals on legal, observed domains. Report regret, failure count, peak bytes and total time through the first correct result including planning and fallback. If the direct rule explains the gain, retain it as the deployment baseline.

The strongest precedents in the read-only poly_complex continuation are the generated versus realizable strategies in `strong-Morse-strategy-engine.md`, the change under subdivision in `strategy-subdivision-noninvariance.md`, the lower-dimensional maximal route in `finite-relative-strategy-search-theorem.md` and the 609 candidates in `pareto-meta-search.md`. They motivate checking the grammar and paying for observations. The prism gives us a finite case where the dimension cutoff alone changes the answer. The failure-price threshold gives RDIC a direct piecewise control. In reverse, use RDIC's tied-action tests on the winning orders at the threshold before identifying two program states. The [display timings](campaign33_larch3.md#streaming-the-display-tests) explain why all such transformations need end-to-end measurements.

### Proposed register entry

| ID | Assignment | Required controls |
|---|---|---|
| `metasearch` | Optimize the search procedure under a fixed answer contract. Meter independent and shared edits, named-child renumbering and fallback. Replay one checked rewrite in each Strassen domain. | Preserve all 3,360 feasible pairs, the five-menu lower bound, fourteen common optima, the carrier counterexample and the prism at 13/2. Keep the 51 other assignments. Report measured costs separately from proxy losses. |

## Replay and limits

The default run reads only the local project code and [derived evidence](../artifacts/campaign34/metasearch_pilot.json). The projection includes a dictionary of 720-bit success rows. Each native entry gives mode, box, dictionary index, marked digit and prohibited remaining-child subsets. The control entries end with legal counts instead of forbidden subsets. A digit of −1 means the mark is absent. The projection suffices for the finite enumerations. Physical verification requires the original inputs.

~~~sh
python -B -m composition.metasearch_pilot > /tmp/strassen-meta-check.json
cmp /tmp/strassen-meta-check.json artifacts/campaign34/metasearch_pilot.json
python -B -m unittest -q test_metasearch_pilot test_frontier test_geometry_pilot
~~~

For full reconstruction set `OGI_PHYLO` to an A17-compatible checkout and `PHYLO_RESULTS` to its results root. The program checks the A17 reader digest, the two order, condition and probe tables, the pool and the A15 retained-grammar pins. It uses the R21 and A13 inputs of the [earlier replay](thirtythree/protocol.md#external-inputs) and `larch3-A17-B17.qrfvZtIE/stems`. The independent enumeration reconstructs the named prefix, checks regional backpointers, verifies the original probe prices, reruns the selected branch on all used coordinates, and enumerates every suffix on varying coordinates. Contributions from invariant coordinates cancel in comparisons. The existing regional and moment premises are inputs. Neither sibling repository needs modification.

~~~sh
python -B -m composition.metasearch_pilot --rebuild > /tmp/strassen-meta-full.json
cmp /tmp/strassen-meta-full.json artifacts/campaign34/metasearch_pilot.json
~~~
