# Detecting and carrying a marked class on the fixed Fermat quartic sixfold

[Predictions](campaign62_quartic_forecast.md) · [Hyperplane classification](campaign62_quartic_linear.md) · [Inverse from signed rows](campaign62_quartic_rows.md) · [Primitive lattice and three actual meridians](campaign62_quartic_loops.md)

The initial pilot after [the seven-branch study](campaign61_collapse.md) is preserved below. The status table incorporates the new LXII proofs and exact finite certificates in the linked chapters. The original upper bound of thirteen and linear-list lower bound of nine remain as independent controls. All results are deductions for review, with no literature-priority claim.

**The new information runs in both directions.** The node incidence gives deletion identities. After unequal motion, the same identities specify exactly which weighted sections can realize a prescribed row. A desired signed sum can require fewer directions than its two named terms. The pole tests on linear sections recover a system of pair and triple invariants. Its generators in turn supply actual coordinates trivializing the complement forms. On the smooth fivefold the third meridian realizes the signed central braid continuation in a quotient. The original motion retains an extra vector, measurable after the center has been forgotten.

**There is a strict gap on this fixed variety.** Every nonzero primitive rational Hodge vector can be detected by a single hyperplane. A nonempty Zariski open set of rational markings cannot be supported by *any* proper section of degree at most four, even a reducible or nonreduced one. The gap persists for inputs explicitly selectable as signed rational combinations of linear planes. The [new construction](campaign62_quartic_linear.md) gives a single irreducible degree-12 equation carrying all these classes. The lower bound uses the return around a loop even after the local Hodge equations vanish identically.

| Decision on this sixfold | Section price or bound |
|---|---:|
| Detect any given nonzero primitive rational Hodge vector, choosing the hyperplane after the vector | 1 |
| Carry the marked ruling difference $\gamma$ | 2 |
| Carry a generic rational Hodge marking as specified below | 5 to 12 |
| Choose one equation detecting **every** nonzero primitive rational Hodge vector in advance | 5 to 12 |
| Choose a list of linear sections detecting every such vector | 10 to 12 |
| Same fixed list using just the seven coordinate pairs through label zero, with the four phases for each | exactly 15 |

The last two prices count separate hyperplanes, each exposing its entire restriction. The first four count polynomial degree. For individual scalar pairings with fixed rational homology classes, a universal linear test needs 1,107 independent rows. These prices concern different information. With ordinary double points required, adaptive linear detection still costs one and requires at least 27 nodes. A section carrying all 26,880 named coordinate matching planes has exact cost twelve. Both conclusions follow from the [new linear study](campaign62_quartic_linear.md).

## Setup and detection

Let
$$
 F=\sum_{i=0}^7 x_i^4,\qquad
 X=V(F)\subset\mathbf P^7_{\mathbb C},\qquad h=c_1(\mathcal O_X(1)).
$$
Use rational Betti cohomology. Write $V$ for the primitive rational Hodge classes of degree six. For a proper nonzero section with reduced support $i:D\hookrightarrow X$ put
$$
 S_D=\ker[H^6(X)\longrightarrow H^6(X\setminus D)],\qquad W_D=S_D\cap V .
$$
No smoothness of $D$ is assumed. The detection condition is $i^*\alpha\ne0$, the support condition is $\alpha\in S_D$. For $\alpha\in V$,
$$
 i^*\alpha\ne0\quad\Longleftrightarrow\quad
 \exists\beta\in W_D\quad \int_X\alpha\,\beta\ne0 .
$$
Indeed evaluation on $H_6(D)$, localization and duality on **smooth $X$** identify the available pairings with those against $S_D$. The latter is a rational Hodge substructure. Its ambient part can be removed since $h^3$ is supported over $\mathbb Q$ by intersecting the section with two hyperplanes and dividing by its degree. A nonzero rational morphism of the remaining Hodge structure to a Tate line splits by polarizability. This gives the stated witness. The primitive polarization is negative definite on the real $(3,3)$ part by Hodge–Riemann. Therefore the restriction detects **every** nonzero member of $V$ precisely when $W_D=V$. For a finite list replace $W_D$ by the sum of the available spaces. A nonzero rational perpendicular exists if that sum is proper.

