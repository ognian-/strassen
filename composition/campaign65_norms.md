# Three prices at isolated norms extend to open intervals

[Original finite criterion](campaign63_marks.md) · [Three specializations](campaign64_marks.md) · [Calibration variants](campaign65_marks.md) · [Exact specialization](sixtyfive/norms.py) · [Counts](../artifacts/campaign65/norms.json)

In the seven-report, three-coordinate, two anonymous deletion problem, the sharp total and peak costs are **27 and 6 for all but finitely many real $0<r<1$**. Both hold on an explicit neighbourhood of each of $1/2,1/3,1/4$. The universal seven reports in LXIII give the upper bounds with no dependence on $r$.

Each report is a row $(x,y,z(r))$, with unit costs 1 and 2 for $x,y$ and cost $i$ for each monomial $r^{i-3}$ in $z$ with $i\ge3$. Keep the global affine calibration and the sorted basis bound $3a+b+2c$ on six of the purchases from [LXIII](campaign63_marks.md#finite-lower-certificate). Under total 26 the maximum single cost is at most 15. Use cap five and total 35 separately for the peak question. Generate **all** partitions in the cap, including repeated attenuated marks.

The critical issue in varying a norm is that both data rank and nuisance rank can jump. First test rank and global calibration by minors of the seven rows augmented by a constant column. If calibration is possible and the rank is three, eliminate one coordinate with nonzero normal coefficient. Pick the last coordinate if possible. Denote the two surviving coordinates by $u,v$. Then the three unknowns give all affine linear functions of $u,v$. For increasing surviving five-subsets $I,J$ consider the five-by-five matrix
\[
                        [1,u_I,v_I,u_J-u_I,v_J-v_I].
\]
The condition is rank three more than the rank of the last two columns, for every alignment including $I=J$. Indeed the first three columns act on the input difference and the others on one input.

All the minors used here are integer polynomials of degree at most 24 and coefficient one-norm strictly below $B=10^7$. Calibration minors have at most one variable column. For the affine test the product bound is at most $120\cdot15^2\cdot7^2\cdot4<B$ since $x\le15,y\le7,\|z\|_1\le5$. This includes every possible choice of eliminated coordinate and every smaller minor. The choice itself is determined by the calibration minors.

Consequently one specialization $r=1/B$ has exactly the generic ranks. For a nonzero polynomial factor out its lowest power and compare the nonzero integer constant against a tail of modulus strictly less than one. The complete census there gives the following exclusions.

| Cap and budget | Planes projecting onto the first two axes | Ordered lists | Planes projecting to a line | Ordered lists |
|---|---:|---:|---:|---:|
| 5, 35 | 37 | 252,144 | 8 | 14,550 |
| 15, 26 | 54 | 322,776 | 14 | 385,182 |

All fail. As in LXIII the lists are counted after pruning, up to reversal. The [producer](sixtyfive/norms.py) applies the old elimination to the two small coordinates when possible. For the vertical planes it promotes every pivot, difference and determinant to GMP integers, since the z-coordinate was scaled by $B^{\mathrm{cap}-3}$. Thus no generic panel wins. The finitely many roots of the nonzero test polynomials are the only possible exceptions. In particular any algebraic attenuation of degree greater than 24 passes the same exclusion.

For $b=2,3,4$ expand every test polynomial at $1/b$ and multiply by $b^{24}$. The resulting integer polynomial in $r-1/b$ has coefficient norm at most $B(2b)^{24}$. The same first-term estimate therefore gives the generic answer for
\[
           0<|r-1/b|<1/(B(2b)^{24}).
\]
At the centers themselves use the previous three checks. These are conservative radii. They need no continuity assumption on a singular decision problem. A much stronger remaining test is to price every exceptional root, including those where a nuisance direction disappears.
