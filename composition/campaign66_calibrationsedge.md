# LXVI · Reading both Clifford blocks

[The split correspondence](campaign61_weave_support.md#the-split-kugasatake-test-needs-two-blocks) · [Prediction](campaign66_calibrations.md) · [Rational action](sixtysix/calibrationsactions.py) · [Input library and products](../artifacts/campaign66/calibrationsactions.json)

## Exact cost of keeping the intermediate action

Apply the actual LXI contraction for $Y$ and then for $X$ on the two marked blocks. The action is
$$
     (P,Q)\longmapsto (X\widehat Y P,\ \widehat X Y Q)
$$
where hats mean the two-by-two adjugate. Thus with $A=X,\ B=\widehat Y$, the two named matrices are $AB,\widehat{BA}$. We charge one scalar product of a linear form in $X$ with one in $Y$. Readout of both matrices is linear, sufficient to apply the result to any $P,Q$ later. Work over the rationals or reals. An erased product is announced before readout.

| Required action | Price |
|---|---:|
| Both blocks, free redesign | **9** |
| Both blocks, retain the standard seven products for $AB$ | **11** |
| Both blocks, arbitrary one product erased, free redesign | **11** |

The target is the **linear measurement** of both products, not arbitrary future multiplication at no cost. For instance fix $AB=\operatorname{diag}(1,2)=M$ and vary $A=I$ to $A=\left(\begin{smallmatrix}1&s\\0&1\end{smallmatrix}\right)$ with $B=A^{-1}M$. The second block changes by $sE_{12}$, which can be detected by fixing the named input $Q=I$. Its trace stays unchanged. Returning to the proposed intersection test, the squared Frobenius residual from the old reference is $s^2$. Transporting the second reference by the same conjugation kills that residual. This is a fixed-coordinate linear experiment. The Frobenius metric has no claim to be the polarization on an arbitrary Hodge locus.

## Projection and lifting

Use the basis of two-by-two matrices $I,\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right),\operatorname{diag}(1,-1),\left(\begin{smallmatrix}0&1\\1&0\end{smallmatrix}\right)$ for **both** $X,Y$. The symmetric parts of the eight forms are multiples of
$$
              C=\operatorname{diag}(1,1,-1,-1)
$$
by $X\widehat X=\det(X)I$. Since their span has dimension seven by LXI, it consists of $C$ and the six-dimensional alternating space. In contrast, the installed seven products use four independent symmetric directions in these coordinates. To see the cost, let $x_i y_i^t$ denote a scalar purchase and $S_i$ its symmetric part. Any library supporting both blocks spans dimension $6+\dim\langle S_i\rangle$, because it contains the full alternating kernel. This gives the preliminary lower bound ten for that purchase constraint.

Put $u_i=x_i\wedge y_i$. Their six coordinates record the skew part up to a common factor. The second compound (matrix of two-row and two-column minors) of $S_i$ is $-u_i u_i^t/4$, by expanding the two terms defining $S_i$. Taking six independent $u_i$ gives six independent compounds. If the symmetric span has dimension $k$, all compounds lie in the image of its symmetric square of dimension $k(k+1)/2$. Hence $k\ge3$, proving the lower bound nine.

Write $D(x,y)=(x+y)(x-y)^t$. For nine products use $D(e_i,e_j)$ on all six edges of the complete graph, and $D(-e_i,e_j)$ also on the three edges of a spanning tree. The sums on the tree generate the traceless diagonal, including $C$, and subtracting these diagonals exposes all six wedges. In particular simply reaching a high projected rank would have been inadequate. For the control, replace $e_4$ consistently by $2e_4$ (apply the same diagonal change of basis to **all** terms). The six wedges still span. Now $C$ is absent because $1+1-1-1/4\ne0$. Transporting $C$ with the purchases restores the result.

## Why erasure needs two more

A surviving service after every loss has no indispensable purchase. Remove a coloop, meaning a column independent of all others, if one exists. Its coefficient in every reading of the target would have to vanish. Thus it can be removed without affecting erasure recovery. An irredundant service of at most ten would therefore span exactly nine dimensions. Now $k=3$, and the six independent compounds from the lower proof already span all possible compounds. In a wedge basis formed by the six independent $u_i$, their squares are diagonal. The only other rank-one squares in that span are on those six lines. Thus every purchase contributes to at most one wedge direction in that basis. Each direction would need two copies, contradicting ten.

Here is an eleven-purchase construction. Coordinates start at one. Use the following $D(x,y)$ with the indicated relation weights, letting every independent sign vary.

