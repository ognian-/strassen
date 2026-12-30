# Which proofs actually use the same mathematics?

[Review](../../campaign57_gln.md) · [The 29 results](coverage.md) · [Langlands](langlands.md) · [Kernel checks](verification.md) · [Reproduction](reproduce.md) · [Explore paths](paths.html)

## A split visible in the proof terms

There is a substantial common construction in the solution. Of the 24 primary declarations, **21** have a path to the specific planar crossing theorem `GaussianFoundations.Seed.claim`, **20** to the ordinary zeta theorem and **18** to a finite-cover entropy inequality. A related translated observation theorem is used by 21. For interpreting our old work the qualification matters. We had examples of crossings, information budgets, translated observations and Pascal carries. We did not have these proofs or their assembly into global bounds.

The counts use only arrows going out of *values*, with the [public numbering](coverage.md). In a theorem the value is its proof. A value may contain types, proofs of side conditions, instances, simplifications and bundled facts. One occurrence suffices. Counts measure a route through **these particular terms**. They do not measure intellectual dependence, the number of hard steps, the percentage we had proved, or whether someone could write a shorter proof omitting that route.

| Which test | Primary rows with a route | Count | Minimum declarations separating these routes | What can be transferred here |
|---|---|---:|---:|---|
| `Seed.claim` | 1–19, 25, 26 | 21 | 2 | [Crossing](crossings.md) and [priced complexity](CrossingCost.lean) |
| `Cost.nonempty_complexityMeasureFamily` | 1–19, 25, 26 | 21 | 1 | Why a bound needs a choice of measure as well as a geometry |
| `Code.Faithful.injective` | 1–19, 25, 26 | 21 | 8 | [Finite translation measurements without commutativity](translation.md) |
| `Main.riemann` for ordinary zeta | 1–19, 26 | 20 | 15 | [Exact finite positivity](wave.md), [asymptotic tests](gain.md) |
| `Pascal.check_lucas` | 1–19, 26 | 20 | 1 | [Nested witnesses for local minors](pascal.md) |
| `Entropy.Model.info_le_pair_flag` | 1–18 | 18 | 1 | [Joint flags and the price of feedback](flags.md) |
| `Cost.legsAreBounded_of_hasRate` | 1–18 | 18 | 1 | Distinguish the rate hypothesis from the entropy step |
| `IsobaricReciprocityDirectSums.glue` | 1–18 | 18 | 1 | Keep each summand and its multiplicity |
| `WeilDeligneTheory.P.par_ext` | 1–18 | 18 | 6 | [Which local tests suffice](monodromy.md) |
| `WeilDeligneLFactorInv`, a definition | 1–18 | 18 | 9 | [Use the kernel of monodromy](normalization.md) |
| `HasSatakeParameters`, a definition | 1–18 | 18 | 16 | [What an unramified observer loses](fibres.md) |
| `SolubleTowers.algebraicTwistSeparation_holds` | 1–18 | 18 | 4 | [A checked replacement](separation.md) and [fixed twists](global_twists.md) |
| `SolubleTowers.S1.exists_heckePair_ratio_orderOf_gt` | 1–18 | 18 | 2 | [One diagonal target](diagonal.md), [order against rank](thin.md) and [continuous shifts](shift_grid.md) |
| `Ring.periodRingsComparison_holds` | 1, 3–5, 7, 9, 10, 12–15, 18 | 12 | 5 | Separate this comparison from row 27 |
| `PCurvatureTheory.Zero.estimate` | 19 | 1 | 1 | [What can be read from jets](jets.md) |

Here the cut permits removing source declarations and forbids removing the test. Its interpretation and both bounds are below. Full names and clients are in [the term inventory](../../../artifacts/campaign57_pilot/gln_terms.json). Each refolded statement in rows 20–24 also reaches each of the top thirteen tests. It would inflate the totals to include them again.

### Why these counts are different

