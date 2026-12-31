# LIX · The same six angular readings cannot serve the whole cross for free

[Question](fiftynine/participants.md) · [Inner planes](campaign59_filters.md) · [Two-row bound](campaign59_partial.md) · [Control](campaign59_quartet.md) · [Calculation](fiftynine/cross.py) · [Data](../artifacts/campaign59/cross.json) · [Tests](../test_composition59_filters.py)

**The 49 installed products require at least 23 additional real products** for all the inserted outputs. The upper bound is 28. This improves the [previous 22](context/harmonics/recursive.md#the-actual-49-product-scheme) without a restriction on how the input levels mix, on the number of exterior directions, or on real coefficient size. The proof uses the actual installation. It prices simultaneous readout, with old products retained.

## A pair of intersecting restrictions

Use the inner input matrices
\[
  x_0=E_{12},\quad x_1=E_{22},\qquad y_0=E_{12},\quad y_1=E_{11}.
\]
Test on $(x_0,y_0),(x_0,y_1),(x_1,y_0)$, leaving **all outer variables** free on each test. Each old slot vanishes on all three by [masks 36 and 47](campaign59_filters.md#the-two-lists). The three marks $xJy$ are $E_{12},E_{11},E_{22}$. The 16 requested outputs thus restrict to **twelve independent real ordinary readings**, four at each position. Four further independent outputs lie in the kernel of restriction. The two other pairs $(72,93),(18,115)$ work in exactly the same way, with other bases and an invertible change of readings.

A new product restricts to outer angular vectors $u,w$ at $x_0,x_1$ and $v,h$ at $y_0,y_1$, each a complex two-vector representing a real form. Thus we see the following triples, omitting the common normalization.
\[
      E=(uv^T,uh^T,wv^T),\qquad
      D=(u\bar v^T,u\bar h^T,w\bar v^T).
\]
Use the [angular convention](context/harmonics/rotations.md#2-a-real-product-contains-two-angular-responses). At $E=0$ the ordinary outputs are exactly the real $D$. Call the common position the centre, the second position the horizontal arm and the third the vertical arm. The horizontal restriction includes the centre and the horizontal arm, and similarly for the vertical one. We allow unrestricted real linear combinations of the same purchased list.

Let $e$ be the real rank on $E$. Each two-position restriction needs $e\ge6$ by the two-row bound for eight ordinary readings. On the full cross the dimension of the image is at least $12+e$. Adding back the four lost outputs proves the claimed 23 whenever $e\ge7$.

We prove the stronger remaining statement.

> If $e=6$, the image on the cross has real dimension at least **20**. In particular every completion at price 23 must have $e=7$ on **each** cross.

Here is the argument. First we describe a severe rigidity at $e=6$. Then we use the need for real output coefficients. The second step is essential.

## A row-space equality

Index the purchased products by $j$. For any complex array of columns, its row space below is complex. Write $R$ for the rows of $E$ together with their conjugates, of complex dimension $e=6$. Its restriction to either pair of positions already generates all of $R$. If $u_j$ or $v_j$ is zero, one pair gives zero, hence the whole $E_j$ is zero. Its $D_j$ is then zero too. Discard these columns just for this proof.

Let $D_H$ be the row space of the horizontal $D$, of dimension eight since the full cross supplies all real outputs. Choose an arbitrary complex first coordinate $a_j$ on $u_j$, nonzero on every remaining column, and an independent second coordinate, of ratio $z_j$ to the first. Write $Z$ for the diagonal of ratios. Let $V$ be the rows of the four-vectors $a_j(v_j,h_j)$, written by stacking the two vectors. Then
\[
    \dim V=4,\qquad V+\bar Z V=\operatorname{diag}(a/\bar a)\overline{D_H},
    \qquad \dim(V+\bar Z V)=8.
\]
We write pointwise multiplication of rows on either side. Since $V+\bar V\subset R$, the intersection $B=V\cap\bar V$ has dimension at least two. The space $V+\bar Z B$ is in $R$ and is a direct sum. This forces equality, so conjugating gives
\[
                      \operatorname{diag}(a/\bar a) R\ \subseteq\ D_H .
\]

Fix the original coordinates and vary the first coordinate alone. On each projective class of $u$ the phase factor is multiplied by $(c+z)/(\bar c+\bar z)$, one function for each distinct $z$. These functions are linearly independent on the complement of the finite exceptional set. Clear denominators in a relation. In the coefficient of $c$ set $\bar c=-\bar z$ in turn. This is valid since $c,\bar c$ are independent polynomial variables after the invertible change from the two real components.

It follows that $D_H$ contains the projection of $\operatorname{diag}(a/\bar a)R$ onto **each class separately**, with zeros off that class. On a class $i$ let $k_i$ be the complex rank of the four-vectors $(v,h)$. The restriction of $R$ there has dimension at least $k_i$, and the horizontal $D$ columns there also have rank $k_i$. Therefore
\[
         8\ \le\ \sum_i k_i\ \le\ \sum_i\dim R|_i\ \le\ 8 .
\]
In particular the real rank of $E$ on each class equals $k_i$. Moreover $k_i\le2$. Indeed project the horizontal $E$ by a left functional killing that class and no other. The right four-vectors elsewhere still span four dimensions, by projecting the full horizontal $D$ with the same functional. The projection of the complex column span of horizontal $E$ thus has dimension four and kernel of dimension at least $k_i$, while the span has dimension at most six.

## Four classes are forced

Within one class normalize $u$ to the same vector on every column. Transfer the compensating complex scalar to $v,h$ and change $w$ by the same factor as $u$. This keeps $E$ fixed. It rescales each complete $D$ by a single phase, so the following complex column ranks are unchanged. Return to the original products before making real rank claims.

If the $v$ span two dimensions, then $k_i=2$. Their two rows already span $R|_i$. Each component of $w$ multiplies $v$ by a scalar that is the eigenvalue of a fixed two-by-two matrix on that column of $v$, because $wv^T$ also has its rows in $R|_i$. The matrix has a spanning set of eigenvectors. On the conjugate eigenvectors one can assign **the same** eigenvalues by a complex-linear matrix. Hence the rows of $w\bar v^T$ are in the span of the rows of $\bar v$. The total $D$ rank there is still two.

Otherwise $v_j=f_j t$ for a fixed nonzero $t$ in the class, with all $f_j\ne0$. Then $f$ and $fw$ belong to $R|_i$. The horizontal $D$ rows are all of $\overline{R|_i}$, and the vertical ones are in $(\bar f/f)R|_i$. They share $\bar f$. Thus the total complex rank is at most $2k_i-1$.

Starting from eight horizontal dimensions, only a class with $k_i=2$ and a single right central direction can add one. We need twelve. There are exactly **four classes**, all of that type. Each contributes an independent complex three-space $S_i$ of full $D$ columns. Its horizontal and vertical projections have dimension two each, overlapping at the scalar central coordinate. In particular the complex span of the central columns has dimension four, with basis
\[
                         C_i=u_i\bar t_i^T ,
\]
using one representative of each projective direction. The kernel of the centre in $S_i$ consists of independent horizontal and vertical lines. Indeed its dimension is two and each arm can contribute at most one with centre zero. These lines are of the form $u_i\bar q_i^T$ and $p_i\bar t_i^T$, respectively, for the remaining directions $q_i,p_i$ after killing the centre.

## Incidence of the four lines

In any list of two-by-two simple matrices $ab^T$ with $a\bar b^T$ spanning four complex dimensions, the complex rank of $ab^T$ is at least three. At rank three, any four giving independent $a\bar b^T$ have distinct projective lines on **each** side. This is the [conic argument](context/harmonics/metrics.md#2-why-eleven-products-give-four-exceptional-directions). A rank-one annihilator would also exclude a reading of $a\bar b^T$ by conjugating its right factor. Two independent annihilators have a singular linear combination. A single invertible equation identifies the two projective lines by an invertible projectivity.

The horizontal $E$ span contains both the centre projection of rank at least three and, in that projection's kernel, the four horizontal lines $u_i q_i^T$. To see the latter, take complex combinations of the right four-vectors within class $i$ killing the central pair. Conjugating these right vectors gives the same operation on the horizontal $D$ support, with conjugated combination coefficients after normalizing the left vector. The resulting lines $u_i\bar q_i^T$ in $D$ are independent by the direct sum of the $S_i$. Thus the kernel costs at least three too. The full rank is at most six, so both costs are exactly three. The vertical calculation is identical with the common right factor normalized. Consequently the four central directions are distinct on both sides, as are the four horizontal kernel directions and the four vertical ones. In particular the central $u_i$ cannot all be projectively real, since conjugation of the $E$ centre would then preserve its rank in passing to $D$. Nor can all $t_i$ be projectively real.

## First consequence for real readout

Write $s_i=\dim_\mathbb R(S_i\cap\mathbb R^{12})$. Each is at most three. In a class with $u_i$ projectively nonreal the entire horizontal projection of a real vector must vanish. Such a class contributes at most one real dimension. The same holds for a nonreal $t_i$ on the vertical restriction. If both are nonreal in the same class it contributes zero. Therefore $\sum s_i\le9$.

Return to the actual real combinations. The four local $E$ ranks add to eight and the joint rank is six. At most **two** dimensions of the kernel of $E$ can be gained beyond combinations cancelling within a single class. If all the $D$ readings on this kernel are real, there are at most $9+2=11$ dimensions, insufficient. This already proves the new lower bound of **23**, including if one omits the next refinement.

## Even one extra nonreal dimension does not suffice

The $D$ readings at $E=0$ contain $\mathbb R^{12}$. Their excess dimension is the rank of their imaginary parts. Suppose this is one, with common imaginary line $\ell$. Write $L_i$ for the real space of $D$ readings from cancellations local to class $i$. We need
\[
       \sum_i\dim_\mathbb R L_i\ \ge\ 13-2=11,\qquad
       \dim_\mathbb R L_i\ \le\ s_i+1 .
\]
In particular $\sum s_i\ge7$. Call a class active here if its local imaginary projection is nonzero. We need at least $11-\sum s_i$ active classes. At most one class with $s_i=3$ can be active, since such an $S_i$ is the complexification of a real subspace, and the $S_i$ are independent.

These counts require both an active class with $s_i=3$ and an active class with a projectively nonreal central direction. To check this, at sum nine the pattern is $(3,3,3,0)$ and we need two. At sum eight it is $(3,3,2,0)$ or $(3,3,1,1)$ and we need three. In the first of these two patterns the zero has both directions nonreal. At sum seven we need all four, including at least one with $s_i=3$ since one class has $s_i\le1$ and either a second does too or the first has $s_i=0$.

This sharing of $\ell$ is impossible. The class with $s_i=3$ has a real central line and real lines on each arm when the centre is killed. A nonzero imaginary part along another class's central simple direction cannot belong to this real central line. If both complex factors are projectively nonreal, the imaginary part of any nonzero multiple has rank two, by subtracting its conjugate. If one factor is projectively real, a nonzero imaginary part retains that factor, which is distinct across classes. Thus the common imaginary vector must vanish at the centre. In the nonreal class the entire central component must vanish. Both its arms now lie on the two kernel lines. The very same rank and incidence test on each arm against the real class excludes either contributing a nonzero imaginary part. This contradicts the choice of $\ell$.

Thus $e=6$ costs at least $6+12+2=20$ on the cross. The [four-class control](campaign59_quartet.md) shows that the six-dimensional angular space is real and attainable. The loss lies in using the same products to deliver all twelve real answers.

## Return to the 49

At price 23 the three cross tests must each give exactly seven angular dimensions. Their $E$ maps separately identify the whole quotient of the added span by the old slots and the 16 outputs. Indeed each kills precisely the demanded space modulo the old ones, by dimension. A single added product invisible on a cross would therefore be a requested output combination modulo old slots. Restriction to every one of the six planes makes it both an ordinary output form and at most one product, hence zero. Since those planes span all marks, the added product was already old, contrary to minimality.

Each of the three isolated weights in the [inner list](campaign59_filters.md#the-two-lists) vanishes on a whole cross. Thus every individually interior contributor at 23 must have weight in $\langle I,J\rangle$. **One exterior direction is still impossible**, by contracting on a nonzero mark killing this plane and using the [small support test](campaign59_fibre.md#which-smaller-supports-remain-at-higher-participation). The proof at 22 bounding the interior contribution by six uses a six-dimensional quotient. We do not transfer that last number to 23.

The open issue is what a common seven-dimensional real space can do on all three crosses. Even an ordinary real decoder on a single cross has to be extended off the tested inner inputs and past the actual 49 old slots. These two costs cannot be read from its output rank alone.
