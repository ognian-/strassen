# Campaign XXIII · Transport, signed programs and future decisions

20 December 2026 · [Campaign](campaign23.md) · [Frozen choices](twentythree/protocol.md) · [Matrix windows](campaign23_matrix.md) · [Verification](../test_composition23.py)

The question shared by these experiments is which choices can be made before an edit is known. A price, an active set of values, a legal program and a decision rule carry different information.

## Isolating mixed overlap graphs

[Driver](twentythree/transport.py) · [Cycle masks, projections and failed ranks](../artifacts/campaign23/transport.json) · [Ambient data](twentytwo/transport.py)

In the XXII eight-vertex panel, only graphs with eight edges are mixed. Each connected such graph has exactly one cycle. The two instances have the same 17,973 labelled graphs in this stratum and the same 264 possible cycle masks. A mixed graph admits both a section with a common frame and a locally admissible section collapsing a fibre in the glued quotient.

**Strip leaves.** For a fixed admissible section, a leaf is attached along the shared subspace together with its chosen section vector. If the vector is already in the overlap the choices agree there. Otherwise both vectors are outside it and extend the given identification by one dimension. The attachment is along isomorphic subspaces. If the old fibres inject into their quotient, both sides still inject in the enlarged quotient by the direct-sum presentation of a pushout of two injections. A previously killed vector stays killed. Also any common frame on the smaller graph can be extended along this identification. The common reading agrees and the section reads one, so the remaining basis vectors can be completed in its kernel. Thus a fixed section collapses precisely when its cycle restriction collapses. This argument concerns restrictions of actual sections. A prescribed cycle choice can fail to extend through a particular set of attached product menus.

| Instance | Length of mixed cycle | Distinct mixed cores seen | Mixed eight-vertex graphs |
|---|---:|---:|---:|
| 107 | 8 | 1 | 1 |
| 364 | 5 | 3 | 327 |
| 364 | 7 | 12 | 75 |
| 364 | 8 | 2 | 2 |

In 364 the three five-cycles have masks 12496, 139568 and 143744. Each occurs in 109 mixed graphs. In 107 the only core is mask 91721. Deleting any cycle edge produces a forest where the attachment argument excludes collapse, so each identified cycle is edge-minimal. The minimum sizes here refer to cores of the specified mixed graphs.

**Deterministic projection after injectivity.** Decode the signed section addresses in the old register, restrict to the cycle, identify its overlaps and then its section vectors in binary coordinates. Record the rank of every original fibre there. Among 682 distinct cycle and section addresses, 244 collapse and 438 inject. In every injecting case construct 18 common coordinates. Start with the prescribed reading and try further binary covectors in a fixed order given by odd multiplication modulo $2^{18n}$ for $n$ cycle vertices. Clear the section pairing. Accept a row only when it increases rank on every fibre. The archived trial indices recover all accepted rows. Invert all frames, verify their first vectors, readings and every overlap in the original coordinates. The largest search used 6,471 attempted rows including restarts. Exhaustion would have left a question open. This finite success gives no general existence theorem for arbitrary subspace families.

## Two more digits and paired cuts

[Code](twentythree/lifts.py) · [Dual rows, witnesses and inverse matrices](../artifacts/campaign23/lifts.json)

Repeat the actual product sum lifts from XXII. The digit solver fixes one odd coordinate on each of the first two factors by unit rescaling. At every solved linear system enumerate the normalized fibre, rebuild all coefficients over the integers and check the next modulus. At each failure verify the dual against the actual derivative and error. The counts below are normalized solutions. A previous report's count of extendible parents need not equal the number of children.

| Trial | Support | Mod 2 | Mod 4 | Mod 8 | Mod 16 | Mod 32 |
|---|---|---:|---:|---:|---:|---:|
| 61 | Fixed | 3 | 0 | 0 | 0 | 0 |
| 61 | Movable | 3 | 4 | 0 | 0 | 0 |
| 186 | Fixed | 8 | 3 | 3 | 3 | 3 |
| 186 | Movable | 8 | 40 | 160 | 640 | 2,560 |

In 186 only presentations 3, 4 and 5, numbered from zero, survive even the first extension. Their movable counts at 32 are 1,024, 1,024 and 512. The 61 obstruction persists when the support is allowed to move. The finite tower does not establish an infinite lift.

On each of the unequal panels 2 and 9 choose two of the four dimension-18 fibres. Cut each at the first or the last coordinate independent of the reading, rebuild every affected overlap, and retain dimension 17. Try seeds 2300 through 2323 for a common projection. Counts of successful projections are 327 and 358 out of 576 attempts respectively. Each of the 48 paired cuts has a verified projection. Failed searches do not certify a projection obstruction.

