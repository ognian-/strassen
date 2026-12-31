# LIX · Six planes seen from the actual inner installation

[Earlier two restrictions](context/harmonics/recursive.md#the-actual-49-product-scheme) · [New shape test](campaign59_directions.md) · [Exact calculation](fiftynine/filters.py) · [All splittings](../artifacts/campaign59/filters.json) · [Check](../test_composition59_filters.py)

Use the inner input order and $J$ from the [installed coefficient calculation](fiftyeight/exterior.py). We pair two-by-two matrices entrywise. $H$ is the four-space of weights on $AJB$. Write $\mathcal A=\langle I,J\rangle$ and
\[
        B=E_{21},\qquad C=E_{12},\qquad
        D=\begin{pmatrix}1&1\\-1&-1\end{pmatrix}.
\]
These letters in this section denote output weights. A *mark* is a dual matrix $\tau$ on $H$. There are two independent questions. Which marks can be seen with one input contraction killing the old products? Which weights can one interior product contribute after the old products are removed?

## The two lists

To kill seven old products by substituting input matrices $x,y$, assign each slot's vanishing to its left or right factor. For each of the $2^7$ assignments take the two nullspaces and evaluate $xJy$ on bases. This gives every rank-one input contraction on the full inner space annihilating $M$. Thirty-six assignments produce a nonzero mark. In each, one input space has dimension one, so the entire listed linear span is attained. The six maximal images are the planes of matrices with one of
\[
     \text{left direction } e_1,e_2,(1,1)^T,\qquad
     \text{right direction } e_1,e_2,(1,-1)^T.
\]
There are three planes of each kind. The two-dimensional ones correspond to left-killed slot masks $18,36,47,72,93,115$ with bit zero for slot one. In particular these are six entire real families, and together they span the four-space. They do not include every rank-one matrix.

In the opposite direction consider real product forms **inside** $K=M\oplus L$. The [four-point criterion](context/harmonics/metrics.md#2-why-eleven-products-give-four-exceptional-directions) puts their second harmonic on the four lines of slots 1, 2, 3 and 6. At fixed nonzero harmonic the freedom is multiplying its two complex factors by reciprocal scalars. Real rescaling of the product is allowed. Write $u,v$ for the original real factors of a slot, $\dot u,\dot v$ for the quarter turns on opposite sides, so the [installed turn](fiftyeight/exterior.py) uses $(u+\dot u)(v+\dot v)$. The entire circle, up to scale, is
\[
                 (x u+y\dot u)(x v+y\dot v),\qquad [x:y]\in\mathbb {RP}^1 .
\]
Remove $M$. The two remaining coefficients in $H$ are as follows.

| Slot | $xy$ | $y^2$ |
|---|---|---|
| 1 | $-I$ | $-J$ |
| 2 | $-B$ | $-B$ |
| 3 | $-C$ | $-C$ |
| 6 | $D$ | $0$ |

The nonzero projective contributions are precisely the three singletons $B,C,D$ and all lines in $\mathcal A$ **except** $I$. The apparently harmless point $y=0$ gives the old product with zero contribution.

## Six participants with two exterior directions

The [shape test](campaign59_directions.md#two-directions-six-participants) requires $H_0=\ker\tau$ to be spanned by the second list, with $\tau$ outside the first list. Thus the following is an exhaustive remaining list for this **support test**, in projective coordinates $\tau=\left(\begin{smallmatrix}a&c\\d&e\end{smallmatrix}\right)$.

* If $\tau$ kills $\mathcal A$, then $a+e=0$ and $c=d$. It has to kill at least one of $B,C,D$, giving $\operatorname{diag}(1,-1)$ or $E_{12}+E_{21}$.
* If $\tau$ kills all three singletons, it is $I$. This case only needs the singletons.
* Otherwise exactly two singletons must vanish. With $c=d=0$, the only possible further contribution is $J$ which is already in their span. The other two cases have $d=0,e=a+c$ with $c\ne0$, or $c=0,e=a-d$ with $d\ne0$. Require $a+e\ne0$ to avoid the omitted direction $I$, and $ae\ne0$ since a zero diagonal entry lands on one of the six planes. Conversely in both cases the intersection with $\mathcal A$ has a nonzero identity component and supplies the third independent weight. The two singletons are traceless.

In particular **every surviving mark is invertible**. None of these survivors by itself exhibits a six-participant repair.

## A first test at 22 products

The later [overlap argument](campaign59_cross.md) excludes this size entirely. We retain the separate test since it controls the interior contribution under a hypothesis on the outer angular span.

There is a stronger constraint on any installation attaining the [unrestricted floor](context/harmonics/recursive.md#the-actual-49-product-scheme). Let $Z$ be the span of all installed products modulo the old ones, containing the inserted 16-space $T$. Then $\dim Z/T\le6$. For each of the six maximal planes restrict the inner inputs as on the first list, using independent outer coordinates on the two basis elements of the varying side. All old products vanish. The required outputs give an ordinary outer two-by-two times two-by-four multiplication or its transpose, after an invertible linear change of the output readings. Every added scalar product remains a scalar product.

Take the outer angular $E$ reading of this restriction. It vanishes on $T$ and has real rank at least six on $Z$ by the [angular lower bound](campaign59_partial.md#a-sharp-lower-envelope) at eight outputs. Thus $\dim Z=22$, and each of the six readings separately injects $Z/T$. An added term invisible on one plane would lie in $T$ modulo the old ones. On every plane it must then be both a product or zero and an ordinary output. Nonzero ordinary output forms have rank at least two. The term therefore vanishes on all planes. As these span $H^*$ it would already lie in the old space, impossible.

This excludes all three singleton contributions on the second list, each invisible on two planes. Only $\mathcal A$ remains for interior products. Contracting by a nonzero mark killing $\mathcal A$ now requires the whole outer multiplication from the exterior combinations. This excludes $d=1$ at 22. In the [only remaining support sizes](campaign59_fibre.md#which-smaller-supports-remain-at-higher-participation) those combinations have outer matrix rank at most two under that contraction, whereas the required space contains rank four.


### At most six readings from the interior part

In fact at 22 products the interior part can give **at most six** independent inserted directions in the projected test. At least ten must come from joint combinations. Here are details because conjugation in the correct coordinates matters.

Take the outer angular $E$ with values in the **complexification of the inner bilinear space modulo $M$**. Its real rank on $Z$ is at most six, since it vanishes on $T$. If the interior products gave at least seven independent readings, the [partial output bound](campaign59_partial.md#a-sharp-lower-envelope) forces real $E$ rank at least $\lceil3\cdot7/4\rceil=6$ from those products alone. Their $E$ readings are the same ones in this full quotient, simply grouping the inner mark with one side. Hence all added slots have outer $E$ in the complexified local space
\[
           K_{\mathcal A}=M+L_{\mathcal A}
\]
entry by entry, where $L_{\mathcal A}$ is the inserted space restricted to $\mathcal A$. For a particular entry this says $u\otimes v\in(K_{\mathcal A})_\mathbb C$ for complex linear forms on the two inner inputs. The corresponding outer $D$ entry is $u\otimes\bar v$, with conjugation in the **real input basis**.

Here is the local fact required. Form the span of all such $u\otimes\bar v$. Its intersection with $K_\mathbb C$ is contained in $(K_{\mathcal A})_\mathbb C$. To see this, write the two inner angular coordinates of complexified inputs independently. A rank-one form has four blocks
\[
           E_1=xy^T,\quad E_2=x'y'^T,\qquad
           D_1=xy'^T,\quad D_2=x'y^T .
\]
On real inputs the primed coefficient vectors are the conjugates of the unprimed ones. Conjugating the right form alone replaces $(y,y')$ by $(\bar y',\bar y)$, including the swap. In $K_\mathbb C$ the two $E$ blocks have the form
\[
    E_1=(1-i)p B+(1+i)q C-zD,\qquad
    E_2=(1+i)p B+(1-i)q C-zD
\]
for the same complex $p,q,z$, directly from old slots 2, 3 and 6. The $D$ blocks are free. In $(K_{\mathcal A})_\mathbb C$ subtract the old linear combination with these $E$ blocks. The difference of the remaining $D$ blocks must belong to $\mathcal A_\mathbb C$. Indeed the ordinary output contributes equal blocks and the inserted one contributes opposite multiples of its weight.

The two rank-one determinants require $-2pq+(p-q)z=0$ and $(p+q)z=0$. Thus either both $E$ blocks are zero or their common projective coordinates are the three coordinate points and $(1,-1,-1)$.

* On a coordinate point the two input forms are on the corresponding real two-planes of the phase construction, now complexified. Up to scale their product can still be written with complex $[x:y]$ in the table's formula. Indeed the fixed $E$ pair prescribes the two complex factor lines in each block. After normalizing its common scale, the two independent nonzero multipliers on the left have reciprocal partners on the right. Their projective ratio is parametrized by $(x+iy)/(x-iy)$. The table requires $y(x+y)=0$ for slot 2 or 3, and $xy=0$ for slot 6, because no nonzero singleton is in $\mathcal A_\mathbb C$. All solutions are real projective parameters. The product is an old product up to scale, so conjugating the right factor leaves it in $M_\mathbb C$.
* At $(1,-1,-1)$ the two factor lines are those of slot 1. In block one they are both $(1,-i)^T$, and in block two both $(1,i)^T$. After the right conjugation both $E$ blocks are symmetric and both $D$ blocks are in $\mathcal A_\mathbb C$.
* If both $E$ blocks vanish, at most one $D$ block is nonzero. It has rank one in $\mathcal A_\mathbb C$ and thus lies on one of $I\pm iJ$. After the swap and conjugation the only possible nonzero block is a symmetric $E$ block. The two conjugate possibilities both matter.

Consequently, modulo $M_\mathbb C$, the resulting tensor is represented by symmetric $E$ blocks and $D$ blocks in $\mathcal A_\mathbb C$. If it is also in $K_\mathbb C$, the simultaneous symmetry equations force $(p,q,z)$ proportional to $(1,-1,-1)$. Subtract that multiple of old slot 1, whose $D$ blocks belong to $\mathcal A_\mathbb C$. The remainder is in $(K_{\mathcal A})_\mathbb C$, proving the fact. The argument on the span works because the symmetry and membership conditions after subtracting the old contribution are linear.

Finally the actual requested outer $D$ entries on inserted outputs include **all** the local inserted weights, not just $\mathcal A$. The local fact gives a contradiction. This last exclusion uses both levels and the actual seven-slot installation. A rank test on the enlarged projected multiplication alone would lose the second harmonic that makes it work.
