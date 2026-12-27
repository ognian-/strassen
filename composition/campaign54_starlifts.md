# Campaign LIV · Lifting a binary list with specified deletions

[Projection and notation](campaign54_projection.md) · [Integral classification at zero slack](campaign54_integral.md) · [Coefficient price at one unit](campaign54_exposure.md) · [Algorithm](fiftyfour/_editlift.py) · [Tests](../artifacts/campaign54/stars.json)

**Every binary list at $2(R+k)=7m$ lifts to an integer list with the same edited tensor and the same three factors modulo two for each individual product.** This includes all the linked configurations of the [projection theorem](campaign54_projection.md). The same holds for **both** rows of the [one-unit support table](campaign54_slack.md), including full erasures. The theorem supplies one lift. Other integer realizations can use different short directions, as in the [four-block example](campaign54_veronese.md).

## Six compatible seven-product lists

In the two short projective lines choose the same three integer vectors $e_0,e_1,u=(1,1)^\top$. Each binary full label $S$ specifies a permutation $x\mapsto S^\top Jx$ of the three reduced points. There is a unimodular lift preserving the chosen three lines. Indeed the images of two coordinate vectors can be chosen as a basis of two prescribed lines, with signs chosen to put their sum on the third. Multiply by $J^{-1}$ and transpose to obtain the short matrix. Normalize its first nonzero entry to one. In order of missing corners $00,01,10,11$, then the two permutation masks 6 and 9, the short matrices are
$$
 \begin{pmatrix}0&1\\1&1\end{pmatrix},
 \begin{pmatrix}1&0\\1&1\end{pmatrix},
 \begin{pmatrix}1&1\\0&1\end{pmatrix},
 \begin{pmatrix}1&1\\1&0\end{pmatrix},
 \begin{pmatrix}0&1\\-1&0\end{pmatrix},
 \begin{pmatrix}1&0\\0&-1\end{pmatrix}.
$$

Apply the [inverse construction](campaign54_veronese.md#the-parameters) on a single pair with all three directions. Each active determinant has magnitude one because every two of the chosen directions form a unimodular basis. At each row or column the two active directions form another unimodular basis, so the inverse construction is integral. Use the same short $xy^\top$ for every occurrence of the corresponding binary rank-one label. Now all fifteen short labels have consistent lifts across all pairs. This is what permits subsequent local basis changes to preserve the **integer** tensor. The [six calculations](fiftyfour/_editframes.py) reconstruct the arrays directly.

## Keeping the prescribed units

Use the paired space $V$, physical frame $X$, and the data $P,Q$ of [equation (1)](campaign54_projection.md#which-full-terms-can-carry-a-correction). Decompose each triple multiplicity space as in that proof, with its matched coordinates first. Take a basis of the spare space starting with $\operatorname{im}p$, then complete to $\ker q$, then to the whole space. These operations are allowed within a full-label group, so they leave the normalized grouped answer unchanged. No change of the physical edit coordinates is needed.

For a fixed unit label $e_r e_c^\top$ list the direct pair products in that group. Index the desired deletions of this type by columns of $A$ for inputs and rows of $B$ for outputs. On the matched pairs take an identity in both arrays. Insert the additional entries from $p,q$ at their indicated pairs using ordinary zeros and ones. The matched coordinates are disjoint from all additional entries, and the two extra supports are disjoint. Thus $BA=I$ over the integers. With $E$ the unused coordinate columns, the matrix
$$
                      [A,\ (I-AB)E]
$$
is unimodular. Adding back multiples of $A$ gives $[A,E]$, with an identity minor on the matched rows. Its inverse starts with $B$. Use the matrix on the input factors and its inverse transpose on the output factors. The prescribed terms now occur together.

On the contributing pairs the integer long bit vectors of these terms are still coordinate vectors up to sign, by the active-direction test. On the block axis write the resulting input columns as $K$ and output rows as $L$. In each matched pair $L_i K_i=1$ by the trace identity. Off the matched coordinates the incoming and outgoing contributions are disjoint **even across different labels** because the basis was adapted to $\operatorname{im}p\subseteq\ker q$ at every spare space. Hence $LK=I$ integrally. The matched positions in the $K$ columns form a diagonal matrix of signs. Using the remaining coordinate columns $E'$ now gives a unimodular physical frame
$$
                        X_0=[K,\ (I-KL)E'] .
$$
It sends each of the prescribed products to its actual physical unit under $W\mapsto W X_0$, $N\mapsto N X_0^{-\top}$. Delete them all.

## Returning to the original binary factors

The desired paired frame after the preliminary full-group change and the reduction of $X_0$ have identical first columns and identical first inverse rows. Their relative change is identity on edits and an arbitrary binary basis on the intact blocks. Lift that basis to a unimodular matrix by row additions and exchanges. Applying this last change restores all binary grouped matrices.

Every minimal decomposition of one binary group is obtained from any other by an invertible matrix on the output columns and the inverse transpose on the input columns. Solve for that matrix using the original ordered factors. Lift it by the same elementary operations and apply it inside the corresponding signed group. Primitivity and the absence of scalars other than one over the binary field ensure termwise agreement. Check the original coefficient array, with its zero cells, in unbounded integer arithmetic.

For the other one-unit case, first lift the core after splitting off the [isolated entry](campaign54_projection.md#one-isolated-entry). Append the actual singleton, then do the final local factor lift on the **combined** group. A fully erased block is restored by zero padding. The unused long coordinates of the isolated block also stay zero.

## Reconstruction checks

The [stress test](fiftyfour/stars.py) also uses the converse to projection. Given only the six full-label groups on the intact rectangle, reconstruct integer factors. Compare with the original binary grouped matrices by solving for the relative change on each edit type. Require the exact identity on the intact blocks, every cross entry of the relative basis to vanish, and all grouped matrices to agree after the indicated change.

* The 224 four-block representatives up to intact permutations all returned the exact full binary grouping without needing an edit change. Their individual lifts by the unspecialized algorithm had heights $1,2,3,5,6$ with respective counts $136,50,28,4,6$. Direct optimization [reduces every height to at most two](campaign54_exposure.md).
* All four choices of incoming and outgoing links for each of the four edit types had scalar commutant, both before projection and from the six restricted groups. In the repeated-type examples the two distinct 26-product diagrams have commutant dimensions three and two. The [archive](../artifacts/campaign54/stars.json) includes the complete pairs of arrays.
* Six larger configurations, each scrambled eight times on the edited type spaces, intact space, product order and local groups, cover 26 through 125 products. The largest uses eight edits on 38 blocks. It returned an individual lift of height 138,698 in one test. Large coefficients can arise in elementary elimination even when a height-one representative existed before scrambling. These are construction costs.
* The isolated case uses every ordered corner assignment through three edits and all four surviving corners, 340 tests with mixed bases. At the first check on a larger integer example, direct conversion of signed Python objects to unsigned bytes overflowed. The binary commutant check now reduces modulo two before narrowing. The exact coefficient test keeps integer arithmetic throughout.
