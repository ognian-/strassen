# The two sets of six labels

[The fixed products](unit_torus.md) · [Tangent quartic](tangent.md) · [First returns](polar.md) · [The Langlands input](jacobian.md) · [Exact calculation](segre.py)

The hidden five-plane on the twenty triples of six labels now occurs in three ways. It is the filtration of [two local representations](crystal.md), the integral span of the [products of three differences](../../campaign54_hodge.md#integral-arithmetic-of-the-matching-form) and, after a change with nontrivial index, an eigenspace on fifteen pairings. A multiplicative version records six ordered points on a projective line and two further marked points on their double cover. Its ordinary **additive** marginal determines the branch configuration. The forgotten fibre itself gives a Kummer surface after a two-element quotient.

The outer action of $S_6$, the bracket description of the Segre cubic and its projective dual are classical. See [Howard, Millson, Snowden and Vakil, §§4.7–4.9](https://math.stanford.edu/~vakil/HMS/nptsnov6.pdf#page=17) and [Dolgachev, equations (5)–(6)](https://londmathsoc.onlinelibrary.wiley.com/doi/full/10.1112/blms.13033). We derive the maps here to establish the **specific** integral change of basis, parameters and markings for this problem. We work in characteristic zero unless specifying a reduction. These calculations are new applications in the review, with no priority claim.

## 1. Matchings and pentads

Let $I=\{0,1,2,3,4,5\}$ be the original labels. Write $\mathcal M$ for the fifteen partitions into three pairs. A pentad is a partition of the fifteen edges of $K_6$ into five members of $\mathcal M$. There are six pentads, denoted by $P$ or $Q$. Use lexicographic order throughout, first on the sorted pairs in each matching, then on the sorted lists of matching numbers. From zero, the six lists are
\[
  (0,4,8,10,12),\ (0,5,7,9,13),\ (1,3,7,11,12),\
  (1,5,6,10,14),\ (2,3,8,9,14),\ (2,4,6,11,13).
\]
These exhaust the possibilities by choosing the matching containing 01, then a disjoint one containing 02, and completing the partition. Indeed the complement of two disjoint matchings is a triangular prism whose decomposition is forced. Each ordered disjoint pair therefore gives one pentad, for $15\cdot8/(5\cdot4)=6$. Two pentads meet in a unique matching $\pi_{PQ}$ and every matching occurs in two pentads. For each original edge $i j$ the three matchings containing it give three pairs $PQ$. They form a matching $N_{ij}$ on the *new* labels.

This action is faithful. The pentad action determines the action on matchings, hence on edges and original vertices. A transposition of original labels acts by three disjoint swaps on the pentads. Thus the action on the two six-element sets differs by the exceptional outer automorphism. In particular a branch point with number 3 need not correspond to the old vertex 3 in a calculation.

For the finite symplectic interpretation use even subsets of $I$ modulo complementation over $\mathbb F_2$, with the alternating intersection form. The fifteen nonzero vectors are pairs, and the fifteen maximal isotropic planes are matchings, since three disjoint pairs sum to zero. Adjacency of planes meeting in a line means sharing one edge. This gives a level-two comparison with the [historical symplectic link](sp4.md). The different residue field matters.

## 2. A signed integral map

Let $A$ be the adjacency matrix for sharing one edge, $C$ the six-by-fifteen pentad incidence and $J$ an all-ones matrix of the indicated size. For $M=(a_1b_1,a_2b_2,a_3b_3)$ let
\[
 Z_{T M}=\operatorname{sgn}(a_1,b_1,\ldots,a_3,b_3)
              \prod_{j=1}^3 \bigl([a_j\in T]-[b_j\in T]\bigr).
\]
The product with the permutation sign is independent of the orderings used within $M$. The action on rows and columns consequently has a sign twist. We use $Z$ here for all fifteen columns, separately from the five-column basis in [the lattice calculation](strong.md).

Each adjacent pair has one common neighbour and each nonadjacent distinct pair has three. The two products of differences overlap on four transversals with negative relative sign for a shared edge and two with positive sign for disjoint matchings, by following alternating cycles. These counts give
\[
 A^2=3I-2A+3J,\qquad
 Z^\top Z=6I-6A+2J,\qquad
 C^\top C=I+J-A,\qquad CC^\top=4I+J.
\]
The eigenspaces of $A$ for $6,1,-3$ have dimensions $1,9,5$. Thus $Z^\top Z$ is 24 times the last projector. Also $ZZ^\top=24P_K$ on the triples, by the [noncrossing unit minor](primitive.md) and the dimension of $K$. Write $K_\mathbb Z=K\cap\mathbb Z^{20}$ and $L=\ker(A+3I)\cap\mathbb Z^{15}$.

**The map on these lattices has Smith factors $2,4,4,4,12$.** The columns of $Z$ generate $K_\mathbb Z$. Their five noncrossing members give a basis. Their Gram matrix has determinant 5,184 by substitution in the displayed formula, or by the induced $K_{2,3}$ graph. Its entries are even and all are $-1\bmod3$. These facts give factors $2,6,6,6,12$ by the determinant. Now $L=Z^\top K_\mathbb Z^*$, where the dual lies in $K$ with its ordinary dot product. Indeed $Z^\top v$ is integral exactly when $v$ pairs integrally with the image of $Z$. Hence $Z L=24K_\mathbb Z^*$, with the claimed factors and index 1,536. Rationally the inverse is $Z^\top/24$. This is a new way to see the cost of changing from the planar matching coordinates to a symplectic graph.

## 3. Twenty triples become twenty other triples

Define $H=ZC^\top/2$. Exactly two matchings of a pentad are transversal to any fixed triple. Indeed the three internal edges of the triple occur in three distinct matchings of the pentad. Thus $H$ has entries in $\{0,1,-1\}$. The formulas in §2 imply
\[
 HH^\top=24P_K,\qquad H^\top H=24I-4J,\qquad
                      Z^\top H=12 C^\top-4J.
\]
The last formula uses that a matching outside a pentad meets three of its members. By transitivity the first matrix has diagonal six. So every entry of $H$ is $\pm1$. The row sum is zero. For triples at distances $1,2,3$ (the number of exchanged labels) the row dot products are $-2,2,-6$ by the [middle projector](primitive.md). Therefore
\[
           \Psi(T)=\{P:H_{TP}=1\}
\]
is a bijection onto the twenty triples of pentads. It swaps distances one and two, and preserves complementation.

Two more integral prices follow. On $\mathbb Z^6/\mathbb Z\mathbf1$, $H$ has index 16 in $K_\mathbb Z$, since the Gram determinant on five columns is $24^5/6$. Reduction modulo two has rank one, hence the Smith factors are $1,2,2,2,2$. On the sum-zero lattice $A_5$, the integral map $H/2$ multiplies the metric by six. Its index is $\sqrt{6^5\cdot6/5184}=3$. This distinguishes the integral quotient, the sum-zero lattice and a rational identification. [The certificate](../../../artifacts/campaign57_pilot/gln_segre.json) lists the full triple map.

## 4. Multiplication and the six points

Take $t_T\in k^\times$ over a field $k$ of characteristic zero, with products one on all proper faces. Then
\[
           t_T=d\prod_{P\in\Psi(T)} r_P,\qquad d^2\prod_P r_P=1.        \tag{1}
\]
The parameters $r_P\in k^\times$ and $d\in k^\times$ are unique up to $(r,d)\mapsto(c r,c^{-3}d)$.

To prove this, over an algebraic closure the map from the product-one torus of the $r_P$ has exponent lattice map $H/2$ on the sum-zero cocharacters. It lands in the [five-dimensional torus](unit_torus.md#1-five-multiplicative-coordinates) and has full rank by §3. It covers that torus, with kernel the common cube roots of unity. To descend the parameters, put $r_0=1$. The ratio $r_P/r_0$ is
\[
   \frac{t_{\Psi^{-1}(\{P,R,S\})}}{t_{\Psi^{-1}(\{0,R,S\})}}
\]
for any other two pentads $R,S$. Thus every ratio and then $d$ are in $k$. Complementation gives the last condition in (1). The third root was needed only for a particular choice of common scaling.

With distinct $r_P$ this gives a curve
\[
                 \mathcal C:\quad y^2=f(z)=\prod_P(z-r_P).
\]
It has six ordered rational branch points and two additional points over 0 and infinity, specified by $y(0)=1/d$ and $y/z^3\to+1$ at infinity. Scaling the parameters acts by $(z,y)\mapsto(cz,c^3y)$. Conversely use two marked points with distinct nonbranch images on a hyperelliptic genus-two curve to fix those images at zero and infinity, and the sign and leading coefficient by the marked point at infinity. These give (1). Simultaneous application of the hyperelliptic involution is an isomorphism of marked models. The change $t\mapsto-t$ reverses the mark at zero alone. Inversion exchanges the two marks via $(z,y)\mapsto(1/z,d y/z^3)$.

## 5. What the additive reading sees

Use $x_i=\sum_{T\ni i}t_T-\sum_Tt_T/2$ as in [the cubic constraint](unit_torus.md#2-add-up-the-multiplicative-entries). For ordered roots put $[PQ]=r_P-r_Q$ in affine coordinates, or the two-column determinant in homogeneous coordinates. For the lexicographic conventions above the identity is
\[
        x_i+x_j=-d\,\operatorname{sgn}(a,b,c,d',e,f')
              [ab][cd'][ef'],\qquad N_{ij}=(ab,cd',ef').                \tag{2}
\]
Here is a way to audit the signs. For a fixed $T$, $M=\pi_{PQ}$ is transversal exactly when the two pentad signs $H_{TP},H_{TQ}$ agree. In the forward direction the two surviving contributions in each pentad have the same sign. Both sides count six matchings. Thus $\Psi(T)$ is transversal to $N_{ij}$ exactly when $T$ contains both $i,j$ or neither. Changing one choice on $N_{ij}$ changes original distance by two, hence exchanges these two cases. This proves the product rule up to sign. Check one term for each edge using §1, or all 300 coefficients as in [segre.py](segre.py).

The five matchings $N_{ij}$ for fixed $i$ partition the fifteen pairs of pentads. Consequently the nonvanishing condition $\prod_{j\ne i}(x_i+x_j)\ne0$ says exactly that the six roots are distinct. Equivalently $e_5(x)\ne0$, by evaluation at $-x_i$ of the monic polynomial with roots $x_j$, using $e_1=e_3=0$. The equality $\prod_{j\ne i}(x_i+x_j)=e_5(x)$ extends to zero coordinates by continuity or by the coefficient identity.

The three points left after sending $r_0,r_1,r_2$ to $\infty,0,1$ are
\[
    \left(-\frac{x_3+x_4}{x_2+x_5},\
          -\frac{x_1+x_2}{x_0+x_3},\
          -\frac{x_0+x_5}{x_1+x_4}\right).                            \tag{3}
\]
This follows by cancelling brackets in (2). Therefore **projective** $x$ recovers precisely the ordered branch configuration modulo projective changes of coordinate. The map is dominant onto the Segre cubic. Its target $\sum x_i=\sum x_i^3=0$ has just ten projective singular points, given by equal squares with three plus and three minus signs. A reducible hypersurface in this $\mathbb P^4$ could not have isolated singularities. The independent three parameters in (3) give the full dimension. On the affine cone an independent rank-four check is the first four rows and columns of the logarithmic Jacobian of the five $f_i$ of [the torus calculation](unit_torus.md). For $g=(2,3,-4,-1,1)$ its determinant is $-109865/576$.

**An example over the rationals.** With those five $g$ we get the branch tuple $(1,24,-24,12,-4,3)$, $d=-1/288$ and projective reading
\[
                 x=(-524,41,484,344,-169,-176).
\]
The last three normalized points are $-25/44,35/12,-175/32$. The [tangent construction](tangent.md) recovers the same six points directly from the quartic.

## 6. The information omitted by projectivizing

Fix the ordered roots and the corresponding reference bracket vector $X$ of (2) with the scalar $d$ set to one. This scalar convention defines a vector even when the product of the chosen roots is not one. A new ordered branch tuple with the same projective reading is a unique fractional linear transform of those roots. Modulo the common scale put that map in the form $z\mapsto(z-u)/(z-v)$. Here $u,v$ are distinct nonbranch points of the projective line. Work on the finite chart for the formulas.

The transformed parameters in (1) satisfy $(d')^2=f(v)/f(u)$. Put $w=f(v)/d'$. The bracket determinant gives
\[
             w^2=f(u)f(v),\qquad x=\tau X,\qquad
             \tau=\frac{(u-v)^3}{w}.                                 \tag{4}
\]
Conversely $(u,v,w)$ recovers the transformed roots, $d'$ and all twenty $t_T$. Inversion of all $t_T$ acts as $(u,v,w)\mapsto(v,u,w)$. The sign change acts by $w\mapsto-w$.

It follows that the fibre of the projective reading modulo inversion is **birational to the Kummer surface of $\operatorname{Jac}\mathcal C$**. In the coordinates of (4), the product $y_1 y_2=w$ factors out the simultaneous hyperelliptic involution on two points of $\mathcal C$. Quotienting by interchange gives the symmetric square modulo that involution. Subtracting the canonical class identifies the latter birationally with the Jacobian modulo $-1$, by Riemann–Roch in degree two. Thus the same Kummer surface appears from two operations, taking the information left over by (3), and taking the [tangent hyperplane to the dual quartic](tangent.md). Keeping $\tau$ leads to the [first-return experiment](polar.md).
