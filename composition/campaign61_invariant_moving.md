# LXI · A finite orbit below the hypersurface degree is fixed

[Support and monodromy](campaign61_invariant.md) · [Jet certificate](campaign61_invariant_jets.md) · [Quartic control](campaign61_invariant_quartic.md) · [Research question](lxi_hodge/scope.md)

Keep the smooth $X=V(F)$, section $f$, base $D$ and **full** smooth parameter locus $B$ of the support theorem. Assume
\[
 1\le k<d,\qquad d\ge3,\qquad d\le M=(p+1)(d-2),\qquad \dim X=n=2p>0 .
\]
Then every rational middle class with finite monodromy orbit is fixed. The class need not be Hodge. **The section may be nonreduced and $D$ arbitrarily singular.** For primitive rational Hodge classes in this range the local period tests are sufficient to certify support. They also detect failure of support by one finite order on a sufficiently general pencil. This conclusion refers to the specified cohomological support. It provides no cycle in a prescribed realization system.

The key is to change the projective model. The singularities of the base locus need not be isolated. The ambient variety for the moving hyperplanes has only isolated singularities.

## An ambient model with finitely many singular points

Put $e=d-k>0$ and let $\nu_e$ be the Veronese map using all monomials of degree $e$. In the projective cone over its image take the closure $Y$ of
\[
 x\longmapsto [\nu_e(x):F(x)/f(x)]\qquad(f(x)\ne0).
\]
Here the final coordinate scales with degree $e$. The cone away from its vertex is the total space of $\mathcal O(e)$. There $Y$ has the equation
\[
                         F(x)=w f(x).
\]
Indeed the graph closure has dimension $n+1$. The extra fibers over $D$ have combined dimension $n$, hence cannot constitute a component of this Cartier equation in a smooth ambient space. The equation is generically reduced and has no embedded components. The vertex is a limit over $V(f)\setminus X$, which is nonempty since $F$ is irreducible of higher degree. The reduced closure is irreducible and nondegenerate. A containing hyperplane would force a linear identity among the Veronese coordinates or $F=f g$ for a degree-$e$ polynomial $g$.

Outside the vertex a singular point must satisfy
\[
                  f=F=0,\qquad dF=w\,df.
\]
To count such points take the reduced projective locus $Z$ in $D$ where $df$ is proportional to $dF$, including $df=0$. Since $dF$ never vanishes there, the local ratios in $df=b\,dF$ glue to a section of $\mathcal O_Z(-e)$. Indeed the differentials along the zero sets take values in cotangent bundles twisted by $k$ and $d$. This section vanishes on every positive-dimensional component by negativity, for instance by restricting to projective curves through a putative nonzero value. Only finitely many points can have $b\ne0$, and each contributes at most one singular point, with $w=1/b$. This argument discards the entire nonisolated singular locus at which $df=0$ without perturbing the base. The vertex adds at most one point.

Hyperplanes avoiding the vertex have equation $w=-g(x)$, $g\in S_e$. Eliminating $w$ identifies the section with $V(F+fg)$ as schemes, compatibly in families. A section through a singular point off the vertex is singular by the displayed differential test. Thus $B$ is precisely the smooth hyperplane parameter locus in this affine chart.

