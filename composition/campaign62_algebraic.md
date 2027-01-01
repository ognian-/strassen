# Can the detector be simpler than the object carrying the class?

[Accepted extension](campaign62_plan.md#accepted-extension--construct-the-reading-first) · [Steering note](lxii_hodge/steering.md) · [Preliminary arguments and reproductions](lxii_hodge/README.md) · [Geometric studies](campaign62_index.md) · [Earlier distinctions](campaign61_algebraic.md)

**Yes, even with the variety and the section ring fixed.** The most useful distinctions in this campaign are between seeing one direction after it is named, retaining enough observations to see every possible direction, and constructing an actual representative with its field and motion.

For an ample section $D$ write $S_D$ for the image of cohomology with supports in the middle cohomology of the ambient variety. A marked rational class $\alpha$ can be carried there only if $\alpha\in S_D$. Detection asks instead for a nonzero pairing with that image, equivalently a nonzero restriction to the section. In the polarized rational Hodge setting of the [reduction](lxii_hodge/README.md#how-detection-enters-the-conjecture) a rational Hodge witness may have additional components. Quietly requiring a pure witness would turn a lower bound into one for a different problem. Class support is itself distinct from constructing a cycle on a prescribed field and base.

At fixed degree the universal section stratification on a fixed ambient variety gives only finitely many distinct rational support spaces. See the [argument including specialization](lxii_hodge/README.md). Thus, on a fixed rational target subspace, a finite union argument upgrades support of every vector by separately chosen sections to support of the whole space by one section. For detection, separately chosen sections need only have images spanning the relevant dual. The quantifiers separate exactly on the example below.

## A transition one can observe

On the [fixed Fermat quartic sixfold](campaign62_quartic.md) these prices concern primitive rational Hodge vectors.

| Decision | Price | What the receiver keeps |
|---|---:|---|
| Detect a prescribed nonzero direction | 1 | One hyperplane after disclosure |
| Carry a generic marking | 5–12 | One equation, charged by degree |
| Detect every direction with one equation bought first | 5–12 | Whole restriction |
| Buy an arbitrary list of hyperplanes first | 10–12 | Whole restriction per hyperplane |
| Choose only among the through-zero pair tests | 15 | Same restriction, smaller alphabet |

The last two count sections. The price for named scalar rows alone is 1,107. The lower bound of ten and the upper bound of twelve replace the earlier interval 9–13. The [classification](campaign62_quartic_linear.md) runs from pole conditions to invariants, then back to actual affine coordinates trivializing precisely the indicated residues.

The [seven-jet counterexample](campaign62_quartic.md#reverse-test-from-only-marked-first-jets) preserves seven independent node positions and smooths the others. Those seven surviving spheres alone do not certify detection. Conversely an [inverse signed problem](campaign62_quartic_rows.md) prescribes a rational row on 51 marks by varying the actual section. Two demands kept separate can require six directions when the client is hidden, one after disclosure. Even the order of the motions has a test. In the [three-meridian calculation](campaign62_quartic_loops.md) one legal continuation separates the two old orders by 20 versus 4, while a central motion retains an extra vector lost in the quotient.

## The exceptional fourfold

Here the most restrictive new tests came from **making proposed explanations agree across measurements**. On the degree-33 example there are three separate problems.

* [Mixed detection](campaign62_product.md). Ten is still the first possible degree. The six conjugate equations give fifteen simultaneous products. Only 21 characters survive on each product, the quadratic weights. Twenty of the 70 remaining affine hyperplanes for a degree-ten equation are impossible. Full-dimensional support survives this obstruction. Equation fields through degree seventeen satisfy the [degree divisibility test](lxii_hodge/README.md#how-much-symmetry-must-be-lost-at-degree-ten). For rational equations at eighteen the candidate is a sextic in the cubed variables, necessarily meeting the exponent constraints on all six coordinates and all fifteen coordinate lines. No mixed witness has been produced at either endpoint.
* [Pure support](campaign62_scroll.md). After the pencil at 33, the normal tube supplies conditions at **every degree from 34 through 50**. At 34 the common tests on the full summand allow just $\sum_i x_i^{33}L_i$ plus $x_i^{32}x_{i-1}^2$ terms indexed by an independent set on the first five axes in cyclic order. The mixed fifth-order condition forces adjacency exclusion. This classifies passing equations, leaving actual support open. For a single weighted vector even the necessary classification can be wider. [Binomial unions are excluded at every degree](campaign62_scroll_binomial.md) even for a nonzero exceptional projection. A separate [polar and tangent equivalence](campaign62_scroll_linear.md#a-converse-between-two-actual-supports) on a smooth cubic fourfold explains why changing the representative upstream need not lower the cleared degree. Retain the degree-51 transpose pair as positive controls.

* [Literal representatives and integral stocks](campaign62_scroll_paired.md). One degree-359 section continues to suffice for a basis of the integral lattice after complex base change. The unordered list descends together with a section to a **real** field of degree sixty. At 358 the condition deficit falls from 32 to 23 in that method. This gives no lower bound for arbitrary representatives. In the [orbit omission experiment](campaign62_scroll_omission.md) all 528 pairs of frequencies can pass while a third costs at least 154 dimensions. The number of omissions needed to reach degree 395 is between one and nine.

## Detecting a residual direction on another variety

On the square of a K3 surface, remove the span of divisor products and the standard scalar correspondence before selecting a trace-zero multiplication. The [pencil test](campaign62_pencils.md) reads a projected surface correspondence through the generic curves. For totally real multiplication of odd prime degree $d$ the smaller pencil genus must reach $d$ under the hypotheses there. Even for a sufficiently large genus, spanning simple turns matched with simple turns or trivial motion force a scalar answer. In reverse the marked fibre types and widths predict the map $49/t$ and the square class of seven on a known elliptic example. The [actual degree-seven map of van Geemen and Schütt, §7](https://www.cambridge.org/core/journals/forum-of-mathematics-sigma/article/on-families-of-k3-surfaces-with-real-multiplication/26D90B781A518CB95969B4473C8852C8) then realizes the predicted reading. It is an external positive control.

For Picard rank one and polarization square two, the [first-degree incidence test](campaign62_incidence.md) leaves only rank-three equations. The sum of the local $A_j$ lengths would have to reach **41** in real degree three and **45** in degree seven. The marked witness constrains the allowable motion of the *whole* incidence germ. An actual detector or a proof that this much contact is impossible is still missing. These deductions are proposals for review. The K3 example does not produce an algebraic representative of an unsolved Hodge class.

## A representative that moves on the original base

[Eight signed monomial graphs](campaign62_strata_graphs.md) on an intermediate K3 pair give **one copy** of the previously missing integral relative sixfold product for even $m,n$ on the original common punctured parameter line. Writing $X,Y,Z$ for the three commuting quarter rotations, use
\[
           (1+Z^2)(1-XZ-YZ+X^{-1}Y^{-1}Z).
\]
Its action is $-4$ at label $2222$, zero at every other primitive label, with zero ambient contribution. The lower bound acts in the reverse direction. Six phase measurements impose a signed Gram condition that forces total variation at least eight, even allowing ambient corrections for free. Individual terms are over $\mathbf Q(i)$. If one requires a conjugation-stable formal list of the same graphs, multiplier **two** is necessary and sufficient. This does not exclude other rational constructions.

The [other signed experiments](campaign62_strata.md) distinguish this phenomenon from three related ones. At the order-four octic boundary the exceptional components receive half the square in the indicated test. At the Kummer reduction the hidden Frobenius block and an index-four gluing survive where the original origins lose rank. The nonpaired CM supports at 11, 13 and 17 cost 8, 10 and 14 in the stated omission game. Keep the actual fields, harmonic marks and allowed products in these comparisons. Agreement of ranks alone already fails to determine the Kummer Gram determinant.
