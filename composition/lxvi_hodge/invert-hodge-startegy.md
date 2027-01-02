# Inverting the Hodge search

**Handoff for the main thread · 2 January 2027 · Through Campaign LXV, commit 0499f3d8**

Read with [the first steering note](../lxii_hodge/steering.md), [the detection review](../lxii_hodge/README.md), [the LXV conclusions](../campaign65.md) and [the LXVI plan](../campaign66_plan.md). Retain the recurring studies and their outstanding questions. This note recommends a change in discovery priority within algebraic realization. The separate historical assignment called `hodge` remains independent.

## 1. Decision

**Start with a required nonzero action on cohomology. Work backwards to the families of algebraic sections capable of producing it.** For the first experiment, take a degree-two K3 surface of Picard rank one with real multiplication of degree seven. Seek one algebraic correspondence that acts nonscalarly on its transcendental cohomology. The degree-three case gives a higher-dimensional comparison.

The strategy of meeting ever stronger local numerical conditions has reached a clear limitation. LXV supplies the strongest evidence yet. Two moving K3 surfaces can be genuinely identified, with a matching period map to every order, while the proposed incidence divisor carries **zero** projected correspondence. We now need a positive test on the image of the section itself.

The immediate deliverable should be a calculation with three separate outputs.

1. Which marked Hodge maps can persist through the allowed deformations?
2. Which local relations lift to divisor classes on a resolution?
3. Which of those lifts have nonzero action after the known ambient and scalar classes are removed?

Sections 4–6 propose an intersection calculation, a pair of matched controls and a way to use the result in reverse. They are deductions for review, additional to the campaign record. No new campaign execution, proof-assistant verification or claim of priority is implied.

## 2. Evidence for the change of direction

| Experiment | What survived review | What it costs us to ignore the distinction |
|---|---|---|
| [LXI support theorem](../campaign61_invariant.md) and [finite derivatives](../campaign61_invariant_jets.md) | For $X=V(F)$ of dimension $2p$, a proposed section of degree $k\le d=\deg F$ is tested by the fixed part of the full smooth family $F+fg$. For $k<d$, $d\ge3$, $(p+1)(d-2)\ge d$, the local test suffices at finite depth. | Recognition still requires an equation. At $k=d$ a loop can reverse a class that passes all derivatives. For $k>d$ there are no such nonzero polynomial multipliers. |
| [Quartic sixfold](../campaign63_quartic.md) and [LXV update](../campaign65_quartic.md) | One hyperplane after the target is disclosed detects any nonzero marking among 1,107 primitive Hodge dimensions. Eleven hyperplanes chosen in advance suffice and are necessary. The generic carrying degree remains 5–11. The separate diagonal-quadric installation costs 9–11. | The detection idea succeeded. Counting further minimal lists on a known algebraic family cannot supply a general existence argument by itself. |
| [Mixed degree-33 test](../campaign65_product.md) and [complex control](../campaign65_product_grid.md) | A rational **equation** for a mixed rational witness requires degree at least 21. At degree 20 the first-order candidates are quadratic multiples of the same sextic in the cubes. Order two rejects them. Over complex coefficients the lower bound is 10, and the compulsory repeated-axis frequency leaves that endpoint open. | Rational Betti coefficients, a rational equation and a rationally defined representative are separate requirements. There is no construction at 21 here. |
| [Exceptional supports](../campaign61_single.md), [one-node families](../campaign64_scroll_deform.md) and [LXV multiplicity bound](../campaign65_scroll.md) | The least degree carrying some nonzero rational class confined to the exceptional summand is 34–51. A specified lift costs 51. Entire one-node families pass the available tube tests and have zero primitive image. In the stated ordinary isolated multiple-point setting, $\sum m_i<k$ rules out primitive support. | At degree $k$, nodes alone require at least $\lceil k/2\rceil$ of them. Equality is a new test, with no sufficiency result. Degree 38 is an observation price in the specified sparse experiments. |
| [LXII incidence](../campaign62_incidence.md), [LXIII nodes](../campaign63_nodes.md), [LXIV motion](../campaign64_motion.md) | The required local singularity lengths are at least 41 or 45 in the two real multiplication cases. The counts occur on actual moving pairs. The studied deformations can have scalar endomorphisms and no cross-map very generally. | A realizable singularity prescription can lie on the wrong Hodge locus. |
| [LXV matching periods](../campaign65_mirror.md) and [weighted conormal test](../campaign65_conormal.md) | The same 41 labels permit matching or broken periods. A regular 45-label germ even forces a geometric identification locally. Near the 78-contact Fermat pair, every exact stratum with at most 53 nodes has zero projected support. | A genuine correspondence between the surfaces can exist elsewhere on their product. That does not put its class on the chosen divisor. This is the strongest reason to change the search order. |

