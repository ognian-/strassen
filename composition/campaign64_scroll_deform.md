# Moving off the dominant chart without changing the support kernel

[Predicted distinction](campaign64_product_forecast.md) · [Earlier singular representatives](campaign63_scroll.md#singular-members-in-the-three-common-templates) · [The tube condition](campaign62_scroll_tube.md)

In each of the three patterns $I=\varnothing,\{0\},\{0,2\}$, at every $34\le k\le50$, the **entire stratum of sections having just one ordinary double point and otherwise smooth** in the following system carries no nonzero primitive class. The stratum is nonempty even requiring all the indicated extra coefficients to be nonzero. Its sections pass every available normal-tube equation for all twenty exceptional characters. This extends the earlier individual exclusions beyond their strict inequality on the Pham cycles.

Let $X:\sum x_i^{33}=0$ in projective five-space, $d=k-33$. In the restriction to $X$ use the linear span of
\[
           \sum_{j=0}^5 x_j^{33} Q_j(x)
              +\sum_{i\in I} b_i x_i^{32}x_{i-1}^{k-32},
                    \qquad \deg Q_j=d.
\]
Use cyclic indices on the first five variables only. The disjoint-pair floor proof at 34 continues to work, since each factor is obtained from a permitted degree-34 monomial by adding nonnegative exponents. The system embeds $X$. Indeed already the first family gives a Segre composition of the map by the six powers and the degree-$d$ Veronese map. In particular value and four tangential derivatives at any point are independent linear functions on the sections in a local trivialization. Changing the representative by the defining equation does not affect a statement about its support on $X$.

## The connected family of contacts

Take the variety of pairs $(p,[f])$ where $p\in X$ and $f|_X$ has zero value and differential there. It is a projective bundle over $X$, irreducible of dimension $N-1$ where $N$ is the projective dimension of the system. Nondegeneracy of the tangential Hessian is open. It holds, for instance, at **every** torus point $p$ with
\[
                          f_p=\sum p_i^{-d}x_i^k.
\]
In fact $df_p(p)=(k/33)dF(p)$ for $F=\sum x_i^{33}$. The Hessian of $f_p-(k/33)F$ is diagonal with entries $kd p_i^{31}$. On the affine tangent hyperplane $\sum p_i^{32}v_i=0$ its radical is precisely the radial line through $p$.

At any such nondegenerate contact the differential of projection to $[f]$ is injective. Variation of the point alone in its kernel is killed by the tangential Hessian. The image is the hyperplane of section variations vanishing at $p$, by dimension and the differentiated value equation. Consequently the image variety is a hypersurface, and the degenerate-contact image is a lower-dimensional closed set. At a smooth point of this hypersurface outside that closed set **every** contact prescribes its tangent hyperplane by evaluation. The system separates points, so all these contacts coincide. This proves existence of a dense open one-node stratum.

Conversely at a section with exactly one ordinary double point, the local critical point is continued uniquely by the implicit function theorem. Its critical value cuts out the singular-section image smoothly. Properness excludes additional contacts nearby. Thus these sections are exactly the smooth part of the image outside the degenerate-contact image. That open set is path connected in the complex topology, as is the further open subset requiring the extra coefficients nonzero when used. All these divisors are reduced and irreducible. Multiple components or two distinct components would produce a positive-dimensional singular locus by dimension of intersection in projective five-space.

Along such a path the pair consisting of the fixed $X$ and the moving section is locally trivially transported by ambient isotopies. Near the moving contact use quadratic coordinates from the parameter version of the holomorphic Morse lemma. Explicitly, translate the critical point to zero, write the germ as $z^{\mathsf T}A(z)z$ by the second derivative integral, and, after an initial constant change of coordinates, take the convergent matrix square root near the identity. Multiplying $z$ by this square root gives the moving coordinates. Elsewhere use local smooth trivializations at regular points of the moving divisor. A partition of unity joins their time-dependent vector fields, retaining the quadratic chart on a smaller ball. The resulting ambient flow exists on the compact $X$ and is isotopic to the identity. Therefore the image of the divisor homology in $H_4(X)$ is constant. This conclusion requires continuation in the one-node stratum. Crossing to a worse singularity can change the answer.

## A starting point and a reverse check

Choose
\[
 p=(16,-16,16,16,-(2\cdot16^{33}+1)^{1/33},1).
\]
On every translate of the Pham simplex, $|x_5|=1$ and $|x_j|\le1$ otherwise, so $|f_p|\ge1-5/16>0$. This remains true in a neighborhood. By the contact argument there are sections in that neighborhood with just one ordinary double point and all required extras nonzero. The closed signed translates span primitive homology and avoid the divisor. A primitive supported class must therefore vanish. This determines the common answer on the whole one-node stratum.

Now choose the equimodular point $(1,-1,1,-1,1,-1)$. Again the Hessian test holds. In the displayed representative all six diagonal coefficient moduli are one. On nearby sections no one displayed diagonal term can dominate the others in the earlier sum-of-absolute-values criterion. Nevertheless nearby one-node members of every stated pattern still carry no primitive class. Conversely a putative genuine support among these sections which has an ordinary contact in the torus must have **an additional singular point**, even if no individual simplex estimate is available. A smooth member is excluded by weak Lefschetz. A one-node member is excluded above even when the node is on the coordinate boundary.

The singular representatives of LXIII themselves need not have one node. They lie in the contact incidence used here and are independently excluded by the strict simplex inequality. We do not infer constancy of homology on a path through their possibly deeper singular stratum. At degree 51 the genuine [two transpose carriers](campaign61_single.md) demonstrate why passing the same floor tests cannot by itself certify exclusion.
