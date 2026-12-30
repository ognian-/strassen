# Real span of the unwanted harmonic on larger rectangles

For complex column vectors $u_i\in\mathbb C^a$ and $w_i\in\mathbb C^c$, write
\[
 E_i=u_i w_i^T,\qquad D_i=u_i\overline{w_i}^{\,T}.
\]
Define $k(a,c)$ to be the least **real** dimension of the span of the $E_i$ among finite lists for which the $D_i$ span $\mathbb C^{a\times c}$ over $\mathbb C$. Complex conjugation in this definition is entrywise. Replacing a list by a subset with the $D_i$ a basis can only lower the objective. We may thus take $N=ac$ throughout a lower bound. Exchanging the two vector families transposes the $E_i$ and conjugate-transposes the $D_i$, so $k(a,c)=k(c,a)$.

The results proved below are
\[
 \boxed{k(3,3)=6},\qquad
 k(a,c)\le 2a+2c-5\quad(a,c\ge 2).
\]
There is a sharper version of the construction in §5. For $2\le a\le c$ put $h=a+c-2$. Then
\[
 k(a,c)\le 2h-\lfloor h/a\rfloor .
\]
These are claims about the displayed span problem. An identification with the price of a physical computation requires specifying the allowed products and readouts. No assertion of priority is intended.

## 1. Row spaces and a general lower bound

Let $U,W\subset\mathbb C^N$ be the row spaces of the matrices with columns $u_i,w_i$. For subspaces $X,Y$, write $XY$ for the complex span of coordinatewise products $xy$. The full-span condition on the $D_i$ says that the multiplication map
\[
                 U\otimes\bar W\longrightarrow\mathbb C^N
\]
is an isomorphism. Indeed the matrix whose columns are the flattened $D_i$ has rows the products of the coordinate rows. Hence $\dim U=a,\dim W=c$, and **all** products of a basis of $U$ with a basis of $\bar W$ are independent. The conjugate statement holds for $\bar U$ and $W$.

The real dimension being minimized is
\[
             k=\dim_{\mathbb C} L,\qquad L=UW+\bar U\bar W .
\]
To see this, stack the real and imaginary parts of the matrix with columns the flattened $E_i$. Its real rank equals its complex rank. Over the complex numbers one can replace the two blocks by the original matrix and its conjugate by an invertible row operation.

No coordinate of $U$ is identically zero because $D_i\ne0$. Take $\alpha\in U$ with every coordinate nonzero, possible outside finitely many proper hyperplanes. Replace $U,W$ by $U/\alpha,\alpha W$ coordinatewise. This keeps $UW$ fixed and scales $U\bar W$ by the invertible diagonal $\bar\alpha/\alpha$. Now $1\in U$. Both $W$ and $\bar W$ lie in $L$. Put $B=W\cap\bar W$ and $d=\dim B$. Then
\[
 d\ge 2c-k,\qquad
 k\ge\dim(\bar W+UB)=c+(a-1)d .
\]
The latter equality follows by taking a basis of $U$ beginning with $1$ and extending a basis of $B$ to one of $\bar W$. The resulting products are independent. Consequently
\[
 k\ \ge\ \max\left\{
   \left\lceil(2-1/a)c\right\rceil,\
   \left\lceil(2-1/c)a\right\rceil
 \right\}.
\]
In particular $k(3,3)\ge 5$. If equality holds then $d=1$ for **every** full-support normalization $\alpha$.

## 2. At dimension five one can put a unit in both spaces

For this section assume $a=c=3$ and $k=5$. Use the original unnormalized spaces. We will prove that for some full-support $\alpha\in U$, the line
\[
 B_\alpha=(\alpha W)\cap(\bar\alpha\bar W)
\]
has a generator with every coordinate nonzero. This is the step needed to justify simultaneous normalization. A line with persistent zero coordinates would not suffice.

Suppose otherwise. Let $W_j$ and $L_j$ denote the kernels of evaluation at coordinate $j$ in $W$ and $L$. Their dimensions are two and four respectively, since each $E_j$ is nonzero. For each full-support $\alpha$ there is some $j$ such that
\[
           (\alpha W_j)\cap(\bar\alpha\bar W_j)\ne0 .
\]
In fixed bases this is the vanishing of the determinant of four columns in $L_j$, two from each space. It is polynomial in the coordinates of $\alpha$ in a basis of $U$ and their complex conjugates. The product over $j$ vanishes on an open set. Expressing the coordinates by real and imaginary parts makes it a polynomial identity, so one factor vanishes identically. Fix that $j$. Replacing the coordinates and their conjugates by independent complex variables is valid since the change $(x,y)\mapsto(x+iy,x-iy)$ is invertible over $\mathbb C$. Thus the same determinant vanishes with $\alpha\in U$ and $\beta\in\bar U$ chosen independently in place of $\alpha,\bar\alpha$.