| $x$ | $y$ | Weight per term |
|---|---|---:|
| $\pm e_1$ | $e_2$ |48|
| $\pm e_3$ | $e_4$ |200|
| $(\pm3,\pm4,0,0)/5$ | $e_3$ |100|
| $e_1$ | $e_4$ |$-150$|
| $(-3,\pm4,0,0)/5$ | $e_4$ |$-125$|

The weighted sum is zero. Indeed even the first moments vanish within each group sharing $y$, and the diagonal differences cancel. Thus every single erasure preserves the span. The first three groups supply wedges $12,13,23,34$. Their symmetric sums supply $11-22$, $33-44$ (diagonal differences), the difference between $\operatorname{diag}(9,16,0,0)/25$ and $33$, and the symmetric $12$ cross. These span the traceless diagonal and that cross. All remaining symmetric parts can be removed, exposing wedges $14,24$. This proves sufficiency without any numerical rank tolerance. The receipt clears the common denominator five in each factor.

This transfers the lift test in both directions. The missing second block predicts an extra requirement in the symmetric projection of any proposed library. Conversely the compound obstruction shows why retaining the least possible symmetric span cannot provide a shortest robust lift. Eleven products require **more** symmetric freedom even though only one symmetric direction is requested.

## The four extra products form a tetrahedron

The dimension lower bound ten for the installed first block is **not attainable**. In the entry coordinates $a,b,c,d$ of $X$ put
$$
     s=a+d,\qquad x=a,\qquad y=d-b,\qquad z=c+d.
$$
Apply the same coordinates on $Y$. Directly evaluate the installed seven [products](sixtysix/calibrationsactions.py) on the diagonal $Y=X$. Up to sign they give
$$
 s^2,\quad z(s-x),\quad x(s-y),\quad z(s-x),\quad x(s-y),\quad
 y(s-z),\quad y(s-z).
$$
These span a four-dimensional space $W$. Every nonzero factorizable quadratic in $W$ is on one of those four lines. Indeed if divisible by $s$ it is proportional to $s^2$. Otherwise, modulo $s$ the two linear factors have disjoint support since the squares of $x,y,z$ are absent. Rotate cyclically to write the product $(x+t s)(p y+q z+r s)$. Modulo $W$ it becomes
$$
             s((r+p)x+t p y+(t+1)q z).
$$
The three coefficients must vanish. If $p\ne0$ this forces $t=q=0,r=-p$ and if $q\ne0$ it forces $t=-1,p=r=0$. This proves the assertion. Both orders of the factors already occur for each of the three nonsquares. Thus any purchase keeping $W$ cannot help.

Adjoin $s(x+y+z)$ to $W$. Buy $(x+y+z)\otimes s$ and
$(x+s)\otimes(y+z/2)$ and its two cyclic rotations. All four have the same new symmetric image modulo $W$. In the skew quotient by $x\wedge(s-y),y\wedge(s-z),z\wedge(s-x)$ use coordinates $x\wedge s,y\wedge s,z\wedge s$. The wedges of the four purchases are
$$
             (1,1,1),\quad (1,-1,-1),\quad (-1,1,-1),\quad (-1,-1,1).
$$
Their differences span the quotient. The original seven already separate $W$ from the three old wedges. Therefore the four additions expose all six skew directions and lift both blocks. The check clears the denominators. A tempting shortcut is to transpose purchases. Swapping $X,Y$ only gives the adjugate of the same block. Swapping $A,B$ instead need not preserve $W$. The tetrahedron measures exactly what both shortcuts overlook.


## Return to a doubled cross on nine purchases

