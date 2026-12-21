# Campaign XXX · Proofs and finite certificates

[Register](campaign30.md) · [Attachment theorem](campaign30_joins.md) · [Domains and reproduction](thirty/protocol.md)

## Two errors with eight extra Fox readings

**Result for the fixed 18-reading bank.** Exactly **eight** additional unit readings suffice to correct two arbitrary substitutions. There are exactly two minimum multisets. Read each of

\[
 M_{11},\,M_{13},\,M_{14},\,M_{22},\,M_{33},\,M_{44},\,M_{45}
\]

once and repeat either $M_{11}$ or $M_{44}$. The statement concerns recovering the product in the [XXVIII model](campaign28_math.md#fox-h). Its marked factor is nonzero and nonnegative in one of three specified three-dimensional subspaces of $\mathbb R^6$. The other factor is unrestricted. A coordinate is the coefficient of a commutative quadratic, so off-diagonal entries include both cross terms. No claim here concerns redesigning the original bank or allowing general new linear combinations.

### Necessity

In the substitution model any two different products must disagree in at least five readings, counting copies separately. Otherwise a received word can take up to two differing entries from each. Conversely distance five suffices by disjoint radius-two balls.

For plane pair 0 and 1 decompose a positive multiple of a unit vector as $t u+h w$, where $u,w$ lie in the respective planes, are strictly positive in physical coordinates and $t,h\in\{-1,1\}$. For any partner $v$,

\[
 u(tv+Cw)-w(-hv+Cu)=(tu+hw)v.
\]

For sufficiently large $C$ both new partners are strictly positive too. The [exact projections](thirty/cones.py) and [integer witnesses](../artifacts/campaign30/repairs.json) implement this calculation. The archive uses zero-based reading indices and one-based matrix subscripts below.

| Only changed coefficient | Changed original readings |
|---|---|
| $M_{11}$ | 0, 1, 8, 9 |
| $M_{13}$ | 0, 2, 8, 10 |
| $M_{14}$ | 0, 3, 8, 11 |
| $M_{22}$ | 0, 1, 8, 9 |
| $M_{33}$ | 2, 4, 10, 12 |
| $M_{44}$ | 0, 1, 8, 9 |
| $M_{45}$ | 0, 3, 8, 11 |

Every listed coordinate must therefore occur. The older positive difference $e_4^2-8e_1^2$ changes only original rows 0 and 1. Its [conjugate factors](../artifacts/campaign28/fox.json) are reconstructed in [repairs](thirty/repairs.py). At least three of the new readings together must see it. This forces the eighth reading and leaves exactly the stated possibilities. In particular the $M_{22}$ collision alone rejects both mixed triples proposed in XXIX.

### Sufficiency

Delete any four readings. Restrict the remaining old rows to coordinates without a surviving direct reading. A full-column minor modulo 1009 proves injectivity in characteristic zero. In every deficient case the modular rank is exactly one short. A nonzero integer null vector then proves the actual kernel is that line. The [puncture archive](../artifacts/campaign30/separation.json) stores a pointer to a primitive vector for each exception. Across both banks there are 47 distinct lines.

| Repeated coordinate | Four-deletion sets | Full rank | One-dimensional kernel |
|---|---:|---:|---:|
| $M_{44}$ | 14,950 | 14,588 | 362 |
| $M_{11}$ | 14,950 | 14,605 | 345 |

For every pair of planes $H_i,H_j$, use the inverse of their concatenated basis to project onto each summand along the other. Apply the induced symmetric square to the candidate difference $Q$. In matrices this is $P M P^T$ for the matrix $M$ with twice the diagonal coefficients and the off-diagonal coefficients unchanged. In a collision $Q=uv-wz$ with $u\in H_i,w\in H_j$, the first projection must be $u(P_i v)$ and the second $-w(P_j z)$. Both projected forms are nonzero in every test. Thus two marked factors in the same plane are already excluded by projecting away from it.

For different planes each projected form must split over the reals with one factor lifting into the closed physical cone. Of the 141 line and plane-pair combinations, 129 have rank three on both sides. Nine more have a definite binary restriction on both sides, witnessed by a positive principal determinant of size two. A product of real linear forms has rank at most two and cannot be definite on a plane. The last three come from $e_5^2$. Both projected squares have a unique possible projective factor, and its lift has both signs. This excludes every remaining direction even on the boundary. All arguments concern exact separation, with no numerical tolerance.

[Verifier](thirty/separation.py) · [Second calculation](../test_composition30.py) on the full surviving matrices modulo 1,000,003 and rational evaluation of the projected quadratics by polarization.

**What remains of the three-row diagnostics.** The [complementary minors](thirty/fox.py) screen 14,076 plane and deletion combinations on 20 distinct row types. They give 13,533 full polynomial spans. For 144 of the other 543 cases the missing positive diagonal combination gives two distinct conjugate nonreal projective points. The rank 439 certificate and the [XXVIII interpolation argument](campaign28_math.md#exhaustion-over-the-closed-cones) exclude all other points. Six cases have literal positive witnesses. The remaining 393 indices in [cones](../artifacts/campaign30/cones.json) are unclassified individually. One collision already defeats a proposed decoder. None of those unresolved classifications enters the proof for eight additions.

## Simultaneous factor ranks on the binary cube

Use the [seven-pattern problem](campaign28_extraction.md#a-rank-bound-for-seven-nonzero-patterns). **A rank-four sum requires at least twelve slots.** The previous 69 cuts left 13 multiplicity patterns with eleven slots. Here is a finite submodularity certificate eliminating all of them.

Project the two factor spaces generically to dimension four, preserving rank of the total and nonvanishing of every factor. Such maps exist over the rationals or reals by simultaneous avoidance of finitely many proper polynomial zero sets. For a subset $A$ of the actual slots, let $\rho(A)$ be the sum of the two column ranks. It is submodular, increases by at most two on adding one slot and is bounded above by eight. Use every integer direction $d\in[-3,3]^3$.

* On the slots $S$ where $d\cdot v\ne0$, the weighted sum is zero. Thus $\rho(S)\le |S|$ by the rank inequality for a product with an invertible diagonal between the two matrices. Each column on either side belongs to the span of the others there, by contracting with a functional nonzero on its partner. Hence $\rho(S-i)=\rho(S)$.
* On the complement of the slots where $d\cdot v=c$ for $c=1,2,3$, the weights $1-d\cdot v/c$ still give the full target. Both ranks there are four.
* For every elementary square $A,B,X=A\cup B,Y=A\cap B$, use $\rho(A)+\rho(B)\ge\rho(X)+\rho(Y)$. Raise each left lower bound using the other upper bound and lower each right upper bound using the other lower bound. Stop when a right lower sum exceeds the left upper sum.

[All 13 contradictions](../artifacts/campaign30/ranks.json) occur by sweep three on 2,048 subsets. For instance on the first pattern the square with decimal masks 1671, 1678, 1679, 1670 needs at least 16 against at most 14. [The same verifier](thirty/ranks.py) stabilizes without contradiction on the unique rank-five pattern of fourteen slots. No rank-five realization follows. The four-copy CZ interval remains **44–56**.

The [ordered mixed-section bound](campaign29_audit.md) also survives one zero at an interior position of either *remote* tail. The ten remote coordinates enter only by one-sided upper bounds and nonnegative coefficients. Replace the zero by a positive quantity tending to zero within the envelope. Equivalently a strict violating sign at the limit would persist nearby. Keep the central ratio chain positive. A zero in that chain is outside this argument.

## Obligations at different times in one table

Use the [XXIX static machine](campaign29_geometry.md#carrying-the-whole-image-through-a-refill) for the repeated bit $b$ followed by two arbitrary insertions. Number positions by insertions already made. A state may be visited at several positions. The initial cover without an image containing both 391 and 422 already costs the old upper bound on each open bit. Otherwise the pair occurs together at position two by determinism.

Reserve one position-two visit for each element of

\[
 U=(390,391,398,399,406,407,414,422,423,430,454,462,470,486).
\]

All have bit $b$. Only 391 and 422 can share under two remaining insertions, so at least 13 different states are reserved. The forced pair has position-three images $P=(407,438)$ and $Q=(486,455)$ under 16 and 64 respectively. Testing the present and all next answers, only 407 in $U$ can share with $P$ and only 486 with $Q$. If either image shares its reserved state, follow insertion 8. The successor must hold the two position-four images and the position-three image of the reserved visit. This new obligation cannot share with any reserved visit. If the image did not share a reserved state, keep its original obligation. In all four choices the two extra obligations are incompatible. Thus 15 states have been claimed.

An initial mask sharing one of these states must agree now and on every common continuation. [The verifier](thirty/fold.py) uses the current and next $b$ tests to grant a generous set of such masks. Cover all remaining masks exactly by the original admissible pullback groups, using recursion on the first uncovered mask. This allows different initial covers and destinations. [The four branches per bit](../artifacts/campaign30/fold.json) give **315 exactly for 128**, **315–316 for 4** and **308–310 for 2 and 256**. The five earlier exact widths stand. A machine for all repeated letters with a public bit therefore needs 315–316 states.

### RDIC with three credits

At a fixed observation, ordinary cost for the least remaining credit is the highest minimum. If every pair of histories can share an ordinary policy, every balance covers that minimum, by comparing with a history of least credit. Its optimal policy thus works for the whole family. A common forced question and reply produces one image per legal history. If the image contains an incompatible pair, lifting those two preimages certifies an incompatible pair before the question. Conversely if all pairs pass, apply induction on decreasing support to the whole legal image. Terminal answers are common at a fixed observation.

This proves pair sufficiency for **compatibility with unrestricted future states** under these rules. With a fixed collection of destination states one must additionally route the entire image. The [three-credit construction](thirty/rdic.py) adds same-observation singletons to the incoming packets, joins packets with an incompatible union, and two-colors the graph at each split. A state is the union within a color. A history may belong to both. The 85 physical splits and 72 sorted-role splits attain the pair lower bounds. Of those, 37 in each model need a future question to show a conflict. The independent replay checks 333,159 and 289,822 legal state-question pairs. This measures a policy with an optimal ordinary continuation, without claiming that every tied decision has the same spelling.

## Owners and observable coordinates

**EML.** Keep the barriers between updates, the live input bank and independent owner, and the final close. At the final update let $d$ be the change and $J$ the held intersection used by the close. Form $g=\mathrm{gate}(d,1)$ and $z=\mathrm{gate}(d,g)$. On writing $z$ before releasing operands the 16 inputs, constant, $J,d,g,z$ occupy 21 slots. From each of 15 pre-update outputs there is a separate chain to its final output. Each final output requires the common descendant of $z$ used by this update. At least one value per chain must therefore be live at this cut, however the internal gates are interleaved. The chains and bank are disjoint. The owner adds one, giving **37**. [Literal paths and matching schedules](../artifacts/campaign30/eml.json) verify all 24 cases. Saving 27 gates at peak 36 would require a graph or storage-rule change.

**Compiler.** Reverse the signed linear plans from the product slots, restoring each orientation on the corresponding adjoint. Accumulate all six boundary adjoints and the extra one before reversing the first block. The archive records the creation, cut, last read, ordinary peak and reloads at capacity 16. The [verifier](thirty/schedules.py) checks full bilinear coefficients, the original addition count and the live interval on each program. Among 52,992 weighted ties there are 50,688 at peak 23 and 2,304 at peak 25. These are attained schedules. Global peak optimality is open.

**Weighted loops.** On the probability simplex $\sum_i dX_i=0$. Each row of the signed area matrix of a closed polygon sums to zero, since the surviving term is a constant times $\oint dX_i$. Losing one axis therefore leaves each private area accessible by the negative sum of the other entries in its surviving row, with the appropriate orientation. Apply this functional to each pair of tensor slots in the [degree-four commutator](campaign29_geometry.md#what-survives-when-signed-area-vanishes). It reads the same nonzero product of private areas. This uses all the other axes and preserves the 14 generators and 91 commutators after either registered contraction. It assumes erasure **after** normalization. Removing the mass and normalizing again would change the problem.

**Clock face.** The [rank-three missing form](campaign28_math.md#when-a-rank-loss-gives-a-positive-ambiguity) is supported on the zero-mark hyperplane. A nonzero product difference proportional to it forces all four factors into that hyperplane. Give the third independent ray mark $\epsilon>0$ and leave the first two at zero. With nonnegative coefficients every zero-mark factor is now in their two-dimensional span, insufficient for rank three. Thus the positive collision disappears for **every** positive mark, with fixed measurements and other rays as before. For a separate quantitative check, keep $x,z$ fixed and perturb $y$ to $y+\epsilon W$. The residual $Q=a x^2+bxy+cxz+d y^2+eyz+fz^2$ acquires coefficient $2d\epsilon$ at $yW$. The [21 interval certificates](../artifacts/campaign30/cones.json) bound its absolute value below by twice the recorded minimum times $\epsilon$ in that scaling. This coefficient estimate is separate from the cone argument and gives no uniform noisy decoding guarantee.