Fix a full-support $\alpha$. The complex space of maps
\[
 \bar W_j\longrightarrow L_j/(\alpha W_j),\qquad
 w\longmapsto \beta w\bmod \alpha W_j,\qquad\beta\in\bar U
\]
consists of singular two-by-two matrices. Such a linear space has a common nonzero kernel vector or all its images lie in one fixed line. Indeed if it contains a rank-one matrix, change bases to make this matrix $\operatorname{diag}(1,0)$. For every other matrix $M$, vanishing of the determinant of $\operatorname{diag}(1,0)+tM$ for all $t$ gives $M_{22}=0$ and $M_{12}M_{21}=0$. The latter product vanishes identically on the linear space, so one of these two linear forms vanishes identically. The zero space satisfies both alternatives.

* A common kernel vector $0\ne w\in\bar W_j$ would give $\bar U w\subseteq\alpha W_j$, a space of dimension two. But $Uw$ has dimension three by injectivity of $U\otimes\bar W$. The dimensions of $Uw$ and $\bar U w$ are equal since each is the rank of the restriction of the corresponding space to the support of $w$.
* A common image line would imply $\dim \bar U\bar W_j\le3$, hence $\dim U W_j\le3$. To exclude this, choose a basis $w_1,w_2$ of $W_j$ with $w_1$ nonzero throughout the union $S$ of the supports of $W_j$. We have $\dim U w_1=3$ by the same restriction argument applied to $\bar w_1$. Thus $U w_2\subseteq U w_1$. On $S$ the space $U|_S$ is invariant under multiplication by $q=w_2/w_1$. It is then invariant under multiplication by $\bar q$, since a polynomial in one variable interpolates $z\mapsto\bar z$ on the finite set of entries of $q$. This gives $U\bar w_2\subseteq U\bar w_1$, contradicting the six independent products in $U\bar W_j$.

Both alternatives fail. This proves the claimed full-support property.

Normalize by this $\alpha$ as in §1. The line $B_\alpha$ is invariant under conjugation. A nonzero real or imaginary part of a generator gives a real generator $d_0$, necessarily still of full support. Divide the new $W$ by $d_0$. This scales $L$ by the invertible **real** diagonal $1/d_0$ and preserves the full-span property. We now have $1\in U\cap W$.

## 3. Excluding dimension five

Continue with these normalized spaces. The five vectors consisting of $1$, two further basis elements of $U$, and two further basis elements of $\bar W$ are independent by the full-span property. They belong to $L$, so
\[
                L=U+\bar W=\bar U+W .
\]
The remaining four basis products of $U\otimes\bar W$ project to a basis of $\mathbb C^9/L$.

If $U\cap W=\mathbb C1$, then $L=U+W$ as well. In particular $\bar U\subset U+W$, so
\[
                 \bar U W\subseteq UW+W^2\subseteq L+W^2.
\]
Modulo $L$, products in $W^2$ are spanned by the three quadratic monomials in the two nonconstant basis elements of $W$. They cannot fill a four-dimensional quotient. Yet $\bar U W=\mathbb C^9$ by conjugation.

Otherwise choose a nonconstant $f\in U\cap W$. Since $fU,fW\subseteq UW\subseteq L$, writing $w=u+\eta$ with $w\in W,u\in U$ and $\eta$ in a complement of $\mathbb C1$ inside $\bar W$ gives $f\eta\in L$. This forces $\eta=0$ by the four independent products modulo $L$, using a basis of $U$ beginning with $1,f$. Therefore $W\subseteq U$ and $U=W$.

Write $U=\langle 1,f,g\rangle$. Now $U^2\subseteq L=U+\bar U$. Expand $f^2,fg,g^2$ in $1,f,g,\bar f,\bar g$. Compare $(f^2)g=(fg)f$ modulo $L$. The coefficients of $\bar f,\bar g$ in $f^2$ and $fg$ must all vanish since $g\bar f,g\bar g,f\bar f,f\bar g$ are independent modulo $L$. Comparing $(fg)g=(g^2)f$ likewise handles $g^2$. Thus $U$ is a unital algebra under coordinatewise products. It is closed under conjugation by polynomial interpolation on each vector's finite set of entries. This contradicts $U\bar U=\mathbb C^9$.

We have proved $k(3,3)\ge6$.

## 4. Nine explicit points attain six

Take $\delta=1/4$ and the nine nonzero complex solutions of
\[
              \bar z=\frac{z^2}{z^3-\delta}.
\]
Indeed with $z=r e^{i\theta}$, $r>0$, this reads $r(r^2-1)e^{3i\theta}=\delta$. There is one radius above one and two between zero and one since $2/(3\sqrt3)>\delta$. Each radius gives three phases. None is a pole.

Set $p(z)=(1,z,z^2)^T$, $g(z)=z^3-\delta$, $u_z=p(z)/g(z)$ and $w_z=p(z)$. A dependence among the rows of the desired products, after removing the nonzero column scalings, would give
\[
                 A(z)+B(z)\bar z+C(z)\bar z^2=0,
                 \qquad \deg A,\deg B,\deg C\le2 .
\]
Substitution and multiplication by $g^2$ yields a polynomial $A g^2+B z^2g+C z^4$ of degree at most eight vanishing at nine distinct points. This polynomial is zero identically. Reduction modulo $g$ forces $C=0$ by coprimality and the degree bound. Dividing by $g$ and reducing again forces $B=0$, then $A=0$.

