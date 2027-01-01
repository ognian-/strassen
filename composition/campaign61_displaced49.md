# Replacing the 21 representatives halves a one-loss price

[Commitments](sixtyone/displaced.md) · [Earlier polarizations](campaign60_calibrationspolar.md) · [Integer products and exact decoder](sixtyone/displaced49.py) · [Receipts](../artifacts/campaign61/displaced49.json) · [Independent Cartesian checks](../test_composition61_displaced49.py)

On the installed recursive 49 keep the 21 additions of any of the [five physical banks](campaign59_polar.md). The resulting 70 products already give all 16 ordinary outputs and twelve independent combinations of the inner quarter-turn outputs. How much does it cost to **keep these same 28 readings after the loss of any one product**, including an old one?

* For each of the five banks, exactly **four** new scalar products of linear forms suffice and are necessary.
* On the second bank, changing the three inner representatives of the 21 reduces the exact price to **two**, preserving even the entire 70-dimensional span. Signed unit coefficients cannot attain this lower price.
* A thirteenth independent inserted reading costs **two** beyond the 70 when no product is lost. For all six banks, **six** additions buy a specified thirteenth together with all 28 earlier answers after any one loss. In four of those six products **both** operands mix the recursive levels. Keeping their natural scales, the mixed versions strictly reduce worst-case readout gain on all six banks. They also raise the least integer multiplier in every case.

All purchases precede the loss. Only the location of that loss is disclosed. These are simultaneous responses. No universal fee for the six-product list or gain cap of 100 follows. The [23–28 additional product interval](campaign59_cross.md) for all sixteen inserted outputs, with an unrestricted initial redesign, remains separate.

## A rank rule for protecting an installed basis

Take independent bilinear forms $B_1,\ldots,B_N$, each used by at least one demanded answer. Allow new real rank-one matrices of any scale and exact linear readout. The minimum number of additions preserving every answer after any one known erasure is
$$
      \min_{c_1\cdots c_N\ne0}\operatorname{rank}\sum_i c_iB_i.
$$
Indeed, for each lost $B_i$ subtract the old expression of a demand using it from a repaired expression. A combination of the new purchases then lies in the old span with a nonzero coefficient at $i$. A generic linear combination of these witnesses works at every position simultaneously, since a finite union of proper linear subspaces cannot cover a real vector space. Its matrix rank costs at most the number of additions. Conversely, decompose one minimizer into rank-one matrices and buy them. Their sum recovers any one lost old product. Loss of a new one leaves the old answers intact. The proof works over every infinite field and does not price coefficient height.

For our 70 each of the 49 original positions occurs in an ordinary output. Each of the 21 additions occurs in a marked output. This follows also from the explicit decoders below. A priori the protecting combination could have been needed only on a subspace of the answers. The argument shows why the individual physical addresses still determine the price.

## The six-cycle in the actual seven

Index the installed slots from zero, write $M_i=U_iV_i^T$ and use the bases $U_0,U_1,U_2,U_4$ and $V_0,V_1,V_3,V_5$. A combination with coefficients $p,a,b,c,d,e,f$ has matrix
$$
 \begin{pmatrix}
 p-f&0&c-f&-e\\
 0&a&0&e\\
 -b&0&-c&b\\
 d+f&-d&f&0
 \end{pmatrix}.
$$
The last three rows and columns form a six-cycle in the support. Write $M$ for the span of the seven, $W$ for ordinary multiplication and $J$ for inner quarter-turn multiplication, with $K=M+J$. The 70 span $M\otimes H$ with $H$ a ten-dimensional subspace of $K$. Thus the letters in the matrix can themselves be four-by-four matrices of inner forms. A protecting combination requires **all ten** entries in the installed basis of each letter to be nonzero.

