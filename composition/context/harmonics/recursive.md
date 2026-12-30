# Putting the angle into a larger multiplication

[Study overview](README.md) · [Two-row bound](rotations.md) · [Recursive repository construction](../../../hub_composition.py)

Let $R(a,m,c)$ denote the ordinary real bilinear rank of multiplying an $a\times m$ matrix by an $m\times c$ matrix. Use an extra two-dimensional internal coordinate on which $J$ acts. Its position and the order of the tensor factors are specified below.

## A case with an exact answer in every dimension

Split $A=[A_1\ A_2]$ and $B=\left(\begin{smallmatrix}B_1\\B_2\end{smallmatrix}\right)$, with $B_i$ of shape $m\times c$. Install **separate** schemes for $A_1 B_1$ and $A_2 B_2$. Keep their outputs. Every installed product must use the same lane on both inputs. The rotation now also asks for $A_2B_1-A_1B_2$.

The exact extra cost is $R(a,m,c)$. Indeed one additional multiplication
\[
           (A_1+A_2)(B_1-B_2)
\]
suffices after subtracting the first diagonal result and adding the second. Conversely restrict to $A_2=0,B_1=0$. Every installed product vanishes, and the added slots must implement $-A_1 B_2$ from scratch. This converts the ordinary rank into an exact extension price without any direct-sum assumption. Freezing only the sum of the two diagonal results would change the upper-bound argument.

For the four-by-four square the two separate $\langle4,2,4\rangle$ schemes in [XLIX](local.md) can start with $26+26$ and add 26, giving 78. The number 26 here is a construction count. The equality for the minimum additional cost is with $R(4,2,4)$.

## The actual 49-product scheme

Use the repository's Strassen product twice. Number each index by two binary coordinates, outer first and inner second. Each outer slot produces a pair of two-by-two linear combinations of blocks. The corresponding inner seven products multiply that pair. The new demand is
\[
                 A(I_2\otimes J)B .
\]
Keep all 49 scalar products individually.

**Upper bound and exact restricted price.** Extend each inner seven by four variants, for 28 additional products. If every additional slot is required to use one of the original seven outer pairs of linear forms, with arbitrary inner factors, 28 is necessary. To see this, separate outer and inner tensor coordinates. The seven outer scalar product forms are independent. Apply a dual linear functional selecting one outer product to every desired output form. Some outer output has a nonzero coefficient at that product. The required inner forms there include every entry of the inserted $AJB$. Thus each selected outer address must gain at least four inner products by the [completion theorem](rotations.md). This argument allows arbitrary output mixing.

**Lower bound with unrestricted sharing.** Every completion with arbitrary real scalar bilinear products requires at least **22** additional products. We give the argument in general outer dimensions $a,m,c$, with a Strassen inner block at every address. Write the two-by-two blocks of $A$ as multiples of $E_{12}$, and those of $B$ as
\[
       B_{kj}=\begin{pmatrix}g_{kj}&t_{kj}\\0&0\end{pmatrix}.
\]
All old products vanish. Indeed at the inner level a multiple of $E_{12}$ can activate only slots 5 and 7. Their second factors are respectively $h$ and $g+h$ in the slot convention of [the seven products](metrics.md), both zero here. The restriction persists under any outer linear combinations.

Write $X$ for the matrix of multipliers of $E_{12}$, $G=(g_{kj})$, $T=(t_{kj})$. Since $E_{12}J=E_{11}$, the first row in each block of the new answer is the corresponding pair of entries in $X[G\ T]$, up to column order. The second row is zero. This retained first part has unrestricted rank $R(a,m,2c)$.

Before restricting, all $4ac$ inserted forms are independent modulo the old products. Indeed the old span lies in the tensor product of the outer bilinear space with the seven-dimensional inner product span. Each inserted coordinate is an outer matrix multiplication output form tensored with an inner $AJB$ form. The $ac$ outer output forms are independent. The four inner forms are independent modulo the old seven by the eleven-product lower bound. Passing to the inner quotient proves the assertion.

