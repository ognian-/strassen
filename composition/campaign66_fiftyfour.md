# An exact moving 54 and a whole neighbourhood with no transcendental action

[The 78 nodes](campaign63_nodes.md) · [Earlier rank](campaign65_conormal.md) · [Action formula](campaign66_action.md) · [Calculation](sixtysix/fiftyfour.py) · [Weights](../artifacts/campaign66/fiftyfour.json)

**The modular relation lifts.** The node count 54 occurs on an exact stratum, and a ruling difference lifts to a divisor. Its projection to the two polarization perpendiculars is nonzero. Its action on the transcendental spaces is zero. In fact the last vanishing holds for **every** nearby incidence member, regardless of which nodes are smoothed. Thus the inverse search should leave this neighbourhood.

## Two relations over the complex numbers

At the Fermat pair of LXIII use $x=(1,t,z), y=(1,t^5,z^5)$. The boundary has $z=0$, $t^6=-1$. The torus has $t^{12}=-1,\ z^6=-1-t^6$. The gradients are $6y,6x$. Put
\[
 R(t)=t^8-t^4+1 .
\]
Keep the six boundary points and the 48 torus points with $R(t)=0$. These are exactly the primitive 24th roots for $t$ in the torus. In the first plane these 54 positions are the entire reduced complete intersection of the sextic with the homogenized $zR(t)$ of degree nine, since the listed roots are simple and exhaust Bézout. The second plane has the identical description in its own coordinates.

