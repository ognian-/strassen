# A second blowup charges one difference twice

[Node convention](campaign66_inverse.md#what-crosses-a-node) · [Earlier cusp](campaign65_conormal.md#one-higher-contact) · [Arithmetic check](sixtysix/twice.py)

Replace one node of a section of $kL$ on the fourfold by
\[
                        xy+w^2-z^4=0 .
\]
Blow up the point and then the remaining node. In the $z$ chart division by $z^2$ leaves $XY+W^2-z^2$. Away from the vertex the first exceptional cone is smooth and the strict transform transverse. Write $E$ for the **total pullback** of the first ambient exceptional divisor, $B$ for the second. On the smooth threefold $V$ the restrictions are
\[
                  E|_V=F+Q,\qquad B|_V=Q.
\]
Here $Q$ is the second smooth quadric. The first cone blown up at its vertex is $F=\mathbb F_2$ with negative section $S$ and fibre $f$, as is seen by ruling it by lines over the base conic. The intersection $S$ with $Q$ is a plane conic of class $(1,1)$ there. On $F$ the old hyperplane is $S+2f$ by its fibre degree and zero degree on $S$.

Write the restriction of a divisor $A$ as $xS+yf$ on $F$, $(u,v)$ on $Q$. Compatibility is $y-2x=u+v$. This is the entire degree-two condition by Mayer–Vietoris, and $H^3(F\cup Q)=0$ since restriction to the conic is onto over the rationals. The classes $E,B$ restrict respectively as
\[
                  (-S-2f,0),\qquad (S,(-1,-1)).
\]
They span the kernel of $d=u-v$. Thus exactly one coordinate is available locally. Whether it lifts is still decided by the global connecting map.

## The corrected square

In ambient degree four the two exceptional generators $E^2,B^2$ are orthogonal of square $-1$. The coefficients in the pushforward from $V$ are $y,u+v$, by restriction. The normal class is $kL-2E-2B$ with pullbacks understood. As in the node computation the correction to the global square term $\int_V kL\,A^2$ is
\[
 \begin{aligned}
 y^2+(u+v)^2-2\{(-2x^2+2xy)+4uv\}
             &=(y-2x)^2+(u+v)^2-8uv\\
             &=2(u-v)^2 .
 \end{aligned}
\]
Polarize for two lifts and add ordinary node contributions at disjoint points. A change of exceptional lift leaves this invariant. Counting a single node at the end of the resolution would miss half the correction.

## Two global checks

**Failure to lift.** In the [incidence charts](campaign65_conormal.md#one-higher-contact) impose $f(u)=u^2/2+u^4+O(u^5)$ and $g(v)=v^2/2+O(v^5)$. The cover variables give two nondegenerate squares, and eliminating $u+v$ gives a function of one variable with nonzero quartic leading term. Over the complex numbers this is the displayed singularity. Sextic variations vanishing to fifth order at the marked point separate values and first jets elsewhere, by multiplying a fifth power by linear forms. The same four independent jet conditions over the three-dimensional incidence as for the cusp exclude any other contact generically. Smoothness of both branch curves follows by the same count at unmarked points.

Here $k=1$. The conormal target is
$H^1(V,\mathcal O_V(2L-E-B))$ by adjunction, since $K_Y=3E+3B$ on the ambient resolution. It vanishes. Indeed restriction has kernel sheaf $\mathcal O_Y(L+E+B)$ with zero second cohomology, by successive exceptional sequences and Kodaira vanishing. On $Y$ the two negative exceptional twists impose exactly the value and the derivative in the null direction. A section vanishing at the first point has value on the second, after division, equal to that derivative. Both are free since the projected null direction has $du\ne0$, and biquadrics include a constant and $u$ in the affine frame. Applying the point evaluation sequences successively gives zero first cohomology on $Y$. The conormal sequence therefore supplies all $(1,1)$ classes from the ambient resolution. Here the restriction on $H^1(\Omega_Y^1)$ to $H^1(\Omega_Y^1|_V)$ is onto by duality and $H^2(T_Y K_Y(V))=0$. For this last vanishing use $K_Y+V=L+E+B$ and push $T_Y$ down twice with one positive exceptional twist each. The quotient on each exceptional $\mathbb P^3$ is the universal quotient twisted by $-1$, acyclic by Euler. Künneth and $H^2(S,T_S(h))=0$ give the claim, the latter by duality and $H^0(\Omega_S^1)=0$. Consequently the local difference cannot lift.

**A lift with the predicted square.** In the [marked surface construction](campaign66_inverse.md#a-complete-pair-of-connecting-maps) allow sufficiently large $k$. At a point of the diagonal prescribe the four-jet
\[
                      px+q(q+2z^2)
\]
in normal coordinates $p,q$ and surface coordinates $x,z$. This is the same singularity by $w=q+z^2$. Higher terms in the ideal $(p,q)$ preserve the quartic after splitting, the normal derivative has length two on the surface, and the remaining zeros are simple for a general section. These prescribed jets and arbitrary first jets away from the point are available by ampleness and Serre vanishing applied to the twisted ideal, using global generation away from the point followed by a very ample factor. The strict transform in the blowup of the marked surface is smooth also over this point. In the chart $p=qr$ divide by $q$ and use the nonzero derivative in $q$ on the exceptional line, and in $q=pr$ use the derivative in $x$. The higher terms do not change these checks.

In the two successive point blowups the strict marked surface is blown up twice, since its strict transform passes through the vertex in the null direction. On $Q$ it cuts out a ruling line by its tangent plane there. Hence $d^2=1$. The canonical class on the surface is the sum of the two exceptional classes in the total-pullback convention, as is the exceptional part of the adjunction class from $V$. They cancel as before. Including the other $24+8k^2-2$ simple zeros gives the predicted square
\[
                  -8k^2+(24+8k^2-2)+2=24.
\]
Transporting to the order-three graph changes the fixed-reference reading exactly as in the nodal control. This local calculation gives no replacement of the nodal rank bound by an arbitrary weighted length bound.
