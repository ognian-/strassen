# LXII · A withheld grade and a lost turn

[Prediction](campaign62_pivotforecast.md) · [Installed recursion](campaign61_spinortiming.md#why-the-first-observation-changes-the-placement-bill) · [Integer turns](campaign61_pivotnormal.md)

## Reading a bank before knowing which grade survived

The 392 scalar addresses per placement and grade use the original 49 products on eight outer block triples. Their two graded words are $(M,M^\top)$ and $(-M,M^\top)$, with orientation $d$ multiplying the first operand. A placement must be one of the 21 allowed marked frame changes. A prepared bank is **one placement at one grade**. In the first three contracts one whole grade disappears before any reading for the duration of a run. At a live routing port one buys the scalar at the requested placement and address on the surviving grade. Where its sign $g$ is hidden, the first opportunity to buy that bit is after the first observation. All costs are worst case.

| Loss contract | Prepared | Visited | Scalar attempts | Other payment |
|---|---:|---:|---:|---|
| Disclosed before preparing | 3 | 2 | 4 | none |
| Live port, initially hidden | 6 | 2 | 4 | one grade bit |
| Named bank required on the first attempt | 6 | 3 | 5 | first attempt reveals survival |
| Either grade can fail anew every attempt, support decisions | 6 | 4 | 5 | one late grade bit |

The [machine check](sixtytwo/pivotgrade.py) rebuilds the recursion, conjugates all three arrays, checks the identity output for the 21 positive pairs, and records the operand heights. Across all frames the largest absolute coefficients of the three arrays are one. The two evaluated linear factors reach two, their products four. Multiplying by $dg$ gives the other runs. [Physical paths](../artifacts/campaign62/pivotgrade.json) include both orientations, each persistent failure and all 21 pairs.

For persistent loss use the previous depth-four adaptive reader unchanged on the **combined** orientation $dg$. The grade bit can be delivered even at the end. Without it $(d,g)$ and $(-d,-g)$ agree at every address. Each possible surviving grade must have three available placements by the LXI obstruction. One visited placement for the entire run would force a common first placement to identify everything, impossible even without the grade loss. Three readings have at most 27 leaves for 42 alternatives even with the grade disclosed. At a compulsory named bank, a first blank consumes one visit and attempt and reveals only the missing grade. The same lower bounds apply to the live continuation. If the first attempt succeeds, read the initial question of the old adaptive tree there.

The fourth contract gives an exact comparison at minimum inventory. Here the controller uses only **support** to choose its next address. The signed answers remain in the record. After the last scalar, it can buy the grade of any one chosen nonzero answer. The choice of support path precedes that disclosure. Each address has only one possible nonzero magnitude. Signs alone could be reversed independently, so the path must identify the pair and include at least one nonzero answer. Its paid label then determines $d$. Thus depth at least five is necessary. A path using a placement $m$ times may be sent to $\min(m,2)$ separate banks there. This is attained simultaneously at every placement independently of the support path. Both grades at each placement are required for an answer guaranteed live under arbitrary switching.

Fix the first of three placements to the identity by the group action. Of the 190 remaining choices, only twelve even separate the 21 supports with unlimited addresses. No two placements suffice. On each viable triple, fold identical support questions. From a population of pairs with $r$ attempts left, remember whether a nonzero has appeared and how many times each placement has been visited, capped at two. Try every support split charging the selected placement before both children. An all-positive question can be helpful before the first hit. An empty positive child never helps. Reject more than $2^r$ remaining pairs, subtracting one from this bound when the all-zero path must be excluded. The leaves require a singleton with a hit. For depth five all twelve fail with a three-visit cap and all succeed at four. The archive includes a complete tree and the actual answers for frames $0,11,20$. The lower bound concerns this timing and use of support, with six banks prepared.

## Four integer reserves, two visits

On the [three shared turns](campaign61_pivotnormal.md), retain the ten installed dyads and the eight diagonal products. Any one of the ten may be erased. Prepare fixed integer dyads before the loss and use linear readouts over the integers. Every old dyad has coefficient one somewhere in the three outputs. Thus recovering all outputs is equivalent to recovering the erased matrix up to the available other terms and diagonal.

**Four prepared reserves are necessary and sufficient. At this inventory the minimum worst number visited is two.** For the first block add the two row-wise outer products from
\[
 X=\begin{pmatrix}0&1&-1&0\\0&0&1&1\end{pmatrix},
 \qquad
 Y=\begin{pmatrix}1&1&1&-1\\1&1&-1&1\end{pmatrix}.
\]
Their sum is the sum of the five installed dyads there plus $\operatorname{diag}(-2,2,-2,2)$. Conjugate by $\operatorname{diag}(1,1,1,-1)$ on the second block. Both operands have height one. Visit the two reserves on the damaged block, remove the diagonal correction and subtract the surviving four terms. The [verifier](sixtytwo/pivotturn.py) returns the three readouts and every individual repair under all 24 signed reindexings of the incident generators. With a first coefficient fixed to one it also tests all sign patterns on the five terms against every pair of unit-height ternary dyads. Just two work, all plus and $(1,-1,-1,1,-1)$.

For necessity reduce modulo three, projecting away the diagonal. Let $W$ be the span of the ten installed residues. In each block enumerate the 242 nonzero combinations of the five dyads. None projects to zero. A rank-one matrix modulo arbitrary diagonal must have vanishing two-by-two minors on four distinct indices. The [complete surviving lists](../artifacts/campaign62/pivotturn.json) have fourteen combinations per block, just individual positions and combinations on the last pair. In particular at most two old coefficients can occur for rank one. A matrix supported on both diagonal blocks off the diagonal has rank at least two when both cross blocks vanish.

Let $D$ be the intersection of $W$ with the projected reserve span. Erasure correction forces each of the ten coordinate functionals on $W$ to be nonzero somewhere on $D$. Suppose there are at most three reserves.

* If all their residues lie in $W$ they cover at most six positions. If $\dim D\le1$ a single combination would have to cover all ten, requiring rank at least two in each block. This exceeds three even allowing any diagonal.
* Otherwise $\dim D=2$ and the three projected reserves are independent with a one-dimensional image modulo $W$. Choose one outside reserve $M$. Subtract suitable multiples of it from each other reserve to obtain a basis of $D$ with actual rank at most two per matrix. If one basis matrix uses both blocks, it covers at most two positions in each, and a second one cannot cover the remaining three on **both** blocks.
* Hence each basis matrix occupies a different block with all five positions. Its rank is two, leaving the other block zero even on the diagonal. Both must use a nonzero multiple of $M$. In a sum of two rank-one matrices of rank two the column and row spaces contain those of both terms. This would put $M$ in two disjoint blocks.

Finally one visited reserve per erasure would require that particular reserve residue to lie in $W$. Four such reserves can cover at most eight positions. This proves sharpness including the visit count. This second experiment permits common physical parity readings with signed integer coefficients. The graded reader above instead purchases individual addresses, where a missing sign can keep an orientation invisible even with all banks.