For degree twelve the unique evaluation relation on this complete intersection has weights proportional to
\[
 w(t,z)=\left(t^5 R(t)-z^6 R'(t)\right)^{-1}.
\]
Indeed these are the inverse affine Jacobians up to a common factor. To check directly, for a monomial $t^j z^k$ the torus sum cancels unless $6\mid k$. For $k=6,12$ the sum is proportional to a sum of $p(t)/R'(t)$ with $\deg p\le6$, hence zero by interpolation. For $k=0$ the two parts together give six times the sum of $t^j/((1+t^6)R(t))'$ over all fourteen roots, zero up to degree twelve. The Hilbert series $(1-u^6)(1-u^9)/(1-u)^3$ gives dimension 53 at twelve.

The weights are **the same** on the second plane. On the boundary $t^5=-1/t$ and $t^{12}=1$. On the retained torus $R'(t^5)=R'(t)$ since $t^{12}=-1$ and $t^4+t^{-4}=1$, and $-(z^5)^6/4=z^6$. These weights extended by zeros therefore annihilate both halves of $W$ by the degree-twelve description of [LXV](campaign65_conormal.md#two-consequences-of-the-bound).

Rotate $t$ by a primitive cube root and the dual coordinate inversely. This gives three different 54-support relations. Any two are independent. The rank 76 modulo 457 on 78 rows proves that they span all relations over $\mathbb C$. The rank on each 54 is 53, certified the same way. All modular computations use the displayed equations at a place with distinct roots, and rank upper bounds use actual characteristic-zero identities.

## The projection can be nonzero

The two same-side blocks of (1) vanish on **every** relation by the calculation just given. But the mixed block has rank 16 for each listed relation. Evaluate the 19 monomials of degree six with exponents at most four in each coordinate on both sides. The common factors $1/6$ in the two differentials can be dropped. The finite calculation gives rank at least 16 and two independent matrices. For an upper bound, summing over the six choices of $z$ forces the two final exponents equal, since $y_2=z^5$. Changing $t$ to $-t$ negates the weight, so only opposite middle parities pair. The resulting block sizes are $3,4,5,4,3$, each with consecutive middle exponents. The rank is at most $2+4+4+4+2=16$.

Thus at the central pair the full two-dimensional space of liftable differences injects into the projected image. It acts through algebraic divisor directions. At Picard rank 20 these are real contributions to the primitive projection. They cannot furnish the desired action on $T$.

## Smooth exactly the omitted 24

Set
\[
 A_s(a,b)=a^6+b^6+s(a^4b^2+a^2b^4),\quad
 F_s=A_s(x_0,x_1)+x_2^6,\quad G_{s,c}=A_s(y_0,y_1)+c y_2^6.
\]
At $(s,c)=(0,-1/4)$ the retained torus points form a single orbit under the following incidence symmetries.

* Independently rotate $x_2$ by a sixth root and $y_2$ inversely.
* Negate the middle coordinate on both sides or interchange their first two coordinates.
* Exchange the two planes via $\operatorname{diag}(1,1,d)$ and its inverse, where $d^6=c$ locally.

On the primitive exponents modulo 24 the last two operations give addition of twelve, negation and multiplication by five, which are transitive together. The symmetries persist in the family.

Consequently only one critical value has to be set to zero there. Its $c$ derivative is nonzero since $(z^5)^6\ne0$. Solve analytically for $c(s)$ by the implicit function theorem. Its derivative is $-1/4$ since $t^2+t^4+t^{10}+t^{20}=1+t^6$ on those eight roots. At the four omitted values $t^4=-1$ this sum is $2t^2-2$, different from $1+t^6$. All 24 unwanted contacts open to first order. The six boundary contacts persist since $A_s$ is invariant under $(a,b)\mapsto(-b,a)$ and the tangent covector of a binary zero is the perpendicular direction. Nondegeneracy and compactness give an exact 54-node stratum.

The central lift corresponding to $w$ has zero ruling differences on the omitted quadrics. To justify this implication in the [local comparison](campaign66_action.md#why-the-lift-count-is-exact), every omitted coordinate is nonzero on another rotated weight, so its proportionality constant is nonzero. The same holds at every retained site.

A rational line of lifts therefore persists. Indeed excise small balls about the singularities, identifying the remaining manifolds with boundary along the arc. On a node link the restriction of $H^2(Q)$ is the quotient by the diagonal line, by the circle bundle of $\mathcal O(-1,-1)$. The smoothed ball retracts to a three-sphere and has zero second cohomology. Mayer–Vietoris thus permits exactly the central differences supported on the retained set. The link has zero first cohomology, so there is no further gluing choice. On the resolution one can first subtract the equal bidegrees at all disappearing nodes. Pushforward pairings with ambient degree-four classes agree along this identification, since representatives can be taken to vanish near the balls by relative cohomology. Thus the projected image remains nonzero. The upper bound one also follows from persistence of the 53-row minor.

## A stronger reason to leave this neighbourhood

Trivialize the nearby smooth ambient family differentiably. Transport a finite collection of compact singular cycles in $X\setminus D$ whose images span the image of its fourth homology in $X$. Each stays disjoint from all nearby divisors for sufficiently small deformations. By annihilators the supported subspace at **every nearby member** is contained, under this marking, in the central one. This argument requires no simultaneous resolution.

Every central projected image kills the holomorphic line and its adjoint kills the conjugate line on the other side. The same holds for the central *marked* lines under every nearby supported action $b$. The nearby projection still consists of Hodge maps by the resolution argument of LXII. If $b\omega_1(t)=\lambda\omega_2(t)$, pair with $\bar\omega_2(0)$. The left side pairs to zero and $\omega_2(t)$ pairs nontrivially by continuity. Hence $\lambda=0$ identically for all these maps. The transcendental action vanishes throughout the neighbourhood, also where the Picard ranks change.

**Reverse check.** On the 54-label slice, fix a transverse projective gauge by suppressing the nine pure and linear-change monomials of $F$ and one scaling of $G$. The remaining 46 coordinates have differential rank 43, already on the 54 labels. All three kernel directions are even in every variable. For the upper rank and the even kernel one may use the three columns of perturbations below with $B=x_0^4-x_0^2x_1^2+x_1^4$, $C=x_0^2+x_1^2$, $A=x_0^4x_1^2+x_0^2x_1^4$, written in the coordinates of the indicated side.
\[
    (-2Bx_2^2,Cy_2^4),\quad (A,A-y_2^6/4),\quad(2Cx_2^4,By_2^2).
\]
Direct substitution works using $t^{12}=-1,\ R(t)=0$ and $z^6=-1-t^6$, or $t^6=-1,z=0$. Rank 43 follows by reduction. The local sign group preserves the slice and equations as a set. On the analytic germ a finite group acting trivially on the tangent acts trivially. Average representatives of a basis of the cotangent space to obtain invariant local coordinates by Nakayama and the analytic embedding theorem. Thus the even symmetries persist in this gauge. In particular negating both $x_1,x_2$ with the square root fixed gives a nontrivial symplectic involution. Its noninvariant rational part is algebraic, and nonzero by faithfulness on second cohomology (or the eight fixed points and the Lefschetz formula). This gives an independent obstruction to Picard one on that particular germ.
