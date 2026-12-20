# Four CZ copies cannot give two diagonal factors of size eight

20 December 2026 · [Campaign XXV](campaign25.md) · [Support search](twentyfive/match.cpp) · [Reduction and verifier](twentyfive/square.py) · [Identities](../artifacts/campaign25/square.json)

**Claim.** Over $\mathbb Q$, four unassisted copies do not restrict exactly to $X_{8,8}$ by arbitrary maps at the four original sites. Consequently the maximum product at four copies lies between **44 and 63**. The lower bound and the exclusions for sum 17 and product above 64 are from the [pilot and its cited construction](campaign24_square.md#four-copies). Whether $(7,9)$ is possible remains open here. This is a deduction with a finite computer-assisted step, subject to independent review. It does not bound assisted conversions, degenerations or the asymptotic rate.

## Reducing the one extra dimension

Use [the pilot's coordinates](campaign24_square.md#equality-forces-grouping) with $H_{xy}=(-1)^{x\cdot y}$ for four-bit words. Write $P_x,Q_y$ for the two outer products of images of each address. Their spans contain the respective identities. Their dimensions are each at least eight and sum to at most seventeen by the rank inequality applied to the flattening $P H Q^t$ of rank one. After exchange one dimension is eight. In a rank-one basis the eight left and eight right factors are bases, since their combinations include the identity. Thus the rank-one evaluations lie on the axes. We obtain eight disjoint nonempty row groups $R_i$ with nonzero weights $p_x$ satisfying
$$
 F_i(y)=\sum_{x\in R_i}p_x H_{xy},\qquad \sum_y F_i(y)Q_y=I_8.
$$
A scalar functional taking value one on the identity gives a column group with weights $q_y$ on its nonzero evaluation support. Its weighted sum of $F_i$ must equal one for every $i$. We need only some such disjoint groups.

With dimension eight on the right, eight groups follow as above. With dimension nine take a basis of evaluations $u_j v_j^t$. Each factor list has one relation. Write $A,B$ for their supports. They intersect, since otherwise splitting off $A$ gives rank at most $|A|-1$ there and at most $9-|A|-1$ outside it. They cannot both equal the same pair by independence. For an evaluation using support $J$, rank is at least $|J|-[A\subseteq J]-[B\subseteq J]$. Thus a mixed support is a pair containing one whole relation or a triple containing both. This is [the extra-dimension test](campaign24_extraction.md#what-the-extra-dimension-allows).

If there is no mixed support choose eight coordinates seeing the identity. If the sole mixed support is a pair, it shares a factor. Its contribution to the identity must have rank one and each of the other seven axes contributes. Take one functional on the pair and the seven outside coordinates. In all other cases all mixed evaluations are inside one triple, since two distinct possible pairs intersect and already determine it. The triple lies in a two by two matrix space. It contributes a matrix $h$ of rank two and the six outside axes each contribute. Hence we have six isolated groups and a disjoint region of rank-one evaluations in the triple.

**Five points are necessary to escape grouping.** On the projective plane of the triple, every line through $h$ has at most two distinct rank-one points by the determinant quadratic, which is nonzero at $h$. If there are at most four distinct evaluation points, partition them into two sets of size at most two so that no two in one set lie on the same line through $h$. This is possible since each class has size at most two. The span of each set misses $h$. A functional vanishing on that set and taking value one on $h$ exists. The two functionals have disjoint evaluation supports even with repetitions. Together with the six outside coordinates this again gives eight groups. Otherwise the six groups use at most eleven addresses, since the exceptional region needs five. The XXIV conic control realizes the five-point obstruction to grouping in a smaller space.

## Where singletons can occur

A translation on either side of $H$ only changes signs on the other. Normalize any singleton column to zero and the row sums to one. Suppose there is a second singleton column, with required evaluation $t\ne0$. Its character splits the rows into two halves.

* For $t\ne\pm1$ each group uses both halves. Therefore it has exactly one weight $(1+t)/2$ and one $(1-t)/2$ in the respective halves. The sum of the eight row weight vectors has Walsh support on just the two columns. Every third disjoint group would have total over the eight rows equal to both zero and eight.
* Otherwise take the common sign to be positive, absorbing a sign in the character. Every group must use one of the eight positive slots with weight one. A group using negative slots needs at least two of them with sum zero. At least four rows are singletons.

In this last case four or more singleton columns are impossible. Four coplanar addresses force all row groups to meet the same four-slot coset by inversion on that plane. Four affinely independent addresses give the same sign pattern on at most two singleton rows after normalization. So there are at most three singleton columns. There must be at least four small column groups of size one or two, both for eight groups in sixteen and for six in eleven (three small would need at least twelve in the latter). These small groups use at least five addresses. Translate a singleton row to zero as well, so every singleton row has weight one and every column group sums to one. Every address in each small group must have positive character at every singleton row, since the negative subset must sum to zero. At least four distinct singleton rows span dimension at least two, leaving at most four addresses. This contradiction proves the one-singleton bound.

For eight groups on each side apply the same bound after exchange. Unless both sides are entirely pairs, arrange for a column singleton. For the exceptional case the six groups must be one singleton and five pairs. Two singleton rows would force all eleven columns into one eight-slot half by the same small-group test. Thus in either case the row side is eight pairs, or a singleton with at least six pairs. In the latter case retain just those seven groups. Dropping every other condition on the omitted addresses only relaxes the test.

## Exhausting the supports

With a singleton, translate it to zero. Enumerate row pairings modulo affine word permutations, using only linear permutations if the row singleton is fixed. Coordinate additions and translations generate these actions. Dual column actions preserve $H$ up to absorbable signs. Ignore the three unused nonzero addresses in the six-pair row test. The totals below count raw row matchings, orbit representatives and nodes of the column search. A column singleton always occupies zero in the partial tests. Columns are exhaustively paired or skipped from the least remaining address.

| Row groups | Column groups | Row matchings | Orbits | Nodes | Pass row equalities |
|---|---|---:|---:|---:|---:|
| Eight pairs | Eight pairs | 2,027,025 | 33 | 1,865,062 | 493,206 |
| Eight pairs | Singleton and six pairs | 2,027,025 | 33 | 2,148 | 0 |
| Eight pairs | Singleton and five pairs | 2,027,025 | 33 | 4,851 | 0 |
| Singleton and six pairs | Singleton and six pairs | 4,729,725 | 290 | 1,611 | 0 |
| Singleton and six pairs | Singleton and five pairs | 4,729,725 | 290 | 2,633 | 0 |

For a row pair $(u,v)$ use the two variables $p_u+p_v,p_u-p_v$. Their absolute values differ. Each $F_i(y)$ is a signed occurrence of one variable. At a singleton column all evaluations agree and are nonzero. Across a pair $(a,b)$ we require $q_a F_i(a)+q_b F_i(b)=1$ with both weights nonzero. Equalities in one column imply equalities in the other. Two rows cannot be opposite in both. If $F_i(a)=\epsilon F_i(b)$ for a sign $\epsilon$, then $F_i(a)=1/(q_a+\epsilon q_b)$ is pinned to one nonzero value for that sign. These values for different signs cannot be equal up to sign. Propagate these implications to stability, allowing a variable identified with its negative to vanish unless required nonzero. These are necessary tests only.

For eight pairs on both sides, complete each row vector $(p_u,p_v)$ by $(-p_v,p_u)$ and similarly each column. Normalize both pairs to orthonormal bases over the reals. In these bases the two diagonal eight by eight blocks of the orthogonal matrix $H/4$ have equal rank. Indeed the kernel of the first maps bijectively to the left kernel of the second by the orthogonal transformation. The first block has rank one, hence the complementary block has rank one even after undoing the normalizations. In a nonsingular two by two sign cell $D$ the complementary entry is $\det(D)/2$ times the original entry by $D^{-t}=D/2$. These prescribed signs must factor over row and column vertices. Only **364** matchings pass. Propagating the equality test in the transpose leaves **308**.

## Rational contradictions and replay

Each survivor carries explicit permutations taking it to one of **13** systems. The verifier checks the pairings and factors the entrywise sign ratios into row and column signs. All addresses are used, so rescale $p_0=1$ by inverse scaling of the column weights. For each representative use the 64 polynomials
$$
 E_{8i+j}=\sum_{x\in R_i,\ y\in C_j} H_{xy}p_xq_y-1 .
$$
[Sage generates](twentyfive/lift_ideal.py) a positive integer $D$ and terms $[i,k,w_1,\ldots,w_m]$ witnessing $\sum k E_i\prod_t z_{w_t}=D$, with $z_x=p_x$ for $1\le x\le15$ and $z_{16+y}=q_y$. The separate integer verifier multiplies out all **16,419** terms and collects every monomial. This excludes all remaining supports without a coefficient bound.

Run `python -B -m composition.campaign25 square` with C++17 and Sage to regenerate. The archived identities and permutation checks alone need only Python. The positive three-copy maps and conic test are rerun in the same panel. Identity representations may vary with the algebra system.
