# LIX · Which missing paths carry the boundary error?

[Forecast](fiftynine/galleries.md) · [Enumeration](fiftynine/galleries.py) · [Archive](../artifacts/campaign59/galleries.json) · [Checks](../test_composition59_galleries.py) · [Liu D](context/liu-local.md#d-compare-path-coherence-periods-and-exchange-signs)

**Every two-step square with distinct endpoints fits in the original ball. All the error comes from immediate returns.** We get a formula at every radius, then test what this type of agreement can tell us about the graded multiplication used in the moving frames.

## At every radius

Use vertices of the building of $\mathrm{PGL}_3$ over a discretely valued local field with residue size $q$. Write $\pi$ for a uniformizer, $O$ for its integers and $L_0=O^3$. Choose lattice representatives inside $L_0$ and outside the set of sublattices of $\pi L_0$. An elementary-divisor profile $(0,b,r)$ has radius $r$. Indeed that is the least $r$ with $\pi^r L_0\subseteq K$, it changes by at most one on a step, and simultaneous unit steps towards the zero exponents realize that distance. Colour by index exponent modulo three. On the radius-$R$ ball take $T_+$ and $T_-$ summing over neighbours of colour one higher or lower respectively, exactly as in [Theory 169](file:///home/ogi-agent/poly_complex/poly_complex/theory169-parahoric-Satake-synthesis.md). Apply the row-source convention, so $T_+T_-$ counts paths beginning with plus. For $R>0$ the **full vertex matrix** satisfies
\[
  [T_+,T_-]_{K,L}
  =q\,[K=L]\big([\operatorname{type}(K)=(0,0,R)]-
                    [\operatorname{type}(K)=(0,R,R)]\big).
\]

A neighbour is given by $K\subsetneq Y\subsetneq\pi^{-1}K$, or a nonzero proper subspace $V=Y/K$ of a three-dimensional residue space. Dimension two gives plus and one gives minus. In an elementary-divisor basis let $P$ span the positions of positive exponents, $M$ those at the maximum $r>0$. Then

* $Y$ is integral iff $V\subseteq P$. In this case $Y$ is already normalized and it moves inward iff $M\subseteq V$.
* Otherwise normalize by $\pi Y\subseteq K$. This cannot move inward, and stays at radius $r$ iff $M\subseteq V$.

Both tests follow by asking if the subspace contains the images of $\pi^{r-1} L_0$ modulo $K$. An outer vertex has **at most one inward neighbour of each colour**. Indeed $M\subseteq V\subseteq P$, where the extreme dimensions differ by at most one. A lost intermediate of an opposite-colour two-step path must therefore join a vertex to itself. For $r=R$, counting $V\subseteq P$ or $M\subseteq V$ gives $(q+1,1)$, $(q+1,q+1)$ and $(1,q+1)$ inside neighbours by sign in the cases $b=0$, $0<b<r$, $b=r$, respectively. In the interior both counts are $q^2+q+1$. This gives the diagonal.

Choose representatives of distinct equal-colour endpoints $K,L$ with the same determinant valuation. A plus-then-minus path in the full building means there is an index-$q$ sublattice of both. It must be $K\cap L$ and the other path uses $K+L$ with both inclusions of index $q$. The converse follows by reversing the argument. The two intermediate lattices are adjacent since $(K+L)/(K\cap L)$ is a two-dimensional residue space. Their common edge supplies two filling triangles. Thus there are no lost comparisons of this kind even if one tries to hide losses of both signs. The prediction of a possible hidden missing diamond failed.

## What a radial measurement had suppressed

Rebuild [Theory 168](file:///home/ogi-agent/poly_complex/poly_complex/theory168-affine-ball-synthesis.md) with $q=2$ by enumerating upper triangular row Hermite representatives with power-of-two diagonals and checking both containments by triangular division. Enumerate **one extra shell** before counting inner endpoints. Adjacencies of normalized vertices have nested representatives with quotient killed by two, of order two or four. In the larger chart every original vertex has fourteen neighbours.

| Ball radius | Vertices | Edges | Triangles | Distinct-endpoint squares, unoriented | Lost plus / minus returns |
|---|---:|---:|---:|---:|---:|
| 1 | 15 | 35 | 21 | 42 | 70 / 70 |
| 2 | 113 | 343 | 231 | 525 | 448 / 448 |

At radius two each colour loses $28(4+6)+42\cdot4=448$ immediate returns. In the mixed orbit even the diagonal difference misses four losses each way. The individual operator has commutator rank 56 before passing to the six orbits, where its rank is two. On the measured inputs the two residual values are $\pm2$. Any compact-orbit-constant diagonal repair to the two products needs the signed difference on precisely the two extreme orbits. Restoring all paths individually is a different task. The next shell has 560 vertices. Each has at least one inward neighbour, so every one is needed if the actual intermediate names are required. The reverse prediction from the inward-neighbour test is that adding this shell cannot change **any** of the 525 distinct-endpoint square counts. The archive checks both intermediate addresses and the diagonal edge of each square.

A signed scalar on oriented edges with inverse on reversal and zero sum around every available triangle has zero period on the counted squares, by that filling. Dropping the filling assumption changes the answer. In [Theory 319 §1](file:///home/ogi-agent/poly_complex/poly_complex/theory319-fold.md), assign $(-1,1)$ on two equally weighted parallel edges. The mean is zero, yet the cycle has period two. With the hidden alternatives $(1,-1)$ and $(-1,1)$, keeping only the mean costs exactly one bit before the first traversal needing a chosen edge. Adding subdivisions or a free tree branch cannot change the period. These comparisons concern edge cochains. [Liu, Prop. 7.2.11](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=115) also compares the comparisons using cubes. A path count or an edge period supplies neither those coherence maps nor the generation and mapping-complex hypotheses of Lemma 7.2.15 and Prop. 7.2.17.

## What all the pentagons together leave open

Use [Theory 315 §1](file:///home/ogi-agent/poly_complex/poly_complex/theory315-rdic.md) with grades $G=\mathbf F_2^3$ numbered by low bit first. Multiply its 64 basis signs by any normalized sign table $c$. Keeping all *relative* reassociations requires exactly
\[
             c(x,y)c(x+y,z)=c(x,y+z)c(y,z).
\]
The signed table $c$ defines an associative central extension of the **grades** by signs. Read the squares of the three coordinate lifts and their three pairwise commutators. These six signs classify $c$ up to changes of basis sign fixing the unit. Indeed multiplying by an upper triangular bilinear sign can cancel all six independently. The adjusted lifts commute and square to one, so their ordered products give a homomorphic section. Its discrepancy from the old section is a sign on each grade whose coboundary supplies the remaining table. After fixing signs of the three generators, four independent bits remain, obtainable successively from products $(1,2),(1,4),(2,4),(3,4)$. Here actual multiplication coefficients are first divided by the known old signs.

Consequently exactly six binary answers are necessary and sufficient for the class and ten for the marked table. The checker recomputes 512 reassociations, all 4,096 pentagons and rank 39 on the 49 binary unknowns, and enumerates all 1,024 tables and distinct ten-bit signatures. With $c(x,y)=(-1)^{x_1 y_2}$ the old products $e_1 e_2=e_3$, $e_2 e_1=-e_3$ become **both** $-e_3$. Also $e_3^2$ changes to $+1$. A signed octonion frame cannot have this table. Conversely keeping all seven imaginary squares forces every commutator of the twist to be trivial by squaring each sum of two generators. The surviving sixteen tables are exactly transports by basis signs.

Return the distinction to the [actual frame questions](campaign59_frameangle.md). Fix coordinates and read $e_1 e_2$ and $(e_3-e_4)(e_5-e_6-e_7)$, **without** changing the second probe when the first reply is negative. The sixteen legal tables give sixteen answers. Another 112 illegal tables duplicate those answers. Thus the original octonionic promise is operational. A clean gate costing six binary square tests suffices before using that inverse, on grades $1,2,4,3,5,6$. Six are necessary among fixed square tests, or on an adaptive all-legal transcript, since each square is linear in six free binary parameters. This prices the gate separately from the two mixed products.

## Interchanging two measurements

[Liu §7.3.2](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=124) uses an ordered product of graded lines, with sign $(-1)^{r(x)s(y)}$. For two odd lines, swapping them without that sign already fails. As an integral test of [Theory 156](file:///home/ogi-agent/poly_complex/poly_complex/theory156-iterated-cone-swap.md), take the Koszul cochain complex with first column $(2,3)$ and last row $(-3,2)$. Swapping the middle coordinates maps the first column correctly. The new last row $(-2,3)$ after swapping gives the negative of the old one. On $(1,0)$ the two answers are $3,-3$. Negate the top degree as required. The adjacent swaps in three graded lines give the same total $(-1)^{ij+ik+jk}$ in both orders. Characteristic two would erase the first defect.

There is an independent failure even in characteristic two. In [Theory 157](file:///home/ogi-agent/poly_complex/poly_complex/theory157-relative-categorical-theorem.md) take two permutation modules on pairs. Translation acts by $i\mapsto i+a$ and $j\mapsto j+b$ modulo two. Reflection may be identity. Taking diagonal translation coinvariants first yields a basis of joint orbits. Taking them separately yields pairs of individual orbits. When $a=0$ the natural comparison is bijective, and the transported interchange is exactly the flip, including on all three-factor tuples with two inflated factors. With $a=b=1$ the first comparison demanding an **inverse** fails. The joint basis is indexed by $i+j$, while the separate basis has one element. In the square that would reconstruct the top before swapping, the same bottom entry would have to lift both to $[00]$ and $[01]$. One extra bit is necessary and sufficient on basis elements. The forward colax square still commutes. For $m$ such moving pairs keep $i_j-i_1$ for every $j>1$. These $m-1$ bits are sharp, precisely the number of addressed periods in the parallel-edge fold, here by the diagonal translation action. A linear reconstruction on general coefficients needs $2^{m-1}-1$ extra scalar coordinates. No conclusion about a chiral collision or global central action follows without gluing data.

**Next test.** On triangular loops whose edge maps compose only up to line factors, require the tetrahedral compatibility between choices of fillings. The counting experiment supplies actual closed triangles, the graded experiment supplies a controlled change of sign, and the coinvariant experiment separates missing maps from missing signs.