### How this relates to the general conjecture

For smooth projective $X$ of dimension $2p$, put
\[
 S_D=\ker\big(H^{2p}(X,\mathbb Q)\longrightarrow H^{2p}(X\setminus D,\mathbb Q)\big).
\]
Evaluation on the homology of a possibly singular divisor $i:D\hookrightarrow X$ and Poincaré duality on $X$ give
\[
 i^*\alpha\ne0 \quad\Longleftrightarrow\quad
 \exists\beta\in S_D\quad \int_X\alpha\smile\beta\ne0.
\]
For a rational Hodge input, polarizable Hodge splitting gives a rational Hodge witness. Detection allows other components in $\beta$. Exact support asks for $\alpha\in S_D$.

[Thomas](https://arxiv.org/abs/math/0212216) and [Saito's account of Totaro's observation, introduction and Theorems 1–2](https://arxiv.org/pdf/0806.1461#page=1) explain the inductive significance of a detecting singular member of a sufficiently ample system. To eliminate a residual primitive direction orthogonal to the known algebraic span, find a witness pairing nontrivially with it, lift through the resolution and use the lower-dimensional algebraicity step. In a fourfold the lift has type $(1,1)$, where Lefschetz applies. Higher dimensions still require induction. A universal existence argument for these sections is missing. In the projective case the [rational Hodge conjecture](https://www.claymath.org/millennium/hodge-conjecture/) remains open.

## 3. Invert the period constraint on a K3 square

Let $S$ be a projective complex K3 surface with $\operatorname{NS}(S)=\mathbb Z h$, $h^2=2$. Write $T=h^\perp\subset H^2(S,\mathbb Q)$, so $\dim T=21$. Assume $E=\operatorname{End}_{\rm Hdg}(T)$ is a totally real field of prime degree $d=7$ or $3$, self-adjoint for the cup product. Put $m=21/d$. The [LXI–LXII setting and references](../campaign62_incidence.md) describe the period families. For background on the endomorphism formulation see [Schlickewei, §2](https://arxiv.org/pdf/0907.2503#page=3).

**Why one nonscalar action would suffice on this square.** A rational algebraic correspondence inducing $b\in E\setminus\mathbb Q$ generates $E$ by compositions and rational linear combinations since $[E:\mathbb Q]$ is prime. Projecting to $T$ uses the diagonal, the point classes and the polarization product, all algebraic. Künneth and the cup pairing identify the remaining middle Hodge classes on $S\times S$ with $\operatorname{End}_{\rm Hdg}(T)$. The other degrees follow from divisors, hard Lefschetz and the extreme classes. This would give rational Hodge for the specified square. For an entire family, prove the hypotheses and existence on the intended base or supply a valid specialization argument. One example cannot be promoted to all real multiplication surfaces.

### Prescribe the variation first

Choose a marked nonscalar self-adjoint $b$ that is allowed by the lattice and the target. For a prescribed trace-zero $a\in E$ require $\operatorname{Tr}_T(ab)\ne0$ if the aim is direct detection of that particular $a$. If the aim is generation of the field, any nonscalar suffices.

Transport the two marked transcendental spaces independently near the identical pair. If a fixed correspondence $b$ and its adjoint stay Hodge, the two holomorphic period lines must satisfy
\[
 b\ell_1=\ell_2,\qquad b^\dagger\ell_2=\ell_1,\qquad b^\dagger b\ell_1=\ell_1
\]
as projective lines. Under the initial identification $b^\dagger b=b^2$. The field has odd prime degree, so $b^2$ generates it as well. The period is confined to the isotropic quadric in one eigenspace of dimension $m$. Under this marking $b$ acts there by a scalar, so the two period lines agree. The eigenspace condition is much stronger than agreement alone.

| $d$ | $m$ | Allowed period dimension $m-2$ | LXII minimum local length for first-degree incidence |
|---:|---:|---:|---:|
| 7 | 3 | 1 | 45 |
| 3 | 7 | 5 | 41 |

Start with the one-dimensional case. Specify the field action, polarization, embedding and eigenspace before fitting contacts. In a marked local chart track the full vector equations saying that $b\omega_1$ and $\omega_2$ are proportional, likewise for the adjoint, and that $\omega_1$ belongs to the prescribed eigenspace. Exterior products remove the arbitrary scale of each period vector. A mismatch in one Taylor coefficient rejects a proposed flat map. A finite list of matching coefficients needs a stopping theorem, a geometric identification or an exact differential identity to certify the whole germ.

For the first-degree incidence system, use the LXII bounds on the **whole** equisingular germ. Its dimension is at least $54-N$ before quotient by the eight simultaneous projective directions. At $N=48-m$ this leaves at least $m-2$ dimensions, equal to the period allowance after the vertical rank calculation. An actual supported nonscalar correspondence therefore forces a very restrictive local match. One handpicked analytic arc inside a larger incompatible germ is insufficient. A dependent differential can enlarge the tangent space without enlarging the reduced germ. Check obstructions and exact strata before drawing dimension conclusions.

## 4. Turn the measurement into a test of the desired action

The following is a proposed intersection test derived for this handoff. Audit it on the controls in §6 before using it as a campaign certificate.

Let $X=S\times S$, $h_i=p_i^*h$, $P_i=p_i^*[\mathrm{pt}]$, $L=h_1+h_2$. Write $\Delta$ for the diagonal. Products evaluated in top degree denote integrals. For a rational algebraic surface class $\beta$ on $X$ measure
\[
 a_1=\beta P_1,\quad a_2=\beta P_2,\quad c=\beta h_1h_2,\quad
 t=\beta\Delta,\quad s=\beta^2.
\]
Use the labelled identification of the two K3s when writing $\Delta$. For unequal surfaces no diagonal is supplied by matching coordinates alone.

The known ambient part of $\beta$ is $a_2 P_1+a_1 P_2+(c/4)h_1h_2$. Put
\[
 \Delta_T=\Delta-P_1-P_2-\tfrac12 h_1h_2 .
\]
Then $\Delta_T^2=21$, and $t-a_1-a_2-c/2$ is the pairing with $\Delta_T$. With the Picard-one assumptions of §3, a rational Hodge class has no mixed algebraic–transcendental terms. Its remaining part $u\in T\otimes T$ corresponds to the endomorphism $b_\beta$. Thus
\[
  u^2=s-2a_1a_2-c^2/4=\operatorname{Tr}_T(b_\beta^\dagger b_\beta),
  \qquad
  u\Delta_T=\operatorname{Tr}_T(b_\beta).
\]
The following number removes the best scalar component as well.
\[
 \boxed{\mathcal R(\beta)=
 21\big(s-2a_1a_2-c^2/4\big)-
       \big(t-a_1-a_2-c/2\big)^2 .}
\]
Indeed $\mathcal R(\beta)/21$ is the square of $u-(u\Delta_T/21)\Delta_T$. This is a primitive rational $(2,2)$ class for the product polarization. The Hodge–Riemann pairing is positive definite on this space. Equivalently, on the real multiplication field the expression is a positive multiple of the variance of the embeddings of $b_\beta$.

* Zero means the action on $T$ is scalar, including the zero map.
* A positive value proves a nonscalar action under the stated assumptions. If $\beta$ is given by an actual algebraic cycle this meets the generator objective of §3.
* A negative value signals a failed input assumption, normalization or computation.
* This test is invariant under adding known ambient and diagonal classes. It does not specify which trace-zero target pairs with the witness. Measure that separately or generate the field and solve for the target.

A required control is $\beta=\Delta$. Here $(a_1,a_2,c,t,s)=(1,1,2,24,24)$, so $\mathcal R=0$ despite a nonzero and invertible correspondence. Another is $\beta=h_1h_2$, which must also give zero.

## 5. From local ruling differences to that intersection test

### A. Apply the conormal rejection before chasing periods

In the [LXV conormal calculation](../campaign65_conormal.md) for a nodal first-degree incidence divisor on the product of two double planes, $J$ records variation of the incidence values under motion of the two sextics. Let $T_{\rm wt}$ concatenate the nine copies of $J$ weighted rowwise by $x_i y_j$. This $T_{\rm wt}$ is a matrix, distinct from the transcendental Hodge structure $T$. Then
\[
 \dim\operatorname{pr} S_D\le |\Sigma|-\operatorname{rank}T_{\rm wt}.
\]
Test $T_{\rm wt}$ even if $J$ has dependent rows. Full row rank closes that case. A left-kernel vector is a necessary lead. There is no established identification of that vector with a global divisor class.

The reduction at 457 gives independence through 53 on the specified neighbourhood of the 78-contact pair. A minimum relation modulo 457 at 54 has yet to lift. On an arbitrary smooth pair with at most 53 nodes the same study gives an upper bound of one on the projected dimension, together with necessary Jacobian-ideal tests on **both** branches. Do not globalize the local vanishing result. A single surviving dimension could still suffice for the generator objective.

### B. Identify which ruling differences lift

Now take any nodal divisor $D\in |kL|$ with only ordinary double points $\Sigma$ on the smooth fourfold $X=S\times S$. Blow up the points by $\pi:Y\to X$ with exceptional $E_i\simeq\mathbb P^3$. Let $j:V\hookrightarrow Y$ be the smooth strict transform, $Q_i=E_i\cap V\simeq\mathbb P^1\times\mathbb P^1$, and $g=\pi j$. For $A\in\operatorname{NS}(V)_\mathbb Q$ write
\[
 A|_{Q_i}=\mathcal O_{Q_i}(u_i,v_i)\quad\text{in rational divisor notation},
 \qquad \delta_i=u_i-v_i,\qquad \beta=g_*A.
\]
Swapping the local rulings negates $\delta_i$. A gradient, a count of nodes and a local choice of signs do not yet define such an $A$.

There is an exact lifting question here. The relative sequence for collapsing each $Q_i$ to a point contains
\[
 H^2(D,\mathbb Q)\ \longrightarrow\ H^2(V,\mathbb Q)\
 \longrightarrow\ \bigoplus_i H^2(Q_i,\mathbb Q)\
 \xrightarrow{\partial} H^3(D,\mathbb Q).
\]
Each diagonal pair $(1,1)$ at a single $Q_i$ already lifts via $-Q_i$, since $Q_i|_{Q_i}=\mathcal O(-1,-1)$. Thus $\partial$ descends to the quotient by these diagonal lines. The permitted difference vectors are precisely the kernel of this induced map, identifying the quotient by $(u,v)\mapsto u-v$. Work over $\mathbb Q$ here. In an anti-diagonal basis a factor of two can appear.

An admissible rational restriction lifts to a rational $(1,1)$ class by polarizable Hodge splitting for the restriction from smooth projective $V$ to the quadrics. Lefschetz $(1,1)$ makes it a rational divisor class. For an explicit cycle certificate recover actual divisors and coefficients. A numerical approximation to the kernel supplies neither rationality nor a representative.

Two such lifts with the same differences vary by exceptional classes and restrictions from $X$. Indeed subtract the diagonal restrictions using $Q_i$ and apply the exact sequence. For an ample $D$, $H^2(X)\to H^2(D)$ is an isomorphism here. The complement is smooth affine of complex dimension four, so compactly supported cohomology in degrees two and three vanishes. Under the Picard-one hypothesis the rational $(1,1)$ ambient contributions are generated by $h_1,h_2$. Their pushforwards are products with $kL$ and the exceptional classes push to zero. Consequently $\mathcal R$ is well defined on the space of liftable differences in this setting.

### C. Compute the global square and its local correction

**Proposed identity.** With the conventions above,
\[
 \boxed{\displaystyle
 \int_X\beta^2=\int_V g^*(kL)\,A^2+\sum_{i\in\Sigma}(u_i-v_i)^2.}
\]

Here is a sign check. The blowup decomposition in degree four and $\int_Y E_i^4=-1$ give
\[
 j_*A=\pi^*\beta+\sum_i(u_i+v_i)E_i^2 .
\]
Indeed pairing the left side with $E_i^2$ gives $\int_{Q_i}A|_{Q_i}c_1(\mathcal O(-1,-1))=-(u_i+v_i)$. Pullbacks of positive-degree classes restrict trivially to each exceptional space. The divisor self-intersection formula and $[V]=\pi^*(kL)-2\sum E_i$ then give
\[
 \int_X\beta^2-\sum_i(u_i+v_i)^2
    =\int_V g^*(kL) A^2-4\sum_i u_i v_i .
\]
This yields the identity. Compare the [blowup cohomology description](https://www.math.uni-bonn.de/people/huybrech/SchimpfBach.pdf#page=27) and [intersection with Cartier divisors](https://stacks.math.columbia.edu/tag/0ER0). The identity is specific to these point blowups of nodes in a fourfold. Higher contacts require new local terms.

In practice compute $a_1,a_2,c,t$ on $V$ by the projection formula. Pull $\Delta$ back as a cohomology class or use refined intersection when the intersection is improper. Use the boxed identity for $s$. Polarizing on a rational basis of liftable differences gives a Gram matrix for the nonscalar image. The rank can be strictly smaller than the number of relations.

**The inverse research question.** Can we predict from the equations of the contact configuration which liftable differences make $\mathcal R$ positive? The sum of squares is visible locally. The global intersection on $V$, the ambient subtraction and the diagonal pairing may cancel it. This gives a precise place to compare local incidence, transport, inclusion/exclusion and global geometry.

## 6. Matched positive and negative controls for the proposed test

These controls deliberately start with known cycles. They calibrate the measurement before the search is asked to discover a cycle. They are theoretical constructions, with no numerical run or explicit minimal value of $k$ claimed here.

### Two geometrically isomorphic experiments

Take the smooth double plane
\[
 S:\quad w^2=x_0^6+x_1^6+x_2^6
\]
with its degree-two polarization $h$. Let $\sigma$ multiply $x_0$ by a primitive cube root of unity and leave the other coordinates fixed. It preserves the polarization and acts nontrivially on the holomorphic two-form, as seen on the affine chart from $dx_0\wedge dx_1/w$. Its graph has a nonscalar rational action on the transcendental space. We use this special surface as a calibration. Do **not** assume Picard rank one or the target real multiplication field on this surface.

For sufficiently large $k$, take a general member of $|kL|$ through the diagonal $Z=\Delta_S\subset S\times S$. By global generation and Bertini it is smooth away from $Z$. The normal derivative on $Z$ is a general section of
\[
 N_{Z/X}^{\vee}\otimes\mathcal O_Z(kL)
        \simeq \Omega_S^1\otimes\mathcal O_S(2kh).
\]
Surjectivity onto the normal derivatives follows from vanishing of $H^1(\mathcal I_Z^2(kL))$ for large $k$. The bundle is then globally generated. A general section has transverse zeros. At a zero the mixed Hessian between the two normal coordinates and the two directions along $Z$ is invertible, giving an ordinary double point. Its number of zeros is
\[
                    \int_S c_2(\Omega_S^1(2kh))=24+8k^2 .
\]
Apply $\mathrm{id}\times\sigma$ to this entire experiment, keeping the original identification of the two marked factors fixed for measurement. The new divisor contains $\Gamma_\sigma$ and has identical singularity and local ruling data up to transport.

For the strict transform $A$ of the marked surface, each exceptional quadric meets it in one ruling line, so $|\delta_i|=1$. Both surfaces have normal bundle with top Chern number 24. Hence $s=24$ in both experiments and the formula of §5 predicts $\int_Vg^*(kL) A^2=-8k^2$. Check the latter independently by adjunction on the blown-up marked surface. Indeed $K_A$ is the exceptional sum on the blowup of a K3, while $K_V=(\pi^*kL+\sum E_i)|_V$. Adjunction gives $A|_A=-g^*(kL)|_A$. This tests the coefficient and sign without fitting them to the node count.

### How to score the controls

On this special surface subtract **all** Néron–Severi products by the inverse of their intersection matrix, together with the point terms. Use the resulting transcendental diagonal $\Delta_T$ and $r=\dim_\mathbb Q T(S)$. The invariant is now $r\,u^2-(u\Delta_T)^2$. Equivalently evaluate these contractions directly from the known actions on $T$.

* On the diagonal, $u^2=r$ and $u\Delta_T=r$. The residual is zero.
* On the graph, $u^2=r$ because the action is an isometry. The order-three action has no fixed transcendental vectors. Its rational fixed space would be entirely of type $(1,1)$, hence algebraic by Lefschetz and disjoint from $T$. The trace is $-r/2$, so the predicted residual is $3r^2/4>0$.
* If the reference diagonal is also transported by $\mathrm{id}\times\sigma$, the relative action becomes scalar again. Record this as a deliberate change of the measurement context.

This compares the **named witnesses**. It does not assert that every other lift on the diagonal-containing divisor acts scalarly. The graph supplies a controlled nonscalar action on a special surface, with no claim about the field in §3. For an additional negative control take $A=Q_i$. Its pushforward is zero, both local degrees are $-1$ and the global square formula gives zero.

## 7. Recommended campaign order and stop conditions

| Priority | Investigation | Evidence that would change the next decision |
|---|---|---|
| 1 | Verify §§4–6 independently. Compute the connecting map and the intersection pairing on a small geometric example. | Recover both controls in the same conventions. Show exactly which projection is measured and verify invariance under changing the lift. |
| 2 | At the 54-contact threshold, lift the modular relation to characteristic zero or rule it out. Check that the retained contacts occur on an exact stratum, with the others smoothed. | Require rank loss for the weighted matrix, a nonzero liftable difference and a nonzero projected image. Failure of any one rejects that candidate. A single rank drop establishes only permission to proceed. |
| 3 | On the degree-seven field locus prescribe the marked eigenspace first. Seek a contact family whose entire relevant germ satisfies the flat equations and the global lift test. Compare the degree-three locus. | A nonscalar intersection certificate on the intended Picard-one square is the first major positive target. At 41 and 45 work outside the excluded neighbourhood for new nodal candidates. Resolve the eight first-order zeros on the dependent 45 as a separate deformation question. |
| 4 | Change the permitted algebraic construction when the current incidence family is exhausted. Try larger irreducible systems, a higher contact with its true resolution, or a correspondence through an auxiliary variety. | On any auxiliary variety exhibit the algebraic maps, compose them on the correct cohomology and measure the residual. A shared period by itself is insufficient. |
| 5 | Carry the result back to the quartic and exceptional fourfold studies. | Compare liftable local relations with the known primitive ranks. Hold out the marked direction when reconstructing the 128-node relation. Test equality in the ordinary multiplicity bound and use the degree-51 transpose pair as sign controls. |

Retain the [LXVI assignments](../campaign66_plan.md) on the degree-ten complex case, rational degree 21, diagonal versus mixed quartics, actual representatives, descent, shared systems, the two Kummer comparisons and the separate information-recovery line. Record improvements in those prices independently of progress on existence.

**Where to stop spending effort on a given candidate**

* A single proven incompatible deformation refutes a required flat map on the whole indicated germ. Verify the deformation is permitted and the relevant class really would extend over it.
* Full weighted row rank rules out projected support in the LXV nodal incidence setting. For the excluded local strata, further period matching cannot repair that failure.
* If every lift maps into the known algebraic span, retire that support for the residual target. Preserve it as a control. One failed choice of lift does not rule out other difference vectors.
* A failed family does not exclude other components, higher degree, other singularities or auxiliary correspondences. Record the precise family, field, markings and tested directions with every negative result.

## 8. The general question to return to GoC

Separate local compatibility, global lifting and persistence under deformation. The successful reconstruction of a support from periods, the failed inference from node counts, and the zero image in a period-matched family are three distinct observations. The new test asks whether the rule that combines them can be expressed by a pairing on the space of liftable relations.

There are concrete transfers to pursue. Compare the connecting map with the overlap and boundary operators from arithmetic cohomology and Green measurements. Transport the ruling signs under braids and check the polarized pairing. Use the quartic Catalan relations as a case where the rank and the primitive image are known. Compare exact agreement of final matrix products with the information retained about the intermediate action, as in the gadget and Clifford studies. For each transfer specify the maps and give an input on which the proposed identification could fail.

**The open existence problem** is to start with a primitive rational Hodge direction orthogonal to the known algebraic span and produce a realizable global relation with a nonzero pairing against it, allowing a sufficiently ample system. Achievement on a K3 square would be a meaningful intermediate result. A general proof must still explain existence for arbitrary residual directions, rational lift and pushforward through resolutions, and the lower-dimensional and Lefschetz reductions. The proposed variance test exploits the special structure of a K3 square. Its general analogue should project away the full known algebraic span with the appropriate polarization.
