# LIX · Common product labels and the two long vectors

[Prediction](fiftynine/countspace.md) · [Count equations](fiftynine/_pivotrows.py) · [Inverse tests](fiftynine/countspace.py) · [Automaton](fiftynine/_paritywalk.py) · [Ledger](../artifacts/campaign59/countspace.json) · [Independent ranks](../test_composition59_countspace.py)

At the [binary edited multiplication boundary](campaign58_horizons.md#a-parity-obstruction-on-a-one-edge-path) $(D,g)=(4,1)$, **no one-edge path with zero exterior deletions survives**. Representative 1 had already failed. Representative 0 now needs *at least two* exterior deletions. Representative 3 with none admits eleven short-label lists passing the common prices and every scalar rank inequality. On each, even a **single** required short label has no choice of the two long vectors. The coupled test is strong enough that testing orthogonality between different slots becomes unnecessary here.

## Short counts before choosing a decomposition

Keep $p$ exterior deletions and $p+1$ exterior intact blocks. As in LVIII let $a,b,c,d$ count the four types of surviving centres after the leaf substitutions, $p=a+b+c+d$. Let $z_s$ be the multiplicity of the nonzero four-bit label $s$. Read the positive-weight probe IDs and admissible labels from [LVIII](../artifacts/campaign58/horizons.json), recompute the binary ranks on each oriented path and take the ordinary rational reduced row echelon form, including $\sum z_s=10+4p$. The archived independent equations have ranks 12 and 7. These are constraints on one and the same integer vector, even though a separate rank comparison was used for each price.

For edge 0 the complete vector in label order 1 through 15 must be
\[
  (1-\epsilon,\epsilon,1+a+b,\epsilon,1+a+c,0,a+\epsilon,1-\epsilon,0,
  1+b+d,1+b-\epsilon,1+c+d,1+c-\epsilon,d+\epsilon,2+p),
  \qquad \epsilon\in\{0,1\}.
\]
Test also the ordinary scalar projection $q\in\mathbb F_2^4$ on the short label, reshaping the four bits in row order. Its product count is $\sum_{q\cdot s=1}z_s$. Each intact block requires the matrix rank of $q$. A surviving centre of type $i$ requires one precisely if $q_i=1$ and both $q_{i\oplus1},q_{i\oplus2}$ are zero. This uses exactly the [leaf quotient](fiftythree/tradeoff.py), since either neighbouring scalar would kill the corresponding observed side. Subtract the required ranks from the product counts. At $q=7,14,11,13$ the gaps are respectively
\[
       -1+2\epsilon+d,\qquad -1+2\epsilon+a,\qquad
       1-2\epsilon+c,\qquad 1-2\epsilon+b.
\]
Thus $\epsilon=0$ requires $a,d\ge1$ and $\epsilon=1$ requires $b,c\ge1$. The record gives all fifteen gaps, with the two intercepts and the four centre increments. These are the only negative intercepts and all increments are nonnegative. At two deletions either indicated placement actually passes this system of scalar inequalities and common equations. No product assignment follows.

For edge 3 take $p=0$. Put $x=z_{12}, y=z_{14}$. Then
\[
\begin{split}
 z_1+z_8&=2(x-y),& z_2+z_4&=4-2(x-y),\\
 z_3=z_5&=2-x,& z_7&=2-2x+y,\qquad z_{10}=x,\\
 z_6+z_9+z_{11}+z_{13}+z_{15}&=2(x-y).
\end{split}
\]
Splitting the nonnegative sums gives 150 lists. The target now has long leg sizes six, three ordinary diagonal copies and an extra short entry 3 (basis mask 8) at row 2 column 0 with zero-based indices. The fifteen scalar inequalities leave **eleven** lists.

## Why edge 0 has to use the exterior even at equality

There is a further *positive* classification for three of the coupled tests, at **every** $p$. Keep projections 6,9 and 15 on edge 0. They are always tight in the count formula above, and they use the same products. The three tests alone admit common long vectors. But every solution of even these tests has a compulsory coupling to an intact exterior block, measured on both long legs.

Put $m=1+p$ for the number of intact exterior blocks, $n=m+2$. First project away the remaining centre rows and columns. Multiply the three core targets on the left by the inverse of the first, giving
\[
           I,\quad I+N,\quad N,\qquad
 N=I_n\otimes\begin{pmatrix}1&1\\1&1\end{pmatrix}
       +E_{10}\otimes\begin{pmatrix}0&0\\1&0\end{pmatrix}
\]
over $\mathbb F_2$. Here $E_{10}$ sends the first block to the second. In particular $N^2=E_{10}\otimes I_2$. In the local four-space there is one Jordan chain of length four. Every intact exterior gives one chain of length two.

Projection 6 observes the centres of types 1 and 2, projection 9 the other two types. Projection 15 observes none. Their full ranks are $2n+b+c,2n+a+d,n+1$. Thus in the core there are $2n-2$ slots contributing to both of the first two matrices, $2+b+c$ only to the first and $2+a+d$ only to the second. Write their sums $U,A,B$. The equations are
\[
            U+A=I,\qquad U+B=I+N,\qquad A+B=N.
\]
The last equality uses the full rank budget, so $A,B$ have disjoint column spaces and disjoint row spaces. Projecting their column sum onto the first summand gives a projection $P$ of $W=\operatorname{im} N$ with $A=PN$.

Let $K$ be the right kernel of $U$. It has dimension at least two by slot count. For $x\in K$, the vectors $x$ and $(I+N)x$ lie respectively in the two disjoint column spaces. Hence $K\subset W$ and $N$ is injective on $K$. But $\dim NW=2$, giving equality and $NK=\operatorname{im}N^2$. Also $K\cap NK=0$, since $NK$ is the image of $K$ under the difference of the two inclusions, and $I+N$ is invertible. The analogous assertions hold on the left by transposition.

Choose chains $e_1,\ldots,e_4$ and $f_{i1},f_{i2}$, with $N$ lowering each subscript and killing each first vector. Write $vf_1$ for the combination with coefficient vector $v\in\mathbb F_2^m$. There are unique respective bases for the right and left kernels
\[
 \begin{split}
 x_1=e_2+\alpha e_1+vf_1,\quad &x_2=e_3+\beta e_1+wf_1,\\
 y_1=e_3^*+\gamma e_4^*+r f_2^*,\quad &y_2=e_2^*+\delta e_4^*+s f_2^* .
 \end{split}
\]
Indeed the kernels give sections onto the two-dimensional images under $N$ on the respective sides. In particular $v,r$ must be nonzero. Let $N^-$ raise chain indices on $W$. Since $yPN=y$ on the left kernel, $yP=yN^-$ on $W$. And $Px=x$ on the right kernel. Therefore $y(N^-+I)x=0$ on these two bases. Explicitly
\[
 r\cdot v=1,\quad s\cdot v=1+\alpha,\quad
 r\cdot w=1+\gamma,\quad s\cdot w=\beta+\delta .
\]
This is stronger than borrowing one intact direction on each side. The two exterior supports overlap oddly in the same fixed intact-block basis.

These conditions are also sufficient **for the three projections**. In $W$, $K$ and $(I+N)K$ form a direct sum. The two functionals $yN^-$ vanish on its second summand and restrict on the first to the invertible pairing matrix with rows $(0,1),(1,0)$. The two functionals $y+yN^-$ vanish on the first and restrict on the second to rows $(0,1),(1,1)$. Their joint kernel therefore complements the sum and has dimension $p$. Split this complement arbitrarily into dimensions $b+c,a+d$. Project onto $K$ and the first part along $(I+N)K$ and the second part. Then $A=PN$, $B=(I-P)N$, $U=I-A$ have exactly the desired kernels for $U$ and ranks for all three. Factor each sum at its rank.

To restore the centre rows and columns, first take the $2n+b+c$ factors for projection 6. Their column and row factors give rectangular matrices with product $I$ in the core. Extend the column matrix to an invertible square matrix by adjoining a basis of the left annihilator of the row matrix. The inverse then extends the row matrix and gives the extra identity block required at the centres. The same extension works for projection 9 after accounting for its invertible core. The two sets of added coordinates are disjoint, so neither changes the other's projected products. Assign the actual labels in the three corresponding groups. Unused labels on these probes can take arbitrary factors. No other observation is promised.

Consequently exactly $(2^m-1)2^{3m}$ ordered pairs of kernels occur, by choosing $v\ne0$, one of $2^{m-1}$ choices for $r$, arbitrary $w,s$ and one free bit in $\beta,\delta$. The [small independent check](../test_composition59_countspace.py) counts 8 and 192 at $m=1,2$ respectively. Even a perfectly tight response on this triple does not certify the other scalar tests. Conversely the overlap condition can constrain a search for the first actual seven-block example before fitting any more probes.

## Paying both sides of one product

Choose the first positive label $s$ in each list. There must be a nonzero binary column $u$ and row $v^t$ on the long legs in that same slot. A zero term could not pay any positive tight charge on $s$. For each active scalar projection $q$ write $A$ for the projected target. If its scalar bound is tight then
\[
 u\in\operatorname{im} A,\qquad v\in\operatorname{im} A^t,\qquad
             v^t A^-u=1
\]
for any inner inverse. Indeed deleting this term must lower rank by one. A slack of one still forces at least one of the two image conditions, since otherwise subtraction increases the rank. This is stricter than choosing each long leg separately from its projected image.

Next quotient the four-dimensional short space by the line spanned by each nonzero mask $q$, eliminating its first set bit. Map the three remaining coordinates linearly to
\[
              L(x,y,z)=\begin{pmatrix}0&z&y\\z&0&x\\y&x&0\end{pmatrix}.
\]
This has rank two on every nonzero vector. Inserting the map blockwise yields an $18$ by $18$ matrix $G$ of rank at most $20-2z_q$. This price still leaves all eleven lists. When tight and $s\ne q$, the selected term $N=uv^t\otimes L(\bar s)$ must satisfy both image conditions and $NG^-N=N$. To verify necessity concatenate a full rank factorization of $N$ with one of the remainder. Equality makes these factors a full rank factorization of $G$. Then $G^-$ pairs the two factor bases by the identity. The same proof gives zero pairings with the other slots.

For the eleven lists in archived order, the numbers of choices for their first demanded product after the tight scalar checks are
\[
                     0,8,16,48,560,560,16,24,8,16,16 .
\]
Using unit slacks reduces these to $0,4,4,8,40,40,16,8,0,4,16$. The alternating-matrix checks leave **zero** in every case. The [subtraction control](../test_composition59_countspace.py) dispenses with generalized inverses and asks directly if the target after subtracting that one slot could be paid by all the other slots. It runs over all $63^2$ choices for each list. No assertion of sufficiency of this one-product test is needed.

## A finite-state parity test at arbitrary length

Keep the three [LVIII parity probes](campaign58_horizons.md#a-parity-obstruction-on-a-one-edge-path) 6,12,21. Probe 6 always has even price, since its block lower triangular scalar matrix has invertible two-by-two diagonal. At probes 12 and 21 use the three ranks of $PG,GQ,PGQ$ as before. For each of these six matrices track only the subspace $K$ of possible last input blocks in the kernel of the current path. If $A$ is the next diagonal block and $J$ the off-diagonal letter, then
\[
   \text{rank increment}=\operatorname{rank} A+\dim JK-\dim(JK\cap\operatorname{im} A),
   \qquad K'=\{z:Az\in JK\}.
\]
The increment is the dimension of the new output on the kernel of the old rows. This proves both formulas, including the first step from $K=0$. The reachable six-tuples give just 41 states. Record the two price increments on each of 16 letters from each state. Both initial prices are eight. On letter 1 the increments are seven and eight, restoring the original odd sum. The dense test covers every one- and two-letter word independently.

Assign each transition the sign of the sum of the two increments, meaning $(-1)^{a+b}$ for increments $a,b$, and add entries of equal source and destination to get an integer matrix $B$. Let $D_n$ count even words minus odd words on $n$ edges. Then
\[
    D_n=e_0^t B^n\mathbf1,\quad
    (D_0,D_1,D_2)=(1,0,-16),\qquad D_{n+3}=-64D_n .
\]
For the last equality it suffices to check the vanishing of $e_0^t B^n (B^3+64 I)\mathbf1$ on $0\le n<41$ by Cayley–Hamilton. The test uses the archived transition rule and exact integers. Hence $(16^n-D_n)/2$ words have odd combined local price, including 8, 136 and 2,080 at lengths one through three.

The odd sum is a contradiction **only when all three prices are tight** for the selected installation, including the exterior. Dropping any one probe loses the even-column property, since each has at least one odd label price while the total is even on every label. Conversely a long component of odd parity nominates precisely these three observations to test first against a common exterior. The recurrence counts the effect of this observation before filtering legality, optimality or simultaneous tightness. It does not certify that proportion of impossible decompositions.

The next test is to descend the alternating observation at one genuine exterior leaf and keep the projections of a single common product on the other intact blocks. In the opposite direction the single-slot subtraction test can be applied to an installed real multiplication panel only after translating the observation and the field. The binary ranks here give no direct numerical bound on such a panel. Cases with additional exterior deletions, additional coupled components and unrestricted paths remain open.
