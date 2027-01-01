# Eleven rational outputs from a conjugate pair

[Forecast](sixtyone/calibrations.md#before-varying-the-two-physical-masks-and-the-missing-matrix-list) · [Calculations](sixtyone/calibrationsconjugates.py) · [All nonzero addresses and support tests](../artifacts/campaign61/calibrationsconjugates.json) · [Checks](../test_composition61_calibrationsgold.py)

Keep either half of the [golden pentagon](campaign59_pentagon.md) fixed on one block and its conjugate on the other. The [previous bounds](campaign60_batchreturn.md#two-copies-with-a-rational-opposite-side) for the largest rational output on the missing half improve to
$$
                         \boxed{11\le N_{\max}\le 30.}
$$
The eleven come from disjoint scalar answers, each confined to one of four rectangles. This is **optimal** with that confinement and cyclic symmetry on the outer square as specified below. Without these restrictions we give a new necessary condition at 30. Both known halves stay over the golden field. This study concerns a different operation from making all four sites rational.

## A five-cycle determines both cross readings

Write $M=PH$ as in LX, and $\bar M$ for field conjugation. A scalar drawing $C$ has value $h$ if
$$
              \sum_{i,j} M_i\otimes\bar M_j\, C_{ij}
                      =h\,I_7\otimes I_7.
$$
Disjoint drawings with nonzero rational values give one diagonal output each by dividing their rational coefficients by the corresponding values. The matrix assigned to each address then has rank at most one. Zero addresses may be left blank.

Let $V$ be the opposite five vertices in cyclic order, $W$ the remaining eleven positions. Split $W$ into $0$ and five pairs $(A_i,B_i)$. Here are the orders for the two choices of known side, starting from the rows in the first case.

| Known | $V$ | $A$ | $B$ | $r$ |
|---|---|---|---|---|
| Rows | 8,7,9,4,2 |1,3,5,11,12|6,10,13,15,14|$\varphi-1$|
| Columns |9,11,6,5,1|7,10,12,14,15|2,3,13,8,4|$-\varphi$|

The change of step around the second pentagon matters. Modulo the identity $M_{A_i}=r M_{B_i}$, the five $M_{B_i}$ are independent there, and $\sum M_V$ is scalar. Also $\sum M=0$. On $V$ put $L$ equal to the adjacency matrix of the five-cycle. Then modulo the identity $M_V L=\bar r M_V$. These are exact checks on the two known lists. Both ratios satisfy $r+\bar r=r\bar r=-1$.

In the notation of LX contract by the vertex indicator on either side. Its Walsh weights $b$ are 5 at 0, $-3$ on $A$ and 1 on $B,V$. The resulting rational sums are
$$
       \sum_j b_j C_{ij}=Z-h\,1_V(i)/5,\qquad
       \sum_i b_i C_{ij}=Z'-h\,1_V(j)/5.
$$
This uses the joint rank fifteen over the rationals from LX. In particular a drawing on $V\times W$ with $h=5$ has column sums one on $W$ and weighted row sums $-1$ on $V$.

Call its columns $p,a_i,d_i$ in the order $0,A_i,B_i$. Project the second factor modulo its identity. The projected column at 0 equals the negative sum on the other ten since the sum on $V$ is scalar. Independence of the five classes implies
$$
                 M_V\big(\bar r(a_i-p)+(d_i-p)\big)=0 .
$$
All differences have sum zero. Use the adjacency identity modulo $I_7$ on the differences. The centered rational and irrational row parts of $M_V$ stacked together have rank four by the finite check. Their joint kernel on five rational coordinates is exactly the constants. The resulting zero-sum rational difference must therefore vanish. Consequently
$$
            d_i=(I+L)p-La_i,\qquad
            \sum_i a_i=(3I+L)p .
$$
The second equality follows from the weighted row sums and $(3I+L)^2=10I+5L+J$ with $J$ all ones and $\sum p=1$.

The following two choices give disjoint drawings. Each displayed column after $p$ is the list of the corresponding five $a_i$, with $e_j$ indexed from zero. The $d_i$ follow from the two formulas above.

| $p$ | $a_0$ | $a_1$ | $a_2$ | $a_3$ | $a_4$ |
|---|---|---|---|---|---|
| $e_0$ |$e_0+e_1-e_3$|$e_0$|$e_3$|$-e_1+e_3+e_4$|$e_0+e_1-e_3$|
| $e_2$ |$e_4$|$e_3$|$e_1+e_2-e_4$|$e_2$|$e_2$|

Their values are checked by multiplying the **original** matrices in the basis $1,\varphi$. Transpose gives two more on $W\times V$, since a scalar answer is rational.

### Why there cannot be three

Three disjoint drawings on $V\times W$ would give disjoint nonempty support triples for the three $p$'s. Up to rotation, reversal and reordering there are eleven such triples on five positions. The first $p$ can always be taken as $e_0$. For just **one** index $i$ test supports of size at most three for $a_i,d_i$ on each drawing, requiring disjointness on the three copies of $a_i$ and separately of $d_i$. The equations are
$$
           (I+L)p-La_i-d_i=0,\qquad \sum p=\sum a_i=1.
$$
The first drawing's exact support masks for $(a_i,d_i)$ are among
$$
               (1,1),(11,16),(4,25),(16,26),(25,28)
$$
in low-bit order. The corresponding $a_i$ are
$$
            e_0,\ e_0+e_1-e_3,\ e_2,\ e_4,\ e_0-e_3+e_4.
$$
In each case the sum of coordinates 1 and 3 is nonpositive. This contradicts the required sum of **one** on $(3I+L)e_0$. In particular allowing a different choice at every pair does not help.

For the finite test use the seven equations restricted to the indicated columns. Test consistency and whether each designated entry can be nonzero. These are ranks with the right side included and pivots checked against free variables. A finite union of proper affine subspaces cannot fill a rational solution space. Every column including the right side has Euclidean norm at most two, so all minors have absolute value at most $2^7$. Elimination modulo 131 therefore makes exact rank decisions about these particular systems. The residue field here merely verifies ranks.

## Two drawings on the last square

On $V\times V$ the five cyclic matchings from LX give five disjoint answers of value $-5$ with coefficient one. This is optimal since each scalar answer must meet every one of the five rows by the weighted sum formula.

On $W\times W$ the following two drawings have value **50**. Unlisted entries are zero. A diagonal between two groups means equal pair index even on an $A,B$ rectangle.

| Positions | First | Second |
|---|---:|---:|
| $0,0$ |0|−4|
| $0,A$ and transpose |0|−2|
| $0,B$ and transpose |2|0|
| $A,A$ diagonal |−2|0|
| $A,A$ elsewhere |0|−2|
| $A,B$ diagonal and transpose |0|−4|
| $A,B$ elsewhere and transpose |1|0|
| $B,B$ diagonal |0|−2|
| $B,B$ elsewhere |3|0|

Together the eleven drawings occupy 222 of the 256 positions. All scalar denominators can be cleared by a single factor of 50. For an upper control on the last square require each drawing there invariant under increasing both pair indices by one, keeping address 0 fixed. Suppose three disjoint such drawings give value 25 each. Weighted sums are 5 on each row and column in $W$. Every drawing must occupy exactly one of the three possible groups in row 0, and likewise in column 0. Write
$$
 x=C_{00},\quad p=C_{A_i,0},\quad q=C_{B_i,0},\quad
 p'=C_{0,A_j},\quad q'=C_{0,B_j}.
$$
Each of $(x,p,q)$ and $(x,p',q')$ has just one nonzero entry and $x-3p+q=x-3p'+q'=1$.

At any pair of indices $i,j$ write the four entries as $a,b,c,d$ in $AA,AB,BA,BB$ order. Projecting each side modulo its identity onto the corresponding pair direction gives
$$
     2d-2a-b-c=2,\qquad b-c=p-q+q'-p' .
$$
Indeed subtract the row and column at zero and add back $x$, then contract by $(r,1)$ and $(\bar r,1)$. The right side in the second equation is $0$ or $\pm2/3$. Every drawing needs a position. A drawing with nonzero difference would need at least two, since a singleton off the diagonal would give difference $\pm2$. Any mismatch of assignments in the row and column at zero occurs twice, needing five positions. Hence $b=c$. Three disjoint answers on the four slots must use the two diagonal singletons and the off-diagonal pair. Every nonzero entry there is then $1$ or $-1$. In the drawing with $p=-1/3$, a weighted $A$ row would have to sum to 5 starting with $-5/3$ and adding integers. This proves impossibility. The cyclic hypothesis enters the first row and column argument.

## A necessary shape at the other end

Return to arbitrary rational rank-at-most-one matrix answers, scaled to value five, so the two weighted row sums are $Z$ and $Z-I_N$. Put $r=\operatorname{rk} Z$. The [earlier bound](campaign60_batchreturn.md#two-copies-with-a-rational-opposite-side) gives $2N\le196-9r$ and $N-16\le r$. At $N=30$ the only options are $r=14,15$.

In the second case project the outputs on the left modulo $\operatorname{im}Z$, and restrict inputs on the right to $\ker Z$. Every term on a $W$ row now vanishes. Indeed its two factor spans contain the corresponding spaces of $Z$ and their excess dimensions sum to at most $16-r=1$, so at least one side is exact on every row. The difference of two column totals of different types survives with rank at least 14. The kernel of $Z$ has dimension fifteen, while $\operatorname{im}Z$ contains the at least fourteen-dimensional kernel of $Z-I_N$, disjoint from $\ker Z$. At most one dimension is lost. But only two sets of five $V$ terms can contribute, a contradiction.

Thus both $Z,Z'$ have rank fourteen at 30, and each is a projection by the dimension of its two eigenspaces. Every $V$ row and column is a resolution of the complementary rank-sixteen projection by sixteen weighted rank-one matrices. Negating the weighted terms gives sixteen pairwise orthogonal idempotents, by restricting to the image and using dual bases. Orthogonality here means zero composition, with no chosen metric. This is a stringent return test on any proposed joint completion. We have no exclusion of that last case.

**Next test.** On the last square allow unequal weights at the origin's five outgoing $A$ and $B$ positions. Return that loss of a common coefficient to the cross rectangles with both cyclic orders held fixed. This tests where allowing shared addresses can first improve the eleven-coordinate construction. The same-embedding impossibility in LX still applies. The conjugate order here is essential.
