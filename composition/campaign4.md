# Gadget composition IV · proposed scope

**Status** — Planned. [Campaign III](campaign3.md#8-next-questions) supplied the arithmetic and compiler questions. The [global comparison](../poly_complex_atg_global.md#8-implications-for-the-rest-of-the-program) adds jets and marked transformations. The [Pascal investigation](pascal.md) supplies the initial examples, proofs and calibration data. The campaign searches below have not started.

**Objective.** Determine when inexpensive observations certify an ordered tensor transformation, and when they leave enough ambiguity to change a lift or the cost of a shared computation. Keep a general operation with three named legs as the input. Matrix multiplication supplies checked examples.

## 1. Jets and marked transformations

Start here before increasing the search space. For each comparison, specify input and output labels, permitted changes of basis, the coefficient ring, the reduction maps and any common frame, pairing, inclusion, projection or adjoint that has to travel with the tensor. Distinguish relabelling a whole comparison from allowing a fresh relabelling at every point or precision.

* **Polynomial families.** Compare values at scalar points, then coefficients modulo $(t-a)^2$ and higher powers where needed. Record the change-of-basis maps over the same quotient as the entries. Use [the four extension classes](../poly_complex_atg_global.md#5-a-first-jet-separates-two-extensions) and their pullback tower as a positive control. A test that claims to recover a marked extension must verify the maps on both ends. Ordinary Smith equality does not do that.
* **Ordered inputs.** On compatible alphabets, compare the square observation, one or more transverse coefficients $T(x,z)$ from $T(x,x+\epsilon z)$, and complete ordered replay. Include $z=\mathbf1$ and the spanning-forest reconstruction of [Section 4](pascal.md#4-an-integral-inverse-for-bilinear-gadgets). If the alphabets differ, retain their separate colours unless an explicit identification is supplied. For operations without a common diagonal, use jets along specified parameter families of the factors.
* **Minimal data.** For a fixed support, compute the kernel of the observation on independent entries, its intersection with the image of the allowed first variations, and which errors actually arise from exact normalized signings. For a replacement, take the union of possible and target cells before forming the kernel. A proof for an unrestricted linear space gives a sufficient test on a restricted family. A counterexample on that space must still be realized within the family.
* **Topology and measures.** Retain cycle generators and their maps under each permitted edit. On the higher-arity join test the map on top cycles as well as equality of their ranks. Record ordinary norm, minimum-lift norm, lattice index and valuation profiles separately. Check the dependence on input identification. The triangle, alternating cubic and [loop permutation](../poly_complex_atg_global.md#3-categorical-kähler-geometry) should defeat overbroad recovery claims.

The first deliverable is a proof or a counterexample for replacing full sign verification by smaller tests on a declared class of supports. Reproduce the 584 integer false positives for squaring alone and the 16 remaining modulo four after one direction. Start with the two cyclic recipes responsible for the latter. Seek an explanation for the absence of the corresponding integer errors, then test on additional presentations. Until a sufficient condition is proved, replay the full tensor for every accepted result.

**Preliminary result.** The [Work2 comparison](pascal_routes.md#4-a-work2-transformation-on-the-actual-loops)
proves that the square and the directions $(1,1,1,1)$ and $(1,1,0,0)$
suffice on all 36 fixed supports over any commutative ring. Use this as a
positive control. Why one direction alone sufficed for the normalized
integer signings, and whether the test is cheaper than replay, remain open.

## 2. Arithmetic lifts

Retain the [two distinct second-order questions](campaign3.md#the-fixed-family-stops-at-four). A coefficient correction can be available for arbitrary odd entries and unavailable when the factors must be signs. Neither is the transverse input derivative from Section 1.

1. Extend the targeted search to a fifth output or a four-by-four input grid. Prioritize binary minima with a successful first unrestricted correction and nonzero cokernel. Record how each instance was selected and whether the set is exhaustive.
2. Normalize scaling freedoms, compute the full projected quadratic over *all* first corrections, and check its evaluations by direct substitution modulo eight. Keep the unprojected sign test and the fixed-support test separate.
3. For any rootless unrestricted case, give an independently checkable exclusion for the specified binary presentation. To exclude a target at that budget, cover every allowed minimum. For successful examples track compatible higher digits and verify any proposed localized reconstruction exactly over $\mathbb Z[1/3]$.

Report the first precision at which the permitted families differ, with the witness or obstruction. A failed reconstruction attempt remains unresolved.

## 3. Compiler with shared linear forms

Begin with a finite model so an optimum has a precise meaning. Use separate input stages and an output stage over the product symbols. Count binary additions and subtractions, permit free sign changes and fan-out, and restrict intermediates initially to signed subforms of requested forms built by disjoint-support sums. State this restriction with every cost claim.

* Start with the [Campaign III windows](campaign3.md#5-compiler-line--minimum-cost-signed-repairs), including the repeated Courtois–Bard–Hulme saving. Price the whole host before and after each replacement, including reuse by unchanged slots. Keep independent evaluation as the baseline.
* Compare exact search on small cases with exhaustive directed acyclic graphs in the declared model. Establish an admissible lower bound for shared evaluation before pruning. Record a constructive upper bound and an unresolved interval when optimality is unknown.
* Preserve output wiring, support ownership and protected inputs. Check the installed graph, the maps on retained forms and every ordered coefficient. Report whether the preferred edit changes after charging for sharing and marks.

## 4. Decision at the end of the campaign

The three results should be readable independently. Publish the exact scope of any recovery theorem, the first arithmetic separation or bounded negative census, and the shared-cost comparison with executable witnesses. Measure any proposed shortcut against the cost of direct replay, including construction of its marks. A fast failure detector may remain useful even when it cannot certify success.
