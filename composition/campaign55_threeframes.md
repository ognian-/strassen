# LV · Do three pairs split simultaneously?

[Question](campaign55_plan.md#two-questions-at-the-original-arithmetic-boundary) · [LIV inverse construction](campaign54_veronese.md) · [Two-pair classification](campaign54_involutions.md)

### Before checking candidate three-pair frames

I expect that a common invariant summand need not have an invariant complement, even if each compressed pair problem is optimal. Test a one-way star and a cyclic arrangement of three mixed labels on the same pair selectors. Count projected products before and after fresh grouping, compute the commutants, and check every physical cell. The cyclic trial is motivated by cancellation of successive mixed coefficients at different projective directions. Test for lost optimality before invoking the two-pair theorem. Use a split diagonal control and reductions with the same full terms.

## Simultaneous splitting and its limits

**Over any field and in any number of canonical pairs, pairwise grouped splitting implies simultaneous grouped splitting.** The splittings need not be supplied in compatible bases. Merely having optimal two-pair restrictions fails on six blocks. A rational example has a proper invariant subspace with no invariant complement, and a second example with the same three full labels has no proper nonzero invariant subspace. By contrast all normalized binary three-pair lists with distinct full labels split, with an exact physical price and height-one integral routes below.

[Panel](fiftyfive/threeframes.py) · [Factors and bills](../artifacts/campaign55/threeframes.json) · [Independent reassembly](../test_composition55_threeframes.py) · [LIV exactness argument](campaign54_pencil.md)

### What counts as a restriction?

At $7a$ products on $2a$ blocks normalize the full terms using their actual dual pairs. For each short projective label $s$ collect the physical matrix $G_s=\sum w_i n_i^\top$ after absorbing scalings. Each gives a family of block-space operators indexed by the two long bits. Splitting means simultaneous direct sum for these operators into two-dimensional pairs. Projecting to a set $I$ of normalized pairs means restricting **both** long sides. It always computes the smaller tensor exactly. With fresh factorization in each group its length is $\sum_s\operatorname{rk}G_s[I,I]$. Raw surviving products can cost more.

Here is a test with no refactorization. In the crossed identity of LIV sum the projectors within each label, obtaining $P_s$. Write $E$ for the projection on the chosen pairs, including the two bits. **Optimality after regrouping** is equivalent to
$$
          EP_s(1-E)P_tE=0\qquad\text{for all }s,t .
$$
Indeed, the compressed matrices sum to identity on the retained space. They are complementary idempotents precisely under this test. Equivalently their ranks sum to the dimension $8|I|$ by independence of images. The individual ranks are $\operatorname{rk}(s)\operatorname{rk}G_s[I,I]$ by rearranging rows and columns. The invertible labels contribute $|I|$ extra ranks since their full terms occupy disjoint canonical pairs. This proves the equivalence. In particular checking a return through one discarded pair can falsify optimality on the rest.

### Equal full labels always split

Here is a deduction extending the [two-pair result](campaign54_involutions.md#the-split-cases). Suppose every full label is the same. In the [quadratic frames](campaign54_veronese.md#the-parameters) normalize the exceptional map to the identity and absorb the scalings. Write $V$ for the multiplicity space, $A_x\subset V^*,C_y\subset V$ with dimensions $d_x,e_y$, using zero spaces at absent points. Write $Y(y)$ for the quadratic column on the second line. Thus
$$
                 F^3\otimes V=\bigoplus_y Y(y)\otimes C_y.
$$
For fixed $x$, quotient the second factor by $A_x^\perp$. The sum of projected dimensions is at least $3d_x$. Omitting $y=x$ gives **exactly** $2d_x$ because the other dimensions are the ranks in that row of the inverse construction, and all row lower bounds are attained. Hence $A_x,C_x$ pair with full rank $d_x$. By symmetry $e_x=d_x$, and all the projected summands are independent.

Consequently every direct-sum projection $\pi_y$ in the display preserves every $F^3\otimes A_x^\perp$. For a functional $h$ with $h(Y(y))=1$, the map
$$
          v\mapsto(h\otimes1)\pi_y(Y(y)\otimes v)
$$
projects onto $C_y$, preserves all $A_x^\perp$, and has kernel $A_y^\perp$ by the full pairing. Call it $D_y$. Applying the argument on the dual side gives exactly $D_y^\top$ since image and kernel prescribe the projection. Thus $D_y$ preserves all $C_x$ too. These projections commute. Split them simultaneously by successively taking images and kernels. In each resulting line of a joint eigenbasis the quadratic frame supplies exactly three directions and their duals. The inverse formula separates across those lines. This proves the claim without any restriction on multiplicities or characteristic.

### From pairs to the whole list

Each full label supplies, among the block operators, the full two-by-two matrix algebra acting identically on all pairs with that label and zero elsewhere. Its identity is therefore a selector for that entire multiplicity space. In any split into two-dimensional summands, each summand belongs to exactly one label, since a nonzero module for a full matrix algebra of order two has dimension at least two.

Suppose every canonical two-pair restriction splits. On two distinct labels the preceding observation forces their original coordinate summands, hence every cross entry between those labels vanishes. The full problem now separates by label. The sum of minimum product counts over these parts is already $7a$, so every part attains equality. Apply the equal-label proof to every part. In this direction even the pair tests *within* a repeated label were unnecessary. The converse for arbitrary coordinates would need care. A global change within a repeated label can make coordinate restrictions differ from the actual splitting summands.

For distinct labels draw $j\to i$ when a grouped operator has a nonzero $(i,j)$ block. Invariant spaces are exactly the sums of pair spaces closed under all arrows. A simultaneous complementary split must also be closed under reversed arrows. Local basis moves among equal short labels keep these operators fixed. A common block change conjugates them together. Consequently neither kind of move, nor any interleaving, can undo a genuine grouped coupling.

### A star, a broken cycle and a completed cycle

Take indices modulo three. In the affine convention $(x,1)$ let $x=(1,2,3)$, $y_i=6/x_{i-1}$, $\alpha_i=y_i/x_i$, and $R_i=\operatorname{diag}(1,\alpha_i)$. Thus the three full matrices have second entries $2,3,1$. Use the full multiplicity space at zero and infinity on both sides, rotating the second line by $J$. At the remaining $x_i,y_i$ take column $i$ of matrices $A,C$ initially identity. For a selected link $(i,j)$ put
$$
 A_{ji}=1+[i=2],\qquad C_{ij}=-A_{ji}
             \frac{y_j-\alpha_jx_i}{y_j-\alpha_ix_i}.
$$
The mixed entry at $(x_i,y_j)$ uses the diagonal table $y_j-\alpha_k x_i$ up to an overall sign. The linear terms cancel by construction. For successive cyclic links $(i,j),(j,k)$ the extra term vanishes since $\alpha_j x_i=y_k$. This last relation is why the *reciprocal* predecessor schedule matters. In all five trials the two matrices are invertible. This gives both quadratic frames by removing the common points. The mixed table vanishes, leaving two rank-three blocks and twelve rank-one blocks, as required. The panel inverts the actual order-18 matrix, reconstructs the $21$ products, and checks all 576 entries. The archived order is short, output, input.

| Links | Nonzero off-diagonal operator blocks $(i,j)$ | One-pair grouped lengths | Two-pair grouped lengths in order 01, 02, 12 |
|---|---|---|---|
| none | none | 7,7,7 | 14,14,14 |
| 01 | 01 | 7,7,7 | 14,14,14 |
| 01,02 | 01,02 | 7,7,7 | 14,14,14 |
| 01,12 | 01,02,12 | 7,7,7 | 14,20,14 |
| 01,12,20 | all six | 13,13,13 | 20,20,20 |

Pair 0 in the star is invariant with no invariant complement. The star admits no nontrivial complementary split despite every compression being optimal. The completed cycle has no proper invariant sum and generates the full matrix algebra by multiplying through the individual pair units. In this case each one-pair restriction actually retains 15 raw terms before regrouping. The table gives examples, leaving open which other graphs can occur under simultaneous optimality.

## The exact binary price on six blocks

Use all twenty unordered triples of **distinct** normalized binary full labels. There are just three directions on either projective line, so every quadratic frame space is full. For each rank-one short label the nonzero columns come from separate pairs. They form dual bases on their support. Choose any minimal factorization by an invertible binary column change $P$ on the outputs and its inverse on the input rows. Sort columns to forget term order. The three possible multiplicities $1,2,3$ have $1,3,28$ choices. Two full-label triples yield $3^9$ lists each, eighteen yield $3^5\cdot28^2$ each. These **3,468,582** lists keep physical bit names and one fixed order of the full labels.

Use the [LIV ordinary writes](campaign54_writes.md#operations-and-final-conditions) with all six block addresses available for common additions. Local additions act within one label. A free split into individual products on pairs requires each label to return to its axes in the current normalized frame because the three invertible labels are distinct. Charge every changed scalar and allow last permutations for free.

**The least price equals the sum of the independent minimum local bills.** It ranges from zero to 55. In fact *every* common addition costs extra, even allowing local preparation and any common prefix length. At frame $X$ compute local distances $d_X$ to the axes by exact shortest paths for each label. For a move to $Y$ with local toll $c$, the largest advantage with no later common move is
$$
                \sum_{\text{labels}}\max_p\{d_X(p)-c(p)-d_Y(p)\}.
$$
Start this test at the identity frame. Over all choices the maximum is $-10$. A preceding stretch of local operations cannot help by the triangle inequality. If a second common move is allowed, replace $d_Y$ by a lower bound using one write for each nonzero bit-row of each source, preserved as a nonzero row in every frame. This undercharges all later local work even when frames change. Add the least possible second common toll at $Y$, minimizing over its direction and over every local state independently. The largest remaining advantage is $-1$. Any further common tolls are nonnegative. This handles arbitrarily interleaved ordinary moves. Selective moves on a subset of groups are outside this price.

**Each price also has an integral height-one lift and path.** Lift each permuting map $R_iJ$ on the binary directions to a unimodular map permuting the three rational lines $e_0,e_1,e_0+e_1$ by choosing signs on its columns. Use the integral inverse construction of LIV. Its pair factors here have height one. Along a local operation add or subtract one column of $P$ and apply the inverse change to $P^{-1}$. Starting from identity, follow only moves increasing the binary distance by exactly the write price and staying ternary on both matrices. The check reaches every sorted binary basis at each label. Disjoint supports of the unmixed pair terms make the lifted factors ternary and keep each toll exact. Reverse these paths for the required split. Reduction gives the lower bound against cheaper integral routes of the same kinds. This specifies one lift per binary endpoint. A prescribed signed lift or a different common starting frame is a separate problem.

The [tests](../test_composition55_threeframes.py) recover restriction ranks directly from the archived factors and execute the longest lifted programs in two different multiplicity patterns. The common projection test gives a reverse check on every restriction, including failures. A useful next test is to start in a non-normalized physical frame, where the relaxed second-toll argument may cease to exclude common moves.
