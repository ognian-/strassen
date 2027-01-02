# Reading a global action directly from the contact points

[Steering](lxvi_hodge/invert-hodge-startegy.md) · [Lifts and calibration](campaign66_inverse.md) · [Previous inequality](campaign65_conormal.md) · [54-contact calculation](campaign66_fiftyfour.md) · [A higher contact](campaign66_twice.md) · [Period constraint](campaign66_field.md)

Let $X=S_F\times S_G$ be a product of complex K3 double planes with smooth branch sextics. Let $D$ be the section $l=x^t y$ of $L=h_1+h_2$, with only nodes $\Sigma$. A rank-three bilinear equation reduces to this one by choice of coordinates. Keep the identification of the marked surfaces separately.

For a pair of sextic changes $f,g$ put
\[
 J(f,g)_p=f(x)y_i/F_i(x)+g(y)x_j/G_j(y)
\]
where $F_i,G_j$ denote partials and each denominator used is nonzero. This is well defined in $L_p$ since the two gradients are proportional to $y,x$ respectively. Let $W$ be the subspace of $\bigoplus_p 2L_p$ spanned by $J(f,g)$ multiplied pointwise by any of the nine $x_a y_b$. Here $2L_p$ denotes the tensor square. Keep the node frames fixed.

**Claim.** The dual of the rational space of liftable ruling differences, complexified, is
\[
           C=\left(\bigoplus_p 2L_p\right)/W .
\]
Moreover, put $\theta,\eta$ equal to the Kodaira–Spencer classes of two branch changes and identify bivectors with two-forms using a fixed product volume $\Omega$. The primitive measurement on that lift space obtained by restricting $\iota_{\theta\wedge\eta}\Omega$ is represented, up to a common sign convention, by
\[
                  [J(\theta)J(\eta)]\in C .                 \tag{1}
\]
Here the notation includes the choice of branch representatives in $J$. Taking both changes on one side and then on opposite sides is important. The former tests the two extreme tensor types, the latter the full $19\times19$ middle pairing. These are complex coordinates on a map defined on rational cohomology. A list of complex annihilator weights is not itself a list of integral ruling differences.

## Why the lift count is exact

