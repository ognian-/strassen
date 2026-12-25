# Campaign LIII · Which cells pay for a missing product?

[Report](campaign53.md) · [Search and simultaneous tests](campaign53_search.md) · [XLV four boxes](fortyfive/boxes4.py) · [XLVI five boxes](fortysix/boxes.py) · [Finite checks](fiftythree/rigidboxes.py) · [Evidence](../artifacts/campaign53/rigidboxes.json)

**Update.** The [four partially observed matrices](campaign53_tradeoff.md) now give the exact product count at every edit budget, including $k(m)=\lceil5m/3\rceil$ for all sizes. The bounds below show the route to that result and give independent checks. The full-support variant is separate.

Write $T_m$ for the coefficient array of $2\times2$ by $2\times m$ multiplication. A box is one binary product, an outer product of three vectors. Let $k(m)$ be the minimum Hamming distance to a sum of at most $2m$ boxes. All $16m^2$ positions may be edited, including every zero. There is no common-basis restriction, no assigned direction for each product and no assumption about signs in lifting to integers. Put

$$
 T_m=\sum_{i,c=0}^1\sum_{j=1}^m e_{ic}\otimes b_{cj}\otimes w_{ij}.
$$

We call $j$ the block. The measures below charge actual cells, independently of any software used to test a proposed support. Since one integral product reduces to at most one binary product, the lower bounds also apply to sums of integral products with arbitrary integral corrections on the selected cells. Our upper bounds use signed integer products and unit corrections.

