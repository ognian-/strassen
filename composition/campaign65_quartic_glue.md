# Two independently visible radicals on the same marked lattice

[Previous gluing](campaign64_quartic_glue.md) · [Local signs](campaign62_quartic_loops.md) · [Two-ended integral calculation](campaign63_quartic_glue.md) · [Checks](sixtyfive/quartic_stock.py)

On the smooth fivefolds of the previous gluing, the three marked letters saw just one radical. Splitting a level into its geometric directions gives **all of a subgroup of index two in the integral maps into both radicals**. The parity that is lost on one input is fully returned on another, on exactly the same fiber. We compute the group, the lattice of the possible differences, and the finite information cost.

## Actual independent letters

Use the [local model with $r=3,4$ vertices](campaign64_quartic_glue.md#an-actual-comparison-with-a-common-interior) with the arbitrary interpolation polynomial $C$. Its limiting level at a vertex is $\sum(\eta_i^2-1)^2$. Change the coefficients of the perturbation $\epsilon x_1^{r-2}\sum y_k^2$ to distinct positive $d_k$ near one, the same choices at the different vertices. Completing the squares changes the limiting map to $\sum(\eta_i^2-d_i)^2$, shifting the constant from 6 to $\sum d_i^2$ before prescribing $C$. The gradient estimate on the intervening region remains uniform by boundedness of these coefficients. The $r$ limiting levels remain independently prescribable by interpolation. Keep the same marked basis by short transport of the base levels and of the old outer paths.

At level one the six missing-coordinate families now have distinct critical values $d_i^2$, with disjoint critical balls. A terminal fan from the old meridian into small circles about these separated values gives the six commuting direction meridians. Here and below a circle means a positive loop enclosing the **whole** specified cluster, including its finite perturbation at small smoothing parameter. The spheres and their signs continue by the [split-level argument](campaign62_quartic_loops.md#an-actual-extra-letter-two-prices). Since the other vertex levels stay in their regular disks, paths at the individual vertices may be concatenated and operate independently on the joint image. These assertions need only persistence over a compact union of based paths at a sufficiently small positive smoothing. We make no identification of the entire global fundamental group.

Use the primitive [four-vector block](campaign63_quartic_glue.md#resolving-the-two-edge-directions-changes-the-integral-answer) with its specified upper detour and the two selected edge directions $p,q$. Define
$$
     d=p-q,\qquad r_0=-v+p+q+2u,\qquad e=d+r_0 .
$$
Then $p,u,e,d$ form an integral basis. The last two span the radical $R_0$ of this block and are in the full geometric radical. Modulo them the lattice has basis $\bar p,\bar u$. In particular $v=2p+2u-e$ and $q=p-d$. For vertex count below we reserve $r$ without subscript. The same local group calculation applies in the single split chart of LXII.

## Exact image of the four letters

Use column vectors in the basis $(p,u)$ upstairs with the last two entries $(e,d)$ recording the radical. Write a matrix as
$$
             [M,K]=\begin{pmatrix}M&0\\K&I_2\end{pmatrix} .
$$
Let $A$ be the meridian of direction $p$, $D$ that of $q$, $Z$ the level-two cluster and $X$ the level-zero cluster. The [intersection entries](campaign63_quartic_glue.md#resolving-the-two-edge-directions-changes-the-integral-answer) give
$$
\begin{array}{c|c|c}
 &M&K\\ \hline
 A & a=\left(\begin{smallmatrix}1&-1\\0&1\end{smallmatrix}\right)&0\\
 D & a & d(0,1)\\
 Z & c=\left(\begin{smallmatrix}1&0\\2&1\end{smallmatrix}\right)&0\\
 X & a^{-1}ca=\left(\begin{smallmatrix}3&-2\\2&-1\end{smallmatrix}\right)&-e(1,-1)
\end{array}
$$
In the last column a letter times a row means the map into that radical vector. Indeed $X$ adds $v$ to $p$ and subtracts it from $u$. $A,D$ fix $p$ and subtract respectively $p,q$ from $u$. The face cluster adds $2u$ to $p$.

The image consists of precisely the matrices with
$$
 M\in\Gamma_0(2)=\{M\in\mathrm{SL}_2(\mathbf Z):2\mid M_{21}\},
 \qquad K\in
            e\,\mathbf Z^2\ \oplus\ d\,(2\mathbf Z\oplus\mathbf Z).
$$
For the first assertion the two block diagonal letters already suffice. On a primitive first column $(x,2y)$, $x$ is odd. Powers of $c$ reduce $|y|$ to at most $(|x|-1)/2$. If nonzero, powers of $a$ then reduce $|x|$ to at most $|y|$. Repeat down to $(\pm1,0)$. The sign is available by $(ac)^2=-I$. The remaining upper triangular translation is a power of $a$.

The displayed group condition on $K$ is stable under addition and right multiplication by $\Gamma_0(2)$, proving necessity by the product law. In the kernel the two words
$$
                    X(A^{-1}ZA)^{-1},\qquad D A^{-1}
$$
are translations by $-e(1,-1)$ and $d(0,1)$. Their conjugates by the diagonal letters act on the two row vectors by right multiplication by the inverse matrices. The first and its translate by $a$ span $\mathbf Z^2$ on the $e$ row. The second and its translate by $c$ give exactly $2\mathbf Z\oplus\mathbf Z$ on the $d$ row. This proves attainment and shows why the coarser one-radical calculation cannot be used to charge two unrelated copies of the old scalar.

## Prices and a reverse test

For input with first two entries $(x,y)$, fixing its **matrix** return modulo the radical leaves exactly the differences
$$
                  \gcd(x,y)\mathbf Z e+
                    \gcd(2x,y)\mathbf Z d .
$$
For any prescribed projected matrix every permitted $K$ is available independently. Thus the faces $u$ recover both parameters integrally, an edge $p$ has an unavoidable index two, and the vertex sum $v$ has index four. The defect on $p$ is visible in the impossibility of a unit $d$ return there, even though a unit return is available on $u$. These indices concern the image of motions. The underlying block itself is primitive.

For a finite test take independently the two kernel words displayed above, each once or zero times, at each of the $r$ vertices. Their $u$ returns are the four corners $u+\epsilon e+\delta d$ with $\epsilon,\delta\in\{0,1\}$. By the [integral global comparison](campaign64_quartic_glue.md#why-this-computes-all-relations), constant tuples in the full radical are the only relations. Hence on the common tuple of $u$ the number of messages necessary and sufficient for exact marked return given just the projected return is
$$
                             (2^r-1)^2 .
$$
In either label independently, only the two constant patterns agree. For $r=3,4$ the numbers are 49 and 225. With advice required before the tuple of inputs is chosen, testing one supported $u$ at a time instead forces $4^r$, namely 64 and 256. On the common tuple of $p$ the same finite menu costs only $2^r-1$, because the $d$ word fixes $p$. On the common tuple of $v$ it is also $2^r-1$, this time because $-e(1,-1)$ annihilates $(2,2)$. The single visible bit has exchanged its meaning.

This gives a reversible bridge to the marked braid receiver. Equal projected words yield actual independent continuations into two integral radical directions, while an integral parity restriction survives even allowing all words. Conversely the projected congruence subgroup predicts the invariant sublattice of the second row, and the geometry of the split edge produces its full set of generators. Forgetting the projected congruence and allowing the whole modular group would incorrectly predict a unit $d$ return on $p$.
