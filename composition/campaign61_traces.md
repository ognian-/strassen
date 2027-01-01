# LXI · Common support for the exceptional orbit

[Forecast](sixtyone/traces.md) · [Certificate](sixtyone/traces.py) · [Data](../artifacts/campaign61/traces.json) · [Tests](../test_composition61_traces.py) · [Scroll construction](campaign61_scroll_surface.md) · [Graph comparison](campaign61_scroll_graph.md)

**Final bound.** The [paired-label proof](campaign61_traces_paired.md) gives one divisor of degree **359** supporting integral algebraic representatives of the full integral lattice in the twenty-character rational summand. It uses two signed families with the same five projection labels. The [intermediate integral test](campaign61_traces_mixed.md) gives degree 372 using ten distinct labels. This chapter establishes the single-family rational comparison and the finite interpolation argument used in both integral proofs. The [exact minimum 396](campaign61_scroll_support.md) applies when all translates of one family are compulsory.

## A single family with a choice of translates

On the Fermat fourfold $X$ of degree 33, the entire rational summand of the character
$a=(19,7,13,10,28,22)$ has a common supporting section of degree **at most 372**. Here support is vanishing on the complement in rational Betti cohomology. The section can be chosen over a number field and before the vector in that summand is specified. We do not require it to contain every geometric translate of a particular surface. The all-translate interpolation giving degree 396 has that additional requirement.

The gain comes from two independent changes. Choose only the surfaces needed for rational spanning. Then price the restrictions to their actual intersections, including five auxiliary boundary conditions made deliberately cheaper than their value on the surfaces. The argument gives at least nine independent sections for one list of surfaces. It is an existence proof by linear algebra with a finite rank certificate. No minimum over all supports or explicit coefficient list for one of the sections is claimed.

## The surfaces can be chosen in pairs

Use the cyclic cubic
\[
  Y=\{\textstyle\sum_{i\bmod 5}y_i^2 y_{i+1}+w^3=0\}.
\]
Take the positive determinant choice in the [marked surface calculation](campaign61_scroll_surface.md). Its projection forgetting $w$ is a smooth cubic scroll $S_0$ in $\mathbb P^4$. On it $w$ is a linear form times a constant. Write $\zeta=\exp(2\pi\mathrm i/11)$ and rotate the five coordinates by the diagonal entries $\zeta^{9^i}$. This preserves the cubic since $2+9=0\bmod11$. Take the eleven translates $S_j$ of $S_0$ by powers of this action. The other symmetry multiplies $w$ by a cube root of unity. Both actions generate the order-33 phase group of the graph map. Indeed they preserve the five monomials $y_i^2 y_{i+1}$ and $w^3$, and the kernel of this latter projective monomial map on tori has order $99/3=33$. It contains the image of the diagonal group of $X$ calculated in the graph comparison.

For each of any ten $S_j$ retain **two** of the three possible graphs over it inside $Y$. Every such selection of twenty graphs gives a rational basis of the desired primitive summand after lifting and removing the ambient contribution. To recall the reason, the graph identifies primitive cohomology of $Y$ with the 22-dimensional fixed primitive part of the torus cover, preserving pairings up to $33^4$. The primitive part of one scroll has square four and type $(2,2)$, hence belongs to the twenty-dimensional rational space of the unit multiples of $a$. The order-33 action there has minimal polynomial $\Phi_{33}$ and one copy of the simple rational representation. Identify that space with $\mathbb Q(\zeta_{33})$, using the one nonzero vector as generator. Ten distinct powers of the order-eleven root are independent over $\mathbb Q(\zeta_3)$, since the extension degree is ten and the sole relation on eleven powers is their sum. Any two distinct cubic phases in each column are independent over $\mathbb Q$. This proves the claimed freedom before the selection is made. It does not assert an integral basis.

