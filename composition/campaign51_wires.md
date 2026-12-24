# Campaign LI · The five-term plane and its centres

[LI](campaign51.md) · [L proof](campaign50_wires.md) · [XXVIII](campaign28_extraction.md) · [Checks](fiftyone/planes.py)

## Exactly which plane can occur locally?

Work over the rationals with
$$
 \sum_{x,y\in\mathbb F_2^4}(-1)^{x\cdot y}P_x\otimes Q_y=I_7\otimes I_8
$$
and either list of matrices of rank at most one. Keep L's single-factor projection on the seven side leaving six slots and rank three. Suppose the signature is $1+5$. Translate the singleton address to zero and absorb signs into the other list. Use the singleton coefficient of the target to normalize $\sum Q_y=I_8$, scaling the first list reciprocally. In the five-component take coordinates on its two-dimensional left and right factor spaces. Write $M_i$ for the five nonzero rank-one matrices and $C$ for their target component, of rank two. Indeed the singleton contributes at most one, the other component at most two and the total has rank three.

L forces the five matrices to span a three-dimensional space. Choose coordinates on it. Let $A$ be the resulting $3$ by $5$ rank-three matrix with columns $a_i$, and $c$ the coordinates of $C$. What follows is a **necessary and sufficient local test** for such a proposed point configuration, before any equation on $Q$.

1. Find a quadratic form $q$ on three coordinates with $q(a_i)=0$ for all five and $q(c)\ne0$. These are five homogeneous linear tests and one nonvanishing test on six coefficients. Require either a nonsingular conic or two distinct rational lines.
2. Check connectedness separately by excluding a nonempty proper subset whose rank plus complementary rank is three.

Necessity follows by restricting the determinant to the plane. In suitable row and column bases its defining linear functional has rank one or two. In the first case one entry is zero and the determinant is a product of distinct linear forms. In the second one may take the plane of symmetric matrices with determinant $xz-y^2$ by transforming the full-rank functional into the skew one. Conversely a pair of lines is represented by the determinant of $\left(\begin{smallmatrix}x&y\\0&z\end{smallmatrix}\right)$. A nonsingular conic here already has a rational point $a_i$. Take an isotropic vector at that point, choose a vector pairing nontrivially with it, and subtract a multiple of the first to make the second isotropic too. Its orthogonal complement gives a nonzero third square coefficient. Rescaling the form and one isotropic coordinate gives $xz-y^2$. Both realizations are injective linear maps on the plane, preserving all dependencies and taking $c$ to rank two. If there are five distinct points with no three collinear, a conic through them is unique up to scale. Four of the points can be paired into two lines avoiding any specified fifth, so the five tests are independent. If three are collinear, restriction of a quadratic to that line forces it as a component. The remaining two must then lie on the second line. Thus the determinantal condition can be imposed before enumeration.

## At most two central sign patterns, and only one in the simple case

Call a sign vector $s\in\{\pm1\}^5$ central if $As=c$. This counts patterns, with their actual Walsh multiplicities recorded separately. Two central patterns, after absorbing the signs of one into the five matrices, give
$$
 \sum_i M_i=C,\qquad \sum_{i\in D}M_i=0
$$
where $D$ is the nonempty set of changed coordinates. It has at least two members and at most three, since its complement must supply rank two.

**Three cannot change.** If the three matrices lie on one axis, adjoining the other two gives a disconnected list at rank three. Otherwise the three distinct projective points lie on one line. The determinant vanishes on the whole line, so the conic is split. If the remaining two were both on its second line, their sum would have rank at most one. At least one is therefore on the first line. At most one point remains off that line and it is a coloop, again impossible. In particular a singular conic cannot evade this argument.

**Two can change only by cancelling a parallel pair.** Two different such pairs cannot coexist. If they meet, three slots are parallel, already excluded. If disjoint, the remaining slot alone would have to supply rank two. There are exactly 30 intersecting and 15 disjoint pairs of two-subsets. This proves the claimed centre bound. In particular the entire distinct-point conic branch has at most one central sign pattern. The [examples](../artifacts/campaign51/planes.json) realize one and two on the full sign cube. For two use $M_1=-M_2$ on the first Veronese point and three other distinct points. This checks sharpness at the level of the local test only.

