# Campaign LIV · What the intact blocks remember

[LIV scope](campaign54_plan.md) · [Slack and supports](campaign54_slack.md) · [Equality coordinates](campaign54_veronese.md) · [LIII matching](campaign53_pairing.md) · [Counts](campaign54_starcounts.md) · [Integer lifts](campaign54_starlifts.md) · [Height and move order](campaign54_exposure.md)

Work over $\mathbb F_2$. Keep the short and long bits fixed. A block change acts on the two long sides inversely and dually. A group is the sum of the matrices $w n^\top$ of products having the same short reading $S$. We retain the label on each group. Here $w,n$ are the flattened $2\times m$ matrices $W,N$ in [the coefficient equation](campaign54_pencil.md#operators-and-two-counts).

**Projection theorem.** Suppose $R$ products and $k$ changes give $g=2(R+k)-7m=0$. The six possible groups with invertible short reading, restricted on **both** long sides to the intact blocks, determine every grouped matrix up to basis changes within the blocks edited at each particular corner. They also determine the full algebra of simultaneous block endomorphisms. A basis change on the intact blocks acts on this data in the ordinary way.

This covers the first row of the [one-unit support table](campaign54_slack.md) after dropping any fully erased blocks. There is a second argument for the other row below. Two effects at $m=4,k=1,R=13$ illustrate the conclusion.

* All 1,344 groupings are distinguished by the restricted matrices, since one edited block leaves no nonidentity basis choice.
* Exactly 336 of these admit no nontrivial simultaneous block projection. Restoring the missing product makes **all** the grouped lists split. Thus removing an actual coordinate product can destroy groupwise separation.

The results concern actual changes in the original multiplication tensor, including the off-block zeros. The stronger integer statement proved here is [existence of termwise lifts](campaign54_starlifts.md). Groupwise rigidity in characteristic zero already fails on the [unedited four blocks](campaign54_veronese.md#a-four-block-example-with-fourteen-different-short-labels).

## First restore the entries

Write $m=2a$. Adding the $k$ correction products gives an exact $7a$-term list. The [crossed projection identity](campaign54_pencil.md#exact-equality-and-the-trace-identity) gives trace one on every rank-one short term. For a coordinate correction this is possible only at a genuine one. The correction restores it. In particular every change was deletion of a one. This argument also forces coefficient one for a single coordinate correction over any field at the same equality.

The exact list has $a$ products with invertible short matrices. Call these the full terms. Normalize by stacking their outputs. Write $V$ for the resulting $2a$-dimensional paired space. Use the [inverse parameterization](campaign54_veronese.md#the-parameters), with $R_i=S_i^\top$ for the $i$th full term. Its three binary row directions and three binary column directions are
$$
              e_0,\quad e_1,\quad u=e_0+e_1,\qquad J e_r=e_{1-r}.
$$
Every space $A_x,C_y$ in the parameterization has to be the entire $a$-space. Indeed each has dimension at most $a$ and each side must sum to $3a$. Taking identity bases, $\Lambda$ is independent across full terms. On pair $i$ a rank-one label $xy^\top$ gives one product exactly when
$$
                    y\ne f_i(x),\qquad f_i(x)=R_i J x .
$$
Each pair therefore contributes the full term and six others. These are intrinsic grouped matrices. An arbitrary minimal factorization within each equal label gives every possibility for the individual products. In particular the unedited binary groups always split.

In physical coordinates write $W\mapsto WX$, $N\mapsto NX^{-\top}$. The normalized vector and covector of a deleted physical block $j$ are $K_j=X[:,j]$ and $L_j=X^{-1}[j,:]$. They satisfy $L_i K_j=[i=j]$. At a correction of type $(r,c)$ the two long factors in normalized coordinates are $e_c K_j^\top$ on input and $e_r L_j$ on output.

## Which full terms can carry a correction?

Denote the full label with three ones and a zero at $(r,c)$ by $T_{rc}$. Write $H_{rc}$ for its multiplicity space. The other two full labels are the two permutation matrices. In general $V=\bigoplus_s H_s\otimes\mathbb F_2^2$, with $s$ running over the six full labels.

Fix $x=e_r,y=e_c$. In a contributing pair the input bit vector is dual to $y$ among the two active $y$ directions in row $x$. This follows by inverting the two-column basis in that row of $\Lambda$. The within-pair direction on this side is $Jx$. To have bit vector $e_c$, the other active direction must be $e_{1-c}$. Thus $f_i(e_r)=u$. Dually the output bit vector is dual to $x$ among the two active $x$ directions in column $y$. To be $e_r$ it needs $f_i(u)=e_c$. On this side the within-pair row is $(J e_c)^\top R_i$.

The two conditions apply **separately** to the two factors. Distinct pairs occupy independent coordinates. Evaluating the six full matrices gives the following rule.

| Factor | Allowed multiplicity spaces | Vector or row on each pair |
|---|---|---|
| $K_j$ | $H_{r0},H_{r1}$ | $e_{1-r}$ |
| $L_j$ | $H_{0c},H_{1c}$ | $(1,1)$ |

Neither permutation label can participate. This also proves there is at most one deletion per block. Two deleted positions would require the same nonzero $K_j$ on disjoint rows or the same nonzero $L_j$ on disjoint columns.

Let $D_{rc}$ have one coordinate per edited block of that type, $d_{rc}=\dim D_{rc}$, $h_s=\dim H_s$. At $H_{rc}$ the first factors above specify a matrix $P_{rc}$ and the second specify $Q_{rc}$. Put the same type first on each side. The entire pairing condition $LK=I$ is
$$
 D_{rc}\oplus D_{r,1-c}
 \xrightarrow{\ P_{rc}\ } H_{rc}
 \xrightarrow{\ Q_{rc}\ } D_{rc}\oplus D_{1-r,c},
 \qquad
 Q_{rc}P_{rc}=
 \begin{pmatrix} I_{d_{rc}}&0\\0&0\end{pmatrix}.                 \tag{1}
$$
In fact any input type and output type meet at just one row-column intersection and the two within-pair vectors there pair to one. In particular $h_{rc}\ge d_{rc}$.

Conversely, construct $K,L$ using the table from any solutions of (1). Complete $K$ by a basis of $\ker L$ to obtain $X$. Within a correction label the proposed input columns and output columns belong to the two respective minimum factor spaces, by the two active-direction tests. Their coefficients in those bases pair to identity by (1). Complete them to dual bases and delete the requested terms. This constructs a solution with the prescribed data. Minimum group ranks drop by exactly one per removed term. The remaining lists are arbitrary minimal factorizations of these groups.

## Recovering the data by projection

Partition $X=[K\ A]$, $X^{-1}=[L^\top\ B^\top]^\top$. Thus $A$ maps intact coordinates into $V$, $B$ maps back, and
$$
                BA=I,\qquad I-AB=KL.                                  \tag{2}
$$

Factor each projected full group minimally, writing the factors as columns $w,n$ on the two long sides. Its rank is still $h_s$.

* On the output side, losing a nonzero combination would make both bit rows of its full selector vanish on $A$. Each would lie in the row span of $L$, which has equal entries on the two positions of each pair. A selector row supported on one position per pair cannot do this.
* On the input side, vanishing on the intact coordinates would put both corresponding columns in the span of $K$. At any pair with nonzero coefficient the full matrix supplies two independent columns. The span of $K$ there has dimension at most one by the table.

Stack the two output rows per factor to obtain $A$. Concatenate the corresponding input matrices transposed and multiplied on the right by $s^\top$ to obtain $B$. Indeed the normalized full input transpose is inclusion of $(s^\top)^{-1}$ on that pair. Arbitrary minimum factorizations change these coordinates by
$$
                    \bigoplus_s U_s\otimes I_2,\qquad U_s\in\mathrm{GL}(H_s),
$$
with inverse on the other side. The same transformations preserve every unedited group in paired coordinates, by the pair description. They are the full stabilizer there, since each full group has independent selectors.

Let $\Pi_r$ select the two triple spaces of row $r$ with their within-pair coordinates and $\Pi^c$ select those of column $c$. Then
$$
                 \operatorname{im}\big(\Pi_r(I-AB)\Pi^c\big)=K(D_{rc}).          \tag{3}
$$
Right restriction of $L$ to column $c$ maps onto all edits in that column by (1), and the row projection keeps exactly the indicated type. Choose any basis for each space (3), concatenate with $A$, and invert. This gives $K,L$ up to precisely the stated choices. Restoring the normalized groups, applying the recovered frame and subtracting the specified deletions recovers **every** grouped matrix. The [implementation](fiftyfour/_editlift.py) takes only these projected full groups and the edits.

### Endomorphisms and separation

A block endomorphism acts by the same matrix on both long bits. Require it to commute with every block matrix obtained by fixing the two long bits of each group. An idempotent other than zero and identity is exactly a split in some common basis, along its image and kernel.

For a projected full group with factor matrix $W_s N_s^\top$, commutation of $Z$ on the intact blocks gives a unique matrix $U_s$ on the factor indices. This is because $W_s$ is injective and $N_s^\top$ surjective. Moving $Z$ across their product intertwines the two maps by the same $U_s$. Equivalently, on the stacked arrays there is a unique $H=\bigoplus_s U_s^\top\otimes I_2$ with
$$
                     HA=AZ^\top,\qquad BH=Z^\top B .
$$
Here $Z$ acts on the stacked output **columns** $w$. The transpose comes from stacking their transposed rows into $A$. Conversely the two equations imply commutation.

In particular $H$ commutes with $AB$, and with the two coordinate selectors in (3). It preserves each $K(D_{rc})$ and the intact complement. This extends $Z$ uniquely, transposing back, to a commuting endomorphism of every group including the subtracted corrections. Conversely a commuting endomorphism of the whole list preserves all the edit types and intact blocks, since summing groups at each short bit gives the identity minus its edit selector on the corresponding long bits. It restricts to the stated equations. Restriction is an algebra isomorphism. The same argument for two different lists gives the isomorphism test.

## Direct summands

Split off the matched $D_{rc}$ inside $H_{rc}$ via the first column and first row of (1). On the spare space $S_{rc}$ of dimension $s_{rc}=h_{rc}-d_{rc}$ there remain just
$$
         D_{r,1-c}\xrightarrow{p_{rc}} S_{rc}
             \xrightarrow{q_{rc}} D_{1-r,c},\qquad q_{rc}p_{rc}=0 .               \tag{4}
$$
The two permutation spaces are entirely spare. With edited coordinates fixed, the invariants of (4) under basis changes on $S_{rc}$ are $\ker p_{rc}$ and $\operatorname{im} q_{rc}$, with the sum of the two ranks at most $s_{rc}$. To see sufficiency, use a basis of $\operatorname{im}p$ from the quotient of its source, extend to $\ker q$, and finish by lifts of a prescribed basis of $\operatorname{im}q$.

Allow changes on each edit type too. At $D_{rc}$ the only two relevant subspaces are the kernel of its outgoing map and the image of its incoming map. Choose a simultaneous coordinate basis by starting with the intersection. Apply the preceding construction on each spare space. The diagram is now a direct sum of the following pieces.

* A free pair, with no deletion, on either kind of full label.
* A matched pair with one deletion. Independently, it may be joined to a spare pair of the other type in its row by $p$ and a spare pair of the other type in its column by $q$.

Each piece has scalar endomorphisms. Its full labels occur once each, and a nonzero link forces the two endpoint scalars equal. Equations (1)–(4) show these are exactly the intertwining conditions. Thus a grouped indecomposable uses at most **six blocks**. Multiplicities are fixed by the two subspace dimensions and the dimension of their intersection at each edit type. For example two separate links at two equal edits and both links at one of those edits have identical ranks and full-label counts. Their [commutant dimensions](../artifacts/campaign54/stars.json) are respectively three and two.

At the first row of one-unit slack, $a-k=1$ after removing all full erasures. Either there is one free pair or there is one nonzero link of just one kind. At zero slack, (4) is empty and the [LIII pairing](campaign53_pairing.md#3-grouping-by-short-labels) follows immediately.

## One isolated entry

In the second row of the [support table](campaign54_slack.md) one block retains only the original unit at corner $t$. The rest has $a$ edits and $a$ intact blocks using exactly $6a$ products after elimination. Work over the binary field. For any product using the isolated input coordinate, substitute to kill that product and project away the isolated output. This leaves an optimal $6a$-product list on the rest. The untouched short labels have a fixed multiset by the zero-slack classification, so **every** such pivot has the same short label. Apply the dual procedure for outputs. The two labels must agree since some product uses both coordinates. The singleton coefficient forces this label to be the short unit at $t$.

All cross terms thus vanish within that label itself. Its remaining rectangle on the other blocks is the same as after substitution because the mixed rectangle is zero. Consequently grouping splits off the isolated product. The individual terms can mix with other terms of that label. Conversely add the product and choose arbitrary minimum factorizations as before. This includes $a=0$. The same minimum-rank argument as in [LIII](campaign53_pairing.md#1-which-factors-can-meet-a-leaf) kills every unused coordinate, including those in fully erased blocks in either row. A nonzero use would give a dependence among the opposite two-factor products, reducing the rank.

## Checks

The [independent four-block test](fiftyfour/intact.py) takes all 21 unordered pairs of full labels and all 20,160 common binary bases. It asks for the group of the actual unit to lose one rank on subtracting that unit. It uses no test from (1) or (4) to accept a basis. For all 2,184 successful choices it compares the assembled groups, enumerates their distinct projections and checks the recovered tensor. The first implementation applied the inverse on the wrong side of a row transpose. Testing all original entries caught it. The corrected [census](../artifacts/campaign54/intact.json) gives the stated 1,344 and verifies the predicted eight orbits. The [lift tests](campaign54_starlifts.md) also reconstruct from the compressed observation alone. The count and commutant proofs hold for arbitrary multiplicities.
