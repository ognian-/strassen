# Campaign LIV · Equality in the dimension bound

[LIV scope](campaign54_plan.md) · [LIII dimension argument](campaign53_tradeoff.md#the-dimension-count) · [Edit slack](campaign54_slack.md) · [Coordinates for all optimal lists](campaign54_veronese.md) · [Binary projection](campaign54_projection.md) · [Determinants](../artifacts/campaign54/pencil.json)

**In every exact $7a$-product scheme for $2\times2$ by $2\times(2a)$ multiplication, exactly $a$ of the short readings have matrix rank two.** These terms alone determine dual bases of the block space in pairs. Each of the other $6a$ short readings has rank one. The result holds over **every field**.

The argument starts with the moving injection used for the dimension bound in [LIII](campaign53_tradeoff.md), where the sources for that bound are given. Here we retain the roots of its determinant as the short direction moves. They account for the entire degree at equality. All proofs below are deductions for this campaign. No priority claim is intended.

## Operators and two counts

For $m$ blocks use the fixed array in the [edit problem](campaign54_slack.md). An exact list of $r$ nonzero products obeys
$$
 \sum_{i=1}^r S_i[\alpha,c]\,N_i[d,j]\,W_i[b,l]
       =[\alpha=b][c=d][j=l].                                      \tag{1}
$$
The three matrices have shapes $2\times2,2\times m,2\times m$. In particular $W_i$ is the output and $N_i$ acts as an input reading. Let $h$ count the invertible $S_i$. Arrange (1) with row $(b,c,l)$ and column $(\alpha,d,j)$. This is an identity of size $4m$. Each summand has rank $\operatorname{rk}S_i$, hence
$$
        \rho=r+h-4m\ge0.
$$
Write $g=2r-7m$. For a projective direction $x$ let $I_x$ be the set of rank-one readings $S_i=x y_i^\top$ after absorbing scalars in $y_i$. Put $n_x=|I_x|$. Let $d_x$ be the dimension of output covectors whose evaluations on the $W_i$ vanish off $I_x$.

Every such output covector has shape $x\otimes\ell$. Contract (1) with it and fix $d=c$. The free index $\alpha$ ranges only in the span of $x$ at every block. Write $L_x$ for the space of the possible $\ell$. On a basis $\ell_s$ the contracted equation is
$$
 \sum_{i\in I_x} y_i[c]\,(x^\top W_i\ell_s)\,N_i[d,j]
                 =[c=d]\ell_s[j].
$$
The right hand side has rank $2d_x$ across $(c,s)$ versus $(d,j)$. Thus $n_x\ge2d_x$. At equality the $N_i$ in this group span exactly the readings with both rows in $L_x$. A set of terms with a single proportional invertible label has **no** nonzero output covector supported there. Contracting (1) would require a multiple of that label to equal a nonzero matrix supported on one column.

## A moving minor

Use independent generic variables when needed. Extending the field does not change any ranks or proportionality classes under discussion. Let $\mathcal W$ have the vectorized $W_i$ as columns. It is onto by (1). Put $H=\ker\mathcal W$, of dimension $r-2m$. For a two-vector $v$ let $\mathcal N(v)$ have rows $v^\top N_i$. Define
$$
 D(u,t)=\operatorname{diag}(u^\top S_i t),\qquad
 \mathcal W D(u,t)\mathcal N(v)=(u\otimes I_m)(t^\top v).
$$
Take a generic $t$, an independent $t'$, and the dual vectors $v',v$ in this order, so $t^\top v'=t'^\top v=1$ and the crossed pairings vanish. For $u,u'$ independent put
$$
 Q=D(u,t)\mathcal N(v),\quad P=D(u',t)\mathcal N(v),\quad
 B=D(u,t')\mathcal N(v)-D(u,t)\mathcal N(v').
$$
The image of
$$
 \Phi(u,u')=
 \begin{pmatrix}P&Q&0\\ B&0&Q\end{pmatrix}
$$
lies in $H\oplus H$. It has $3m$ independent columns generically. Indeed at a zero $(X,Y,Z)$, multiply the first equation by $D(u,t')$, subtract the second times $D(u',t)$, and cancel the invertible $D(u,t)$. Apply $\mathcal W$ to obtain $u\otimes Y+u'\otimes X=0$. Hence $X=Y=0$. The input readings together are injective by (1), so $QZ=0$ gives $Z=0$. This recovers $g\ge0$.

Choose fixed coordinates on the two copies of $H$ and a nonzero $3m$-row minor. It retains $m+s$ rows in the first copy and $2m-s$ in the second. The last two column groups force $0\le s\le m$. Let $l$ denote the number of omitted rows in the second copy, so $l=(g-m)/2+s$ and $0\le l\le g$. The minor is homogeneous of degrees $(3m-s,s)$ in $(u,u')$. Adding a multiple of $u$ to $u'$ leaves it unchanged by column operations. Consequently it factors as
$$
                 \det(u,u')^s f(u),\qquad
          \deg f=3m-2s=2m+g-2l.                                   \tag{2}
$$
For example over the rational function field in $u$ this follows by resolving $u'$ along $u$ and one transverse vector. The coefficients of $\det(u,u')^s$ as a polynomial in $u'$ have no common nonconstant factor, by the two pure powers. Thus $f$ is polynomial over the original coefficient field with $t,t'$ adjoined.

### Charging the roots separately

For generic $t$ the roots in projective $u$ of $u^\top S_i t$ coincide precisely within the sets $I_x$ and within each proportionality class of invertible labels. Indeed two invertible maps sending a generic $t$ to the same line differ by a scalar, and an invertible map cannot have a fixed image line for generic $t$.

Projection of $H$ onto a set of $n$ term indices has dimension $n$ minus the dimension of output covectors supported there. This is the annihilator identity $H^\perp=\operatorname{im}\mathcal W^\top$. At a root choose $u'$ transverse.

* On $I_x$ both $B$ and $Q$ vanish in the second copy of $H$. This costs at least $n_x-d_x$ dimensions there. Omitting $l$ rows can hide at most $l$ of these, so the minor has deficiency at least $n_x-d_x-l$.
* On an invertible class of size $n$ the two copies of $H$ project onto all $2n$ coordinates. Both $Q$ restrictions vanish. The two parts of the first column group are proportional on these coordinates, since the $\mathcal N(v')$ term has vanished and all labels are proportional. The deficiency is at least $n$ before dropping rows and $n-g$ in the minor.

A square polynomial matrix with deficiency $b$ at a point has determinant vanishing to order at least $b$. Constant row operations make that many rows vanish there. The transverse factor in (2) is a unit at the point. Thus these are lower bounds on orders of distinct roots of the **same** nonzero $f$.

## Exact equality and the trace identity

At $g=0$ we have $m=2a$, $r=7a$ and $l=0$. Counting the roots of (2) gives
$$
 4a\ge h+\sum_x(n_x-d_x)=7a-\sum_x d_x,\qquad
 3a\le\sum_xd_x\le(7a-h)/2.
$$
The identity flattening gave $h\ge a$. Hence $h=a$, $n_x=2d_x$ for every $x$, and all the root orders above are exact. Transposing the short matrices and exchanging the two long legs gives the dual statement for the directions $y$.

Since $\rho=0$, the summands of the identity in (1) have independent images and are complementary idempotents. In particular
$$
 \boxed{ S_i^\top W_j N_i^\top S_j^\top=[i=j]S_i^\top. }             \tag{3}
$$
Indeed in this flattening the $i$th term first contracts $(d,j)$ with $N_i$, applies $S_i^\top$, then inserts $W_i$ in positions $(b,l)$. In a product of two summands the middle contraction is $W_jN_i^\top$. The outer maps can be cancelled by surjectivity and injectivity. The trace of the $i$th summand is
$$
                     \langle S_i,W_iN_i^\top\rangle
                          =\operatorname{rk} S_i
$$
as an element of the field. Thus **any coordinate correction included in this exact list must be on a genuine entry and have coefficient one**. This applies to every designated correction at once, including after projecting away other blocks in the [one-unit proof](campaign54_slack.md#integer-values).

For invertible labels, (3) says $W_jN_i^\top=[i=j]S_i^{-\top}$. Stacking their $W_j$ gives an invertible $m\times m$ matrix, with a prescribed dual given by their $N_i$. This identifies the pairs. It also fixes a useful normalization even when other terms prevent a decomposition into pairs. The [inverse construction](campaign54_veronese.md) gives the remaining compatibility conditions and an integral example with fourteen distinct labels. The [projection calculation](campaign54_projection.md) explains what changes when some of the unit products are removed.

## A bound on changes to zeros in the other regime

In the binary field there are at most three directions $x$ and six invertible labels. At arbitrary $g$, charging the same roots gives
$$
 2m+g-2l\ge r-\sum_xd_x-6g-3l.
$$
Since $l\le g$, $\sum_xd_x\ge r-2m-8g$. With $2\sum_xd_x\le r-h$, we conclude $\rho\le16g$.

Split the crossed identity factorization into $r+h$ rank-one terms, preserving all singleton corrections. Write it $F G=I_{4m}$. The complementary projection $I-GF$ has rank $\rho$. A change with short position $(\alpha,c)$, input $(d,j)$ and output $(b,l)$ specifies an edge
$$
                       (\alpha,d,j)\ \longrightarrow\ (b,c,l).
$$
A changed zero is precisely a nonloop. On the correction indices the entry $(GF)_{i t}$ can be nonzero only if the head of edge $t$ equals the tail of edge $i$. Choose a total order of the vertices or its reversal so at least half the nonloops point forward. On these indices $GF$ is strictly triangular in tail order. Thus $z/2\le\rho$, proving $z\le32g$ when $r=R+k$ includes the corrections. If reduction of integral data drops $b$ changes it drops at most $b$ changed zeros and decreases $g$ by at least $2b$. The bound transfers.

The [polynomial checker](fiftyfour/pencil.py) computes actual minors in an affine chart over the rationals. Root orders for seven ordinary products are $1,1,1,1$. For the fourteen-product example and the version with a restored unit the six orders are $2,2,1,1,1,1$. Three deliberately loose lists test the omitted-row and remaining-degree inequalities. These checks illustrate the proof and do not limit it to the sampled fields or sizes.