1. **Ordinary zeta.** Start at [`Main.riemann`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/RiemannHypothesisAndCodes.lean#L9). The shortest path to the [crossing proof](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/PlanarCrossing/Main.lean#L17-L20) is three value references. Follow `Join.weilBound` to the [instance of `FirstChargedBitModelsExist`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Assembly/RiemannHypothesis.lean#L14-L18) to `Seed.claim`. The four-step path to the [measure existence theorem](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/CostComplexityMeasures/Main.lean#L26) goes through that instance and [`Cube.initialChargedBitModelsExist_of_seedClaim`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Cube/Main.lean#L8-L12). The latter takes a proof of `Seed.Claim` as an input. An assumption of this type and a reference to its inhabitant `Seed.claim` are different. The measure theorem does not itself reach the crossing proof. The instance supplies the missing input.
2. **Points and zeros.** Row 25 goes through `GaussianFoundations.Points.main`, `hardExampleExists`, `exists_hard` and `Maass.HardSubspace₂.MatrixWeightRulesCost.instHasCostBitMergeColengthBound` to `Seed.claim`. This path has length five. There is no path from 25 to `Main.riemann` even allowing type arrows. [The joint cup](cup.md) is a particularly useful source of observations for us. Its relation to a multiplicity requires a common model for both sides.
3. **Curvature.** Row 19 has a six-step route to the zero estimate through `Monodromy.algebraic_map`. It also has two 13-step routes, one to Lucas through `wordsThree`, thicker translates, moving a line, `exists_moduli` and `congruent_packing`, the other to ordinary RH through `wordsOne`, arithmetic periods and `exists_spot`. On deleting any one of these three tests, the other two remain reachable from row 19. The common population for Lucas and ordinary RH is particularly misleading. Neither of the two test proofs reaches the other, even allowing type arrows.
4. **Langlands.** For row 9, the two twist tests lie eight and nine arrows away. Both occur across 18 primary rows. This corrects an initial source-only attribution to a named assembly step. The four-step route from 9 to the local factor *definition* cannot certify the arithmetic meaning of its normalization. Use [the sign and orientation checks](normalization.md). Rows 28 and 29 have their own Arthur and Iwahori endpoints and do not reach the core crossing, Lucas, or finite-cover tests. Neither endpoint reaches the other. The comparison supplies no joint classification theorem.
5. **How large is a single theorem?** There are 111,692 named constants reachable from ordinary RH by type or value references, including the theorem itself, against 1,792,136 for row 4, whose last conjunct it supplies. Row 18 reaches 2,244,514. The separate row 27 reaches 68,723. The numbers include library support. Even two theorems with identical reference counts can have different meaning.

## Three checks against the initial expectations

The [design](design.md) recorded specific questions before measuring the paths. The instance supplying a crossing proof is present, and cost, entropy and the jet estimate have three different client sets. Three other comparisons guard against inferring a match from similar names.

| Comparison | What the terms say |
|---|---|
| A common period-ring comparison and the independent period-ring assertion | The proof `Ring.periodRingsComparison_holds` has the 12 primary clients listed above. `Results.periodRings` has no other public client and does not reach that proof. Row 17 does not reach it either. The bundle in 21 does. A bundle can make a dependency look common to unrelated conjuncts. |
| Two meanings of cover | `FormsAsCovers.Statement.IsCover` occurs on a value route from each of 1–18. Only row 2 reaches it by starting through the statement. Only row 18 reaches `SectionsAndComplements.sectionConjecture` or the tested Ihara surjectivity theorem. The section proof reaches the representation definition. The reverse implication cannot be inferred. Its profinite markings still have to be supplied. |
| Motivic, geometric and ordinary zeta | Row 6 reaches ordinary RH in eight references through `adicFamilyCompletion_holds` and `instRiemann_gaussianModel`. Row 17 takes nine via `completedLFunctionComparison_of_transfers` and `exists_spectrum`. Their shortest routes to `Seed.claim` have lengths seven and eight. The bundled row 21 can get to ordinary RH via row 6 in nine. Row 23 does it in two via row 4. |

## Can one declaration account for the overlap?

The question was inspired by the search and inclusion–exclusion lines. Given a set of entry points and one test, how many names must be removed to erase all paths? The same test can be reached from 18 results through a single declaration, or through many disjoint routes. We can distinguish these cases exactly.

For each of 19 tests, take the subgraph of **all** relevant value paths. Split every vertex other than the test into an entrance and an exit connected by a capacity-one edge. Permit starting at any primary result, with the same capacity bound on the start. Give ordinary references and arcs from the new source sufficient capacity. Augment along residual paths. A family of $k$ disjoint paths except for the common test forces any separating set to contain at least $k$ names. Independently delete a proposed cut of that size and check nonreachability by traversing the original graph. The [certificates](../../../artifacts/campaign57_pilot/gln_routes.json) give the paths and two extremal choices of minimum cut, which can coincide. A path may be long even if the cut has size one.

* For Lucas all 20 clients pass through `GaussianVarieties.Pascal.exists_moduli` and through `congruent_packing`. Either name suffices. For entropy the early cut is `FiniteCoverTheory.instConverseOfFiniteCovers` and the late cut is `Model.pair_flag_nonneg`.
* For the crossing proof, two paths with disjoint interiors are necessary and sufficient. The two instances in examples 1 and 2 above form the cut. For the cost theorem alone the first instance suffices. For ordinary RH the minimum jumps to 15. Equal client counts for Lucas and RH thus conceal a 15-to-1 difference in this test of route diversity.
* Suppressing ordinary RH leaves the same 21 clients for the crossing proof, and suppressing the crossing theorem leaves the same 21 for the cost theorem. Suppressing `Cube.initialChargedBitModelsExist_of_seedClaim` removes all 21 clients for cost. Suppressing `Points.main` removes only row 25 from each of crossing and cost. This is path deletion. One cannot delete a referenced declaration from a Lean build and expect its dependents to keep typechecking.

## What is in the graph

The input was the full [solution export](https://math.mit.edu/~drew/gln/exports/Results-solution.ndjson.zst) identified in [verification](verification.md). The [reader](terms.cpp) collected **2,375,809** names and two kinds of arrow. There are **75,465,583** distinct source–destination pairs from type expressions and **172,525,084** from value expressions, counted separately. A type includes binder domains. Values include recursor right hand sides, types inside proof terms and the inductive named by a projection. Recurrences such as repeated occurrences of `Eq` count once per kind for each source. We do not add an artificial edge from an inductive type to every recursor in its package.

The [traversal](reach.cpp) propagates entry masks to a fixed point. There are 471 self references and three references to later names. For the 24 primary declarations, the union of value closures is 2,314,845. With both arrow kinds the union is 2,349,679 and the intersection 55,709. These numbers include the starting declarations. The large intersection is one reason to prefer the named tests to raw overlap.

One completeness control is especially useful here. Starting from the 3,858 requested names and 33 support names, the two expression edge types reach 2,349,687 constants. That initially leaves 26,122 unaccounted for. Rerunning the closure with the separate package operation in `reach --pick`, which retains all members of each reached inductive or quotient package, selects exactly **2,375,809 of 2,375,809** with the correct counts by declaration kind. We leave that packaging convention out of the proof paths.

The [path archive](../../../artifacts/campaign57_pilot/gln_paths.json) has 1,825 shortest value paths, 1,828 shortest paths starting on a value then allowing either kind and 120 shortest paths starting on a type then allowing either kind. Distances are numbers of references. For example, five primary rows reach the local Euler factor definition by starting on the statement (1, 4, 5, 9, 11). All 18 in the first block reach it starting on a value. None reach `Seed.claim` by starting on a type. We tested 29 public names and 26 present control entry points against 118 named destinations, including self tests. An omitted destination supplies no evidence.

Three source names we wanted to test did **not** occur as names in the exported solution. These were `FunctorialityAllFields.P.step`, `GaussianFoundations.Flow.Lie.exists_finset` and `GaussianFoundations.Main.chargedBitModelWithMatricesExists_holds`. One was also requested as a control entry point. We consequently checked the two individual twists lemmas above. Our [new translation proof](Translation.lean) uses `exists_finset` from the clone. That is a new application of a source lemma. It does not show the public proofs invoked the lemma by name.

Two controls check the measurement itself.

* An [independent reader](term_reference.py) and a separate search checked the [same edges and shortest paths](../../../artifacts/campaign57_pilot/gln_graph_controls.json) on an 11,413-name local export and a cyclic example requiring three passes.
* For 54 selected tests the [second search](routes.py) reduced the problem to 53,886 vertices and 377,931 references on relevant paths. Its backwards traversals reproduced all client sets and verified each step and distance of 1,093 nontrivial value paths. The [small-graph tests](../../../test_composition57_gln_routes.py) exhaust all 4,096 loop-free directed graphs on four labelled vertices against direct vertex deletion. These checks concern graph semantics. Kernel acceptance is a separate check.
