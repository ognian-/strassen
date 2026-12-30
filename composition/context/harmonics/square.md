# The group of the square as a test environment

[Overview](README.md) · [Rotation proof](rotations.md) · [Metric families](metrics.md) · [Basis certificates](certificates.json)

## 1. An operation outside matrix multiplication

Let $D_4$ mean the eight symmetries of a square, with $r^4=f^2=1$ and $frf=r^{-1}$. On functions use the convolution convention $\delta_g*\delta_h=\delta_{gh}$, and $y^*(g)=y(g^{-1})$. The inputs are real, arbitrary signed functions. A future query might request one of
\[
           x*y,\qquad x*\delta_g*y,\qquad x*y^*.
\]
The third is the specified correlation convention. All outputs have eight coordinates. Asking for an intervening motion can change the answer even with the two signals and their ordinary convolution fixed. For example take $x=\delta_f,y=\delta_f$ versus $x=y=\delta_1$. Both give the identity. Inserting $r$ gives $r^{-1}$ and $r$ respectively. This is a distinction between the two histories hidden by an ordinary readout.

Take the four characters $\chi(r),\chi(f)\in\{1,-1\}$ with independent sign choices and
\[
 \rho(r)=J=\begin{pmatrix}0&-1\\1&0\end{pmatrix},\qquad
 \rho(f)=F=\begin{pmatrix}1&0\\0&-1\end{pmatrix}.
\]
Define $x_\chi=\sum_g x(g)\chi(g)$ and $A=\sum_g x(g)\rho(g)$. These eight real coordinates are a linear change of variables, with inverse
\[
 x(g)=\tfrac18\left(\sum_\chi \chi(g)x_\chi+
                  2\operatorname{tr}(\rho(g)^T A)\right).
\]
For a basis input $\delta_h$ the numerator is eight when $g=h$, zero otherwise, by the character signs and the traces of the eight matrices. Multiplication of basis inputs proves the convolution law. These calculations are a small direct instance of [Fourier analysis on finite groups](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/huang_jonathan_2007_1/huang_jonathan_2007_1.pdf#page=3).

The four character products $x_\chi y_\chi$ are reusable throughout. Multiply them by $\chi(g)$ for an insertion. Reversing the second signal leaves them unchanged. In the two-dimensional block the requests become $AB$, $A\rho(g)B$ and $AB^T$ respectively. The extra transpose comes from the chosen orthogonal realization. Arbitrary matrices in this block really do occur, independently of the scalar coordinates.

| Questions that must remain answerable | Minimum for the matrix block | Minimum for the whole signal |
|---|---:|---:|
| Ordinary convolution | 7 | 11 |
| Ordinary and correlation | 10 | 14 |
| Insertion of any quarter-turn, including identity | 11 | 15 |
| Quarter-turn insertions and ordinary correlation | 14 | 18 |
| Insertion of any square symmetry | 16 | 20 |

The mixed row asks for correlation **without** an inserted turn and for the nonreversed turn insertions. The proofs for the angular rows are in [rotations](rotations.md) and [metrics](metrics.md). The ten-product row is proved below.

**Why adding four is legitimate here.** For any full algorithm take the four decoder rows giving the character outputs at identity. They are independent. Eliminate their four pivot columns from every requested block output by row operations using those rows. Set the input character coordinates to zero. The change to the requested block outputs disappears, and the remaining products solve the matrix problem with at least four fewer slots. The inverse transform shows achievability. This is a restriction argument specific to the independent scalar outputs. No additivity assumption for general tensor rank is involved.

All five numbers hold over $\mathbb R$ and $\mathbb Q$. Rational upper bounds follow from the explicit products and the finite signed matrices. The group change of variables uses $1/8$. No translation of these counts to binary convolution is being made.

## 2. One ordinary request hides two different prices

Write $A=\left(\begin{smallmatrix}a&b\\c&d\end{smallmatrix}\right)$ and $B=\left(\begin{smallmatrix}e&f\\g&h\end{smallmatrix}\right)$. Set $t=f-g$. Then
\[
            AB^T=AB+tAJ.
\]
The four differences span the four-dimensional product space $K=\{\ell(A)t(B)\}$. If $M$ is the span of retained ordinary products, the exact number of additions **of product slots** needed is $4-\dim(K\cap M)$. This is the dimension lost on passing to the quotient by $M$. A complementary basis in $K$ consists entirely of products.

For the naïve eight, no nonzero element of $K$ is present. For each fixed entry of $A$ its coefficient is a form on just one row of $B$. The coefficient matrix of $t$ has rank two. This argument also holds for the naïve installation after invertible changes of the three coordinate bases.

Now use the [seven repository products](../../../hub_composition.py#L19-L27) on
\[
         A'=U A V^{-1},\qquad B'=V B W^{-1}.
\]
The ordinary result is $U AB W^{-1}$, so arbitrary invertible $U,V,W$ are allowed. The answer for the transpose extension is
\[
 \boxed{\quad 3\ \text{if }W^{-1}V\text{ is proportional to }J,
                     \qquad 4\ \text{otherwise}.\quad}
\]
To prove it, work in primed variables, omitting primes temporarily. In a combination $\sum_{i=1}^7 z_i m_i$ the $b,c$ coefficients in order $e,f,g,h$ are
\[
      (0,0,z_7,z_5+z_7),\qquad(z_2+z_6,z_6,0,0).
\]
Neither can be a nonzero multiple of a given rank-two coefficient matrix. Thus $z_2=z_5=z_6=z_7=0$. The $a,d$ coefficients become
\[
      (z_1,z_3,0,z_1-z_3),\qquad (z_1-z_4,0,z_4,z_1).
\]
In a nonzero solution neither can vanish, since then the other has rank at most one. Proportionality forces $z_3=z_4=0$. Only $m_1$ survives. Its right factor is $\operatorname{tr}(W^{-1}V B)$, whereas $t=\operatorname{tr}(JB)$. This proves the criterion.

For $V=J,U=W=I$, $m_1=\operatorname{tr}(-AJ)t$. Three independent additional $t$ products recover all four. Among the eight square symmetries on the middle wire exactly $J,-J$ have this property. In particular a quarter-turn **at installation** can change the price of reversal. It leaves $AB$ unchanged. It is a different intervention from inserting a physical $J$ **in the requested output**. After completing to the angular scheme both ordinary and twisted installations have the same span and the same three-product transpose extension, as [the four directions show](metrics.md).

## 3. Global sharpness for an arbitrary number of rows

For $A$ of shape $p\times2$ the joint problem $AB,AB^T$ costs exactly $5p$. Here is an elementary rank proof using the commutator idea behind [Strassen's equations](https://rendiconti.dmi.units.it/volumi/54/011.pdf#page=4).

First project the output onto the $2p$ independent coordinates $t A$. As in §1 eliminate that many product columns and restrict $B$ to be symmetric. We still have to multiply $A$ by an arbitrary symmetric two-by-two matrix $S$. This alone costs $3p$.

For the lower bound write its linear operator on the $2p$ entries of $A$ as $P D(S) Q$, with $D(S)$ diagonal of length $r$ and linear in $S$. Drop zero terms. Choose a generic invertible symmetric $S_0$ with all entries of $D(S_0)$ nonzero. Normalize by the inverse of the output operator at $S_0$ and absorb the diagonal at $S_0$, so $PQ=I_{2p}$ and $D(S_0)=I_r$. For two normalized operators the commutator has rank at most $2(r-2p)$. Indeed insert $QP=I_r-(I_r-QP)$ between diagonal matrices, cancel the commuting terms, and use that $I_r-QP$ has rank $r-2p$. At $S_0=I_2$, the symmetric matrices $\operatorname{diag}(1,0)$ and the coordinate swap have commutator of full rank two per row. Full rank persists on a nonempty open set of $S_0$ and can thus be imposed with the preceding conditions. Hence $r\ge3p$.

For attainment write $B$ as the symmetric matrix with entries $e,f,f,h$ minus $t E_{21}$. The symmetric piece is
\[
       (e-f)E_{11}+(h-f)E_{22}+f(1,1)^T(1,1).
\]
Three products per row suffice for that piece and two more per row give $t A$. The ten-product construction at $p=2$ also has the special feature of preserving a seven-product ordinary start.

## 4. Changing the metric

For a fixed positive definite real symmetric $G$, put $B^{\dagger_G}=G^{-1}B^T G$ and $t_G=\operatorname{tr}(JG B)$. Then
\[
     B^{\dagger_G}-B=t_G G^{-1}J .
\]
The same argument gives the three-product criterion $W^{-1}V\propto JG$. The price from scratch is still ten by a real basis change making the metric Euclidean. This is where the Cartan involution appears. The group involution $g\mapsto G^{-1}g^{-T}G$ has derivative $X\mapsto-X^{\dagger_G}$ at the identity, by differentiating inversion. The familiar orthogonal transpose, a metric supplied from outside, and this infinitesimal symmetry are distinct reasons to ask for the same linear operation. No curvature or global connection is inferred from this computation.

Two nonproportional metrics require ordinary $AB$ plus eight independent correction coordinates. Their right forms are independent and vanish on $I$, where the four ordinary outputs are independent. Thus twelve is a lower bound. Simultaneously make the first metric Euclidean and diagonalize the other by an orthogonal change. The two forms then span the off-diagonal coordinates of $B$. Their eight products with entries of $A$, together with four diagonal products, attain twelve. A twisted seven can also reach twelve because its restriction to diagonal $B$ spans exactly four products, so three of its seven independent rows already belong to the eight-dimensional correction space. For any fixed installation with span $M$ the exact price is the dimension increase on adding the correction space. It has a basis of products.

Three independent symmetric metrics span the three independent forms annihilating the scalar line. Twelve corrections plus four ordinary outputs fill the entire sixteen-dimensional space. [The test](verify.py) also displays four equivalent presentations with extra prices $5,6,7,8$ for the **same pair** of metrics. When the signal basis itself changes, its metric must be transported with it. Changing a metric while holding the matrices fixed is a different experiment.
