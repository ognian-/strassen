# The Geometry of Context
## Where a subject can move, and what the move reveals

[Open the interactive atlas](atlas.html) · [Hidden context test](synthesis.md) · [Proofs and controls](experiments.md) · [Blank study sheet](study-sheet.md) · [Exact checks](checks.txt)

**Begin with the subject.** Which of its properties survive a change of description? Which become measurable only after we add a length, choose a frame, move a pole, allow a derivative, or change a coefficient ring? The object we eventually discover could be a law governing those changes. Its form is open.

The working representation is a collection of local maps of the terrain, an **atlas** in an informal sense. There is no assumption of a manifold, a global space of histories or a hierarchy of maps. Two early studies can share almost no notation. What joins them is a stated translation, a prediction and a possible failure.

**A first result.** On four branches, a weight change and an angular derivative both distinguish the original two networks. Two more networks show that replacing one by the other fails. Turn the experiment around. Hide which measurements the device keeps. Two yes-or-no comparisons can identify it, and starting with the original pair instead requires three in the worst case. The [calculation](synthesis.md) shows how the context itself acquires coordinates and can become the next subject.

## 1. Locate a subject before choosing a destination

Start one sheet per subject. Enter actual constructions, observations and gaps. If a distinction exists but the observer cannot see it, enter it on both sides of the sheet. Use *unknown*, *absent*, *inapplicable*, *chosen* and *derived* deliberately. A topology might be known while a compatible metric exists in many ways. Nothing about the topology singles out that metric automatically.

| Question about the subject | Possible positions and permitted moves | Evidence to bring back |
|---|---|---|
| What touches, closes or deforms? | Occurrences, cells, incidence, connectivity, paths, cycles, lifts. Fill a cycle, forget an attachment or change a boundary. | A surviving loop, its disappearance, or a required shared witness |
| What can be measured? | Adjacency, positive lengths, a metric, an inner product, angles, an orientation, transport. Introduce or forget one choice. | An ambiguity, distortion, period or sign, with the measuring convention |
| What varies? | Isolated labels, ordered samples, a mesh, a path through samples, continuous or smooth laws, specified derivatives. | An extension theorem, competing interpolations, a convergence rate or a jump |
| Which arithmetic or symbolic laws apply? | Free expressions, relations, integral, finite, rational or real coefficients, a deformed product. | A relation, missing inverse, exceptional parameter or prime-dependent loss |
| What can move and be remembered? | Marked points, free origins, one transition, a closed walk, repeated continuation. | A minimal separating path and the first necessary mark |
| How can it be implemented? | Primitive operations, existing gadgets, allowed changes of coordinates, paid memory and dates of disclosure. | A realizable implementation and a lower bound under the same rules |

These are **directions of investigation**. A bridge such as topology–metric can branch into many incompatible choices of length, angle and transport. A metric need not determine a notion of oriented angle. A finite sample can lie on many smooth curves. A path can become singular. Keep multiple positions when the data allow them. Use a numerical coordinate only where it has a stated meaning.

### Two examples of a starting inventory

| Aspect | Four parallel two-edge paths | Two-component multiplication |
|---|---|---|
| Topology | Six vertices, eight edges, cycle rank three. Two terminals are labelled. | The unit equation $a^2-tb^2=1$ gives an ellipse for $t<0$, two lines for $t=0$, a hyperbola for $t>0$. |
| Metric and angular | Positive conductances are supplied, not identified with lengths. Relative phase on a cycle is measurable in the chosen experiment. | The signed quadratic form is positive definite, degenerate or indefinite respectively. Only the first gives the usual norm geometry after scaling. |
| Discrete and smooth | Branch incidence and clock samples are discrete. The specified generator supplies a continuous time law and integer winding tags supply smooth angle dependence. | The rule $u^2=t$ is symbolic. The output is affine in $t$, while the best exact product count can jump. |
| Context still to be determined | Are edges phase-labelled? Which angles and terminal entries are available? Can we change one branch? | Which algebra is wanted? How are its inputs encoded? When is the parameter disclosed? Are divisions allowed? |
| First move | Keep the graph and clock. Change one pair of weights reciprocally. | Keep the input encoding. Move the requested multiplication through $t=0$. |
| Reverse test | Starting from a time response, recover the grouped path data and predict an unmeasured angle. | Starting from a set of installed products, determine the whole region of laws it can implement. |

## 2. Give the subject and the observer separate coordinates