Here rational refers to Betti coordinates and the coefficients of cycles. The equations of their components are allowed over $\mathbb C$. The pilot uses singular sections including cones whose vertex is worse than a node. See the [subsequent nodal construction](campaign62_quartic_linear.md#requiring-ordinary-double-points-still-permits-price-one) for the additional ordinary-double-point requirement.

## Why the whole Hodge space is available to the tests

Use the [Fermat character description of Shioda and Katsura](https://projecteuclid.org/journals/tohoku-mathematical-journal/volume-31/issue-1/On-Fermat-varieties/10.2748/tmj/1178229881.pdf), equivalently the primitive residue basis of the Jacobian ring
$$
 R=\mathbb C[x_0,\ldots,x_7]/(x_0^3,\ldots,x_7^3).
$$
A primitive complex $(3,3)$ coordinate is a monomial $x^e$ of degree eight with $0\le e_i\le2$. Its character under diagonal fourth roots has entries $e_i+1$ because of the volume factor. It is convenient to write $v_i=e_i-1$ with $v_i\in\{-1,0,1\}$ and $\sum v_i=0$. There are equally many plus and minus signs, and an even number of zeros. Thus one may pair the eight sites so that $v_i+v_k=0$ on every pair. The complex dimension is
$$
 [z^8] (1+z+z^2)^8=\binom{15}{7}-8\binom{12}{7}+28\binom97=1107.
$$

For a pair $(i,k)$ put $x_i=\lambda x_k$ with $\lambda^4=-1$. The product decomposition
$$
 x_i^4+x_k^4=(x_i-\lambda x_k)
   (x_i^3+\lambda x_i^2x_k+\lambda^2 x_ix_k^2+\lambda^3x_k^3)
$$
has two-row Jacobian determinant $4\lambda(x_i^2+\lambda x_ix_k+\lambda^2x_k^2)$. The complete-intersection period formula of [Villaflor Loyola, Theorem 1.1](https://arxiv.org/pdf/1812.03964#page=1) gives the product of the four determinants up to a common nonzero residue normalization and the permutation sign for the ordered pairs. This represents the primitive part $[P]-h^3/4$ of the resulting projective three-plane. The pairing of its vector with the chosen character can be read by using the complementary monomial in the perfect socle pairing. Both complementary orientations occur with nonzero coefficient. Varying the phases on each pair gives a three-column Vandermonde matrix of full rank. The complex span contains every prescribed degree-eight monomial. Since the plane classes and their ambient corrections are rational Betti classes, their rational span already has dimension 1107. In particular
$$
 \dim_{\mathbb Q}V=1107,\qquad \dim_{\mathbb Q}\operatorname{Hdg}^6(X)=1108 .
$$
The extra direction is $h^3$. This equality of the complex middle type with the complexification of the rational Hodge space uses the explicit planes. It need not hold on another Fermat variety. The other primitive types on this sixfold have dimensions $1,266,266,1$, obtained from $R_0,R_4,R_{12},R_{16}$. The full primitive middle rank is 1641.

Every nonzero $\alpha\in V$ thus pairs nontrivially with some plane $P$. Any one of its four defining hyperplanes cuts a singular cone on $X$ containing $P$, so detects $\alpha$. A concrete check is the [signed ruling difference](campaign61_collapse_cycles.md#the-supported-lattice-and-the-signed-plane). Its [16 positive planes](campaign61_collapse_pencil.md#the-full-pencil-and-the-order-of-the-decision) each pair by $-8$, whereas its minimum carrying degree is two by [the annihilator and tangent calculation](campaign61_rulerframe.md#all-minimum-equations).

## The open set of hard markings

Use the residue identification $V_{\mathbb C}=R_8$ and let $P$ denote the polynomial coordinate of a marking $\alpha$. Impose two conditions.

1. Multiplication by $P$ maps $R_4$ isomorphically to $R_{12}$. Both have dimension 266.
2. The stabilizer of $\alpha$ in the projective monomial group $G=(\mu_4^8/\mu_4)\rtimes S_8$ is trivial.

The first open condition is nonempty. The example $P=(\sum x_i)^8$ follows from the strong Lefschetz property of a monomial complete intersection. Here is a proof in these coordinates. On $\{1,x,x^2\}$ take $E$ to be multiplication by $x$, $H x^j=(2j-2)x^j$ and $L x^j=j(3-j)x^{j-1}$. These give $\mathfrak{sl}_2$ with $[E,L]=H$. On eight tensor factors the summed $E$ multiplies by $\sum x_i$ and $H$ has weight $2k-16$ on $R_k$. By the weight strings of finite-dimensional $\mathfrak{sl}_2$ representations, $E^8$ identifies weights $-8$ and $8$. The first condition also gives injectivity on every $R_k$, $k\le4$. Multiply any nonzero input by a monomial completing one of its surviving terms to degree four. Distinct terms cannot collide after adding the same exponent vector.

For the second condition the action is faithful. A permutation moving any label moves some character having a single $1$, a single $3$ and six $2$ entries in the *character* convention. A diagonal transformation acting trivially must have all coordinate multipliers equal, by comparing these characters to the all-$2$ character. Faithfulness on the complexification implies faithfulness on the rational marking space. Thus every nonidentity fixed space is a proper subspace and the finite union may be avoided.

Both conditions hold simultaneously for a nonempty Zariski open set with Zariski dense rational points. Importantly, the symmetric Lefschetz example is only a witness to the first open condition. It need not meet the second or be in the designated rational normalization. For a finite specification choose a rational basis of the primitive plane classes above. In these coordinates multiply the nonzero determinant polynomial by one nonzero entry of $(g-I)\alpha$ for each $1\ne g\in G$. This is a nonzero polynomial of degree at most $N=266+4^7\cdot8!-1$. The grid $\{0,\ldots,N\}^{1107}$ contains an allowed point by univariate interpolation successively. This proves existence with signed plane recipes and supplies a finite test, without claiming that the large grid has been enumerated. Multiplying by four clears the ambient quarters in the integer-coordinate construction.

## Why no section of degree at most four carries a hard marking

Write $S=\mathbb C[x_0,\ldots,x_7]$ and $J=(x_i^3)_i$. Suppose $D=V_X(f)_{\mathrm{red}}$ supports a marking as above, with $f\in S_k$ representing a nonzero section, $1\le k\le4$. We vary **the ambient sixfold through this fixed base** in this argument. We will return to moving sections on the fixed sixfold below.

### What follows from the stable kernel

Every smooth member of the family $F+fg$, $g\in S_{4-k}$, contains this same $D$. Over a trivialized interval along a path through smooth fibers the inclusions of $D$ are homotopic. The maps of $H_6(D)$ to the degree-six homologies consequently have constant kernel under transport. By strictness of maps of mixed Hodge structures, their images are the same Hodge quotient of one fixed source, with the same duality twist upon passage to middle cohomology. Thus the marked vector remains Hodge, and **every** loop fixes the individual vector. This is the necessary direction of [support as fixed part](campaign61_invariant.md#support-is-the-fixed-part). There is no assumption of smoothness or reducedness of the equation on the base.

Consider any such marked path analytic near zero, possibly after pulling back by analytic coordinate changes equal to the identity at zero. This last operation preserves both the Hodge condition and the initial marking. If its equation is
$$
 F_t=F+t^r Q+O(t^{r+1}),\qquad r\ge1 ,
$$
then $Q\in J_4$. Indeed pair the flat marking with the residues of $N\Omega/F_t^3$ for all $N\in S_4$, where $\Omega$ is the homogeneous volume form. They are in $F^4$ of the Hodge filtration. The coefficient at order $r$ in the period is the pairing with the residue of $-3QN\Omega/F^4$, by expanding on a fixed tube. Lower pole terms have zero pairing with the marking. The [Griffiths residue description reviewed by Sertöz](https://arxiv.org/pdf/1803.08068#page=9), together with the [residue product formula of Villaflor Loyola, Proposition 6.1](https://arxiv.org/pdf/1812.03964), identifies this pairing with a common nonzero multiple of the socle pairing. Thus
$$
 [PQN]_{x_0^2\cdots x_7^2}=0\quad\text{for all }N .
$$
Here products are taken modulo $J$. Hence $PQ=0$ in $R_{12}$, and the first open condition gives the assertion. This argument concerns the first order left after lower coefficients of the *equation* have been removed. Applying a first variation separately to arbitrary higher derivatives without that removal would be invalid.

### The second and third orders leave only special pencils

First take the straight lines $F+tfg$. Since $fg\in J_4$ for every $g$, the same monomial completion argument yields $f\in J_k$. This excludes $k=1,2$.

Write $G=fg=\sum_i x_i^3 l_i$, with $l=Lx$ linear. In $F+tG$ substitute $x-tl/4$ for $x$. The linear term disappears. The quadratic coefficient in $t$ is
$$
 -\frac38\sum_i x_i^2 l_i^2-\frac14\sum_i x_i^3 (L^2 x)_i .
$$
It belongs to $J_4$. For a cubic $f=\sum a_i x_i^3$, choose $g=x_j$ so $l_i=a_i x_j$. The monomial $x_i^2x_j^2$ forces $a_i^2=0$ for every $i\ne j$. Vary $j$ to exclude this case.

For a quartic take $g=1$ and write $l_i=\sum b_{ij}x_j$. The coefficients on $x_i^2x_jx_k$ for distinct labels force at most one nonzero off-diagonal entry per row. Those on $x_i^2x_j^2$ force $b_{ji}^2=-b_{ij}^2$. Thus the off-diagonal entries group into disjoint reciprocal pairs. Precompose the transformed path by $I+t^2 M$ to remove the entire second coefficient. This is possible since every element of $J_4$ is a derivative of $F$ along a linear change. It has no effect on the third coefficient because the first coefficient already vanishes. The third coefficient, modulo $J_4$, is
$$
 \frac18\sum_i x_i l_i^3+\frac3{16}\sum_i x_i^2 l_i (L^2 x)_i .
$$
For one pair write $x=x_i,y=x_j$, $l_i=d x+b y$, $l_j=\mu b x+e y$ with $\mu=\pm i$ and $b\ne0$. At $x^2 y^2$ the second sum cancels by $1+\mu^2=0$. The coefficient is $3b^2(d-e)/8$, so $d=e$.

### A marked return excludes every surviving proper pencil

The original pencil now consists of singleton blocks $(1+dt)x^4$ and binary blocks
$$
 A(x^4+y^4)+B(x^3y+\mu xy^3)
 =(x^2+\mu y^2)\big(A(x^2-\mu y^2)+Bxy\big),
 \qquad A=1+dt,\quad B=bt .
$$
A sum in disjoint variables is smooth projectively exactly when each block is smooth away from its origin. This follows by the separated gradient equations and Euler's identity. We exhibit actual trivializations along paths in the smooth locus.

For a binary block take the coordinate $x/y$ and $r^2=-\mu$. The fixed roots are $r,-r$ and the moving roots $u,v$ satisfy $uv=r^2$ when finite. Consequently the ordered cross ratio $(r,-r;u,v)$ equals $-1$, extending by continuity across a smooth $A=0$. The moving discriminant $B^2+4\mu A^2$ has two distinct projective roots, at least one finite. Each is a simple discriminant zero of the moving pair where it meets one fixed root. At $A=0$ with $B\ne0$ the moving roots are $0,\infty$ and there is no collision.

On a path order the moving roots by continuation. The unique projectivity carrying the first three ordered initial roots to the current ones takes the fourth as well. Choose a continuous linear lift starting at the identity, and a continuous fourth root of a scalar to normalize the transformed binary form to its initial value. Do this for every block, taking $(1+dt)^{-1/4}$ for singleton coordinates. Thus the block diagonal change $C(t)$ satisfies $F_t(C(t)y)=F(y)$ along the path and $C(0)=I$. This also works holomorphically on sufficiently small disks. In particular these pencils pass **all** local Hodge tests for the marking.

A based positive meridian around a finite discriminant zero of one binary block interchanges its two moving roots and fixes the other two. Thus the projective return on that block is nonidentity. Other blocks may degenerate over the same puncture, but they cannot undo that action on the chosen pair. The whole return preserves $F$ and is projectively monomial. In fact the Hessian determinant is proportional to $\prod x_i^2$, so a linear symmetry permutes the coordinate hyperplanes and its nonzero entries are fourth roots of unity after normalization.

If there are no binary blocks, the $d$'s cannot all be equal since $f$ would be a multiple of $F$. Choose a nonzero $d$ occurring on a nonempty proper subset. A positive meridian about $-1/d$ returns those point coordinates by the factor $-i$ and the others by $1$. This again gives a nonidentity element of $G$. On cohomology the transport of the initial marking is inverse pullback by the point return. Either convention has the same fixed vectors. The second open condition now contradicts the stable-kernel conclusion. This proves the claimed lower bound, including proper quartic equations with singular base.

The distinction has an immediate control. For $f=x_0^4$ the pencil is locally constant up to the displayed coordinate change and its return is a single coordinate quarter-turn. Its reduced section is smooth. Primitive support on that section vanishes by weak Lefschetz and duality. A test of local periods alone would accept every marking here.

## Price of a common detector

We now vary sections on the **fixed** $X$. A list observes all the individual restrictions. The list is universal exactly when its supported Hodge spaces span $V$. The product equation then carries that entire span. More generally the supported image of a finite union is the sum of the supported images over $\mathbb Q$. In Mayer–Vietoris the obstruction for two pieces maps to $H_5$ of their proper intersection, of weights at least $-5$, whereas only weight $-6$ can contribute to $H_6(X)$. Strictness gives the assertion by induction. Taking rational Hodge vectors commutes with the resulting surjection of polarizable pure structures by splitting. No claim about an integral lattice follows from this weight argument.

### What one hyperplane can read

For $\ell=x_i-\lambda x_k$ with $\lambda^4=-1$ the space in the residue coordinates is
$$
 (W_{V_X(\ell)})_{\mathbb C}
 =\langle x_i^2+\lambda x_i x_k+\lambda^2 x_k^2\rangle\otimes R^{(6)}_6 ,
$$
where the second ring uses the remaining six variables. Inclusion from right to left follows by the plane construction, varying the other three pairs. This already gives 141 dimensions. We prove equality and bound every competing hyperplane at the same time.

Suppose $\ell$ has $t$ active variables. For every $P$ of a supported Hodge class, the first period test above gives $P\ell g=0$ in $R_{12}$ for all cubics $g$. Completion of monomials from degree nine to twelve gives $P\ell=0$ in $R_9$. This step uses no invertibility assumption on $P$. Rescale the active variables over $\mathbb C$ to bring $\ell$ to their sum in the truncated ring. The same weight strings as above on these $t$ variables make multiplication by $\ell$ injective below their middle degree $t$. Separate the inactive monomials, so every term of a surviving class has active degree at least $t$. Betti conjugation interchanges each character with its inverse, taking $e_i$ to $2-e_i$. Rational Betti reality thus forces active degree exactly $t$. This argument uses the original character basis, with rescaling only for computing the kernel. On that middle degree multiplication surjects to degree $t+1$ by the same strings. With $C_t=[z^t] (1+z+z^2)^t$ the resulting dimension bound is
$$
 \big(C_t-[z^{t+1}] (1+z+z^2)^t\big) C_{8-t} .
$$

| Active variables $t$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bound | 0 | 141 | 51 | 57 | 42 | 45 | 36 | 91 |

A two-variable section is smooth unless $\lambda^4=-1$, by substitution, and a smooth section has no primitive image. Hence only the displayed cones can exceed 91.

### Explicit linear readings

For a candidate annihilator $\alpha\in V_{\mathbb C}$ set
$$
 a(v)=\langle\alpha,\rho_F(x^{v+\mathbf1})\rangle ,
$$
where $\rho_F$ denotes primitive residue and $v$ ranges over the 1107 balanced words. These are independent coordinates by the perfect pairing. A cone on the ordered pair $(i,k)$ imposes, for each fixed balanced word on the other six sites, the equation
$$
 a_{+,-}+\lambda a_{0,0}+\lambda^2 a_{-,+}=0 .
$$
A single phase therefore kills the last unknown if the other two are zero. Use $\zeta=e^{\pi i/4}$ and $i\zeta$ whenever two phases are specified. Any two columns are then independent since the phase ratio is neither $1$ nor $-1$. Three phases add $-\zeta$, giving the invertible Vandermonde matrix. The use of complex coordinates tests the rank of the complexification of actual rational spaces. A nonzero annihilator dimension implies existence of a rational annihilator even when a displayed array is complex.

### The star with center zero costs exactly 15

Choose three phases on $(0,1)$ and two on each $(0,k)$ for $2\le k\le7$. Vanishing on the first three readings kills all words with $v_0=-v_1$. In every other tested triple at least one choice has that property since slot 1 is held fixed and the three values at slot 0 exhaust the alphabet. The other two entries must therefore also vanish. Every balanced word has a partner complementary to its value at zero. If that value is zero this uses even parity of the number of zeros. Thus the list suffices.

Conversely, allow the array supported on the all-zero word and the fourteen words having $v_0=\pm1$ with a single opposite entry at any one other site. Each star detector has only one active triple on this 15-dimensional subspace, the one whose six remaining slots are all zero. Hence at least 15 detectors are necessary.

### Thirteen hyperplanes suffice outside the star

Choose three phases on $(0,1)$, two each on $(0,2),(0,3),(0,4)$, one each on $(0,5),(0,6),(0,7)$ and one on $(1,2)$. Take $\zeta$ on each singleton. Call sites 1 through 4 the strong sites and 5 through 7 the weak sites. As in the star calculation, any word having a strong site complementary to site 0 has zero entry.

* If $v_0=0$ and this rule has not applied, the four strong sites have nonzero signs. They include both signs since only three weak sites remain. At least one weak site is zero by parity. In its triple with slot 0 the other two assignments both have a strong complement, so the original entry vanishes.
* If $v_0\ne0$, all four strong values are either zero or the sign of $v_0$. They cannot all be that sign. At least one weak site is opposite to $v_0$. When both kinds of strong value occur, the other two assignments on this weak pair have a strong complement to their new slot 0, proving vanishing.
* If the four strong values are all zero, the extra pair $(1,2)$ has two alternatives creating a strong complement. Again the single equation suffices.

This exhausts the words. The product of these thirteen linear forms is a proper degree-13 equation carrying all of $V$. The construction uses rational combinations of actual plane classes, with the ambient corrections supported on the same section. Thus it gives algebraic support here. One may solve rational linear equations in that finite plane list to recover a signed recipe. The degree bound does not charge the coefficient heights or number of terms in such a recipe.

### Fewer than nine arbitrary hyperplanes cannot suffice

Seven give dimension at most $7\cdot141$. Eight with even one non-cone give at most $7\cdot141+91=1078$. For eight cones the raw bound is 1128. Two cones on disjoint label pairs have intersection dimension at least 19 by taking the two specified binary vectors tensored with $R^{(4)}_4$. If there are two distinct unordered pairs of detectors with disjoint label supports within each pair, the sum loses at least 38 dimensions. For disjoint detector pairs group them separately. If they share a detector, add that one first and then each partner. Either way the maximum is 1090.

With just one such pair, every other label edge has to meet both of its edges, so at most four labels occur. With none, the underlying intersecting family of two-element sets is a star or a triangle. Indeed any edge avoiding the common vertex of two intersecting distinct edges must connect their two other ends. A single repeated edge is already a star. The star bound was proved above. In the remaining cases choose an all-sign balanced word positive on every used label, extending to four positives in total. No tested pair is complementary in this word. An array supported there survives. This proves the lower bound of nine. The pilot left nine through thirteen for the list and five through thirteen for a common equation. See the [new bounds](campaign62_quartic_linear.md#a-universal-list-now-costs-between-ten-and-twelve).

## Returning from a nodal relation to a marked Hodge test

Use the [actual seven branches](campaign61_collapse.md) on this same fixed $X$. Set $0<s\ll1$ real and
$$
 c=(\sqrt{1+js^2},i\sqrt{1+6s^2},s,\ldots,s),\qquad
 D_j=V_X\left(\sum c_i x_i^2\right),\qquad 0\le j\le6.
$$
Write $S$ here for a nearby smooth member in the transverse parameter adding a small positive scalar to $c_0$. This is a different motion from varying $F$ through a fixed base. All the indicated singularities are ordinary double points by the [active-coordinate calculation](campaign61_collapse_fibres.md#the-discriminant-with-coordinates-retained).

### Which map and which sign?

Use the dual specialization sequence for an isolated singular section, as in [M. Saito, Proposition 1, Theorem 1 and §2.5](https://arxiv.org/pdf/0806.1461#page=2), in the very ample system $|\mathcal O_X(2)|$. In this case the relevant homology terms are
$$
 0\to H_6(S)\longrightarrow H_6(D_j)
 \xrightarrow{\partial} \bigoplus_b H_5(F_b)
 \xrightarrow{\iota} H_5(S).
$$
Here $F_b$ denotes a Milnor fiber at node $b$. The local five-sphere has unipotent eigenvalue one. Its degree-five vanishing cohomology is of type $(3,3)$, equivalently $(0,0)$ after the twist by three. This also follows from the primitive middle cohomology of the exceptional four-quadric with the link twist. The dual homological convention gives the dual twist. Concretely, remove Milnor balls, identify the exteriors along the smoothing and take the boundary of the **remaining exterior chain** into the Milnor fibers. This realizes $\partial$, fixing our convention for the connecting sign. The map $\iota$ includes the local spheres. The specialization from $H_6(S)$ pushes to $2h^3$ since $h^2\cap[S]$ generates by Lefschetz and duality.

Consequently take a relation $r\in\ker\iota$, lift it by $\partial$ to a cycle on $D_j$, push that class to $X$, take its Poincaré dual $b$ and form
$$
 \Psi_j(r)= b-\frac{\langle b,h^3\rangle}{4}h^3 .
$$
The choice of lift disappears. This is the primitive image in the duality construction, with Saito's quotient by the smooth contribution realized explicitly. Excision gives the sequence and the [branch rank proof](campaign61_collapse_weights.md) shows that in this family $\Psi_j$ is injective and has image $W_{D_j}$. Injectivity of such a map cannot be inferred merely from counting nodes. A marked vector $\alpha$ is detected exactly when $r\mapsto\langle\alpha,\Psi_j(r)\rangle$ is nonzero. Its support requires membership in the image.

### Recovering the line first, then calibrating its image

For $j=0$ orient the lifted spheres by the common real vanishing sphere downstairs on the smooth five-quadric, using outward normal first. The map $\phi$ on the eight coordinates is squaring. The sphere downstairs is null in degree five. Transverse pullback of its Thom class to the 128 disjoint étale charts gives a relation with all signs positive. This uses no ruling difference. Independently, the [pole-three tests](campaign61_collapse_cycles.md#spheres-over-a-single-tangency) have as leading rows the 127 nontrivial sign characters of the seven free square-root labels. Indeed the monomial budget is six and the Jacobian adds one sign in every slot. The unique excluded monomial would use all seven slots. The common nonzero leading scalar follows by two derivatives of the simple-pole radial period, of leading degree two in the smoothing parameter. The resulting Fourier minor stays nonzero for short positive smoothing. Thus this diagonal is the whole rational relation space. Its primitive integral generator is $\mathbf1$.

Now identify its image. At the reference tangency $[1:i:0:\cdots:0]$ on the **downstairs** quadric, use $w_0=1$, $z=(w_2,\ldots,w_7)$. The positive transverse smoothing has $\sum z_i^2=2\epsilon+\epsilon^2$. The positive ruling plane $L_+$ is defined by $w_{2k}+i w_{2k+1}=0$. On its three free complex coordinates the real projection $z\mapsto\Re z$ sends each pair $(u,v)$ to $(u,-v)$, because the partner coordinate is $i(u+iv)$. With complex orientation of the plane and standard ordered real coordinates on the sphere, the projection has determinant sign $(-1)^3=-1$. The outward link of the plane therefore has degree $-1$ on the real sphere. Projection to normalized real part computes the degree since on the quadric smoothing it retracts to that sphere, and on the link it is compatible by continuation. Cutting out the ball reverses the boundary orientation, giving $+1$ for the exterior chain.

Transport the oriented plane in its ruling and the real charts along the [determinant-one change of frame](campaign61_collapse_cycles.md#the-supported-lattice-and-the-signed-plane) to the nearby null normal $c$ with $j=0$. The nonzero transverse derivative retains the positive real convention by continuity. Only at $s>0$ do we use the 128 étale lifts. Thus the pullback class $A=\phi^*[L_+]$ on $X$, represented using the transported plane, comes from a lift of $\mathbf1$. Its pairing with $h^3$ is 16. The two rulings sum to the hyperplane cube downstairs, have self-intersection zero and mutual intersection one. The degree of $\phi$ is 128. It follows that
$$
 \Psi_0(\mathbf1)=A-4h^3=\gamma/2,\qquad
 \langle\gamma,\Psi_0(\mathbf1)\rangle=-128,\qquad
 \langle\Psi_0(\mathbf1),\Psi_0(\mathbf1)\rangle=-64 .
$$
Reversing the definition of the connecting map changes the image of the same coordinate vector by a sign. Reversing the downstream sphere orientation changes that coordinate vector too. Neither rescales the lift by two. The actual restriction row for $\gamma$ on this generator is $-128$ in the stated convention.

### The two larger branch matrices

For $j=1,2,3$ choose a $2j$-set $T$ of the last six labels and a noncrossing matching $P$ of $T$, writing each pair in increasing order. In slots $i,k$ of a pair put
$$
 (\phi_{P,i},\phi_{P,k})=(x_i^2+x_k^2,\ i\sqrt2 x_i x_k),
$$
with ordinary squares in every other slot. Each map has target the same smooth quadric, has degree 128 and pulls back its hyperplane to $2h$. Its new tangent normal has a zero in the second slot of each pair. The other coefficients are those of $c$. Indeed each pair contributes just one $s^2$ to the squared norm, giving a null vector. In the fixed target coordinate order take a positive ruling plane through that tangency. Give its lifted relation the sign of the exterior boundary, and set
$$
 p_P=\phi_P^*[L_+]-4h^3 .
$$
These are precisely the $\Psi_j$ images of those marked relations. The [local signed-transversal calculation](campaign61_collapse_pencil.md#paying-for-integral-producers-on-the-moving-divisor) supplies their node coefficients up to the individual column signs fixed here by the ruling. A node contributes just when one member of each pair is missing. In the contributing charts the pair Jacobian is nonzero, while away from the target tangency the local link reading vanishes. The [matching theorem](campaign61_collapse_weights.md#geometric-lower-bound-by-a-change-of-coordinates) proves that these give a rational basis. Their integral span can have index greater than one.

Here is a pairing computation independent of local sphere signs. Put
$$
 c_P(J)=\prod_{(i,k)\in P}
       (\mathbf1_{i\in J}-\mathbf1_{k\in J}),\qquad J\subset T,\quad |J|=j .
$$
For different paired subsets $T$ the vectors are orthogonal by the coordinate-sign characters. The same holds for different branches. For equal $T$,
$$
 \boxed{\displaystyle
 \langle p_P,p_Q\rangle=-\frac{64}{2^j}\sum_{J}c_P(J)c_Q(J).}
$$
In fact the [fixed-frame residue comparison](campaign61_rulerframe.md#comparison-including-the-sign) gives a common nonzero multiple of the Jacobian determinant for these positive half-differences. Each pair contributes $2i\sqrt2(x_i^2-x_k^2)$ and each unmatched site contributes $2x_i$. Keeping both source and target slots in their original order introduces no extra permutation sign. The socle coefficient pairs complementary transversals, with $c_Q(T\setminus J)=(-1)^j c_Q(J)$. The common proportionality is fixed by the independent square $p_P^2=-64$ and $\sum_J c_P(J)^2=2^j$.

* On branch one this gives $-64 I_{15}$.
* On branch two this gives fifteen blocks $\left(\begin{smallmatrix}-64&32\\32&-64\end{smallmatrix}\right)$ in the order $(12)(34),(14)(23)$ within each increasing four-set.
* On branch three it gives $-8$ times the [five-diagram matrix](campaign61_collapse_pencil.md#a-full-price-curve-on-the-320-nodes). Branches four through six have zero primitive image.

Thus a prescribed rational pairing row on any one of these bases is realized by a rational supported vector obtained by inverting its Gram block. This solves the fixed-basis inverse problem, with no assertion that arbitrary prescribed local node coordinates obey the global relation. Adding any nonzero vector in an orthogonal branch leaves that row unchanged and destroys support in the first branch. For example $p_P+p_Q$ with $P$ from branch one and $Q$ from branch two is detected by either section and carried by neither alone. The class $\gamma$ is invisible on every positive branch. Together all seven branches see $1+15+30+5=51$ dimensions and leave $1107-51=1056$ primitive Hodge dimensions invisible. Even allowing every marking as input, 128 nodes alone read only one scalar here.

### An intrinsic pairing in node coordinates

There is a shorter calibration once the geometry and signs have been checked. In the actual unit sphere coordinates on any one of these branches,
$$
 \boxed{\quad\langle \Psi_j(r),\Psi_j(r')\rangle
       =-\tfrac12\sum_b r_b r'_b\qquad (r,r'\in\ker\iota).\quad}
$$
This uses the ordinary symmetric dot product on the **labelled local coefficients**. The skew intersection form of the middle-dimensional cycles of the smooth fivefold would give a different operation.

To check the relative column signs, compare two matching maps through a common contributing node $b$. Identify their two target normals by a determinant-one signed permutation of the last six slots, possible because they have the same number of zero slots and a sign at a zero slot can correct the determinant. This preserves the positive ruling family, the affine chart $w_0=1$ and the transverse parameter. A positive plane through the tangency has the same oriented link class throughout its connected family. In the source chart $x_0=1$, the comparison of the two étale germs preserves both the quartic equation and the transverse hyperplane equation pulled back by the maps. On the smooth six-dimensional ambient chart given by that latter equation, the quartic has a Morse critical point. The comparison has determinant the ratio of the two affine Jacobians at $b$, since the normal parameter is preserved. Its action on the local homology generator is this determinant sign. Indeed in Morse coordinates a germ preserving the quadratic can be deformed to its differential by rescaling, and the two components of the complex orthogonal group act with signs $+1,-1$ on the real sphere. This also applies to the transported smoothing by the boundary identification. For $j=0$ there is just one column.

Explicitly, write $x_i=\eta_i\sqrt{c_i/c_0}$ at active $i\ne0$, with fixed common root choices on the last six. At contributing points one member of each pair is missing and $x_i^2-x_k^2=-(s/c_0)(\mathbf1_{i\in J}-\mathbf1_{k\in J})$. Unmatched sites contribute their square-root signs. Thus, up to a common factor for the row, the affine Jacobian sign is
$$
 c_P(J)\prod_{\ell\in T\setminus J}\eta_\ell
$$
by multiplying in the fixed product of all active signs. The absolute link coefficient is one by étaleness. Consequently the relation columns have dot products zero for distinct $T$ by summing signs, and $2^{7-j}\sum_J c_P(J)c_Q(J)$ for the same $T$. Comparing with the geometric Gram just proved gives the stated factor on a basis and hence everywhere. Reversing any local generator changes its two coordinates simultaneously and leaves the answer unchanged. No integral division rule on arbitrary node arrays is asserted.

## Reverse test from only marked first jets

Fix the positions of selected nodes and ask for an otherwise arbitrary quadratic section of this same $X$ singular at those points. Here the permissible first-jet data are vanishing of the value and of the differential **on $X$**, together with the open condition of nonsingular local Hessians. We do not supply the Hessians themselves.

Let $C=\operatorname{diag}(c_i)$ and use homogeneous representatives $x_0=\sqrt{c_0}$ and $x_i=\eta_i\sqrt{c_i}$ on the other active slots, with exactly $j$ missing slots among the last six. For a symmetric matrix $A$ the first-jet conditions are
$$
 Ax=\lambda_x Cx .
$$
Indeed $x_i^3=c_i x_i$, and Euler's identity gives the value condition. Symmetry forces $\lambda_x=\lambda_y$ whenever $x^tCy\ne0$. At two distinct selected nodes this pairing cannot vanish. If their signs at site 1 differ the first two terms add to $2+(6+j)s^2$ and dominate. Otherwise the first two sum to $-(6-j)s^2$, and the signed common active sites can compensate only for identical supports and signs.

For $0\le j\le5$ the full node set spans $\mathbb C^8$. Flip a single active sign and subtract to obtain every coordinate direction other than 0, then recover that last direction too. Any eight independent nodes thus force $A$ proportional to $C$. Fewer than eight leave a nonzero linear form $L$ zero on their span, so one can add $tL^2$ to the section preserving all those first jets and the open Hessian condition for small $t$. This proves the sharp price of eight independent marked points for recovery of the equation from these data. Branch six has only two points.

There is a direct control against using seven such conditions to certify detection. At $j=0$ choose the seven sign vectors with exactly one minus among slots 1 through 7. These are independent, since their last seven columns after rescaling have matrix $\mathbf1\mathbf1^t-2I$. The linear form
$$
 L=\sum_{k=1}^7 x_k/\sqrt{c_k}-5x_0
$$
vanishes on exactly these seven nodes. Perturb the section by $tL^2$. For sufficiently small nonzero $t$ the seven nodes persist and all other original nodes smooth. In a local trivialization each original Morse critical point continues uniquely by the implicit function theorem. At every other node the derivative of its critical value is the nonzero value of $L^2$ in that trivialization. No extra singularities can occur away from these neighborhoods by properness.

The seven remaining spheres are independent. In the two-parameter system adding both $tL^2$ and the original transverse smoothing, choose first a short smooth transverse step at $t=0$ and then a sufficiently small $t$. The seven persisting nodes have disjoint Milnor charts continuous throughout this comparison. Return to a shorter nearby smoothing at that $t$ by a path avoiding the finitely many local singular values. On these seven charts the only nearby singular value is the common zero, and continuation preserves each local generator up to sign. Thus their independence is transported from the original seven spheres, since the sole relation there involved all 128. The new section has zero relation space and only ambient image. It detects no primitive class. The same seven jet conditions fit both that section and the original section with value $-128$ on the marked lift.

## What the comparison can and cannot transport

The [two actual loops](campaign61_collapse_cycles.md#returning-the-marked-measurement-to-a-braid) in the moving divisors act on the fifth homology of their smooth member. In their cube model the diagonal relation is killed by the transpose of the vertex-edge incidence matrix. The two-loop noncommuting square matrices occur on a weight-two cube character, separate from the diagonal kernel. Transporting a labelled relation therefore requires the local charts and their signs as well as a marking of the smooth homology. Carry the pairings on the same representatives, as in [the overlap calculation](campaign61_collapse_glue.md). The earlier return obstruction for a quartic supporting equation instead acts on the **sixth** cohomology of a moving sixfold with base fixed.

The two-cone limit gives a final numerical check. It has primitive topological image of rank 366 by the [full pencil calculation](campaign61_collapse_pencil.md#the-full-pencil-and-the-order-of-the-decision). The two distinct cone phases contribute $2\cdot141=282$ rational Hodge directions here, since the two binary vectors are independent. The remaining 84 dimensions have other Hodge types. No moving node reaches the newly singular common fourfold. The [resolution and Euler calculation](campaign61_collapse_fibres.md#resolving-the-actual-two-cone-smoothing) explicitly retains that stratum and the correction bundles. Neither a count of the tracked nodes nor a graph of their permutations supplies it.

The pilot gives existence and bounds under the specified section and observation rules. The exact unrestricted degree and the optimal general linear list remain open here. A classification using only ordinary double points and an extension of the node pairing to other families would each require further arguments. Rational ranks alone give no descent or integrality statement.

## Reproduction and limits

The [geometry and arithmetic checks](sixtytwo/quartic.py) give the [first ledger](../artifacts/campaign62/quartic.json). The [multigraph certificate](sixtytwo/quartic_graph.py) gives the [second ledger](../artifacts/campaign62/quartic_graph.json). Run the [test suite](../test_composition62_quartic.py) from the repository root.

~~~sh
for name in quartic quartic_graph; do
    python -B -m composition.sixtytwo."$name" --out "/tmp/$name.json"
    cmp "/tmp/$name.json" "artifacts/campaign62/$name.json"
done
python -B -m unittest -v test_composition62_quartic
~~~

The pilot was written before the campaign. Its generic lower proof, character span, tangent control, orientation, Gram calibration and initial list prices were reviewed analytically. The checks independently use leading local moments and counts from matching products, signed transversals, the restricted Jacobian box, sparse phase rows, actual cube incidences, the quotient and the full-word actions. The degree-twelve equation has 112, 13440, 286720 and 573440 singular points at active sizes two, four, six and eight, respectively. Choose the active sites, assign equal numbers of positive and negative fourth powers, take all fourth roots and divide by the eight simultaneous projective scalings. This is separate from the 27-node linear construction.

## Research omissions and constraints

### Policy restrictions

None for this comparison.

### Interrupted investigations

The exploratory time-capped phase searches supplied a twelve-cone witness and several failed lists. They were not exhaustive. A queued graph-isomorphism search was cancelled before launch once the smaller permutation certificate had solved the nine-item test. No conclusion relies on those partial searches.

### Mathematical obstacles

Ten and eleven linear installations remain open. The unrestricted universal equation and a generic marked support have lower bound five and upper bound twelve. The named-plane lower bound uses the whole family or a single character equation. The nodal list bounds are much farther apart. The inverse law for quadrics assumes positive weights and the indicated two fixed labels. It does not cover every quadratic section or arbitrary mixed singularities. Saturation is for the local inclusion and specified sublattices, with no assertion about the sum over both vertices.

### Technical limitations

The geometric arguments are written proofs. Rank checks do not certify analytic continuation or the topology of the gluing. A modular rank without an independent upper bound is used only as a lower bound. The graph enumeration retains possible isomorphic duplicates and certifies exclusion, with no assertion that its counts enumerate isomorphism types.

### Scope deviations

The full hyperplane classification, exact price for carrying all named planes, unequal-weight inverse, sharp nodal minimum and third genuine meridian extend the pilot. The one-component-per-demand prediction for two disjoint branch-one edges fails because their two weights must equal the same level. The third meridian requires a quotient to recover the pure receiver on two dimensions. These failures are retained explicitly.

