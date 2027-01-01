# Designing a quadratic section from the desired marked measurements

[Pilot](campaign62_quartic.md) · [Prediction](campaign62_quartic_forecast.md) · [Checks](sixtytwo/quartic.py) · [Three actual loops](campaign62_quartic_loops.md)

The [seven branches](campaign61_collapse.md) had six equal small coefficients. A single split already changes which local signs can be assembled into one global class. Here is an inverse construction for arbitrary **positive unequal** small weights, including coincidences of sums of weights of different cardinalities. It solves both prescription of a rational row on the calibrated 51-dimensional space and the minimum dimension of extra directions acquired with that row.

## The family and its complete image

Fix the Fermat quartic sixfold and index the last six slots by $1,\ldots,6$ locally in this chapter. Take $q_i>0$ with $Q=\sum q_i$ small. Keeping slots $x_0,x_1$ separate, call the last variables $z_i$. Set
$$
 f_{q,h}=\sqrt{1+h}\,x_0^2+i\sqrt{1+Q}\,x_1^2+\sum_i \sqrt{q_i}\,z_i^2 ,
 \qquad 0\le h\le Q .
$$
The gradient criterion gives exactly the omitted sets $J$ with $q(J)=\sum_{i\in J}q_i=h$. Every such set gives $2^{7-|J|}$ nodes. Indeed the active squares are proportional to the active coefficients and the two initial coordinates are required for balance. Missing coordinates have nonzero quadratic coefficients, so the [Morse calculation](campaign61_collapse_fibres.md#the-discriminant-with-coordinates-retained) still applies. Take a small positive transverse step in the first coefficient on each singular member.

For a matching $P$ of disjoint pairs of last sites, retain the signed class $p_P$ from the [pilot](campaign62_quartic.md#the-two-larger-branch-matrices), with the empty matching giving $\gamma/2$. This uses the positive ruling in the original slot order. Then the primitive supported space has basis given by the following rule.

1. Choose any even number $2n_r$ of sites from each equal-weight group $r$. Within a group draw a noncrossing perfect matching of those sites in increasing order. Distinct groups can be drawn on separate sheets.
2. Keep the product precisely when $\sum_r n_r r=h$. Each retained matching contributes its vector $p_P$.

Thus if $d_r$ sites have weight $r$ the dimension is
$$
 \sum_{\sum n_r r=h}
 \prod_r \binom{d_r}{2n_r}\frac{\binom{2n_r}{n_r}}{n_r+1}.
$$
The entire primitive image is rational Hodge here. The relation dimension equals this number and the independent vanishing rank is the node count minus this number.

### Why different cardinalities cannot counterfeit the same relation

Use sign characters of the projective square-root group, specified by even subsets $T$ of the eight labels. Let $t=|T|$ and $A$ be the last sites of $T$. A character has exactly one local slot for each allowed $J\subset A$. This follows by the sign action on the missing quadratic variables of the local sphere and free signs on the others, as in the [earlier upper bound](campaign61_collapse_weights.md#the-exact-sequence-and-the-local-characters).

The [pole-three calculation](campaign61_collapse_weights.md#a-residue-obstruction-for-each-level) gives the moment tests of degrees at most $t/2-1$ on that character. In detail the degree-six numerator contains one variable on each site outside $T$, leaving degree $t-2$ for squares. In $x_0=1$, the normalized active value of $z_i^2$ is $\sqrt{q_i}/\sqrt{1+h}$, and the missing value is zero. Homogenizing with $x_0^2$ gives all containment and avoidance indicators with at most $t/2-1$ specified sites. At each node the simple-pole radial period has leading power two, with nonzero coefficient times the indicated evaluation. Two pole derivatives leave the evaluation matrix up to nonzero column scalings. This uses a common sufficiently short smoothing and the limiting matrix bounds the rank from below. Neither equal phases nor equal smoothing speeds between different omitted sets are needed. A negative budget means no rows.

The allowed $J$ form an antichain since every $q_i$ is positive. For $|J|<t/2$, the containment indicator of $J$ therefore isolates this slot. For $|A\setminus J|<t/2$, avoiding $A\setminus J$ isolates it too. Both tests can fail only for $T=A$, $|J|=t/2$. Thus different cardinalities at an accidental critical value can never exchange a relation dimension on the same character.

The surviving rows impose deletion from half-sets to sets one smaller. At a fixed row $I$ all extensions must use weight $h-q(I)$. Hence deletion vanishes separately within each equal-weight group. For each fixed allocation of chosen counts to groups, the joint kernel is the tensor product of the deletion kernels on those groups. Deletion on $k$-subsets of $d$ sites is injective above half by the up-down commutator $DU-UD=(d-2k)I$ and surjective through half. Since the total allocation is exactly half, all surviving groups must be even and split in half. The resulting kernel dimensions are the indicated Catalan counts.

For attainment replace each paired pair $(z_i,z_k)$ by $(z_i^2+z_k^2,i\sqrt2 z_i z_k)$ and leave all other squares. Equal weights in each pair make $f$ a pulled-back tangent hyperplane, since removing one coefficient from each pair subtracts exactly $h$ from the squared normal. The ruling plane through the tangent point supplies the class $p_P$. The signed transversal polynomials are independent by their distinct first terms within each group. This reaches the upper bound. The [specialization sequence](campaign62_quartic.md#which-map-and-which-sign) now also makes the relation-to-primitive-image map injective.

## Inverse rule for a row

The reference menu consists of all 51 classes in the equal-weight branch bases taken together. Their Gram matrix is invertible by the [signed computation](campaign62_quartic.md#the-two-larger-branch-matrices). Any desired rational functional on these marks has a unique representing vector $\alpha$ in their span, found by solving that Gram system. Every positive-weight section above has its primitive image within this same span. Thus realizing the row on this menu is equivalent to carrying that exact vector. In contrast, merely detecting a fixed marking uses a single nonzero pairing.

Express $\alpha$ on each paired subset $T$ by signed transversal coefficients $z_T(J)$ on $|J|=|T|/2$. Specifically a vector $p_P$ contributes
$$
             c_P(J)=\prod_{(i,k)\in P,\ i<k}
             (\mathbf1_{i\in J}-\mathbf1_{k\in J}) .
$$
The common scale for a given $T$ is immaterial. This is the residue polynomial after taking out the unmatched variables and the known Jacobian constant. It is defined on **all** half-sets prior to imposing the new equation. These coefficients obey deletion because every matched factor has opposite signs.

For a nonzero row let $\mathcal J$ collect every $J$ occurring with nonzero coefficient on at least one $T$. Then the complete criterion for the prescribed equation family is
$$
          q(J)=h\quad (J\in\mathcal J),\qquad q_i>0 .
$$
Necessity follows because the producing matchings always take exactly one site from every equal-weight pair. Conversely the given deletion identities on this restricted support force the separate group kernels just proved. Their bases are realized by the constructed planes. Matching expansions with different groups need not be noncrossing in one common order, but all lie in the same full deletion kernels on the reference subsets. This proves sufficiency even for signed cancellations within a block.

Subtract one row from the others to get an integer matrix $B$ of differences. A solution exists precisely when $\ker B$ contains a strictly positive vector. Equivalently a failure certificate is a nonzero componentwise nonnegative vector in the row space, by the separating-hyperplane alternative for a subspace and an open orthant. A rational solution can be chosen by row reduction and density. Scale down to satisfy the smallness condition and take $h$ from one selected row. This constructs an algebraic equation.

There is also a sharp **minimum collateral dimension**. Avoid every equality $q_i=q_k$ and $q(J)=h$ that is not forced by $\ker B$, over all sites and subsets. This is possible in the relatively open positive solution cone by avoiding finitely many proper hyperplanes. At any special solution all generic matching generators remain legal since their equalities still hold. Thus the dimension formula on such a generic solution attains the minimum possible over this family. This argument prices dimensions of additional primitive classes, independently of any coefficient height and of the number of cycles used.

### Concrete returns

Use unscaled weights in these examples and multiply all weights and the requested level by one sufficiently small common positive rational.

* A signed branch-one row amounts after inversion to a weighted edge list. All endpoints of all nonzero edges must have the **same** weight $h$, even for separate components. Thus the connected-component prediction fails. With four sites used, the row on two disjoint edges forces all six edges of the complete graph on those four sites. Choose weights $(1,1,1,1,4,8)$ at level one to attain six. A single edge alone needs one direction. For the two possible demands on disjoint edges, one bit before installation allows either one-direction installation. Withholding that bit until after installation forces six directions if both must be realizable on the chosen section.
* On four slots $1,2,3,4$ the matching $(12)(34)$ has nonzero sets $13,14,23,24$. This forces $q_1=q_2$, $q_3=q_4$. The additional demand $(14)(23)$ forces all four equal. The first alone costs one dimension, the two together cost two. Alternating signs matter. The difference of the two product polynomials and their sum have different supports. In particular with $a,b,c,d$ denoting the squares, $(a-b)(c-d)+(a-d)(b-c)=(a-c)(b-d)$. Thus this sum can be carried with just the two equalities of the **crossing** pairing, even when neither named noncrossing summand can. A context which insists on buying the named summands overcharges.
* Take $(2,2,1,1,1,1)$ at level two. A one-pair demand on the first two sites and a two-pair demand on the other four share this one equation. The latter four need not all have equal weight for that mixed row. With $(3,3,1,1,2,2)$ at level three the two requests cost exactly two dimensions. Equal coefficients throughout would never serve both on one positive branch. In contrast, $(3,4,1,2,8,16)$ at level three admits an omitted singleton and an omitted pair and has **zero** primitive support. The coincidence of their critical values creates no matching.
* A row with a nonzero empty component and another nonempty component is impossible with strictly positive $q$ because a positive subset cannot have weight zero. This obstruction is sharp in its domain. At the two-cone boundary $q=0,h=0$ the tangent condition holds for every matching map simultaneously, so one degree-two equation carries all 51 reference directions. Its full primitive Hodge image has dimension 282 by the pilot. Including the empty component gives a lower bound two for carrying the whole menu because $\gamma$ itself requires degree two. This price is exact on the larger domain.

These examples distinguish a required pairing from a required list of named cycles, and a collision of critical levels from an actual common context. The same issue arises in the [early decision comparison](campaign60_upgrade.md). Here a disclosure after the quadratic has been fixed can choose the desired signed cycle, yet it cannot lower the dimension of the already installed primitive image.

