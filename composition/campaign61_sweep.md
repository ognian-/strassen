# How much information does symmetry really cost?

[Predictions](sixtyone/sweep.md) · [First comparison](lxi_pilot/assessment.md) · [Coordinates and checks](sixtyone/sweep.py) · [Data](../artifacts/campaign61/sweep.json) · [Tests](../test_composition61_sweep.py)

The [four-axis pencil](campaign60_pencil.md) loses its scalar commutant at a second zero. Requiring only real irreducibility lets us pass through two and three zeros. Under a complex observation the loops of the first experiment contract individually. The [steering experiment](lxi_pilot/steering.md) suggested looking at the higher dimensions in which the missing information might reappear.

Here is an exact price of doing so. Require a family of complex motions which agrees with the real input at phase one. A sign reversal on a real axis must act by $z\mapsto-\bar z$ on that axis, with all phase settings held fixed. Record integral degrees, with **no** division of outputs.

* Rotating each axis separately costs index $2^{48}$ in the 17 old four-axis periods.
* Allowing one continuous family with the **same symmetry**, mixing the phase and position variables, costs exactly $2^{31}$.
* Without the symmetry, choosing a negative endpoint as reference gives index one.

In fact the independent rule loses an unnecessary factor $2^k$ **on every independent reading** when $k$ zeros are permitted. A residual factor two even on a smallest supported sphere is forced by a free involution. This gives both a distinction intrinsic to the specified symmetry and one introduced by an implementation.

## Coordinates that follow the dimension change

Let $K$ be a downwards closed collection of subsets of $[n]$ containing the empty set. These are allowable zero sets. Replace the punctured coordinate pairs by the following compact models
\[
 X=\bigcup_{I\in K} [-1,1]^I\times\{\pm1\}^{I^c},\qquad
 Y=\bigcup_{I\in K} (D^2)^I\times(S^1)^{I^c}.
\]
For a proper $K$, let $r$ be the least, over minimal forbidden sets, of the largest modulus within the set. This is continuous and positive on the complement. Rescale by $1/r$ and cap moduli at one, keeping arguments. Linear interpolation along each ray is a strong deformation retraction. On the compact model $r=1$. The full simplex just requires capping. These models are often called real and complex moment-angle complexes. We give the integral comparison explicitly.