The ambient correction does not require adding a further section. By [the graph proof](campaign61_scroll_graph.md#a-representative-with-a-known-ambient-correction) each lifted vector is represented by the sum of closures of the torus inverse images, less $891h_X^2$. The same holds for every translate. A nonzero section of positive degree $N$ already supports $h_X^2$ rationally, by intersecting its divisor with a hyperplane and dividing by $N$.

## From a polynomial on the cubic to a regular section upstairs

Use the first five rows and columns $B_0$ of $33W^{-1}$ from the [monomial chart](sixtyone/scroll_chart.py). Consider the monomials
\[
                  y^\beta w^h,\qquad |\beta|+h=D,\quad
          h=0,1,2,\quad B_0^{\mathsf T}\beta+v\ge0
\]
for a fixed nonnegative five-vector $v$. Pull back and multiply by $x_0^{v_0}\cdots x_4^{v_4}$. The resulting monomials are regular and have degree
\[
                             N=11D+\sum_i v_i .
\]
They are independent in the coordinate ring of $X$. Their last powers are $0,11,22$, so uniqueness of remainder modulo the Fermat equation monic in $x_5$ reduces this to ordinary monomial independence. The first-five exponent matrix is invertible. Vanishing along the selected graphs implies vanishing on all the required closures by density. Each resulting divisor is invariant under the deck group since the extra monomial is a common character. We do not impose invariance under the full phase group.

For orientation let $H(D)=(3D+2)(D+1)/2$ be the scroll Hilbert function, by summing degrees on the ruling from $\mathcal O(1)\oplus\mathcal O(2)$. At $D=20$ and constant $v_i=35$ there are 13141 columns against at most $20H(20)=13020$ constraints. This already gives degree 395. Pairing branches gives a stronger bound.

Over $S_j$ let $a_j$ denote the **omitted** graph, a linear form in $y$. The union $V_j$ of the other two is defined over $S_j$ by
\[
                           w^2+a_j w+a_j^2=0.
\]
It is a finite flat double cover, and its degree-$D$ sections have dimension $H(D)+H(D-1)$ by the basis $1,w$. In particular two readings coincide along $a_j=0$. At $D=19$ and constant $v_i=35$ there are 11230 columns against
\[
                   10(H(19)+H(18))=11220
\]
constraints, giving degree 384. For the improvement to 372 keep $D=19$ but use $v=(32,32,32,32,35)$. We now have $4230+3450+2980=10660$ columns, fewer than the preceding bound. Two further ingredients are needed.

## The finite interpolation certificate on the projected surface

On $S_0$ use these fifteen finite schemes, with scheme intersections in $\mathbb P^4$.

* The ten $S_0\cap S_j$, $j\ne0$, of length nine each.
* The five $S_0\cap\{y_i=y_{i-2}=0\}$, of length three each.

Their simultaneous restriction by ordinary polynomials of degree eight is onto, of rank 105. In particular they are disjoint, and the same surjectivity holds in every degree at least eight and on each rotated scroll. We give enough details to check the specialization and the direction of the rank implication.

Start with the exact archived [change of basis](../artifacts/campaign61/scroll_basis.json) and [normalization](../artifacts/campaign61/scroll_surface.json) which also specify $S_0$. Write $\xi=\exp(2\pi\mathrm i/33)$. Reduce at
\[
                        \mathbb F_{331},\qquad \xi\mapsto79,\quad C\mapsto80.
\]
The root has exact order 33, the denominators used are nonzero and the indicated value squares to the prescribed $C^2$. One can choose the sign of the algebraic root for this specialization. In more detail $C^2$ is a unit at this place. Extend the place to a field containing $C$ and, if necessary, take $-C$ for the original scroll. The other cube root used for $w$ is unnecessary on the projection. All cycle and spanning statements apply to this choice. With $M$ the archived change of basis and $c,r,s,d,h$ the normalized constants, form
\[
 (X,A_1,A_2,b,B)=\operatorname{diag}(c,1/C,1/C,r,s)M^{-1}y .
\]
The three quadrics are the minors of the rows
$(b,X,A_1+h B),(X,B,A_2+d b)$.
Use their rotated copies or the indicated linear cuts for each intersection.

Here is the finite test implemented in [the replay](sixtyone/traces.py). Use $\ell=\sum_i y_i$. For each of the fifteen ideals, in degrees two and three compute the spans of the homogeneous relation rows. Linear cuts are multiplied by all monomials of the required degree. For the expected length $l$ the quotient dimensions are $l,l$, and multiplying the selected quadratic basis by $\ell$ fills the cubic quotient. In particular the cubic relations together with the $\ell$-multiples have full rank 35. The nonzero minors lift in characteristic zero. It follows that the intersection avoids $\ell=0$ and is finite, since a positive-dimensional projective subscheme meets every hyperplane.

The actual length in characteristic zero is $l$. Indeed the degree product applies to these proper intersections, with usual scheme length by [the Cohen–Macaulay intersection formula](https://stacks.math.columbia.edu/tag/0B02), since the individual factors are smooth. Thus the quotient dimensions cannot drop in lifting. Multiplication by $\ell$ is surjective from degree two to degree three and therefore at every subsequent step by homogeneity. The quotient dimensions from degree two on are nonincreasing, at most $l$ by the specialized rank, and eventually $l$ by the Hilbert polynomial. This also justifies using the chosen bases and dehomogenized coordinate algebra for computing restrictions. No claim that every point individually is rational or reduced is needed.

Solve in degree three for multiplication by each $y_i/\ell$ in these bases. The pivots used at 331 are units at the chosen place. In the direct sum of the fifteen spaces start with the simultaneous unit, represented via $\ell^3$, and repeatedly add products by the five coordinate functions. The ranks from degrees zero through eight are
\[
                      1,\ 5,\ 12,\ 22,\ 35,\ 51,\ 70,\ 92,\ 105 .
\]
The last minor proves surjectivity in characteristic zero, since homogeneous evaluation in degree $e$ on this chart equals evaluation of polynomials in the ratios of degree at most $e$. Repeating a length-nine intersection in place of using distinct translated schemes gives only rank nine in the two copies. This control shows why simply adding the individual lengths could fail.

## Counting the overlaps without assuming distinct geometric points

In the two-term description of $H^0(V_j,\mathcal O(D))$, both degrees $D,D-1$ now exceed eight. Thus we can prescribe independently the two coefficients over each finite scheme on $S_j$ in the preceding list. This conclusion concerns the **target space** of all possible restrictions. The original, smaller space of selected monomials need not fill that target.

For two retained columns let $A$ be the length-nine coordinate algebra of $S_i\cap S_j$ in the chart. Trivialize $\mathcal O(1)$ there and write $a,b$ for the two omitted linear forms. Then $a^3=b^3$. The algebra of $V_i\cap V_j$ is
\[
                 A[w]/(w^2+aw+a^2,\ w^2+bw+b^2).
\]
Its length is $9+\dim A/(a-b)$. Indeed modulo the first relation the other imposes $(a-b)(w+a+b)=0$. Multiplying that expression by $w$ gives $b$ times the same expression since $a^3=b^3$. In the free rank-two module with basis $1,w+a+b$ this exactly kills $(a-b)$ on the second summand.

Take the omitted phases independently and uniformly in each column. For $\eta^3=1$ the three multipliers $a-\eta b$ have zero product. The sum of their cokernel dimensions on $A$ is at least nine by subadditivity of nullity under composition of endomorphisms. Hence the mean intersection length of the two double covers is at least twelve. Some assignment therefore gives total length at least $12\binom{10}{2}=540$. For a deterministic choice one may choose the next omitted phase to maximize the sum of lengths with earlier columns. Its average for those columns still gives twelve per pair, regardless of earlier choices.

On the direct sum of the ten section spaces impose equality of the two restrictions on each overlap. The **difference** map onto the sum of all these finite overlap algebras with twist $D$ is surjective, even after requiring zero values on the five boundary schemes in each column. Indeed assign each overlap to one endpoint. On that side the required difference can be lifted to a pair of coefficients in $A+Aw$. On the other side prescribe zero, and prescribe zeros on all boundary schemes. The joint certificate realizes these independent local instructions on every column. Ordinary polynomial restrictions must satisfy the equalities. Thus the admissible dimension drops by at least 540. The argument counts actual linear conditions and does not rely on an inclusion–exclusion inequality for arbitrary linear subspaces.

## Paying less by adding boundary conditions

Delete the candidate monomials with $\beta_i=\beta_{i-2}=0$ at any of the five cyclic locations. The individual counts are $53,55,54,53,56$, so this costs at most 271 columns. It forces zero restriction on the five boundary schemes upstairs on every double cover, each of length six by flatness. Those conditions on the target save $10\cdot5\cdot6=300$ independently of the overlaps. Here is the full accounting.

| Degree on $X$ | Remaining columns | Upper bound on admissible restrictions | Certified difference |
|---:|---:|---:|---:|
| 371 | 10341 | 10380 | −39 |
| 372 | 10389 | 10380 | 9 |
| 373 | 10436 | 10380 | 56 |

The other two rows vary just the last shift by one. The bound is $11220-300-540$. A negative difference is inconclusive. The positive difference at 372 gives a nonzero polynomial in the joint kernel and in fact at least nine independent ones. All constraints are geometric over a number field, hence so is a nonzero kernel vector. The power substitution above gives the required regular section of degree $11\cdot19+4\cdot32+35=372$. This is a common support of the twenty-dimensional rational subspace. Descent of this divisor to $\mathbb Q$ is open. The [integral constructions](campaign61_traces_mixed.md) choose a different collection of graphs.

The experiment separates two kinds of information. The twenty-address basis gives the freedom to decide **which** phase to omit before constructing the supporting polynomial. The actual overlap algebra determines the benefit of that freedom. In reverse it predicts where a constraint on allowed columns improves the answer. Here the five extra coordinate conditions transform a deficit of twenty into a surplus of nine. The rank-nine repeated-intersection control shows the dependence on geometry. A next test is to change the ten projected surfaces while retaining rational independence and to maximize the independent overlaps before interpolation. The existing all-translate lower test cannot settle a minimum over these more flexible choices.

To reproduce the new certificate from the archived exact scroll data, run

~~~sh
python -B -m composition.sixtyone.traces --out /tmp/traces.json
cmp /tmp/traces.json artifacts/campaign61/traces.json
python -B -m unittest -v test_composition61_traces
~~~