For each choice reoptimize right inverses with the [fixed-rank bound](twelve/transport.py). With a lost line, retaining a set of incoming overlaps requires their span to have codimension at least one, and that span must avoid the lost line. The first condition is independent of projection. The second is checked against the actual kernel. Complete the selected span to a complement, invert the projection there and evaluate every directed round trip. Greedy losses range from 5 to 8 and 6 to 8. Optimized losses range from 4 to 6 and 2 to 6. For every cut at least one projection attains the projection-independent lower bound.

## Corner subsets, compiled values and angles

[Subset prices and signed transports](../artifacts/campaign23/rotations.json) · [All minimum vertex sets](twentythree/common_values.cpp) · [Intersections](../artifacts/campaign23/common_values.json) · [Signed target replay](campaign23_history.md#signed-transport-and-conditional-target-codes)

Take the square with $p=2975,q=6632$ from XXII. Use the same fourth terminal around each face. Index the four corners cyclically from zero and name a subset by its bit mask. Price all 15 nonempty intersections of clade menus by the full four-terminal Steiner recursion. Reroot each recovered tree at zero. Verify every edge on all sixteen signed coordinates. On each turn retain a wire only if both its clade and the path producing its parent survive.

| Targets | At each corner | All four | Inclusion-minimal masks exceeding the corner price |
|---:|---:|---:|---|
| 4 | 11 | 12 | 3, 5, 10, 12 |
| 4 | 11 | 12 | 5, 10, 12 |
| 8 | 12 | 13 | 5, 6, 10 |

Both diagonals, masks 5 and 10, are incompatible on every target. The price-eleven example is just one of the two price levels. A common optimal tree is already impossible on some two-corner subset in every case.

Could the corners compute the same **set of normalized signed forms** by different optimal trees? Retain the vertex set at every tight state of the Steiner recurrence, union sets at all tight splits, and adjoin the current vertex at every tight move. Deduplicate sets irrespective of parent order. Every minimum tree has such a decomposition by splitting at its first branch or terminal. A tight union has exactly one more vertex than the number of edges. For each nonempty intersection sample a set, recover a spanning tree separately in each participating graph and replay the signed wires. The 64 single-corner families contain 159,600 sets with multiplicity. Exactly 108 of the 240 subset queries admit a common minimum set. In every case this agrees with the common-tree test. Even allowing different parents leaves all sixteen joint failures in place within this move model.

### Conditional prediction

[Independent shapes](twentythree/angles.py) · [Matched counts and every miss](../artifacts/campaign23/angles.json)

Use the first XXII squared Gamma pairing, zero padding and height two. The rule predicts forced turnover above 0.097, the rounded midpoint of the two inherited equal-price means. Compare against exact common price on every terminal. Equal canonical trees suffice to disprove forced turnover. Different canonical trees can be caused by ties. Match the four ordered cone sizes before and after the edit, and then compare every forced case with every compatible case having those same sizes. The equal-cone, perfectly shared control has zero norm and is kept out of the score.

Fifteen fresh root rotations yield 36,750 targets, 1,475 price changes and 4,642 canonical changes at equal price. None forces turnover at equal price. This left no positive matched pairs. An additional holdout moves the rotation inside the first four leaves on sixteen labelled pairs. Of 39,200 targets, 6,219 change price. Among the 32,981 remaining cases, 11,100 have alternative canonical choices with a common optimum, and **87** force turnover. The rule detects 27 of 87 and misses 60. It also labels 25,051 compatible targets as forced. Across 1,236 size-matched pairs the forced case has a larger score 257 times, smaller 647 times and equal 332 times. The direction inferred from the pooled means reverses on these matched pairs. No score was used to omit a solve.

## Signed products across private dots

[Finite library and programs](twentythree/compiler.py) · [Front and controls](../artifacts/campaign23/compiler.json) · [Steering](../artifacts/campaign23/steering.json)

Choose two output rows, two output columns and two inner coordinates. Use the seven-product identity on this block with three independent binary signs on the row, column and inner bases. Restore the third inner coordinate by four direct products. Five of the seven products serve two outputs each. This gives $3^3 2^3=216$ signed blocks. Test them alone and with every remaining single output from each of 41 hosts, hence 44,496 assemblies. Retain the 1,854 distinct direct controls. Normalize signs and merge identical products across the two parts. Replay the complete coefficient arrays, including zero cells, directly from the signed operations.

For $P$ live products and $m$ outputs, the transpose of a live output circuit on $m$ inputs costs its addition count plus $P-m$. Bound that input circuit by the number of distinct nonunit signed target forms. Add the separate count of distinct nonunit input demands. The assembly checks this lower bound, applies the XIX transposed synthesis and measures peak live wires backwards from the outputs. Input sums use a fixed explicit addition order. This does not optimize general arithmetic circuits.

Compared with the same core and direct dots, 1,908 candidates save two products, the rest save one. The plain block attains **11 products and 22 additions**, including all input stages, with 18 peak live wires. The retained one-core candidates have peaks from 22 through 32. For each mask and product count take the cheapest compiled choice. Compare to the XIX piecewise-linear price envelope on all positive slopes, using its breakpoints and the unbounded tail. Nineteen of 100 retained choices improve the old envelope somewhere. The control at mask 216 improves the 11-product bill from 28 additions to 22.

**Steering.** On core and new dot indices $(0,3)$ and $(1,2)$ take the first three choices in each of ten repeated incidence classes. Use 27 training hosts and 14 held out. Compile all 30 candidates per menu. The XXII score adds ten times the number of shared products to the summed best squared alignments of new forms. Across 28 held-out menus it misses the best price on all 28, with 523 lower-priced alternatives and total regret 103. Choosing the first or least-support candidate, or using the training incidence mean, achieves zero whole-menu regret. Conditional on the 280 incidence groups the angle score misses 149 groups and 168 gains, regret 149. First choice misses 135 groups, regret 140. The earlier conditional success does not generalize to this menu. All candidate costs, ties, peak liveness and missed indices are retained.

## Prices that arrive before or after a choice

[Lower hulls](twentythree/dispatch.py) · [Programs with crossings](twentythree/hybrids.py) · [Edit states](twentythree/fold.py) · [Dispatch](../artifacts/campaign23/dispatch.json) · [Crossing results](../artifacts/campaign23/hybrids.json) · [Transitions](../artifacts/campaign23/fold.json)

For every mask prune each complete program and price it by $a+bp$ where $p>0$ is the product price. Intersect all unequal-slope pairs at positive rational prices, retaining a crossing only when both lines are minimal. Test every breakpoint and one rational price between successive breakpoints, including the two tails. Equal lines keep all attaining addresses. This determines all winners for every positive real price. A program optimal before $p$ is disclosed must simultaneously attain the smallest intercept and the smallest slope, by the limits at zero and infinity. Conversely those two minima suffice.

| Library | Breakpoints | Requests with no choice valid at every price | Minimum edit states if price is given at selection |
|---|---:|---:|---:|
| Original 149 signed hosts | 0 | 0 | 64 |
| Add one ordinary schoolbook program | 21 | 31 | 512 |
| Also add 100 completed crossing programs | 10 | 178 | 512 |

The empty request is included. Each run also replays 1,023 one-bit changes with a changing price through the actual signed programs. The original host family needs 256 states for its first optimum and 64 for any optimum even if the price is revealed later. The single added program creates exact breakpoints from 12 to 50, including $43/3$ and $45/2$. For instance at mask 216 the low-price and high-price choices have disjoint optimal sets. No state count can remedy late disclosure on those requests.

For an additional test complete each retained crossing candidate to nine outputs with a separate direct dot per missing output. Recover all nine cones, verify all coefficients and let these complete programs compete after arbitrary pruning. They give a strict price improvement on **177** masks at some positive price relative to the 150-program menu, including 165 at price 33. These gains can occur on subrequests or supersets of the original request. The 19 improvements against the XIX envelope are a different comparison.

### When do pair checks suffice?

Let $G=\mathbb F_2^d$ and let $A_j(x)$ be the set of allowable decisions on mask $x$ for price class $j$. For late disclosure replace this family with its pointwise intersection first. If some set is empty the problem is infeasible. Otherwise put
$$
 P=\{u:\ \forall x,j,\quad A_j(x)\cap A_j(x+u)\ne\varnothing\}.
$$
For each decision $a$ let $B_{ja}$ be its domain. Then
$$
 u\in P\quad\Longleftrightarrow\quad
 \forall j,\quad \bigcup_a \big(B_{ja}\cap (B_{ja}+u)\big)=G.
$$
This gives a direct criterion for the subgroup question. On masks draw an undirected edge for every difference passing the domain test. $P$ is a subgroup exactly when every connected component is a clique. Indeed a path adds its step differences. Equivalently test each sum of two passing differences against all masks and prices. A failure supplies both a path of length two and a translated input witnessing the missing edge. With unique decisions $P$ is always a subgroup because equality is transitive.

**Joint decision condition.** For a state depending only on the current request, preservation under every toggle makes the equivalence classes cosets of a subgroup $H\subseteq P$. A decoder exists precisely when every coset $x+H$ has a common decision at each price. Thus even when $P$ is a subgroup, identifying its full cosets by pair checks works exactly when each such clique has a common member of the corresponding menus. A pairwise-intersecting family with empty total intersection is the obstruction. For insertions and clearings as well, clearing one coordinate of two equivalent masks keeps them equivalent. Subtract the new difference from the original one. Every singleton bit present in $H$ must itself be in $H$. So the only possibilities are coordinate subspaces. Conversely retaining the other bits implements all three transitions including restorations.

This also gives the minimum over deterministic machines that may remember extra history. If two histories ever reach the same state, translation followed by selective clearing forces every subdifference of their difference to pass the pair test. For the actual host menus the pair set itself is a coordinate subspace and passes the full coset check, giving both the lower bound and the attained machine. The general exhaustive four-state illustration optimizes congruences of masks.

For the original menu the ignored mask is 22, covering bits 1, 2 and 4. Every other difference has a separating future. Each augmented menu permits only zero difference when the price can change. Exhausting the $7^4=2,401$ tables of nonempty subsets of three decisions on four inputs yields 468 failures of subgroup closure and 60 further failures of whole-class intersection. Encoded by decision bit masks, $(1,2,3,3)$ exhibits nonclosure and $(3,3,5,6)$ has all pairs compatible but no common decision. These controls distinguish the two hypotheses of the decoder proof.

## Probes and division budgets

[Stream generator and schedule optimization](twentythree/execution.py) · [Streams](../artifacts/campaign23/execution.json) · [Prime ledger](../artifacts/campaign23/primes.json)

Draw 24 streams with two switches, 24 batches per stream and widths 256 or 1,024. The first 12 streams train the schedules. Every one of the 39,552 input tuples is distinct. Train one local order per stream and charge the same two graph evaluations and tests per training row under every policy, including the fixed-order control. Compare both orders against direct residual evaluation on every probe and full batch. Probe decisions only use the current four-sample probe.

For a paid interval $[i,j)$ include both probe bills at $i$, the retained choice on all full batches, and a lag $j-s$ for each switch $i<s\le j$. A switch with no subsequent probe is charged to the horizon. Optimize a single common schedule over the training streams by dynamic programming over endpoint and total lag. Keep only the cheapest prefix for each exact lag. Evaluate the 22 nondominated training schedules on holdouts without adapting the schedules to holdout switch times.

| Policy | Holdout nodes | Total lag |
|---|---:|---:|
| Always frozen | 695,806 | 280 |
| One probe | 564,275 | 280 |
| Probe every batch | 540,445 | 0 |
| Period six | 527,169 | 64 |
| Period nine | 568,183 | 76 |
| Best training work | 539,480 | 49 |
| Minimum training lag | 515,630 | 0 |
| Training lag nine | 504,661 | 10 |

Period six wins the head-to-head after the second switch. The training-lag-nine schedule is the best retrospective holdout result. A lag budget of zero already improves on period six in both measures within this panel. These schedules use the training distribution of change times. Lag measures waiting to observe a change, independent of whether the new probe accepts the local order.

**Forward polynomial windows.** Keep the old union list at start 1136. Before looking at starts 1168 and 1200 fix a budget per window of 9,000,000 divisions at degree four and 200,000,000 at degree five. Each list has sixteen constants and there are 32 inputs per window. Confirm every selected value by segmented sieving, and independently count trial divisions in C++ on 4,704 distinct within-window values in total. Record the work inside an unfinished candidate separately. If a list ends before the budget, stop and retain the unused balance.

| List | Entire lists | Fixed budget | Reversed constants within each input | Constants outermost |
|---|---:|---:|---:|---:|
| Old union | 331 | 263 | 263 | 265 |
| Single | 333 | 264 | 263 | 264 |
| Pairs | 306 | 261 | 260 | 260 |
| Current union | 329 | 264 | 263 | 263 |
| Spectral | 121 | 121 | 121 | 121 |

The pair advantage from XXII does not persist. The highest fixed-budget total shifts from a single and union tie to the old list with constants outermost. The [timing ledger](../artifacts/campaign23/primes-seconds.json) separates screening, ranking, verification and the independent work ledger. Ranking summed over the four windows took approximately 1.9, 5.7, 1.6 and 63.0 milliseconds for single, pairs, union and spectral respectively. Verification dominated the 918-second run.