Use [Di Gennaro–Franco, §3, Theorem 3.1 and Corollary 3.7](https://arxiv.org/pdf/0803.1627#page=6) ([published paper](https://www.numdam.org/item/?id=ASENS_2009_4_42_3_517_0)). For a general pencil of hyperplanes of an irreducible reduced nondegenerate complex projective variety of dimension $n+1\ge2$ with isolated singularities, the orthogonal complement of the invariants in rational middle cohomology of a smooth section is irreducible if nonzero. These are precisely the hypotheses just checked. To see the group comparison explicitly, base a general projective pencil at a general smooth member of the affine chart. In this chart a general affine line through that member surjects on $\pi_1(B)$ by the [radial-line proof](campaign61_invariant.md#one-generic-pencil-suffices) translated to this basepoint. The general pair consisting of a line and such a marked point can meet both open conditions. Restoring a smooth point at infinity to the punctured line does not change the image of monodromy, since the deleted open surjects on its fundamental group. Transport back to $0$ in $B$. We obtain the same orthogonal decomposition
\[
                           H^n(X)=I\perp V
\]
for our family, with $I$ fixed pointwise and $V$ irreducible when nonzero.

The distinction between two results of that paper matters here. The degree hypothesis on generating an ideal sheaf for its principal family theorem is unnecessary for the hyperplane result. In our projective space the scheme cut by $(F,f)$ requires degree $d$ to generate the ideal globally after twisting. In lower degrees only multiples of $f$ occur, which vanish even at points of $V(f)\setminus X$. Similarly [Otwinowska–Saito, Theorem 0.4](https://arxiv.org/pdf/math/0404469#page=2) uses a generating degree $\delta$, a dimension condition and either $d\ge\delta+2$ or a condition on top forms of a section of degree $d-\delta$. With $\delta=d$ there is no such positive residual degree. For $n>2$ even the dimension of this base exceeds $n/2$. Replacing the scheme by its reduction can change the family. We used neither of those ideal-sheaf applications.

## The moving part has infinite monodromy

If a finite orbit had nonzero projection to $V$, that projection would span $V$ by irreducibility. The group would act there through a finite permutation group, and would act trivially on $I$. On a finite étale cover killing the whole monodromy the entire variation would then be constant by [global invariant cycles and strictness](campaign61_invariant.md#what-all-taylor-orders-test). In particular all period differentials would vanish everywhere on $B$.

Here is a direct contradiction, including the exception where every first derivative vanishes at the marked fiber. At a smooth equation $H=F+fg_0$ let $J_H$ be its Jacobian ideal and $R_H=S/J_H$. The partials form a regular sequence of degree $d-1$, so $R_H$ is a graded Artinian complete intersection with perfect product pairing to socle degree $2M=(n+2)(d-2)$. In the [Griffiths description of the period differential](https://people.math.umass.edu/~cattani/ICTP/carlson.pdf#page=25) the indicated component in direction $g\in S_e$ is, up to a nonzero factor,
\[
   (R_H)_{M-d}\ \xrightarrow{\ \cdot fg\ }\ (R_H)_M
\]
from primitive type $(p+1,p-1)$ to $(p,p)$. Indeed differentiating $P\Omega/H^p$ gives $-pPfg\,\Omega/H^{p+1}$ and passage to the graded pieces quotients by the partial derivatives. If $f\notin J_H$, some product $Pfg$ survives. Otherwise $f S_{M-k}=0$ in the ring, since $S_{M-d}S_e$ spans $S_{M-k}$. Multiplying further contradicts the perfect pairing.

For $k<d-1$ membership in $J_H$ is impossible. At $k=d-1$ suppose it held near $g_0=0$ for every multiplier. Write $f=\partial_v F$. For each linear form $\ell$ we would have
\[
                   f=\partial_{v(t)}(F+t f\ell).
\]
The vector $v(t)$ is unique and holomorphic near zero by linear independence of the partials, using any full-rank minor at zero. Differentiating gives $\ell\,\partial_v f=0$ in $R_F$ for **every** $\ell$, since $\partial_{v'(0)}F$ and $f\,\partial_v\ell$ vanish there. Thus $\partial_v f$ is socle or zero. Its degree $d-2$ is below the socle and below any nonzero relation, so $\partial_v^2 F=0$ as a polynomial. In coordinates with $v$ first this makes $F$ at most linear in that coordinate. All its first derivatives vanish at $[v]$ since $d\ge3$, impossible. Some nearby fiber has a nonzero period differential, proving the assertion.

This also gives a quantitative warning. For a polar equation $f=\partial_v F$ all first variations in this family are tangent to coordinate changes. Yet for some $\ell$, $\ell^2\partial_v f$ survives in $R_F$. Otherwise polarization and the perfect pairing would kill $\partial_v f$ already. Pulling back $F+t\ell\partial_v F$ by $x\mapsto x-t\ell(x)v$ leaves, modulo the Jacobian ideal, second coefficient $-\ell^2\partial_v f/2$. The remaining term is $-\ell\,\partial_v\ell\,f$. Thus the full period map has a nonzero second differential in some direction by the same product argument. The first detectable order for an individual class can be much later, as the [degree 33 example](campaign61_invariant_jets.md#the-degree-33-return) shows.

## A single complex character also works below the degree

The same hypotheses give a stronger statement for the holomorphic tests. For any complex middle input, vanishing of every local test is equivalent to membership at zero in
\[
                            I_{\mathbb C}\cap F^p .
\]
In particular for a single complex $(p,p)$ character this tests support directly. This extension does not try to deduce finiteness of a complex isometry group from definiteness.

Indeed the moving part is absolutely irreducible. By [Theorem 3.1 in the same paper](https://arxiv.org/pdf/0803.1627#page=6) it is generated under monodromy by standard tangency vanishing cycles. It is nonzero by the period calculation. Choose one such nonzero rational vanishing direction. Its orbit spans $V$ already over the rationals by irreducibility. Every nonzero vector of $V_{\mathbb C}$ pairs nontrivially with some translate by nondegeneracy. Subtracting the vector from its Picard–Lefschetz reflection in that translate produces a nonzero multiple of the translate. Hence every nonzero invariant complex subspace of $V_{\mathbb C}$ equals the whole.

The invariant part is a constant Hodge structure and the orthogonal projection to the moving part respects Hodge filtration. If all tests vanish, the flat vector belongs to $F^p$ on the universal cover by analytic continuation and the cup pairing. This holds also for its entire monodromy orbit. Any nonzero moving projection would therefore place all of $V_{\mathbb C}$ inside $F^p$ at each fiber. By conjugation this forces pure type $(p,p)$ on that entire part. Together with constancy of the invariant part, this contradicts the nonzero period differential. Conversely the invariant part has constant filtration, giving the reverse implication. The same test applies on a single good line since the translates there span the same representation and a moving part entirely of type $(p,p)$ even at one fiber has that type everywhere by constancy of its Hodge numbers.

This distinction matters to the [degree 33 comparison](campaign61_invariant_jets.md#the-degree-33-return). Equation (4) there gives separate first orders for one complex character and a rational vector. Both are legitimate support tests in this degree range, despite the different deadlines. For the finite-orbit theorem at $k=d$ we keep the rational hypothesis. Even an isometry of a real plane can have infinite orbit, for instance the rotation with cosine $3/5$, which has nonintegral trace and cannot have finite order. The lattice in the definite rational span is an essential step in that proof.

## Independent argument for smooth or nodal base divisors

The same result can be proved here without the hyperplane irreducibility theorem. The extra local assumption only concerns points where $df\ne0$ and $df$ is proportional to $dF$. They form a finite set as proved above. Suppose the intersection there has ordinary double points as a divisor in the smooth chart $f=0$. This includes smooth or nodal section schemes. Components of higher multiplicity elsewhere cause no problem.

**A node away from the base.** A singular point off $D$ must lie in $U=\mathbb P^{n+1}\setminus V(f)$. For fixed $x\in U$, prescribing the singular first jet of $F+fg$ imposes $n+2$ independent linear conditions, since $e\ge1$ and evaluation of the first jet of $g$ is onto. The incidence is an irreducible affine bundle over $U$ of dimension $\dim A-1$. If its projection closure is a divisor, the projection is generically finite and generically unramified in characteristic zero. The kernel of the differential along variations of $x$ with $g$ fixed is the kernel of the Hessian, so the general singularity is an ordinary node. The image tangent hyperplane at a general $g$ has equation $\delta g(x)=0$, from differentiating the value constraint. Distinct singular points would give distinct tangent hyperplanes, since degree-$e$ sections separate points. The general member has only one such point. The divisor cannot coincide with a hyperplane imposing a fixed value at a base point by the same separation. A transverse meridian acts by a Picard–Lefschetz reflection in even dimension by the [Picard–Lefschetz formula](https://public.websites.umich.edu/~dajost/Cubics/Sections/5%20Monodromy%20and%20Lefschetz.pdf#page=5).

**A node at the base.** At a point with $dF=c\,df$, $df\ne0$, one divisor of bad parameters is the hyperplane $g(x)=-c$. Elsewhere on the base no singular member can occur. Near the point use coordinates $u=f,z=(z_1,\ldots,z_n)$ after local trivialization. The equation has the form
\[
                        Q(z)+u\,a(u,z),
\]
where $Q$ is nondegenerate quadratic, by applying the Morse lemma to $F|_{u=0}$. Here $a$ includes $g$. On the hyperplane $a(0)=0$ and the remaining first derivatives of $a$ are free. The total Hessian is generically nonsingular. Its inverse has nonzero $uu$ entry, the quotient of the determinant of the $Q$ block by the full determinant. A transverse perturbation by $t u$ times a unit moves the critical value to exact order two, by implicit differentiation of the critical point equations. With the unit normalized to have value one, the second derivative of that critical value is the negative of this inverse entry. The local discriminant for a single node in the full equation space is a smooth divisor with critical value as coordinate. Hence the meridian acts by the square of a reflection, the identity.

All divisorial meridians generate normally, by spanning a loop by a disk in the affine space and perturbing it away from higher codimension strata and transverse to the smooth divisorial parts. Thus all nontrivial generating reflections are conjugate if any occur. For a finite orbit moved by a generator, its span contains the difference with the reflected vector, a nonzero multiple of the vanishing direction. It contains every such direction by conjugacy. Their span is the orthogonal complement of the invariants by the reflection formula. This complement splits off, since the invariant part is a Hodge substructure containing the ambient line and the primitive polarization is nondegenerate on Hodge substructures. The group is therefore finite on the whole space, contradicting the preceding period calculation. With no nontrivial meridian the whole group would already be trivial. This proves the advertised independent case, and there the off-base discriminant must actually be divisorial.

## A point at which the square rule fails

Replace $Q$ by $z_1^{s+1}+Q'(z_2,\ldots,z_n)$, $s\ge2$, with $Q'$ nondegenerate. A general $a$ on the critical hyperplane has $b=\partial_1 a(0)\ne0$, making the full Hessian nonsingular by the mixed $u,z_1$ term. Use a transverse perturbation $u t$ locally, or $u t$ times a unit equal to one at zero. Write $a_t$ for the perturbed coefficient. The equations give
\[
                z_1=-t/b+O(t^2),\quad u=O(t^s),\quad
                z'=O(u),\qquad a_t=O(u)
\]
at the critical point. Indeed $u\,\partial_1 a_t=-(s+1)z_1^s$, the $z'$ equations have invertible linear part and $a_t=-u\,\partial_u a_t$. Substitution gives critical value of order $s+1$ since $2s>s+1$. Thus a cusp ($s=2$) contributes a reflection, despite its location on the base. Counting base hyperplanes as always invisible is incorrect.

Both powers occur on actual smooth quartic surfaces. In $[z:w:u:h]$ take $f=u$ and
\[
              F=u h^3+u^4+w^2 h^2+w^4+z^m h^{4-m}+z^4
              \quad (m=2,3).
\]
At $h=0$ the plane section is smooth. In $h=1$ the critical values of each quadratic-plus-quartic summand are $0,-1/4$, and those of $z^3+z^4$ are $0,-27/256$. For $u+u^4$ the values are $3u/4$ with $u^3=-1/4$, never rational. So $X$ is smooth. The section $u=0$ has just the indicated node or cusp at the origin. Cubic multipliers supply the required independent value and derivatives. Near the cusp one may absorb the unit in $z^3(1+z)$ by an analytic coordinate change. The general theorem still rules out every finite moving orbit.

## Outside the degree range

On an even-dimensional quadric $F=\sum x_i^2$ take $f=x_0$. The smooth section supports no primitive class by weak Lefschetz. All primitive middle cohomology is of type $(p,p)$ and has rank one, the difference of the two rulings generating its rational line. The line $F+t x_0^2$ has a meridian changing the sign of the first coordinate in its square-root trivialization. The resulting orthogonal reflection exchanges the two components of the maximal isotropic Grassmannian and reverses the ruling difference. This is a finite moving orbit at $k=1<d$, invisible to all local Hodge tests. For cubic surfaces the entire middle cohomology is again of type $(1,1)$, with primitive rank six, so a smooth hyperplane section gives another failure by (1) and the finite-orbit argument. At $d\ge3$ this is exactly the missing positive even dimension and degree with $M<d$.

The reverse test against the transport study is literal here. The rational primitive line can be followed using one sign choice, and even powers of the meridian lose its return obstruction. At the quartic cusp the same parity decides whether the *local* base meridian contributes. Recovering a full support decision also requires the other meridians. The [quartic marked class](campaign61_invariant_quartic.md) separates the first action, a global finite cover and a genuinely infinite orbit by changing the allowed family on one fixed hypersurface.
