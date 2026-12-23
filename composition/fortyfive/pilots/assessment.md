# What survives a change of representation?

Assessment for [Strassen at 1f8c969](https://github.com/ognian-/strassen/tree/1f8c9690ed028e3436acf873d0e7c34aa3fd5be8) after [XLIV](https://github.com/ognian-/strassen/blob/1f8c969/composition/campaign44.md), 23 December 2026. Includes a [geometry proof](geometry.md) and [reproduction guide](reproduce.md). This is an exploratory extension to the [XLV plan](https://github.com/ognian-/strassen/blob/1f8c969/composition/campaign45_plan.md).

**The most useful combination is to find what every valid construction must cross, then ask what one physical object can do at several crossings.** A separator can prove a lower bound. If a single implementation can serve several crossings, counting them separately can overstate that bound. Conversely, if different representatives satisfy successive local tests, a path through their merged states can understate the actual cost. The three experiments below exhibit both effects.

## The two preprints

I read the methods in Manvir Jaswal's 21 December 2026 preprints and the explicit-constants supplement. The following describes the author's arguments. I have not independently verified the full local connectivity proof. All three applications below can be checked without assuming those preprint results.

### Primitive levels

[The size of primitive copies of the Mandelbrot set and local connectivity, v3 and supplement](https://zenodo.org/records/25506930) claims uniform comparison between a primitive copy and its main hyperbolic component. The quantitative starting point in Theorems 1.4 and 3.1 is an inequality for reciprocal modulus, $W(F)\ge c_0pW(RF)-p$, for the relevant primitive period $p$. Pay attention to the subtractive term and the marking conditions.

* In §§2–4 an iterate of degree $2^{8p}$ has degree at most $2^8$ on the individual components under study (Lemma 3.3). The mark identifies where the cost is incurred. In our problems an analogue would be a bound on the number of continuations of a marked partial decoder, independent of the total number of presentations. Such a bound requires proof.
* Lemma 3.5 accounts for discarded walks at the first offending segment. Proposition 3.10 bounds the mass of retained walks reaching many distinct disks via controlled overlap, of order $pw/m$ plus an additive term of order $p$ with the stated auxiliary choices. Revisiting the same place gives no extra distinct disk.
* After alignment with a tree in Lemma 4.4, Lemma 2.8 gives pairwise disjoint sets of edges that every walk between the marked vertices must cross in a tree of cliques. Both alignment and the graph hypothesis matter. For our scheduling DAG a different proof of compulsory crossings comes directly from depth.
* The passage from a dynamical bound to a parameter diameter in §§7–10 needs a normalized return, controlled charts and marked comparisons. The explicit-constants supplement S1.1–S1.2 shows how costly uniformity is here. Importing those numerical constants would give little useful guidance for finite searches.

The first useful transfer is an elementary inequality. If every legal route touches each of $m$ mandatory sets, and a purchased label can account for at most $d$ sets, then at least $\lceil m/d\rceil$ distinct labels must be purchased. With costs, put nonnegative weights on the sets so that the sum of weights a label can serve is at most its price. Summing over purchased labels proves the weighted bound. Identify the physical label *before* applying the bound. Edge disjointness alone says nothing about whether two edges use the same stored object.

### Satellite levels

[Local connectivity of the Mandelbrot set at satellite parameters with unbounded denominators, v2](https://zenodo.org/records/25506943) treats the complementary unbounded-denominator nests. The author gives two estimates at new denominator records $p$, which suffice because the copies are nested.

* In Theorem 1.2, a small enough preceding denominator or an angle far enough from zero gives a radius bound $p^{-1/5}s_H$ in the parent scale. The local input is a separating loop of hyperbolic length $L$. Section 3 uses its annular cover of modulus $\pi/L$ and compares harmonic functions to get derivative control (Lemma 3.4). This replaces a global period in the estimate by a cost attached to a specific separation.
* For the other records Theorem 1.3 controls the multiplier of the **parent** throughout the child. In a reciprocal multiplier coordinate $T$, Proposition 21.5 keeps part of a sibling's parameter ray close to $q$. Section 22 uses the crossing this creates to obstruct escape of the connected set. It matters that the sibling is located in the same chart and that its ray separates the relevant alternatives.
* Proposition 21.3 bounds $\operatorname{osc}\Re\tau$ by $\operatorname{osc}\Re x_{m+1}/(m+1)+6(m+1)R$ under explicit passage, error and domain assumptions. Longer chains dilute endpoint uncertainty and accumulate local errors. If independent estimates make the numerator at most $A$ and $R$ uniform, the continuous optimum for $m+1$ is $\sqrt{A/(6R)}$, subject to admissible lengths. Recompute the bound when the errors depend on depth.

The finite analogue of a record is an index where a certified bound on a **nested** feasible set improves. For a finite target and a nested decreasing sequence, diameter below the minimum distance between distinct targets proves uniqueness. This observation does not apply to a sequence of unrelated optimizers. The second valuable transfer is to search for a witness against an entire family in the space of alternatives.

## 1. Pascal geometry, angles and homogeneous coordinates

The [proof and certificates](geometry.md) settle the entire 405-cell archive under the common-price axioms. Half perimeter is forced on 402 cells. On the other three a cut-integral construction gives a different admissible price. It also gives a threshold for **every** origin rectangle.

| Short side | 1 | 2 | 3 | 4 | 5 | 6 and above |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Longest forced side | 36 | 15 | 9 | 7 | 5 | None |

The decisive step was to look outside the four sites. On the equality side, a change of a single vertex can only increase the potential deficit, so we can force it to zero on a more convenient quadrilateral. On the other side, no triangle in the entire admissible region can cover the four vertices. A finite set of separating half-planes turns this fact into an actual price discount. The proof pays for submodularity by assigning the separating cuts disjoint regions of parameter space. This is where bounded overlap and an external separator work together.

The obstruction is sensitive to direction. At width one the far corner makes the allowed angular interval empty at height 37. The adjacent axis site alone would give a weaker cutoff of 41. The same geometry explains why a mass-only search missed it. The next question is whether failure of triangle containment is the only obstruction on translated rectangles. A second question is how much discount is possible. The existence proof permits a very small discount and leaves this quantitative problem open.

## 2. Compiler, smooth search and EML lifetimes

Use the [XLIV cost convention](https://github.com/ognian-/strassen/blob/1f8c969/composition/campaign44_proofs.md#programs-and-absence-bills). A cut with $l$ live values contributes at least $(l-C)_+$ units of absence at capacity $C$. There are 49 cuts in a 48-gate program, including the initial cut. Keep peak at most 17. An opening starts an absence, and reading an absent operand requires bringing it back. The lower bound omits the identities of absent values. An attaining physical schedule is essential.

### How many consecutive cuts need to be kept together?

Every full topological route visits one state per layer. For each half-open interval of layers take the minimum sum of the cut charges over compatible paths on just that interval. Sum these minima over any partition. Maximizing over partitions whose intervals have length at most $k$ gives a lower bound by a one-dimensional dynamic program. Two adjacent minimizing paths need not fit together. On the three control graphs I first removed states with no legal completion, which gives this diagnostic access to the full graph.

| XLIV row | Independent layers, capacities 14 and 15 | First sufficient maximum interval length | Exact floors |
| ---: | ---: | ---: | ---: |
| 14 | 47 and 16 | 13 | 57 and 26 |
| 142 | 43 and 16 | 16 | 55 and 27 |
| 194 | 50 and 19 | 13 | 58 and 27 |

These lengths measure equality of a lower bound. They are distinct from the XLIV lookahead depth needed to avoid dead selections.

### How much identification of a state is safe?

At a fixed depth write the number of remaining consumers of each live value, counting output demand and capping counts at three. Compare the unordered histogram with the word in identifier order and three fixed renamings. In each version allow the cheapest prefix reaching a word to continue at any state with that word. This relaxation contains every true path, so each predicted cost is a lower bound. The maximum of any collection of these bounds is still valid. Here the forward graph includes all reachable peak-legal states, even dead ends.

| Summary | Exact costs out of 308 | Total shortfall |
| --- | ---: | ---: |
| Unordered | 19 | 776 |
| Natural order | 275 | 63 |
| Seed 1 | 283 | 46 |
| Seed 2 | 304 | 5 |
| Seed 3 | 303 | 5 |
| Maximum of seeds 2 and 3 | 308 | 0 |

I chose the pair after inspecting the 154 feasible two-edit programs. I then froze it and tried all third edits from rows 14, 142 and 194, excluding old signed lists and duplicates. Of 56 new programs 52 had a peak-17 path. The pair recovered 103 of 104 exact floors. Fresh row 19 at capacity 15 gives 29 instead of 30. Even all three shuffled orders together with natural order miss this case. This is a useful falsification of exactness and a target for recovering the missing mark. Since the pilot still constructs the forward graph it establishes no time saving.

### A physical winner

Fresh row 7 combines the three disjoint changes $(60,61,40),(62,63,39),(56,57,45)$, where the entries are sum, user and retained absolute operand. It is the only candidate in this panel attaining both best floors. The sign-sensitive evaluation and the live/absent masks replay in `replay.py`.

| Capacity | XLIV best bill | New bill | Minimum openings at that bill on this program |
| ---: | ---: | ---: | ---: |
| 14 | 55 | **54** | 9 |
| 15 | 26 | **26** | 7 |

It is one program with **two** schedules. A separate peak-16 reachability check fails. The chart still has 17 products, 31 additions and six outputs. This improves the storage objective within the tested family. No new arithmetic rank or global optimality over third edits follows. Expanding the third edit to all 230 two-edit parents is a natural next control.

### The exact price of committing to one order

There is a strict conflict between the two capacities. Minimize the sum of both floor charges on a **single** peak-17 route, allowing different absence masks. At a state with $l$ live values, add $(l-14)_++(l-15)_+$ to the least continuation cost among ready gates. The terminal price is zero since only six outputs remain. The minimum is **81**, compared with $54+26=80$ when order can adapt. The capacity-14 order attains 54 and 27 with nine and eight openings. The saved capacity-15 order gives 60 and 26 with eight and seven openings.

The fixed-order check in `shared.py` minimizes openings among schedules attaining every cut floor. At such a cut any absent value must avoid the next operands, because the required present values already fill capacity whenever the floor is positive. For each permissible absent mask keep the least number of openings so far, adding the number of newly absent values at the transition. Fresh row 7 is the only program among the 154 old and 52 fresh feasible programs whose two separate floors sum to less than 81. Therefore **81 is also the best common-order sum on this whole panel**. This gives a compiler instance of the same common-implementation penalty that occurs for a shared question bank.

## 3. Tensor lifts, local moves and common obstructions

Take the 18 shortened presentations in [XLIV](https://github.com/ognian-/strassen/blob/1f8c969/artifacts/campaign44/lift.json) of the binary tensors in [XLIII](https://github.com/ognian-/strassen/blob/1f8c969/artifacts/campaign43/eleventh.json). Rotate so the projected leg comes first. Choose the section clearing the lowest set bit of the killed vector $v$. Let $M$ be the original matrix slice at that bit. If the remaining legs in a presentation are $(b_j,c_j)$, set
$$
 W=\operatorname{span}_{\mathbb F_2}\{b_j\otimes c_j\}.
$$
Each lift changes the residual matrix by the corresponding generator. A zero residual is possible exactly when $M\in W$. For $n$ projected summands the best total with a correction supported on the killed direction is
$$
 n+\min_{B\in W}\operatorname{rank}(M+B).
$$
This follows by factoring that matrix and by the opposite flattening bound. The formula is specific to termwise lifts and this correction rule.

### Finding a small separator

Choose two binary dual vectors $x,y$ annihilating the displayed outer products, so $(x\cdot b_j)(y\cdot c_j)=0$ for every $j$, with $x^TMy=1$. They give the same obstruction for every lift. Equivalently, contract the original tensor on the two remaining legs to obtain exactly $v$. These checks use the original tensors. They do not rely solely on the saved lift data.

Every rank-one correction $u\otimes w$ must satisfy $x\cdot u=y\cdot w=1$ for every such witness. Across the 18 initial presentations this leaves 29 candidate pairs to test by exact linear reduction. There are 28 solutions, matching all the old minimum lifts since each initial span has dimension 14. Building the witness sets also costs work. The candidate count alone does not compare runtimes with the old 294,912 mask evaluations.

For walk 24, axis 0, $v=264$, the 608 initial contractions leave $u\in\{1,193\}$ and $w\in\{8,328\}$ in nine-bit notation. The sole failed pair is $(193,328)$. In the whole reachable component **448** contractions survive, including $(x,y)=(1,8)$. That single coordinate alone excludes every zero residual across all 64 presentations and 384 directed moves.

### Changing presentation

The exact move set uses the [existing exchange](https://github.com/ognian-/strassen/blob/1f8c969/composition/twentyeight/double.py) on a pair sharing exactly one leg. With that leg written first, replace $b_i$ by $b_i+b_j$ and $c_j$ by $c_j+c_i$ in either ordered choice of the pair. Two copies of the cross term cancel. Pairs agreeing in two legs may merge along the remaining leg, and equal terms cancel. States are sorted multisets. No splits, arbitrary basis changes or larger identities are included.

For exchanges sharing an unprojected leg, the two affected generators of $W$ undergo an invertible elementary change. For an exchange sharing the projected leg, the new span lies in $W+\langle b_j\otimes c_i\rangle$. If this is the first such exchange and it allows an exact lift, that cross term must be a possible rank-one correction in the old span. In the 272 states reached by exchanges sharing unprojected legs, **none of 820** directed exits passes this test. Any zero-residual solution by exchanges alone would need at least two exchanges sharing the projected leg.

### Full traversal

The stronger test enumerates every reachable presentation in the stated move system. The first Python pass finishes 16 starts and stops at 100,001 discoveries in two. A second traversal in C++ completes all 18 and matches state, move, generator-pair and common-separator checks for the 16 controls.

| Quantity | Result |
| --- | ---: |
| Presentations summed over starting cases | 4,068,145 |
| Directed move attempts | 59,524,956 |
| Merge attempts included above | 88,422 |
| Starts admitting one linear separator for the entire reachable family | 12 |
| Presentations with zero residual | 0 |
| Presentations shortened to 13 terms | 159 |
| Those with a lift needing at most one extra term | 0 |

Counts use a fresh visited set per start. For the common-separator test take the span of **all** generator pairs seen in the family. Membership of $M$ in this larger span precludes any single separating linear functional. Six starts exhibit exactly this phenomenon even though $M$ is absent in every individual span. This is a concrete failure of pooling and a good test for the plane-transport and RDIC lines.

The two largest cases are walks 12 and 19 on axis 0. They visit 335,811 and 3,555,450 presentations respectively. The 27 and 132 shortened presentations get a separate test of all $2^{13}$ masks each. This step matters because a 13-term projection can still win with a nonzero residual. In an independent check `short.py` reconstructs each projection from the original tensor and uses the XLIV row reduction. All 159 have minimum residual rank **three**, so the shortened projections actually cost 16. The 27 cases from walk 12 share one full residual rank histogram and each has 55 minimizing lifts. The 132 from walk 19 give seven histograms with 42 through 73 minimizing lifts. Thus the best total over these moves and the specified lift is exactly 15 for each start, attained already at its input. There is no lower bound here for unrestricted tensor rank. A useful next experiment must leave this move system.

## 4. Transfers worth testing next

The following are proposed experiments, except for the displayed algebraic identities. I would keep the 52 standing lines of XLV and use the findings to sharpen the following assignments.

### Smooth geometry, Gamma, homogeneous coordinates and jets

In the satellite paper the successive margins used in the proof of Proposition 21.5 obey $\rho_{m+1}=\rho_m(1+C_9/(m+1))$ over the specified range. Direct multiplication gives
$$
 \frac{\rho_M}{\rho_1}
 =\frac{\Gamma(M+1+C_9)}{\Gamma(2+C_9)\Gamma(M+1)}.
$$
This gives an exact normalization for repeated relative errors, growing polynomially for fixed $C_9$. For a transported nonnegative error with $e_{m+1}\le(1+C_9/(m+1))e_m+b_m$ it immediately yields
$$
 e_M/\rho_M\le e_1/\rho_1+\sum_{m=1}^{M-1}b_m/\rho_{m+1}.
$$
This is a way to test stability across different chain lengths. It gives no convergence without bounds on the injections and a comparison with the physical scale. In the Pascal experiment keep three independent measurements, the angular change, the radial change in $\operatorname{arsinh}\sqrt{s}$ and the Gamma mass ratio in XLIV. Compare a true hyperbolic isometry with equal-mass motions that change angle. Transport the marked half-planes too. An isometry preserves the cut integral, while the restricted lattice and the set of allowable auxiliary sites may change.

For jets, estimate the actual transport matrices on each signed cell before using any scalar product bound. At a wall report the change of active labels and the price jump separately. The earlier poly_complex note `theory145-harmonic-energy-response.md`, Claim 145.125, provides a useful control. Along its harmonic arc the tension vanishes throughout while $E'(s)=56+16s$. A vanishing stationarity diagnostic can coexist with a strictly changing measured energy.

### Work2, based loops, discrete transport and Collatz

Keep a base point, the object isolated by a loop and the allowed changes of chart. For the [based corrections](https://github.com/ognian-/strassen/blob/1f8c969/composition/campaign44_proofs.md#based-corrections) start with a shared stem, transport the height-zero reading and compare the based word, free conjugacy class and degree-four expansion. A common stem conjugates a loop and preserves its free class. Separate stems between factors need not cancel. A concrete test is to compare the least cost of a path separating the same marked pair before and after a chart change. A free loop statistic alone can forget the location of that pair.

On a unit-valuation run of the [two Collatz maps](https://github.com/ognian-/strassen/blob/1f8c969/composition/campaign44_geometry.md), $T_s(z)+s=(3/2)(z+s)$ for $s=\pm1$. Thus $\log|z+s|$ advances by the same increment. At valuation $a$ the exact replacement is
$$
 T_s(z)+s=\frac{3(z+s)+(2^a-2)s}{2^a}.
$$
Record the additive term and elapsed steps at every exit. The minus fixed point at one lies outside the logarithmic chart. Keep first-hit termination separate. Prefix cylinders are nested for a fixed word, but the tested sets for successively shifted clocks need not be nested. Try the record argument only after proving inclusion and checking that the separating statistic survives a carry. There is no established planar crossing or Collatz convergence result from this analogy.

### Walsh, gadget composition, rigidity and phylogeny

For each required correction or pair of trees to distinguish, form the set of physical generators that can touch it. Price one stored generator once, even if it helps many targets. For tolerance of one unavailable question, every tree pair must differ on at least two distinct installed questions, which is also sufficient for pairwise identification after any one erasure. Optimize the weighted bound from the first section, then produce an actual joint bank. Apply the same accounting to forced graph edges. For signed Walsh rectangles and multiplication boxes, verify the integer coefficient at every cell after the support problem. A compulsory visit does not determine sign or magnitude. XLIV's one-cell Walsh correction of magnitude four is the control.

### RDIC, Fox, EML and metasearch

* **RDIC and plane transport.** For the six tensor families with no common separator, minimize the number of linear tests covering all presentations. Compare fixed tests, a test chosen after revealing the incoming class, and the cost of generating that class. On the seven RDIC graphs regenerate the affected children whenever the predecessor colouring changes.
* **Fox.** Reprice the bank on both counterexample points. To certify a proposed optimum, separate a continuous upper bound on competitors from the lower guarantee of one named purchase over the full square. Subdivide only boxes whose interval bounds still overlap. An adversarial point can reject a candidate, while samples alone cannot prove feasibility throughout a box.
* **EML and compiler.** Trace the spurious prefix switch in fresh row 19. Add the identity of a consumer, or one final-read flag, only across the failing interval. Test immediate reuse and latch lifetimes under the same edits. Freeze the resulting rule before exposing programs from the other parents.
* **Metasearch and clock policies.** Charge a failed branch once at its first decisive test. If a probe is shared, charge the actual physical group once. Maintain the best feasible replay and the maximum certified lower bound. Stop a branch when its bound rules out the required improvement, retaining ties if openings or another secondary price still matter. Include the cost of creating each bound and test against immediate exact search on a fresh family.

## Priority for XLV

First independently review the origin theorem and try to break the separation proof under the exact price assumptions. Next expand the third-edit programs to all parents, retain the failure of row 19, and test whether any new program closes the one-unit gap for a common order. For tensor work, keep the 18 traversals as controls. Try a genuinely new move, for example one temporary split followed by recompression, initially on the 64-state case. Require the original tensor and full lift price on every claimed gain. Across the other lines the most informative quantity is often the difference between the cheapest separate certificates and the cheapest common implementation.
