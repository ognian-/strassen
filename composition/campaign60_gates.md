# LX · Buying a signed crossing table against any number of losses

[Forecast](sixty/periods.md#returning-fault-protection-to-the-tesseract) · [Checker](sixty/gates.py) · [Optimal tables](../artifacts/campaign60/gates.json) · [Cycle conventions](context/irreducibility_proofs.md#5-all-eleven-missing-periods-with-a-price-for-separating-signs)

A gate is the signed count on one physical edge of the tesseract. It records a crossing of one coordinate through zero, conditional on the three other signs. One installed slot gives one such count. Repeated slots are allowed, failures are announced, and full integral recovery is required on the whole cycle lattice. The question prices **additive** data. The order of crossings can still be lost after every edge is known.

Let $k$ equal one plus the number of losses. Reflection reverses coordinate four. In the symmetric service a gate and its reflected image must have the same purchase count. Their eventual signed outputs may differ.

| $k$ | 1 | 2 | 3 | Even $k\ge4$ | Odd $k\ge5$ |
|---|---:|---:|---:|---:|---:|
| Unrestricted | 17 | 18 | 24 | $8k$ | $8k$ |
| Reflection required | 17 | 20 | 27 | $8k$ | $8k+2$ |

## A weighted-girth test

Give an edge its number of purchased copies as nonnegative integer weight. Every cycle must have total weight at least $k$. Otherwise the adversary erases all observations there and a circulation around it is indistinguishable from zero. Conversely, after a legal loss the unknown edges form a forest. Successively solve the conservation equation at a leaf. This uses only signed additions and identifies all remaining edges. An integral cycle can be realized by based paths joined with backtracking, so the lower tests respect the motion contract.

For $k=1$ the minimum is the cycle rank 17. Leave a spanning tree unobserved, for example matching trees in the two layers joined by one vertical edge. For all $k$ there are 24 squares, with each edge in three. Summing the constraints gives the lower bound $8k$.


## One loss

Every 18-purchase solution consists of distinct readings, since losing a different position in a repeated list would leave at most 16 distinct readings. The fourteen unobserved edges must form a forest with two components, and each component must be an induced tree. Any extra internal edge could be erased to close a cycle. Conversely these conditions suffice. All unordered cuts were tested by fixing one vertex on a specified side. Exactly **384** split the tesseract into two induced trees. None respects reflection.

For a proof also excluding 19 symmetric purchases with repetitions, let the zero-weight forest have $q$ components. Every other edge internal to a component must have at least two copies, hence cost is at least $16+q$ plus the number of such extra internal edges. Only $q\le3$ can matter. A reflection-stable component projects onto $m$ vertices of the three-cube and contains both layers on those vertices. Its induced graph has at least $m+2(m-1)$ edges since the projection is connected. Thus it contributes at least $m-1$ extra internal edges. An exchanged pair of components has one member in each layer since crossing a vertical edge would force an intersection.

* With all components stable the excess is at least $8-q$.
* With two exchanged components covering both layers, each layer is itself a three-cube and has five extra edges.
* With one stable component and a pair, the stable component must occupy a single vertical edge to avoid extra cost. Each remaining layer then contains the three-cube minus a vertex, with nine edges on seven vertices, again impossible.

Two induced trees in each layer give a symmetric 20-purchase design. The [file](../artifacts/campaign60/gates.json) lists the exact weights.

## Unrestricted larger budgets

For $k=3$ leave a perfect matching unobserved with no two parallel edges in a square. There are eight such matchings by the recursion at the least unmatched vertex. Every square has exactly one such edge, and every longer simple cycle retains at least half its edges. For $k=4$ read every edge. For $k=5,6$ start with every edge and add one matching or two disjoint matchings from the list. Every square has the required weight, and longer cycles already have weight at least six. Adding one copy on every edge increases the cost by 32 and weighted girth by at least four. This proves all remaining unrestricted entries.


## Reflection at odd budgets

Write $v_i$ for the eight vertical weights, $w_{ij}$ for the twelve horizontal weights duplicated in both layers. The excess over $8k$ is $\delta$. The slack on the square above edge $ij$ of the three-cube is $D_{ij}=2w_{ij}+v_i+v_j-k$. Write $L_f$ for the slack on one horizontal copy of face $f$. Then
$$
 3\delta=\sum D_{ij}+2\sum L_f,\qquad
 L_f=k-\sum_{i\in f}v_i+\tfrac12\sum_{ij\in f}D_{ij}.
$$
For odd $k$, the edges with odd $D$ are the cut obtained by comparing vertex-weight parity with a bipartite colouring. Any nonempty cut has at least three edges, with equality only at a singleton or its complement, as is also seen by counting internal edges on the smaller side of size at most four.

If $\delta=0$, vertex parity must alternate. Its sum on every face is even, forcing $L_f$ odd. If $\delta=1$, the odd-slack cut must have exactly three edges. Therefore it is a star, all other slacks vanish, and a face opposite the centre has alternating parity with zero edge slacks. Its horizontal slack must be odd, again impossible. This proves $\delta\ge2$.

For $k=3$ also test cost 26. Entries may be capped at three since the lower bound prevents any feasible cost below 26. Each horizontal layer needs at least nine occurrences by its six squares. Enumerate the vertical weights $0,\ldots,3$ with even total at most eight. At each edge the required horizontal weight starts at $\max(0,\lceil(3-v_i-v_j)/2\rceil)$. Distribute any remaining budget among the twelve positions and retain exactly the layouts meeting every square. The **64** survivors all have a longer cycle of cost below three. The checker inserts edges in increasing weight order and tests each against the shortest earlier return path. This examines every possible last edge and works at zero weights.

The archive supplies verified symmetric layouts at $k=3,4,5,6,7$ of costs 27, 32, 42, 48, 58. The same addition of all edges proves attainment at every larger budget.


## Retaining an old installation

For a fixed spanning tree, buy all seventeen chord counts first. To insure a further loss, each chord must either be duplicated or have its tree path hit by a purchased edge. These conditions suffice since the original unknown edges form a forest and at most one chord can become unknown. A duplicate can be replaced at the same price by any edge of its own path. Thus the exact additional price is the least hitting set of the seventeen fundamental paths. On the [pilot tree](context/irreducibility_proofs.md#5-all-eleven-missing-periods-with-a-price-for-separating-signs) dropping the least positive bit, exhaustive enumeration gives five additional gates in sixteen ways. At one loss the unrestricted price of 18 rises to **22** if those old chords must stay. By contrast, any optimal induced split permits choosing a new tree joined across it, for which a single extra purchase suffices. This is the same decision-date issue as [the old pentagon](campaign60_middle.md) and [the Jones installation](campaign60_joint.md), witnessed entirely by incidence.

On the [signed Jones chart](context/irreducibility.md#3-the-missing-winding-is-physically-accessible), the graph after contraction has two vertices and four parallel passages indexed by the two remaining signs. The cycles of length two already give every constraint. The two smallest weights must sum to at least $k$. The exact total is $\lfloor k/2\rfloor+3\lceil k/2\rceil$ by balancing the two smallest and matching the second weight on the two larger positions. Either single sign flip exchanges the passages in pairs, so imposing that symmetry costs $4\lceil k/2\rceil$. One extra reading is enough to protect an unprotected minimal three-passage list against one erasure.

Replay with `python -B -m composition.sixty.gates --out /tmp/gates.json`. These costs assume every possible integral circulation, individual fixed readings and independent announced losses, with no price for the software section. The formulas for $k>4$ require repeated purchases.
