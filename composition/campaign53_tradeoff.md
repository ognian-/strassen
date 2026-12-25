# Campaign LIII · Exact product count at every edit budget

[Report](campaign53.md) · [Earlier bounds and full-support variant](campaign53_boxes.md) · [Parallel readings](campaign53_search.md) · [Executable proof checks](fiftythree/tradeoff.py) · [All tables](../artifacts/campaign53/tradeoff.json)

For multiplication of a $2\times2$ matrix by a $2\times m$ matrix, charge one for a product of an input linear form on each side, delivered through an arbitrary output vector. Equivalently a product is one outer product of three vectors. We allow at most $k$ changes to the multiplication tensor in its given coordinates. Each changed coefficient costs one, anywhere among the $16m^2$ positions. In particular a zero may become nonzero, including between different columns. There are no support or shared-basis conditions.

**Theorem.** For $m\ge1$ and integer $k\ge0$, the minimum number of products is
$$
 \boxed{\quad R_m(k)=\max\left(0,\ \left\lceil\frac{7m}{2}\right\rceil-k,\
                     \left\lceil\frac{6(4m-k)}7\right\rceil\right).\quad}
$$
This holds over the binary field and for integral products with integral corrections. In particular **$2m$ products require exactly $\lceil5m/3\rceil$ edits**. At eleven blocks the minimum is 19. At fourteen it is 24. If full dimension on both long axes is also required, the [paired-swap argument](campaign53_boxes.md#the-paired-swaps) gives $2m$ edits for $2m$ products.

There is a rigidity statement at equality **before rounding**. If $7R+6k=24m$ is attained, the edits erase some complete blocks. Of the rest, exactly half are untouched and exactly half lose one true entry each. Every pattern of this kind works. For instance at $m=3a,\ R=6a,\ k=5a$ the three kinds occur $a$ times each. The [classification of products](campaign53_pairing.md) proves the stated replacement values also over the integers. Over the binary field, pairing is forced after grouping identical short labels. Individual products can remain connected under every common change of block basis. At this equality every binary presentation also [lifts term by term](campaign53_pairing.md#5-every-binary-list-at-equality-lifts-to-the-integers) to an integral one.

These are mathematical deductions from this campaign. No claim of literature priority is intended. We use the dimension argument of [Shitov](https://www.researchgate.net/publication/413758894_Determining_the_tensor_rank_of_2_2_m_matrix_multiplication_with_GPT-56_Sol) as presented in [Yang, §2](https://arxiv.org/pdf/2609.14393#page=2). We include the argument below to locate the extra constraints on specified corrections. All finite tables in the proof use ordinary elimination over $\mathbb F_2$. The numerical search that suggested the maps is unnecessary for verification.

## Construction and the two inequalities

Write $e_{ic}$ for the short labels of a two-by-two matrix in row order, $0\le i,c<2$. With $j$ the column or **block**, the tensor is
$$
 T_m=\sum_{i,c,j}e_{ic}\otimes b_{cj}\otimes w_{ij}.
$$
Display its long axes as an array, with outputs for rows and inputs for columns. Each diagonal block has entries $e_{00},e_{01},e_{10},e_{11}$ in row order. All other blocks vanish.

On two blocks there are seven signed products for the exact array. There are six for the array with one genuine entry deleted. [The integral triples](../artifacts/campaign53/tradeoff.json) in `integral.six` omit $(e_{01},b_{10},w_{00})$ with zero-based block indices. Multiplication checks all coefficients. Independent swaps of the two short rows, two short columns and block indices give any desired genuine deletion.

* For $2k\le m$, take $k$ pairs with a deletion, then ordinary seven-product pairs and four products for a possible last block.
* Otherwise let $s=\max(0,4m-k)=7a+b$ with $0\le b<7$. Use $a$ pairs with a deletion. Leave $b$ further ones on unused blocks and deliver them separately. Since $s\le7m/2$, there is room. The cost $6a+b$ equals $\lceil6s/7\rceil$.

The lower proof takes place in the binary field. Reduce integral products and corrections modulo two to transfer both inequalities. The number of surviving products and changed positions can only fall. If equality holds in the second inequality over the integers, the reduction preserves both counts and every changed position. The [argument with the two leaf coordinates](campaign53_pairing.md#2-why-doubling-a-one-is-impossible-over-the-integers) will also force every replacement value to vanish in the integers at equality. We prove
$$
                  2(R+k)\ge7m,\qquad 7R+6k\ge24m .
$$
Here $k$ is the actual number of differing cells and $R$ any number of nonzero products realizing the edited array. Increasing either budget preserves the inequalities.

The proof has two parts. A dimension count pays for replacing the pattern of changes by a partial permutation. Four observations of partially specified matrices then price all paths and cycles of that permutation. They must be applied to the **same** list of products. Estimating the tests separately loses the sharp constant.

## The dimension count

Add the $k$ correction products to the proposed $R$ to obtain an exact scheme with $r=R+k$ terms. Keep all the distinguished correction terms, including any cancellations. Extend the field to an infinite field of characteristic two. In generic bases for the first two small spaces write
$$
              AB=W D(A)\mathcal B(B).
$$
Here $W$ lists output columns, $D(A)$ lists the short readings diagonally, and $\mathcal B$ lists the long input readings. Exactness makes $W$ onto and $\mathcal B$ injective. For the new matrix units $E_{ij}$ put $D_{ij}=D(E_{ij})$. We may take $D_{00}$ invertible. No nonzero short reading vanishes on all rank-one matrices, and finitely many nonzero polynomial conditions can be imposed simultaneously. Require also all entries of the small basis changes and inverses nonzero. Leave the block coordinates fixed.

Let $H=\ker W$, $U$ the $m$-space of second rows of the input matrix in these bases, $\bar x=E_{01}x$, and $Qx=D_{00}\mathcal B(x)$. The following linear map from $U^3$ into $H^2$ is injective.
$$
 (x,y,z)\longmapsto
 (D_{10}\mathcal B(x)+Qy,\ D_{01}\mathcal B(x)-D_{00}\mathcal B(\bar x)+Qz).
$$
Membership follows by multiplying by $W$. At a zero, multiply the first equation by $D_{01}$ and subtract the second times $D_{10}$. Cancel $D_{00}$ and apply $W$. Only $E_{10}\bar x=x$ contributes a second row. Thus $x=0$ and injectivity of $Q$ finishes. The codimension of the image is
$$
                         g=2r-7m\ge0 .
$$

### Specified products

Fix the original input block $j$. Let $t$ be its number of corrections. A code $(i,c)$ is supplied when a correction uses both $e_{ic}$ and $b_{cj}$, regardless of destination. A position $(i,j)$ is covered if both its codes are supplied. Let $a$ count these positions in this block. For each covered position whose true correction for at least one of its codes is absent, count the fewest supplies of such a missing code. Give the position weight 3, 2 or 0 according as that count is one, two or larger. Write $w$ for the sum in the block. Charge the block
$$
                     f=\max(0,2(t-a)-3)+w/3 .
$$
Then $g\ge\sum_j f_j$. Interchanging inputs and outputs and transposing the short coordinate gives a second bound $g\ge\sum_j f'_j$.

To check the first bound, project $H$ to the $k$ correction coordinates. The annihilator there identifies with output covectors whose pullback through $W$ uses only correction coordinates. Such covectors vanish on uncovered positions, by testing the two codes separately. For a weighted position its value equals the sum of its values at the destinations of the chosen supplies. The source appears with coefficient one, since the true correction was absent. The equations have distinct sources and support size at most two or three. Take a basis starting with the shorter equations. If its counts are $r_2,r_3$, there are at most $2r_2$ shorter equations and at most $2r_2+3r_3$ equations in total by counting the union of supports. Thus they cost at least $\sum w_j/6$ dimensions, including any pins to zero. The projected $H$ has dimension at least $k-\sum a_j+\sum w_j/6$.

The displayed injection, projected to the same coordinates of $H^2$, uses only $x_j,y_j,z_j$ in this block. After division by the nonzero coefficient of $Q$ the two readings for a term with short index $(i,c)$ and input index $(d,j)$ are
$$
                       (d_i x_j+y_j,\ h_{cd}x_j+z_j).
$$
The first ratio $d_i$ depends just on $i$. For the second, if $v_0,v_1$ are the columns of the middle change of basis and $p_0,p_1$ its inverse rows, then
$$
 h_{cd}=p_{1c}/p_{0c}-v_{0d}/v_{1d}.
$$
The inverse formula gives $h_{00}=h_{11}$. Each covered position thus supplies two identical normalized pairs, disjoint from the other chosen pairs. The projected image contributes at most $\min(3,2(t-a))$ dimensions per block. Taking the two projected copies of $H$ and subtracting these bounds proves the charge inequality since projection cannot increase the codimension between nested spaces.

### Restoring entries to reach a partial permutation

Remove $p$ blocks whose four genuine entries are erased with no other incident change. They each contribute $f=f'=1$. Write $q=m-p$. On the rest we will undo $E$ other changes at a cost of at most $F$ products, with
$$
               F\le E,\qquad 2p+F\le 2g .
$$
Afterwards there is at most one change per input block and one per output block.

For a remaining block use its original counts $t,u$ on the two sides. Let $M$ be the four-bit mask of genuine deletions and $v$ its size. Put $x=(t-1)_+$, $y=(u-1)_+$. Undo up to $\min(x,y,v)$ genuine entries first, then enough excess on either side. The number charged to this block is at most
$$
                           b=x+y-\min(x,y,v).
$$
Process blocks successively. Earlier undos only reduce the requirement, since this expression is the maximum of $x,y,x+y-v$ and each removed genuine entry decreases both counts. Equivalently choose a sufficient set for the original counts and omit any changes already undone.

Except for the special case below, $f+f'\ge b$. Here are the complete finite checks. For each side distribute the extra $t-v$ corrections over the four supplied codes and one unused category. The true positions supply their codes. Take the smallest possible $3f$ over these distributions. On the other side use the transpose mask. At $t\ge6$ use $f\ge 2t-7\ge t-1$ and cap $t$ at six with charge five. Increasing the count beyond six increases $b$ by at most one per increment. There are [416 triples](../artifacts/campaign53/tradeoff.json) of the capped counts and mask. The only failures besides the isolated full erasure have counts $(1,3)$ or $(3,1)$, one genuine entry, $b=2$ and minimum $3(f+f')=5$.

For that minimum, the side of size three supplies the other code of the covered position **twice**. The two extra terms share the short label and the same long factor on this side. Undo them together by a single product using the sum of their other vectors. If one is already undone, at most one product remains necessary. For any larger charge in this case two separate products are affordable. This proves both inequalities for $E,F$.

We have reduced to $q$ blocks with $h=k-4p-E$ changes giving a partial permutation. The rank there is at most $R+F$. The rest of the proof supplies the estimate
$$
                3(R+F)\ \ge\ 10q-2h.                    \tag{1}
$$
Before proving it, substitute $q,h$ to see the total bill.
$$
 10m-3R-2k\ \le\ 2p+3F-2E\ \le\ 2p+F\ \le\ 2g=4R+4k-14m.
$$
This is exactly $7R+6k\ge24m$.

## Four observations with partially specified entries

In this section all ranks are binary. A test consists of a linear matrix replacement $L(s)$ of a short vector, a full row rank matrix $P$ and a full column rank matrix $Q$. For a matrix $G$ define
$$
 c(G)=\operatorname{rk}(PG)+\operatorname{rk}(GQ)-\operatorname{rk}(PGQ).
$$
For an array of replacements repeat $P,Q$ diagonally on the long coordinates. This is the least rank of a matrix $G'$ with $PG'=PG$ and $G'Q=GQ$. To see this, choose bases so $P,Q$ keep initial rows and columns. Pivot on the common rectangle. The two remaining observed wings then have independent rank contributions, attainable by filling the free corner with zeros in these reduced coordinates.

Consequently $c$ is subadditive, by adding completions. It is additive on block diagonal arrays with the indicated observations, by the rank formula. One product with short vector $s$ costs at most $c(L(s))$ since its other two factors form an outer product. After a further row map $D$ and column map $V$, we can still use observations $P',Q'$ whenever the rows of $P'D$ belong to the row space of $P$ and the columns of $VQ'$ to the column space of $Q$. Indeed, an old completion maps to an allowed new completion. The smaller observations may be chosen separately on each long coordinate.

### The maps

Encode binary rows by integers, least significant bit first. Number the short coordinates $0,1,2,3$ in the order $00,01,10,11$. The following four maps are given in the order used in [the checker](fiftythree/tradeoff.py).

1. Split $s$ into two rows $s_0,s_1$. Let $K_s(v)=s_0\otimes v_1-v_0\otimes s_1$, using row order for the output and $v=(v_0,v_1)$. Take $L_s=I_3\otimes K_s$ of order twelve. The rows of $P$ are $18,35,72,140,260,520,1026,2051$. The columns of $Q$, encoded as rows, are $1,32,76,132,258,528,1024,2048$.
2. Take the scalar reading on the off-diagonal (mask 6) with $P=Q=1$.
3. Take the sum of all four coordinates (mask 15) with $P=Q=1$.
4. Take matrices of order six, observing the first two rows and first two columns. The four images of the short units are given below.

| Short index | Six encoded rows |
|---|---|
| 00 | 40, 9, 33, 38, 40, 41 |
| 01 | 45, 42, 6, 56, 9, 26 |
| 10 | 5, 36, 20, 38, 29, 32 |
| 11 | 2, 36, 8, 18, 42, 4 |

For each test average over the eight symmetries generated by swapping the two short rows, swapping the two short columns, and transposing. Act on the corresponding long axes too. Transposition exchanges the two long axes and reverses the order on a cycle. These are averages of **integer costs**, computed outside the field. The main weights are $(10,17,2,14)$. We also use $(2,3,0,2)$ at equality.

### The single product and block calculations

A genuine deletion is a fixed point of the partial permutation with its matching short coordinate. Each such block has three entries. Denote the central entry by $C=e_i$, the other entry in its row by $A=e_{i\mathbin{\mathrm{xor}}1}$ and the other in its column by $B=e_{i\mathbin{\mathrm{xor}}2}$. The input incident only with $A$ and the output incident only with $B$ are the leaves.

Eliminate all leaf inputs by substitution. For $t$ such blocks, the input slices are independent. In any decomposition one can choose $t$ products whose matrix of coefficients on these inputs is nonsingular. Express those inputs in terms of the others to annihilate the chosen products. This adds only multiples of $A$ along each affected row. The leaf outputs are unchanged and independent, so eliminate them too, killing $t$ more products and adding only multiples of $B$ along the affected columns. The substitutions use the binary field. Use the resulting decomposition for every test and every symmetry.

At each affected row apply $D$ with row space the left kernel of $L(A)$. At its column restrict to $V$ with image the kernel of $L(B)$. This kills all free multiples, including across components. The central contribution is the partially observed cost of $D L(C)V$, with the largest descended observations just described. For example $P'$ consists of a basis of row vectors $u$ with $uD$ in the row space of $P$, and $Q'$ uses the analogous column condition. The remaining matrix is block diagonal. Its other components are unchanged.

Here is the complete small table of averages. A side or a diagonal pair denotes the positions of two ones in the short vector. A wrong fixed point changes an entry by a short unit different from its own. The last two columns include the weights, with no credit yet for killing products.

| Contribution | 1 | 2 | 3 | 4 | Main | Second |
|---|---:|---:|---:|---:|---:|---:|
| Product with one short bit | 6 | 1/2 | 1 | 5/2 | 105.5 | 18.5 |
| Product with a side | 7 | 1 | 0 | 3/2 | 108 | 20 |
| Product with a diagonal pair | 8 | 0 | 0 | 2 | 108 | 20 |
| Product with three bits | 8 | 1/2 | 1 | 5/4 | 108 | 20 |
| Product with all four bits | 8 | 0 | 0 | 2 | 108 | 20 |
| Intact block | 24 | 2 | 1 | 6 | 360 | 66 |
| Center after substitution | 6 | 1/2 | 0 | 1/4 | 72 | 14 |
| Wrong fixed point, adjacent | 22 | 2 | 2 | 19/4 | 324.5 | 59.5 |
| Wrong fixed point, opposite | 20 | 3/2 | 2 | 17/4 | 289 | 53 |

Thus each product is worth at most 108 in the main test. A genuine deletion earns $2\cdot108+72=288$, a wrong fixed point strictly more. With the second weights a product is worth at most 20 and a genuine deletion earns $2\cdot20+14=54$.

### Paths and cycles

Encode an arc by $4(2i+j)+s$ where $i,j$ are the within-block output and input positions and $s$ is the **index** of the changed short unit. The arc points from the input block to the output block. Each component is a directed path (including an isolated vertex) or a cycle.

Write $G$ for the image of an intact block and $N_e$ for the matrix of an arc (one subblock $L(e_s)$). Below $P,Q$ also denote their twofold diagonal repetitions. In tests 1 and 4, $PG$ has full row rank and $GQ$ full column rank. Their ranks and the intersection ranks are respectively $(16,16,8)$ and $(4,4,2)$. Along a path the first two ranks add by triangularity. The third can increase over the diagonal sum by at most $\operatorname{rk}(PN_e Q)$ per arc. The four possibilities in test 1 are $4,4,4,4$ and in test 4 they are $1,2,1,1$. Test 2 uses ordinary rank with an invertible diagonal, so loses nothing. In test 3 a component with $l$ vertices and $a$ arcs has rank $l+a$. Choose in each block an untouched row and an untouched column. Subtract these from their respective partners. One pivot remains on each block and the arcs form a separate partial permutation. The same calculation works on cycles.

Consequently the weighted average loss per arc on a path is at most
$$
                     10\cdot4+14\cdot5/4-2=55.5<72 .
$$
A path of $l$ vertices earns at least $360l-55.5(l-1)$. It earns strictly more than $360l-72(l-1)$ whenever it has an arc.

On a cycle of length $l\ge2$ we need to allow a further loss for the first two ranks. We can bound the **entire** additional loss from any two consecutive arcs. Here is the full rule used for the finite check. Suppose $D$ has full row rank. For consecutive off-diagonal blocks $X,Y$ put
$$
 b(D,X,Y)=\dim\big(\{uX:\ uD\in\operatorname{row}Y\}\cap\operatorname{row}D\big).
$$
This bounds the left nullity of the cycle with diagonal $D$. Indeed a left null vector has consecutive equations $u_{i-1}D=u_i X,\ u_i D=u_{i+1}Y$. Its value $u_iX$ is in the displayed space. This value determines $u_{i-1}$, then the preceding entry, and so determines the entire vector by going around once. This argument also applies when $l=2$.

For a consecutive pair $e,f$ add
$$
 b(PG,PN_e,PN_f)+
 b((GQ)^\top,(N_f Q)^\top,(N_e Q)^\top)
$$
in tests 1 and 4. In test 2 take only the first term since it is ordinary rank. Test 3 has already been counted. For reproduction, form the left kernel of the vertical stack of $D,Y$, take its first $\#\operatorname{rows}(D)$ columns as $Z$, then use
$$
 b=\operatorname{rk}(ZX)+\operatorname{rk}(D)-
                     \operatorname{rk}\binom{ZX}{D}.
$$
Multiply by the main weights and **sum** over all eight symmetries, reversing the pair exactly when transposing. Call the result $B(e,f)$. The cycle earns at least
$$
                       (360-55.5)l-\min B(e,f)/8 ,
$$
where the minimum is over consecutive pairs on the cycle. To beat $288l$ it suffices to have a pair with $B<132l$.

The [sixteen by sixteen table](../artifacts/campaign53/tradeoff.json) has maximum 576, settling $l\ge5$. For shorter cycles the pairs with $B\ge264$ are the four loops on $0,5,10,15$ and
$$
(0,8),(1,5),(4,0),(5,13),(10,2),(11,15),(14,10),(15,7).
$$
Only the loops can occur on a closed walk all of whose pairs belong to this list. Thus the remaining twelve cases consist of a repeated identical arc, at lengths two, three and four. Direct evaluation gives respectively $627.5$, $975.5$ and $1323.5$ at each orientation of the corner. All exceed $288l$.

Adding the components, the main cost for $q$ blocks and $h$ edits is at least $360q-72h$, with equality requiring only isolated intact blocks and genuine deletions. Divide by 108 to obtain (1).

## Equality and the limits of the result

Suppose $7R+6k=24m$. All the inequalities leading from (1) must be tight, including $F=E$. Write $R'=R+F$. Only intact blocks and genuine deletions remain after the undos. We have
$$
 3R'=10q-2h,\qquad
 2(R'+h)\ge7q,\qquad
 20R'\ge66(q-h)+54h .
$$
The second inequality applies the original dimension count to these $q$ blocks. The last uses the second weights on just the two possible components. Substitution forces $h\ge q/2$ and $h\le q/2$, respectively. Thus $h=q/2$, $2(R'+h)=7q$, and
$$
 g=2(R+k)-7m=2(R'+h+4p)-7(q+p)=p .
$$
Since $2p+F\le2g$, no undos were used. This proves the claimed support classification, including $q=0$. Pairing each one-deletion block with one intact block proves the converse.

The lower proof is specific to products over the binary field and coefficient systems reducing to it, such as the integers. No rational or complex lower bound follows from this reduction. The construction imposes no signs beyond integral coefficients, and works over the integers before reduction. When $7R+6k>24m$ there is no support classification here. In particular one cannot infer a pairing of every optimal scheme after rounding.

The [executable tables](fiftythree/tradeoff.py) use eight times the displayed prices for symmetry averages, keeping the arithmetic integral. They also check signed constructions for every budget $0,\ldots,4m+1$ at $m=1,\ldots,20$. The proof for all sizes uses the component and dimension arguments above.
