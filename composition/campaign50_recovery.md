# Research handoff after the interruption on 23 December 2026

**Archived recovery snapshot.** Campaign L has since been [completed](campaign50.md). Use the [LI proposal](campaign51_plan.md) for the next campaign. The counts and unfinished work below record the earlier state at the interruption.

At recovery the last completed campaign was [XLIX](campaign49.md), commit `2690268`. The active scope was [When does local optimality extend?](campaign50_plan.md). The earlier interruption at XXVIII was resolved in `13a1778`. The [frontier history](frontier.md) covers the intervening campaigns.

## What changed in Campaign R

The project adopted a discovery-driven strategy after XLVII. Ask which structures generate several independently discovered geometries and computations. Start with a mathematical law, derive a transfer, try to break it, and use the computational evidence to specify its domain. Preserve all 52 recurring lines. A line can supply a theorem, application, control or counterexample. Periodically return to the original ambition behind each name.

The planning balance is roughly **40% foundations and generalization, 25% cross-domain connections, 20% experiments and counterexamples, 15% directed applications and optimization**. These percentages guide attention. The [archaeology](campaignR_plan.md), [line histories](../artifacts/campaignR/history.json) and [retrospective](campaignR.md) explain the change.

* **Fox H, EML and geometry.** Look for a common analytic kernel, a common computational construction and a geometry of possible compositions and decompositions. Ask how associativity, commutativity, simplification and irreducibility arise. Keep the target, its presentations, the permitted rewrites and the joint witnesses distinct. Marked occurrences, circle motion, logarithmic differentiation and Gamma shifts already correspond on a [specified family](retrospective/representation.md). Universality remains open.
* **RDIC and dimension.** Return to real dimension, discrete and smooth models, and the relation between topology and metric geometry. Follow the [Walsh–Gamma construction](retrospective/dimension.md), Pascal conditioning, transported heat, [Work2 motion](retrospective/topology.md) and [boundary curvature](retrospective/geometry.md). Check what is lost under projection even when the familiar invariant survives.
* **Transfer in both directions.** Derive predictions before using old results as controls. Identify a common failure condition and distinguish a proof from a finite replay. When preparing scope ask “What are the new deep connections between the recurring lines that the past campaigns revealed?” Keep the [standing handoff rules](AGENTS.md).

## From coherence to extension

1. **R** (`04291ae`). With addition observed up to sign on a finite abelian group of order \(2s+1\), the long path around the [pentagon](retrospective/pentagon.md) creates false pairs on \(2s^3\) boundaries. One boundary-dependent bit repairs the loss. [Explore the seven-residue case](retrospective/pentagon.html). The [polynomial observer](retrospective/composition.md) has sharp uniform degree guarantee \(m(b+1)-1\) with \(b\) simultaneous motion directions and exponent labels modulo \(m\).
2. **[XLVIII](campaign48.md)** (`422a05e`). At ambiguous branching sites, \(z\) independent relative orientations cost exactly \(z\) bits. With prefix magnitudes given, the remaining sign ambiguity is \(2^{\max(c-1,0)}\) for \(c\) relevant observation components. [The proofs](campaign48_proofs.md) also develop guarded Mellin substitution and distinguish preservation of the boundary from preservation of heat. In the compiler, a correct price can accompany an illegal word.
3. **[XLIX](campaign49_proofs.md)** (`2690268`). The investigation expanded beyond small square gadgets to rectangular shapes and changes of dimension. For two stacked multiplications, simplifying immediately after the first cut costs 24 or 28 products in either order. Waiting for both cuts costs 23 or 26 respectively. These are costs within the specified binary rewrite system. The unrestricted rank question stays separate. The rational matched-site family gives a positive example of compatibility across dimensions.

**The common question for L** is which local choices admit a single global witness that still attains the best cost. One way to test a proposed answer is to keep the actual sets of attainable continuations at a cut. Compare their intersection with what a summary of the local optima predicts. Try the test on both a rectangular counterexample and a compiler schedule where every necessary opening suffices. This is a proposed route to the criterion, which remains open.

## Recovered state of L

The [driver](campaign50.py) discovers 45 panels in [fifty](fifty/). At recovery there were **44 parseable [archives](../artifacts/campaign50/)**. All matched the corresponding saved run outputs byte for byte. Four panels were also rerun from source during recovery.

| Replay | Finding to carry into the proofs |
|---|---|
| [coupling](../artifacts/campaign50/coupling.json) | A cross-block exchange on the second stack gives one 40-term component on each of the three pairing graphs. Eager costs are 29 and 28, deferred cost 27. Prove what graph connectivity excludes under the proposed splitting law. |
| [minors](../artifacts/campaign50/minors.json) | The stored binary shape \(\langle 2,2,5\rangle\) has an axis 0 and 2 example with cuts \((3,1),(5,12)\) and costs 9, 9 and 8. This describes the parent shape. |
| [fox](../artifacts/campaign50/fox.json) | The input was **20,445** candidates surviving the XLIX screen. The final mask selects exactly 4,960 seven-element sets. An independent set comparison confirms that these contain 4, 15, 23 and 26 with any three other indices from the 36. Keep the upper certificate separate from the continuous attainment proof. |
| [metric](../artifacts/campaign50/metric.json) | The integer subdivision finishes with 2,800 leaves for the prescribed disk response. Document the interval estimates and positive-radius model before claiming the wheel exclusion. |

The four new replays test reproducibility. The full mathematical review, coverage of individual assignments, timing controls and Campaign L regression suite remain unfinished. The 86 existing regression tests from the [XLIX protocol](fortynine/protocol.md) passed with the six modified helper files present. The frontier checker confirms all 52 identifiers through the L **plan**.

## Where to pick up

* [banks.py](fifty/banks.py) was started and left no completed result. No worker was running at recovery. [directions](../artifacts/campaign50/directions.json) concerns a smaller certificate from inherited directions. It does not settle the first feasible bank width after fresh deletions. Preserve that distinction.
* Reconcile all 52 [assignments](campaign50_plan.md#recurring-lines) against code, arguments and witnesses. Panel counts cannot establish coverage. In particular check the time-labelled phylogenetic cohort before making a fresh validation claim. Retain the A27 fallback if no later independent cohort exists.
* The six theoretical priorities are splitting of coupled rectangles, growth from a face across dimensions and coefficient fields, compiler availability intervals and commitment, guarded substitution and joint heat measurements, metric realizability and differentiable transport, and simultaneous support in the rational-wire problem. Keep the five remaining side-seven cases distinct and the 44–56 interval until a complete implication is proved.
* Preserve the edits to `fortyeight/{chiral,displacement,witness}.py`, `fortyfive/{dispatch,versions}.py` and `fortythree/policies.py` alongside the new files. The original runner used `/tmp/st34/venv/bin/python`, additional modules in `/tmp/st48/lib`, pinned data under `/tmp/st34/pinned` and a run log in `/tmp/st50`. Check [the previous protocol](fortynine/protocol.md) for dependencies. Use separate destinations for replay, especially for measured timings.
* Finish the L proofs, register, protocol, tests, navigation and LI proposal. Check the evidence and coverage, then commit the campaign and summarize the discoveries and outstanding limits. No Campaign L completion or commit was inferred from the recovery.
