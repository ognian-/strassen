# The Kummer surface seen from the other side

[Six-label chart](segre.md) · [Local counts](polar.md) · [Global comparison](jacobian.md) · [Earlier K3 family](kummer.md)

The [six-label calculation](segre.md#6-the-information-omitted-by-projectivizing) produced a Kummer surface as a quotient of a forgotten fibre. Here is a second construction of the same surface, including verification of the **branch labels over the ground field**. The classical background is the [Segre–Igusa comparison](https://math.stanford.edu/~vakil/HMS/nptsnov6.pdf#page=17) and [Dolgachev's description of the tangent sections](https://londmathsoc.onlinelibrary.wiley.com/doi/full/10.1112/blms.13033). The derivation below uses the chart and conventions of this review.

Use characteristic zero. In the hyperplane $\sum x_i=0$ take $x$ on the Segre cubic $\sum x_i^3=0$, with $e_5(x)=\prod_{j\ne i}(x_i+x_j)\ne0$. Let $p_j(z)=\sum z_i^j$ and let $e_j$ be elementary symmetric functions. Write
\[
  Y(x)_i=x_i^2-p_2(x)/6,\qquad
  Q(z)=p_2(z)^2-4p_4(z),\qquad
  X(z)_i=z_i^3-p_2(z)z_i/4-p_3(z)/6.
\]
Use $y=Y(x)$. The tangent surface is
\[
       \mathcal S_x:\quad Q(z)=0,\qquad \sum z_i=0,\quad x\cdot z=0.  \tag{1}
\]

## 1. The derivative obstruction is the polar map

Set $m=p_2(x)/6$. The monic polynomial with roots $x_i$ is
$T^6-3mT^4+e_4T^2-e_5T+e_6$. Substitute $T^2=y_i+m$ at each root and subtract the mean. As $p_2(y)=12m^2-4e_4$, one obtains
\[
              X(y)=e_5(x)x,\qquad x\cdot y=Q(y)=0 .
\]
On the sum-zero hyperplane the quartic differential is represented by $-16X$. Hence $y$ is a smooth point with tangent hyperplane as in (1).

Conversely, for $Q(z)=p_1(z)=0$, put $a=p_2(z)/4,\ b=p_3(z)/6$. The monic root polynomial in this case is
\[
             (T^3-aT-b)^2-(e_5(z)+2ab)T+e_6(z)-b^2 .
\]
Evaluating shows that $Y(X(z))=(e_5(z)+2ab)z$ and $\sum X(z)_i^3=0$. Thus the two polar maps are inverse on the indicated open sets. In particular any smooth point tangent to the hyperplane in (1) must be $[y]$. The differential of the projective polar map is invertible there, by the inverse formula. The quadratic part on tangent directions modulo the radial line is therefore nondegenerate. This gives an ordinary double point of the section.

On the [multiplicative torus](unit_torus.md#2-add-up-the-multiplicative-entries), the row
\[
                    \ell_{ij}=y_0+y_i+y_j\qquad (1\le i<j\le5)
\]
kills the columns of $[B,\widehat S B]$. Indeed it is an unsigned vertex sum on $K_5$. Its values are the coefficients in $\sum_i y_i\, dx_i$ when expressed in variations of $t_{ij}-t_{ij}^{-1}$, by the centred triple formula. This differential is zero on torus tangents by the cubic. Thus this same polar point supplies an explicit obstruction to integral recovery. It is nonzero as a row whenever $e_5(x)\ne0$.

## 2. Fifteen other nodes and a nonvanishing formula

The singular locus of $Q=0$ in the sum-zero hyperplane consists of the fifteen lines where the coordinates are equal in pairs. Indeed $X(z)=0$ for a nonzero such projective point forces both remaining coefficients in the squared polynomial above to vanish, since at least two of the $z_i$ are distinct. All root multiplicities are even. Conversely paired values summing to zero give $X(z)=0$.

For a matching $M=(d,e,f)$ of the original labels let $s_1,s_2,s_3$ be the three pair sums of $x$. Intersect its singular line with $x^\perp$ to get $n_M$, constant on each of the pairs with respective values $(s_2-s_3,s_3-s_1,s_1-s_2)$. These three values are distinct since no $s_i$ vanishes. In particular the fifteen points are distinct.

Write the restriction to a line through $y$ in the form
\[
 Q(z+h y)=A(z)h^2+B(z)h+C(z),\quad z\in V=\{\mathbf1,x\}^\perp ,
\]
where
\[
 \begin{split}
 A(z)&=2p_2(y)p_2(z)+4(y\cdot z)^2-24\sum_i y_i^2z_i^2,\\
 B(z)&=4(y\cdot z)p_2(z)-16\sum_i y_i z_i^3,\qquad C(z)=Q(z).
 \end{split}
\]
There is a useful exact identity
\[
                    A(n_M)=-36(s_1s_2s_3)^2 .                         \tag{2}
\]
For its proof use symmetry of the quadratic expression in $y,z$. Put $v_i=s_{i+1}-s_{i+2}$ cyclically. The part constant on each pair in the sum-zero hyperplane lies in the Hessian kernel at $n_M$, since it is the linear space of paired singular points. The pair-difference coordinates of $y$ are $s_i d_i$ for $d_i$ the two-entry differences of $x$. Thus
\[
 A(n_M)=\sum_i (p_2(n_M)-12v_i^2)s_i^2d_i^2.
\]
The three factors in parentheses equal $36s_{i+1}s_{i+2}$. The cubic equation on $x$ gives $\sum s_i d_i^2=-s_1s_2s_3$, proving (2). The same diagonal Hessian on the three differences is nonsingular. The extra hyperplane eliminates the paired direction modulo the radial line, so each $n_M$ is an ordinary double point of (1). Together with §1 this accounts for all singularities.

## 3. Recover the branch lines

Project from $y$ to the plane $\mathbb P(V/k y)$. The conic $A=0$ and the sextic $\Delta=B^2-4AC=0$ are independent of the lift from this plane. The conic is nonsingular by §1. The fifteen projected points lie off it by (2). Two cannot coincide since then the line through $y$ would have three double points on the quartic, forcing it to be contained, contrary to (2).

The double cover above $A\ne0$ has local equation $(2Ah+B)^2=\Delta$. Each of the fifteen projected points is a node of $\Delta$. The sextic is reduced. A repeated component away from the conic would give a singular curve on (1). A repeated conic factor would give $A\mid B$ and $A\mid C$, factoring the section, impossible since it has only isolated singularities. The same excludes $A\mid B$ and $A\mid C$ together even if no repetition was assumed. The genus formula for a reduced degree-six plane curve with $r$ components bounds the sum of its local genus defects by $10+r-1$. Thus fifteen ordinary nodes force six lines, all the crossings simple. Every line is defined over the ground field by its rational crossings. On $A=0$, the sextic is a square. Since none of the crossings is on the conic, each line is tangent. These rational tangencies split the conic.

**Which six lines?** Use the [pentads](segre.md#1-matchings-and-pentads) and write $n_{ab}=n_{\pi_{ab}}$. The five points with a common subscript $a$ are collinear. Here are short polynomial certificates that also give their cross ratios. Normalize the branch sextuple to $(\infty,0,1,l,m,o)$. For a matching $N_{ij}=(ab,cd,ef)$ use
$p_{ij}=\operatorname{sgn}(abcdef)[ab][cd][ef]$ with the usual homogeneous bracket. This harmless global scaling has $x_i+x_j=p_{ij}$. Set $X_i=\sum_{j\ne i} p_{ij}=4x_i$ in this calculation alone and $Y_i=6X_i^2-\sum_j X_j^2$. Form the $n$'s using $p$ for the pair sums. On original coordinate rows 0 through 3 let $D_{ij}=\det[Y,n_{0i},n_{0j},n_{12}]$, $L=X_4-X_5$ and $U=(m-l)(o-l)(o-m)$. The identities are
\[
 \begin{split}
 &\det[Y,n_{01},n_{02},n_{03}]=0,\\
 &(D_{12},D_{13},D_{24},D_{34})
   =216LU\,(-U,(m-1)(o-1)(o-m),lo(o-l),-o(o-1)).
 \end{split}                                                         \tag{3}
\]
[The integer calculation](segre.py) checks (3) on the entire grid $\{0,\ldots,5\}^3$, including collisions. This is a polynomial proof. Each $X_i$ and $n$ is separately affine, and both sides of each identity have degree at most five in each variable. Restriction to four coordinate rows suffices generically because $L\ne0$ gives an invertible chart on $V$. Permuting proves the collinearities on every pentad, and the rank conditions extend to all the nondegenerate specializations by polynomial identity. Five collinear crossings must lie on a component since $5\cdot2>6$. Distinct pentads give distinct components since a line contains only five crossings.

On the tangent at one point of a conic the intersection with another tangent is parametrized projectively by the second contact point. This is immediate in the model of binary quadratics divisible by the linear factor at the first contact. The quotient $D_{12}D_{34}/(D_{13}D_{24})=(m-l)/(l(m-1))$ is exactly $[12][34]/([13][24])$. As the permutation action on pentads is full, this gives every cross ratio. At another chart the determinant ratios extend by the same identity and distinctness. Thus the original six branch points occur with the specified labels.

## 4. A rational map in both directions

Identify the projected plane with the plane of binary quadratics $q$ by the split conic and its six tangents. The point $n_{ab}$ represents the product of the linear forms vanishing at $r_a,r_b$. In computations use three such independent points, say $01,02,12$, and fix their relative scalings with a fourth in general position such as $34$. A linear lift $z(q)$ then gives
\[
         \Delta(z(q))=c^2\prod_a q(r_a).
\]
Here take all roots in a common finite chart. The scalar really is a square in the ground field. At a square $q=L^2$ avoiding all six roots the conic equation gives $c=B(z(L^2))/\prod_a L(r_a)$. On the monic chart $q=(S-uT)(S-vT)$ put $w=(2Ah+B)/c$. Then
\[
          w^2=f(u)f(v),\qquad h=(cw-B)/(2A).
\]
This is the [same Kummer model as the forgotten fibre](segre.md#6-the-information-omitted-by-projectivizing). The formulas identify dense opens. The smooth resolutions agree since minimal smooth K3 surfaces which are birational are isomorphic. We do not infer equality of singular-model counts from a birational map. Both resolutions here have sixteen split ordinary nodes to resolve, and [the numerical checks](polar.md) also enumerate the quartic itself.