Use [LXV's notation and hypotheses](campaign65_calibrationsedge.md#both-operands-mixed-in-a-single-purchase) for the actual six installations and either sparse rank-four command $C$. Keep every original loss. The previous bounds are nine or ten with one doubly mixed purchase and ten with two single-sided freedoms. We sharpen the necessary conditions at nine. In particular **a diagonal rectangle with a visible diagonal is now completely excluded**, even allowing doubled corrections. The gain-100 comparison still fails on [six separated products](campaign64_calibrationsedge.md#why-freeing-both-directions-still-fails-on-six-separated-products).

Use the one mixed purchase, ranks two by LXV. Let $k=|Z|$, where $2\le k\le4$ counts the non-$K$ inner factors among the other eight. In outer coordinates split the protection and command, contracted at $\omega(H)=0,\ \omega(g)=1$, into
$$
          0=W+X_0 T Y_0^t,\qquad
          C=D_*+X_0 \Delta T Y_0^t .
$$
Here $W,D_*$ are from $Z$ and the mixed purchase, hence supported on $U\otimes V$. The mixed command weight is zero. $X_0,Y_0$ are the remaining $8-k$ column lists, $T$ invertible diagonal since these dyads are exterior, and $\Delta$ is their diagonal command weight. Their projections modulo $U,V$ have rank two since $C$ has rank four. In particular
$$
       \operatorname{rank}X_0,\operatorname{rank}Y_0\le6-k,\qquad
       \operatorname{rank}W\le4-k,\qquad
       \operatorname{rank}D_*\ge k-2 .                                  \tag{1}
$$
Indeed the projection of $Y_0$ modulo $V$ supplies a two-dimensional kernel for $X_0T$, and conversely. Intersect the column span of $X_0$ with $U$ for the second bound. More strongly $D_*$ must still have rank at least $k-2$ **after** projecting out the column span of $W$, or projecting out its row span. Both are already present on the other side of the command.

In the diagonal case with visible $h_1$, take the two cross coordinates of [the phase block test](campaign65_calibrationsedge.md#a-further-test-when-an-inner-diagonal-is-visible). The projection modulo $E$ of protection has nonzero coefficient at each cross along $h_1$, since its bottom right entry is zero and it has rank two. The command modulo $E$ is zero, since it is proportional to the same matrix and has upper left zero. At each doubled cross the two weights are distinct by the invertible stack. Thus solving the two equations separately on that cross shows **each** correcting dyad there is proportional modulo $E$ to the very same correction required of a singleton. The proportionality factor is nonzero since the dyad is outside $K$.

By the two-block calculation of LXV one of the two cross corrections is unique as an actual dyad up to scale. Indeed alternatives would need $p$ proportional to both $e$ and $x$, independent vectors. At that unique cross the protection therefore returns exactly a multiple of $h_1$, and the command exactly zero. Hence the corresponding entries of $W,D_*$ vanish. Also $W_{11}=0$ and $D_*$ is off-diagonal. With $k=2$ both command weights vanish, so $\operatorname{rank}X_0=\operatorname{rank}Y_0=4$ and $\operatorname{rank}W\ge2$ by the six-column product bound. This contradicts the two zeros. At four, (1) requires a rank-two $D_*$ immediately. At three, $W$ has rank at least one since the command requires both remaining ranks at least three, with only five columns. Its row or column line therefore contains the corresponding support of $D_*$ by the two zeros. This contradicts the projected form of (1). These conclusions use actual dyads at the unique cross, stronger than equality of their classes.

## The exceptional plane test

For the alternative in which $S\cap K$ is an entire conic plane, the following new necessary test holds:
$$
                            S\cap E\ne0 .
$$
Indeed project on all functionals killing $E$. For the mixed purchase the dimension of this image is $4-\dim(S\cap E)$ by its two full factor ranks. Write $\Gamma$ for the map taking the $k$ coefficients of the positions in $Z$ to their outer dyad sum. Put $D$ for their diagonal command multiplier. The [ordinary-line result](campaign65_calibrationsedge.md#both-operands-mixed-in-a-single-purchase) forces both projected answers onto the **same** line $\mathcal L$. Thus the mixed image is contained in
$$
           \mathcal L + \Gamma\{v:\Gamma Dv\in\mathcal L\}.
$$
If the image has dimension four then $\operatorname{rank}\Gamma\ge3$. Modulo $K$ the inner dyads in $Z$ are multiples of a common nonzero vector, as seen by restricting the inverse-stack row equation of LXV to the one-dimensional quotient $S/(K\cap S)$. Absorb these scalars into the outer coordinates. Thus $\Gamma D\mathbf 1=0$. If all command weights vanish, (1) forces $k=2$, impossible. If some vanish, the nonzero ones form a dependence among at most three dyads. Such a dependence must consist of two proportional dyads. Three with all coefficients nonzero would have their left and right ranks summing to at most three, giving a common factor contrary to the invertible stack. Two nonzero weights can give at most rank one in $D_*$, forcing $k\le3$ and $\operatorname{rank}\Gamma\le2$. Thus all weights are nonzero. Now $\operatorname{rank}\Gamma=3,\ k=4$ and $\{v:\Gamma Dv\in\mathcal L\}$ has dimension at most two, also impossible.

This excludes every conic disjoint from the exterior space. It gives no exclusion when the whole conic is exterior. A diagonal with both basis dyads invisible likewise remains open. The reverse lesson of the Clifford calculation applies here too. A single projected command hides the restriction that the same scalar measurements must produce the protection relation. Requiring a common lift eliminates one doubled cross alternative even though the number of purchased products did not change.