The rows of the $E_z$ span the evaluations of $1/g,z/g,\ldots,z^4/g$. Within their span are the four independent rows $1,z,\bar z,z\bar z$, using the polynomial numerators $g,z g,z^2,z^3$. These four rows span a conjugation-invariant space. The complex dimension of the sum of the row span and its conjugate is therefore at most $5+5-4=6$. Together with §3 this proves $k(3,3)=6$.

## 5. Two pencils of lines give a rectangular bound

Assume $2\le a\le c$, put $h=a+c-2$ and first suppose $a\ge3$ or $h$ is odd. For each complex sample $z$ take
\[
       u_z=(1,z,\ldots,z^{a-1})^T,\qquad
       w_z=(1,z,\ldots,z^{c-1})^T .
\]
Use any $h+1$ distinct real numbers. Add all intersections of a nonreal line through zero of angle $\theta=k\pi/a$, $1\le k<a$, with a nonreal line through one of angle $\phi=l\pi/h$, $1\le l<h$, excluding parallel pairs. All angles here are modulo $\pi$. On this list both $z^a$ and $(z-1)^h$ are real.

The $E_z$ have just the monomial rows $1,z,\ldots,z^h$ up to repetition. Their span includes the $2+\lfloor h/a\rfloor$ independent real-valued rows
\[
             1,\ z^a,\ z^{2a},\ldots,z^{a\lfloor h/a\rfloor},
             \ (z-1)^h .
\]
Here the powers in the list run over precisely the multiples of $a$ between zero and $h$. Independence follows from the real samples and the coefficient of $z$ in the last polynomial. Hence the real dimension in the objective is at most
\[
              2(h+1)-(2+\lfloor h/a\rfloor)
              =2h-\lfloor h/a\rfloor.
\]

To prove full desired span, suppose $P(z,w)$ of bidegrees at most $(a-1,c-1)$ vanishes at all $(z,\bar z)$ in the list. The real samples force $P(z,z)=0$ identically, hence $P=(z-w)Q$ with $Q$ of bidegrees at most $(a-2,c-2)$. Let $A$ be the coefficient of $z^{a-2}w^{c-2}$ in $Q$ and $B=Q(0,0)$. On a nonreal line through zero, set $z=t e^{i\theta}$, $w=t e^{-i\theta}$. The resulting polynomial in $t$ has degree at most $h-2$, leading coefficient at that degree $A e^{i(a-c)\theta}$ and constant coefficient $B$. Its distinct nonzero roots include
\[
                   t_l=\frac{\sin\phi}{\sin(\phi-\theta)}
\]
for the eligible lines through one. These are obtained by imposing that $(z-1)e^{-i\phi}$ be real. Distinct eligible lines through one give distinct intersections since the line through zero does not contain one.

If $a$ does not divide $h$, the first such line, $k=1$, has $h-1$ roots, forcing $A=0$. If $a$ divides $h$, each such line has $h-2$ displayed roots. With $q=kh/a$ their product is $(-1)^{q-1}$. Indeed the magnitudes of the sine factors in numerator and denominator cancel on shifting indices modulo $h$, and exactly $q-1$ denominator factors are negative. If $A\ne0$ this gives
\[
 B=(-1)^{h-2+q-1} A e^{i(a-c) k\pi/a}.
\]
The values from $k=1$ and $k=2$ have ratio $e^{i(h+a-c)\pi/a}=e^{-2\pi i/a}\ne1$ in the order second divided by first. There are two such lines since here $a\ge3$. Thus again $A=0$.

Now every one of the $a-1$ nonreal lines through zero has at least $h-2$ roots of a polynomial of degree at most $h-3$. Therefore each factor $z-e^{2i\theta} w$ divides $Q$. They are distinct prime linear factors, and $Q$ has degree at most $a-2$ in $z$. This forces $Q=0$, proving full desired span. If desired, retain only a basis of $ac$ columns of the desired products.

For $a=2$ and even $c$ the following four-slot construction in two columns can be repeated on disjoint pairs of columns. For $z=0,1,i,\infty$ use $p(z)=(1,z)^T$ at finite points and $p(\infty)=(0,1)^T$. Put $w_z=p(z)$ and $u_z=\lambda_z p(z)$ with respective weights
\[
                   (i-1,\ -i,\ 1,\ 1+i).
\]
The four $E_z$ sum to zero. The $D_z$ are independent since the two middle points have independent off-diagonal pairs and the endpoints give the two diagonal units up to nonzero scaling. This gives $3c/2=2h-\lfloor h/2\rfloor$ on an even-width strip. In conjunction with §1 the formula for $a=2$ is sharp for every $c\ge2$.

Finally $h\ge a$ for the stated rectangles. Thus the bound in this section implies $2h-1=2a+2c-5$ as claimed. The upper and lower bounds do not generally coincide in larger dimensions. Their equality there is left open.
