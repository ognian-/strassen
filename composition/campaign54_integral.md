# Campaign LIV · Integral classification at the sharp edit price

[LIV scope](campaign54_plan.md) · [Binary classification](campaign53_pairing.md) · [Parameter check](../artifacts/campaign54/tangent.json) · [Matrix counts](../artifacts/campaign54/splittings.json) · [Product counts](../artifacts/campaign54/palettes.json) · [Height and paths](campaign54_height.md)

The [unrounded equality](campaign53_tradeoff.md) $7R+6k=24m$ for multiplication of size $2\times2$ by $2\times m$ has only genuine deletions over the integers. Discard its zero blocks. There are $h$ edited blocks $E$ with one missing corner $v$ each, $h$ intact blocks $K$ and $6h$ products. Use the same order for edited pairs and their reference copies in $K$. Write $d_v$ for the number of occurrences of corner $v$. The case $h=0$ has the empty list.

**All integral product lists at equality have the following form.**

1. Start with the [six signed products](fiftyfour/_paired.py) of each pair. Independently on each pair choose two signs $p,q$. Multiply short coordinate $(i,c)$ by $p^i q^c$, output bit $g$ by $p^g$ and input bit $j$ by $q^j$. The bits run from zero to one. Normalize each short vector to have first occupied coefficient $+1$, transferring the sign to a long leg.
2. Apply any common unimodular basis $Z$ within the edited blocks of each type, and $XZ$ on intact blocks with $X$ any unimodular integer matrix. The action on inputs is inverse to the action on outputs.
3. Within each set of **equal signed short vectors** take any unimodular recombination of output columns, with the inverse action on input rows. Allow reordering and sign transfers of factors.

In particular no new short support or magnitude occurs, even with no a priori height cap. The extra freedom at the grouped level is a pair of commuting involutions within each type. It can be invisible in the binary grouped matrices. For instance the [first example](../artifacts/campaign54/splittings.json) uses two like corners and the off-diagonal entry $-2$ in $P$. The four corner types can also occur together.

## What is grouped

Group products by **binary** short label $s$. For each short bit $t=(i,c)$ retain the matrix

$$
 M_{s,t}=\sum_{\mathrm{label}=s} a_t w b^\top
$$

for terms with short vector $a$, output $w$ and input $b$. In fact it suffices to retain $N_s=M_{s,t_s}$ at the first occupied binary bit $t_s$ of each label. This amounts to summing long matrices after sign normalization. Write $D_{s,t}^{ag,bj}$ for the $h\times h$ block of $M_{s,t}$ on the original six products per pair, with output role $a\in\{E,K\}$, bit $g$, and input role $b$, bit $j$. Each is diagonal and constant on a corner type.

Let $X_E=I,X_K=X,R_0=L_0=I,R_1=P,L_1=Q$. Then

$$
 \boxed{M_{s,t}^{ag,bj}=X_a R_g^{-1} R_i D_{s,t}^{ag,bj} L_c L_j^{-1} X_b^{-1}.} \tag{1}
$$

