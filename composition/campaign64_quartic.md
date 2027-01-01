# Campaign LXIV · When a common list of quartic sections fails

[Plan](campaign64_plan.md) · [Prediction before choosing the stocks](campaign64_quartic_forecast.md) · [Earlier eleven](campaign63_quartic.md) · [Independent checks](../test_composition64_quartic.py) · [Even powers](campaign64_strata_powers.md)

Keep the smooth Fermat quartic sixfold $X:\sum_{j=0}^7x_j^4=0$. The receiver asks for all nonzero primitive rational Hodge markings to be detected. By [the fixed-part theorem](campaign61_invariant.md#support-is-the-fixed-part) and [the quartic calculation](campaign62_quartic.md), a list of proper sections succeeds precisely when their primitive supported spaces span the whole 1107-dimensional space. This uses all allowed restrictions on each section. One may instead use the dual class to generate a support direction. Rational detection, the index of the actual integral supports, the choice of constants for the equations and the price of damaged installations are separate questions.

## Results

| Intervention | Answer | Evidence |
|---|---|---|
| Keep the old 11 hyperplanes unrotated and add one irreducible equation | $x_0x_2-x_3x_6$ supplies all 13 missing directions. The same kind of equation on $01,23$ supplies 9. | [Product differences](campaign64_quartic_quadric.md) |
| Fix the first ten cones, vary the last phase, then erase any one purchase | With $14$ at phase 1 or 2, two extra cones work but each phase has a different unique pair. At phase 3 three are essential. One triple works at every working phase. | [Exact exclusions](campaign64_quartic_loss.md) |
| Choose all cones freely with one loss | **13** is the exact minimum. Without damage the minimum is 11. | [Why twelve fail](campaign64_quartic_loss.md#why-twelve-fail) |
| Retain integral plane charges and the ambient correction | Actual indices on the three working phases are **2, 8, 2**, each repaired by multiplier two. Both quarter turns together still have index two. | [Betti comparison](campaign64_quartic_stock.md#integral-supports-of-the-eleven) |
| Buy the whole span attainable by equations over one field | Exact minimum list lengths **28, 56, 11** for the three field conditions. Ranks **910, 1036, 1107**. | [Finite stocks](campaign64_quartic_stock.md) |
| Allow arbitrary diagonal coefficients, including zeros | A complex equality and noncrossing matchings give the exact rank and basis. The irreducible maximum is **183**. The least universal list in this family costs **8–12** quadrics. | [Formula and proof](campaign64_quartic_diagonal.md) |
| Allow arbitrary complex quadratic forms | At most **534** directions per equation. Several families of products of degree at most ten are excluded. The universal equation bound remains **5–11**. | [Bounds](campaign64_quartic_quadric.md#what-applies-to-every-quadratic-form) |
| Glue three or four nearby vertices integrally | One diagonal rank-183 relation, primitive joint lattice of rank **2004 or 2733**, one common missing half for the indicated three-vector blocks. | [Actual smoothings](campaign64_quartic_glue.md) |
| Choose between two actual meridian paths at each vertex | Full marked return of the common input needs **7 or 15** messages, rising to **8 or 16** before the input is fixed. | [Continuation experiment](campaign64_quartic_glue.md#the-false-price-prediction-and-two-actual-paths) |
| Replace the real constant field by an imaginary quadratic field without $i$ | One copy at square parameters over two fields. At $t=-1$ even over $\mathbf Q$ one copy suffices outside the two-quadric operations which still need two. | [Moving powers](campaign64_strata_powers.md) |

Here $ab_k$ is the cone $x_a=\zeta_8 i^k x_b$, with $\zeta_8^2=i$. An erasure can remove any occurrence, including an extra. In the fixed-list experiment the phase and the name of the lost reading are available when decoding. The adviser may have to choose the extra equations earlier. In the integral experiment the charges are evaluated on actual Pham cycles. In the moving experiment the relevant observation is the joint homology class, with the local radical first suppressed. These are different receivers even on the same polynomial.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

**Catalan relations impose an arithmetic consistency test on a binary design.** The node relation problem gave independent matching spaces on groups of equal oriented weights. Transporting this description to arbitrary complex diagonal sections required an antichain argument and a virtual empty active set. In reverse, demand that seven such sections fill the 560 words with precisely six nonzero letters. This forces an eight-site Hadamard design. Returning from the design to the actual section coefficients imposes signs on the cells of every pair of rows, because a common matching would lose a needed dimension. On three independent rows the forced functions have quadratic terms whose sum cannot vanish. Thus even a perfect allocation of the pair counts is incompatible with its own geometric coefficients. The obstruction uses the four-letter words as well. A [three-row control](../test_composition64_quartic.py) checks all affine corrections.

**A successful detector and its resilience have different symmetries.** The field spans suggested trying just enough triple rows to recover the first nonzero sector. The actual constructed lists span all later sectors as well. In reverse the one-pair sector forces every shortest stock at those two restricted fields to consist entirely of single triples. For the working eleven, equality of both integral and formal indices at phases 1 and 3 predicted a possible exchange of repairs. The erasure witnesses rule it out under fixed site names and fixed first ten. Between phases 1 and 2 even a common two-purchase solution fails. One bit must arrive before choosing the extras on that promise. This distinction can be tested using the [integer-pair witness cover](sixtyfour/quartic_loss.py) with no assumptions about a threshold on singular values.

**The price of the hidden sign depends on the later query.** In the local problem the new handles could have introduced new relations at the primes dividing the number of vertices. The cohomology calculation shows why the old diagonal, by itself, persists even there. Sending a choice of two path signs through this gluing identifies just the two constant patterns for the common input. In reverse, ask for a different input on one vertex. It separates those patterns and increases the advice alphabet by one. The [place-orientation experiment](campaign64_strata_graph.md) likewise distinguishes a common signed axis from a forgotten place, but the quadratic fields there can vary independently and the four sign patterns all survive. There is no single sign price determined by the number of measurements.

## Evidence and scope

The [finite stock and charge producer](sixtyfour/quartic.py), [loss certificate](sixtyfour/quartic_loss.py) and [quadratic checks](sixtyfour/quartic_quadric.py) give the [field ledger](../artifacts/campaign64/quartic.json), [loss ledger](../artifacts/campaign64/quartic_loss.json) and [quadratic ledger](../artifacts/campaign64/quartic_quadric.json). Positive modular ranks are used as characteristic-zero lower bounds only. Upper bounds use exact equations, combinatorial exclusions or geometric proofs as stated. The first loss reduction uses the [prior exhaustive candidate list](../artifacts/campaign63/quartic.json) before phase selection. No loss claim for a larger class of purchases is inferred from this cone-only reduction.

## Research omissions and constraints

### Policy restrictions

None for these studies.

### Interrupted investigations

The first, slower finite-stock exploration over the field of seventeen elements was stopped and superseded by the completed five-element certificates. No finite-stock conclusion rests on a search stopped early.

### Mathematical obstacles

The unrestricted single-equation price is still 5–11. The arbitrary quadratic argument gives a universal upper rank and exact answers on the diagonal and product-difference families. Classifying all mixed forms or exclusions for every product of degrees five through ten would require further conditions. Seven diagonal purchases fail, but the eight through eleven cases remain open. The erasure theorem allows arbitrary cones and leaves the price for general hyperplane mixtures open. The integral calculation gives the actual index on the stated eleven and combined final phases. It does not classify the Betti index for every possible eleven or every repaired list. Three- and four-vertex gluing uses the specified transverse sections and paths. Other singular intersections and torsion questions for other families remain open. For the separate moving-power multiplier on the whole unsplit base see the [arithmetic disclosure](campaign64_strata.md#research-omissions-and-constraints).

### Technical limitations

Exploratory substitutions of quadratic sections in the old lists used modular screening. Deficient modular ranks without characteristic-zero witnesses were discarded as inconclusive. The [positive and negative controls](campaign64_quartic_quadric.md#tests-of-degree-reduction) give the limits of this test. The proofs of geometric realization and integral gluing are mathematical arguments, with finite data checks for the stated panels and loops.

### Scope deviations

The anticipated repetition of the two-ended parity defect fails. The joint calculation instead gives the exact common half and tests a fourth vertex as a second ramified case. The finite-field question is answered for a finite stock realizing the **whole** attainable span in each constant field, with extra larger-field purchases priced separately. These comparisons do not optimize simultaneous trade-offs between restricted and unrestricted purchases. The nonlinear repair retains the given eleven and costs thirteen in total degree. It makes no improvement to the best degree eleven.
