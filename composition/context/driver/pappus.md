# The Pappus configuration inside a matrix product

[Overview](README.md) · [Interactive nine-point test](index.html) · [Nestohedra of decisions](hierarchies.md) · [Coefficient checks](checks.txt)

## One algebraic construction, several questions

Take the real $\langle3,2,3\rangle$ multiplication with a rotation inserted after the scalar products are fixed. The previous [rotation proof](../harmonics/rotations.md) identifies two components $D,E$ in each product. The output requires arbitrary complex $D$ and zero $E$. We use the [nine-point construction](../harmonics/larger.md#4-nine-explicit-points-attain-six) and keep its specific normalization. No claim follows here about *all* optimal installations.

Let $0<\delta<2/(3\sqrt3)$, with $\delta=1/4$ for the replay. Write $t_0>0,t_1<t_2<0$ for the three real roots of $t^3-t-\delta=0$, and $\omega=e^{2\pi i/3}$. For $z=t_j\omega^k$ put $p(z)=(1,z,z^2)^T$. Since $z^3-\delta=t_j$, the coefficients are
\[
           D_{jk}=p(z)\overline{p(z)}^T/t_j,\qquad
           E_{jk}=p(z)p(z)^T/t_j .
\]
The labels below have fixed $k$ on rows and fixed root on columns. The three absolute radii are distinct.

| Line through zero | $t_0$ | $t_1$ | $t_2$ |
|---|---|---|---|
| $k=0$ | a | b | c |
| $k=1$ | d | e | f |
| $k=2$ | g | h | i |

The nine $D$ matrices are complex independent. Indeed $\bar z=z^2/(z^3-\delta)$, so a dependence of evaluation rows, after clearing denominators, would give a polynomial of degree at most eight vanishing at nine distinct points. Reduction modulo $z^3-\delta$ eliminates the three successive coefficient polynomials of degree at most two, as in the earlier proof.

## Minimal dependencies of the unwanted component

The real matrix of $E$ columns has rank six. Its real null vectors have exactly the form
\[
       c_{jk}=\frac{n_k+t_j m}{3t_j^2-1},\qquad n_0+n_1+n_2=0 .
\]
For a direct derivation, the five distinct monomial rows in the symmetric matrices are $1/t_j,\omega^k,t_j\omega^{-k},t_j^2,(t_j+\delta)\omega^k$. Use $1/t_j=(t_j^2-1)/\delta$. The zeroth moments in each line $k$ must be zero, the three first moments equal a common $m$, and the second moments $n_k$ sum to zero. Three-point interpolation gives the formula since
\[
 \sum_j\frac{t_j^\ell}{3t_j^2-1}=0,0,1,0
 \quad\text{for }\ell=0,1,2,3
\]
respectively. This follows by extracting the quadratic coefficient in the interpolant and reducing $t^3$ via its defining equation.

If $m=0$, three zeros in a nontrivial relation occur on a whole line $k$. If $m\ne0$, at most one zero occurs per line. Three zeros then require three roots adding to zero, which must be the three distinct roots. Two equal and a third of twice the opposite sign would force a repeated root or zero. Hence the exceptional triples are precisely
\[
      abc,\ def,\ ghi,\quad aei,\ afh,\ bdi,\ bfg,\ cdh,\ ceg .
\]
The complements of these triples are the nine six-element circuits of $E$. For pairs of zero positions, a pair on a line extends to that line and a pair using two lines and two distinct radii extends to a permutation triple. The remaining pairs, on the same radius, give nine maximal zero pairs. For those pairs choose $m=1$ and fix both corresponding $n_k=-t_j$. The third value is forced and gives no further zero. Their complements are the nine seven-element circuits. Single zeros always extend. This exhausts the minimal dependencies.

In dual language the three-dimensional space of relations gives a rank-three matroid on the nine positions. Its dependent triples are **exactly the Pappus configuration**, with the same labels as [SageMath's matroid catalogue, p. 194](https://doc.sagemath.org/pdf/en/reference/matroids/matroids.pdf#page=194). This is an incidence identification in the dual representation. The nine complex samples in the original plane are not being asserted to form the displayed straight-line configuration there.

## Which products do we install?

At every site buy the products with pairs $(D,E)$ and $(iD,E)$. Phase changes on the two input forms accomplish this as in the [rotation construction](../harmonics/rotations.md). At six helper sites also buy $(-D,E)$. These are 24 real scalar products. Let $T$ name the three sites lacking the third product.

Since the $D$ columns are a complex basis, the real rank of the product list is $18+r_E(T^c)$. At a helper, averaging the first and third products gives pure $E$. At a nonhelper no nonzero combination gives pure $E$ locally. To realize all pure $D$ directions, every $E$ must be cancellable using the six helpers. This holds exactly when $T$ is **not** an exceptional triple. Thus the 84 possible placements give 75 valid installations and nine failures of rank 23. The statement concerns the placements of the third products in this specified family.

On a valid installation, request just the first pure $D_p$ direction at a nonhelper $p\in T$. Count nonzero entries of the unique linear readout of that direction, without changing the product list. The $D$ basis forces the first product at $p$ and none at the two other nonhelpers. Expanding $E_p$ in the helper basis uses the unique fundamental circuit in $T^c\cup\{p\}$. Each contributing helper must use its first and third products with equal weight. A circuit of size six or seven therefore gives exactly 11 or 13 readout entries. The seven-element case occurs when the two remaining omitted sites lie at the same radius.

| Placement of the three omissions | Number | Sorted readout sizes for those sites |
|---|---:|---|
| Same radius | 3 | 13, 13, 13 |
| Exactly two at one radius | 54 | 11, 11, 13 |
| Three radii, valid | 18 | 11, 11, 11 |
| Exceptional triple | 9 | Full recovery fails |

These numbers charge individual stored values used by one decoder. They are distinct from the total installation cost and from the cost of a new, freely redesigned algorithm.

## How should the sites be grouped?

For any cut let
\[
  \lambda(S)=r_E(S)+r_E(S^c)-6
            =\dim(\operatorname{span}E_S\cap\operatorname{span}E_{S^c}).
\]
It counts independent directions that can cancel across the cut. Treat the two or three products of one site as a single leaf. This dimension is a mathematical measure of coupling, without an assumed hardware or communication model.

Single-site and two-site cuts cost one and two. The nine exceptional triples cost two, all other triples cost three, and every four-site cut costs four. Every binary grouping of nine leaves has an edge whose smaller side has three or four leaves. For example, take a smallest rooted subtree of size at least three. Its children have size at most two. Thus the optimal maximum cost is at least two. Grouping by the three $k$ lines and using binary joins attains two. Grouping by the three radii costs three.

**The best triples to group are exactly the worst triples to omit.** Indeed for any three-site set $T$,
\[
   \lambda(T)=3-\big(6-r_E(T^c)\big).
\]
A rank defect of the complement decreases cross-cut interaction. This is a general identity for independent small sides, so the reversal is structurally explained.

## The two nestohedra and the remaining bit

Apply the [conflict construction](hierarchies.md) twice. First ask which third products can belong to a nonredundant helper basis. Then ask which third products can be omitted while retaining full rank. The two questions are dual. Both have 75 final designs.

| Choice | Building-set members | Vertices | Vertices over one design |
|---|---:|---:|---:|
| Select helpers | 37 | 450 | 6 |
| Select omissions | 346 | 54,000 | 720 |

The counts are obtained by exact root deletion on all subsets in [the checker](pilot.py). More explicitly, on the helper side the 37 members are the nine singletons, eighteen circuits, nine eight-element sets and the full set. On the omission side the 81 circuits are the nine listed triples and the 72 four-sets avoiding those triples. The larger overlap closure records different priorities.

For a fixed basis every vertex on either side is determined by the order of its nonleaves. The counts attain the respective maxima $3!$ and $6!$. Hence each order of the three rejected labels and each order of the six accepted ones is retained in the corresponding vertex, reversing conventions on the dual side. The two histories glue freely over a common design. This gives
\[
                  75\cdot 3!\cdot6!=324{,}000
\]
compatible pairs. There are $9!=362{,}880$ total priority orders.

Exactly **38,880** pairs come from two orders, with the other 285,120 having a unique order. To prove this, the first five labels in a helper priority list are always accepted. A sixth rejection means the first six form one of the nine smaller circuits. The seventh must then be accepted, since no other six-circuit shares five labels with the first. Thus the only possible interleaving ambiguity is an exchange of positions six and seven. There are $9\cdot6!\cdot3!=38{,}880$ orders with that early rejection. Each pairs uniquely with the order obtained by swapping those positions. A single conditional bit restores the lost chronology. This bit is unnecessary to choose the final installation.

## Moving within the same combinatorics

All this incidence is unchanged as $\delta$ varies in the open interval above. Coefficient sizes can still diverge. Choose $T=abd$ and request the pure direction at $d$. Its relation vanishes at $a,b$ so $m=0,n_0=0,n_1=-n_2$. With $c_d=1$ the coefficients along $k=1$ are
\[
                \frac{3t_0^2-1}{3t_j^2-1}.
\]
As $\delta$ approaches $2/(3\sqrt3)$ from below the two negative roots coalesce and the denominator for either goes to zero. The numerator tends to three. Every such helper contributes half the coefficient to each of two stored products. The support size remains 11. Thus the same two nestohedra, placement and readout support can coexist with arbitrarily large amplification of independent errors in the stored products. This gives a concrete next comparison with collision jets, arithmetic normalization and the cost of precision.

## What was checked

The [replay](pilot.py) expands the original products on 36 real bilinear monomials at $\delta=1/4$, specializes the three roots and the required roots of unity modulo 349, stacks the conjugates algebraically and solves each admissible decoder directly. It also checks the ranks on all 512 subsets, the 84 placements, a binary-tree recursion and all priority orders. The specialization checks the displayed pattern independently of the incidence derivation. The real claims follow from the preceding proof. A modular zero alone does not establish a real identity. No claim of literature priority is made.