For subject $S$, write down the settings $b$ we can actually realize or define. At each setting attach its own family of contexts $C_S(b)$. A context records the law assumed, supplied state, observer, permitted moves, required output, accuracy, costs and when information becomes available. The primary evidence is a partial table
\[
  (S,b,c,\text{intervention})\longmapsto
  (\text{response},\ \text{witness},\ \text{cost},\ \text{uncertainty}),
  \qquad c\in C_S(b).
\]
Preserve joint records when measurements use the same underlying case. If the same entries can come from several mechanisms, keep the alternatives. Known, measured, conjectural and incompatible entries deserve different marks.

Distinguish four operations when recording a change.

1. **Alter the subject.** Change the law $u^2=t$ or a conductance. Hold the readout fixed.
2. **Alter access.** Keep the same subject and charge for a phase, a time stamp, a derivative or a new operation.
3. **Change coordinates.** Transport the inputs, the readout and all marks consistently. A claimed intrinsic invariant should survive. A cost may still change if the coordinate operation is charged.
4. **Change the hypothesis.** Admit more possible generators, or promise that a frame preserves multiplication. Predictions can change before any new observation is made.

A subject in one experiment can be the context of another. The encoding of a gadget is an external choice when studying multiplication. It becomes a subject when studying a compiler. Preserve both records and the translation between them.

### What the original quotient is still good for

Once the subject, allowable contexts and required decisions have been fixed, a quotient by equal responses can give a smallest sufficient record in a deterministic problem. Keep it as a **local reading** at one position. Bring along a pair it identifies. On the next move ask whether the identification still holds. If it breaks, the pair tells us exactly what information the old reading lost.

## 3. A study protocol

1. **Inventory.** Complete the left side of the [sheet](study-sheet.md) from earlier results, with sources and unresolved distinctions. Name the subject and two possible routes to a different description before nominating a common object.
2. **Find a blind pair.** Seek two realizations or two laws with the same available evidence. If identification is already unique, remove one reading until it fails. Record whether the ambiguity changes a future decision.
3. **Predict before moving.** Name one permitted change, one invariant expected to survive, the first reading expected to move and a null control. Specify the smallest test that would refute the claim. A theoretical deformation counts even if no physical instrument can realize it. Label its status.
4. **Move in both directions.** Forget a mark and then ask what it costs to restore it. Add a metric in two compatible ways. For a smooth continuation, give at least one competing continuation or a uniqueness argument. When a parameter is continuous look for a derivative, a threshold and singular endpoints. For a discrete move use exact differences.
5. **Cross two axes.** Evaluate the four combinations of two changes on matched cases. For a common real-valued response use $R_{11}-R_{10}-R_{01}+R_{00}$. With a decision, record the four decisions and witnesses. If the two orders give different states, keep both routes. A mixed effect alone does not establish order dependence. If one corner is impossible, document the obstruction.
6. **Cross to a different subject.** Specify the source fact, destination claim, admissible translation, assumptions brought from outside, and what could disappear on the way. Make a prediction on a reserved example. Return a failure, bound or new observation to the source problem.
7. **Turn the context into a subject.** Tabulate which cases, future changes and costs distinguish contexts. Seek a common rule with explicit parameters. Require it to recover the specific cases and predict at least one genuinely new combination. Keep counterexamples and the earlier distinctions when a merger fails.
8. **Record what was learned.** Save the domain, exact or approximate status, uncertainty, costs, smallest exception, failed extensions and next discriminating move. Attach a theorem, a checked example or a testable conjecture to every suggested bridge.

## 4. Measure ontological distance by what a crossing requires

Start with an itinerary, such as **incidence → conductance → generator → terminal heat → angular derivative**. Each step must name what licenses it. Incidence alone does not choose conductances, a law of motion, a phase reference or an analytic extension. In the reverse direction a terminal response may determine a set of possible interiors.

For any proposed transfer record the new assumptions or structures, unresolved choices, irrecoverable distinctions, distortion or error, and resource bill. A crossing that preserves the answer and drops the implementing witness has lost something. Keep nondominated routes. Pick a scalar price only when there is an agreed budget for exchanges. A route without a known translation stays *unknown*. Use *impossible* only with an obstruction in the stated rules.

One precise component is available on a shared finite set of calibrated trials $X$. If $p,q$ are deterministic reports, define the directed cost
\[
  d_X(p\to q)=\log_2\max_{y\in p(X)} |q(p^{-1}(y))|.
\]
It is zero iff $p$ determines $q$. Within a $p$ class, split first by $q$, then by $r$. Counting the resulting possibilities proves $d_X(p\to r)\le d_X(p\to q)+d_X(q\to r)$. Rounding up gives the extra fixed-length bits in the model where a sender knows the trial and the receiver has $p$. This is one operational distance with explicit calibration. It makes no claim to measure, for example, the intrinsic distance from a topological space to a differential equation.

