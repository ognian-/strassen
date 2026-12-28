# LVI · Through one missing pair

[LV coupled frames](campaign55_threeframes.md) · [LIV parameters](campaign54_veronese.md) · [Scope](campaign56_plan.md)

## Choice before the transfer

Use all missing-pair projections, each after regrouping. I expect the grouped arrows in any such minimizer to contain **no directed path of length two**, a stronger obstruction than excluding a strong cycle. Test a new non-star example with two sources and two targets. For the reverse scalar test use the two alternative projective coordinates $\lambda=1/3,1/2$ supplied by the LVI wire work. Place $p=(\lambda,1-\lambda)$ on a star of LV links, $q=(1,-\lambda)/(1-\lambda)$ on the reverse star, and then use both together. Keep the two columns at zero and infinity, and the same three full labels as LV. Test simultaneous legality before measuring travel. I expect that the scalar defect cancellation does not suffice to put both stars on the same pair-selector list. Price ordinary moves first. Separately permit deletion of one whole link at unit price within the same inverse family, and price the changed scalar entries of its grouped matrices in either link order. Recompute the full tensor after every edit. A scalar wire constraint on the starting address need not hold on the route.

## Classification over an arbitrary field

Use canonical pairs from the actual full products of an exact $7a$ list. Keep the grouping by equal projective short label and write $j\to i$ when a grouped long matrix has a nonzero row-$i$, column-$j$ off-diagonal pair block. The following conditions are equivalent.

1. Deleting any one pair leaves an optimal compression after regrouping.
2. **There is no directed path of two edges**, including a return to the start.
3. Every subset gives an optimal compression after regrouping.

Thus every vertex is a source, sink or isolated. Every such graph occurs over the rationals. A genuine coupled component can survive, but even a two-cycle cannot. This is a statement about projected grouped matrices, allowing new minimal factorizations on every restriction. The raw list can retain more terms. A graph arising in the coordinates of a repeated full label need not be invariant under another choice of equal-label basis.

### What the return equations say locally