The applied filter is now as follows. In sign types 4 and 6 each distinct observation occurs once. If there is a unique central observation, it is necessarily a **singleton column in the full problem**. Choose a generic combination of the three zero moment equations with coefficients $As_y-c$. It vanishes only at the central index. On the other 15 slots this yields $UDV=0$ with $D$ invertible, where $U,V$ collect the left columns and right rows of $Q_y$. Consequently their ranks sum to at most 15. One side has rank below eight. Its missing direction is supplied by the deleted slot because the full sum is the identity. A dual evaluation there isolates that slot with nonzero value on the identity. Two such singleton columns would have equal normalization after pairing against the singleton row, excluded by [XXVIII](campaign28_extraction.md#column-pairs). Type 444 duplicates every pattern and the deletion argument needs a new rank count there.

## Weighted triple tests

In $1+2+3$ let the triple span two and have relation $\lambda$ with no zero entry. Choose coefficients $t$ representing the triple target. The two-address functional
$$
  \lambda_j e_i^*-\lambda_i e_j^*
$$
descends to its span and has target value $d_{ij}=\lambda_j t_i-\lambda_i t_j$, unchanged by $t\mapsto t+c\lambda$. A nonzero target gives at least two nonzero $d_{ij}$ by comparing the three ratios $t_i/\lambda_i$. If any such pair has equal relation magnitudes, L's half-trace obstruction applies whenever the separate pair is balanced. The [weighted table](../artifacts/campaign51/planes.json) checks 186 nonzero targets in a small integer grid. Unequal magnitudes can make the Walsh weight nonzero on **both** halves. The eight-term trace argument cannot then simply be reused.

There is an additional centre restriction independent of this balance. Two central vectors would have a zero partial sum in each direct component separately. The two-slot component with nonzero target admits no such nonempty sum. In the triple, the only nonempty dependence uses all three positions and would annihilate its target. Hence there is at most one central pattern for every span-two triple. The singleton-column deduction above applies for a single occurrence. For a completely parallel triple a cancelling pair remains possible, so that case stays separate.

## Where the tight-centre argument applies

L requires a common compression. If two prescribed diagonal lists have readings $UD_jV$ with the **same normalized** factorization $\sum Q_y=UV=I$, then any joint eigenspaces meeting the kernel bounds give exactly that hypothesis. Two individually normalized scalar equations with different diagonal weightings need not do so. In particular for the six-slot problem the normalized singleton gives deletion dimension eight on sixteen slots. Even a single nontrivial scalar equation on all eight dimensions with no central entry saturates the budget. Two distinct simultaneously tight centres for that same compression would require at least 24 supporting slots, impossible. This does not produce a deletion plane of dimension two.

For a general common compression, take the simultaneous direction splitting in [XLIX](campaign49_proofs.md) and assume equality in L's support bound. On a block of kernel dimension $h_b$, the kernel and its $d$ resolvent images are independent and use all $(d+1)h_b$ coordinates. Hence the complement on that support is forced to be exactly the sum of those $d$ images, and the support must have at least $d+1$ distinct separating diagonal values (otherwise the resolvents and the constant are dependent). Conversely in the scalar construction one can take these blocks independently, with unequal $h_b$. For two centres use levels $1,2,3$, kernel columns $[I,I,I]^t$ and resolvents at $0,-1$. [Checks](fiftyone/planes.py) include block sizes $1,2,3$ together. They concern the equality decomposition, without a realization by the Walsh factors.

## Remaining ledger

| Signature | Status |
| --- | --- |
| $6$ or span five | Excluded in L |
| $1+5$ | Exact local conic test, at most two centres, second requires a cancelling pair. The opposite moments remain open. |
| $1+2+3$ | Span-two triple has at most one centre. Balanced nonzero contrasts subject to L. Unequal contrasts, zero contrast and the parallel branch remain. |
| $2+4$ | Separate even components, factor ranks constrained by XLIX. No singleton normalization supplied. |
| $2+2+2$ | Three pair equations, without a forced common normalization of the required dimension. |

The full rational interval stays **44–56**. Neither passing a conic test nor passing a weighted contrast test solves the full tensor equation.
