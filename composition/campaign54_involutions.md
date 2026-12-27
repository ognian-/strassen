# Campaign LIV · When do two pairs stay coupled?

[LIV scope](campaign54_plan.md) · [Parameterization](campaign54_veronese.md) · [Field counts](campaign54_fieldcounts.md) · [Integer family](campaign54_integerfour.md) · [Frozen four-point prediction](fiftyfour/prospective.md#removing-a-unit-product-and-changing-the-field) · [Evidence](../artifacts/campaign54/involutions.json)

Consider an optimal fourteen-product list on four blocks over a field. Group equal projective short labels. A split means two independent seven-product calculations in some common block basis. **Equal invertible labels always give a split. With different invertible labels there are four kinds of coupled solutions.** In one of them the allowed nonzero entries of a four-by-four array must lie on a projective involution. Its equation gives both a construction and an obstruction.

Write each pair's exceptional direction map as $x\mapsto R_i Jx$, using the [inverse construction](campaign54_veronese.md). Identify the second projective line with the first by the first of these maps. The maps are now the identity and $\sigma$. Denote their chosen linear lifts by $M_0=I,M_1$. This amounts to using $R_1=I$, $R_2=J M_1 J^{-1}$ and writing the old second direction as $J y$. Independent nonzero scalings of the lifts are absorbed into the two coordinates of the parameter spaces. The small blocks now read
$$
 A_x^\top \operatorname{diag}\big([y,x],[y,M_1 x]\big) C_y,            \tag{1}
$$
where $[u,v]$ is the determinant of their two columns. Use $(x,1)$ for a finite point and $(1,0)$ for infinity. In formulas such as $y-x$ we use the affine coordinates. Write $A_x,C_y$ also for their column spaces in a two-dimensional space indexed by the two invertible terms.

At each point a space can be absent, the full plane, an axis, or a mixed line $(a,1)$ with $a\ne0$. A full point means a plane. Call the spaces on each side a frame when the corresponding quadratic columns of the [parameterization](campaign54_veronese.md#the-residual-tensor-has-an-explicit-inverse) form a basis. For every $x$ the sum of ranks in its row of (1) must be $2\dim A_x$, and similarly for each column. These bounds follow separately from invertibility of $\Lambda$. Their sum is precisely the required twelve. All incidence and rank conditions below use these **same spaces**.

## The split cases

If $\sigma$ is the identity, the two full-point sets agree. A full point on one side must lose two from the six dimensions seen on the other side, and the same point is its only possible source. Let $f$ be the number of full points and $t=3-f$. There are $2t$ lines on each side. Each particular line can occur at most $t$ times by independence of the quadratic columns. For a line on the second side, its column rank sum before omitting its own point is $f+2t$ minus the number of occurrences of the perpendicular line on the first side. Losing at most one by the omission, it can reach two only when the perpendicular occurs $t$ times and the omitted entry is nonzero. When $t>0$ the second side must have at least two distinct lines. Thus each side uses two complementary lines $t$ times each, with the corresponding dual lines on the other side. They give a split. If $t=0$ every point used is full and the same conclusion holds. Conversely a pair of triples of distinct points, in two complementary basis directions and the dual directions, gives such a solution.

Now suppose $\sigma$ is nonidentity. For $i=0,1$ put $X_i=\{x:e_i\in A_x\}$, and define $Y_i$ similarly. Each has at most three points. Write $f_0=1$ for the identity map and $f_1=\sigma$.

* At a full $x$ the total loss needed on the other side is two. Thus $f_i(x)\in Y_i$ for each $i$. If the two images coincide the space there must be full. The reciprocal statement holds for full $y$.
* At an axis $x$ with $A_x=\langle e_i\rangle$, the number of points on the other side with a nonzero $i$ component is $6-|Y_{1-i}|$. Only $f_i(x)$ can be omitted. Thus $|Y_{1-i}|=3$ and the point omitted has a nonzero $i$ component. Again this works in reverse.

If one side has no mixed lines, both sides have none. Indeed its two axis sets have size three, so either both kinds of pure axes occur or three points are full. Apply the respective rules above. The solutions are exactly two triples on the first side with their images by $f_i$ on the other.

These are precisely the split solutions for distinct invertible labels. Each full-label group is a single product. Varying the two long bits gives every matrix unit on its two-dimensional block summand. A projection commuting with these units is scalar on each summand. A split must therefore use the displayed two summands. It makes every $A_x,C_y$ coordinate, since the spaces can be recovered from the row and column spaces of the grouped matrices. Conversely coordinate frames give a block diagonal inverse after reordering. No choice of different bases within the rank-one short groups changes this test.

## Four coupled cases

Suppose both sides contain mixed lines. An axis on one side forces three points containing the opposite axis on the other. At least one of these is a pure axis since the other side has a mixed line. Both pure axes on the same side are impossible by the same count. Thus either there is a single kind of axis on each side, opposite to each other, or there are no pure axes.

The full points form the **same $\sigma$-invariant set $F$**. With axes present, write $i$ for the pure first-side axis and $j=1-i$ for the other. Then $X_j,Y_i$ consist only of full points. The inclusions $f_i(X_j)\subseteq Y_i$ and $f_j^{-1}(Y_i)\subseteq X_j$ are bijections. Without axes, both inclusions hold for both maps. Write $f=|F|$ and $t=3-f$.

With axes there are $t$ pure and $t$ mixed lines on each side. If the first-side pure and mixed point sets are $P,M$, the second-side mixed and pure points must be $f_i(P),f_j(M)$ respectively, by the axis rule. Require disjoint point sets on each side. These are automatically frames by first projecting off the pure axis. All mixed-to-mixed entries of (1) must vanish. In fact a mixed row already sees $f$ full points and $t-1$ pure ones, reaching two.

Without axes there are $2t$ mixed points on each side. The mixed submatrix has $2-f=t-1$ nonzero entries in every row and column, all of rank one. Entries in the remaining positions must vanish. With slopes $a_x,c_y$ for the mixed lines the vanishing equation in both cases is
$$
              [y,x]\,a_x c_y+[y,M_1 x]=0.                              \tag{2}
$$

There cannot be $t=3$. Any two distinct mixed rows with three common zeros have proportional cross products
$$
 [y,M_1 x][y,x']\ \propto\ [y,M_1 x'][y,x]
$$
as polynomials in $y$, since their difference with the prescribed ratio has degree two and three projective zeros. Evaluating at $x,x'$ shows both are fixed by $\sigma$. With pure axes all entries between mixed points vanish, giving at least three fixed points. Without axes the six-by-six support has degree two on both sides. Each row shares a nonzero column with another row, hence shares at least three zeros with it. Again there would be more than two fixed points. Thus $f=1$ or $2$.

| Name in the data | First side outside $F$ | Second side outside $F$ | Remaining test |
|---|---|---|---|
| `axis2` | One pure point and one mixed | The forced images | One mixed zero |
| `axis1` | Two pure and two mixed | The forced images | Four mixed zeros |
| `mixed2` | Two mixed | Two mixed | Four mixed zeros and two distinct slopes on each side |
| `mixed1` | Four mixed | Four mixed | Four nonzeros forming a matching |

For the first two rows, the mixed zeros and the axis and full-point rules are sufficient by the local rank sums. For `mixed2` distinct slopes are precisely the two frame tests after removing the full points. This proves necessity and sufficiency there too. Here and below a simultaneous zero of the two coefficients in (2) imposes no condition. If only one coefficient vanishes, (2) is impossible.

## Four nonzero entries force an involution

In `mixed1` move the full point to infinity. In suitable coordinates $\sigma x=r x+s$ with either $s=0$, $r\ne1$, or $r=s=1$. Relabel the four finite points on each side to put the nonzeros on the diagonal. Then
$$
 H_{ij}=a_i c_j(y_j-x_i)+y_j-r x_i-s,\qquad
 H=\operatorname{diag}(h_i),\quad h_i\ne0.
$$
Write $P_i=(1,x_i), Q_i=(1,y_i)$. Form the matrices $U,V$ with respective rows $(a_i P_i,P_i),(c_i Q_i,Q_i)$. Then
$$
 H=U\,\operatorname{diag}(D_0,D_1)\,V^\top,\qquad
 D_0=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\quad
 D_1=\begin{pmatrix}-s&1\\-r&0\end{pmatrix}.
$$
Thus $U,V$ are invertible. This is also exactly the frame condition after removing the full point. Invert the identity to obtain $V^\top H^{-1}U=\operatorname{diag}(D_0^{-1},D_1^{-1})$. The off-diagonal blocks give a nontrivial dependence among the four $Q_i^\top P_i$. Every three are independent, since a sum with two nonzero coefficients on different rows and columns has rank two. Both $D_j^{-1}$ lie in their common three-space. Its annihilator gives a single equation
$$
                 \alpha+\beta x+\gamma y+\delta xy=0
$$
for the four pairs. It cannot factor, since all four $x$ and all four $y$ are distinct. Pairing with the inverses gives $\gamma=\beta$ and $(r-1)\beta=s\delta$.

Hence the graph is $y=\tau x$ with $\tau x=c/x$ in the first case and $\tau x=b-x$ in the second. In both cases $\tau^2=1$ and $\tau\sigma\tau=\sigma^{-1}$. In characteristic two the additive formula allows the identity if the remaining conditions permit it. The finite $x_i$ are nonfixed by $\sigma$, since the reciprocal graph misses zero in the first case and the translation has no finite fixed point.

For $i\ne j$ exclude $y_j=x_i,\sigma x_i$. The prescribed products $a_i c_j$ are now nonzero and symmetric in $i,j$, given respectively by
$$
 -\frac{c-rx_i x_j}{c-x_i x_j},
 \qquad
 -\frac{b-1-x_i-x_j}{b-x_i-x_j}.
$$
For such a symmetric off-diagonal table $p_{ij}$ the exact factorization criterion is
$$
              p_{12}p_{34}=p_{13}p_{24}=p_{14}p_{23}.
$$
Indeed set $a_1=1,c_j=p_{1j}$ for $j>1$. Use $a_i=p_{ij}/c_j$ for $j>1$ different from $i$. The equalities give independence of $j$ and a common $c_1=p_{i1}/a_i$. All other solutions rescale the $a_i$ by one scalar and the $c_i$ reciprocally.

Cross multiplication reduces the criterion to
$$
 \boxed{c^2=r\prod_i x_i}\qquad\text{or}\qquad
 \boxed{2b=1+\sum_i x_i}.
$$
For the first reduction the three pair products are fractional linear functions of $x_i x_j+x_k x_l$, with the same coefficients, since the product of the two monomials is fixed. The three arguments are distinct by the differences of the $x$'s. Constancy forces the displayed equation. For the second reduction use $(x_i+x_j)(x_k+x_l)$ in the same way. These arguments work in both characteristics.

Conversely choose distinct points and a constant satisfying the appropriate equation and exclusions. Recover the slopes as above. If a diagonal entry vanished, its row and any other row would have three common zeros, forcing fixed points. Thus the diagonal matrix is invertible, which also proves the two frame tests. This completes the reverse construction.

The [independent finite tests](campaign54_fieldcounts.md) compare whole sets of frames in both directions. The [integral family](campaign54_integerfour.md) gives a separate arithmetic consequence of the translation formula.
