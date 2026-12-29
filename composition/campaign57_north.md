# The site with a free interpolation coordinate can be skipped

[Prediction](fiftyseven/north.md) · [Earlier conductor](campaign56_raystrip.md) · [Literal tree](fiftyseven/northgame.py) · [All cuts and first queries](../artifacts/campaign57/northgame.json) · [Pivot enumeration](fiftyseven/northdegree.py) · [Certificates](../artifacts/campaign57/northdegree.json) · [Checks](../test_composition57_north.py) · [Exact type count](campaign57_requesttypes.md)

In the 25-ring experiment removing north at six can destroy four digits of interpolation capacity while leaving the decision price unchanged. It can also decrease the decision price by one with **no** loss of capacity. For a prescribed decision the direction of prediction matters.

## A sharp degree using only small pivot lists

The input has one Boolean request per physical site of the [five-ray strip](campaign56_raystrip.md), radii 5 through 29. We use its centre, order, unwrapping, modulus 625 and $x^2 y$ target throughout. A one in the answer means failure to interpolate by an integer polynomial of the label. The sensor asks one literal membership question at a time. Compare constant cuts $c$ with the repeated pattern $(0,2,4,2,4)$ having its second member changed to $c$. The numbers on either side of the arrow are before and after removing the north site from the eligible requests.

| Background | Cut at 6 | Image length | Decision degree and worst number of probes | Polynomial classes |
|---|---:|---|---|---:|
|Constant|0|50 → 50|85 → 85|3|
|Constant|1|50 → 50|95 → 95|3|
|Constant|2|50 → 50|95 → 94|3|
|Constant|3 or 4|50 → 50|100 → 99|6|
|Pattern|0 or 1|44 → 40|124 → 124|7|
|Pattern|2 or 3|40 → 40|125 → 124|7|
|Pattern|4|44 → 44|124 → 123|7|

In particular the maximum possible degree **125** is attained on the original avoidance strip. Each residue is independent under integral polynomial selection. Within one residue order the candidate rows at a Newton step by valuation of the current basis value, then by site. Branch on the first present compatible pivot, with all earlier positions absent. An infeasible residual cannot be repaired since the current coefficient must solve its congruence and later terms remain multiples of the same product. Subtract a solution and multiply the product by the difference from the pivot. As in LVI the ambiguity of that solution annihilates every remaining product. If no informative pivot is present, positions with product and residual both zero are free and every other position still under consideration is absent. Four pivots suffice because the product gains a factor of five at every step.

This partitions the successful masks into disjoint boxes with mandatory set $P$ and free set $F$. Count the masks and the successful masks containing each bit. By monotonicity a bit is irrelevant exactly when it occurs in half the successes. Put those bits low. A box contributes $(-1)^{|P|}$ to the alternating sum on the rest if no free bit remains there and no mandatory bit was removed. Every other box cancels or is excluded. On every nonconstant residue tested the alternating sum is nonzero on the full relevant support. Multiplying the success polynomials and then complementing therefore gives the displayed exact degrees. A binary tree of worst depth $d$ gives a polynomial of degree at most $d$ by expanding its accepting paths. Reading all relevant bits attains the bound. The class column has separate certificates, a clique incompatible in pairs and an assignment checked by Newton evaluation. The archive verifies the same lower count after erasure.

There is also a general implication. A free coordinate in the image gives an integral polynomial that is one there and zero on every other site. Any partial solution can then be corrected at that coordinate independently. Consequently **every** prescribed feasibility decision ignores that site. The converse fails even at constant cut zero in the table. Keeping a bit eligible but refusing to read it is safe precisely when it is irrelevant. In a row where the degree drops, a truthful answer on all eligible subsets is then impossible.

## Paying before the seam is disclosed

On just radii 5 and 6 the same north bit is irrelevant at **all 25** cut pairs, including when cut 6 is changed. The joint answers agree on all 512 pairs differing there. We recomputed all truth tables, the earlier uncompressed minima and the two children for every forced first probe. For fair independent request bits each entry below is the disclosed mean optimum.

| Cut at 5 | Cut at 6 equal 0 | 1 through 3 | 4 |
|---|---:|---:|---:|
|0|11/4|57/16|189/64|
|1 or 2|21/8|111/32|99/32|
|3 or 4|73/32|411/128|99/32|
|Worst depth in each column|6|8|7|

If both cuts arrive after one question the worst depth stays eight. For mean cost against the worst cut, the unique best opening is outer northwest (bit 7), with price $15/4$ versus $57/16$ disclosed. For uniform cuts the unique best is inner northwest (bit 2), with price $1337/400$ versus $2517/800$. It alone minimizes the largest increase, at $1/4$. Outer northwest preserves the individual mean optimum in twenty of the 25 cases. Thus choosing a question that serves the greatest number of clients optimally does not minimize uniform cost.

Indices are zero-based, east, north, northwest, west and south in that order on each successive ring. A literal on-demand address costs four bits plus the reply throughout the two-ring game, or seven plus the reply for the 25-ring table. A shared decision tree already knows which address to read. A disclosure of both cuts takes five bits in fixed length. If cuts are public immediately after the first question, only the timing of that disclosure changes.
