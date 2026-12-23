# R3 · Which motions can occur simultaneously?

[Campaign R](../campaignR.md) · [Full symmetric products](composition.md) · [Support and heat checks](topology.py) · [Record](../../artifacts/campaignR/topology.json)

## Three different uses of the same loops

The archived [Work2 prism](../pascal_routes.md#4-a-work2-transformation-on-the-actual-loops) has 41 vertices, 54 edges and 14 independent square loops. The original Pascal comparison subdivided edges, the full symmetric product allows all independent motions, and this section introduces an **intermediate model**. It is an imposed rule on the archived loops. It does not assert a pre-existing concurrency law in Work2.

Fix the marked loop basis. Build a graph on the labels with an edge for an admissible pair. A clique is a set of pairwise adjacent labels. In the 14-torus take the union of the coordinate subtori indexed by cliques, with all inactive coordinates at the identity. Give each circle a single vertex and one edge. The resulting subcomplex has one cell per clique including the empty clique. All cellular differentials vanish by opposite-face cancellation. Thus the Betti numbers count cliques by size. Its fundamental group has one generator per label and a commutator relation for each allowed pair, by the attaching maps of the squares. Higher cells preserve that presentation.

With vertex-disjoint support every pair conflicts at 29. With edge-disjoint support the three labels $49,519,561$ conflict pairwise at $(0,29)$ and there are no other conflicts. The edge model is the product of eleven circles and a bouquet of three. Its Poincaré polynomial is $(1+t)^{11}(1+3t)$. Contract the archived spanning star first and rebuild the edge rule. The conflict disappears and the polynomial becomes $(1+t)^{14}$. The enumeration checks every size, including the three possible largest edge-disjoint families.

| Motion rule | First Betti number | Second | Third | Largest family | Fundamental group |
|---|---:|---:|---:|---:|---|
| Vertex disjoint | 14 | 0 | 0 | 1 | $F_{14}$ |
| Edge disjoint | 14 | 88 | 330 | 12 | $\mathbb Z^{11}\times F_3$ |
| Edge disjoint after contraction | 14 | 91 | 364 | 14 | $\mathbb Z^{14}$ |

**An independent obstruction.** Project the exceptional triple to two generators by killing all the others. Send these to $I+E_{12}$ and $I+E_{23}$ in integer upper unitriangular matrices. Every required commutation survives. The commutator maps to $I+E_{13}$, as in the [ordered probe](../../artifacts/campaignR/observations.json). Adding the missing motion square kills precisely this witness. The same edge contributes 1 to the pairwise Gram entry of length-two vectors, giving cosine $1/4$. After contraction the two vectors are orthogonal. Thus the same deleted data controls a metric angle and a relation in the motion group. This depends on the basis and the edge rule. It is not invariant under arbitrary graph homotopy.

The original 14 specified disk attachments are another operation. They collapse the filled complex to a tree by the [native prism comparison](../../poly_complex_atg.md#6-work2-and-proof-geometry). Filling after reading the route graph and first building the motion space ask different questions. For a discrete Morse reduction with marks, one sufficient criterion to transfer the motion calculation is that the surviving basis correspondence preserve **and reflect** the pair-conflict relation. It then identifies every clique, hence the whole coordinate subcomplex. An unmarked tree contraction need not satisfy this criterion, as just calculated.

## A sharp topological budget

Take $r$ variable inputs, each with the 14 phase coordinates. Permit motions with a **common** active clique across all $r$ inputs. The domain is a union of tori $(T^C)^r$ over cliques $C$. Use the maps $F_P$ of [the reconstruction theorem](composition.md#3-a-reconstruction-theorem-for-a-family-of-geometric-observations) with full symmetric-product target, restricted to this union. Let $b$ be the largest clique size.

The multiplicity and rational pullback data recover exactly the moments through degree $b$. The lower bound uses one maximal-size clique and the original probes. For the upper bound restrict each additive cohomology generator to each clique. An exterior product with a missing circle pulls back to zero. The remaining generators only require moments of order at most $b$. Restrictions to the subtori detect every domain class since the product cell structure has zero differential and every cell belongs to such a torus. This also handles products of generators. The proof with residue channels now gives the sharp uniform degree $m(b+1)-1$ with modulus $m$.

For example, the positive and negative parts of $(x-1)^{13}$ have identical unlabelled observations in the edge model. They separate after contraction. With the original edges and parity marks they separate already, with a uniform guarantee through degree 25. This gives a precise trade between independent motion and carried information. It assumes the labelled probe model. No polynomial interpretation of all native Work2 paths is required or established.

## A metric observation of a topological map

For finite real inner-product chain complexes and a chain map $f:X\to Y$, let $\Delta$ be the chain Hodge Laplacian and $P$ orthogonal projection onto its kernel in the degree under study. Define
$$T_{s,t}(f)=e^{-t\Delta_Y} f e^{-s\Delta_X}.$$
At zero this is $f$. As both times increase without bound, it tends to $P_Y f P_X$ by diagonalizing the two positive semidefinite operators. The harmonic subspace represents homology because cycles split orthogonally into boundaries and harmonic cycles. For a consecutive chain map $g$, the discrepancy between $fP_X$ and $P_Y f P_X$ is a boundary. Hence $P_ZgP_YfP_X=P_ZgfP_X$. This proves functoriality in the limit and identifies the rank with the persistent rank for inclusions. Integral torsion lies outside this observation.

At finite times an intermediate heat factor generally remains. For the identity on the nonconstant mode of one edge two steps at equal positive times attenuate twice. Also every finite heat operator is invertible. Therefore a finite-time rank test cannot detect loss of a homology class that did not already disappear under the chain map.

Return to the [three-vertex pair](../../poly_complex_atg.md#7-rdic-metrics-and-spectra). At time 1 two vertices are isolated. At 3 vertices 0 and 1 are connected, 2 is isolated. The old vertices are $(0,1)$ for X and $(0,2)$ for Y. Scalar spectra coincide at every threshold. Write $z=e^{-2t}$ for receiver heat. The first two columns of the connected block are $(1+z,1-z)/2$ and its reversal. Summing squared minors of the two transported columns yields $z^2$ for X and $(1+z^2)/2$ for Y. Thus **area distinguishes them at every positive time** while ranks stay equal until the limit. The record checks $z=1,1/2,0$ exactly. The limiting ranks are 1 and 2. This suggests measuring exterior powers of transported heat before choosing a hard persistence threshold.
