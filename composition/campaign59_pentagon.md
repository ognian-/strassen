# LIX · Four CZ copies give seven by seven over the golden field

[Forecast](fiftynine/participants.md#closing-the-six-remaining-addresses) · [Maps](fiftynine/pentagon.py) · [All four integer tables in the golden basis](../artifacts/campaign59/pentagon.json) · [Rational conversion](campaign59_descent.md) · [Checks](../test_composition59_pentagon.py)

**The product 49 is attainable over $\mathbb Q(\sqrt5)$ with no auxiliary wire and four independent maps.** Over $\mathbb Z[\varphi]$ the table gives multiplier five, best possible for these scalar supports and this block convention. Even with arbitrary rational weights the same supports cannot work over $\mathbb Q$. This leaves the [unrestricted rational four-copy problem](campaign56_fullspan.md) open. In particular removing a rational root obstruction on the [sixth shell](campaign59_seventh.md) has operational content.

## From Walsh addresses to two pentagons

In [the four-site convention](campaign24_extraction.md) set $H(x,y)=(-1)^{x\cdot y}$ with binary dot product. Complement the four-bit words on all four sites if using the original zero-zero sign. Send the two appearances of $x$ to the two factors of a rank-at-most-one matrix $P_x$, and similarly the two copies of $y$ to the factors of $Q_y$. We seek
\[
             \sum H(x,y)P_x\otimes Q_y=T I_7\otimes I_7 .
\]
A nonzero multiplier may be removed at one site over a field. View $0,\ldots,15$ as four-bit addresses. Take
\[
  R=(9,5,11,1,6),\qquad S=(8,7,9,4,2).
\]
Indices on each list are cyclic modulo five. For either list $W$ the fifteen nonzero words are the five vertices $w_i$, the five edge sums $w_i+w_{i+1}$ and the five diagonal sums $w_{i+2}+w_{i+4}$. Sums here are binary. The incidence law is
\[
        r_i\cdot s_j=1\quad\Longleftrightarrow\quad j-2i\in\{0,1\}.
\]
It follows either from the table or by realizing the two columns at each row as a shifted adjacent pair in the even subspace of five bits. The index doubling determines which harmonics can meet.

Use $t=\varphi=(1+\sqrt5)/2,\ c=t-1,\ s=2t-1$. Either root of $t^2-t-1=0$ works throughout. The following two-by-two entries go in the final two coordinates. $E_{ii}$ is the diagonal unit on the $i$th of the first five.

| Address in its own list | Row side $P$ | Column side $Q$ |
|---|---|---|
| Edge $i$ | $sE_{ii}$ | $-sc E_{ii}$ |
| Diagonal $i$ | $st E_{ii}$ | $s E_{ii}$ |
| Vertex $i$ | $-c M_i$ | $-t M_i$ |
| Zero | $0$ | $0$ |

Put
\[
 A=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad
 B=\begin{pmatrix}1&c\\0&-1\end{pmatrix},\qquad
 M_i=I+u_iA+v_iB,\quad
 (u_i,v_i)=(1,0),(0,1),(-1,c),(-c,-c),(c,-1)
\]
in order. The recurrence $(u,v)\mapsto(-v,u+cv)$ preserves $u^2+cuv+v^2=1$. Since $A^2=B^2=I,\ AB+BA=cI$, each $M_i$ has trace two and determinant zero. Its lower left entry is a unit whenever $u_i\ne0$, and otherwise the upper right is a unit. Take the column through that pivot and the row divided by it. This gives **four actual site maps over the ring**.

## Why the cancellation is exact

For scalar pair $i$ against scalar pair $j$, the $2\times2$ sign tables according to $j-2i$ are

| Difference | Table in edge, diagonal order |
|---|---|
| 0, 2 | $(+,-),(-,+)$ |
| 1 | $(+,+),(+,+)$ |
| 3, 4 | $(-,+),(-,-)$ |

Testing $(1,t)$ against $(1,-t)$ gives $-t$ in each case. The multiplier is $(-s^2 c)(-t)=5$. Exactly ten of the 25 cells are invertible, at differences 3 and 4. They form one ten-cycle.

To read the opposite vertices, the two scalar pairs at index zero with these same relative weights give
\[
 g=(-1-t,c,c,-1-t,1+t),\qquad
 h=(1-t,1+t,t-1,t-1,1+t)
\]
on $S,R$ respectively. All other readings are cyclic shifts. Both vectors are orthogonal to the two lists $u,v$ by direct multiplication and the recurrence gives the same for every shift. Their sums are $t-3=-sc$ and $1+3t=st^2$. Multiplying by the two site weights gives five for each mixed reading.

Finally, the vertex sign matrix has row and column sums one. On the zero-mean characters at frequencies $\pm1$ it takes the two adjacent values at $2i,2i+1$, multiplies their sum by $-2$ and hence sends them to frequencies $\pm2$. These are orthogonal to the original pair. For the other root the roles of the frequencies interchange. Equivalently use the recurrence, whose two eigenvalues satisfy $z+1/z=c$ and are primitive fifth roots since $c^2+c=1$. Thus every term containing a nonconstant harmonic cancels in the vertex pairing. The constant term gives $5ct=5$. This proves all four blocks.

Changing the order of either harmonic progression by reversal preserves its two-dimensional space. All four orientation choices work. Changing the root at just one end moves that space to the *other* frequency and changes the edge weights as well. In each mixed choice the exact contraction has **77 wrong coefficients** out of 2,401. In particular the unweighted incidence cycle and the agreement of the two local rank lists do not certify compatibility. With one of the two root tables fixed at each end and no other root information, one bit from one side suffices and is necessary to decide compatibility at the other before committing. A common root fixed by convention removes the communication cost.

## The supports force the coefficient field

Keep this scalar and two-by-two block layout. Allow arbitrary weights on the ten scalar addresses and arbitrary matrices of rank at most one on the remaining six addresses on each side, including zero. Work first over a field of characteristic zero and require $T\ne0$.

For scalar pairs denote the two weights' sum and difference by $S_i,D_i$ on rows, $S'_j,D'_j$ on columns. The first table type forces $D_iD'_j=T$ at $j=2i,2i+2$. These edges form a connected cycle. Thus the differences are constant on each side. Set $r_i=S_i/D_i$, $w_j=S'_j/D'_j$. The second and third types give
\[
        r_i w_{2i+1}=1,\qquad
        (1-r_i)w_j=3+r_i\quad (j=2i+3,2i+4).
\]
In particular $r_i\ne1$, all the $w_j$ agree around the other cycle and then all $r_i$ agree. The equation is
\[
                r^2+4r-1=0.
\]
Consequently the weights are $a(1,t)$ on each row pair and $b(1,-t)$ on each column pair for one common golden root, with $T=-tab$. No rational header can pass.

Let $X_i,Y_i$ be the vertex matrices, $X_*,Y_*$ the zero-address matrices and $X,Y$ the respective vertex means. The shifted $g,h$ readings require every entry sequence to lie in the span of $1,u,v$. Indeed a nonconstant real sequence orthogonal to $u,v$ and with its mean removed has both frequencies of the remaining pair. Its shifts span that pair. This rank calculation over the real golden field persists under any characteristic-zero extension containing the root. Taking means in the mixed equations now forces
\[
 X=-\frac{ca}{s}I+\frac{c^3}{s}X_*,
 \qquad
 Y=\frac{t^2 b}{s}I+\frac{t^3}{s}Y_* .
\]
The remaining equation is
\[
  5 X\otimes Y+5 X\otimes Y_*+5X_*\otimes Y+X_*\otimes Y_*=T I\otimes I.
\]
A nonzero starred matrix is independent of the identity by rank. Taking a functional equal to one on $I$ and zero on $Y_*$ shows that $X_*$ vanishes, since $1+c^3/s\ne0$. Reversing the argument using $1+t^3/s\ne0$ gives $Y_*=0$. Thus the unused address was compulsory.

Divide either list by its nonzero scalar mean coefficient. It has the form $I+u_i A'+v_iB'$. Its determinant polynomial has degree at most two and is zero on all five points of the conic. On the frequency parametrization a quadratic is a Laurent polynomial of degrees $-2$ through $2$, with only the conic relation in its kernel. The five zeros therefore force the identity
\[
             \det(I+u A'+v B')=1-u^2-cuv-v^2.
\]
In particular $A',B'$ have trace zero. This also recovers the two involution and anticommutator equations by Cayley–Hamilton. The trace of **each** original row vertex is $-2ca/s$, and the column trace is $2t^2 b/s$. Over $\mathbb Z[t]$ these must be integral. Both $t,c$ are units and $s$ divides five, so $s$ divides $a$ and $b$ separately. Hence $5\mid T$. The table attains that ideal.

The necessity over the ring concerns the displayed scalar axes and the two-by-two coordinates, or their integral unimodular transports. A field change of block bases need not preserve the price. The scalar ratio test alone applies as soon as these pairs are scalar components, independently of how the remaining addresses are filled.

## A reverse use of the angular description

Starting from just a marked five-cycle, harmonic cancellation predicts that two equal-frequency lists will decouple across exactly the multipliers $\pm2$ on the index, while one changed root requires multipliers $\pm1$. Conversely, the two types of scalar cycles above determine $c$ with no angular observation and hence determine the two possible frequencies. The coordinates $1,u,v$ hide which one until a root is fixed. The next comparison is with an **installed** real rotation product, where interchanging a frequency may require moving a stored address. The proof here uses the actual Walsh addresses for every scalar and mixed equation. A permutation of vertex frequencies by itself pays none of those other debts.
