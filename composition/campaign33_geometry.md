# Hyperbolic geometry, smooth route costs and search after Campaign XXXII

22 December 2026 · [XXXIII plan](campaign33_plan.md) · [XXXII results](campaign32.md) · [Pilot](geometry_pilot.py) · [Evidence](../artifacts/campaign33/geometry_pilot.json)

The assessment uses Strassen at `84332ba` and the long continuation of poly_complex. From the repository root run `python -B -m composition.geometry_pilot` for JSON on stdout. Optional arguments are `smooth`, `pascal`, `search`, `peak`, and `deeper`. The last two cover the initial state and all archived optimal prefixes respectively. The search replay and the continuation census take most of the time.

**Recommendation.** Keep smooth metrics for studying sensitivity. Use a distance on answers for deciding what can be forgotten. Compare independent moves only after checking that they can finish. The most effective new search measurement here came from clades. The most direct hyperbolic interpretation came from the RDIC matrices we already have.

## 1. Which historical results transfer?

| Historical work in the continuation | What to bring across |
|---|---|
| [Operation geometry §10](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/operation-fold-geometry.md#L814), [Work 141 §5](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-141.md#L153), [square links](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/square-link-curvature-controls.md) | Operations are marked occurrences. At v4 there are three actual pair cells with a common endpoint and no supplied cube. Count directions and coherent joint witnesses at the same state. A triangle in a regular all-right link with its face missing violates the flag condition. Full links and simple connectivity are separate checks. |
| [Theory 131](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory131-cubical-Catalan-completion.md) | The partial order of Dyck cells supports a CAT(0) completion with largest cube of dimension n−1. Our legal rotations and Temperley–Lieb reconnections have their own edge sets. Use the ideal model as a control. |
| [Theory 132](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory132-rank-one-dynamics-theorem.md), [133 matrices](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory133-two-generator-hyperbolic-carrier.md), [135 ordered periods](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory135-period-five-roof-witness.md) | Separate displacement of a marked point, translation length, and placement of the axis. The two words ggghh and gghgh have the same three recorded sums. I reproduced signed traces −183060817 and 146001035. The older [independent calculation](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory135_independent.py#L245) uses absolute traces for length. This is a useful order control for knots and based Work2 loops. |
| [139 folds](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory139-curvature-persistence-fold-theorem.md), [141 convexity](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory141-Helly-convexity-separator.md), [142 norm completion](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory142-completed-d2-norm-carrier.md), [143 exponential potential](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory143-exponential-apartment-Core-theorem.md) | Track local links through a quotient even if global homology is unchanged. Check which sets are actually metric balls or convex. A completed metric can acquire points outside the original charts. For positive exponential sums, check the relative-interior condition on weights before looking for a finite stationary point. A continuous optimizer still needs an attainable discrete realization. |
| [190 isometries](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory190-hyperbolic-metric-invariance.md), [190 nonuniform lattice](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory190-nonuniform-lattice-theorem.md), [317 charts](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory317-psrdic-sector.md), [321 fold](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory321-metric.md) | Specify a metric, retain the branch or marking and compute the pullback. A hyperbolic parametrization of a curve alone leaves its curvature question open. A reversible ambient isometry can represent a one-way legal computation. |
| [Proof-fibre search guide](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/proof-fibre-metric-search-guide.md) | Normalize a measurement by what one legal move can change. Then verify the bound on every legal edge. |

[Work2-9](../../poly_complex/work2-9.md#L79) also uses the word hyperbolic for a bilinear pairing. That language alone gives no negatively curved length metric. Its based cycles and signed transport remain useful here.

### What the new paper actually changes

[Cavallucci, Lytchak and Stadler, Theorems A and B, pp. 1–2](https://arxiv.org/pdf/2612.31289#page=2) resolve rank rigidity under a geometric action. For A, a nontrivial, locally compact, geodesically complete CAT(0) space carries a properly discontinuous, cocompact isometric action of a discrete group. The alternatives include a group-periodic axis bounding no flat half-plane, a higher-rank symmetric space or Euclidean building, or an isometric product. One rank-one axis can coexist with flats elsewhere. This use of rank concerns geodesics. It gives no matrix multiplication bound or Walsh cost bound.

* The sharp historical match is **Theorem B** and [Theory 190's modular action](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory190-sl2z-lattice-contract.md). The hyperbolic plane has transitive full isometry group. The modular action has a cusp, so A does not apply to that action. B uses cocompactness of the space and duality of the subgroup. The paper explains why finite covolume supplies duality on a Hadamard manifold. Theory 133's integral hyperbolic matrix G already gives a periodic axis. This is a positive control.
* A finite nontrivial bounded schedule complex cannot extend every segment to a line. To use A, start with a genuinely periodic reversible presentation. Check the full links of its cubical quotient, go to the universal cover, verify local compactness, extension of geodesics and the deck action. Two freely repeatable reversible generators give the regular tree control. Two commuting ones with their square give the plane control. A finite commuting square alone gives neither infinite behavior.
* The RDIC affine transformations below all fix infinity. In the generated group, two dilations with different finite fixed points have a nontrivial translation as commutator. Conjugating it by repeated inverse dilation gives arbitrarily small translations. If all preserve the same axis, distance from that axis is an unbounded invariant. Pure translations preserve height. Thus this family supplies no discrete cocompact action on the plane. Legal suffixes are still more restricted.

## 2. A marked hyperbolic plane for the existing smooth RDIC lift

[XXIX](campaign29_geometry.md#L24) already composes upper triangular matrices. For a route of $d\ge 1$ steps write
\[
 M=\prod_{j=1}^d\begin{pmatrix}b^{c_j}&b^{t_j}\\0&1\end{pmatrix}
 =\begin{pmatrix}B&A\\0&1\end{pmatrix},\qquad
 A=\sum_j b^{t_j+\sum_{k<j}c_k},\quad B=b^C.
\]
Here T is the largest exponent in A, and C is total spend. The ordered response is \(F(z)=\max(T,C+z)\). Concatenating profiles gives \((T,C)\star(U,D)=(\max(T,C+U),C+D)\). At integral costs and reserves, \(b>d+1\) ensures \(F(z)=\lfloor\log_b(A+B b^z)\rfloor\), since there are d+1 terms. The formula is exact on this domain. An unrounded smooth score can break genuine ties.

**New observation.** Normalize M by \(\sqrt{B}\). Acting on the upper half-plane it sends \(w\mapsto A+Bw\), an isometry since numerator distances and height both scale by B. Apply it to \(i b^z\). For \(x=A,\ y=Bb^z\), the original smooth price is \(f(z)=\log_b(x+y)\). Use the vertical geodesic through zero as a fixed reference. Minimizing the [half-plane distance formula](https://personalpages.manchester.ac.uk/staff/Charles.Walkden/hyperbolic-geometry/hyperbolic_geometry.pdf#page=29) over points \(it\) gives \(t=\sqrt{x^2+y^2}\). Thus
\[
 \sinh\rho=x/y,\qquad f'(z)=\frac{1}{1+\sinh\rho},
 \qquad \rho=d_{\mathbb H}((x,y),\{x=0\}).
\]
This is distance to a **marked** vertical geodesic, distinct from the map's own invariant axis. At z=0 the log height gives C. The half-slope point \(z_* = \log_b(A/B)\) lies between \(T-C\) and \(T-C+\log_b d\). Its floor recovers the discrete break for \(b>d\). For two routes with equal T and different integral C, the larger C gives the larger slope for every z when b exceeds both depths. Indeed the B ratio is at least b and the A ratio at most the larger depth. The continuation must still be legal and sufficiently large to separate them.

Translation length alone gives \(C\ln b\), losing the entry constraint. Under a common prefix, the raw points move isometrically. Under a common input reserve,
\[
 \cosh d(P(z),Q(z))=\cosh((C_P-C_Q)\ln b)
 +\frac{(A_P-A_Q)^2}{2B_PB_Q b^{2z}}.
\]
This explains how dependence on early constraints decays as the reserve increases. The smooth points retain more distinctions than the decisions require.

### A smaller exact comparison for abstract search

For two fixed routes with the same nonempty finite continuation set Z, write \(\Delta=F_P-F_Q\). Between the two breakpoints exactly one function has slope one. Outside that interval the slopes match. Thus Δ is monotone, in either direction. On a set with arbitrary holes both extrema occur among its two endpoints. In particular
\[
 d_Z(P,Q)=\max_{z\in Z}|\Delta(z)|
 =\max(|\Delta(\min Z)|,|\Delta(\max Z)|).
\]
This also decides pointwise weak or strict dominance on Z. On the full nonnegative ray, \(T\ge C\) gives the supremum distance \(\max(|T_P-T_Q|,|C_P-C_Q|)\). Prefixing both routes by the same max-plus map is nonexpanding. Restricting to actual continuations can give zero distance to distinct profiles.

I reconstructed the [XXIX menu](twentynine/curves.py) with two credits and the same reserve cutoff affordable on at least one route. The endpoint identities passed every pair.

| New check | Count |
|---|---:|
| Pairs of orders | 234,352 |
| All reserve comparisons | 1,182,480 |
| Comparisons at distinct endpoints only | 412,774 |
| Equal profiles | 146,366 |
| Equal profiles with different raw smooth matrices | 127,011 |
| Different profiles giving equal prices throughout Z | 105 |
| Equal at the minimum only / at the maximum only, comparing endpoints | 279 / 2,213 |
| Same spend with different entry threshold | 2,754 |

The 65.1% reduction counts price comparisons once Z is known. The replay still built Z. No wall-time saving is inferred. Computing endpoints without enumerating suffixes under a cutoff is a next experiment. A cutoff in a set with holes needs a predecessor query. Checking whether *some* affordable continuation distinguishes feasibility at a fixed balance can also require the interior. For example \((2,1),(2,2)\) at balance 3 agree on acceptance at z=0 and rejection at z=3 but differ at z=2. This also explains why the price test cannot certify a whole controller, a lower envelope with many breakpoints, or all its tied actions.

## 3. A proposed smooth Pascal geometry that sees a two-letter swap

The [homogeneous construction](pascal_projective.md) stores positive masses \(H_i=w_i(a_i+\alpha_i)\), their sum s and proportions \(p_i=H_i/s\). For unit weights the Gamma moments give the next-letter probabilities. In the existing example the empty and (1,1,1) sites both project to the centre, yet appending one letter gives shares 3/5 and 5/11. Only the projected angular part of a step has the old Fisher angle. The [square-root map](https://franknielsen.github.io/InvitationIG4ML-NeuripsMeetupJapan-14DEC2021.pdf#page=12) sends these proportions to a sphere.

**New proposal.** Fix a mass unit, initially one incidence. Express H in that unit. Use the [unit hyperboloid](https://sites.science.oregonstate.edu/physics/coursewikis/GSR/book/gsr/hyperboloid) with one negative coordinate. Set
\[
 X(H)=(\sqrt{1+s},\sqrt{H_1},\ldots,\sqrt{H_k}),\qquad r=\operatorname{arsinh}\sqrt{s}.
\]
The Minkowski norm squared is −1. Direct differentiation, using \(\sum dp_i=0\), gives
\[
 g=\tfrac14\left(\sum_i\frac{dH_i^2}{H_i}-\frac{ds^2}{1+s}\right)
 =\frac{ds^2}{4s(1+s)}+\frac{s}{4}\sum_i\frac{dp_i^2}{p_i}.
\]
At fixed mass the old angular metric is multiplied by a common scalar. The radial coordinate keeps the lost denominator. Full steps include a radial component and can change angle. The choice of mass unit matters. Neither the Gamma identity nor the original coordinates uniquely select this extension.

For equal starting masses,
\[
 \cosh d(X(H),X(K))=1+\tfrac12\Vert\sqrt H-\sqrt K\Vert^2.
\]
Adding the same vector of nonnegative increments to both contracts each absolute square-root difference weakly. This proves nonexpansion for equal mass. For unequal masses a shared increment in an already equal coordinate can increase distance, since the term \(\sqrt{(1+s+w)(1+t+w)}-w\) then increases with w. Keep the mass hypothesis in any search rule.

**Work2 test.** With two letters the normalized simplex is a line, so the projected bivector of a swap vanishes. Interpolate each incidence by increasing its own mass continuously. Follow 12 and return along the reverse of 21. In mass coordinates this is an oriented rectangle R. The metric determinant gives
\[
 \mathcal A(R)=\int_R\frac{du\,dv}{4\sqrt{uv(1+u+v)}}.
\]
It is positive for the positive orientation of any nonempty such rectangle. The opposite traversal negates it. For half-unit initial shapes and unit steps, the two paths have equal Gamma products and identical final states, but the signed areas have magnitude about **0.15824317**. Integrating once analytically and using 65,536 subdivisions gives approximately 0.15824225 and 0.15824409 for decreasing-integrand right and left sums. These are numerical checks. Positivity follows directly from the integrand.

By the [curvature and parallel transport formula](https://math.colorado.edu/~casa/teaching/26fall/4230/lecture_notes/index.html), the Levi-Civita rotation records this area modulo a full turn, up to orientation sign, on the curvature −1 surface. It varies with the shape of the loop. A filled rectangle is contractible and can still have this rotation. Compare with the ordinary signed area in the **unprojected flat mass plane**, which already detects order. The extra prediction is the dependence on background mass. Test the two against reconstruction noise and the existing 14 areas and 91 brackets before making it a required observer.

## 4. Search across the 36,802 ordered tasks

[The original search specification](campaign26_search.md) asks what can be forgotten given legal future questions, decisions and update rules. There are several independently testable requirements.

* Exact numerical equality, equal minimizers, and the existence of a common minimizer require different tests. A closed cover also has to send each whole attainable successor set into one destination. [XXX–XXXII](campaign31.md) take 55,342 physical or 44,725 sorted-role states for a selectable optimum with three credits, rising to 55,687 or 44,931 to keep all tied ordinary actions. On the [saved optimal blocks](campaign32.md) there are three forbidden destination triples for physical labels and none for roles. Universality over all optimal covers is open.
* [The queue study](campaign28_recovery.md) needed 84 unit probes for expansion sets and optimal predecessors but 85 for both ordered traces. [XXXII](campaign32.md) held worst replacement costs to 89/549 and reduced summed bills to 235/704 with two depots on fixed primaries. These are guarantees for the old heuristic. Changing it needs a fresh placement calculation.
* [Larch3](campaign32_larch3.md) supplies a transfer outside the original closure problem. In d6 box 125, two named 95-tip trees distinguish twelve price functions from eighteen exteriors. At d2, 25 of the 330 witnessed differences cancel in the signed average. The positive squared comparison addresses exact price equality. A directed minimizer-inclusion test is still needed. The context-first builder lowered arithmetic states from 26,623 to 13,582 but took longer. We have reusable certificates and problem-specific search engines. A general procedure synthesizing the cheapest abstraction before the full table remains open.

### New comparison on exactly the old legal graphs

Use the 132 seven-leaf trees and the same three edge families. For a metric measurement m, take the ceiling of its distance to goal divided by the maximum distance moved by a legal edge in that family. The triangle inequality proves consistency. A pointwise maximum of such bounds is consistent. Compare each new bound combined by maximum with the [existing closure bound](retention_pilot.py).

1. Send left and right parentheses of the stored Dyck encoding to G and H from Theory 133 in that order. Act by the word matrix on i. For matrices U,V of determinant one, \(2\cosh d(Ui,Vi)=\lVert U^{-1}V\rVert_F^2\) follows by substitution in the half-plane formula. For maximum edge length L, compare exactly to \(r_n=2\cosh(nL)\) with \(r_0=2, r_{n+1}=r_1r_n-r_{n-1}\). This is one encoding and one normalization.
2. Keep the internal leaf intervals of each tree as its set of clades. Their symmetric difference is the Hamming distance in the cube of clade indicators. Delete just the source-only clades then insert the target-only clades. All intermediate sets are compatible when partially unresolved trees are allowed. For the actual binary move graph, count one side of the difference since the cardinalities agree. The measured maximum losses per edge are 1, 1, 5 respectively. Normalization by 5 is essential on TL-only moves.

| Legal moves | Tasks | Closure | Max with hyperbolic | Max with clades |
|---|---:|---:|---:|---:|
| Shared | 17,292 | 846,936 | 846,936 | 703,388 |
| Rotation only | 2,218 | 30,315 | 30,295 | 19,213 |
| TL only | 17,292 | 591,764 | 591,704 | 591,764 |
| Total per queue order | 36,802 | 1,469,015 | 1,468,935 | 1,314,365 |

These count nonstale pops including the goal. The hyperbolic bound alone was one on 36,710 tasks. A large change on a single legal edge can suppress almost all the resolution of a word distance. The clade bound strictly improved the starting lower bound on 10,302 tasks. It saved **154,650 expansions, 10.53%**. Both queue orders gave the same respective totals. Distances matched breadth-first search. All optimal predecessor sets on the paths to the goal matched the original heuristic. The expansion sets themselves are intentionally allowed to change. Probe costs, storage, elapsed-time superiority and transfer to larger trees are untested. The next comparison should charge a clade mask and re-optimize the closure panel under the new bound. The TL-only family is a necessary negative control.

## 5. Compiler links after imposing a resource bound

The unbounded precedence problem is a poset of operations, including the seven-adjoint barrier. Vertices are completed order ideals. Adding independent ready operations gives the standard CAT(0) cubical control by [Ardila, Owen and Sullivant, Theorem 2.5](https://fardila.com/Articles/cat0.pdf#page=6). A cap can destroy its cubes.

I reconstructed all 144 [former peak-18 programs](thirtytwo/peak.py) and their [peak-17 orders](../artifacts/campaign32/peak.json). First require only that every subset of an outgoing group of ready operations fits the cap. A cube has the same completed ideal for every order of a given subset. Then require every subset to have a legal completion at that cap. The test keeps final outputs live and uses release before write. It has no additional deadlines. The suffix solver uses the same retiring-first exchange as the earlier peak proof. Moving a ready retiring operation to the front releases at least one wire and introduces at most one result until its old position. If no such operation is ready, branch on every affordable choice.

| Count across saved programs, with multiplicity | Initial states | All saved prefixes including initial |
|---|---:|---:|
| Triples with all pair squares under the cap | 139,536 | 150,336 |
| Of these, joint load exceeds cap | 119,664 | 119,664 |
| Triples with all pair squares extendible | 576 | 6,624 |
| Four-way candidates with all extendible triples | 144 | 2,016 |
| Five-way candidates with all extendible four-way faces | 0 | 288 |
| Missing joint completion among these extendible boundaries | 0 | 0 |

For program (228,26500), operations 19,20,21 give loads 15 at the start, 16 on every singleton, 17 on every pair and 18 together. This gives a concrete missing cube in the cap-only complex. All observed such defects disappear after restricting to completable prefixes. The second census checks the outgoing directions at the archived prefixes. It neither visits all alternative ideals nor checks all incoming and mixed links or simple connectivity. The earlier 16 compiler deadline challenges and the Walsh bars concern feasibility of requests over schedules. Those complexes use different vertices.

### A counterexample on a separate eight-operation program

The [small test](../test_geometry_pilot.py) uses four live inputs $x,y,z,w$ and cap six. Put $a=x+y$, $b=x-y$, $c=xy$ and $d=z+w$. The remaining operations form $a+b$, $c+d$, then the outputs $x+(a+b)$ and $y+(c+d)$. At the empty prefix all three pairs from $a,b,c$ fit and can finish. After either order of a pair, computing $d$ releases one net slot, so the third operation also fits. Executing all three before $d$ would require seven live wires. The two original inputs $x,y$ are still needed later. Thus an outgoing link really can have three extendible pairs without a cube. Require the completion-aware test to detect this failure.

## 6. Additions to XXXIII

1. **Search and Larch3.** Cost the clade masks and re-solve robust probe placement. Freeze the scoring rule before increasing tree size. For d6 use the legal minimizer sets to audit every proposed merge. Equal clade distance cannot certify interchangeable exteriors.
2. **Compiler and Walsh.** Repeat the two link censuses on all accessible ideals of a small program, before and after releasing the barrier. Include incoming and mixed directions. In Walsh replay the two bars [1,3) and [0,4) using the same actual deadline witnesses. Separate a missing joint schedule from the absence of a common square at one prefix.
3. **RDIC, selectors and display.** Compute attainable endpoint prices without materializing the full suffix table. Recheck all tied actions and whole successor images. At a selector wall retain every active gradient, including those interior to a face. [Seven planes tie](campaign28_geometry.md) at fees (1, 1/2). A regularized gradient can average away an individual implementation.
4. **Pascal, Gamma and Work2.** Compare flat mass area, projected area, and the new hyperbolic area on held-out swaps, equal projected endpoints, common suffixes and noisy reconstructions. Preserve based orientation. For knots use the period-five control to test how much information is lost on passing from a based matrix to its conjugacy class.
5. **Temporal and Collatz.** A certified tree already gives exact path distance via the last common ancestor. Compare its four-point distances before and after adding labelled contact edges. Match depth, degree, residue and relabelling controls before using this to steer an attachment search. Finite negative-curvature diagnostics establish no global convergence statement.

The paper is most useful as a guide to which infinite models deserve a rigidity question. The immediate computational opportunity is to find an observable that respects both legal moves and the decision the search must preserve.
