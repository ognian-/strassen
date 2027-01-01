# Seventy-eight actual nodes, and why they cannot move far enough

[Incidence test](campaign62_incidence.md) · [Pencils](campaign62_pencils.md) · [Prediction](campaign63_forecasts.md) · [Specialization](sixtythree/nodes.py) · [Data](../artifacts/campaign63/nodes.json)

The necessary contact lengths 41 and 45 are attainable on smooth branch curves, even with both polarized surfaces isomorphic. In the following family **72 specified contacts already exclude a deformation to Picard rank one**. Keeping just one more of the six remaining contacts makes the configuration rigid up to projectivity. This obstructs one proposed construction, leaving the intended rank-one problem open.

## A pair on the same K3

Over $\mathbb C$ use the double planes branched on
$$
 F=x_0^6+x_1^6+x_2^6,\qquad
 G=y_0^6+y_1^6-y_2^6/4 .
$$
A diagonal change of variable identifies the sextics. Use the actual section $x^t y=0$. In the [LXII critical-point equations](campaign62_incidence.md), one needs $y_i=x_i^5$ up to scale, and $b_i x_i^{25}$ proportional to $x_i$, with $b=(1,1,-1/4)$. If $x_0=0$ the two nonzero sixth powers would have to be opposites with different fourth powers. Hence normalize $x_0=y_0=1$. Put $u=x_1^6$, $v=x_2^6$.

* On the torus, $u^4=1,v^4=-4,1+u+v=0$. The solutions are $(\pm i,-1\mp i)$, each giving 36 points. The second branch equation follows since $b_i y_i^6=x_i^6$.
* On the boundary only $u=-1,v=0$ occurs, giving six points.

These are ordinary double points. A tangent to the critical scheme must obey both Gauss equations to first order. Their composite in the affine chart has diagonal derivative 25 on each nonzero coordinate and zero on a zero coordinate, so no nonzero tangent is fixed. Equivalently a null vector of the Hessian of the incidence on the two curves differentiates both tangency conditions and is therefore zero. The double-plane parameters add two nondegenerate squares. Each point has length one.

This is maximal for nonzero diagonal $b$ with Fermat first branch. In the torus $u$ and $-1-u$ have fixed moduli, so two circles give at most two solutions. A boundary pair requires equal corresponding $b_i$. If all three agree the torus has no solution, since three fourth roots of unity cannot sum to zero. Otherwise at most one pair contributes six boundary points.

## Infinitesimal rank, including the last six points

Keep the incidence fixed and vary the pair of sextics. At a node the first variation of the incidence value is proportional to $\dot F(x)+\dot G(y)$, since the two gradients are $6y,6x$. Motion within either curve drops out. Each node has a unique nearby critical point by the invertible Hessian, so these rows are the differentials of actual holomorphic equations. Work on the 54-dimensional product of projective coefficient spaces. The two scaling vectors vanish under this matrix.

On each of the two tori of points take characters of the two free sixth roots. The 28 monomials of degree six split into the three pure powers, 15 two-variable monomials and ten with full support. The second sextic contributes the negative characters since $y_i=x_i^5$. The full-support characters on opposite sides are disjoint, as the complementary exponents would sum to twelve. They give 20 independent columns. Pure powers on both sides give the same rank two from $1,u,v$.

For a pair of indices $a,b$ write $U_a=x_a^6$. The ratio of the two matching columns, on the second side with monomial $y_a^{6-k} y_b^k$ and on the first with $x_a^k x_b^{6-k}$, is
$$
 U_a^{5-k} U_b^{k-1},\qquad k=1,\ldots,5 .
$$
Across the two tori the change in $U_b/U_a$ has order two on 01 and order four on 02 and 12. Thus 01 gives ranks $1,2,1,2,1$, and the other pairs each give $1,2,2,2,1$. Total rank on the 72 points is $20+2+7+8+8=45$. On 01 at $k=3$ the ratio is $-1$ on both tori but $+1$ at every boundary point, where both columns are nonzero. Any one adds rank. The simultaneous projective orbit $(P,P^{-t})$ has dimension eight, since a smooth sextic has no infinitesimal automorphisms, so rank cannot exceed 46. The entire germ retaining at least these 73 specified nodes is the orbit by the implicit function theorem.

## Integrating the one remaining motion

For the 72 torus nodes retain a three-parameter slice, adding $a x_0^3 x_1^3$, $b y_0^3 y_1^3$ and $c y_2^6$ respectively to the equations above. The simultaneous actions multiplying $x_1$ by cube roots, $x_2$ by sixth roots and interchanging 0 and 1, with dual transformations on $y$, preserve every member. There are exactly two orbits among the torus nodes. Within each sign of $u$ the two choices of $x_1^3$ give two orbits under the multiplications. Interchange pairs them across the signs. The two equations for persistence have independent derivatives in $a,c$ since at the same $u$ the values of $x_1^3$ are opposite while $y_2^6$ is unchanged and nonzero. Thus they cut out a smooth curve. The $a,b$ derivatives agree up to opposite sign on the tori and agree on the boundary, so its tangent smooths all six boundary nodes. In particular this curve is transverse to the projective orbit.

Acting by projectivities fills a smooth nine-dimensional germ. The upper bound from 45 independent rows proves this is the entire equisingular germ for these 72 nodes. Each first branch on the slice still has six lines given by roots of $1+t^6+a t^3=0$, with $x_1=t x_0$. On each line the remaining sextic is $x_2^6$, so the double cover splits there. A component has degree one against the square-two polarization. This excludes Picard group generated by that polarization everywhere on the germ.

**Reverse test.** On the original Fermat pair, identify the two surfaces by the diagonal map and match pencils of lines under that map. The graph acts as the identity after identification, on both the genus-two fibre and transcendental part. In the intended Picard-one, odd-prime real multiplication setting the [small-genus obstruction](campaign62_pencils.md) forces every such cross-action on the transcendental lattice to be scalar. The 78-node experiment used a rank-three incidence. A union of the pencil readings cannot be substituted for it. Conversely the actual split lines show why the rank-one hypothesis cannot be imported here. A new search should impose absence of splitting lines before maximizing incidence length, and test whether a smaller collection of the 72 contacts can move off this germ. No residual trace-zero detector has been constructed.
