# Campaign LIV · Exact memory of the Jones programs

[Scope](campaign54_plan.md) · [Programs](fiftythree/atlas.py) · [Degree results](campaign54_lifts.md) · [Real edits and readout prices](campaign54_jones.md) · [Evidence](../artifacts/campaign54/livecuts.json)

**If the order can depend on the input, both quadratic programs need exactly 78 bits on the small near-solution and 2,595 on the large one.** With all auxiliary answers retained the large minimum is 3,308 for both. With one installed order the two minima cannot be reached together in any of the four comparisons.

The tariff is [LIII's](campaign53_atlas.md#gate-equations-and-memory). Compute every node once, including loads and literal constants. A live integer uses one sign bit and at least one magnitude bit. Create the new value before releasing any last operands. Shared addresses hold one value, including on a square with two identical ports. Keep all fourteen outputs. In the retained version also keep every named auxiliary. The arithmetic program and its operations are fixed. The optimization treats loads as instructions and allows **every** topological ordering. No reread or recomputation is available. The following bills exclude the instruction stream and assume the chosen order is public. Storing both schedules and using a one-bit selector is a different policy.

| Program | Printed small, large | Optimal small, large | Optimal keeping auxiliaries, small, large |
| --- | ---: | ---: | ---: |
| Direct degree twelve | 123, 4098 | 78, 2596 | 78, 2596 |
| Degree eight | 125, 4100 | 78, 2596 | 80, 2598 |
| Degree eight with $\rho=1$ or 17 | 127, 4102 | 78, 2596 | 80, 2598 |
| Degree six | 135, 3736 | 78, 2595 | 83, 2600 |
| Degree five | 136, 5014 | 78, 2596 | 89, 3149 |
| Five auxiliaries at four | 135, 3736 | 78, 2595 | 94, 2790 |
| Four at four | 160, 4465 | 82, 2596 | 100, 3149 |
| Seven at three | 141, 4287 | 78, **2232** | 101, 2802 |
| Six at three | 147, 4477 | 78, 2798 | 103, 2812 |
| Sixteen at two | 159, 4480 | 78, 2595 | 137, 3308 |
| Fifteen at two | 158, 5207 | 78, 2595 | **135**, 3308 |

The cubic gain from the seventh coordinate persists even when that value has to survive. On the other hand, the apparent large difference between the two quadratic programs disappears on the large input. Small printed costs or few variables alone do not predict the optimum. The two $\rho$ settings have the same prices here, with different costs of updating a retained value on the $c$ line.

## Complete trade-offs when the same order serves both inputs

Each entry is **(large, small)** in bits. All coordinates in a pair are attained by the same legal order.

| Program | Retain auxiliaries | Entire Pareto frontier |
| --- | --- | --- |
| Fifteen | No | (2595, 89), (2596, 84), (2604, 82), (2970, 78) |
| Sixteen | No | (2595, 90), (2596, 84), (2604, 82), (2970, 78) |
| Fifteen | Yes | (3308, 141), (3344, 139), (3738, 135) |
| Sixteen | Yes | (3308, 143), (3380, 139), (3573, 137) |

For a common 137-bit small-input ceiling with retention, the sixteen-coordinate program beats the fifteen-coordinate program on the large case by 165 bits. At 139 the fifteen-coordinate program wins by 36. These reversals test an installation decision that an input-specific optimum misses.

## A cut proof that keeps the order constraint

[Flow and ordering algorithm](fiftyfour/_live.py) · [Independent replay](fiftyfour/livecuts.py) · [Individual orders and exclusions](fiftyfour/_livecuts.json) · [Joint certificates](fiftyfour/_jointcuts.json)

At an instruction $i$, the completed set is a predecessor ideal $A$ containing its operands and excluding $i$. Charge the weight of $i$ and of each vertex of $A$ still needed by an unexecuted consumer or the final answer. For some earlier pins $B$ require $B\subseteq A$. For later pins $C$ require $A\cap C=\varnothing$. The least bill at this position is one minimum cut.

* Give each vertex $j$ two indicators, completed and released. A source-side indicator is true. Put a directed edge of capacity $w_j$ from completed to released.
* A completed consumer implies each operand is completed. A released operand implies every consumer has completed. Force every retained release indicator false. Encode implications and pins by edges of capacity $1+\sum_j w_j$. Force operands of $i$ true and $i$ false on the completed side.
* Any finite legal cut pays at least the required live weight. For every admissible ideal one can set every permissible release true, attaining that weight. Every ideal with these pins is realizable immediately before $i$ by topologically sorting its interior and exterior. Add $w_i$ explicitly.

For example, the two positions 97 and 98 of the fifteen-coordinate program are the two arguments about to be combined for reading 6. Requiring either one to follow the other forces at least 2,595 bits at that second position on the large input. With no anchors considered together, the largest individual floor is only 1,866. A bill that is feasible separately at each gate can therefore fail on every route.

**Construction of the certificates.** Start with a chosen subset of gates and a linear extension of their order. Test each chosen gate as a pin, with earlier and later pins prescribed. Whenever the cut exceeds the cap, delete redundant pins and exclude the entire pattern “$B$ before $i$ before $C$”. In particular a pin edge carrying no flow in a certifying flow can be dropped. When every bound passes, the smallest minimizing ideals are nested. For consecutive pins the intersection is admissible at the earlier pin and the union at the later. The directed cut objective is submodular, by checking one directed edge, so both new cuts minimize. Inclusion minimality gives nesting and the later ideal includes the earlier pin. Sort each difference in the original topological order. Either this produces a schedule or an additional gate can be pinned at an unpaid peak. Each refinement rules out an order or adds a pin. The finite end case is the full order. The optional `trial` routine regenerates decisions for an individual cap.

For the two-input search, every nonnegative combination of the weights yields a valid cut bound at the combined cap. An actual schedule must pass *both* replays. We refined by peaks on either input and by positions where the minimizing cuts disagreed, then pruned the resulting exclusions. For instance the certificate against (3343, 140) includes the weights $w_{\rm large}+32 w_{\rm small}$. No assumption that weighted sums generate the discrete Pareto set is needed.

**Verification.** Reconstruct every ordered program, evaluate both actual inputs, and check its printed trace. Replay each proposed order independently using the number of remaining consumers. On each exclusion recompute the cut with integer flows and check its cost directly on the attaining ideal. Impose transitivity, all mandatory precedence relations and the negation of every exclusion on the pinned gates. Unsatisfiability rules out a full order, since every full order restricts to one on the pins. Discovery used CaDiCaL and a separate compiled flow calculation. The archive replay uses Glucose and a Python flow implementation. For neighboring attainable points $(x,y),(p,q)$ with $x<p,y>q$, rule out $(p-1,y-1)$. Together with the two extreme single-input floors these forbidden rectangles cover every possible improvement. This proof includes nonconvex parts of the frontier.
