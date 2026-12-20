# Four arithmetic arguments and what we can give back

20 December 2026 · [Campaign XXII scope](campaign22_plan.md) · [Finite results and proofs](campaign22_pilot.md) · [Line history](frontier.md)

**Start with the cost of making several tests work on one object.** In the Tate argument that cost is communication through small blocks. In the finiteness argument it is the growth permitted to a family of flags. In the elliptic Riemann hypothesis paper it is the degree of one kernel seen from two projections. The rank paper additionally has to recover individual geometric witnesses. These give four different tests for our own claims about compression.

## What was released

I used the [December 19 release](https://github.com/openai/math/pull/10) at [merge 25d68c0](https://github.com/openai/math/commit/25d68c071b4859f800ddbe07a3d51f37830104d2), merged 20 December at 01:19 UTC. I read the four papers selectively, including their proof outlines and the technical passages cited below. I checked the [family 386 formalization guide and its stated boundaries](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/docs/386.md). The last column reports OpenAI's scope. I did not rebuild Lean or independently referee the 2,569 pages.

| Manuscript | Claim in the paper | What the release reports in Lean |
|---|---|---|
| [Divisors in positive characteristic][T] §§1, 13–14 | For smooth proper varieties over finitely generated fields of characteristic $p>0$, divisor classes surject onto the degree-two Galois invariants with twist one over $\mathbb Q_\ell$, $\ell\ne p$. Integral surjectivity over finite fields. | Smooth projective schemes of dimension at most two over finite fields, both $\mathbb Q_\ell$ and $\mathbb Z_\ell$. |
| [Same paper][T], Theorem 1.2 | For abelian varieties over global function fields, finite $\text{Ш}$ including the characteristic-primary part, rank equality and the full leading coefficient. | All three statements for that domain. |
| [BSD rank][B], Theorems 1.1–1.3 | Every elliptic curve over $\mathbb Q$ has rank equal to the order at $s=1$. The general leading coefficient over $\mathbb Q$ remains open in this release. | Rank equality over $\mathbb Q$. Keep the earlier low-corank formula in [family 002](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/overview.tex#L80) separate. |
| [Finiteness][S], Theorem 1.1 | Finite Tate–Shafarevich group for every abelian variety over a number field. | Finiteness and equality of each primary Selmer corank with Mordell–Weil rank. |
| [Elliptic RH][R], Theorems 1.1 and 1.3 | For $E/\mathbb Q$, zeros of the completed symmetric power of order $m\ge1$ lie on $\Re s=(m+1)/2$ in arithmetic normalization. | $m=1$ as part of the rank work. The higher symmetric powers are outside the reported formalization. |

Here $\text{Ш}$ denotes the Tate–Shafarevich group. There are two routes to a BSD conclusion. The surface argument feeds the function-field formula. The rational rank argument uses the elliptic analytic estimates and a packing result from the finiteness paper. Number-field finiteness alone supplies neither a central order calculation nor a leading coefficient.

## 1. A rank test that would communicate too much

[Divisors][T], pp. 2–17, Lemma 5.5, Theorems 5.1 and 2.7, Corollary 2.14, §§7–13.

1. An invariant class outside the divisor span gives, through Kummer reduction, Brauer classes of increasing order. After geometric transfer a multiple labels a message. The difference between the true label and a guess has trivial class for a correct guess. The quotient by the bounded kernel is important.
2. On two thickened branches the gluing conditions see even the mixed jet on their intersection. Simultaneous nonzero sections of opposite nontrivial twists would produce a rank-one twisted object. This obstruction lowers a section count. In a complex it is the **next** differential whose rank drops after controlling the first cohomology. The construction extracts a near-full versus deficient square rank test.
3. At the other end of a pencil the Hermitian surface has algebraic classes. Specialization, interpolation and rounding give a short common list of small blocks. A tuple uses one change of basis and a small joint error on its input. Separate normal forms of each letter would lose this condition.
4. In a finite plane, lines through one point supply disjoint reconstructions within one comparison. Tensoring multiplies rank fractions. Weight the possible shifts by the comparisons. The correct product can be completed to an invertible map. Local Fourier changes and three shears turn approximate addition into approximate exchange. Control the ordered product even though different points reuse storage.
5. The contradiction survives small relative rank errors and Zariski closure. For $m=\log_2 N$, the transverse displacement in Lemma 2.12 gives the exchanged wires an excess of 4. Boundedly many small block operations have excess $o(1)$. Routing the low-rank error through the middle third saves a logarithmic rank deficit. Lemma 2.21 bounds the cost of the sum in closure by the larger cost plus $2+o(1)$ in this placement. Take tensor powers at fixed layout first. A dimension count after fixing a single input would fail under these errors.

In the quantitative form, with quotient size $q_0$, plane order $s$, $h$ rows, $a=\lfloor(s+1)/h\rfloor$, common approximation error $\eta$, correct corank fraction $f$ and wrong rank fraction at most $1-\delta$, the error ledger is
$$
s^4\eta+s^2af+s^2q_0(1-\delta)^a .
$$
Under the paper's size and wiring hypotheses, making this tend to zero while template counts and dimensions are $q_0^{o(1)}$ is impossible. The corollary allows arbitrary finite workspace. Its two matched products share a decomposition so inversion can be controlled through closure. This is a linear network lower bound with a specified model. An operation count for an arbitrary program is a different quantity.

**Into our work.** For [directions](campaign21_math.md), [lift edges](campaign21.md) and [moving Walsh requests](campaign7_walsh.md), record joint kernels in a common coordinate system, the list of templates, their dimensions and workspace, and whether repetition uses fresh inputs. Charge the inverse or decoder separately. A wire integral at seven, a field-linear block operation and a closure limit have different admissible maps.

### Return lemma on the error term for wrong guesses

This is a deduction about the aggregation step on pp. 11–14. It can use actual coincidences of failures that a worst-case estimate discards. Assume the paper's controlled comparisons have already been constructed. On the summand of first message $x$, let $P_{vj}$ act on the auxiliary space $V$ and trivially on the second message. Use chronological order $v=1,\ldots,k$. Put
$$
 C_v=P_{v,x_v},\qquad D_0=I,\qquad D_v=C_vD_{v-1},\qquad
 e_x=\frac{\operatorname{rank}\operatorname{stack}_{v,j\ne x_v}(P_{vj}D_{v-1})}{\dim V}.
$$
For either product $\Phi$ (unshifted) or $\Psi$ (shifted), replacing all sums by their correct terms has relative rank error at most the mean of $e_x$ over equal-size message summands.

**Proof.** On the kernel of that stack, tensored with the entire second message, only the correct term survives the first stage. Inductively the current auxiliary input at $v$ is $D_{v-1}$ of the initial input. Every wrong term kills it. Shifts commute with these auxiliary actions. Both full products agree with their respective correct products there. Sum codimensions over the direct sum in $x$. This argument works for noncommuting stages. Stacking the raw errors without the prefixes would test them on the wrong inputs. For example, a correct first stage swapping two basis vectors moves a second-stage error supported on the first coordinate back to the second coordinate. □

The bound is at most the old sum of wrong fractions, capped at one, on each summand. With identity correct terms and $k$ identical wrong projections of rank one in dimension $k$, it gives $1/k$ where summing gives one. Thus in the same asymptotic construction it suffices that the mean stack fraction and the mean final correct corank fraction tend to zero, retaining the template, size, closure and approximation hypotheses. The geometric comparison still has to produce those estimates. This refines a sufficient criterion. It gives no improved geometric constants by itself.

**Back into the paper's setting.** On a finite family of possible reductions, compute the stack on actual inputs and retain its row basis with addresses. [RDIC and the pilot](campaign22_pilot.md) give exact tests for when a proof survives deletion. They suggest trying the stack before counting all wrong guesses separately. A basis preserving the present kernel may need replacement after a deletion.

### A finite check where the new bound is sharp

Take the [ten-loop example](campaign22_pilot.md). Exactly eight of its 64 futures distinguish masks 9 and 17. Let $P$ be the diagonal projector on those eight addresses over $\mathbb F_5$. Fix a zero first message of two bits and let $S_1,S_2$ flip the corresponding bits of the second message. The two correct maps are $C,I$ and the wrong maps $CP,P$. Compare $C=I$ to the permutation $C$ toggling the second bit by XOR with the integer 2. Thus the product with shifts is
$$
 (I\otimes I+P\otimes S_2)(C\otimes I+CP\otimes S_1).
$$
Omit the shifts for the other product. Both raw wrong maps have the same kernel in either experiment. The sum of their rank fractions is $1/4$. The pulled-back support is the union of the eight addresses and their preimage under $C$. Its fraction is $1/8$ with identity and $1/4$ with the toggle. Both are attained by the actual errors of **both** products. For one bad stage the shifted error on the four-dimensional message space is a permutation, for two it is the all-ones matrix minus the identity, invertible over this field. The unshifted errors are respectively $I$ and $3I$. The [test](../test_frontier_pilot.py) independently enumerates the images of every small error block. Thus the raw common kernel can be too optimistic and summing individual ranks can be too pessimistic, on the same digit data. This fixture isolates the aggregation step.

## 2. A small increment for one difference versus a large increment for every difference

[Finiteness][S], §§1.3–1.4, 3–4, 8–14 and 21–30, especially Definitions 1.5–1.6 and Theorems 4.2, 4.4 and 21.3.

Finite descent controls every fixed torsion level. The missing uniform statement is a bound on orders. Encode many multiples of a hypothetical high-order class as rows of local readings. A pair can agree at each place with the identity of the pair changing from place to place. The proof needs one difference after combining the places.

Two flags give a score pairing by normalized intersections of their cuts. Three lines in a plane already show why pair laws cannot always be put on one probability space. A common mean construction combines the local conditions through filtrations on sections. For the difference $e$, keep its mean flag $Z_e$ fixed while revealing a digit $b$ with $r$ choices. The gain satisfies
$$
2\delta_e=\log r+d(Z_e,F[x,z])^2-d(Z_e,F[x,z,b])^2 .
$$
The packing theorem needs exponential moments of joins across independent copies and normalization at a common root. Separation by itself is insufficient. The finite-scale version supplies a close pair. Translation and a four-point bound turn it into some nonzero difference with $|\delta_e|\le P^{-4}$. Two chosen reductions and repeated translations yield $\delta_e\ge c/P$ for every nonzero difference for the same mean. Independent digit blocks amplify the gain linearly while the displacement cost grows only as a square root. The order of choosing block count, truncation and scale matters.

**Into our work.** Pair marked parity subspaces at equal depths by actual intersections. Check the joint lift separately from intersecting the projected parity sets. For unequal overlap fibres, ask for a single pair minimizing the weighted displacement before choosing a chart. For clocks distinguish a shared scale from independent draws. An unweighted average of dimensions cannot stand in for the mean construction.

**Return.** The [deletion experiment](campaign22_pilot.md) supplies a finite test for how many labelled observations are needed before two indistinguishable histories separate. Compare the best pair before and after each reveal, then retain one pair across all places. The [minimum edge formula](campaign22_pilot.md) gives an exact small-instance benchmark for the special case of coordinate flags. No general packing constant follows from that case.

## 3. Recovering a signed correlation from positive restrictions

[Elliptic RH][R], pp. 7–15, Chapters 2–5 and 9–12, especially Theorems 9.1, 10.19, 11.17 and 1.10.

The analogy with intersecting graphs over a finite field is made through restriction data. A band has a log-frequency $t$ and a phase $\gamma$. At a fixed evaluation a shift by $j\log p$ multiplies the phase by $h_p^j$. Replacing successive powers by unrelated elements of the same trace can change a product trace. Simultaneous adelic approximation preserves a family of intersections. Completion in relative rank alone would allow a small component of huge slope to change the degree.

For a positive thickness profile $P$, let $\mu,\nu$ be mass and comass and $K_w(P)$ the common kernel at width $w$. Reversing the profile interchanges the first two degrees. Counting the same space of sections in both projection orders bounds the cost from below by $(w-\mu)\nu$. A local calculation on the combined restrictions bounds it above by $w\nu+\sum_I\xi(P_I)-R(P)$. Comparing cancels the nuisance width. One must handle a condition shared by three or more bands in the joint calculation.

To see the trace sign, place mean-zero tests $u,v$ on disjoint short intervals using positive thicknesses proportional to $2+u$ and $2\pm v$. The scalar part is controlled separately. Two one-sided inequalities $A\pm B\le C$ give $|B|\le C-A$. Summing the appropriate coordinate correlations recovers the normalized prime-power trace. The analytic passage uses uniformity in the separation of the intervals. The symmetric-power argument also treats a trivial component in the CM case when $4\mid m$. For the elliptic case a normalized long wave recovers the central order from its energy with an $O_E(1/L)$ correction.

**Into our work.** For any nonempty Boolean mode $T$, $\chi_T(S)=(-1)^{|S\cap T|}$, both $2+\chi_T$ and $2-\chi_T$ are positive with identical total weight. Their difference against a table, divided by two, measures its signed Walsh coefficient. For a cost $C(x,y)$ bilinear in two profiles the four-corner difference of $C(2\pm u,2\pm v)$, divided by four, recovers $C(u,v)$. If a planner reoptimizes at each corner it can switch witnesses and lose bilinearity. Freeze the witness first and separately measure the switching error.

**Return.** The [16-chart example](campaign22_pilot.md) gives a finite exact stress test for a proposed discretization of band correlations. Collapsing coordinates by degree loses the third-order signal even with all order totals. Test real reversal, repeated powers of one transport, shared intersections and both signs before estimating tails. This is a counterexample to a simplification of our finite observations. It leaves the manuscript's actual estimates intact.

## 4. Recovering a witness from an order of vanishing

[BSD rank][B], §§1.3, 2–3, 7–10, 12, 14–15. The two inequalities each have a substantial construction.

* **Points to vanishing.** Translate flags in independent height directions. A single set of velocity laws must work before the subdivisions and auxiliary choices are selected. The lower bound for the score $Q$ holds uniformly. On averaging, the common quotient contributes $(\log p)p^{-j/2}$ and the correlation of translated flag velocities contributes $p^{-j/2}A(p^j)$. Overlap of intervals produces the triangle $(L-j\log p)_+$. The mean tends to the analytic rank. This bounds the number of independent points from above.
* **Vanishing to points.** Vary coupled vanishing conditions while holding the marginal degrees fixed. Their response recovers inner products on common spaces. A mean Gram matrix can be full rank when every sample has rank one. Lemma 10.80 controls the second moment to realize all $4r$ real directions at once. Commuting quaternion actions isolate $r$ compatible directions. A finite-scale packing argument from [Finiteness][S] gives simultaneous near-returns. Local slope gains force a kernel supported at a point. Independence of small jets at two different points gives uniqueness. Further local tests and a separate height argument establish rationality and independence.

**Into our work.** Freeze marginal charges or wire prices while varying coupling. For a sample design $X$, report the ranks of individual $X$, the rank of the pooled stack and the best rank on a *single* legal host. For a positive semidefinite Gram matrix $G$ use $\operatorname{rank}G\ge(\operatorname{tr}G)^2/\operatorname{tr}(G^2)$ when $G\ne0$, by Cauchy–Schwarz. This witness bound uses one realization. Minors and explicit reconstruction remain decisive. A modular rank lower bound and a rational upper bound must refer to the same columns.

**Return.** Use the [Jones charge kernels](campaign21.md), the signed compiler's common-choice constraints and [marked jets](../poly_complex_atg_global.md) to produce small fixtures with identical scalar data and incompatible inverse images. For a bounded collection of candidate supports $P$, attach the subspace $V_P$ of observable functionals. Every nonzero reading in their union identifies a unique support exactly when $V_P\cap V_Q=0$ for every distinct pair. Test intersections **after** the proposed projection. This is a finite audit of a jet-recognition step. It has no implication about existence or rationality of arithmetic points.

## Two checks on the direction of transfer

* **Where a determinant enters.** In [the function-field argument][T] §§13.1–13.5, passing to a Jacobian relates surface divisors and finiteness. The leading coefficient calculation additionally tracks a Frobenius polynomial, local factors, torsion, the height determinant and a characteristic-primary correction. The regulator uses natural-logarithm heights. For our integral examples, independently report free rank, determinant on the free quotient, labelled finite-index corrections and the normalization of log weights. A rank calculation cannot recover these by itself.
* **What we can return now.** The stack lemma is a direct refinement of an intermediate linear estimate. The minimum edge formula, labelled harmonic counterexample and shared-clock separation are proved for our finite models. Applying them to a manuscript's geometric inputs would require actual identifications of its filters, maps and error metric. We have no improved arithmetic theorem or independent validation of a conjecture here.

### Source fingerprints

These are the four PDFs at the merge above, in the order of the links below. The files are public and have not been copied into this repository.

| Paper | Pages | SHA-256 |
|---|---:|---|
| [BSD rank][B] | 896 | `3f159abc3488649cae83cd96397c596d8ed66684a8a33dc85411d2880c05e465` |
| [Finiteness][S] | 606 | `37b8295c9791446bcef53fa201846a115a2c92cab465f51270330e49e1c9a8ee` |
| [Elliptic RH][R] | 988 | `295c550cb8050dfc14c0258b193fe875fe3b8213bd3c93cbdebc8d090cd56b6d` |
| [Divisors][T] | 79 | `554975cf84b7c4b76d1f65b3b6efff0ea379d4cdd36c28679829feac8d5cc831` |

[B]: https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf
[S]: https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/Finiteness-of-Tate-Shafarevich-groups-of-abelian-varieties-over-number-fields-December-19-2026/paper.pdf
[R]: https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/The-Riemann-hypothesis-for-elliptic-curves-over-Q-and-their-symmetric-powers-December-19-2026/paper.pdf
[T]: https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/The-Tate-conjecture-for-divisors-in-positive-characteristic-December-19-2026/paper.pdf
