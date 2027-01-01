# Campaign LXIV · Which arithmetic markings are recoverable?

[Plan](campaign64_plan.md) · [Prediction](campaign64_strata_forecast.md) · [Earlier distinctions](campaign63_strata.md) · [Ledger](../artifacts/campaign64/strata.json) · [Independent arithmetic tests](../test_composition64_strata.py)

Keep three separate geometric subjects. On the fixed Kummer surface the input is the original marked degree-one higher Chow class, with functions and exceptional correction. On the degree-seven graph the input is a rational cycle or a pair of unit symbols on two projected Chow axes. On the even powers it is a specified integral signed Betti product. The common experiment is to suppress a marking, allow an extra observation on the same geometry, and ask whether a **single** legal construction works once the information is restored.

## Findings

* At $a=-(32-i)/(32+i)$ the projected boundary of $Z_a$ modulo generic divisors vanishes at **every** place of good reduction, even after finite extension. Every exceptional place has a pole of $j$, including two. Changing to the [integral holomorphic period test](campaign64_strata_kummer.md) gives an exact criterion $mq\in2\mathbf Z$ and a rigorous exclusion through **70,529,943,721,177,560,691,867,514**. This criterion does not prove irrationality of $q$. The earlier real mixed measurement already proves nontorsion in another quotient.
* For the [degree-seven graph](campaign64_strata_graph.md), restriction of the descended two-symbol class to the coefficient completion has rank two over the coefficient field at every nonsplit prime of $\mathbf Q(\sqrt7)$ and at three and five. At every other split prime there is one direction per completion and two with the pair marked. The finite controls at thirteen and 709 detect this difference on the first unit digits. A single rational contraction and its graph continuation recover both symbols. A split eigenprojection of the coefficient realization fails under every such continuation.
* At 709 the signed Kummer difference and signed graph digit are each determined by their own quadratic place. Forgetting the composite place yields **four** possibilities, and either root label still leaves two. The sign of their product alone needs only the root label for $\sqrt{-7}$. In the reverse experiment, keeping a second labelled place on the **same** axes can calibrate the missing answer at the first one.
* Over $\mathbf Q(\sqrt{-2})$ and $\mathbf Q(\sqrt{-7})$ the [two moving sixfolds](campaign64_strata_powers.md) at a square parameter admit one signed copy without $i$. The four-square intermediate space splits only in the first of these fields. At a nonsquare parameter the obstruction for pair-of-quadric operations is exact. Even so, at $t=-\lambda^4$ the [extra cone operation](campaign64_strata_powers.md#a-nonsquare-parameter-where-the-actual-price-drops) gives one over either field and even over $\mathbf Q$. Thus $t=+1$ and $t=-1$ have opposite one-copy answers over the rationals. On the common base a single integral congruence further excludes odd multiples from the **sum** of full traces, geometric conjugation traces, the stated invariant quadric pullbacks and the specified real or orbit sums of monomial graphs. On the intermediate K3 pair this includes all the earlier coordinate graphs over either field. The unrestricted whole-base price over those two fields remains one or two.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

The [quartic gluing test](campaign64_quartic_glue.md) kept the response on every local vertex and asked which sign changes become invisible after taking one common quotient. The moving powers have a related question with clocks. A full trace forgets each of the two origins, yet the diagonal difference of the two times is still observable. Its first weighted sum kills every full trace. In reverse it was necessary to check whether the other available operations could supply that missing moment. Geometric conjugation sends the two simplex charges to their negatives shifted by the **same** two steps. The new moment therefore also kills the sum with the conjugate, and the self-conjugate graph cases reduce to parity of a middle intersection form. The oriented eight-graph control reaches precisely the missing value. The comparison separates geometric monodromy invariance from realization by any additive combination of the stated operations.

The second sign comparison uses the [two distinct graph calculations](campaign64_strata_graph.md). Projecting the Kummer boundary by a special graph difference gives the two signed scalar cuts. The projected degree-seven graph instead squares to seven times the identity on the retained coefficient. Treating the first graph as a template for an extra scalar measurement on the second suggests using the same contraction after one graph. The resulting determinant $7(1-7\lambda^2)$ predicts a loss at the two split slopes modulo 709. Testing the readings in reverse shows that a common prime is insufficient to transfer the orientation. One must attach the correct quadratic field to that place. This distinction survives unchanged when the two logarithm readings can be distinguished numerically.

Finally, the real slice of the Kummer period group can be isolated by capping quotients of actual real tori on the resolution. Returning the lattice description to the old analytic integral strengthens an integer obstruction to an **even** integer test. Instead of assuming an apparent high-precision mismatch, the [integer certificate](sixtyfour/strata.py) bounds every inverse-root polynomial by its residual and checks consecutive rational bounding fractions. The [independent tests](../test_composition64_strata.py) check sample polynomial values, the rational enclosure and margin, both logarithm projections with a common exponent, the isotropic frames, the local obstruction at two and the clock identities.

## Research omissions and constraints

### Policy restrictions

None for these studies.

### Interrupted investigations

A preliminary uncompressed elimination on products of K3 lines and coordinate graphs was stopped because it used repeated dense passes. A smaller computation was completed after correcting its pivot shift. The direct simplex proof supersedes both and handles arbitrary full traces. No exclusion depends on the exploratory eliminations.

### Mathematical obstacles

Good-place vanishing of the first Kummer cut leaves its global projected étale class and its coefficient-prime and bad-reduction tests unresolved. Irrationality of the holomorphic ratio at this fixed algebraic point remains open. The graph comparison concerns the projected degree-seven graph and the specified unit-symbol classes. It leaves least closed carriers of constant specializations and extensions to other degrees open. The even-power argument does not classify arbitrary relative algebraic cycles over totally imaginary fields. The next test is whether a single integral relative correspondence outside the displayed sum can attain the nonzero weighted moment over $\mathbf Q(\sqrt{-2})$, with the square-parameter and conjugation-trace cases retained.

### Technical limitations

The rational numerical interval bounds finitely many multipliers. The initial fifty-digit display alone was insufficient for the independent margin test, so the final ledger also retains sixty digits of the rational approximation. Only the proved error bound is used for the true period ratio. The split local eigenprojections are operations over the coefficient field and cannot be substituted for rational Chow cycles.

### Scope deviations

The two-sided real obstruction was tested by explicit totally imaginary field changes and by a common additive obstruction over the moving base. The extra negative control over $\mathbf Q(\sqrt{-7})$ separates intermediate incidence from the actual eight-variable construction. Neither field provides a general nonsquare-base exclusion. Coefficient support, cycle terms, composition and embedding costs in the graph study are stated separately. No price for the degree-33 fourfold or for the 78-node pencil is inferred here.