Here $P=Z\operatorname{diag}(p)Z^{-1}$ and $Q=Z\operatorname{diag}(q)Z^{-1}$. In particular both reduce to $I$ modulo two. For a prescribed binary grouping the reduction of $X$ is prescribed, by [LIII](campaign53_pairing.md#4-counting-and-detecting-inseparable-product-lists). All such $X,P,Q$ occur if only the grouping is prescribed.

## Proof of completeness

Every surviving term is needed modulo every prime. Otherwise restoring the $h$ deletions would give fewer than $7h$ products on $2h$ complete blocks, violating the [dimension bound](campaign53_tradeoff.md). In particular all three factors are primitive over the integers. The long factors on deleted zero blocks vanish by the same independence argument as in LIII, now over the rationals. Work on the surviving coordinates.

### A larger set of equations

Let $n_s$ be the number of pairs carrying label $s$. By the binary theorem this is the number of terms in its group. Write

$$
 M_{s,t}=W_s H_{s,t} B_s,
$$

where $W_s$ has $n_s$ columns and $B_s$ has $n_s$ rows. Initially $H_{s,t}$ is the diagonal matrix of actual short coefficients. Temporarily allow arbitrary square middle matrices of order $n_s$. Impose the tensor equation $\sum_s M_{s,t}=$ the prescribed slice for every $t$. Independent gauges act by
$(W,H,B)\mapsto (WU,U^{-1}HV^{-1},VB)$ within each group.

For these larger equations (1) is a family even for arbitrary invertible $P,Q$ preserving types and reducing to $I$ modulo two. They need not commute at this stage. Take the canonical $W_s$ in each output block times $X_a R_g^{-1}$ on the left, and the canonical $B_s$ times $L_j^{-1}X_b^{-1}$ on the right. Use $R_i H^0_{s,t} L_c$ in the middle, restricted to the pairs supporting $s$. The factors commute with the type selectors and the signed constants of a fixed type. This gives (1) in the displayed order. Summing over $s$ gives zero in all unwanted positions. On an occupied block $g=i,j=c$ the two ratios cancel. The operator left on $K$ is identity and on $E$ it is the unchanged selector.

### A finite linear check that controls every size

First align the given solution modulo two. Use the binary classification to choose a common basis on $K$ and the group basis changes reducing its three factors to the canonical ones. All these operations lift to integral unimodular matrices by elementary row additions and permutations. They preserve the larger equations. We can now start the model with identity parameters and gauges.

Linearize the larger equations at the canonical point over $\mathbb F_2$. The system separates by **ordered pair of output and input pair indices**, including an index paired with itself. For types $v,u$ there are 64 cells. Let $p$ here denote the number of shared labels. There are 24 changes to input rows from the output pair, 24 changes to output columns from the input pair and four changes per shared middle entry. The [sixteen rank minors](../artifacts/campaign54/tangent.json) give the entire calculation.

| Types | Shared $p$ | Rank with middle fixed | Rank with middle free | Nullity with middle free |
| --- | ---: | ---: | ---: | ---: |
| Equal | 6 | 41 | 57 | 15 |
| Adjacent | 2 | 45 | 51 | 5 |
| Opposite | 3 | 44 | 53 | 7 |

To reproduce the minors, for each canonical output-pair term insert $a\otimes w\otimes e_j$ and for each input-pair term $a\otimes e_j\otimes b$. For each shared label insert $e_j\otimes w_v\otimes b_u$. In each case $e_j$ runs through the four coordinate units, with the long units in bit-major order and edited before intact. Flatten in that order. The [calculation](fiftyfour/tangent.py) stores row and column masks of an invertible submatrix, followed by independent kernel vectors. The latter are precisely the two gauges for each shared label, one intact basis entry and, for equal types, the two entries of $P,Q$. Thus the model derivatives exhaust the kernel, with no assumption that the larger equation set is smooth away from this point.

Suppose the model matches the three factors modulo $2^r$, $r\ge1$. Subtract the equations and divide the differences of the factors by $2^r$. Their reductions belong to this same kernel. Correct the parameters and gauges by $2^r$ times the indicated derivatives. All inverses remain units at two and quadratic errors vanish modulo $2^{r+1}$. This matches the three factors to the next precision. The argument works at every precision with the original solution fixed.

### Extract integer parameters

Write $\Delta_v$ for the selector of a corner type and $(\alpha,\beta)$ for its opposite corner. For the triple $s_v=15-2^v$ take $t=(\alpha,\beta)$. The canonical triple has positive coefficients at the two neighbors of the deletion and negative at the opposite position before normalization. Its central edited output has coefficient $+1$, its central edited input $-1$ and both intact bits on each leg $+1$. The grouped products are unchanged by normalization. Thus

$$
 M_{s_v,t}^{K\alpha,E\beta}=X\Delta_v,\qquad
 M_{s_v,t}^{E\alpha,K\beta}=-\Delta_v X^{-1}.
$$

Summing extracts $X$ and its inverse by integer operations. With the intact action removed, the block on $Kg,Kj$ for any supported $t=(i,c)$ is, up to the canonical sign,

$$
 R_g^{-1} R_i\Delta_v L_c L_j^{-1}.
$$

Take $j=c$ and $i\ne g$ to extract $P$ and its inverse, choosing a supported column for each row. Take $g=i$ and $j\ne c$ for $Q$ and its inverse. Each extraction works at every precision, with zero contribution from absent types. Consequently the extracted integer matrices obey the inverse identities, preserve the required types for $P,Q$ and satisfy (1) **exactly**. All differences are integers divisible by every power of two. Undoing the initial alignment only restores the common intact basis. Group gauges leave the matrices unchanged.

Even $N_s$ alone suffices. For each triple use its own $\alpha$ in
$A=\sum_v N_{s_v}^{K\alpha,K0}$ and $B=\sum_v N_{s_v}^{E\alpha,K0}$. Then $A=XB$ and $B$ is invertible, type by type. With $C_{gj}=X^{-1}(\sum_v N_{s_v}^{Kg,Kj})X$ one has

$$
 X=AB^{-1},\qquad P=C_{00}C_{10}^{-1},\qquad Q=C_{01}^{-1} C_{00}.
$$

The [checker](fiftyfour/splittings.py) uses these smaller observations to reconstruct the full family.

### Impose individual products again

On the central edited rows and columns of a triple of type $v$, the grouped matrix at $t=(\alpha,\beta)$ is identity of order $d_v$. The actual long factors on those coordinates are therefore square invertible, and the corresponding short coefficients are units. In these same long coordinates the other two occupied short bits give $-P$ or $-P^{-1}$ and $-Q$ or $-Q^{-1}$ on that type. They are simultaneously conjugate to diagonal matrices of rational ratios of short coefficients. Since both are integral automorphisms, the diagonal ratios are rational algebraic units, hence $\pm1$. This proves commutation and the involution equations.

The projectors $(I\pm P)/2,(I\pm Q)/2$ are integral and commute. Their four products split the integer lattice within every type as a direct sum of free summands. Choose a basis $Z$ of these summands. The signed construction at the start now has exactly the required grouped matrices.

For any label its constructed pivot matrix $N_s$ has rank $n_s$ and admits a factorization with an integral left inverse on the output and an integral right inverse on the input. This holds before common basis changes by using a unit on each disjoint pair, and survives the changes. The actual factorization with $n_s$ terms has the same property. Indeed the pivot has a unit maximal determinantal divisor, so both full factors have primitive image and the intervening diagonal is unimodular. Normalize its signs to $+1$. The two factorizations differ by a unimodular group basis. At all other bits this basis intertwines the respective diagonal matrices. Each column must be supported on one joint eigenspace. These are precisely the identical normalized short vectors. This proves the classification, including all products and their possible recombinations.

The rank requirement matters if one poses a pure matrix problem. With the original normalized short vectors fixed, minimal ranks force $P=Q=I$ by the triple ratios. With all short vectors instead fixed to their positive binary entries the corresponding choice is $P=Q=-I$. Every integral matrix of the prescribed rank admits an integral factorization of that size by taking a basis of its column lattice. If there are no rank requirements and only the four slice sums with fixed short vectors matter, solve independently in each long cell. The six labels of one pair supply a unimodular four-column minor, using the two singletons, one side and the full label. For a fixed binary solution all other coefficients have arbitrary even shifts.

## Counts for a fixed binary grouping

Count images of actual integer lifts modulo $2^a$. At $a=1$ all counts of lifts of a prescribed object are one. For $a\ge2$ let

$$
 \gamma_a(n)=2^{1+(a-1)(n^2-1)}\quad(n>0),\qquad \gamma_a(0)=1.
$$

This counts unimodular lifts of one fixed invertible binary matrix. Among all lifts the determinant is uniform on the odd residues, by scaling one column. Exactly the two residues $\pm1$ lift unimodularly. To see sufficiency, clear a unit pivot by elementary operations, then use swaps and determinant-one diagonal pairs. A diagonal pair $(u,u^{-1})$ is a product of elementary additions and a signed swap, by multiplying the three shears with entries $u,-u^{-1},u$ in alternating directions. These operations lift integrally. The last scalar is $\pm1$.

Write $g_b(n)=2^{(b-1)n^2}\prod_{i=0}^{n-1}(2^n-2^i)$. A fixed $X$ modulo two permits $\gamma_a(h)$ choices. The two involutions modulo $2^a$ specify exactly the four signed summands modulo $2^{a-1}$, by taking the half-projectors and their products. Every such decomposition lifts. Choose bases in its summands and adjust the determinant of their concatenation by rescaling a vector inside one summand. Thus the grouping count is

$$
 \gamma_a(h)\prod_v\left(\sum_{n_1+\cdots+n_4=d_v}
 \frac{g_{a-1}(d_v)}{\prod_{i=1}^4 g_{a-1}(n_i)}\right).
$$

For two like corners this gives 640 at precision two and 18,944 at precision three. For two unlike corners the counts are 256 and 2,048. The [tables](../artifacts/campaign54/splittings.json) go through eight pairs and five bits. This counts images of characteristic-zero solutions. Arbitrary truncated-ring solutions need not have lifted determinants or actual signed eigenspaces.

## Counts after the individual binary terms are fixed

Unwind $X$ modulo two. For each label, express its output columns in the canonical output basis for that label. Embed these coordinate columns in $\mathbb F_2^h$ on the pairs carrying the label. Label 15 supplies a basis of the whole space. Express every embedded column in **this** basis.

Make two graphs on the $h$ basis vectors. Join the indices occurring together in a support when the short label uses both rows for the first graph, both columns for the second. If there are $r,c$ components the number of short sign palettes is exactly $2^{r+c}$. Each component takes an independent sign.

Indeed the full-label columns must be joint eigenvectors and the ratios at every other label require exactly the indicated signs. For a triple, the two ratios give both signs. The triple bases span the type spaces, so the binary sign decomposition automatically respects types. Conversely take a lift of each triple basis within its type, with the indicated signs. Relative to these bases, the remaining changes of basis separate by the signed short vectors. Lift each resulting square block independently. This gives the prescribed binary list term by term. The [implementation](fiftyfour/palettes.py) constructs these lifts and checks the tensor.

For a palette let $d_{v,\rho}$ count its triple lines of joint sign $\rho$ and $n_{s,\tau}$ its terms with binary label $s$ and normalized signed vector $\tau$. Write $e=\sum_v(d_v^2-\sum_\rho d_{v,\rho}^2)$. At $a\ge2$ its contributions to the two counts are

$$
 \begin{aligned}
 \text{grouped}&=\gamma_a(h)2^{(a-2)e},\\
 \text{individual}&=\gamma_a(h)2^{(a-1)e}\prod_{s,\tau}\gamma_a(n_{s,\tau}).
 \end{aligned}
$$

Sum over palettes. Individual lists keep the given binary order, normalize the short sign and retain the long signs. The first exponent counts decompositions lifting the prescribed binary summands, by the same basis quotient at precision $a-1$. Different palettes give different grouped matrices even modulo four, since the binary projectors prescribe the signs on the full-label lines. For the second count one more bit of the decomposition survives. Given individual factors, express the full-label output basis in the coordinates of the constructed $W_{15}$ before the group mixing and before choosing $Z$, using $X,P,Q$ in (1). The basis map here is the canonical one with action $X R_g^{-1}$ on intact bit $g$. It has an integral left inverse. The recovered columns split by their signed labels into the four actual summands modulo $2^a$. Intersect with each type by the known selectors. Conversely, for a given decomposition at this precision choose any lifted basis of its summands. The remaining choices are free unimodular actions within signed classes with prescribed binary reductions. The full rank of the long columns distinguishes all these actions.

In the seeded experiments the like-corner lists have both graphs discrete for $h=2$ [one list per choice of corner](../artifacts/campaign54/palettes.json). For instance $00$ leaves 16 palettes, hence 256 grouped lifts modulo four and 6,656 modulo eight. At the same precision as the 640 possible grouped images, fixing the actual binary products has already excluded 384.

### An independent finite count

For one pair the short, intact and individual long signs give 512 distinct normalized lists modulo four. On two pairs the [direct enumeration](fiftyfour/productcounts.py) forms every signed projection by conjugating the four coordinate selectors over $\mathbb Z/4$. For each distinct decomposition and each label it enumerates actual invertible group changes and stores the resulting unordered terms, including both long vectors. Different decompositions have disjoint full-label term sets, checked before summing. The calculation combines disjoint choices by products, retaining the binary lists as keys. The sixteen intact lifts of identity biject the individual fibers, with disjoint grouped images checked directly.

| Corners | Binary lists with 4 palettes | With 8 | With 16 |
| --- | ---: | ---: | ---: |
| 00 | 594 | 108 | 27 |
| 01 or 02, each | 6 | 2 | 1 |
| 03 | 18 | 0 | 9 |

Both counts agree on all [774 lists](../artifacts/campaign54/productcounts.json) checked before varying the binary intact frame. For $00$ the three columns give 64, 128 and 256 grouped images per list, with 1,073,741,824, 1,140,850,688 and 1,224,736,768 individual images respectively. This is a finite check on the formulas. The argument using bases and projectors gives the all-size result.
