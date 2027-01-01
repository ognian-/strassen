# A compulsory repeated axis in a degree-ten product

[Prediction](campaign65_product_forecast.md) · [Full phase requirement](campaign64_product_grid.md) · [Finite geometry](sixtyfive/product_grid.py) · [Checks](../artifacts/campaign65/product_grid.json)

A putative degree-ten mixed detector for the degree-33 fourfold has six coefficient conjugates. Among the fifteen products of different conjugates, **some product has a nonzero frequency $2e_i$**. In particular at least one of the six loop weights is necessary. A squarefree quadratic menu cannot realize the observations even though it has full affine span. The required weight refers to a character modulo three, not to an actual square monomial in degree twenty.

## Coupling two decompositions

Use the [fifteen-product lemma](campaign62_product.md) and [the notation for phase readings](campaign64_product_grid.md#setup). On
\[
 G=\{h\in\mathbb F_3^6:\sum h_i=0\}/\langle\mathbf1\rangle
\]
choose a linear section and let $Y_h=(h^*f_s)_{s=1}^6$ over the field of rational functions in the six variables. On any two entries the 81 projected rays are pairwise distinct by irreducibility, coprimality and the full projective orbit. Distinct indices on the conjugates are independent of the **sites** $i$ of the character group.

Take any rectangular block of $Y_hY_h^{\mathsf T}$ with disjoint row and column sets. Use $C_i$ for the coefficient at $2e_i$ and $D_{ij}$ for that at $e_i+e_j$, $i\ne j$. These are all the possible frequencies. On any two-by-two minor let $B$ be the determinant polarization, $B(R,S)=\det(R+S)-\det R-\det S$ on the selected rows and columns. For three distinct sites the frequency $2e_i+e_j+e_k$ has exactly two decompositions. Consequently
\[
                 B(C_i,D_{jk})+B(D_{ij},D_{ik})=0.                 \tag{1}
\]
This holds for all sixty such sums. To see the count, the two nontrivial simultaneous shifts of the residue pattern $(2,1,1,0,0,0)$ both have least degree seven. In degree four this leaves only the two ordinary decompositions. The two polarizations can genuinely cancel. On the six-vector of coordinate characters both terms have opposite nonzero signs on rows $i,j$ and columns $i,k$ of the full outer product. The same cancellation on disjoint rows and columns is obtained by copying the coordinate characters $i,j$ into the first two entries and $i,k$ into the next two. This latter control sacrifices the distinct-ray property.

Assume now that **all loops are absent** in the off-diagonal products. Form a simple graph on the six sites with edges the occurring $D_{ij}$, using any off-diagonal entry. For each nonzero $g\in G$ the edge weights take all three values on $g$. Otherwise the three matrices on any two-by-four block along $h,h+g,h+2g$ are in a space of dimension at most two. This is impossible for three nonzero rank-one matrices with three distinct rays in each factor. Indeed any combination of the first two using both with nonzero coefficients has rank two. In particular:

* Each vertex has degree at least two by using $g=e_i-e_j$.
* Every triple contains an edge, and every partition into triples has a crossing edge, by taking the indicator of one triple.
* The graph is connected, since every component has at least three vertices.

By (1) the polar minors vanish on every two incident edges. When a matrix $D$ has rank $k\ge2$ its polar partner has row and column spaces inside those of $D$. For $k\ge3$ the partner is zero. For rank one $D=ab^{\mathsf T}$ the partner vanishes after projecting modulo $a$ and $b$ in the two factors. These rules follow by choosing bases with an identity block and using minors as in [LXIV](campaign64_product_grid.md#the-second-test).

## Six independent readings are impossible

Suppose the $Y_h$ span dimension six. Fix an occurring edge $ij$ and put $g=e_i-e_j$. All frequencies which change under $g$ meet this edge. Consider any two-by-four block. If the coefficient at $ij$ has rank two, project the four-dimensional factor modulo its row space. All changing frequencies disappear by (1). The projected block is constant along $g$, which by distinctness of the first rays forces zero. This contradicts dimension four of the second factor.

Consider a nonzero block at $ij$ of rank one, $ab^{\mathsf T}$. Project modulo both lines. Again the result is constant along $g$. Both projected factors are everywhere nonzero. The coordinate ratios of each line are phase invariant since they come from the same frequency. Coincidence with a reading at one phase would therefore imply coincidence at all phases. Writing $J$ for the four column indices, we obtain
\[
             b\in\operatorname{span}(Y_{J,h},Y_{J,h+g}).
\]
In particular $b$ has at most one zero coordinate by pairwise independence on every two entries.

Consider now the support graph on **conjugate indices** for this one coefficient. Each participating index has degree at least four. Indeed put that index on the row side with one nonzero entry left on the column side. At least three entries there are nonzero. Put one such neighbor on the row side and repeat. Hence there are at least five participating indices. They form a clique. If $s,t$ participate but are nonadjacent, choose a neighbor $r$ of $t$ and a common neighbor of $s,r$ different from $t$. The minor in rows $s,r$ and columns $t$ and that common neighbor is nonzero, contrary to the rank bound.

On the clique the off-diagonal entries consequently have the form $\gamma\lambda_s\lambda_t$ with all participating $\lambda_s$ nonzero. For example fix a vertex $s$, set $\lambda_t=D_{st}$ for $t\ne s$, and take the ratios $D_{uv}/(\lambda_u\lambda_v)$ on edges avoiding $s$. They all agree by the disjoint minors, comparing edges meeting at one vertex. Use their value for $\gamma$ and put $\lambda_s=1/\gamma$. Set any absent entry to zero.

For every four-index restriction with a participating row available outside it, the vector $\lambda_J$ therefore lies in the displayed span. Fix two indices to solve uniquely for the two multipliers. Include any third index with them in a block, then an arbitrary fourth. At least one row outside participates. Thus the same two multipliers work in all six slots. Neither vanishes, by distinct rays and phase-invariance of the coordinate ratios of $\lambda$. This proves
\[
                     Y_{h+g}\in\operatorname{span}(Y_h,\lambda).
\]
The graph on sites is connected, so four of its edge differences give a basis of $G$. Starting at $Y_0$ all readings are in the span of that one vector and the four associated fixed vectors $\lambda$. The dimension is at most five, a contradiction.

## If fewer readings are independent, every diagonal is determined too

Suppose the span has dimension $d<6$. A frequency outside the squarefree edges in the full matrix is diagonal. Its diagonal entries are conjugate by the chosen field automorphisms fixing cube roots of unity. Thus it is either zero or invertible. Its image lies in a fixed proper span, so it is zero. In particular the entire symmetric matrix has no loops. Project onto $d$ independent coordinates among the original six. Edges remain nonzero by injectivity on the span and symmetry.

An edge of rank at least three would force its neighbors to vanish. If an edge has rank two, all changing coefficients under $e_i-e_j$ have image in its plane. But the difference of the two outer products has image exactly the span of the two distinct readings. This gives $d\le2$. If every edge has rank one, incident symmetric matrices are proportional by (1), and connectivity forces a single line. Hence $d=2$ is the only remaining case.

## The determinant form and the graph on six sites

Work in the three-dimensional space of symmetric two-by-two matrices with quadratic form $Q=\det$ and polarization $B$. Each edge now carries a nonzero vector. Incident vectors are orthogonal. Their total span has dimension three since a conic contains no three collinear distinct rays. We also have, for **every** pair $i,j$, including absent edges,
\[
        Q(D_{ij})+\sum_{\{ab,cd\}} B(D_{ab},D_{cd})=0,               \tag{2}
\]
where the sum uses the three matchings on the complementary four sites and absent entries are zero. Indeed $2e_i+2e_j$ equals the sum on the complementary four sites modulo simultaneous translation. The other decomposition using two loop weights has disappeared.

First no rank-one linear observation of the form $u^{\mathsf T}Y_hY_h^{\mathsf T}u$ can have a single frequency $a$. Otherwise choose an independent $v$ and write $A,B_0,C$ for the resulting diagonal, mixed and other diagonal entries. The identity $B_0^2=AC$ and (1) force any two incident edges of $B_0$ to include $a$ among those two. Indeed their sum has a unique decomposition by squarefree edges. Thus all edges of $B_0$ except $a$ form a matching. The ratio $B_0/A$ has at most three nonconstant frequencies and is constant on a nontrivial direction. This contradicts distinct rays. The argument works over the function field with the same $u,v$ at every phase.

Every connected cluster of isotropic edges lies on one isotropic line $\ell$, since two isotropic vectors in dimension three that are orthogonal must be proportional. If the cluster touches at least four vertices, every edge except at most one is in $\ell^\perp$. Pairing with $\ell$ would then give either zero on the whole space or exactly the impossible single-frequency observation. Such a pairing is indeed of the stated form since the adjugate of a rank-one symmetric matrix is rank one, up to scalar. Consequently every vertex has degree at most three. Four mutually orthogonal nonzero vectors would require at least three on one isotropic line, since its orthogonal plane modulo that line is nondegenerate of dimension one.

There is a triangle $T$. To see this, among the other five vertices at least three are neighbors of a chosen vertex or three are nonneighbors. In the first case two of the three are adjacent. In the second the three form a clique because every triple has an edge. On the complementary triple $U$ there must be at least one edge. Each vertex of $T$ has at most one outside neighbor. If $U$ had only one edge, its isolated vertex would need all three neighbors in $T$ to avoid an independent triple. The two others would have degree one. So $U$ is a path or triangle.

A triangle with any isotropic edge contains two edges on the same isotropic line by orthogonality. This cluster meets all three vertices. A triangle with none forms an orthogonal basis. Two triangles sharing an edge must therefore both be of the latter type. In fact if both had isotropic edges their clusters would join on a shared vertex. If just one did, a vertex on the other triangle would have an isotropic neighbor orthogonal to two nonisotropic axes, also impossible.

* If $U$ is a path, every vertex of $T$ connects to one endpoint of the path, or those two endpoints form an independent triple with it. Two connect to the same endpoint, forming another triangle. The two triangles are orthogonal bases sharing the edge $E$ between those two vertices. The path edge $F$ at that endpoint and the edge $H$ joining the other endpoint to the third vertex of $T$ must both be parallel to $E$. Each of $E,F,H$ has just one complementary matching, formed by the other two. Thus (2) requires $x^2+2yz=0$ and its cyclic variants for the three nonzero coordinates along this line. Multiplication gives $1=-8$.
* If $U$ is a triangle, the crossed edges form a nonempty matching. Every crossed edge is nonisotropic, since an isotropic edge cannot meet an orthogonal basis or extend an isotropic triangle. First suppose both triangles are bases. Pick a crossed edge $H$. Its two opposite triangle edges $E,F$ are parallel to it. In (2) for $H$ the only additional possible matching is the other two crossed edges, orthogonal to each other because they follow distinct axes of the same basis. For $E,F$ the only matching uses $H$ and the remaining opposite edge. This gives the same contradiction.
* If one triangle is isotropic and the other a basis, the crossed edges lie in $\ell^\perp$ and are mutually orthogonal and nonisotropic, so there is only one. Take the same $E,F,H$ and work modulo $\ell$ in $\ell^\perp$. The same equations hold. Even if the opposite edge on the isotropic triangle projected to zero its equation would fail, since the other two coordinates are nonzero.
* Finally suppose both triangles are isotropic. Their lines differ or all edges would lie in one orthogonal plane. At any vertex with a crossed edge both incident triangle edges must be isotropic, since there cannot be two orthogonal nonisotropic vectors in $\ell^\perp$. With one crossed edge choose a missing crossing whose endpoints both avoid it. With two or three choose a missing crossing between endpoints of two different crossed edges. In either case the complement has just one matching, with an edge on each isotropic line. Their pairing is nonzero, contradicting (2) for the missing crossing.

This finishes the exclusion. In reverse a detector must expose a repeated coordinate on at least one **actual product**. The unrestricted 21-weight control has the six site characters as its six entries. It has distinct full rays, all 21 products when the diagonals are included, and satisfies the polar identities. Its two-entry projections repeat. The original degree-ten detector problem remains open. Extending the proof past the first loop requires keeping the nonzero term $B(C_i,D_{jk})$ and enforcing its consistency with the other two choices of repeated vertex on each triple.

As a separate finite check, the [program](sixtyfive/product_grid.py) tries all 32,768 edge supports, requiring three distinct scalar readings in every nonzero phase direction together with the proved upper degree bound three. It records 120 choices of a graph and marked triangle. All have a complementary triangle and exactly three crossing edges. Thus the proof above also treats some weaker cases that drop out when all phase directions are used at once.
