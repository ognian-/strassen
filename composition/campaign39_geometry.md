# Spectral prices and Killing fields after Campaign XXXVIII

22 December 2026 · [Current plan](campaign39_plan.md) · [Earlier geometry assessment](campaign33_geometry.md) · [ATG comparison](../poly_complex_atg.md) · [Checks](../test_killing_pilot.py)

**Recommendation.** Add a test of shared labels on overlapping sets of Pascal histories, and use Killing fields to separate the information kept by a geometric fold from the information required by a program. Keep the two tests independent. A small experiment with the same restriction question already settles the common-initialization case of the [two-order machine](#one-fold-table-for-two-orders).

## What the paper adds

Leo Kurashima's [*Spectral Presheaves, Maslov Dequantization, and Emergent Euclidean Geometry in the Asymptotic Spectrum of Tensors*](https://zenodo.org/records/25489752) ([v1 source](https://zenodo.org/api/records/25489752/files/spectral_presheaves_maslov_euclidean_geometry_v1.tex/content), 21 December 2026) reorganizes [OpenAI's November Euclidean geometry paper][egt]. Our [earlier comparison](../poly_complex_atg.md#2-atg-from-geometry-to-arithmetic) already used the mean-width law. The most useful change in perspective is to track **which measurements must agree after removing sites**, including the change of scale. Use bits below.

* **Sections 2–3.** A price assigns a number to a placed tensor, is monotone under restriction, adds on products and prices the two-site identity bit by distance. On a smaller site set $I$, evaluate by adding dimension-one legs elsewhere. The same raw functional restricts again consistently. Its scale is now $\delta(I)=H(\Delta_I(2))$, where $\Delta_I(q)$ carries one common label of size $q$. Inserting dummy legs does not preserve the larger direct sum. At positive scale a direct sum on $I$ costs
  \[
  \delta(I)\log_2\left(2^{H(U)/\delta(I)}+2^{H(V)/\delta(I)}\right).
  \]
  On one site every nonzero tensor has price zero. Ordinary addition only gets the direct-sum upper bound. Even the maximum approximation needs care. The normalized slack is bounded by $\delta(I)\log_2(m)/n$ for $m$ terms at power $n$. Expanding $(U+V)^{\otimes n}$ gives $2^n$ terms. Any grouping argument must retain multiplicities.
* **Sections 3–5.** Compatibility means one family agreeing on all further restrictions. Pairwise realizability supplies no general extension procedure. A specified price on the line can be extended by inserting an interior point. On a whole Euclidean flat the shared-bit price is the normalized Gaussian mean width $W(\operatorname{conv} I)$, equal to half the perimeter in the plane. Adding a copy of an existing shared label at $z$ increases a carrier tensor's price by at most $(\delta(I\cup\{z\})-\delta(I))\log_2 q$. The shared-bit function is submodular on intersecting sets. General leg motion is bounded by the sum of each leg's distance moved times its log dimension.
* **Sections 6–8.** The generator count in the tensor-network category and the spectral price of an error are separate quantities. With data at the origin and separate auxiliary tensors returned approximately, telescoping controls the total error by the worst deficit and a logarithmic charge for the number of terms. The paper's geometric compression primitives occur under an exclusion hypothesis in a contradiction proof. For gadgets, retain the actual paid generators, boundary labels, placements and disjoint auxiliary systems before invoking such a bound. There is no new executable matrix multiplication algorithm here.
* **Sections 4 and 9.** Nonpositive curvature in the CAT(0) sense is necessary for a geodesic spectral space. The existence of a compatible price system on real hyperbolic space of dimension at least two remains open. Even for a flat, uniqueness for all tensors goes beyond the shared-label theorem. An isometry can transport a choice of prices. Invariance of that same choice is additional information.

For the compiler this suggests carrying a label's current **set of sites** in a reuse decision. Test the marginal cost of a new copy, retain the original arithmetic count and peak occupancy, then delete a site and recompute. Charge a bit this way only if the underlying tensor really carries that common basis label. A memory address, state identifier or common string in two schedules alone gives no such certificate.

## Where we had already used the ingredients

I searched Strassen at `866927f`, the sibling `poly_complex` main checkout, and the supplied trimmed `audit-4-continuation` tree at `~/poly_complex/poly_complex`. I checked the mathematical notes, code and available evidence, including joined forms such as `FundamentalKillingfields`. The links below use the continuation revision cited by our [Pascal notes](pascal_routes.md). The omitted computation and evidence directories remain outside this assessment.

| Earlier work | What it establishes here |
| --- | --- |
| [Work 41471, reading 2609.31304][killing] | Explicit fundamental Killing fields. For a normal homogeneous quotient the quotient differential is a coisometry, giving a Parseval identity for the normal components of the fields from an orthonormal Lie algebra basis. General homogeneity alone gives no such normalization. This is a reading on stability of constant-mean-curvature surfaces. |
| [Theory 190.269][mobius] and [190.271][invariance] | Finite Möbius action and the cancellation of derivative and height in the upper-half-plane metric. Differentiate these maps for the smooth RDIC line. |
| [Theory 225 code][cups] | A differentiated isometry test $K^\top G' U+U^\top G' K=0$ for cup maps with metric connections. This is a useful linear control on a moving frame. |
| [Theory 264][fisher] and [Theory 134][tree] | Conditional Fisher information lost in a statistical fold, a four-point tree test, and a [field of locally valid tree metrics that fails a global incidence test][glue]. |
| [Work 41947][refine], [Theory 379][simplex] and [Work 41957][total] | Gamma refinements, the total and proportion split, and a variable angular clock even for a factorized stationary law. |
| [Homogeneous Pascal coordinates](pascal_projective.md), [XXXIII](campaign33_geometry.md#L80), [XXXVIII transport](thirtyeight/metric.py) | Denominator, hyperboloid, radial boost frame, connection angle, and conjugation by the unchanged suffix. The signed swap angle was already known. |

The [Killing form][form] on a Lie algebra and [Killing spinors][spin] answer other questions. I found no previous derivation in the inspected work of the Pascal update, Gamma recurrence and fold loss from a common set of Killing vector fields. The following calculations use our chosen lift. They make no claim of historical priority.

## Infinitesimal isometries of the Pascal lift

A Killing field $K$ obeys $\mathcal L_K g=0$, so its local flow preserves the metric. On the [hyperboloid][lorentz] take positive masses $H_i=w_i(a_i+\alpha_i)$, $s=\sum H_i$, $p_i=H_i/s$, $t=\sqrt{1+s}$ and $x_i=\sqrt{H_i}$. Fix the mass unit. Restricting $-dt^2+\sum dx_i^2$ gives
\[
 4g=\sum_i \frac{dH_i^2}{H_i}-\frac{ds^2}{1+s}.
\]
The projective coordinates $Y=x/t$ give $p_i=Y_i^2/\|Y\|^2$ and $s=\|Y\|^2/(1-\|Y\|^2)$. Keeping only direction loses the denominator.

### One incidence is a timed boost

The Lorentz generators and their brackets are
\[
 B_i=t\partial_{x_i}+x_i\partial_t
    =2\sqrt{H_i(1+s)}\,\partial_{H_i},\qquad
 R_{ij}=[B_i,B_j]=x_i\partial_{x_j}-x_j\partial_{x_i}.
\]
Their flows preserve the ambient form and the upper sheet. Use them locally on the positive chart. They give a direct reconstruction check with the axes still marked,
\[
 \|B_i\|^2=1+s-H_i,\qquad
 s=\frac{\sum_i\|B_i\|^2-k}{k-1}\quad(k\ge2).
\]
Thus the individual squared lengths recover every $H_i$ including total scale. This is a pointwise measurement in a specified frame.

Write $h^2=s-H_i$, $R=\sqrt{1+h^2}$. Along this orbit $x_i=R\sinh u$ and $t=R\cosh u$. The incidence $H_i\mapsto H_i+w_i$ uses boost time
\[
 \Delta u=\operatorname{asinh}\frac{\sqrt{H_i+w_i}}R-
          \operatorname{asinh}\frac{\sqrt{H_i}}R.
\]
It depends on the state. The discrete translations commute because each boost is retimed. Fixed boosts in different axes have a rotation bracket. For $h>0$ the orbit need not be a geodesic. Euclidean projection, hyperbolic endpoint distance, curve length $R\Delta u$, and frame rotation measure different things.

In the [radial boost frame](thirtythree/pascal.py) the scalar angle integrates $h\,dx/(1+\sqrt{R^2+x^2})$. Substituting $x=R\sinh u$ gives the primitive
\[
 F_h(x)=h\operatorname{asinh}(x/R)
  -2\arctan\frac{hx}{(R+1)(\sqrt{R^2+x^2}+R)}.
\]
Use the endpoint difference with the original oriented rotation generator. On 44 word occurrences from the [cycles](../artifacts/campaign38/metric.json) and [bridges](../artifacts/campaign38/links.json), the 20 distinct steps agreed with 512-panel Simpson integration within $5\cdot10^{-16}$ in this run. The two-letter positive square again gives $0.15824317$ radians. This floating-point comparison checks the formula numerically. Keep the old interval enclosures until the analytic evaluation is itself enclosed. A local change still has to be conjugated by the suffix before composing endpoint maps. For Work2 retain the based word and test which transformations preserve the resulting conjugacy class.

### A rotation derivation of the Gamma law

Put $r=\operatorname{asinh}\sqrt s$ and $u=x/\sqrt s$. Then $g=dr^2+\sinh^2 r\,d\Omega^2$. The volume element in $s,p_1,\ldots,p_{k-1}$ follows from the rank-one determinant formula,
\[
 dV=\frac{s^{k/2-1}}{2^k\sqrt{1+s}}\prod_i p_i^{-1/2}\,ds\,d^{k-1}p .
\]
On a fixed shell the normalized law of $p$ is Dirichlet with all shapes $1/2$. This gives the sum-of-squares choice directly. It does not impose a Gamma distribution on the radius.

Let $M_\alpha=\mathbb E\prod_i p_i^{\alpha_i}$. Lift the angular integral to the full sphere by signs. Integrating $R_{ij}$ applied to $u_i u_j\prod_\ell u_\ell^{2\alpha_\ell}$ gives zero by rotation invariance, with no orthant boundary term. Hence
\[
 (2\alpha_j+1)M_{\alpha+e_i}=(2\alpha_i+1)M_{\alpha+e_j},\qquad
 \sum_i M_{\alpha+e_i}=M_\alpha.
\]
Starting at $M_0=1$, this recovers the [Gamma ratios](https://dlmf.nist.gov/5.14#E2) and the existing next-letter probabilities $(\alpha_i+1/2)/(|\alpha|+k/2)$. General positive shapes tilt the shell law by $\prod_i p_i^{a_i-1/2}$. The unweighted predictive law uses unit incidence weights. Distinct geometric weights change the readout.

**The angular clock survives.** Direct expansion in the spatial coordinates gives
\[
 \Delta_g=\sum_i B_i^2-\sum_{i<j}R_{ij}^2
   =4s(1+s)\partial_s^2+[2k+2(k+1)s]\partial_s
       +\frac{4}{s}L_{1/2},
\]
where $L_{1/2}=\sum_{ij}p_i(\delta_{ij}-p_j)\partial_{ij}+\sum_i(1/2-kp_i/2)\partial_i$. Indeed the first difference in $x$ is $\sum_i\partial_{ii}+\sum_{ij}x_ix_j\partial_{ij}+k\sum_i x_i\partial_i$. On $p_i=u_i^2$, the spherical Laplacian $\sum R_{ij}^2$ yields $4L_{1/2}$. This recovers the inverse-total clock of [Work 41957][total] up to normalization, with a different radial operator. The checker compares both expressions on 336 monomials at specified masses in dimensions two through four. A test of projected dynamics must compare equal proportions at two different totals.

### Exactly what a mass fold loses

Sum coordinates within each block $J$ and let $v$ be a mass velocity. The radial terms cancel and expanding the remaining variance gives
\[
 4(g(v,v)-g_{\rm coarse}(v',v'))=
 \sum_J\frac1{H_J}\sum_{i<j\in J}
 \frac{(H_i v_j-H_j v_i)^2}{H_i H_j},
 \qquad H_J=\sum_{i\in J}H_i.
\]
Each inner quotient equals $4\langle R_{ij},v\rangle_g^2$. Zero loss requires the same relative velocity $v_i/H_i$ within each block. Of 3,375 exact directions including zero, 315 have zero loss. The Gamma recurrence also passed 125 content vectors.

For two positive endpoints $H,K$, the product $\sqrt{(1+\sum H_i)(1+\sum K_i)}$ in $\cosh d$ stays fixed. The subtracted sum $\sum_i\sqrt{H_i K_i}$ increases under merging by Cauchy–Schwarz. Thus a fold contracts distances, with equality precisely at identical conditional proportions in every block. Fixing those proportions gives an isometric section by sending each coarse square-root coordinate to a fixed unit vector on its block. In particular a unit update of only one member of a nontrivial positive block loses distance even if the aggregated Gamma prediction remains exact. Test this geometric loss separately from legal suffix equivalence.

## A test of spectral prices on actual Pascal sites

Take the count sites $A=(0,0), B=(1,0), C=(1,1), D=(0,1), E=(2,0)$ and their reflection where needed. Start each coordinate at $1/2$ and increment by one. Use the **ambient geodesic distance** between the lifted points. We have three distinct tests.

**1. The swap square cannot be a tree metric.** Write $a=AB=AD$, $b=BC=DC$, $c=AC$, $d=BD$. The three pair sums are $a+b,a+b,c+d$. The last is larger by over $0.307074$. The two largest must tie for a tree. Any uniform per-distance error for a tree fit is at least one quarter of this gap, since each pair sum can move by twice the error. This gives a control for phylogenetic split and Walsh proposals that model histories by tree distances.

**2. The same six distances admit a Euclidean tetrahedron.** Set
\[
 A=(0,0,0),\quad C=(c,0,0),\quad B,D=(x,\pm d/2,z),\qquad
 x=\frac{a^2-b^2+c^2}{2c},\quad z^2=a^2-x^2-d^2/4.
\]
The lower bound for $z^2$ exceeds $0.0019627$. Thus one can pull a compatible system back from the entire three-dimensional flat by [the November result][egt]. In that realization the normalized width of $ABC$ is $(a+b+c)/2$. For the tetrahedron it is $\sum_e |e|\theta_e/(2\pi)$, with $\theta_e$ the exterior angle between face normals. To see the normalization, split the Gaussian support integral over the vertex normal cones. Integrating $G e^{-\|G\|^2/2}$ by parts on each cone gives a boundary term. At the interface of the two vertices of an edge their projected difference is its length. The interface is a planar sector of angle $\theta_e$. The Gaussian density integrated there, multiplied by $\sqrt{2\pi}$, gives $\theta_e/(2\pi)$.

| Shared-bit placement | Price in the indicated flat |
| --- | ---: |
| $ABC$ | 0.64035628 |
| $ABCD$ | 0.84488929 |
| Additional copy at $D$ given $ABC$ | 0.20453301 |
| All four after merging both axes to total mass | 0.43558431 |

For the pure diagonal the difference is exact up to the numerical evaluation. For a more general tensor already carrying the label the same difference gives an upper bound. Merging both axes identifies $B,D$ on a line and preserves $AC$ because $A,C$ have the same proportions. The new marginal is zero. This supplies a test in both directions. Check whether a proposed grouping actually allows that label to be shared, and check if it lost information required by a later operation. There is no claim that all prices defined only on those four sites equal the displayed ones.

**3. Replacing the return branch by a repeat defeats the flat extension.** On $(A,B,C,E)$ take $\lambda=(3,-10,1,6)$. It sums to zero, but
\[
 \sum_{i<j}\lambda_i\lambda_j\,d_{ij}^2>0.01934569.
\]
For Hilbert points $v_i$ the same sum is $-\|\sum_i\lambda_i v_i\|^2$. Every triple embeds in a Euclidean plane, yet there is no common Hilbert placement for this quartet. This leaves spectral realizability open. In fact there is a specific **conditional prediction**. In the Klein coordinates $Y$ the three oriented subareas place $B$ strictly inside triangle $AEC$. Geodesics project to chords since the hyperboloid geodesics are plane sections through the origin. If a compatible price extends over the hyperbolic triangle, placing one extra shared leg at any of $A,E,C$ costs zero by local copying. Repeated geodesic convexity bounds the interior cost by the same value, and forgetting the leg gives the converse. Hence $\delta(ABCE)=\delta(ACE)$. This prediction requires the intermediate placements and assigns no Euclidean perimeter formula to $ACE$ in that system.

The [geometry checker](killing_pilot.py) uses rational endpoints for the two sign decisions and the interior test. It bounds square roots by integer squares, then uses $\operatorname{acosh} c=2\operatorname{atanh}\sqrt{(c-1)/(c+1)}$ with the positive series through power 49 and the remaining tail bounded by $z^{51}/(51(1-z^2))$ before doubling. The orientation determinants are multi-affine, so bounding the corners of the coordinate boxes suffices. The width and transport comparisons use floating point. See [measurements](../artifacts/campaign39_geometry/killing_pilot.json).

## Smooth RDIC and marked isometries

The [earlier prefix calculation](campaign33_geometry.md#L32) uses a half-plane isometry $w\mapsto A+Bw$, $B=b^C>0$. At the input $w=i b^z$, write its output as $x+iy$. The smooth observation is $\log_b(x+y)$. The three infinitesimal Möbius generators are
\[
 P=\partial_x,\qquad D=x\partial_x+y\partial_y,\qquad
 Q=(x^2-y^2)\partial_x+2xy\partial_y .
\]
They arise by differentiating translation, dilation and $w/(1-\epsilon w)$. The first two generate the affine group fixing infinity. The legal prefixes occupy a restricted subset. With a fixed observation the three derivatives are $1/((x+y)\ln b)$, $1/\ln b$ and $(x^2-y^2+2xy)/((x+y)\ln b)$. A common dilation shifts all such scores by a constant. A translation generally changes gaps. The third flow even moves the distinguished boundary point. To quotient by a larger isometry group one would need to transport the marking and verify the legal operations as well.

There is a particularly close match in [Work 41471's reading of 2609.30976][moment]. With $\omega=dx\wedge dy/y^2$ and $\iota_K\omega=dj_K$, direct differentiation gives
\[
 (j_P,j_D,j_Q)=(-1/y,-x/y,-(x^2+y^2)/y)
     =(J_{21},J_{11},-J_{12})/2
\]
in the actual matrix convention recorded there. The Casimir $j_Pj_Q-j_D^2$ is identically one. The marked response and its derivative in the reserve are recovered as
\[
 f(z)=\log_b((j_D-1)/j_P),\qquad f'(z)=1/(1-j_D).
\]
Thus the dilation component measures the old sensitivity exactly. Retaining only the Casimir loses even this first derivative. This argument needs neither independent variation of three constrained components nor a normalized Gibbs law.

The log-sum-exp form has scale $1/\log_2 b$ in the paper's notation. For $d$ terms from the prefix and one reserve, the gap above the maximum lies between zero and $\log_b(d+1)$. At tied integer maxima the leading correction records their multiplicity. For $b>d+1$ taking the floor recovers the integer maximum exactly. This is a useful diagnostic for [the 26,055 gap classes](../artifacts/campaign38/smooth.json). The scale here is a smoothing parameter. A spectral interpretation would need an actual direct sum with a compatible site scale.

## One fold table for two orders

The restriction viewpoint suggests testing the cost of insisting on **one initialization and transition table**. This is a finite automaton problem with its own proof. The state count has no asserted spectral interpretation.

**Result.** With [XXXVIII's fixed-output convention](campaign38_proofs.md#one-machine-for-an-entire-fold-family), the minimum is **246 states** for both orders together. Separately each minimum was 229. A literal in $0,\ldots,511$ initializes one state before the first letter. The letters are $2,256$ in either order followed by two arbitrary ones from $1,2,\ldots,256$ restricted to powers of two. A letter acts on the literal by bitwise OR. At every prefix, including the empty and final prefixes, a state's fixed answer must be permitted in all [25 cells](../artifacts/campaign24/dispatch.json). There is no separate order bit, clock or selection of the initializer by order.

### Lower bound

1. Intersect the two lists of [maximal initial groups](../artifacts/campaign37/fold.json) and discard proper subsets. This proposes 244 groups. Each has a private literal appearing in no other such group. For every pair of private literals from different groups the checker finds a common legal prefix and a cell with disjoint answer masks. The possible prefix masks are $0,2,256$ and $258\lor e\lor f$ for one-bit letters $e,f$ including repetitions. Thus even a different partition needs at least 244 initial states.
2. Suppose at most 245 states exist. At most one private group can split across states. The four private pairs $(133,164),(135,166),(389,420),(391,422)$ all become $Q=(391,422)$ after the first two letters. At least one arrives together. Consider the 14 literals
   \[
   390,391,398,399,406,407,414,422,423,430,454,462,470,486.
   \]
   They already contain both bits. For each of the 90 pairs other than $Q$ the checker supplies a separating suffix of at most two letters. So $Q$ and the other 12 singletons need 13 distinct states with two letters left.
3. From $Q$ a 16 forces $P=(407,438)$ and a 64 forces $T=(455,486)$ with one letter left. Comparing all next letters, the only possible sharing among the 13 states is respectively with singleton 407 or 486. If shared, the letter 8 forces $R=(415,446)$ or $S=(463,494)$ at the next state. For $R$ the 415 still needs one further letter because it also came from the earlier singleton. For $S$ the 494 is still active for the same reason. Neither can use any of the 13 states. The four possibilities $P,T,R,S$ are pairwise incompatible on their still-active components by a single next-letter test. Thus either $P$ or $R$ consumes an extra state, and either $T$ or $S$ consumes another.
4. To count those states disjointly, 230 other initial groups each have a designated private literal whose immediate outputs exclude every one of these 13 arrivals and all four special cases. Another initial state is forced by literal 121. For each proposed arrival its active component and 121 fail a common continuation on at least one of the two possible first letters. This last test uses both orientations. Hence the lower bound is $230+1+13+2=246$.

### Construction and verification

Use the 244 groups and two extra states. Take either of the [two previous tables](../artifacts/campaign38/fold.json) as a source of transitions for states reached after two and three letters. Keep its spare and give the suffix role of 121 a fresh copy. On other rows send the OR image of the whole group to a containing group for each possible prescribed letter. The [constructor](shared_fold.py) makes these choices deterministic.

Start from every allowed membership at once. Propagate both orders, union all five layers and both orders at each state and intersect the original cell masks over that union. Every intersection is nonempty for both constructions. Taking any surviving answer per cell gives a static decoder. There are 496 unique memberships, 12 literals with two choices and four with four choices. This verifies all $2^{20}$ initial assignments so obtained for each table by deletion. The [certificate](../artifacts/campaign39_geometry/shared_fold.json) records the groups, exclusion witnesses, separating masks and both tables. Tests also choose one deterministic initializer, reconstruct the decoder, and reject damaged transitions and answers.

## Proposed additions to XXXIX

1. Use 246 as the shared-machine control. Isolate the cost of the missing order information by permitting order-dependent initialization with a single fixed decoder and table. Separately try one more free letter. Preserve the 229-state controls.
2. Replace the angle quadrature experimentally with an interval evaluation of $F_h$ on the weighted Work2 bridges. Check reversals, the suffix conjugation and near-zero increments before changing the production bounds. Compare motion of endpoints with curve length and the actual cost of carrying the suffix.
3. Test the rotation loss and the inverse-total clock on grouped Pascal transitions. Include a proportional update, a single-member update and two totals at one projected point. Feed the first changed legal continuation back into the candidate grouping. On RDIC use the three observation derivatives to predict which normalizations will fail before replaying the old traces.
4. For a real shared label, record all subset prices on $ABCD$, add a fifth site and check contraction, convexity and copy inequalities on overlaps. Use $ABCE$ to distinguish failure of Euclidean placement from a contradiction in the price constraints. A feasible finite list of inequalities alone cannot certify a price on all tensors.

### Reproduce

From the repository root, using the existing archived inputs, run

```sh
python -B -m composition.killing_pilot
python -B -m composition.shared_fold
python -B -m unittest -q test_killing_pilot test_frontier test_geometry_pilot test_composition38.Campaign38.test_replays
python -B -m composition.frontier
```

[egt]: https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex
[lorentz]: https://www.unige.ch/~bucherka/BorelSeminar2014/DGKEx.pdf#page=1
[killing]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41471.md#L23
[moment]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41471.md#L5
[mobius]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory190-mobius-action.md
[invariance]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory190-hyperbolic-metric-invariance.md
[cups]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory225_metric.py#L43-L72
[fisher]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory264-fisher.md
[tree]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory134-tree-metric-predicate.md
[glue]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory134-incompatible-tree-metric-field.md
[refine]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41947.md#L5
[simplex]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory379-synthesis-v1.md#L99-L107
[total]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41957.md#L5
[form]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory346-lie.md#L65
[spin]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41453.md#L13