Use the [point blowup](campaign65_conormal.md), $K_Y=3E$, $V=L-2E$. By the [relative sequence](campaign66_inverse.md#what-crosses-a-node) the lift space is the quotient of $H^2(V)$ by ambient and exceptional classes, entirely of type $(1,1)$. By conormal duality as in LXV its dual is the cokernel of
\[
 H^1(V,T_Y|_V K_V)\longrightarrow H^1(V,\mathcal O_V(2L-E)).
\]
The right hand side is evaluation cokernel for $2L$ at the nodes. In fact $H^0(2L)$ consists of biquadrics. All their evaluations are already in $W$ by taking $f=x_bF_a$. We show there are no missing image columns on the left.

Restriction from $H^1(Y,T_Y(L+E))$ is onto because $H^2(Y,T_Y K_Y)=0$ by duality and the vanishing of degree-three cohomology on the product and its point blowup. The former group identifies with $H^1(X,T_X(L))$ by the acyclic exceptional quotient $Q(-1)$ of LXV. Here $Q$ is the universal quotient on each exceptional projective three-space. For a double plane $S\to\mathbb P^2$ the derivative embeds $T_S$ in the pullback of $T_{\mathbb P^2}$ with cokernel the normal bundle of the branch curve supported at ramification. This follows in coordinates by differentiating $w\mapsto w^2$. After twisting by $h$, the cokernel gives septics on the sextic. The pullback term has zero first cohomology, by the Euler sequence for $T_{\mathbb P^2}(1)$ and $T_{\mathbb P^2}(-2)$ using the two summands of the double cover. Thus sextic variations times linear forms generate $H^1(T_S(h))$. Künneth on $X$ supplies the other linear factor. The [LXV coordinate calculation](campaign65_conormal.md#multiplying-a-variation-by-a-section) maps these generators to the columns of $W$. This proves the claimed equality.

There is also a local check on the comparison. A single evaluation vector at $p$ acts on lifts by a multiple of $\delta_p$. Represent the connecting class by taking a local section with that value, cutting it off near $p$, and dividing its Dolbeault differential by the exceptional equation. Its support is an annulus away from the node. Lift this smooth form through the twisted normal map there using a smooth splitting. Its differential is tangent, supported in the same neighbourhood, and represents the second boundary in $H^2(V,\Omega_V^2)$. The resulting functional on $H^1(\Omega^1_V)$ depends only on the local divisor class. In detail the local divisor line bundle on the resolution of the node is determined near the quadric by its restriction. The higher infinitesimal quotients $\mathcal O_Q(j,j)$ for $j>0$ have zero higher cohomology. Formal functions and a small Stein base give $H^1(\mathcal O)=0$ there, and the neighbourhood retracts to the quadric. The functional annihilates $Q_p$ itself since it annihilates ambient restrictions. Thus it factors through the single difference. We will not need its normalization.

## The second boundary computes the reading

Use a cover on which the partial derivatives needed above are units in local frames. For the first change choose local vector fields $a_i$ along the embedding into the product of the weighted projective spaces, carrying the equations to their prescribed changes. For example take $f\,\partial_{x_k}/F_k$ on the first side. These degree-zero homogeneous fields act on the cone, and their differences $\theta_{ij}=a_j-a_i$ are tangent to $X$. Choose $b_i$ for the second variation with differences $\eta$. Use the same sign for both Kodaira–Spencer classes. Write $A_i=a_i l$, $B_i=b_i l$. These are sections of $L$, and along $D$ their differences evaluate $dl$ on $\theta,\eta$. Euler terms proportional to $l$ disappear there.

Restrict the two-form represented by $\iota_{\eta_{jk}}\iota_{\theta_{ij}}\Omega$ to $V$. Under $\Omega_V^2=T_V K_V$ its image in $T_Y|_V K_V$ is the coboundary of the cochain
\[
             C_{ij}= A_i\eta_{ij}+\theta_{ij}B_j .
\]
In this formula pull tangent vectors back by the inverse derivative of $\pi$ and multiply by the canonical section $s_E$ of $\mathcal O(E)$. The inverse derivative has at worst a simple pole, so this convention is regular. Indeed off the exceptional locus, with $\Omega=dl\wedge\omega$, the restriction is contraction into $\omega$ by
\[
    (A_j-A_i)\eta_{jk}-\theta_{ij}(B_k-B_j)=(\delta C)_{ijk}.
\]
The extension uses $K_V=(L+E)|_V$, since the pulled-back volume vanishes to order three and the equation is divided by $s_E^2$. Equality off $E$ therefore gives equality on $V$.

The normal image of the cochain on $V$ is
\[
 \frac{A_i(B_j-B_i)+(A_j-A_i)B_j}{s_E}
   =\frac{A_jB_j-A_iB_i}{s_E}.
\]
This is exactly the first connecting cocycle of the nodal evaluations $A_i B_i$ restricted to $V$. At a node $A_i,B_i$ are independent of the choices of lifts and equal to the stated entries of $J$. Taking the second boundary proves (1). The pairing with a divisor class on $V$ now computes the desired intersection by the projection formula. This computation explains why agreement in the first variation alone loses the action.

## A finite criterion for a nonscalar correspondence

On the target square choose identical holomorphic forms under the specified identification, and use the same primitive $(1,1)$ basis, obtained by contracting the Kodaira–Spencer representatives into those forms. For each basis vector $v$ of $W^\perp$ form
\[
  H_v=J^t\operatorname{diag}(v)J
\]
after trivializing the line fibres. A change of basis or of node frames gives the same test. One can use the full sextic spaces because scaling and plane motions disappear from this bilinear form. The mixed block gives the paired action on primitive $(1,1)$ up to one common nonzero factor. The same-side block for the first surface gives the cup form times the eigenvalue on the holomorphic line, with the corresponding assertion on the second side. Indeed on a surface the contraction by two tangent vectors into its volume times the volume is the wedge of their individual contractions. On the product the mixed contraction contributes the opposite sign when both individual one-forms are put in factor order. Equivalently (1) is the Hessian of pairing the two varying holomorphic lines by the supported class, up to a common sign. Differentiating the isotropic-line equation twice gives the same-side terms, and varying once on each factor gives the mixed one.

It follows that the criterion is **existence of a mixed block outside the complex line of the cup matrix**. One may compute that line by the sextic Jacobian quotient in degree twelve using multiplication of degree-six representatives. To see the normalization without a residue convention, apply the same-side test to the diagonal in ordinary cohomology. The primitive cup product factors through the top Jacobian functional by the pole reduction of the two-form, and that line is unique. Alternatively use the actual primitive cup matrix. Every embedding of $E$ occurs on primitive $(1,1)$ since $m=21/d\ge3$. Thus a field element acting there as a scalar is scalar on all $T$. If a complex linear combination gives a mixed block outside the line, some rational lift must do so since rational lifts span. Lefschetz on $V$ then gives an algebraic correspondence. Conversely a nonscalar action cannot pass as a scalar under this test. No choice of a particular integral ruling vector or diagonal intersection is needed for the existence decision.

For arbitrary smooth pairs one can still use the same-side tests. A rational Hodge map killing the holomorphic line is zero on the transcendental space. Its kernel contains that line and is a rational Hodge substructure, whose orthogonal complement there could only have type $(1,1)$. A nonzero value in one such block therefore detects a transcendental action. For $|\Sigma|\le53$, the first-side block alone already shows that **any nonzero lift space acts transcendently**. In the first plane the columns of $W$ from that side are the degree-twelve Jacobian ideal evaluations times $(y_i/F_i)^2$. Products of sextics give all degree-twelve evaluations times that same unit. These are onto by the [degree calculation](campaign65_conormal.md#two-consequences-of-the-bound). No nonzero dual vector can kill them all.

## A new lower bound on the number of nodes

Assume a rational lift has nonscalar action $b$ on the real multiplication square and let $v$ be its complex coordinates on $C^*$. Put $\lambda$ equal to its real eigenvalue on the distinguished period and use $Q$ for the primitive $(1,1)$ cup pairing. In period coordinates the quadratic expression for $H_v$ is proportional to
\[
  \lambda Q(u,u)+\lambda Q(w,w)-2Q(bu,w)
\]
for the two independent velocities. This also follows directly by taking vectors $\omega+u-Q(u,u)\bar\omega/(2Q(\omega,\bar\omega))$ on the period quadric. The sextic variations span both tangent spaces by [local Torelli](campaign62_incidence.md#why-the-singularities-must-constrain-the-periods). The eigenvalues of $b$ are distinct across embeddings, and none is $-\lambda$, since $b^2$ generates the same odd prime-degree field. The distinguished eigenvalue has multiplicity $m-2$ on the primitive $(1,1)$ part. Therefore
\[
 \operatorname{rank} H_v=38-(m-2)=40-m.
\]

Keep only the $n$ positions where $v$ is nonzero. The diagonal form there is nondegenerate. In the image of the restricted $J$ lies the space $U$ of evaluations of $x_i y_j$, by varying coordinates on the first plane. It lies in the radical of the form restricted to that image by definition of $W$. Therefore the rank is at most $n-2\dim U$, by passage to $U^\perp/U$. This charges each independent projective direction **twice**.

Initially $n\ge33$. Already $\dim U\ge3$ since $x_i y_0$ are independent on the support. Each projection has distinct points and a line meets the smooth sextic at most six times. Hence $n>36$. Now a bilinear form vanishing there gives a sextic normal derivative $\sum c_{ij}x_i F_j$ vanishing on more than 36 points. It is a multiple of $F$, and a smooth plane sextic has no nontrivial infinitesimal projective automorphism. Thus $\dim U=8$ and
\[
  |\Sigma|\ \ge\ n\ \ge\ 56-m =
  \begin{cases}53& d=7,\\49& d=3.\end{cases}
\]
At equality the restricted image equals $U^\perp$, with radical exactly $U$. These improve the earlier 45 and 41 **for nodal sections**. Higher contacts retain the original length bounds. Neither new endpoint is known to be attained for the required action.

## An if and only if test at the two endpoints

Suppose the marked Picard-one square and the stated field have been verified independently. Fix exactly $N=56-m$ ordinary nodes in a rank-three incidence section. The following criterion uses only evaluations. It detects **some generator**, leaving the reading against a specified trace-zero direction as a separate test.

| Field degree | $N$ | Required rank of $J$ | Required rank of $W$ |
|---:|---:|---:|---:|
| 7 | 53 | 45 | 52 |
| 3 | 49 | 41 | 48 |

**A nonscalar supported action exists if and only if the two ranks are as displayed and the unique dependence on the weighted rows has no zero coordinate.** For the last check one can equivalently delete each row of the weighted evaluation matrix in turn and require full remaining row rank.

Necessity follows from the node bound above. Every node must participate. Equality forces the image of $J$ to be $U^\perp$ on the whole support, giving rank $N-8$. The weighted cokernel has dimension at most one by the degree-twelve argument since $N\le53$. It must be nonzero.

Conversely, the rational space of liftable differences is a line by the exact cokernel computation. Choose a rational generator, whose complex evaluation weights therefore have full support. Write $r=\operatorname{rank}J$. A nondegenerate form on $N$ coordinates restricts to an $r$-space with radical of dimension at most $N-r$. Consequently
\[
           2r-N\ \le\ \operatorname{rank}H_v\ \le\ N-16 .
\]
At the indicated ranks both bounds agree. In particular the rank is strictly greater than 19. A scalar on the primitive space, including zero, could give at most 19 by the two-velocity expression. At Picard rank one all products of divisors disappear in the perpendicular projection. Thus the rational lift gives the required nonscalar action, algebraic by the lifting argument. This is a conditional criterion. The table contains **required** ranks, without a geometric instance satisfying them.

There is also a reverse infinitesimal test. In the 46-dimensional slice for the two sextics modulo scales and simultaneous incidence-preserving motion the kernel of $J$ has dimension $m-2$ at equality. Its map to the product of the two period tangent spaces is injective. Indeed the remaining relative projective motions evaluate onto the eight independent directions $U$ by the same coordinate calculation, while period velocities detect all other changes by local Torelli. The image is contained in the radical of the period expression for $H_v$. That radical has dimension $m-2$, consisting precisely of equal velocities in the distinguished eigenspace. Hence the tangent image must fill this entire diagonal subspace. This conclusion concerns first order. Singular equations can still obstruct integration, as the [two branches](campaign66_tangent.md) illustrate on a different locus.
