# The paired planes recover a multiplication from one normal derivative

[Forecast](sixtyone/spinor.md) · [Earlier flag test](campaign60_lieflags.md#1-which-quadric-which-flags) · [Exact verifier](sixtyone/spinorplanes.py) · [Normal forms and controls](../artifacts/campaign61/spinorplanes.json)

Use the complexification of the real octonions in the [Theory 315 convention](lxi_hodge/README.md#historical-sources). The unit is $1$. Write $q(c)=\sum c_i^2$, with the symmetric bilinear form $\langle x,y\rangle=\sum x_i y_i$. A bar on an octonion changes the sign of its seven imaginary coordinates, **without** conjugating complex coefficients. Below a bar on a complex vector space of measurements will explicitly mean coefficient conjugation. Distinguish the ordered left and right answers.

**Result.** At a pure null label $u=a+i b$ the two marked plane sections have an extra two-dimensional intersection after removing their common line. The first transverse change of the pairing on that intersection recovers an ordered product scalar which incidence alone has lost. For a real orthogonal transport of the product fixing the unit, that **one marked pair and one first derivative** at the specified label determine the whole multiplication. Neither the planes alone there nor orientation and the quadratic metric suffice. A second reconstruction uses two ordinary labels away from this divisor.

## The two sections

Let $Q=\{q=0\}\subset\mathbb P^7$. At each $[c]\in Q$ put
\[
 V_c=c\mathbb O,\qquad W_c=\mathbb O c.
\]
Both are isotropic by norm composition, both contain $c$ and both have dimension four. Indeed polarizing $L_cL_{\bar c}=q(c)I$ against any nonorthogonal label expresses a nonzero scalar identity as the sum of two maps of rank at most four, with the first factoring through the image of $L_c$. Repeat on the right. Thus $V_c=\ker L_{\bar c}$ and $W_c=\ker R_{\bar c}$. The matrices have constant rank on $Q$, giving algebraic maps to the maximal isotropic Grassmannians and projective planes through $[c]$ in its tangent hyperplane.

The [opposite-flag calculation](campaign60_lieflags.md#1-which-quadric-which-flags) applies over $\mathbb C$ as well. In particular
\[
 \dim(V_c\cap W_c)=
 \begin{cases}
  1&c_0\ne0,\\
  3&c_0=0,
 \end{cases}
\]
since $c^2=2c_0 c$ there. Directly, write $c=t+u$ with $u$ imaginary. If $x=s+v$ is in both kernels then $t v=s u$ and $u\times v=0$, so $t\ne0$ gives precisely the line of $c$. At $t=0$ the equations require $s=0$, and $V_u$ meets the imaginary hyperplane in dimension three because the functional $y\mapsto\langle u,y\rangle$ on imaginary inputs is nonzero. This gives exactly the common space
\[
                    E_u=\{v\in\operatorname{Im}\mathbb O:u v=0\}.
\]

The same-side injectivity proof of LX applies, so both assignments are isomorphisms from $Q$ to their respective components. Indeed the components are smooth of dimension six, with local charts of alternating four-square matrices. The projective maps with singleton fibers are finite onto their images, hence onto their components by dimension, and birational in characteristic zero. The targets are normal. For the standard geometry of the two families see [Ottaviani on spinor bundles](https://people.dimai.unifi.it/ottaviani/pubblic/spinor.pdf#page=1).

**Which sign was chosen?** Take $L_+$ cut by the four $f_j=y_{2j}+i y_{2j+1}$, and $L_-$ with just the last sign reversed. At $c=1+i e_1$, $V_c$ is the span of
\[
         1+i e_1,\ e_2+i e_3,\ e_4+i e_5,\ e_6-i e_7 .
\]
Thus $\mathbb P V_c=L_-$. The right plane changes the last three signs in this list. It belongs to the $L_+$ family as it differs from $L_+$ in two choices. Changing a pair of signs is a connected orthogonal operation and preserves the ruling. Equivalently, the intersections with the vector span of $L_+$ have dimensions three and two. The two maps choose opposite components throughout the connected base. For the sign of the [primitive cycle](campaign61_spinorsigns.md), choose **right minus left**. Intersecting with $L_+$ gives $-1$ on $Q$.

The universal families $\mathbb P V,\mathbb P W\subset Q\times Q$ are projective bundles over the first copy. For a [finite flat chart](campaign61_spinorsigns.md#the-particular-chow-lift) $\phi:X\to Q$, pull back on the second factor. The universal inverse images are finite flat over the projective bundles and therefore flat over the label space. The difference of their cycles has the required signed fibers. Each is supported on the pulled-back tangent section at $[c]$. One may further base-change the parameter space, also by $\phi$. This is an explicit version of moving representatives and relative signed cycles in [Theories 302 and 304](lxi_hodge/README.md#historical-sources), with the geometric marking retained.

## A doubled divisor with two simple losses

The two image bundles $V,W$ have determinant $\mathcal O_Q(-2)$. For instance,
\[
  0\longrightarrow V_{\bar c}(-1)
     \longrightarrow \mathcal O_Q(-1)^8
     \longrightarrow V\longrightarrow0
\]
where the first bundle denotes the pullback of $V$ by the algebraic involution $c\mapsto\bar c$, then twisted. That involution preserves the hyperplane generator of the Picard group. Taking determinants gives the assertion. This also shows that a line of labels is read with degree **two** in Plücker coordinates.

The bilinear pairing descends to
\[
          V/\mathcal O_Q(-1)\ \times\ W/\mathcal O_Q(-1)
           \longrightarrow \mathcal O_Q .
\]
Its determinant is a section of $\mathcal O_Q(2)$. Its zero set is exactly the smooth hyperplane section $c_0=0$ because both full planes are their own orthogonal complements. Hence the divisor is twice that section. The rank across it falls from three to one. In a neighborhood of each point there is a unit pivot. The remaining two-square block vanishes identically along the reduced divisor, so it is divisible by a local equation $t$. Dividing that block by $t$ leaves invertible determinant. The whole matrix is therefore locally equivalent to $\operatorname{diag}(1,t,t)$. On a path of contact $k$ the two orders are $k,k$.

For example, set
\[
      c(t)=t+(1-t^2/4)e_1+i(1+t^2/4)e_2.
\]
Use the images of $e_1,e_4,e_5$ on each side after removing $c(t)$. The [exact chart calculation](../artifacts/campaign61/spinorplanes.json) gives
\[
 \begin{pmatrix}
 2(1+t^2/4)^2&0&0\\
 0&2t^2&2t(1-t^2/4)\\
 0&-2t(1-t^2/4)&2t^2
 \end{pmatrix}.
\]
Replacing $t$ by $z^2$ gives determinant order four, despite the identical pointwise jump. The next calculation explains what the determinant forgets.

## The derivative is the lost scalar

Fix $u=a+i b$ for real orthonormal imaginary $a,b$. Every complex pure null line has such a representative. In the affine normalization $c'(0)=1$, put
\[
 \omega_u(x,y)=\left.\frac d{dt}\right|_{0}
          \langle X(t),Y(t)\rangle,\qquad
 X(t)\in V_{c(t)},\ Y(t)\in W_{c(t)},\
 X(0)=x,\ Y(0)=y
\]
for $x,y\in E_u$. Changing either lift adds a vector in its own plane to the derivative, paired against a vector in that same isotropic plane. Thus the reading is independent of the lifts. Changing the tangent by a tangent to $c_0=0$ also has no effect, since the rank there is constant. The common line pairs to zero in the derivative, using its tautological lift.

Write $w=ab$, $H=\langle1,a,b,w\rangle_\mathbb R$ and $C=H^\perp$. We use their complexifications where necessary. On $H$, $J=L_a L_b$ acts by $L_w$. On $C$ it acts by $-L_w$. Indeed the involution $L_a L_b L_w$ is $-I$ on $H$ and traceless by anticommutation with a fourth generator. The orthogonal complement is stable under left multiplication by $H$. It satisfies $CC\subset H$ by the [quaternion-complement calculation](campaign60_lieproducts.md), also immediate in a Cayley–Dickson basis with inputs $a,b$ and any unit in $C$.

Modulo $u$, the vectors of $E_u$ are exactly the $-i$ eigenspace of $J$ in $C_{\mathbb C}$, by multiplying $ux=0$ by $a$ on the left. Represent them as $x=u A,\ y=B u$ with $A,B\in C_{\mathbb C}$. Use $X(t)=c(t)A,\ Y(t)=B c(t)$. Then
\[
 \omega_u(x,y)=2\langle u,AB\rangle,\qquad
       xy=(uA)(Bu)=u(AB)u=-2\langle u,AB\rangle u.
\]
The middle identity is Moufang's identity and the final one uses $u^2=0$. Both sides extend over changing $x,y$ by multiples of $u$. In particular
\[
                  \boxed{xy=-\omega_u(x,y)u.}
\]
The form is alternating and nondegenerate on $E_u/\mathbb C u$ by the two simple losses. Swapping the ordered planes negates the form. Their determinant cannot recover its sign.

### The same quantity in the tangent directions

On the projective pure null quadric the rank-two subspace $E_u/\mathbb C u$ is the familiar annihilator distribution, related to [Baez and Huerta's split-octonion geometry](https://arxiv.org/abs/1205.2447). Here is a direct bracket check in the complex chart. Work on the cone with local lifts of tangent fields, discarding the radial direction. For sections $X,Y$ of the kernel of $v\mapsto u\times v$, differentiation gives
\[
           u\times[X,Y]=-2 X\times Y=2\omega_u(X,Y)u .
\]
Thus adding first brackets gives dimension three modulo $u$, exactly those tangent vectors $B$ with $u\times B=\rho u$. For such a $B$, $X\times B\equiv-\rho X\bmod\mathbb C u$. To check this take $B=w$ with $\rho=i$, using $L_w X=iX$ on the complementary eigenspace. The other solutions differ by $E_u$. A second differentiation now gives
\[
          u\times[X,B]\equiv \rho X-2X\times B
                        \equiv 3\rho X \pmod{\mathbb C u}.
\]
For $\rho\ne0$ these brackets supply two more independent directions. The three dimensions of the successive distributions are **2, 3, 5**. The first bracket reads the scalar recovered above after fixing its normal and order. The underlying subspaces alone are unchanged by passage to the opposite product.

## Reconstructing the product, and pricing the missing jet

The following receiver is deliberately specific. The unit and Euclidean metric on the real eight-space are public. The product is an unknown orthogonal transport of the original real multiplication fixing the unit. It is then complexified. A point measurement gives the two ordered embedded planes. A separate measurement gives the first normal form defined above. Coefficient conjugation is available because this receiver knows the real form. The marked label $u=a+i b$ uses given orthonormal $a,b$.

The point reading locates $E_u$. Its span with its coefficient conjugate is precisely the complexification of the real hyperplane in the imaginary space perpendicular to $w$. Indeed these subspaces have dimension three each, with zero intersection since the two left kernels for $u$ and its coefficient conjugate have zero intersection by polarization. They are perpendicular to $w$ by the quaternion splitting. The remaining real line has two unit choices. The left plane contains $1+i w$ since $u a=-1-iw$. This fixes the sign of $w$ since the plane cannot contain both choices. Thus it gives $H,C$ and the operator $J$ on $C$, by its two eigenspaces.

For $p,q\in C$ let $x=p+iJp,\ y=q+iJq$. Use the actual lifts $A=-a p$ and $B=a q$ in the derivative. Direct expansion gives
\[
      \omega_u(x,y)
        =-2\langle a p,q\rangle+2i\langle b p,q\rangle .
\]
This determines $L_a,L_b$ on $C$. Also $L_w=-J$ there. Multiplication on $H$ is the known quaternion product and opposite-order products use anticommutation on perpendicular imaginary vectors. Finally
\[
       p q=-\langle p,q\rangle
            +\sum_{d=a,b,w}\langle d p,q\rangle\,d
\]
since $CC\subset H$. Thus the receiver recovers the entire multiplication on its given coordinates. A nonzero value of $\omega$ on a supplied basis suffices because the excess plane is two-dimensional. This is one complex scalar calibration, and is not in general a single bit.

### The price under changes of frame

Take $a=e_1,b=e_2$ and let $g$ fix $H$ pointwise and act on $C$ by $L_w$. Transport the multiplication through $g$. This is an orientation-preserving orthogonal operation with the same unit. It conjugates $L_a,L_b$ on $C$ to their negatives, while preserving $w$ and $J$. Thus **both marked planes at the probe are unchanged**, and the derivative is negated. At $1+i e_1$ both new planes already meet the old ones in dimension two instead of four. One bit is necessary and sufficient on this two-choice menu.

More generally $\cos\theta\,I+\sin\theta\,L_w$ on $C$ fixes the same plane data and rotates the two actions by twice the angle. Indeed $L_w$ anticommutes on $C$ with $L_a,L_b$ and $L_w L_a$ acts there by $-L_b$ from the quaternion splitting. Thus a continuously variable phase of the form can be hidden even within the fixed orientation. An arbitrary finite message cannot resolve all such products exactly.

For a second, independent experiment take $1+i a$ with $a$ real unit imaginary. The left plane is the $-i$ eigenspace of $L_a$, its coefficient conjugate the $+i$ eigenspace. These are complementary, so the plane determines $L_a$. **Two** orthogonal such labels suffice. Knowing $L_a,L_b$ determines $w$, $H$ and $C$ and the same reconstruction applies. One is insufficient. Conjugate the table by the operation negating $e_2,e_3$ alone. The actions of $e_1$ on both sides stay fixed, whereas $e_2 e_4$ changes from $e_6$ to $-e_6$. The example transports to any fixed one-point challenge by a choice of real Cayley basis. Three pairwise orthogonal probe directions suffice if one purchase can be erased. Two do not suffice since either remaining single point has a rival. With left and right labels suppressed globally, opposite multiplication gives the same unordered answers at **all** the points. One global orientation of the plane families resolves that last choice.

The [verifier](../artifacts/campaign61/spinorplanes.json) reassembles the whole signed tensor using the formula above at every ordered distinct positive imaginary coordinate pair, 42 tests. It checks the eigenspaces at all seven ordinary labels, the two distinct transports, the opposite table, a genuine automorphism and the two orders of contact. The universal reconstruction uses the argument, independently of these finite tests.

### Why there is no canonical pointwise choice

An automorphism of the product preserves the section, transporting the point, left and right planes together. The automorphism group here is [the octonion group $G_2$](https://math.ucr.edu/home/baez/octonions/node14.html). A general special orthogonal change preserves the two components but can change the marked planes. A determinant-negative map exchanges the components. Even at fixed orientation a section equivariant under the full oriented group is impossible. Complete a null vector to a hyperbolic pair. Fixing both vectors still allows the full special orthogonal group on the complementary six-space. A fixed maximal plane through the null point would give an invariant isotropic three-space there. The standard six-dimensional representation has no such subspace. For example, even sign changes in orthonormal coordinates separate all six axes and determinant-one signed permutations transitively permute them. The obstruction already holds in that finite subgroup.

Thus there are three distinct decisions. Orientation determines which family carries which sign. The additional algebra selects an actual plane in each. The transverse reading at the pure label identifies a hidden multiplication within a fixed choice at that point. A prospective transfer to [the installed products](campaign61_spinorgames.md) is to ask how many mixed scalar probes reveal that phase when the determinant and the chamber both agree. In reverse, demand the first derivative for two frames already separated by a circuit and ask if their first-order families again differ on one marked label. This comparison needs the real form and fixed unit used in the theorem.
