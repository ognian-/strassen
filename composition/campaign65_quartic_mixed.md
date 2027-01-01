# Arbitrary equations beyond the last deformable degree

[Old degree-four obstruction](campaign62_quartic.md#why-no-section-of-degree-at-most-four-carries-a-hard-marking) · [Prediction](campaign65_quartic_forecast.md) · [Checks](sixtyfive/quartic_mixed.py)

On the smooth Fermat quartic sixfold $X=V(F)$ use the universal receiver of [LXIV](campaign64_quartic.md). Every nonzero primitive rational Hodge marking must be detected. The fixed section may be reducible, singular or nonreduced. Through degree four we could move $F$ through a fixed base by adding arbitrary multiples of its equation. That argument provides no positive-degree multiplier beyond four.

Here is a test at **every degree from five to eight** for arbitrary coefficients. It also applies on individual factors and hence to some products of degrees nine through eleven. There are genuine new orders even on irreducible quintic equations. The test is necessary. A zero answer at every tested order is not a construction.

## A shrinking tube gives higher tests on the fixed sixfold

Let $f$ be homogeneous of degree $d$ and $D=V_X(f)_{\mathrm{red}}$ a proper section. Write $\Omega$ for the projective homogeneous volume numerator. For every $q\ge1$ and every polynomial $g$ of degree $4-(d-4)q\ge0$, the residue of
$$
                         \frac{f^q g\,\Omega}{F^{q+3}}
                             \tag{1}
$$
pairs to zero with every Hodge class of type $(3,3)$ supported on $D$. This remains true for any degree-compatible numerator vanishing to order at least $q$ in the ambient space along each such supporting piece. For a union we can require the vanishing separately or use different representations of the same residue functional on different pieces.

To see this, lift the supported class in homology to smooth projective resolutions of the components of $D$. Rationally this is possible on the image in $H_6(X)$ by the [weight argument for supported classes](campaign62_quartic.md#price-of-a-common-detector). Explicitly the lowest weight of the homology of a proper variety is the image of the term of simplicial degree zero in a smooth proper resolution. For component resolutions this also follows from the resolution sequence with exceptional locus by induction on its dimension, lifting cycles on a lower stratum through a generically finite multisection and dividing by its degree. Strictness of weight passes this image to the pure target. Semisimplicity of polarizable pure structures lets us choose the lift of type $(-3,-3)$ in homology. Fix one resulting holomorphic map $\pi:\widetilde D\to X$. Its lift is dual to a smooth closed form of type $(2,2)$ on the resolved fivefold. Thus in the tube formula only the horizontal $(3,3)$ component after the circle integral can contribute.

Take the smooth complex normal line of $X$ in $\mathbf P^7$, with any smooth Hermitian metric. Use a smooth tubular parametrization with its normal derivative an isomorphism onto the normal space. Pull its circle of radius $\epsilon$ back along $\pi$. On local charts, $|F|$ is bounded below by a uniform positive multiple of $\epsilon$ for small radii. The numerator polynomial is $O(\epsilon^q)$. One angular derivative of the parametrization costs $O(\epsilon)$. Each horizontal antiholomorphic derivative entering the holomorphic ambient form costs another $O(\epsilon)$ since its value at radius zero is the derivative of the holomorphic $\pi$ in that direction. This last assertion concerns its holomorphic coordinate components. Frame derivatives still have the same bound. Compactness gives a finite chart estimate. Hence the relevant component of the tube integrand is
$$
                         O(\epsilon^{q+1+3-(q+3)})=O(\epsilon).
$$
The tube integral is independent of the small radius by closedness and the oriented Thom boundary. It vanishes. This proof uses neither a smoothing of $D$ nor an extension of a presumed cycle to a different quartic.

### The receiver in polynomial coordinates

The [plane span](campaign62_quartic.md#why-the-whole-hodge-space-is-available-to-the-tests) is the entire degree-eight Jacobian space
$$
                 R_8,\qquad R=\mathbf C[x_0,\dots,x_7]/(x_0^3,\dots,x_7^3).
$$
Consequently universality forces the middle component of (1) to vanish. For $q=1$ the result is $fg=0$ in $R_8$ for every $g$, hence $f\in(x_j^3)$ whenever $d\le8$. Indeed complete one surviving monomial of $f$ to degree eight by a monomial keeping every power at most two. The other monomials cannot cancel that term. This excludes every equation outside a proper linear subspace, even with no control over singularities.

At higher orders the following exact reduction tests the middle component. For each exponent vector $b$ of $f^qg$, write $b_j=4k_j+e_j$, $0\le e_j\le3$. Discard the term if any $e_j=3$ or if $\sum e_j\ne8$. Otherwise accumulate in coordinate $e$ its coefficient multiplied by
$$
                         \prod_j\prod_{h=1}^{k_j}(b_j+1-4h).
                         \tag{2}
$$
For a surviving term there are $q-1$ reductions. Their common nonzero denominator is $4^{q-1}(q+2)!/3!$. This follows by reducing a power at least three against $\partial_j F=4x_j^3$ and differentiating the remaining monomial. A third power at the last reduction gives zero. Equivalently a character with $e_j=3$ is trivial on one site and supplies no primitive class. The remaining lines have their fixed Hodge types by the diagonal character description of the Fermat fiber, so a pole other than four cannot contribute. No arbitrary choice of a splitting of a Hodge filtration is needed.

In particular for $d=5,6$ write $f=\sum x_i^3 l_i$. The second test forces
$$
                            \sum_i x_i^2 l_i^2=0\text{ in }R.
$$
Indeed reduce $\sum x_i^3 l_i fg$ once. Terms still containing $f$ or an undifferentiated cube vanish in $R$. The surviving scalar is three times the displayed sum times $g$. Apply monomial completion again. The test does not depend on the decomposition of $f$. It has degree six or eight. For a quintic the third and fourth tests also apply.

## All four orders are needed on quintics

Use five of the variables $x,y,z,w,v$ and let $B=z(x^3y+i y^3 x)$. In each row add $w^4 v$ to the displayed polynomial. This makes the polynomial irreducible over $\mathbf C$ since it is linear primitive in $v$ and its constant coefficient is coprime to $w$. The last column gives the coefficient at $(xyzw)^2$ from (2), before the common denominator.

| Part before adding $w^4v$ | First order rejecting | $g$ | Coefficient |
|---|---:|---|---:|
| $x^2 y^2 z$ | 1 | $zw^2$ | 1 |
| $x^3 y z$ | 2 | $w^2$ | 3 |
| $B+x^4 w$ | 3 | $w$ | 36 |
| $B+x^4 z+z^3w^2$ | 4 | 1 | 432 |

For the last row the first possible contribution from the $x^4 z$ perturbation at order three has a third power of $z$, killing it before multiplication or sending it to the wrong Hodge type after multiplication. At order four the added $z^3 w^2$ feeds that slot once more. The terms with two copies of $x^3 y z$ or two copies of $i y^3 x z$ have a difference of reduced weights $(21-9)\cdot3$, multiplied by twelve orderings. The [producer](sixtyfive/quartic_mixed.py) checks every earlier monomial test in the eight-variable box, including all $g$ and all output characters. The same second-order control works in degree six using $xyz$ on three fresh sites multiplying a fourth site's cube. The first test has no effect on a single polynomial of degree nine or more. At degree eight even $f=\sum x_i^8$ passes the only order. Its section is smooth since proportional gradients would force the same nonzero fourth power on all active sites, impossible on $X$. It supports no primitive class by weak Lefschetz. So these new tests are incomplete even at the last applicable degree.
## A mixed obstruction with arbitrary quadratic coefficients

Here is a test where **the quadric on all eight sites is completely unrestricted**. Up to eight linear sections use a common set $A$ of four sites. Their coefficients are arbitrary. A single additional quadratic form $Q$ cannot make the installation universal. In particular this rules out mixtures at total degrees eight, nine and ten, including the dense case in which every one of the six pairs in $A$ occurs and two repeated phases are allowed. The four-site assumption on the linear terms is important.

We can assume $Q$ irreducible since [ten arbitrary linear factors](campaign63_quartic_lists.md) already fail. Write $B=A^c$, split polynomial degrees as $(j,8-j)$, and put $R^A=\mathbf C[x_i:i\in A]/(x_i^3)$ with analogous notation for $B$. Each has top degree eight. Use the socle pairing, so an input in degree $(6,2)$ tests the sector $(2,6)$. By [the hyperplane formula](campaign62_quartic_linear.md) the installed linear supports at the latter sector have their active quadratic part contained in the span $E$ of at most eight binary cone forms
$$
                      x_i^2+\kappa x_i x_j+\kappa^2 x_j^2,\quad i,j\in A,
                     \qquad \kappa^4=-1.
$$
Only a two-site pair can fit at active degree two. A triple costs at least three, and using all four sites already costs four. None sees the top word of degree $(8,0)$ either. Individual contributions can be projected to these sectors since the whole Hodge space is the Jacobian box, and the supporting space of the union is the sum.

Take arbitrary $G\in R^A_6$ killing $E$. There are at least two independent choices by $\dim R^A_2=10$. The three bidegrees of $GQ$ are $(6,2),(7,1),(8,0)$, so it kills all the linear supports. By (1) with $q=1$ it also kills the quadratic support. Thus universality forces $GQ=0$ in the box for every such $G$. In particular the pure $B$ part of $Q$ is zero. Write the rest as
$$
                         Q=Q_A+\sum_{j\in B}x_j L_j(x_A),\quad
                         U=\langle L_j:j\in B\rangle .
$$
Perfect pairing in the active box gives
$$
                            U R^A_1\subset E .                    \tag{3}
$$
Indeed $G L_j$ pairs to zero with every active linear form.

Next use the top word. Some supported vector $P$ of the quadratic must have nonzero coefficient at $\prod_{i\in A} x_i^2$, since the linear sections never do. By [Betti conjugation and the first test](campaign64_quartic_diagonal.md#a-quick-obstruction-before-counting-any-nodes) it satisfies $\bar Q(L)P=0$ with lowering operators that decrease a positive exponent by one, with unit coefficient. In its output of degree $(6,0)$ the contribution from that top word is the nonzero scalar times $\bar Q_A$ acting down from the top. Every other contribution must come from bidegree $(7,1)$, and belongs to $\bar U R^A_1$ acting down from that same top word. Acting down by any active quadratic identifies that ten-dimensional space with $R^A_6$ by complementing exponents. Consequently
$$
                              Q_A\in U R^A_1 .
$$
So $\dim U\ge2$ by irreducibility. Dimension at least three is impossible in (3), since even three independent variables times all linear forms span nine independent quadratic forms.

It remains to exclude $\dim U=2$. Then $UR^A_1$ has dimension seven. Project the four coordinate linear forms to $W=R^A_1/U$, a plane, writing $\bar x_i$ for their images in this paragraph. All cone forms project to a space of dimension at most one in $\mathrm{Sym}^2 W$. Every coordinate occurring in any member of $U$ is incident to all three other sites in the cone graph, since $x_j L$ in (3) contains the cross term $x_i x_j$ when $i\ne j$ and $L_i\ne0$. At least one edge has two **distinct** phases since six single edges cannot supply the needed seven dimensions.

* Suppose some edge has independent projected endpoints. Its projected cone form is nondegenerate. A repeated edge cannot have independent endpoints since the two projected quadratic forms would be independent. Its dependent endpoints must send both forms to zero, since an image of rank one cannot be proportional to the nondegenerate form. But the two binary forms at distinct phases have no common projective zero. Their root ratios would require a nontrivial cube root to be a fourth root of unity. Hence both endpoints project to zero. A zero endpoint lies in $U$ as a coordinate, so it is adjacent to a nonzero endpoint elsewhere. That gives the forbidden rank-one image.
* If every edge has dependent projected endpoints then every coordinate occurring in $U$ projects to zero, since otherwise all its neighbors would lie on the same line. At least two coordinates project to zero. The other two must be independent. Both are adjacent to a zero endpoint, so two independent squares occur in the image. This is again impossible.

Thus even permitting the mixed terms to use four fresh sites cannot buy the missing support at that cost. This argument is sensitive to actual geometric cone phases and to the conjugate annihilator. The first-order dimension count alone would allow the seven-dimensional candidate in (3).

## More than one arbitrary quadric

A direct test for **six linear factors and two arbitrary quadrics** is as follows. Suppose the linear equations use just a common three-site set $A$. In the active degree-two space of dimension six let $E$ again denote their span of binary cone forms. If $\dim E<6$ and the installation succeeds, the two outside restrictions $Q_{1B},Q_{2B}$ on the other five variables must satisfy
$$
                         Q_{1B} Q_{2B}=0\quad\text{in }R^B_4 .
$$
Indeed take a nonzero $G\in R^A_4$ orthogonal to $E$. Then $GQ_1Q_2$ kills both additional supports by (1), and the linear supports by active degree, as the active top is now six. Its component at $(4,4)$ gives the assertion. This excludes every coefficient choice for which a surviving square-free four-letter product has nonzero coefficient, for instance $Q_{1B}=x_3x_4$, $Q_{2B}=x_5x_6$, with arbitrary terms involving $A$. Even allowing two arbitrary mixed quadrics does not improve the answer on this open family. The test on the outside restrictions is computable by ordinary multiplication, requiring neither genericity elsewhere nor any listed diagonal form.

If $E$ has dimension six all six purchases must be binary cones. They then see at most six of the seven directions of active degree three for each outside assignment. For any nonzero $G\in R^A_3$ killing those six, take $G x_j$ in place of the old $G$ for $j\in B$. If the mixed part of $Q_1Q_2$ with active degree one is zero in the box, the same obstruction follows. Indeed there is now no degree-four active term, the degree-three term is invisible, and all higher terms miss. Requiring $x_j Q_{1B} Q_{2B}=0$ for every $j$ forces the original product to vanish by monomial completion. This includes arbitrary sums of separate active and outside quadratic forms. It also includes opposite mixed parts in equations $Q_1=C+D$ and $Q_2=C-D$ with common outside part in $C$ and $D$ purely mixed. If $C_B=x_3x_4+x_5x_6$ the outside square has a square-free coefficient two and excludes success even for this six-dimensional $E$.

These statements do not classify six to eight hyperplanes spread over the eight sites. The two-quadric test has additional exceptions when the indicated outside multiplication vanishes or when both the six-dimensional case and a nonzero first mixed layer occur. We retain the unrestricted interval **5–11**. The first untested single degree in the tube argument is nine and the first price where the known product succeeds is eleven. The important distinction is that the tests constrain *arbitrary* coefficients before choosing any finite alphabet, yet leave a nonlinear system on the remaining coefficients.