Let $P_s$ denote the crossed projectors of [LV](campaign55_threeframes.md#what-counts-as-a-restriction). Superscripts are pair blocks. At a missing $k$ the precise test is
$$
                   P_s^{ik}P_t^{kj}=0
              \quad (i,j\ne k,\ \text{all }s,t).                     \tag{1}
$$
In particular testing only the diagonal $i=j$ loses constraints. If (1) holds for every $k$, the return through a set of discarded vertices is a sum of zero matrices, proving 1 implies 3. Condition 2 gives (1) immediately. The issue is that products of nonzero blocks can themselves vanish.

For a rank-one short label $s=xy^\top$ factor the corresponding grouped block as
$$
 G_s^{ik}[b,u\,;\,d,v]
       = H_s^{ik}[b,d]\,(R_i^\top Jy)_u (Jx)_v ,
$$
using the [LIV row restrictions](campaign54_veronese.md#the-parameters). Here $H$ is the resulting two-by-two **coefficient** matrix. LIV uses the letter for a different pre-inversion matrix. Full terms have no off-diagonal blocks. Write $t=x'y'^\top$. Direct multiplication in the crossed indexing shows (1) holds for this choice precisely when at least one of
$$
 (Jy')^\top R_k Jx,\qquad H_s^{ik}y',\qquad x^\top H_t^{kj}
$$
vanishes. Indeed after contraction the free indices give the outer product of the last two vectors times $y,R_i^\top Jy,x',Jx'$ and the displayed scalar. This classifies an individual return without any genericity assumption. To see the effect of *all* returns we have to keep the direction spaces.

### The projection that sees every arrow

Work temporarily with transposes, reversing all arrows. The images of the rank-one-label projectors $P_s^\top$ give the residual space
$$
   \mathcal V=F^2\otimes\left(\bigoplus_i\mathfrak{sl}_2(F)\right)
$$
by grouping the first short bit with the within-pair position. The matrices $X(x)=x(Jx)^\top$ are traceless and any three distinct projective points are independent by the quadratic Vandermonde determinant, including in characteristic two. In the [quadratic frame](campaign54_veronese.md#the-residual-tensor-has-an-explicit-inverse), the image at a fixed first direction $x$, summing over second directions, is exactly $F^2\otimes X(x)\otimes A_x$, where $A_x$ denotes the column space. Indeed the rows lie there and these direct summands together have the full residual dimension. Thus on $\mathcal V$
$$
 Q_x=\sum_y P_{xy^\top}^{\top}=I_2\otimes q_x
$$
where $q_x$ projects along the other summands. All these projectors vanish on the complementary full-term spaces, which are block diagonal. In particular every nonzero $Q_x^{ij}$ has image the full two-dimensional $F^2\otimes X(x)$ in the receiving pair. The sum over $x$ is block diagonal. Consequently a single nonzero $Q_x^{ij}$ with $i\ne j$ requires at least **four** distinct first directions on the same arrow. Together their images span the entire six-dimensional residual at $i$. Under (1) no transposed projector can now leave $i$ for a different vertex. It would annihilate this span by (1) and also annihilate the full-term summand.

It remains to show that forgetting the second direction loses no arrow here. Compress to any two vertices with an arrow. By condition 3 this is again optimal. If neither direction of this pair has an off-diagonal $Q_x$, the compressed $A_x$ are coordinate spaces. Each coordinate occurs at exactly three points by the quadratic frame. The opposite spaces $C_y$ must then be coordinate too, as follows.

* If the two triples differ, each coordinate $i$ has a pure point $x$. Its scalar row in the [small rank test](campaign54_veronese.md#why-test-the-ranks-before-inverting) must have rank sum two. Each $C_y$ with nonzero $i$ component contributes one except possibly at the single exceptional image of $x$. There are at most three such $y$, and at least three since the quadratic columns must project onto that coordinate. The two counts add to six, equal to $\sum_y\dim C_y$, forcing coordinate spaces.
* If the two triples agree, each full point has rank sum four. From the six dimensions in the opposite spaces exactly two must be lost at the exceptional images. The diagonal pairing can lose two only if each $C_y$ at such an image contains the associated coordinate axis, including both if the images coincide. The three full points exhaust all six dimensions this way.

The inverse then splits coordinatewise, contradicting the arrow. Thus there is a $Q$ arrow within the pair. It cannot be the reverse of a transposed projector arrow by the full-span argument. Every transposed arrow therefore has a $Q$ arrow in that direction, and none can be followed by another. Reversing all arrows proves 2.

### Realizing every allowed graph

Over the rationals choose distinct positive integers $x_i$, set $y_i=x_i^2$, $\alpha_i=y_i/x_i$, $R_i=\operatorname{diag}(1,\alpha_i)$. Use full multiplicity at zero and infinity on both lines, with the second line rotated by $J$. At the extra points take the corresponding columns of two identity matrices $A,C$ modified once for each desired off-diagonal block $(i,j)$ by
$$
       A_{ji}=z_{ij}\ne0,\qquad
       C_{ij}=-z_{ij}\,\frac{y_j-\alpha_jx_i}{y_j-y_i}.
$$
Every product of two off-diagonal updates vanishes even with any diagonal matrix between them. The frames are invertible. Between extra points the two linear contributions to each small entry cancel, and all quadratic contributions vanish. The two full-to-full nonzero blocks and the four collections of full-to-extra or extra-to-full blocks give rank sum $6a$. The label groups compute the tensor by the LIV inverse. Removing the two common directions in the quadratic frames shows that $q_{x_i}$ on the quotient uses the $i$th column of $A$ times row $i$ of its inverse, up to diagonal coordinate scalings. Thus every specified block actually occurs. No additional arrows can be created by inversion since matrices supported on the diagonal and these arrows form an inverse-closed algebra, and the dual changes have the same support after transposition. The construction permits any distinct positive $x_i,y_i$ with distinct ratios, where each list is separately distinct.

## Sending the wire weights back to the coupled list

The [two scalar prefixes](campaign56_twohalves.md#which-partial-matchings-can-be-merged) on partial wire readings share the same lifted continuations but force different parameters. For $\lambda=1/3,1/2$ use
$$
 p=(\lambda,1-\lambda),\qquad q=(1,-\lambda)/(1-\lambda),\qquad
 D=\begin{pmatrix}1&1\\0&1\end{pmatrix},\qquad pDq^\top=0 .
$$
On LV's $x=(1,2,3),y=(2,6,3)$ put $p$ on blocks $(0,1),(0,2)$, or $q$ on blocks $(1,0),(2,0)$. Try both together as well. A further control uses one more pair and the three nonzero weights $p_iD_{ij}q_j$ on blocks $(i,j+2)$ for $i,j=0,1$, using $x=(1,2,3,4)$ and $y_i=x_i^2$.

| Weights carried by a presentation | Pre-inversion rank sum needed | Rank sum found | Least link deletions to a split | Least changed grouped scalar entries |
|---|---:|---:|---:|---:|
| $p$ alone or $q$ alone | 18 | 18 | 2 | 40 |
| Both on three pairs | 18 | 22 | inadmissible | inadmissible |
| Three weighted cells on four pairs | 24 | 24 | 3 | 60 |

Both parameter choices give the same bills. In the failed placement the inverse exists, but four mixed incidences $(0,0),(1,1),(1,2),(2,2)$ have rank one instead of zero. The wire equation buys one scalar cancellation. It fails the stronger incidence test on the very same nonzero weights. On every admissible arrow exactly four first directions occur, and their crossed rows together have rank six. The [calculation](fiftysix/returns.py) evaluates every physical cell and all projections after each deletion in every order. The LV broken path and completed cycle give the reverse failures. The broken path has one projection of length 20 instead of 14 even though there is no return to the same vertex.

Invariance and travel require different checks. Distinct full labels supply the separate matrix units on the pair spaces. Thus invariant sums correspond exactly to vertex sets closed under arrows, and any simultaneous split into pairs must have no arrows between them. Common conjugations and local basis changes preserve the grouped obstruction, so the distance to a split by those moves is infinite on every displayed admitted starting list. In the separate link tariff one operation deletes an entire specified link in both frames and rebuilds the exact list. Every surviving link remains an obstruction. The scalar tariff counts changed entries of the grouped long matrices in fixed coordinates with fixed short representatives, excluding work to invert or refactor. Each deletion changes twenty scalar entries, and the same total separates the original and final arrays. This certifies the price even against a direct simultaneous edit to that endpoint. The wire restrictions concern only the initial coefficients and expire before the first edit.

[Archive](../artifacts/campaign56/returns.json) · [Independent projector and scalar tests](../test_composition56_returns.py) · [Changing the common frame in the binary split case](campaign56_commonmove.md)

The contrast transfers in both directions. The three scalar defect cells fit a four-pair geometry when their vertices are separated by role. Identifying a receiver with a sender can force new return equations. Conversely the charged distance can stay constant across two wire prefixes with provably different legal suffixes. A travel bill on its own would merge distinguishable histories.