In particular the $2ac$ second-row forms have independent coefficient rows on the added slots in any decoder. They vanish on the displayed restriction, as do the old slots. Choose $2ac$ pivot columns of those coefficient rows. Subtract suitable combinations of second-row outputs from the first-row outputs so the latter use none of the pivot columns. This changes no first-row answer on the restriction. The remaining added slots must therefore number at least $R(a,m,2c)$. Altogether the additional price satisfies
\[
  \boxed{2ac+\max\{R(a,m,2c),R(2a,m,c)\}
       \ \le\ \text{extra}\ \le\ 4r}
\]
for an outer scheme of $r$ products, with the displayed second lower bound justified below.

### The other side

Take every right block to be a multiple of $E_{12}$ and allow only the second column of each left block to be nonzero. Slots 3 and 6 are the only ones with nonzero right factors and their left factors both vanish. Since $JE_{12}=E_{22}$, the desired products now give an unrestricted $\langle2a,m,c\rangle$ multiplication in the second block columns. Eliminate the first block columns as before.

In the four-by-four experiment $a=m=c=2$, $r=7$. The two-row theorem gives $R(2,2,4)=14$. Thus the total lies in **71 through 77** when all 49 products must be kept. The upper endpoint is optimal with the seven fixed outer addresses. Whether mixing those addresses can strictly improve it is open here.

The first useful test of a proposed composition law is now small. Either exhibit 27 new products by crossing outer addresses, with all inserted coefficients verified, or force more than 22 by coupling the two vanishing restrictions. A saving for this extra demand alone would not give a new ordinary four-by-four multiplication bound.

## A stronger restriction that survives arbitrary mixing of outer addresses

Even with no fixed addresses, 28 is sharp whenever **all new left input forms separate** between the outer and inner coordinates. No restriction is needed on the right input forms. The same holds with the sides exchanged.

Let $P$ be any linear map from the inner bilinear forms to $\mathbb R^4$ annihilating the seven old products and sending the four inserted output forms to the four coordinate vectors. Such a map exists by their independence modulo the seven. Apply it only on the inner pair of factors. The old products disappear. The needed images are
\[
           W_{\rm out}\otimes\mathbb R^4
\]
where $W_{\rm out}$ is the span of ordinary outer multiplication outputs. If the left factor of each new product is $\alpha_{\rm out}\otimes\alpha_{\rm in}$, each image factors as $\alpha_{\rm out}$ times a linear form on **four copies of the right outer input**. This follows by expanding the right factor, contracting each inner pair through $P$, and retaining the common left outer factor. The desired span is now exactly the output span for $\langle a,m,4c\rangle$, four independent right inputs placed side by side. Thus at least $R(a,m,4c)$ new slots are necessary. If instead the right factors separate, group the four copies with the left input to obtain $R(4a,m,c)$.

For the 49-product square both lower bounds equal $R(2,2,8)=28$. Either side alone forces the whole cost. A strict improvement needs **some left form and some right form** with coefficient matrix of rank at least two in the outer versus inner grouping. They need not occur in the same slot.

### What the conic adds

Suppose one allows unrestricted new factors but insists on staying within the full outer bilinear space tensored with the eleven-dimensional inner rotation span of the ordinary Strassen completion. This also costs at least 28.

Indeed slice a nonzero added product at each pair of outer input coordinates. The resulting inner products are in that eleven-dimensional space. By the [four-point criterion](metrics.md) every nonzero slice has an $E$ direction on one of four lines. Those four have distinct left projective points and distinct right projective points. Fix one nonzero right slice. Every nonzero left slice must use the corresponding unique left direction. Since the intersection on that complex $E$ line is just one **real** line, the left slices are real multiples of each other. Interchanging sides proves the same for the right slices. Thus both factors separate and the preceding lower bound applies.

**Consequence.** A cheaper composition needs intermediate components outside the locally completed space, with cancellation before final readout. A search which prunes every such component cannot find a saving here. The original upper construction already stays inside that space.

A counting check on the possible size of the excursion is useful. If a new left factor has outer versus inner rank $s$, its projected form splits into at most $s$ products in the enlarged multiplication. For a proposed list of $q$ new products with left and right ranks $s_j,t_j$, necessarily
\[
     \sum_j s_j\ge28,\qquad \sum_j t_j\ge28 .
\]
This test can reject lists before solving for their readouts. It does not ensure the required cancellations.