The same definition works on a finite set of candidate **contexts**, using the answers to probes as reports. That is one way of using the same investigative method at both levels. With no common labels, a calibration is itself a hypothesis. Try several matchings and report the resulting range of conclusions.

### Example of a crossing with a known limit

In the [four-path case](synthesis.md), suppose two observers keep the baseline $S$. One adds a quarter-turn measurement $B$, the other adds the angular slope $D$ at zero. Since $B=S-2X$ and $D=2\mathrm i X$, the explicit translation $D=\mathrm i(S-B)$ works in both directions. Each directed information cost is zero for this task, even though changing a dial and building a derivative sensor have different physical costs. The translation uses the known winding tag 2. Replace that tag by 6. The same quarter turn still multiplies the marked phases by $-1$, but the derivative becomes $6\mathrm iX$. At any fixed nonzero $X$, the two hypotheses give the same discrete report and two different slopes. On this two-case panel it now costs one bit to recover the slope from the discrete report. The alternative winding is an explicit test of how far the transfer can travel.

## 5. When contexts can be merged

Allow many specific laws initially. Keep three levels distinct.

* **Agreement on the current table.** A useful candidate. No extrapolation yet.
* **Interchangeability for a purpose.** Equal joint responses for all allowed future moves and shared witnesses, within declared tolerance. Include costs if the decision uses them. The equality may break when another move is admitted.
* **A common parameterized law.** Contexts may give different answers and still be special cases of one law. Require an explicit parameter assignment, domain, decoding rule, limits of validity and a test beyond the fitting cases. Charge for the rule, parameter choices, calibration and exceptions. A list of names and a lookup table is a control.

For example, the same clock can be described by a sample count, a set of alias classes or a set of distinguishable frequencies. The [network calculation](experiments.md#1-when-an-angle-or-a-metric-restores-a-hidden-path) tells us when these descriptions predict exactly the same future readings. The [gadget calculation](experiments.md#2-moving-the-multiplication-law-and-its-encoding-independently) gives different algebras implemented by one common installed triple. Both directions matter.

## 6. Use the existing programme as a source of tests

| Starting evidence | Proposed move and return test |
|---|---|
| [RDIC, two histories of one path](../../../poly_complex_atg.md#what-is-real-valued) | At filtration date 3 retain the vertex born at 1. With conductance $c>0$ on the sole edge, the heat leaving that vertex after time $u>0$ is $(1-e^{-2cu})/2$ in one history and zero in the other, from the two eigenvalues $0,2c$. Its sign gives the old merger decision. Its initial slope in the connected case recovers the supplied conductance. Erase all birth marks and the snapshots agree again. |
| [Niven and the signed knot readings](../../../composition/lvii_pilot/niven_knots.md#a-different-failure-at-order-30) | At the four mirror coordinates $x=2\cos\theta$ of primitive order 30, the difference is $(x-2)(x-1)G(x)$ with $G=x^4+x^3-4x^2-4x+1$. The first derivative separates the supplied polynomials. But $P+GR$ agrees with $P$ at every sample and can alter all four slopes independently by interpolating $R$. Require an actual smooth law, a degree bound giving uniqueness, or a purchased derivative. |
| [Twenty digit and Hodge coordinates](../../../composition/campaign54_bridge.md) and [the Niven transfer](../../../composition/lvii_pilot/niven_characters.md#an-exact-transfer-to-the-twenty-coordinates) | The same signed vector $z$ is already certified. Withhold a permutation of the six labels and use the proposed law to predict the sign and size of the new offset. Check whether preserving a price requires more than preserving $z$. |
| [Ulam angular moments](../../../composition/lvii_pilot/gln/square.md) | Keep the coordinate phases and change the centre or retained side. Compare the predicted cycle space with the actual invisible directions. A change of centre can change which labels are sampled. Use common coordinates and common labels in separate controls. |
| [Walks with octonionic frames](../../../composition/campaign56_transport.md) and the [first proposal](../geometry-of-context.md) | Rotate the marked axis alone, then change all frames and the axis together. Test whether the predicted operator price survives each intervention. Keep the date of axis disclosure. |
| [First-return diagrams](../../../composition/campaign57_slopepairs.md) | Retain one equation and compare a simultaneous solution with a forward program. Reverse the test by turning the missed distinction into a requested output of a compiler. Preserve the allowed moves and the cycle budget. |

**Suggested first question for the programme.** Which distinct contexts currently agree because our permitted changes are too few, and which remain interchangeable after a new angle, a derivative, a change of ring or an extra loop is admitted?

This proposal expands the [earlier note](../geometry-of-context.md). The standalone study preceded the [adoption of the protocol](../README.md). The cases above illustrate the method. The numerical examples in the proofs are retrospective and are not held-out predictions.