* Requiring **both** long sides of the binary sum to retain dimension $2m$ makes the answer exactly $2m$.
* Without the support requirement we obtain
  $$
  \left\lfloor\frac{76m}{47}\right\rfloor+1\le k(m)\le
  \left\lceil\frac{5m}{3}\right\rceil\qquad (m>0).
  $$
  The proof first gives $k(m)>8m/5$, then [a separate eight-block argument](#closing-the-eight-block-gap) and [the uniform improvement](#a-uniform-improvement). Together they give the first ten values $2,4,5,7,9,10,12,14,15,17$ and settle 12, 13, 15 and 18 blocks. Already at three blocks the support distinction matters.

These are deductions in the course of testing the old search. We make no priority claim. The proof uses the rank argument of [Shitov](https://www.researchgate.net/publication/413758894_Determining_the_tensor_rank_of_2_2_m_matrix_multiplication_with_GPT-56_Sol), in [Yang, §2, in particular Lemma 3 and Remark 4](https://arxiv.org/pdf/2609.14393#page=2). We give the dimension argument explicitly to show where the additional coordinate constraints enter. The general rank estimate alone gives $\lceil3m/2\rceil$.

## The paired swaps

Contract the short dimension on the diagonal and separately on the off-diagonal. In the unmodified tensor the two matrices are $I,P$ with $P$ interchanging the two positions of each block. Each edit affects just one entry in one of these two projections. Cancellations can reduce the observed bill.

With full support, the $2m$ input and output factors must each be a basis. Consequently the edited contractions $A,B$ have a **common inner inverse** $C$ with $ACA=A$ and $BCB=B$. Indeed in the two bases they are diagonal with binary coefficients. Insert the inverse changes of basis between them.

**Lemma.** For any fixed-point-free involution $P$ of $2m$ positions this pair of identities costs at least $2m$ changed entries. The lemma itself works over every field.

Call position $j$ clean if column $j$ of $A$ and column $Pj$ of $B$ are unchanged. In each block with at least one clean position pick one. Let $y$ sum their unit vectors. Both images contain $y$, so $x=Cy$ satisfies $Ax=Bx=y$. Write $A=I+E$, $PB=I+F$. Hence

$$
 Ex=y-x,\qquad Fx=Py-x.
$$

In a picked block the right sides differ at each of its two coordinates, costing at least two entries in those rows. In an unpicked block where $x$ is nonzero, at one coordinate both right sides are nonzero, again costing at least two entries. Count only entries multiplying a nonzero coordinate of $x$. Every remaining block is unpicked and both its $x$ coordinates vanish. Its two positions are dirty, costing two entries in the columns of that block. Those entries have been excluded from the row count. This proves the bound, including $y=0$.

Keep just one permutation of two cells in each block. This attains $2m$ with full outer support. Alternating the permutations keeps the short side full too for $m\ge2$.

For $m=2$, [exhaustion](../artifacts/campaign53/rigidboxes.json) of the two projected arrays on 32 bits first finds consistent systems at four changes, with 444 such patterns. Replacing the two swaps by a four-cycle allows three. Also a projected pair alone can lose support. For example, leave one two-position block unchanged and in the other erase three of the four ones. The first pair $(I_2,P_2)$ uses three products, since $I_2=E_{11}+E_{22}$ and $P_2=I_2+J_2$ with $J_2$ all ones in the binary field. The other pair needs one. Four products suffice even though no common inverse exists. Recovering the full four-row tensor requires another argument.

## Counting corrections in the rank proof

Fix $k$ distinct corrections. Combine the proposed $2m$ products with the corrections to obtain an exact scheme with $r\le 2m+k$ products. Remove zero terms. All $k$ correction products remain distinguished even if they can cancel a term in the proposed scheme. Extend scalars to an infinite field of characteristic two. In generic bases on the two small ports write

$$
 AB=W D(A)\mathcal B(B).
$$

The diagonal records the $r$ linear readings of $A$, the map $\mathcal B$ the readings of $B$, and $W$ the output columns. The basis change can be made so $D_{00}=D(e_{00})$ is invertible. Every nonzero linear reading is nonzero on some rank-one matrix, so finitely many proper zero sets can be avoided at once. Require every original coordinate of the basis vectors and dual vectors to be nonzero too. The long index $j$ keeps its original basis. We have $H=\ker W$ of dimension $r-2m$ and $\mathcal B$ injective by the identities for all inputs.

Let $U$ denote the $m$-space of second rows in these new coordinates. For $x\in U$ let $\bar x=e_{01}x$. Set $Qx=D_{00}\mathcal B(x)$. The following linear map has image in $H^2$ and is injective.

$$
 (x,y,z)\ \mapsto\
 (D_{10}\mathcal B(x)+Qy,\ D_{01}\mathcal B(x)-D_{00}\mathcal B(\bar x)+Qz).
$$

For a zero image multiply the first equation by $D_{01}$ and subtract the second times $D_{10}$. Cancel $D_{00}$ and apply $W$. The contribution from $\bar x$ gives $x$, supported in the second row, while the other contributions are in the first. Thus $x=0$ and injectivity of $Q$ finishes. The codimension of the image in $H^2$ is

$$
 g=2r-7m\le 2k-3m.
$$

We will charge this codimension twice, with the input and output interchanged for the second count.

### The projection on the specified terms

Use the original coordinates to describe a correction as $(e_{ic},b_{d j},w_{a l})$. Group the $k$ corrections by input block $j$, with sizes $t_j$. In group $j$ we say the code $(i,c)$ is supplied when a correction uses $(e_{ic},b_{c j})$, with any output. An output position $(i,j)$ is covered if both codes $(i,0),(i,1)$ are supplied. Let $a_j\le2$ count covered positions. Let $b_j$ be one if some covered position has a code supplied **exactly once**, to an output other than that position. Use zero otherwise.

Project $H$ to these $k$ product coordinates. The codimension of the projection in the $k$-space equals the dimension of output functionals whose pullbacks through $W$ use only these products. This follows by taking the annihilator, since $W$ is surjective. A functional in that space vanishes off the covered positions. Indeed for each $c$ the coefficient tested on $(e_{ic},b_{c j})$ has to give the value on $w_{ij}$. A wrong unique supply forces this value to equal that of the other output. Choose one such equality per flagged group. These equalities cost at least $\sum b_j/2$ independent dimensions among the covered positions. Direct the edges from the selected positions. Sources are distinct with no self-edge. In each component at most one edge is redundant, and a directed cycle has length at least two. A target outside the covered set just pins its component to zero. Consequently the projected dimension is at least $k-\sum a_j+\sum b_j/2$.


Now project the injective map to the same coordinates of $H^2$. The group $j$ uses just $x_j,y_j,z_j$. After dividing by its nonzero $Q$ weight, a correction contributes two readings

$$
 (d_i x_j+y_j,\ h_{cd}x_j+z_j).
$$

To see the coefficients explicitly, write $v_0,v_1$ for the columns of the middle change of basis and $p_0,p_1$ for the rows of its inverse. The ratio $d_i$ is the ratio of the two outer basis columns at $i$. We have
$$
 h_{cd}=\frac{p_{1c}}{p_{0c}}-\frac{v_{0d}}{v_{1d}}.
$$
The inverse of a two by two matrix gives $p_{1c}/p_{0c}=-v_{0,1-c}/v_{1,1-c}$. Thus $h_{00}=h_{11}$. Each covered position supplies two identical normalized pairs, with disjoint choices for distinct positions. The projected map in group $j$ has rank at most $\min(3,2(t_j-a_j))$. Projecting a nested pair of subspaces cannot increase their codimension difference. We conclude that
$$
 g\ \ge\ \sum_j f_j,\qquad
 f_j=\max(0,2(t_j-a_j)-3)+b_j.
$$

Interchange the long sides and transpose the short matrix. The same proof gives $g\ge\sum f'_j$ with the respective counts $t'_j,a'_j,b'_j$.

### Coupling both sides

In block $j$, let $M$ be the subset of the four true entries actually corrected. In the reverse test it becomes the transposed subset. Define
$$
 d_j=3(f_j+f'_j)+2-t_j-t'_j .
$$
Then $d_j\ge0$. Equality requires either $t_j=t'_j=1$ or $t_j=t'_j=4$ and all four true entries corrected.

Here is a short check. For a side with counts $t,f$ use $3f+1-t$. For $t=0,1$ this gives 1 and 0. For two, the value is at least 2 unless one entire true output is corrected, in which case it is $-1$. Indeed the two codes have to be distinct and any wrong output triggers the flag. At three it is at least 1. At four it is at least 3 except for the four true entries, where it is zero. At five and above it is at least $5t-20$ by $a\le2$. If one side gives $-1$, the opposite side sees at least two corrections, including the two true positions in different rows of the transposed pattern. At two they cannot cover a row. At three the extra correction cannot be another true entry since the first side has just two. Any coverage therefore uses that wrong extra term uniquely and sets the flag. At four the full true case is impossible. These checks give the stated equality cases. [The independent small table](fiftythree/rigidboxes.py) allows arbitrary extra supplies of all four codes and an additional irrelevant code.

Now
$$
 0\le \sum d_j\le6g+2m-2k\le10k-16m.
$$
This already gives the weak bound $k\ge8m/5$.

## Excluding equality

Suppose $k=8m/5$. All the $d_j$ vanish. The completely erased blocks use all their edits internally. There are $m/5$ such blocks and $q=4m/5$ other blocks. On these others each input block and each output block receives one edit. The correction pattern is therefore a permutation of the $q$ blocks, with a choice among 16 labels $(i,c,s)$ on each arc. Here $i$ and $c$ select an output and an input within their respective blocks and $s$ selects one of the four short coordinates. After dropping the erased blocks the edited tensor must have rank at most $5q/2$.

### Detecting the cycles

Project the four short coordinates to three. Replace each resulting three-vector $z$ by the matrix of $v\mapsto z\wedge v$ in complementary bases, giving a $3\times3$ matrix of rank at most two. Apply this entry by entry to the $2q\times2q$ array. A product contributes rank at most two, so the resulting matrix must have rank at most $5q$.

On one untouched block the resulting $6\times6$ matrix has rank six for each of the six projections whose kernel is spanned by an invertible binary $2\times2$ matrix. For a fixed point with its one edit, the maximum rank across these projections is five in exactly four cases, precisely the deletions of a true cell. The other twelve give six. For a cycle of length two, twelve of the 256 label pairs give maximum eleven and 244 give twelve. These are tiny binary rank checks. In [the checker](fiftythree/rigidboxes.py) eliminate the highest set bit of each kernel vector $6,7,9,11,13,14$, send the other coordinates to the three unit vectors, then fill the off-diagonal blocks with the two prescribed wedge matrices. We may choose a **single** projection giving all the indicated lower bounds simultaneously over the infinite extension. For each desired minor the six binary examples certify a nonzero polynomial. Their product is still nonzero.

On a longer cycle of length $l$, omit one arc. The matrix is then block triangular with invertible diagonal. Restoring the arc costs at most two ranks, so at least $6l-2>5l$ remain. Different cycles use disjoint rows and columns. Thus every cycle is a fixed point and each edited block has lost precisely one true cell.

### The remaining paths

Each block now has three of its four products. Its two-by-two array has one leaf input and one leaf output meeting in the empty corner. Name the central surviving cell $C=e_{rc}$, its neighbour in the same row $A=e_{r,1-c}$, and the neighbour in its column $B=e_{1-r,c}$.

Eliminate all $q$ leaf inputs by substitution. Their slices are independent, with disjoint supports. In any decomposition one can choose $q$ products whose leaf-input coefficients are a nonsingular matrix. Substitute linear functions of the remaining inputs for these leaves to kill the chosen products. Only multiples of the corresponding $A_i$ are introduced along the remaining output rows. No leaf output changes. Hence the $q$ leaf outputs can be eliminated in turn, killing another $q$ products. In the remaining square the entries are
$$
 Z_{ij}=[i=j]C_i+u_{ij}A_i+v_{ij}B_j
$$
for arbitrary scalars of this elimination. It remains to lower-bound this tensor for **every** $u,v$.

Split a short vector $x$ into its two rows $x_0,x_1$ and replace it by the four-by-four map
$$
 K_x(v)=x_0\otimes v_1-v_0\otimes x_1 .
$$
Since $K_x x=0$, a product contributes at most three ranks. In block row $i$ project away the two output coordinates of $K_{A_i}$, keeping the other two. In column $j$ restrict the argument to the two coordinates in the kernel of $K_{B_j}$. Both arbitrary terms disappear. At each diagonal position $K_{C_i}$ takes the retained coordinates bijectively to the retained outputs, by the formula for $K$. Thus the restricted matrix has rank $2q$. The edited tensor needs at least $2q+2q/3>5q/2$ products. This proves strictness.

## Constructions

For three blocks erase all four cells of the last. On the first two use the [six signed products](../artifacts/campaign53/rigidboxes.json) under `upper` and restore the single entry $(e_{01},b_{10},w_{00})$ in zero-based indexing. They are obtained by changing the three small bases of a seven-product formula before removing one product. [The verifier](fiftythree/rigidboxes.py) multiplies the arrays over the integers. This gives five edits for six products. Combine independent triples and take the two-cell construction on any leftovers. This costs $5\lfloor m/3\rfloor+2(m\bmod 3)=\lceil5m/3\rceil$.

The original attempt to reach eight changes at $m=5$ took two seven-product formulas, asking each for two singleton products. Of 216 binary changes of the three two-dimensional bases, 168 give no singleton and 48 give just one. That calculation alone concerns the chosen formula. The strict lower bound treats arbitrary decompositions.


## Closing the eight-block gap

[Source](fiftythree/eight.py) · [Patterns, kernel spaces and trace checks](../artifacts/campaign53/eight.json)

Here $k=13$ would give $g\le2$ and $\sum d_j\le2$. Let $p$ count completely erased blocks with no external edits and let $q$ count blocks of type $(t,t')=(1,1)$. Retain the **least total** $d$ per pair, even if several choices attain it on different sides. At most two other blocks can occur. Equating the input and output totals to 13 gives the following possibilities. Every listed row spends all two units, so all intermediate inequalities in the dimension bill are tight.

| $p$ | $q$ | Other pairs |
|---:|---:|---|
| 2 | 5 | $(0,0)$ |
| 1 | 6 | $(3,3)$ |
| 2 | 4 | $(0,1),(1,0)$ |
| 1 | 5 | $(1,3),(3,1)$ |
| 1 | 5 | $(2,2),(2,2)$ |

To reproduce the list, take the local table above, form multisets of at most two positive entries with total at most two, and fill the remaining positions with $p$ and $q$. No larger coordinate than seven is possible from $f\ge 2t-7$ for $t\ge5$. One earlier pass retained just one orientation of each tied minimum and missed the last row.

In the second and fourth rows each side of size three has to cover one position with no flag, and the bound on the annihilator is tight. This requires the two **true** contributions to that position. Otherwise the coefficient test on its missing code gives a nontrivial equality with the other output positions, costing dimension. Thus the fourth row is impossible. The second requires three true deletions in the exceptional block, leaving an isolated product. Kill it by one substitution on its input, then project away its output. The remaining six blocks form an edited permutation as above with rank budget 15, excluded in the equality proof. For the last row each exceptional block must lose an entire row or column of true cells. The remaining two products in that block have independent inputs or independent outputs. Substitute twice on that side and project away the block on the other. Doing this for both leaves five blocks with rank budget 12 against the wedge minimum $25/2$.

### A partial permutation

In the two remaining cases we have six blocks, five edits, at most one per input block and at most one per output block. On the block labels they give a single directed path, possibly just an isolated vertex, and disjoint cycles. The three-dimensional wedge bound has capacity 32 and starts at $5\cdot6=30$. A vertex of the path adds one over that baseline, by triangularity. A false fixed point adds one. A two-cycle adds at least one, a three-cycle at least two by checking all $16^3$ labelings (28 give 17 and 4,068 give 18), and any longer cycle adds at least $l-2$.

Consequently, besides true deletions, we have one of the following.

1. An isolated block alone.
2. An isolated block and one false fixed point.
3. Two otherwise intact blocks with a single edit between them.
4. An isolated block and one two-cycle attaining 11.

### The twelve exceptional two-cycles

Only the last case requires the following kernel test. Equality holds in the 32-rank budget for a generic projection. The kernel of the projected matrix is then in the kernel of **each product**. Indeed the images of their wedge contributions must sum directly. The transposed statement holds too.

For each of the twelve labelings, and each binary short vector $s\ne0$, ask which four-bit restrictions $b$ of the input vector are possible. For a projection $P$ giving rank 11 on this component and a kernel vector $(v_1,\ldots,v_4)$, impose
$$
 (Ps)\wedge\left(\sum b_jv_j\right)=0.
$$
This is necessary at every binary specialization retaining the component rank, even if other components lose rank there. The assertion that stacking the product rows below this component has rank at most eleven is polynomial in the projection entries and holds generically. We first use the six invertible kernel directions to give the lower bound. If a binary specialization gives more than eleven, the case is already excluded. The code uses all fifteen coordinate eliminations retaining at least eleven.

Solve the binary equations, take the span over the fifteen $s$, and repeat for the transpose. For eight of the twelve labelings one side spans only three dimensions. The actual component needs four on each side. The other four labelings use the same corner on both arcs, with the corresponding true short label.

### The inverse trace test

After any leaf substitutions use the four-dimensional map $K$ and the indicated row and column restrictions. Suppose the resulting square $G$ is invertible of order $3r'$ and we have at most $r'$ remaining products. If $G=\sum G_s$, then the images of the $G_s$ are complementary three-spaces. The matrices $G_sG^{-1}$ are their projections and must each have trace $3=1$ over the binary field. This is impossible if
$$
 \operatorname{tr}(G^{-1} L(E))=0
$$
on **every unit tensor** $E$, where $L$ is the restricted matrix replacement. This last test is linear, covering every possible product. When $G$ is block diagonal, only the diagonal pieces need testing.

Each ordinary path of three true cells, after its two substitutions, supplies the two retained coordinates in the proof above. Each intact block supplies eight. An isolated false edit or a single off-block edit on two otherwise intact blocks still gives a full matrix. Test both orientations, transposing the short label as well when interchanging the long sides. In one orientation the whole family in cases 1 through 3 has zero traces. Concretely, in the stated horizontal $K$ convention the one exceptional edit gives nonzero traces only if its short row disagrees with the output row and its short column agrees with the input row. Transposition resolves these cases. The integer counts fit exactly. With $t$ true deletions the order is $8(6-t)+2t=3(16-2t)$.

For the identical two-cycle move its corner to $00$. Its coefficient on the two block labels is the all-ones matrix. Conjugate it to the matrix with just entry $(1,0)$ by $S=\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)$. The other three coefficients are identities. Eliminate the leaf input in the second block and the leaf output in the first. With $a,b,c,d=K_{00},K_{01},K_{10},K_{11}$ denoting the images of the four unit vectors, the surviving matrix before adding multiples of $c$ to the last row and $b$ to the middle column is
$$
 \begin{pmatrix}
 c&d&0\\
 a&0&b\\
 0&0&d
 \end{pmatrix}.
$$
Retain rows $1,3$ of the last row block and columns $0,1$ of the middle column block, numbering from zero, retaining all other coordinates. This kills the multiples. [The inverse of order ten](../artifacts/campaign53/eight.json) verifies the trace test on this piece too. With three ordinary true deletions and one untouched block, the order is $10+6+8=24$ for the eight remaining products. This excludes the last case. We conclude **$k(8)=14$**.


## A uniform improvement

[Prices](fiftythree/weighted.py) · [Local inequalities and two orientations](../artifacts/campaign53/weighted.json)

We can quantify the loss near the forbidden equality. For every $m\ge1$ the following holds.

$$
 \boxed{\quad \frac{76}{47}m<k(m)\le\left\lceil\frac{5m}3\right\rceil\quad}
$$

### Cost of the regular case

Consider $q>0$ blocks with $h$ changes and at most one per input block and one per output block. Write $a$ for the number of vertices on directed paths, including isolated vertices, plus the false fixed points. Write $b$ for the number on cycles of length at least two. The rest are true fixed-point deletions. The rank $R$ satisfies
$$
 2R\ge5q+a+b/2,\qquad 3R\ge8q-3b/4 .
$$
For the first inequality use the three-dimensional wedges and the counts in the preceding section. In particular the improvement for a cycle of length $l\ge4$ is at least $l-2\ge l/2$.

For the second, apply the leaf eliminations for each true fixed point and for each two-cycle with an identical true corner. Treat all these leaves in one batch. The selected leaf inputs and outputs meet in zero entries, and the pivots are independent. The pieces on other components are unchanged after the restrictions, since the added multiples are killed even across components. Each pair of eliminations costs two products, crediting six ranks. This restores the full eight per true fixed point ($6+2$) and sixteen per identical two-cycle ($6+10$). Paths are triangular with full eights. A false fixed point has full rank in both orientations. Average the two inequalities from $K$ applied in the two orientations. Outside the identical case the two-cycle deficits in the two orientations sum to at most three by the 256 checks, so the loss per vertex averages at most $3/4$. For $l\ge3$ deleting one arc in the matrix costs at most two ranks, so the loss is at most $2/l$ per vertex in each orientation.

Average the two bounds on $R$ and use $a\ge q-h$ to get
$$
 R>\frac{31q}{12}+\frac{q-h}{4}.
$$
For strictness, equality would require $a=q-h$ and both rank bounds tight. With $b>0$, all nontrivial cycles must have length two with the full average deficit $3/4$ per vertex, and wedge rank eleven. These are precisely the eight cases excluded by the kernel test, applicable because the three-dimensional wedge bound would be tight on the whole array. If $b=0$, equality $a=q-h$ leaves only isolated intact blocks and true deletions. Equality in the $K$ bound contradicts the inverse trace test, since the remaining square has positive order and all its pieces have zero traces. For $q=0$ we use the weak bound.

### More information from a wrong supply

In the projected dimension proof count **each** covered position with a missing true code. Select the least number of times such a code is supplied. Give a position weight 3 for one supply, 2 for two, and zero otherwise. The annihilator loses dimension at least the sum of these weights divided by six. Indeed the equations have distinct source coordinates and respectively at most two or three coordinates per equation. Their own source occurs with coefficient one, since the true term is absent. Choose a basis starting with the shorter equations. If its sizes in the two classes are $r_2,r_3$, there are at most $2r_2$ short equations and $2r_2+3r_3$ equations in total by counting the union of supports. This proves the bound, including any pins to zero.

For block $j$ replace $3f_j$ by $3\max(0,2(t_j-a_j)-3)$ plus these weights, and likewise on the reverse side. Call the resulting local gap $D_j$ after adding $2-t_j-t'_j$. We still have
$$
 0\le \sum D_j\le\Delta=10k-16m .
$$

### Passing to a partial permutation

Remove the $p$ isolated fully erased blocks and put $q=m-p$. On the rest set $s_j=t_j+t'_j$ and $\eta_j=(s_j-2)/2$, with $\eta=\sum\eta_j$. Then
$$
 k=4p+q+\eta,\qquad \Delta=24p-6q+10\eta.
$$
For any other block put $g_j=|M_j|$, the number of genuine deletions. We may drop the whole block by restriction or undo excess corrections. For undoing, assign at most
$$
 w_j=(t_j-1)_++(t'_j-1)_+-
 \min((t_j-1)_+,(t'_j-1)_+,g_j)
$$
edits to block $j$. First undo the indicated shared true entries, then enough others to keep both degrees at most one. Edges removed elsewhere only reduce what is needed.

For a set $B$ of dropped blocks, let $z=|B|,\ \eta_B=\sum_{B}\eta_j$ and let $E$ be the number of actual undos. The number of changes on the retained $q-z$ blocks is at most $q+\eta-z-\eta_B-E$, counting half the incident degrees of the dropped blocks. The rank after restriction and undoing is at most $2m+E$. Apply the regular bound. Substitution and collection give
$$
 q\le\Delta+9E-7\eta+31z-3\eta_B,
$$
$$
 24m=30q+\Delta-10\eta
 \le31\Delta+270E-220\eta+930z-90\eta_B .
$$
The inequalities are strict if any blocks remain.

The choice at each block is now independent. The following local inequality suffices.
$$
 \min\{270w_j-110(s_j-2),\ 930-155(s_j-2)\}\le110D_j .
$$
When $s_j\ge8$ the second price is nonpositive. Otherwise there are 192 possible triples of the two counts and the true subset. For each side independently distribute the spare corrections among the four codes and the irrelevant code, allowing even supplies which could not occur together globally. Take the smallest possible weighted charge. [All 192 checks](fiftythree/weighted.py) give the inequality. Equality in that table occurs only at counts $(0,0),(0,1),(1,0),(1,1)$, where the undo price is strictly preferred. For $s_j\ge8$ the only possible equality with zero gap at eight is the already excluded fully erased type, by the earlier local bound.

Selecting the cheaper actions gives $24m<141\Delta$ as long as $m>0$. If all remaining blocks were dropped at equality the preceding local equality conditions would fail, and if all blocks were fully erased then $k=4m$ directly. Rearrangement gives the claimed strict constant. Together with the separate eight-block argument this gives the exact answer $\lceil5m/3\rceil$ for $1$ through $10$ and for $12,13,15,18$. At 11 this intermediate estimate gives the interval $18$ to $19$.

The proof leaves two distinct questions. Does the cost of erasing a dimension always force a collection of the three-block constructions at the optimum? Can the inverse trace obstruction be priced when a few product dimensions are left over? The trace test as given is for equality.

## Charging one product across eight observations

[Simultaneous test](fiftythree/_joint.py) · [Local prices and all small cycles](../artifacts/campaign53/weighted.json)

Here is a way past eleven blocks that works in every size. Use the **same residual decomposition** in all observations after the leaf substitutions. Let $K$ be the four-dimensional replacement above and let $K'_s=(K_{s^\top})^\top$. Also use six scalar projections $s\mapsto\langle j,s\rangle$ in the binary field, numbering the coordinates by bits $00,01,10,11$ starting with the low bit. Use the following nonnegative integer weights.

| Map | 6 | 9 | 7 | 11 | 13 | 14 | $K$ | $K'$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weight | 3 | 3 | 1 | 1 | 1 | 1 | 4 | 4 |

For a product with short vector $s$, the weighted sum of ranks is at most 28. In order $s=1,\ldots,15$ the costs are
$$
22,22,28,22,28,26,28,22,26,28,28,28,28,28,28.
$$
Restrictions can only lower this bill. Charging each test separately at its maximum would allow 34. This is the connection with [simultaneous probes](campaign53_search.md). The common witness limits how many tests can be expensive at once.

An intact block costs 84. Each of the scalar readings gives an invertible matrix of order two and the other two maps give invertible matrices of order eight. Directed paths including isolated points have this cost per vertex by triangularity.

For a genuine deletion write $a,b,c$ for the images of the central, same-row and same-column symbols respectively under the chosen map. Project the row modulo the image of $b$ and restrict the column to the kernel of $c$. The retained rank is
$$
 \operatorname{rk}\begin{pmatrix}a&b\\c&0\end{pmatrix}
 -\operatorname{rk} b-\operatorname{rk} c .
$$
This follows by pivoting on the two border blocks. The free multiples vanish even when attached to a different component. Each of $K,K'$ contributes two, and one of 6 and 9 contributes one. The other scalar tests contribute zero. Crediting two eliminated products gives $56+16+3=75$.

The four identical true two-cycles use the previous change of basis. For corner 00 use $a,b,c,d$ as in the inverse trace test. The retained rank is
$$
 \operatorname{rk}\begin{pmatrix}
 c&d&0&0\\a&0&b&0\\0&0&d&c\\0&b&0&0
 \end{pmatrix}
 -\operatorname{rk} b-\operatorname{rk} c .
$$
The values are $2,3,2,2,2,2,10,10$, worth 159 including two eliminated products. Row and column swaps permute equally priced tests and preserve the result. Among the remaining fixed points the charges are 78 four times and 82 eight times. The other 252 two-cycles cost at least 156. Finally for any longer cycle one extra arc can destroy at most $10+4\cdot2+4\cdot2=26$ ranks by weight, since its symbol is a unit. Thus a cycle of length $l\ge3$ costs at least $84l-26>75l$.

Consequently, on a partial permutation with $h$ edited entries among $q$ blocks,
$$
 28R\ \ge\ 75q+9(q-h).
$$
Indeed at least $q-h$ vertices belong to paths. For $q>0$ the inequality is **strict**. Equality could involve only intact isolated vertices and genuine deletions. The projected $K$ is then invertible, has positive order and has the vanishing trace property above. Equality would also require every surviving product to cost 28 before and after projection. Every short vector of cost 28 has rank three in at least one of $K,K'$. Choose that orientation for any surviving product. The individual images have to be complementary since the rank inequality is tight there. Its odd rank contradicts the trace property even when other ranks are even.

Retain the notation $p,q,\eta,\Delta,E,z,\eta_B$ of the preceding proof. Substituting the new price after undoing and dropping gives
$$
19q\le 56p+19E+75z+9\eta-9\eta_B,
\qquad 15q\le7\Delta+57E+225z-43\eta-27\eta_B.
$$
Hence
$$
24m\le15\Delta+114E+450z-96\eta-54\eta_B.
$$
The new local check is
$$
\min\{114w_j-48(s_j-2),\ 450-75(s_j-2)\}\le48D_j.
$$
For $s_j\ge8$ the drop price is nonpositive as before. [The 192 smaller cases](fiftythree/weighted.py) give equality only for the four pairs in $\{0,1\}^2$ where the cheaper choice keeps the block. The all-dropped and all-erased exceptions are strict for the same reasons as before. Thus $24m<63\Delta$, giving
$$
                 \boxed{ k(m)>\frac{172}{105}m. }
$$
In particular 18 changes cannot work on eleven blocks. The upper construction gives 19. This settles the first thirteen sizes and also 15, 16, 18, 19, 21, 22, 24, 27, 30 and 33. The [last step](campaign53_tradeoff.md) replaces full ranks by the minimum ranks of compatible completions and settles all sizes.