On the real interval use the constant cochain, the positive endpoint indicator $t$, and the forward edge $dt$. The differential sends $t$ to $dt$. On the disk use a point, oriented circle and relative disk, with coboundary taking the circle cochain to the disk cochain. On support $S$, write $I\subseteq S$ for the active coordinates (edges or disks), requiring $I\in K$. The real cochain is $dt_I t_{S-I}$, with constant factors elsewhere. Multiply the complex cochain by
\[
             (-1)^{\sum_{h\in I}\#\{i\in S:i<h\}}.
\]
Call this corrected cochain $D(S,I)$. The real coboundary adds $j\in S-I$ with sign $(-1)^{\#\{i\in I:i<j\}}$ when allowed. In the complex coboundary the preceding circles give the sign, and the correction changes it to the real one. Thus on each support the two integral complexes agree after shifting the degree by $s=|S|$. This includes torsion. It is an additive comparison. Ordinary inclusion makes no such degree change.

Take $K=\{|I|\le k\}$ with $1\le k<n$. The nonempty supports give the augmented simplex incidence matrices truncated at $k$. Only $s>k$ contributes. Representatives in real degree $k$ are
\[
 W(S,I)=dt_I t_{S-I},\qquad |I|=k,\quad \min S\notin I.
\]
Indeed coning to $m=\min S$ contracts the untruncated augmented complex, and the last coboundaries eliminate all generators containing $m$. For a direct integral dual take the oriented boundary on $J=I\cup\{m\}$ of a $(k+1)$-cube. Outside $S$ set signs negative. Sum over signs on $S-J$ with the product of those signs. The only surviving basis test must include $S-J$ by alternation, stay inside $S$, and see all of $J$ to prevent opposite faces cancelling. Its active set must therefore be $I$. On the positive $m$ face the value is one. The unsigned individual boundaries are also useful below.

| $n,k$ | Real degree | Complex degrees and ranks | Independent index exponent | Mixed index exponent | Primitive character exponent |
|---|---:|---|---:|---:|---:|
| 4,1 | 1 | 3, 4, 5 with 6, 8, 3 | 48 | 31 | 14 |
| 4,2 | 2 | 5, 6 with 4, 3 | 24 | 10 | 3 |
| 4,3 | 3 | 7 with 1 | 4 | 1 | 0 |

All exponents are at two. In general the multiplicity at $s$ is $\binom ns\binom{s-1}k$. Increasing $k$ by one fills the old cube boundaries. The replacement readings have a different degree and different supports. In particular the 17 periods do not persist as 17 charges of a real irreducible family. At $k=3$ the four-axis spaces are spheres of dimensions three and seven. The middle experiment here is a specified restriction on zeros. It requires its own motivation if imposed on the pencil.

## The choice made by independent circles

Given $F:X\times T^n\to Y$, read $D(S,I)$ on a real cycle times the phase torus of $S$, setting all unused phases to one. Use the real orientation first. Equivalently pull back and integrate over the specified oriented phase coordinates. For the product
\[
 F_i=-(1-t_i)u_i^{a_i}+t_i u_i^{b_i},\quad
 t_i=(1+x_i)/2,\quad \Delta_i=b_i-a_i,
\]
this measurement is
\[
 \prod_{i\in I}\Delta_i\,dt_I\prod_{j\in S-I}(a_j+\Delta_j t_j).
\]
The same calculation works on general $K$. An active interval crossed with a phase maps to a disk with degree the difference of boundary windings. Each fixed sign contributes its endpoint winding. Moving phases past the real directions gives exactly the correction above. To compute this on cells use the phase circle based at one, subdivide endpoint circles at both signs and then collapse a connecting arc to the chosen basepoint by a degree-one map of pairs. These choices do not change relative degrees. The marked choice $(0,1)$ realizes the support comparison. Rotation $(1,1)$ gives zero in positive real degree.

In the skeleton case expand in $W$. Every column of support $T$ has a factor $\prod_{i\in T}\Delta_i$, because the relations eliminating an active minimum preserve support. Dividing the columns formally by these factors leaves a unit lower triangular integral matrix, ordered by size. This argument also applies if a factor vanishes, by using the polynomial identity before evaluation. Symmetry forces $b_i=-a_i$, hence an even difference. The least index in this class uses $(-1,1)$, giving Smith values $2^s$ with the stated multiplicities.

For later use put
\[
       E(S,I)=dt_I\prod_{j\in S-I}(2t_j-1).
\]
Here products have the ordered cochain convention. The centred reading is $2^k E$. The Smith values for $E$ are therefore $2^{s-k}$. On every closed integral cycle $E$ is even. Modulo two it becomes $dt_I$, the coboundary of an endpoint indicator times the other active factors. Dividing by two gives the primitive character lattice in the next paragraph. At four axes the two reductions of the original $2^{48}$ have different meanings. Cutting the independent degrees by two is achievable geometrically. A second division uses a declared arithmetic normalization on closed cycles.

## A lower bound for every continuous equivariant family

Let the $n$ independent sign flips act as above. The real cochains $E(S,I)$ transform by the character indexed by $S$. They span over the rationals. A corrected complex reading has this same character because each reflected circle and each reflected relative disk reverses orientation. One can choose the fixed basepoint $i$ on the circle. Equivariance forces the resulting real cohomology class to belong to the rational span of the $E(S,I)$ **on that support alone**.

Evaluate it on just the individual cube boundary on $J=I\cup\{\min S\}$, with every other sign positive. On this sphere $E(S,I)$ reads two and all the other chosen $E(S,I')$ on that support vanish. Thus an integral class with this character lies in the span of $E/2$, and the converse was proved above.

For an actual swept reading this evaluation must be even. In the complex skeleton on $S$, collapse the complement of the open cell for $D(S,I')$ to the basepoint. This gives a sphere of dimension $s+k$ since that cell is top dimensional. The collapse is equivariant. On the source sphere times $T^S$ the simultaneous reversal of the axes in $J$ acts freely. On the target sphere it fixes the collapsed point. An equivariant map here has even degree. To see the parity, identify the sphere with the one-point compactification of the linear tangent coordinates of the open cell, including one real coordinate for each punctured circle. Approximate the map equivariantly and make it transverse to an invariant point by local perturbations on paired disjoint source neighborhoods. This works because the source action is free. Equivalently use a section of the associated sphere bundle over the quotient and make it transverse to the constant fixed section in bundle charts. All preimages upstairs occur in pairs. This proves evenness without requiring individual signs to act freely.

Consequently any collection of these raw readings belongs to the lattice generated by $E$. Even repeated experiments cannot recover a missing odd value by integral linear combinations. This proof assumes the phase parameters themselves stay fixed under sign reversals. Permuting phases or providing additional signed signals changes the question.

## One family attains the whole bound

Begin with $F(x,u)=x$. For each $S,I$ as in the basis, make a local modification on faces active in $I$. Use first the face with every other sign positive. Choose a small round ball in its $k$ interior coordinates and the $s$ phase coordinates of $S$, about $x_I=0$ and phases away from one. The other phases are unrestricted. Choose these neighborhoods disjoint for all requests with the same active face. This is possible even for different supports since they contain the same nonempty $I$, and the arcs on a shared phase can be disjoint. The stabilizer of the chosen face consists of the flips in $I$. It acts by sign on the $k$ real ball coordinates. The other coordinates are fixed.

Within an outer collar contract the old map to $x_I=0$ and then move those zeros to the unit value $i$ along the imaginary radii. All inactive coordinates remain at $+1$. The collar respects the stabilizer and never uses more than $k$ interiors. It depends only on the radius and real coordinates and contributes no phase degree. On the inner ball relative to its boundary we need a based sphere map with this stabilizer. Here is a construction.

1. On $J=I\cup\{\min S\}$ use the entire boundary of the product of $k+1$ disks. It is an equivariant sphere by radial projection. The basepoint just chosen is fixed. Stereographic projection from it identifies the sphere with the compactification of $k$ sign coordinates and $k+1$ trivial real coordinates. Its fundamental class has unit coefficient at the cell active on $I$, and all the other top cells have the minimum active.
2. Add each remaining axis $j\in S-J$ one at a time. Given the previous based sphere of dimension $r$ represented by $f:D^r/\partial D^r\to Y_{\rm old}$, use $\partial(D^r\times D^2)$ as the next sphere. On $D^r\times S^1$ use $(f,u_j)$. On $\partial D^r\times D^2$ use (old basepoint, disk coordinate). The pieces agree. The second uses just one interior. It contributes no term involving the old $k$ disks. The source remains a sphere with $k$ sign coordinates and one additional trivial coordinate after stereographic projection. Choose a new fixed basepoint mapping to the old one and $+1$ on the new circle. Such a point lies on the seam since the old representation has a trivial direction.
3. Identify the resulting sphere with the inner ball modulo its boundary and choose orientation using a trivial direction. This gives degree one at the chosen cell. Transport the patch to every other face of this type by the sign flips. The stabilizer check makes the extension well defined. A flipped endpoint within $S-I$ negates the coefficient, and outside $S$ it leaves it unchanged.

Smaller or incomparable phase supports miss this insertion when they set an omitted angle to one. Strictly larger supports see zero because the insertion ignores at least one of their phases. For the same support the only chosen top cell hit is the desired one. Relative to the unchanged family, degrees add over disjoint balls by excision. This realizes the cochains $E(S,I)$ simultaneously, with no division and no change at phase one. It proves sharpness. The construction permits arbitrary continuous families. It does not bound derivative size, restrict phases to trigonometric polynomials, or claim that this motion is present in any previously installed product list.

## How many independent clocks?

For the marked product family restrict attention to the first possible support size, $k+1$. On such a support driving the phases by $k+1$ common periodic parameters with integral winding matrix multiplies the degree by the corresponding square minor. This follows by precomposition with the torus map. Multiple schedules restore the integer reading exactly when their minors have gcd one, by taking integer combinations. This is a different cost from changing the family.

At $k=1$ the minimum number of two-clock schedules for all pairs on $n\ge2$ axes is
\[
                            \lceil\log_3 n\rceil .
\]
Modulo two each axis has only three nonzero column choices per schedule. Replace any zero column by an arbitrary nonzero one. This can only add distinguishing pairs. A pair with identical words then contradicts the required odd minor. Conversely different ternary words implemented with $(1,0),(0,1),(1,1)$ always give a minor of magnitude one somewhere. Thus the four-axis table needs two schedules. If the second schedule must still work when any one schedule is lost, the exact price becomes one further schedule. Delete any letter for necessity and append a ternary parity check for sufficiency. At three clocks and four axes one schedule already suffices for all triples by taking the three coordinate vectors and their sum. Reusing the two-clock answer after a change of allowed singularity gives the wrong price.

## A control that ranks and periods cannot certify

On six vertices take the ten facets $\{i,i+1,5\}$ and $\{i,i+1,i+3\}$ for $i$ modulo five, with the cyclic entries always reduced modulo five. Use all subfaces. The last augmented coboundary on full support has nine unit Smith entries and one two. The [calculation](sixtyone/sweep.py) checks every proper restriction with triangles and finds only units at this step. Thus the real degree-three summand and complex degree-nine summand each contain a class of order two. It has zero integral evaluation on all cycles. Even the marked family still carries the class under the cochain comparison. The centred law kills it since its full-support coefficient is $2^6$ and proper supports have no such torsion. This is why a theorem purely about observed periods on the skeleton cannot be applied unchanged to every list of allowed failures.

Finally, allowing a family does not turn the [ordered commutator](campaign60_periods.md#an-ordered-comparison-using-actual-directed-sites) into an additive measurement. Its two underlying square periods separate but their commutator evaluates to zero on all these cochains. At four axes the six ordinary winding directions have trace zero under one reversal. On the remaining eleven the support characters give trace $-7$, still different from $-11$ on the frame comparison. The distinction between orientation and assigning an actual output to it remains essential.
