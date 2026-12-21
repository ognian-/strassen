# Homogeneous Pascal coordinates and the oriented area of a swap

[Pascal measurements](pascal_routes.md) · [Ordered cell ambiguity](pascal.md#4-an-integral-inverse-for-bilinear-gadgets) · [Piecewise RDIC](campaign29_piecewise.md) · [Exact checks](../test_pascal_projective.py)

A discrete observation has three useful parts. Proportions say where we are, total mass says how far the next incidence moves us, and an oriented area records which incident letter came first. In the two-slot problem the areas recover the full circulation hidden from the square and row totals, provided we observe the paths. This gives another way to measure the existing obstruction.

## From Gamma moments to a weighted control net

For a count vector $\alpha$ of height $h$, let $a_i>0$ be Gamma shapes, $A=\sum a_i$ and $U$ the proportions of independent common-rate Gamma variables. The [Dirichlet integral](https://dlmf.nist.gov/5.14#E2) gives the moment of **one ordered word** of that content,

\[
 m_\alpha=\mathbb E U^\alpha
 =\frac{\Gamma(A)}{\Gamma(A+h)}
 \prod_i\frac{\Gamma(a_i+\alpha_i)}{\Gamma(a_i)}.
\]

The whole Pascal site has weight $\binom{h}{\alpha}m_\alpha$. Using the single word gives the exact next-letter rule

\[
 \frac{m_{\alpha+e_i}}{m_\alpha}
 =\frac{a_i+\alpha_i}{A+h}.
\]

The right side already gives homogeneous coordinates followed by normalization. For the sum-of-squares model all $a_i=1/2$. In three letters the empty word and content $(1,1,1)$ both project to the centre. Append letter one. Its new share is respectively $3/5$ or $5/11$. The original total mass matters.

The [NURBS construction](https://pages.mtu.edu/~shene/COURSES/cs3621/NOTES/surface/NURBS-def.html) suggests keeping a weighted point and its denominator together until projection. Here the Pascal layer supplies a [Bernstein simplex](https://3dgeo.iit.bme.hu/papers/multisided/simplex.pdf), so the immediate analogue is a rational Bézier simplex. For vector observations $C_\alpha$ at height $h$ take homogeneous control points $(m_\alpha C_\alpha,m_\alpha)$. At the barycentre, blending with $\binom h\alpha x^\alpha$ and projecting gives exactly $\mathbb E[\sum_\alpha\binom h\alpha U^\alpha C_\alpha]$. The common factor $k^{-h}$ cancels and the denominator before this common factor is one. Equivalently, reduce children recursively with the next-letter probabilities above. No knots or smooth interpolation are required for that discrete calculation.

## A discrete metric and a two-step test

Separately allow a fixed positive weight $w_i$ on each letter. Set

\[
 H_i=w_i(a_i+\alpha_i),\quad s=\sum H_i,\quad p=H/s,\quad
 q_i=\frac{H+w_i e_i}{s+w_i},\quad
 q_{ij}=\frac{H+w_i e_i+w_j e_j}{s+w_i+w_j}.
\]

These weights change the geometry. Only the unweighted proportions were deduced as the Gamma prediction. Keep $(H,s)$ when updating. Appending $i$ adds $(w_i e_i,w_i)$. A common rescaling of the state **and** increments leaves projected points unchanged.

Write $d_i=e_i-p$. The step $q_i-p=w_i d_i/(s+w_i)$ separates scale and direction. Choose the inner product $g_p(x,y)=\sum x_i y_i/p_i$ at the starting point. Since $g_p(d_i,d_j)=\delta_{ij}/p_i-1$, for distinct letters the angle between the outgoing directions satisfies

\[
 \cos\theta_{ij}=-\sqrt{\frac{p_i p_j}{(1-p_i)(1-p_j)}} .
\]

At the centre this recovers $-1/(k-1)$ from the [projected-step calculation](pascal_routes.md#2-angles-require-a-choice-of-vectors-and-metric). This is an angle in the chosen metric at one base point. Projective changes generally alter Euclidean angles.

The two orders $ij$ and $ji$ end at the same point. Follow the first path and reverse the second. Record all signed coordinate-plane areas of the quadrilateral $(p,q_i,q_{ij},q_j)$ in a bivector. The convention for a polygon is $\frac12\sum_r v_r\wedge v_{r+1}$ with cyclic indexing. The diagonals give

\[
 D_{ij}=\tfrac12(q_i-q_j)\wedge(q_{ij}-p)
 =\lambda_{ij}d_i\wedge d_j,\qquad
 \lambda_{ij}=\frac{w_i w_j}{2(s+w_i+w_j)}
 \left(\frac1{s+w_i}+\frac1{s+w_j}\right).
\]

Here $D_{ji}=-D_{ij}$. The scalar Gamma rule gives equal path products by telescoping. Area detects a different property, the orientation of a labelled path. Even on this flat simplex it can be nonzero.

## Recovery on a graph

Fix one common background $H$ and orient edges by increasing index. Identify an edge flow with $Z=\sum_{i<j}z_{ij} e_i\wedge e_j$. A circulation has zero signed divergence at each vertex. Write $D(Z)=\sum_{i<j}z_{ij}D_{ij}$. The spokes through $p$ cancel by zero divergence, leaving exactly the signed area of the [subdivided graph paths](pascal_routes.md#4-a-work2-transformation-on-the-actual-loops) through $q_i,q_{ij},q_j$.

**Equal unit increments.** Every $\lambda_{ij}=1/[(s+1)(s+2)]$. Expanding $d_i\wedge d_j$ cancels all terms containing $p$ by zero divergence. Thus

\[
 (s+1)(s+2) D(Z)=Z.
\]

For the unit directed triangle with three half-shapes at height zero, the scale is $4/35$. A reversal negates every signed area. The scaled result is independent of the common starting content. The Euclidean coordinate-plane pairing recovers all original unit-edge cosines within this model.

**Unequal positive increments.** Retain the single starting metric $g_p$ for the comparison. The map $P=I-p\mathbf1^\top$ is the orthogonal projection onto $\sum x_i=0$ in this metric, since $g_p(p,x)=\sum x_i$. It sends $e_i$ to $d_i$. Its induced map on bivectors is self-adjoint and fixes every circulation $Y$ by the same divergence cancellation. The induced inner product makes $e_i\wedge e_j$ orthogonal with squared norm $1/(p_i p_j)$. Consequently

\[
 \langle D(Z),Y\rangle_{g_p,2}
 =\sum_{i<j}\frac{\lambda_{ij}z_{ij}y_{ij}}{p_i p_j}.
\]

Taking $Y=Z$ gives a strictly positive value for every nonzero circulation. Hence the measurement is injective on the cycle space. Pairing against any cycle basis gives a positive definite linear system for the coefficients. The projected area can extend outside the original edge support. The argument does not require that support to be preserved. The argument uses the full signed coordinate areas or sufficient independent pairings. A single unsigned magnitude loses the orientation.

## Scope and checks

The [replay](../test_pascal_projective.py) computes polygon areas directly with rational arithmetic. It checks all 14 original Work2 loops on 41 vertices, their 14 images on 29 vertices and the 14 separately addressed gadget triangles. For each panel it uses shapes $1/2$, background counts $i\bmod 3$ and both $w_i=1$ and $w_i=1+(i\bmod 4)$ with zero-based indices. It compares all entries of the mixed pairing with the edge formula and checks positive pivots. The gadget triangles lie in different recipe/output spaces. The unit-weight cosine of transports 561 and 519 goes from $1/4$ to zero after contraction, as in the original metric calculation.

~~~sh
python -B -m unittest -q test_pascal_projective test_pascal_routes
~~~

The result distinguishes residuals left by the square and row totals on the reciprocal graph. A system that has already discarded order cannot reconstruct areas from the endpoint alone. A full-area reading can be expensive. The previous spanning-forest inverse already uses only one scalar per independent cycle. The useful next test is whether available compiler traces let us accumulate the required pairings cheaply, with real ownership and storage costs. Keep recipe and output labels separate. The tests also check a reversed triangle, a double traversal and a reduced commutator of two triangles sharing one vertex. The commutator has zero area even though its edge word does not reduce to the identity on the graph. That limits what an additive measurement can certify about Work2 homotopy.