For each of the five fixed interiors no such letter has rank one. Use the [classification modulo $M$](campaign59_filters.md#the-two-lists). All rank-one products in $K$ either project to zero, to one of the three isolated directions $B,C,D$, or into the plane of $I,J$ in the inner weight coordinates. For the first bank the surviving directions lie in the $B,C$ plane or along $D$, and its first two extra weights span that plane. In the second the first two weights span the $I,J$ plane, the third is along $B$, and the remaining $C$ lies in the span of $B$ and the **first** weight. In the third the first two again span $I,J$ and the only other possibility is $D$. In each remaining bank the plane meets the allowed weights along just the first weight, leaving two singletons. Consequently at least one of the three physical extra coefficients vanishes on each rank-one product. The triangular corner on rows and columns one and two now gives rank at least $\operatorname{rank}a+\operatorname{rank}c\ge4$ over the reals.

For the matching upper bound write $O(u,v)$ for the ordinary outer answer $u^T ABv$ and $F(s,u,v)=u^TA(sI+J)Bv$ for an inner answer. Use $O=O((1,1),(1,2))$ throughout. Its coefficients in the seven are $(3,-1,4,2,1,2,1)$. In the five cases take the following $F$.

| Missing weight functional in row order | $s$ | $u$ | $v$ |
|---|---:|---|---|
|$(1,0,0,1)$|0|$(1,-2)$|$(2,1)$|
|$(1,0,0,-1)$|0|$(1,-2)$|$(2,-1)$|
|$(0,1,1,0)$|−2|$(0,1)$|$(0,1)$|
|$(1,1,0,2)$|0|$(1,0)$|$(1,-1)$|
|$(2,0,1,1)$|0|$(1,-2)$|$(1,0)$|

Every $F$ has all ten coefficients nonzero in its own $H$. The calculation supplies those ten rational numbers in `inner` and verifies the 256 entries of the resulting relation. Each $O\otimes F$ has rank four, proving equality.

## Same span at half price

Use the second bank. In [the phase convention](fiftynine/polar.py), let $P_j(x)$ be the product at original slot $j$ and phase $(x,1)$. Install $P_0(1),P_0(2),P_1(-2)$ on each outer slot. Their three images span the same allowed plane-plus-line as before. In this basis, including the old seven first, $P_2(-2)$ has coordinates
$$
                 (3,-3,3,4,-4,1,1,2,-1,1).
$$
Thus $O\otimes P_2(-2)$ is a rank-two protecting combination. The triangular corner still forces two.

There is a converse. For any independent ten inner products spanning $H\subset K$ the two-purchase price is possible only if $H$ has a rank-one product using all ten.

1. For a scalar matrix of the displayed six-cycle form with all seven coefficients nonzero and rank two, eliminate in rows one and two. The other rows must be their linear combinations, giving
$$p=e+f,\quad c-f=ec/b,\quad d+f=fb/c,\quad de/a=-fb/c.$$
Consequently these are exactly the seven coefficients of the ordinary output weight
$\left(\begin{smallmatrix} f&b-e\\c-f&e\end{smallmatrix}\right)$, whose determinant is zero. In particular every such matrix belongs to $W$.
2. Contract the inner input on each side of a full-support rank-two tensor with arbitrary vectors. On a dense open set all seven scalar coefficients are nonzero. The triangular corner forces rank two. Hence every such contraction is in $W$, and by linearity so is the outer part of the tensor. In ordinary coordinates it consists of two identical diagonal copies of the output weight block matrix $C$ with inner entries. This forces $\operatorname{rank} C=1$, so $C_{ij}=u_i v_j^T$ for inner vectors $u_i,v_j$.
3. Every product between the two spans of those vectors is in $K$. Its rank-one locus contains no projective line, since it is contained in the four nondegenerate phase conics of the same classification. Indeed varying $[x:y]$ varies both factors injectively on each conic. Both spans must therefore have dimension one. The tensor is a rank-one-weight ordinary output tensored with a single inner product. That inner product has all ten coefficients nonzero.

In particular no solution with two added products can have both linear forms of each purchase signed in $\{0,\pm1\}$, even allowing one free rescaling per factor. In a rank-two decomposition every left factor belongs to the two-dimensional column space of this tensor, hence has a fixed outer output-row ratio. Likewise every right factor has a fixed output-column ratio. All four entries of the outer weight must be nonzero, since $e,f$ are nonzero and the weight has rank one. Signed factors would force the two ratios to be $\pm1$. Nonzero $a,d$ require the column ratio $-1$ and nonzero $b,c$ the row ratio $1$. Then $p=0$, a contradiction.


## A thirteenth answer in two purchases

The installed space is $M\otimes H$ and all targets are in $M\otimes K$. A single useful product would itself belong to $M\otimes K$. Its contractions on inner vectors therefore give rank-one outer matrices in $M$. The only such projective matrices are the seven installed directions. To check this, the 21 vectors
$$
          (U_i\wedge U_j)\otimes(V_i\wedge V_j),\qquad i<j,
$$
are independent by rational elimination. In a rank-one combination the second exterior power vanishes, forcing every pairwise product of coefficients to vanish. Consequently a single useful product must lie on one fixed outer slot, by varying the inner contractions on the two sides independently. Its image modulo $M\otimes H$ cannot be a nonzero ordinary output because every such outer matrix has rank at least two.

Two suffice. Pick an inner rank-one $g$ in $K$ with weight $z$ outside the installed hyperplane. The two products of $O\otimes g$ give $O\otimes J(z)$ after ordinary corrections, where $J(z)$ means the inner turn output with weight $z$. Even signed purchases suffice here by taking an outer matrix unit as weight and the additional $g$ from the receipts. All six chosen $g$ have signed factors. Only the nondamaged experiment uses that alternative outer weight.

## Protecting the thirteenth too

Return to $O$ as before. Choose $g=P_j(x)$ and $F=F(s,u,v)$ as follows.

| Bank | $j,x$ | $s$ | $u$ | $v$ | Peak after one loss, mixed / separated | Least common multiplier, mixed / separated |
|---|---|---:|---|---|---:|---:|
|1|0,1|−2|$(0,1)$|$(1,1)$|290 / 296|96 / 48|
|2|5,1|−2|$(0,1)$|$(1,1)$|294 / 300|96 / 48|
|3|1,0|0|$(1,-2)$|$(0,1)$|320 / 326|96 / 24|
|4|0,0|0|$(2,-1)$|$(1,-1)$|3126 / 3162|576 / 288|
|5|0,−1|1|$(2,1)$|$(1,0)$|2988 / 3024|2880 / 1440|
|Changed 2|5,1|0|$(1,-2)$|$(0,1)$|655 / 664|288 / 72|

Write $DF=\sum_{i=0}^9 A_i H_i+A_{10}g$ with every coefficient nonzero. For the first bank, $D=2$ and $A=(-2,2,-4,-2,-2,-2,2,2,-1,-1,-1)$. The verifier gives the five others. Thus the four products of $O\otimes F$ and the two of $O\otimes g$ give a relation involving all 76 addresses. This works over the rationals. A further operation makes the levels interact. On the four products of $O\otimes F$, apply the same matrix
$$
 R=\begin{pmatrix}
 -1&1&1&1\\
 -1&-1&1&-1\\
 -1&1&-1&-1\\
 -1&-1&-1&1
 \end{pmatrix}
$$
to the four left and the four right forms before multiplying. The sum is multiplied by four. Each row, reshaped as a two-by-two matrix, is invertible. Hence on **each** of those four purchases both new operands have rank two between the levels. Changing the first column of $R$ back to $+1$ preserves orthogonality but makes each reshaped row rank one. This is a direct control on the relation between the two kinds of rank.

Price the ordinary entries, the four outer entries at each of the three original inner weights **as installed**, and $O$ at the extra inner weight of $g$. They are independent on the respective old or inserted slots. The 76 products have rank 75 in each version. The sole relation $p$ has no zero coefficient. For a required readout with original coefficient vector $d$, losing product $j$ forces the unique coefficient vector
$$
                   d-\frac{d_j}{p_j}p.
$$
The reported peak is the maximum sum of absolute coefficients over all 29 rows and every possible erased position. The least positive integer multiplying all demands to give integral readouts is exactly the least common multiple of the reduced denominators. In particular these are exact bills for specified physical lists. They depend on the scales. All old forms are fixed, all new factors have integer entries of absolute value at most six, and the sums mix only over newly purchased products. These gains would **fail** a uniform 100 cap. Dividing a requested row by an arbitrary large scalar to reduce the gain would change the experiment.

The robust price including the thirteenth is in $[4,6]$ for the five fixed banks, by the protection theorem, and in $[3,6]$ for the replacement, by deleting a new purchase. Closing those intervals requires simultaneous restrictions on two combinations of the same extra products. The bounds on protecting twelve concern those **same twelve** after loss. A promise allowing the buyer to exchange one of the twelve for a different inserted answer after the loss is weaker.

**Return.** The proof suggests changing just the representatives at the [seven-product galleries](campaign60_broken.md) without disturbing their clean span, then asking for low-rank combinations with no zero physical coefficients. In reverse keep the recursive responses fixed and require a common parity with bounded coefficient ratios before changing scales. The displayed mixed and unmixed lists have identical rank, opposite price changes for gains and integer readout, and supply concrete controls for that test.
