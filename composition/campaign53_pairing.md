# Campaign LIII · Which products are actually paired?

[Campaign](campaign53.md) · [Mix the products](campaign53_figures.html#products) · [Sharp edit price](campaign53_tradeoff.md) · [Certificates](../artifacts/campaign53/tradeoff.json) · [Calculation](fiftythree/_pairing.py)

This note continues the equality case of the [product bound](campaign53_tradeoff.md). Recall that $R$ products and $k$ arbitrary changes for multiplication of size $2\times2$ by $2\times m$ obey $7R+6k\ge24m$ over the binary field and over the integers. Assume **equality before rounding**. The deleted blocks and the changed corners are specified throughout.

* Over the integers the replacing values are forced as well as their positions. Every change replaces a one by **zero**. Every optimal binary list at this equality admits a [term-by-term integral lift](#5-every-binary-list-at-equality-lifts-to-the-integers).
* Over the binary field group together the products with the same four-bit short label by adding their matrices on the two long axes. **Every such list of grouped matrices splits into the six-product pairs** from the construction, up to a common change of basis on the intact blocks. This includes arbitrarily mixed choices of missing corners.
* The individual products can be inseparable under every common change of block basis. Already on four blocks we give an integral example with twelve products. Over the binary field there is an exact count of the possible lists. With increasing size, the proportion that remain connected tends to one uniformly in the choices of corners.

These are results for the given tensor in the equality case. Counts are for a fixed edited array and ignore permutations of the product list. We do not identify lists under changes of basis when counting them.

## 1. Which factors can meet a leaf?

By the [support result](campaign53_tradeoff.md#equality-and-the-limits-of-the-result), reduction modulo two leaves $p$ zero blocks, $h$ intact blocks and $h$ blocks with a single genuine deletion each. Here $m=p+2h$, $R=6h$, $k=4p+h$. Restrict to the $2h$ surviving blocks. Every one of the $6h$ terms is still needed, since adding the $h$ missing products gives an exact scheme and the dimension bound is $7h$. In particular both long flattenings have full dimension $4h$ from their supports. Each set of products of two of the three legs is linearly independent. Otherwise one could eliminate a term by changing the remaining leg. It follows that all long factors vanish on the $p$ zero blocks. We omit those blocks.

Use row order $00,01,10,11$ as bit indices $0,1,2,3$ with the least significant bit first. For a missing position $v=(i,c)$, the remaining entry in its column has short unit $A_v=e_{1-i,c}$, and the remaining entry in its row has short unit $B_v=e_{i,1-c}$. The corresponding input $c$ and output $i$ are called leaves. The other input and output in that block are the central coordinates. Their intersection is the center. A product has short label $s\ne0$, input covector $b$ and output vector $w$.

**Leaf rule.** If $b$ uses a leaf input of type $v$, then $s=A_v$. If $w$ uses a leaf output of type $v$, then $s=B_v$. Exactly $2h$ products have a one-bit label. They are precisely the products touching any leaves.

To prove this, choose any $h$ products whose output restrictions form a basis on the leaf outputs. Kill them by substituting the leaf outputs as in the [four tests](campaign53_tradeoff.md#the-single-product-and-block-calculations). This means mapping the output space to the remaining coordinates, fixing those coordinates and choosing the images of the removed basis vectors to kill the selected products. The leaf input slices are unchanged because they have no leaf output. Now choose any basis of the leaf input restrictions among the remaining products and kill these $h$ products as well. This works also in the other order.

Each surviving product has a vector of 32 integer costs, one for each of the four tests and each of the eight symmetries, **before** the restrictions on the observed matrices. All main weights are positive. The lower proof uses at most $108$ per surviving product on average, and the demanded average is exactly
$$
             360h+72h=108\cdot4h .
$$
Thus no singleton label survives, since its price is strictly lower. In every test and orientation the sum of the pre-restriction costs of the survivors is fixed by the intact blocks and centers. Consequently changing just one pivot in either basis must exchange two products with identical cost vectors. The [fifteen vectors](../artifacts/campaign53/tradeoff.json) distinguish all labels except the single class $\{6,9,15\}$. This class spans no one-bit vector, even allowing linear combinations.

Keep the output basis fixed. For an input pivot $j$ take the dual leaf vector $x_j$ evaluating to one at that pivot and zero at the other input pivots. Every remaining product whose input is nonzero on $x_j$ can replace $j$ as a pivot, so they all have its cost vector. The actual slice has a short unit $A_v$ on each central output selected by $x_j$. Thus the class must span each such unit. It is the singleton label $A_v$, the same on the support of $x_j$. The dual basis therefore splits by the labels of the leaves. Any remaining input covector can be nonzero only on the part with its own label.

For a product touching a leaf input one can always choose the output basis to avoid it. If this were impossible, a linear combination of leaf output rows would select that product alone. Its restriction to the leaf inputs would be nonzero, contradicting the zero leaf-by-leaf rectangle. This proves the input rule and interchanging the sides proves the output rule. All $2h$ pivots are consequently singletons, and none of the other products can be one.

## 2. Why doubling a one is impossible over the integers

We first check the fully changed blocks before removing them. The surviving $2h$ blocks need all $6h$ products even over the rationals. Adding the $h$ single-cell corrections gives the $7h$ lower bound by the dimension argument, which holds in every characteristic. If any of the other blocks were nonzero, eliminate one product by substitution on an input there and project onto the surviving outputs. The cross blocks are zero, so the surviving array would be unchanged, a contradiction. Thus all fully changed blocks really vanish.

For a single change $1\mapsto z$, no prime divides the nonzero integer $1-z$. Otherwise reducing modulo that prime and correcting the other $h-1$ entries would give an exact scheme with fewer than $7h$ terms. Thus $z$ is zero or two. But in the integer sum for this cell each product has at least **two even factors**. Indeed if either long entry is odd, the leaf rule forces its own one-bit short label modulo two. The other long entry must be even because $A_v\ne B_v$. The short entry at the missing corner is also even. If both long entries are even we are already done. Hence $4$ divides $z$, proving $z=0$.

This resolves a distinction the binary support test alone leaves open. The rest of the classification concerns products over $\mathbb F_2$.

## 3. Grouping by short labels

We give details of the linear algebra because dropping the shared input and output coordinates can suggest spurious alternatives. Assume $h>0$. Group identical short labels, writing their matrices as sums of $wb^\top$ with $b$ represented as a column. Each group has rank its size by minimality. Our three long coordinate sets in order are

* $K$, the $2h$ coordinates of the intact blocks, ordered by bit then block,
* $C$, the $h$ central coordinates in the edited blocks,
* the $h$ leaves of the edited blocks.

Use the same names independently on both sides. Labels with two adjacent bits are **sides**, the three-bit label missing position $v$ is called a **triple** of type $v$. The remaining labels $6,9,15$ will be kept together for now.

There are exactly $2h$ side products, $h$ triples and $h$ others among the $4h$ nonsingletons. Indeed the first test alone demands $24h+6h=30h$. Sides cost seven and the rest eight in that test after averaging, giving $2h$ sides. The third test sees exactly the triples after elimination and demands $h$.

Write $\ell=(I\ I)$ of size $h$ by $2h$, with ordinary identity matrices throughout. The scalar readings given by dot products with masks **6, 9 and 15** each have rank equal to the number of active products on the original array. For 6 or 9 an intact block costs two. In an edited block either both leaves contribute and the center test costs zero, or neither contributes and the center costs one. For 15 the intact rank is one and both leaves contribute in each edited block. These counts agree with the ranks by inspection of the two-by-two blocks. The required tightness after elimination follows from tests 2 and 3. At each scalar reading the active output vectors are therefore independent and so are the active input vectors.

For a short bit $v$, let $S_v$ be the singleton matrix. It has prescribed leaf input columns going to their central outputs, and prescribed leaf output rows from their central inputs. Its rank is exactly the number of these columns plus rows. Indeed this is a lower bound from the zero leaf rectangle, and the sum of the bounds is $2h$. Thus $S_v$ vanishes on $K\times K$. Its $C\times K$ part has rows only at blocks with $A=e_v$, since the other non-leaf columns contributing in rows without a leaf input would increase rank after the leaf pivots. Dually the $K\times C$ columns occur only where $B=e_v$. The same pivots show a $C\times C$ entry at $(j,l)$ can occur only if $A=e_v$ in block $j$ or $B=e_v$ in block $l$.

### The triples and sides

On mask 15, triples and singletons are active. On $K\times K$ the triples alone have sum $\ell^\top\ell$. As there are $h$ triples, their two sets of restricted factors are bases of the corresponding all-ones subspaces. Consequently there are $h$ by $h$ matrices $X,Y$ and complementary idempotents $H_v$ such that the type-$v$ triple group on $K,C$ is
$$
              \binom{\ell^\top}{X}H_v\begin{pmatrix}\ell&Y\end{pmatrix}.
$$
Indeed the $h$ columns and rows on the copies of the all-ones subspace multiply to $I$, so form inverse bases. Restricting to particular columns and their dual rows gives $H_v$. They sum to $I$ and $H_vH_w=0$ for $v\ne w$. The total singleton matrices on $C\times K,K\times C$ are therefore $X\ell,\ell^\top Y$, by the zero cross entries of mask 15.

For $t=6,9$ let $H[t]$ sum the $H_v$ with bit $v$ in $t$. All sides are active on both masks, and the active triples on mask $t$ have $v$ in $t$. No labels $6,9,15$ contribute. Mask 9 on $K\times K$ gives the sum of all sides there as
$$
                 G=I_{2h}+\ell^\top H[9]\ell,\qquad G^2=I_{2h}.
$$
So the $2h$ sides also give bases on $K$. Write their aggregate on $K,C$ as
$$
                 \binom{I}{U}G\begin{pmatrix}I&V\end{pmatrix}.
$$
The individual side groups replace $G$ by $P_s G$, where $P_s$ are complementary idempotents, by the same basis argument.

For each edited block $j$ let $t_j$ be the mask 6 or 9 containing its missing bit. Form $X_*$ by keeping row $j$ of $XH[t_j]$ and $Y_*$ by keeping column $j$ of $H[t_j]Y$. At row $j$ of $C\times K$, mask $t_j$ has no singleton contribution. Thus $UG=X_*\ell$, giving $U=X_*\ell$ since $\ell G=\ell$. Likewise $V=\ell^\top Y_*$. The side sum on $C\times C$ vanishes since $\ell\ell^\top=0$.

For $j,l$ with the same $t_j=t_l=t$, mask $t$ on $C\times C$ now gives $(XH[t]Y)_{jl}=[j=l]$. Indeed neither of the relevant singleton leaf labels is active there. For opposite masks $H[6]H[9]=0$. Hence
$$
                              X_*Y_*=I_h .
$$
Change the common basis of the intact blocks by $X_*$ on outputs and its inverse on inputs, identically on both bits. This preserves the array. We now have $X_*=Y_*=I_h$ and $H[t]$ is the diagonal selector of edited blocks with missing bit in $t$, since $X_* H[t]$ selects exactly those rows of $X_*$ before the change.

### The last $h$ products all have label 15

Let $D_v$ sum the matrices of the products with labels $6,9,15$ containing bit $v=(i,c)$. Use superscripts for the submatrices of a group. Write $J_i$ for the inclusion of $h$ coordinates in bit $i$ of $K$. Write $\Delta_{A,v}$ and $\Delta_{B,v}$ for diagonal selectors on the edited blocks according as $A=e_v$ or $B=e_v$ there.

Add $\ell$ times the $K$ rows of bit $v$ to its $C$ rows. The side terms cancel because $U=\ell$. The target on these rows against $K$ is $J_c^\top$. The triples active in bit $v$ use $I+H_v$. Thus
$$
 D_v^{CK}+\ell D_v^{KK}
       =J_c^\top+\big(\Delta_{A,v} X+X(I+H_v)\big)\ell.               \tag{1}
$$
Dually,
$$
 D_v^{KC}+ D_v^{KK}\ell^\top
       =J_i+\ell^\top\big(Y\Delta_{B,v}+(I+H_v)Y\big).              \tag{2}
$$
Multiplying (1) on the right by $\ell^\top$ gives $I$. Hence every $D_v$ needs $h$ products. With only $h$ available, each contains every bit. **All have label 15**. Denote the common matrix by $D$.

Compare (1) at the two rows of a fixed column $c$. Since the left side is unchanged,
$$
           X(H_{0c}+H_{1c})=\Delta_c X ,
$$
where $\Delta_c$ selects missing column $c$. Comparing (2) along a row gives $(H_{i0}+H_{i1})Y=Y\Delta_i'$ for the missing-row selector $\Delta_i'$. Multiply the first identity on the right by $H[t]$ and retain the rows with $t_j=t$. There $XH[t]$ is the corresponding part of the identity. Doing this for both masks shows that $H_{ic}$ itself is the diagonal selector of missing corner $(i,c)$. Thus
$$
             X=I+L,\qquad Y=I+M.
$$
Here $L$ can have entries only between different missing rows in the same column, and $M$ only between different missing columns in the same row. This uses $X_*=Y_*=I$ on matching masks.

### The remaining coupling vanishes

Let $B_0$ select from $K$ the missing **column** of each edited block in the matched ordering, and $A_0$ inject into its missing **row**. The right sides of (1) and (2) are now
$$
                 B=B_0+L\ell,\qquad A=A_0+\ell^\top M.
$$
For example in a given row of (1) use the bit $v$ in the column opposite its missing column. The $\Delta_{A,v}$ and $XH_v$ terms there vanish. Adding the corresponding row of $\ell$ exchanges the two columns. These identities also give $B\ell^\top=\ell A=I$.

The $K$ parts of the input factors of $D$ span the rows of $B$ by (1), and the corresponding outputs span the columns of $A$ by (2). Both ranks are $h$. Thus $D^{KK}=A N B$ for some invertible $N$. Let $P_{ic}$ sum the two side idempotents containing bit $(i,c)$, namely its row and its column. The $K\times K$ equation for this bit is
$$
 P_{ic}=\left(J_iJ_c^\top+\ell^\top(I+H_{ic})\ell+A N B\right) G .
$$
Use coordinates $(x,y)$ on $K$ given by $A_0 x+\ell^\top y$. Let $r_i,c_c$ be the diagonal indicators that the missing row differs from $i$ and the missing column differs from $c$, respectively. In these coordinates the displayed equation becomes
$$
 P_{ic}=
 \begin{pmatrix}c_c&0\\r_i+c_c&r_i\end{pmatrix}
 +
 \begin{pmatrix}NL&I+N\\ MNL&MN\end{pmatrix}.                        \tag{3}
$$
Indeed $G$ exchanges the two bits just when the missing row and column coincide, so $J_c^\top G$ reads $c_c x+y$, and $BG$ reads $Lx+y$. The operator $J_i$ has coordinates $(I,r_i)^\top$ in block notation. Also $I+H_{ic}=r_i+c_c+r_ic_c$.

All $P_{ic}$ commute, being sums of complementary idempotents. Changing just $c$ adds the matrix $\left(\begin{smallmatrix}I&0\\I&0\end{smallmatrix}\right)$. This commutes with the first matrix in (3). Its commutation with the second forces $N=I$ in the upper right, then $ML+M=L$ in the lower left. But $ML$ joins blocks differing in **both** missing bits, so the three supports are disjoint. Thus $L=M=0$.

This determines every grouped matrix. In detail $D^{KK}=A_0 B_0$, the cross parts vanish by (1) and (2), and rank $h$ forces $D^{CC}=0$. The side projectors are recovered by multiplying the $P_{ic}$ at the two bits on that side. The triple projectors and $X,Y$ have been determined. Subtracting these groups from each short slice leaves its singleton. All operators in the matched ordering are now diagonal on the index of the block pair. By minimality each group has exactly its matrix rank in products. Each pair has the grouped matrices of the [signed six-product example reduced modulo two](../artifacts/campaign53/tradeoff.json), with rows or columns exchanged to put the deletion at $v$. Indeed that construction satisfies all the equations and for one pair the basis normalization is trivial.

Conversely every common invertible change on the intact blocks gives a valid list of grouped matrices. These choices are distinct, since $X_*$ is recovered from the triple groups. Thus exactly $|\mathrm{GL}_h(\mathbb F_2)|$ grouped lists are possible.

## 4. Counting and detecting inseparable product lists

Let $d_v$ be the number of deletions at $v$, summing to $h$. For each $v=(i,c)$ put one occurrence of each of these six labels in a list and repeat the list $d_v$ times.

* $A_v,B_v$.
* The side in row $1-i$ and the side in column $1-c$.
* The triple missing $v$, and label 15.

Write $n_s$ for the resulting counts and set
$$
       g(j)=\prod_{a=0}^{j-1}(2^j-2^a),\qquad f(j)=g(j)/j!,\qquad
       U(d)=\prod_s f(n_s).
$$
The empty products are one. **There are $g(h)U(d)$ unordered binary product lists.** For a fixed collection of grouped matrices the count is $U(d)$, since each rank-$n_s$ matrix has $g(n_s)$ ordered minimal outer-product decompositions. Choose any ordered basis of the column space, which fixes the row factors. No two terms are identical. These choices are independent for different labels. This also proves that the binary six-product pair is unique for one prescribed deletion.

### A criterion invariant under common basis changes

Connect two products when some block vector of the input covector of one pairs nontrivially with a block vector of the output of the other, in either direction. Here each covector and vector has two block components, one for each bit. The test is invariant under any common change of block basis acting dually on the input. A connected graph cannot split into two separate block calculations in any such basis.

Conversely, distinct connected components have mutually orthogonal input and output spans in this pairing. Together both families span, since both long flattenings have full dimension. Their block spans thus give direct sums paired component by component. To see the form of each summand, take its output projection along the other summands. It commutes with every block matrix obtained by fixing a short bit and one bit on each long axis of the tensor, and of every group. The tensor alone distinguishes the intact subspace and all four missing corner types by the diagonal selectors of surviving entries. The projection consequently preserves those five subspaces. In the matched basis the total triple group between the intact and central coordinates identifies the action on the intact indices with that on the edited ones. Explicitly its $C\times K$ part is $\ell$. The sum of its two output bits on the edited blocks selects $C$ because triples have zero leaves. Taking either intact input bit then gives $I$. Thus on both sets of blocks the projection uses the same direct sum of projections within the four corner types.

It follows that for a fixed matched list the number splitting into individual pairs is exactly
$$
                               \prod_v f(d_v).
$$
Choose an unordered basis of lines within each type on the edited side and take the corresponding lines on the intact side. The grouped matrices split along these lines by (3), and on each pair the six individual products are forced. Conversely the components recover the chosen lines, so these lists are distinct.

| Missing corners on two blocks | All lists at one fixed grouping | Split | Connected |
| --- | ---: | ---: | ---: |
| Same | 729 | 3 | 726 |
| Adjacent | 9 | 1 | 8 |
| Opposite | 27 | 1 | 26 |

The [checker](fiftythree/_pairing.py) recovers the grouping on all 340 ordered corner assignments through four pairs with a seeded choice of changes of basis. It enumerates all lists in this table and tests the graph. It gives an integral example by taking two identical signed pairs and mixing just one common short label. In that group replace $b_1$ by $b_1+b_2$ and $w_2$ by $w_2-w_1$. This preserves the tensor exactly. The graph on twelve products is connected even modulo two. Every nonzero binary contraction here is a nonzero integer, so no common rational block basis splits that signed example either.

### How typical is a connected list?

Write $G(d)=\prod_v g(d_v)$. For a fixed matched grouping let $C(d)$ count connected lists. Every list has a unique decomposition into connected components. Choosing an ordered decomposition of each type space into subspaces of dimensions $a_v,b_v$ with $a+b=d$ costs $G(d)/(G(a)G(b))$ choices by counting ordered bases. Each restriction again has the same matched matrices on its subspaces. This proves the formal series identity
$$
               \sum_d \frac{U(d)}{G(d)} x^d
                 =\exp\left(\sum_{d\ne0}\frac{C(d)}{G(d)} x^d\right).
$$
Indeed the $j!$ in the exponential forgets the ordering of the components. No uniformity assumption on their shapes is needed.

For a uniform random list the probability of a nontrivial split of a specified shape $a+b=d$ is at most
$$
              \frac{G(d)}{G(a)G(b)}\frac{U(a)U(b)}{U(d)} .
$$
For $l,r\ge0$, $g(l+r)/(g(l)g(r))$ lies between $2^{2lr}$ and $4\cdot2^{2lr}$. Write $g(n)/2^{n^2}=\prod_{i=1}^n(1-2^{-i})$. The initial product exceeds $1/4$ since the first factor is $1/2$ and the rest have product strictly above $1-\sum_{i\ge2}2^{-i}=1/2$. Cancel the shorter prefix to obtain both inequalities. Also $\binom{l+r}l\le2^{lr}$ by recording all cross comparisons in a shuffle of two ordered lists. Hence $f(l)f(r)/f(l+r)\le2^{-lr}$.

Two lists of the six labels have six labels in common for equal corners, two for adjacent corners and three for opposite corners. Thus if $j=\sum a_v$,
$$
 \sum_s n_s(a)n_s(b)-2\sum_v a_v b_v\ \ge\ 2j(h-j).
$$
Summing the preceding bound over all possible proper splits gives a disconnection probability at most $4^4(h+1)^4\,2^{-2(h-1)}$ for $h\ge2$. The estimate becomes useful at large $h$. The finite counts above are exact. In the [archive](../artifacts/campaign53/tradeoff.json), `pairing.counts` gives the corner counts $d$, the number $g(h)$ of groupings, then $U(d)$, the split count, $G(d)$ and $C(d)$ for one grouping, keeping one representative per square symmetry through eight pairs. Thus almost every product list is connected in this model, even though its grouped matrices always admit pairing.

## 5. Every binary list at equality lifts to the integers

Given **any** optimal binary list with $7R+6k=24m$, one can choose integer vectors reducing to its specified factors term by term, with exactly the same edited array over the integers. This strengthens the existence of one signed construction per support. The [algorithm](fiftythree/_pairing.py) takes the edited blocks first and the intact blocks second after the zero blocks have been removed. Restore any removed blocks by zero padding. For $h=0$ the empty list suffices.

1. Compute $X_*$ from the triple groups and change the common basis to align the intact blocks. By Section 3 all the grouped matrices now equal those of the independent pairs.
2. Use the integral six-product construction on each pair, exchanging rows and columns according to the missing corner. Normalize each short vector by making its first nonzero coefficient positive, transferring the sign to a long leg. **Equal binary labels now have equal integer short vectors.** The singleton is a unit, each side is a difference, the three-bit label fixes the corner and the four-bit label is $(1,-1,-1,1)$. This is where lifting the groups independently requires a check.
3. For each label, let $W,B$ list its signed output columns and input rows. The specified aligned binary factors in the requested order must be $\bar W L,L^{-1}\bar B$ for a unique invertible binary $L$, by rank and equality of the grouped matrices. Lift $L$ to a unimodular matrix and act by it and its inverse over the integers. This preserves $WB$ exactly. Do this for every label.
4. Undo the common change of intact block basis by a unimodular lift of $X_*$. This preserves the edited array since the affected blocks are intact. The result has the prescribed reduction, including order.

To lift an invertible binary matrix of order $l$, reduce it by pivot swaps and row additions. The same operations over the integers are unimodular. Their inverse product lifts the given matrix. In either direction, a stage using one pivot row changes each other row at most once while keeping the pivot fixed. Starting from the identity, the largest absolute row sum is thus at most $2^l$ after all stages. Every group size is at most $h$. Each long coefficient in the construction is consequently bounded in absolute value by $(h2^h)^2$, allowing for both matrix actions. This gives linear bit length per coefficient. No bound independent of $h$ or classification of all possible integer lifts is asserted.

The [inverse rows](../artifacts/campaign53/tradeoff.json) record the number of pairs, number of corner assignments, histogram of connected-component counts and histogram of largest absolute coefficients for one seeded basis experiment per assignment. Every one of the 340 lifts is checked for its exact signed tensor and every individual binary vector. The maximum absolute coefficient seen was seven. The [tests](../test_composition53.py) independently verify all binary basis cases through order three and mix the four distinct corners in a reversed list.
