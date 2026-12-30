# All mixed intersections on the labelled place panel

[Source and normalization](places.md) · [Two-factor metric](place_metric.md) · [A lattice cost](place_budget.md) · [Single frame](flat.md)

The full $d$-fold product with labelled prime exponents has a finite Euclidean description even when the number of coordinates exceeds $d$. This deduction uses the **specific support** of the fixed-chain readings. An arbitrary collection of exponents need not have this formula.

Let $n=a+b+d-2$. Use ordinary coordinates for the two lists and the $d-2$ transverse axes of [the positive frame](places.md#2-transfer-a-positive-frame). Let $\Delta_A=\operatorname{conv}(0,e_1,\ldots,e_a)$, and define $\Delta_B$ in its own coordinate block. Write $\mathcal M_n$ for $n!$ times ordinary mixed volume, so that each argument has its own variable and $\mathcal M_n$ is the coefficient of their product. Then
\[
 \boxed{\quad I(P_1\cdots P_d)=C\,
    \mathcal M_n(P_1,\ldots,P_d,\Delta_A^{[a-1]},\Delta_B^{[b-1]}) .\quad}        \tag{1}
\]
Brackets denote repeated arguments. The constant $C$ is the single positive number from the replacement frame. The superscript $[0]$ omits a simplex. Every remaining number is computed in the finite real exponent chart. This also covers virtual differences by multilinearity.

For $a=b=1$ this gives the [flat theorem](flat.md). For $a=2,b=1$ the additional body of [the one-extra-axis theorem](extra_axis.md) is a triangle up to normalization, a case where considering widths alone discards its orientation.

## 1. Why both sides use the same set of directions

For the left side, equality of toric functions on
\[
          \Sigma=\Lambda_a\times\Lambda_b\times\mathbb R^{d-2}
\]
implies equality in all numerical tests, by [the prescribed-place argument](places.md). Continuous homogeneous piecewise-linear functions are legitimate here. Subdivide by the hyperplanes of their walls, add large multiples of the corresponding absolute linear forms to make the function convex and then subtract them. This represents the function as a difference of support functions. On real fixed evaluations each form uses a real linear combination as an exponent. Any two such representatives give the same numbers.

For the right side, recall the [mixed area formula for polytopes, Shenfeld and van Handel, p. 12](https://web.math.princeton.edu/~rvan/icbs240806.pdf#page=12). When paired with a support function in one slot, the coefficient at a unit normal $u$ is the ordinary $(n-1)$-dimensional mixed coefficient of the exposed faces in the other slots. Move these faces into $u^\perp$ by translation. The formula also follows by adding a small multiple of the first argument and taking the first variation by facet strips before polarization. One may add a small full-dimensional auxiliary box to treat lower-dimensional sums. The coefficient uses only finitely many normals.

A nonzero face coefficient requires the face of $\Delta_A$ to have dimension at least $a-1$. Otherwise the volume polynomial in a common scaling of those repeated faces has degree less than $a-1$, by bounding its growth inside a box in their span times a fixed transverse box. This requires the first block of the normal to give a facet or the whole simplex. Exactly the negative coordinate rays, the all-ones ray and zero do so. For $a=1$ these are all directions. The same proof applies to $\Delta_B$. Thus the right side depends only on restrictions to $\Sigma$.

## 2. A locality check

For either side a product of piecewise-linear functions, one in each slot, vanishes whenever their pointwise product is zero on $\Sigma$.

For $I$, it suffices to check this for nonnegative functions, since one can split into positive and negative parts. Take lifts given by positive parts on the entire additive dual. Subtract their common minimum from every factor. It vanishes on the fixed evaluations, so all numerical products are unchanged. Now apply the [apart relation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Toric/Defs.lean#L19-L24).

For $\mathcal M_n$ first check locality on the **full** space by induction on $n$. Suppose a sublist of the virtual support functions has zero pointwise product, and leave the other factors arbitrary. If there is a single vanishing function the conclusion is immediate. Otherwise take a member of the sublist as the first argument of the face formula. Only directions $u$ where its value is nonzero matter. Among the remaining sublist, retain the members whose values are zero at $u$. Their exposed-face support differences on $u^\perp$ have zero pointwise product. Indeed, for any $w\in u^\perp$, sufficiently small $t>0$ gives for every piecewise-linear function $f$ in the list
\[
                   f(u+tw)=f(u)+t f^{u}(w).
\]
Here $f^{u}$ is precisely that exposed-face difference, by taking maxima on the finite vertex sets. At least one member with zero value at $u$ has $f^u(w)=0$, since the nonzero values persist. Apply induction in the face formula. In dimension one a single homogeneous function vanishing on both rays is zero. This proves full locality. For the restricted claim subtract the common minimum from the nonnegative lifts as above, using §1. The repeated simplices are additional unchanged arguments.

## 3. Uniqueness up to one scalar

Here is a direct proof to avoid assuming any completeness property for the arithmetic ring. Refine the product fan on $\Sigma$ by the orthants of the transverse coordinates and all the walls of the functions to be tested. Complete and subdivide in the ambient space to a simplicial fan. For example take a central arrangement including the facets of a fan containing the prescribed cones, then barycentrically subdivide. For each ray choose a generator $r$ and the piecewise-linear coordinate $\lambda_r$ equal to one at $r$ and zero at all other generators. Only the rays in $\Sigma$ can contribute. Every linear form vanishes in a tested product, by translation invariance.

A product of $d$ coordinates is zero unless the distinct rays lie in a common cone of $\Sigma$. If a coordinate repeats, remove one copy and use a linear form taking value one on its ray and zero on the other distinct rays already in the product. Expanding this linear form as a sum of coordinates expresses the original test by tests having more distinct rays. It is enough to compare the weights
\[
               w_\sigma=I\Big(\prod_{r\in\sigma}\lambda_r\Big)
\]
on maximal $d$-cones, and similarly for the Euclidean side with its two groups of extra factors.

For a codimension-one wall $\tau$, multiply its distinct coordinates by a linear form vanishing on $\tau$. The only terms left give
\[
           \sum_{\sigma=\tau+r} w_\sigma r\in\operatorname{span}\tau .
\]
Inside a coarse product cone the two incident rays project to opposite directions in the quotient, which fixes the ratio of the two weights. The same holds at an ordinary transverse orthant wall. At a wall where a block reaches zero, the adjacent rays project to positive multiples of the *whole* list $-e_i,\mathbf1$ for that block. Their only linear relation is the sum with equal coefficients. Again knowing one weight fixes all the others, including the case of zero weight. A subdivision has just one incident maximal cone on each of the relevant sides of a wall. A wall cannot have both place blocks zero since that gives codimension at least two.

The coarse cones are connected by such transitions, changing one block or one transverse sign at a time. Within a coarse cone, generic paths join interiors of fine cones across walls. Hence the space of these weights has dimension at most one.

Finally test one coordinate segment from each place list and all the transverse segments. The Euclidean mixed coefficient is 1. Extruding along these $d$ coordinate axes leaves complementary standard simplices of dimensions $a-1$ and $b-1$, whose factorials cancel their volumes. The arithmetic reading is $C$ by (2) of [the place analysis](places.md). This proves (1).

## 4. A witness beyond a determinant on one frame

With two first-list labels and one second-list label, test two segments $p_1,p_2$ with the other $d-2$ transverse segments. Their number is zero. Either first label separately can replace the other in every slot. Yet the segment of $p_1-p_2$ paired with the second label and the transverse axes has number $C$, and the segment of $p_1+p_2$ has number $2C$. On the first two coordinates the single extra triangle has directional widths determined by three rays. Collapsing the two labels to a common exponent would give zero for the first difference. Treating them as independent columns of one $d$-frame would miss the actual dimension of the panel.
