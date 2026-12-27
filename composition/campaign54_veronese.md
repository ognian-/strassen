# Campaign LIV · Coordinates for every optimal exact list on an even number of blocks

[The determinant argument](campaign54_pencil.md) · [One-unit slack](campaign54_slack.md) · [Binary projection](campaign54_projection.md) · [Four projective points](campaign54_involutions.md) · [Construction](fiftyfour/_veronese.py) · [Full factors](../artifacts/campaign54/fourteen.json)

The [trace identity](campaign54_pencil.md#exact-equality-and-the-trace-identity) fixes the number of invertible short readings at $a$ on $2a$ blocks. Do the rest of the terms respect these pairs? Over the binary field, **yes after grouping by short label**. Over the integers and rationals the answer can already be **no at four blocks**, with all fourteen projective short labels different. The construction below works by inverting one matrix of order $6a$. Removing a single product can destroy even the binary splitting.

## The parameters

Use equation (1) of the [dimension argument](campaign54_pencil.md#operators-and-two-counts). Here a label means a projective class of the short matrix $S$. To group terms choose one representative $S$ and absorb each scalar into one of the long factors. Sum $w n^\top$ in that group, where the long matrices $W,N$ have been flattened as columns $w,n$. All groups have rank equal to their size, since otherwise the product count could be reduced.

These are parameters for all exact $7a$-product lists, with repetitions up to the choices of bases. Work over an arbitrary field. Write
$$
 J=\begin{pmatrix}0&-1\\1&0\end{pmatrix}.
$$

1. Choose $a$ invertible matrices $R_i$ of order two. On the $i$th pair the full term has $S=R_i^\top$, $W$ equal to the coordinate selector on that pair and $N^\top$ equal to the injection of $T_i=R_i^{-1}$ in that pair.
2. On two projective lines choose finite sets of directions $x$ and $y$, with nonzero representatives written as columns. For each choose matrices $A_x$ and $C_y$ with $a$ rows and independent columns, of respective widths $d_x,e_y$ summing to $3a$ on each side.
3. Form a square matrix $\Lambda$ of order $6a$ in blocks with row address $(x,d,\text{column of }A_x)$ and column address $(y,b,\text{column of }C_y)$. Here $d,b$ are each one bit. Use
$$
 \boxed{\quad \Lambda_{xy}= y x^\top\otimes H_{xy},\qquad
 H_{xy}=A_x^\top\operatorname{diag}_i\!\left((Jy)^\top R_i Jx\right) C_y.\quad}      \tag{1}
$$
Require
$$
             \Lambda\ \text{invertible},\qquad
             \sum_{x,y}\operatorname{rk}H_{xy}=6a.                              \tag{2}
$$

For every successful choice put $\Gamma=\Lambda^{-1}$. Decompose each opposite block $\Gamma_{yx}$ into a minimum sum of outer products $u v^\top$. Each product yields short label $S=xy^\top$. For fixed bit $b$ use the corresponding $e_y$ entries $u_b$ of $u$, and likewise use the $d_x$ entries $v_d$ of $v$. Define
$$
 w_{bi}=(C_y u_b)_i,\qquad n_{dj}=(A_x v_d)_j.
$$
The two entries of output row $b$ on pair $i$ are $w_{bi}(Jy)^\top R_i$. The two entries of input row $d$ on pair $j$ are $n_{dj}(Jx)^\top$. Finish by allowing any common change of block basis, acting on the two long sides inversely and dually. Also allow permutations and scalar transfers between factors of a product.

## Why these conditions suffice and are necessary

### Checking the spaces

In an exact list, stack the $a$ invertible-label output matrices $W_i$. By the [operator identity](campaign54_pencil.md#exact-equality-and-the-trace-identity) the resulting matrix is invertible. Use it to change the block basis. This gives exactly the full terms in step 1. In particular these pairs are identified using *actual* terms.

For each remaining direction $x$, the space of output covectors supported on the terms with short row direction $x$ has the form $x\otimes L_x$. It vanishes on all full terms, so every vector in $L_x$ has the form $Jx$ times a scalar on each pair. The possible lists of these scalars form the column space of $A_x$. The dimension proof shows every input row in this group belongs to $L_x$, and $\sum d_x=3a$. Interchanging the long legs, each output row at direction $y$ belongs to the corresponding dual space. Since it annihilates $T_i y$ on each pair, the rows on that pair have form $(Jy)^\top R_i$ times a scalar. The possible lists of those scalars give $C_y$ and $\sum e_y=3a$.

### The residual tensor has an explicit inverse

For the calculation only, multiply all $W$ on the right by the block diagonal with entries $T_i$. Subtract the full terms. Put $X(x)=x(Jx)^\top$ and $Y(y)=y(Jy)^\top$. These are traceless matrices with three homogeneous coordinates of degree two on the corresponding projective lines. The residual tensor is
$$
 \mathcal D_{\alpha k d j;\,c l b i}
 =[i=j]\left([\alpha=b][c=d]T_i[k,l]
                   - R_i[c,\alpha]T_i[k,d]T_i[b,l]\right).                      \tag{3}
$$
Here $k,l$ are the within-pair positions on input and output and $j,i$ are the pair indices. The tensor is traceless on both $(\alpha,k)$ and $(c,l)$ by the inverse identities. View (3) as a map from arrays $z_{\alpha k d j}$ modulo the multiples of the identity on $(\alpha,k)$ to traceless arrays $p_{c l b i}$ on $(c,l)$. This quotient is the dual of the traceless space under the entrywise pairing, also in characteristic two. Both dimensions are $6a$.

It is an isomorphism. Its inverse, modulo those identities, is
$$
                    z_{b k c i}=\sum_l R_i[l,k]\,p_{c l b i}.                   \tag{4}
$$
Substitution in the first term of (3) gives $p$. In the second term the multiplication $R_i T_i=I$ leaves the zero trace of $p$.

Expand the two sides in the columns of
$$
 \mathcal A=(X(x)\otimes A_x)_x,\qquad
 \mathcal C=(Y(y)\otimes C_y)_y,
$$
where a traceless matrix is treated as a vector. Each family has $3a$ columns. In a solution these must be bases, since on repeating each for the extra bit the expansion has to span the isomorphism (3). Formula (4), evaluated against $X(x)\otimes A_x$ on a column $Y(y)\otimes C_y$, is precisely (1). Thus $\Lambda$ is invertible exactly when both families are bases. In these bases the coefficient matrix of (3) is $\Gamma$. Its $(y,x)$ block must be the sum of the $uv^\top$ above. The same derivation verifies the converse, including all zero cross blocks.

### Why test the ranks before inverting?

An invertible square matrix has sum of block ranks at least its order. Equality holds if and only if its inverse also has equality, with the same ranks on opposite blocks. Indeed write each block as a minimum sum of outer products, supported on its own row and column groups. At equality the two resulting lists are square bases. In each row group the corresponding local columns form a basis, and likewise in each column group. Inverting replaces these by their dual bases and exchanges sides, giving exactly the indicated ranks. Apply this to (1). The full terms leave $6a$ products available. This proves (2) and the classification.

### Integer lists

Use primitive integer representatives for $x,y$, take $A_x,C_y$ as bases of the corresponding saturated integer lattices, and require $R_i$ and $\Lambda$ to be unimodular. These conditions are necessary and sufficient for the integral version, allowing a unimodular common block change. For the necessity, $W_iN_i^\top=R_i^{-1}$ is integral. Stacking the full output matrices gives a unimodular matrix by the identities between different terms. A rank-one label has primitive entries by its trace of one, so it factors into primitive integer vectors up to sign. Primitivity of $Jx$ and $(Jy)^\top R_i$ makes the row scalars integral. The chosen lattice bases give integral coefficients, hence $\Gamma$ and $\Lambda$ are both integral. Conversely each integral block has a minimum integral product decomposition by taking a basis of its column lattice. Allow **all** such minimum factorizations to recover all integral lists.

## A four-block example with fourteen different short labels

Use $e_0,e_1,u=(1,1)^\top,v=(1,-1)^\top$ in that order on each side. Take
$$
 R_1=I,\quad R_2=\begin{pmatrix}0&1\\1&0\end{pmatrix},\qquad
 (A_x)=(I,I,e_0,u),\qquad (C_y)=(I,I,e_1,v).
$$
The [inverse matrix](../artifacts/campaign54/fourteen.json) has determinant $-1$ in the stored order (bit before direction on both axes). The array of small ranks is
$$
 \begin{pmatrix}
 1&1&1&1\\1&1&1&1\\1&1&0&0\\1&1&0&0
 \end{pmatrix}.
$$
Thus the twelve occupied direction pairs each give one product. Including the two full terms gives fourteen distinct projective labels over every field of characteristic different from two. The [construction](fiftyfour/fourteen.py) uses a primitive factorization of each rank-one block, composes the original coefficient array and checks all 256 entries. In one block the first column returned by unrestricted elimination was twice a primitive column, with a compensating half in the other factor. Truncating that half failed the array check. Taking an integral basis before conversion to machine integers avoids that error.

A split into two block calculations would disconnect the graph joining terms $i,j$ whenever either $W_iN_j^\top$ or $W_jN_i^\top$ is nonzero. These contractions are invariant under a common block basis. For this example the graph is connected, even after reduction modulo two. In particular **over the rationals no grouping can help**, since the short labels are distinct. Another check solves for a common matrix commuting with every block matrix of each group (one matrix for each pair of long bits). A split supplies a nonscalar projection. The dimensions are

| List | Rational groups | Rational commutant | Binary groups | Binary commutant | Binary commutant keeping terms separate |
|---|---:|---:|---:|---:|---:|
| Full | 14 | 1 | 10 | 2 | 1 |
| With one deletion | 13 | 1 | 10 | 1 | 1 |

The binary full list does split after grouping by the [binary specialization](campaign54_projection.md). The edited list admits no such projection. This is a distinction between the two arrays on **exactly the same original products** up to the changes described next.

### Coefficient height and exposing a unit product

Write a common change as $W\mapsto W X,\ N\mapsto N X^{-\top}$. The normalized list has maximum magnitude two. For height one the two full terms force both $X$ and its inverse to have entries of magnitude at most one. Test all ternary columns against all output rows and the dual columns against every input row. Retain four mutually dual pairs. Up to signs and permutations the [enumeration](fiftyfour/fourteen.py) gives just
$$
 X=\begin{pmatrix}
 0&1&1&1\\1&0&1&1\\0&0&0&1\\0&0&1&0
 \end{pmatrix}.
$$
This produces the signed height-one list stored under `full`.

Starting again at the normalized list, use instead
$$
 V=\begin{pmatrix}1&0\\1&-1\end{pmatrix},\qquad
 X=\begin{pmatrix}
 0&1&0&0\\1&-1&1&1\\0&0&1&0\\0&0&0&1
 \end{pmatrix}.
$$
Use $W X$, $V N X^{-\top}$ and $S V^{-1}$. Term 3 (zero-based) becomes exactly the short bit $01$ on input bit 1 and output bit 0 of block 0. Removing it gives the array under `edited`. It has $R=13,k=1,m=4$, so $D=1$ and $g=0$. The remaining height is two. The common basis check in the table applies to all of the original coordinates.

This height is minimal **within the orbit of this list** when one term must become a genuine coordinate product. Allow unimodular changes of the two short spaces and the common block basis. If the remaining products have height one then, after restoring the coordinate term, all fourteen do. On each short axis all four primitive directions must permute the four ternary lines. The two diagonal lines form the unique pair of determinant of magnitude two. Thus the axes must permute among themselves. Only terms 0, 1, 4 and 5 could become coordinate terms. Their $(\operatorname{rk}N,\operatorname{rk}W)$ are respectively $(1,2),(2,1),(2,1),(1,2)$, invariant under the changes. A coordinate term needs $(1,1)$. This excludes height one with the prescribed exposure even though height one is available on the full array. The assertion concerns this orbit. Other lists for the same edited array use height one.

### Scope

The inverse parameterization uses equality at $7a$ products. It need not describe arbitrary higher-rank lists. In particular the single spare entry of the second row in the [support table](campaign54_slack.md) calls for elimination before using it. The field-specific counting results in the [two-pair study](campaign54_involutions.md) concern prescribed normalized full terms and grouped short labels.
