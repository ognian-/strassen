# LVI · When a turn first repairs the eighteen-word circuit

[Return layers](campaign56_returnlayers.md#first-returns-as-observers-of-one-another) · [Prediction](fiftysix/history_forecasts.md) · [Three oriented records](campaign56_eighteenpins.md#the-equality-classification) · [Computation](fiftysix/pinturns.py) · [Data](../artifacts/campaign56/pinturns.json) · [Independent replay](../test_composition56_pinturns.py)

Read one of the eighteen words as a path of six turns $a_i/7$ using exactly its chosen letter residues $a_i\in\{0,\ldots,6\}$. These steps belong to $E_1$ or $E_7$. Finish with $(7-b)/7$ for the given positive offset $b$. Every path closes. Its winding equals
$$
          1+\frac{\sum_i a_i-b}{7}.
$$
Thus the final integer number of turns gives precisely the missing reading up to the constant. In particular reflecting every step replaces it by the number of nonzero steps minus that winding. This negates the response to the circuit dependence $z$, since each activity indicator is unary.

Fix a starting mark $d/7$ for the seam. After advancing through a subset $A$ of the first six steps the cumulative number of seam crossings is the row
$$
                 K_d(A)=\left\lfloor\frac{d+\sum_{i\in A}a_i}7\right\rfloor.
$$
Measure the response $z\cdot K_d(A)$ modulo seven, where the 18 integer weights are normalized to give one on the final winding. A nonzero response is equivalent to raising the ordinary rank from 17 to 18. This is a question about a new instrument. A prefix with variable final residue need not be a legal divided affine wire row. Only the closed winding has the supplied wire realization.

**Only the third reading can depend on order.** More generally at $k$ sites with ordinary indicators through degree $r$ the response vanishes through $r$ and equals one from $k-r$ onwards. The first claim holds because functions on at most $r$ slots lie in the ordinary space. For the other, subtract the final winding. The remaining floor expression depends only on the omitted turns and the public mark and offset. Here $k=6,r=2$.

Use the same order and seam on the three reduced witnesses, including both representatives of the second orbit because the positions are named. Require a nonzero response in **all three** on the third step. Charge one for the mark, one for the reading and one per adjacent exchange from order 012345. The mark may instead be fixed at zero for free. Each order costs exactly its inversion count. Every permutation has been tested with each of the seven marks.

| Mark numerator | Least travel | Order | Responses |
|---:|---:|---|---|
|0|4|025134|6,6,6|
|1|2|014235|2,5,5|
|2|1|013245|2,2,2|
|3|0|012345|5,5,5|
|4|0|012345|2,2,2|
|5|0|012345|2,2,2|
|6|0|012345|5,5,5|

With a fixed zero seam that early measurement costs five. Paying for a changed mark brings the optimum to two, including the read. The best bound for free reordering alone would miss this cost. Conversely if waiting one more step is allowed, the fourth reading always repairs the rank without moving anything. The test deliberately distinguishes an early deadline from an order-independent answer.

The carry theorem explains where to look for interaction in larger return-layer experiments. Given signed populations indistinguishable by all $r$-site readings, neither the first $r$ positions nor an omission of at most $r$ positions from a common closed path can change their winding difference by reordering. A violation would diagnose unequal closing residues, a changed lift or an unsupported lower-order cancellation.
