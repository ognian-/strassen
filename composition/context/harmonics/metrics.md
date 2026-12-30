# Which future metrics can a rotation scheme serve?

Take real $2\times2$ matrices $A,B$ and $J=\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)$. First install scalar bilinear products that recover both $AB$ and $AJB$. This gives $A R_\theta B$ for every planar rotation $R_\theta$. Keep the products. Later the receiver specifies a symmetric positive definite metric $G$ and also wants $A G^{-1}B^T G$. How many **additional** products are necessary?

The first installation can be optimal at **11** products. Every such installation has exactly four exceptional complex projective directions. They form a noncocircular quartet. Each positive metric landing on one of them costs **three** additional products, and every other positive metric costs **four**. The quartet can be prescribed arbitrarily subject to the noncocircular condition. For the standard Strassen seven extended to eleven, the sole exceptional positive metric up to scale is Euclidean. A quarter turn inserted on the common edge gives exactly the same answer after the rotation extension.

Here is the sharp trade-off when the future metric can be any positive definite one. The receiver requests one metric at a time and the additions may depend on it.

| Maximum number of additional products promised | 4 | 3 | 2 | 1 | 0 |
|---|---:|---:|---:|---:|---:|
| Minimum number installed for the rotation task | 11 | 13 | 14 | 15 | 16 |

In particular, buying a twelfth product can help an entire circle of directions but cannot improve the worst case over positive metrics. These statements concern real bilinear circuits with free linear input and output maps and all old product values accessible. If only the two old matrix outputs are stored, the answer to every single positive metric request is four. We make no arithmetic minimality claim over integer coefficients.

## 1. Two harmonics and the exact incremental price

Write $x=A_{:1}+iA_{:2}$ and $y=(B_{1:}-iB_{2:})^T$. Then $xy^T=AB+iAJB$. For complex columns $u,w$ a general real product is
\[
  \operatorname{Re}(u^T x)\operatorname{Re}(w^T\bar y)
  =\tfrac12\operatorname{Re}\big(x^T D y+x^T E\bar y\big),
  \qquad D=u\bar w^T,\quad E=uw^T.
\]
We suppress the common half. The coordinates $(D,E)$ are unique over the reals. For fixed $x$, varying $y$ tests the full real-linear functional. Equivalently, on each entry pair the real and imaginary parts of $x_j y_k$ and $x_j\bar y_k$ are four independent forms on two real planes.

Let $M$ be the real span of all installed pairs and $L$ its projection onto the $E$ coordinate. The ability to answer all rotations means that $M$ contains every $(D,0)$. Thus
\[
  M=\mathbb C^{2\times2}\oplus L,\qquad
  \#\text{installed products}\ \ge 8+\dim_{\mathbb R}L .
\]
Necessarily the installed $D$ matrices span all matrices over $\mathbb C$ as well.

For $G=\left(\begin{smallmatrix}a&b\\b&c\end{smallmatrix}\right)>0$ set
\[
 w_G=(-b+ic,\ a-ib)^T,\qquad
 t_G(B)=(GB)_{12}-(GB)_{21}=\operatorname{Re}(w_G^T\bar y).
\]
Since $B^TG-GB=t_G(B)J$, the extra output after subtracting $AB$ is $t_G(B) A G^{-1}J$. Its real scalar components span all forms $\ell(A)t_G(B)$. Their $E$ projection is
\[
 F_w=\{uw^T:u\in\mathbb C^2\},\qquad w=w_G .
\]
This is a real four-space. Consequently the exact additional price is
\[
 \boxed{\quad p_L([w])=4-\dim_{\mathbb R}(L\cap F_w).\quad} \tag{1}
\]
Indeed each additional product can enlarge the quotient by at most one dimension. Conversely choose representatives $uw^T$ of a basis of $F_w/(L\cap F_w)$ and buy their defining products. All accompanying $D$ terms are already available. This proof permits arbitrary bilinear products for the lower bound.

In the projective coordinate $z=w_2/w_1$ the metrics occupy the **open lower half-plane** since
\[
 z=\frac{-b(a+c)+i(b^2-ac)}{b^2+c^2}.
\]
Each ray of positive metrics occurs exactly once. To check surjectivity put $z=s-it$ with $t>0$. Normalize $c=1$, take $b=-s/(1+t)$ and $a=t+s^2/(1+t)$. Then $ac-b^2>0$ and the ratio is $z$. This normalization is forced by the equations for its real and imaginary parts. All arguments below work with the projective directions. Multiplying $w$ by a nonzero complex scalar preserves $F_w$.

A specified metric always requires at least fourteen products jointly with the rotations. In fact, if $F_w\subseteq L$ and $v\ne0$ satisfies $w^Tv=0$, the map $E\mapsto Ev$ has kernel $F_w$. On installed products, $Ev=u(w_{\rm slot}^T v)$ and $D\bar v=u\overline{w_{\rm slot}^T v}$ have the same complex span, of dimension two. The image of $L$ therefore has real dimension at least two, giving $\dim_{\mathbb R}L\ge6$. Two distinct positive metric rays requested **simultaneously** force all sixteen real bilinear dimensions, since their two $F_w$ sum to the entire second harmonic.

## 2. Why eleven products give four exceptional directions

Put $S=\operatorname{span}_{\mathbb C} L$. No singular nonzero matrix can annihilate $S$ under the entrywise bilinear pairing. Indeed such an annihilator has rank one and gives $(p^Tu)(q^Tw)=0$ for every slot. Then $(p^Tu)(\bar q^T\bar w)=0$ excludes one complex linear reading of $D$. A complex subspace of $2\times2$ matrices of dimension at least two contains a nonzero singular matrix, by the homogeneous determinant on any projective line. Hence $\dim_{\mathbb C}S\ge3$ and every installation needs at least eleven products.

At eleven, $\dim_{\mathbb R}L=\dim_{\mathbb C}S=3$. The single complex equation for $S$ has invertible coefficient matrix. Apply independent invertible complex coordinate changes $E\mapsto P E Q^T$ and $D\mapsto P D\bar Q^T$. These send products to products and $F_w$ to $F_{Qw}$. By choosing $P$ appropriately, even with $Q=I$, the equation for $S$ becomes symmetry. Its rank-one directions are the conic
\[
 r_z=(1,z)^T,\quad r_\infty=(0,1)^T,\qquad P_z=r_z r_z^T,\quad z\in\mathbb{CP}^1 .
\]
The corresponding $D$ directions are $H_z=r_z\bar r_z^T$. We can still change $z$ by any Möbius map by using the same basis change on both factors.

The $H_z$ for four points span the four-dimensional complex matrix space if and only if those points are distinct and not on a single generalized circle, where a straight line includes infinity. Indeed a Möbius transformation can send the first three distinct points to $0,\infty,1$. Their matrices span the symmetric space, and the fourth matrix lies outside it exactly when the fourth parameter is nonreal. The circle assertion follows also from this test since Möbius maps carry circles and lines to circles and lines.

The installed $D$ matrices therefore furnish four such parameters. Normalize them to $0,\infty,1,z$ with $z$ nonreal. The identity
\[
 P_z=(1-z)P_0+zP_1+z(z-1)P_\infty
\]
determines $L$ up to a common complex phase. Each of the four directions has a nonzero representative in $L$, and the first three are complex independent. Scale $L$ to put $P_z$ in it. The unique complex coordinates of $P_z$ in the first three directions force
\[
 L=\operatorname{span}_{\mathbb R}\{(1-z)P_0,\ zP_1,\ z(z-1)P_\infty\}.
\]
Such scaling changes none of the intersection dimensions.

A further direction $P_v$ with $v\ne0,1,\infty$ can occur up to complex multiple only if
\[
  \frac{v-1}{z-1}\in\mathbb R,\qquad
  \frac{z}{v}\in\mathbb R .
\]
These follow by taking ratios of the three scaled coordinates of $P_v$. Since $z$ is nonreal, the two real lines through $0,z$ and $1,z$ intersect only at $z$. Also $L$ contains at most one real line on any given complex matrix line, since a real basis of $L$ is complex independent. Within the symmetric space the only possible nonzero elements of $F_{r_v}$ are multiples of $P_v$. This proves the claimed four-point criterion by (1).

### Realization

Choose any noncocircular quartet, normalize as above, and take the three displayed generators of $L$ followed by $P_z$. For each generator $E=u w^T$ use any nonzero factorization. Rotating both factors by $\lambda$ of modulus one multiplies $E$ by $\lambda^2$ and leaves $D$ fixed. Equivalently, to **keep $E$ fixed**, replace $(u,w)$ by $(\lambda u,\bar\lambda w)$, multiplying $D$ by $\lambda^2$.

For each of the first three directions use the latter replacements with $\lambda=1,e^{i\pi/4},i$. The differences supply $D$ and $iD$ with zero $E$, and the sum of the first and last supplies the pure $E$. Use two replacements $1,e^{i\pi/4}$ for the fourth direction, whose pure $E$ is already available. Since the four $D$ directions are complex independent, these $3+3+3+2=11$ slots work. Undo the coordinate changes to realize the prescribed quartet.

For instance $z=-i,-2i,1-i,2-i$ are four eligible metrics, since three points are collinear and the fourth lies off that line. A library for positive diagonal metrics can optimize at most three of them at eleven slots, since their parameters lie on the imaginary axis. Any three distinct such points can be completed using one point off the axis. Together with (1), this proves the fourteen-product joint lower bound is attainable for every single positive metric.


## 3. What the actual seven Strassen products buy

Use the seven slots of [the original presentation](../../../hub_composition.py#L19-L27). To specify the convention with no dependence on that file, put $A=\left(\begin{smallmatrix}a&b\\ c&d\end{smallmatrix}\right)$ and $B=\left(\begin{smallmatrix}e&f\\g&h\end{smallmatrix}\right)$ in this paragraph. The seven products in order are
\[
 (a+d)(e+h),\quad (c+d)e,\quad a(f-h),\quad d(g-e),\quad
 (a+b)h,\quad(c-a)(e+f),\quad(b-d)(g+h).
\]
The usual combinations $m_1+m_4-m_5+m_7,\ m_3+m_5,\ m_2+m_4,\ m_1-m_2+m_3+m_6$ give $AB$ in row order.

In the coordinates of §1 their $E$ matrices are
\[
\begin{aligned}
 E_1&=(1,-i)^T(1,-i),\\
 E_2=-E_4&=(1-i)e_2 e_1^T,\qquad
 E_3=-E_5=(1+i)e_1e_2^T,\\
 E_6=E_7&=(-1,1)^T(1,1),\qquad
 E_1=E_2-E_3-E_6 .
\end{aligned}
\]
Here $e_1,e_2$ are the two coordinate columns. Thus the original seven products already determine a three-dimensional $L$, with right parameters $-i,0,\infty,1$.

Four more slots give all rotations. One direct choice is to take the product from each of $1,2,3,6$ with $u$ multiplied by $e^{i\pi/4}$ and $w$ by $e^{-i\pi/4}$. Subtract the old versions. These four differences are pure $(i-1)D_j$ directions. The original $AB$ supplies all real $D$ matrices. The new imaginary parts span the rest, since $D_2=(1-i)e_2e_1^T$, $D_3=(1-i)e_1e_2^T$ and the diagonals of $D_1,D_6$ are $(1,1)$ and $(-1,1)$.

Every eleven-slot completion must keep the same $L$ by dimension. Its only positive metric direction is $-i$, the Euclidean metric. Its price drops to three even though the original trace slot uses $\operatorname{tr} B$ rather than $B_{12}-B_{21}$. The explanation is that $w_I=(i,1)^T=i(1,-i)^T$. The phase in $w$ can be absorbed on the left in $E$. Correcting the accompanying $D$ is free **once both rotations are available**.

Now twist the original multiplication by $A'=A J^{-1}$ and $B'=JB$. On complex coordinates $x'=ix$ and $\bar y'=i\bar y$. Hence every old $E$ is negated and every old $D$ unchanged. The space after completing to eleven products is exactly the same. A twist that changes the cost of a transpose request immediately after seven products can have zero effect on the same request after the four extra products.

### Every real change of the three bases

In fact let $A'=U A V^{-1}$, $B'=V B W^{-1}$ with $U,V,W$ arbitrary real invertible matrices. Apply the same seven forms to these primed inputs. Then $A'B'=UABW^{-1}$ still gives $AB$. Every such installation admits completion to eleven for the original rotations. For $\det(W^{-1}V)>0$ exactly one positive metric ray is exceptional, and for $\det(W^{-1}V)<0$ none is.

Here are the details. First take $U=W=I$. Write $v_j=V_{j1}-iV_{j2}$ and $\delta=\det V$. For the right factor $B'$ the coefficient columns of slots $1,2,3,4,5,6,7$ are respectively
\[
 (v_1,v_2)^T,\quad v_1 e_1,\quad(v_1-v_2)e_2,\quad
 (v_2-v_1)e_1,\quad v_2e_2,\quad v_1(e_1+e_2),\quad v_2(e_1+e_2).
\]
For $A'$ the coefficients of the first and second entries of a row in its complex coordinate are $i v_2/\delta$ and $-i v_1/\delta$. Thus
\[
\begin{aligned}
 E_2=-E_4&=i(v_2-v_1)v_1 e_2e_1^T/\delta,\\
 E_3=-E_5&=i(v_1-v_2)v_2 e_1e_2^T/\delta,\\
 E_6=E_7&=i v_1v_2(-1,1)^T(1,1)/\delta,\qquad E_1=E_2-E_3-E_6 .
\end{aligned}
\]
The three independent lines still give real dimension three. The four $D$ directions $1,2,3,6$ are complex independent. Indeed the last three span the trace-zero complex matrices, and $D_1$ has trace $i(v_2\bar v_1-v_1\bar v_2)/\delta=2$. Reintroducing $U,W$ multiplies the matrices on the left by $U^T$ and the right by $W^{-T}$, preserving both independence tests.

For each of those four slots, one can add a variant keeping $E$ fixed and multiplying $D$ by a chosen $\zeta_j\in\{-1,i\}$. The choice can make the four differences independent modulo the real $D$ matrices. To see this, $\operatorname{Im}((\zeta_j-1)D_j)$ for the two choices span the real and imaginary parts of $D_j$. If every choice gave dependent columns after flattening these imaginary parts, multilinearity of the determinant would force the four complex $D_j$ themselves to be dependent. This proves completion.

Three of the exceptional right directions stay real under $W^{-1}$. The fourth is the line of
\[
 W^{-1}(v_1,v_2)^T
     =(P_{11}-iP_{12},P_{21}-iP_{22})^T,\qquad P=W^{-1}V.
\]
The imaginary part of its ratio is $-\det P/(P_{11}^2+P_{12}^2)$. This proves the orientation claim. For example $V=\operatorname{diag}(1,-1)$ with $U=W=I$ leaves **no** exceptional positive metric. A matrix with $V=J$ and $W=I$ instead has the same exceptional metric as $V=I$.


## 4. Why twelve cannot guarantee three more products on an open set

Suppose a rotation installation of length at most twelve achieves $p_L([w])\le3$ throughout a nonempty open set of projective directions. Thus $L$ has real dimension at most four and meets each $F_w$ there nontrivially. Its complex span has dimension three or four. We exclude both by elementary arguments.

### Complex span of dimension three

As in §2 normalize the complex span to the symmetric matrices. In this real six-space at least two independent real constraints cut out $L$. Write two of them as $\operatorname{Re} p(E)=\operatorname{Re} q(E)=0$ for complex linear forms $p,q$. For each $z$ in an open set there is a nonzero complex scalar $d$ with $dP_z\in L$. Therefore $p(P_z)/q(P_z)$ is real on the open set wherever defined. The denominator is a nonzero polynomial since the $P_z$ span. A holomorphic function with real values on an open disk is constant there by the Cauchy–Riemann equations. Polynomial identity now gives $p$ a real multiple of $q$ on the whole symmetric space, a contradiction.

### Complex span of dimension four

Here a real basis of $L$ is a complex basis of the entire matrix space. Let $\kappa$ be conjugation with respect to that basis, an invertible antilinear involution whose fixed set is $L$. Write $F_z=F_{r_z}$. On an open set, $F_z$ meets $\kappa(F_z)$ in a nonzero vector. In coordinates the determinant of the four flattened columns
\[
  e_1r_z^T,\quad e_2r_z^T,\quad \kappa(e_1r_z^T),\quad\kappa(e_2r_z^T)
\]
is a polynomial in $z,\bar z$. Its vanishing on an open set makes it identically zero in the two independent variables, by the invertible substitution $z=s+it,\ \bar z=s-it$. It follows that **every** $F_z$ meets **every** $\kappa(F_v)$ nontrivially. The assertion includes infinity by homogeneity.

In particular $\kappa(F_v)$ meets $F_0,F_\infty,F_1$. Any complex two-plane meeting these three has a fixed left factor. Indeed taking one nonzero vector from the first and the second gives a basis $a e_1^T,b e_2^T$. Meeting the third forces $a$ and $b$ proportional. The left factors for distinct $v$ give distinct projective points because distinct planes $\kappa(F_v)$ have zero intersection.

Moreover, these factors are $R\bar w$ for a fixed invertible complex matrix $R$ when $v=[w]$. Choose $u_0$ and a column of $\kappa(u_0w^T)$ giving a nonzero antilinear map $w\mapsto R\bar w$. Such a choice exists by invertibility. Rank one for $R$ would give a constant left factor for all but one right direction, impossible. Hence $R$ is invertible and the selected column always supplies the left direction. Each nonzero installed $E_j=u_jw_j^T$ is fixed by $\kappa$. Thus $u_j$ is proportional to $R\bar w_j$, forcing every $D_j$ into the complex three-space of $R$ times symmetric matrices. This contradicts the rotation task and completes the proof.

## 5. All worst-case prices

Let $k=8-\dim_{\mathbb R}L$. Write $L$ as the common kernel of $k$ independent real functionals $\operatorname{Re}\operatorname{tr}(C_j^T E)$. Restriction to $E=uw^T$ gives $\operatorname{Re}(u^T C_j w)$. Hence (1) takes the equivalent form
\[
                p_L([w])=\dim_{\mathbb R}\operatorname{span}\{C_jw:1\le j\le k\}. \tag{2}
\]
Real independence of these restricted forms is the same as real independence of their coefficient columns, since $u$ ranges over the full complex plane pair.

**Price zero** on an open set forces every matrix $C_j$ to vanish. **Price at most one** on an open set implies $k\le1$. If there were two independent constraints, one evaluated column would be a real multiple of the other on a disk avoiding zeros. The multiple is a holomorphic quotient of components, so is constant. This contradicts independence by polynomial identity.

**Price at most two** on an open set implies $k\le2$. Suppose $k\ge3$. If any two columns $C_i w,C_j w$ are complex independent somewhere, they are independent on a disk in the open set by polynomial identity. A third column then has two real coordinates in that basis. Those coordinates are holomorphic by the inverse matrix formula, hence constant, contradicting independence. Otherwise the columns are complex collinear at each $w$.

An invertible $C_i$ in this latter case would give $C_i^{-1}C_j$ preserving every line, hence scalar. All $C_j$ would lie in one complex line, of real dimension two. Thus each nonzero $C_j$ has rank one, and their images must be a common complex line, by taking a $w$ outside all their kernels. Write $C_j=a b_j^T$ for a fixed $a\ne0$. All constraints then factor through the one-row projection $E\mapsto a^T E$. Since that projection is surjective, its image on $L$ has real dimension $4-k\le1$. On installed slots the projected rows are
\[
              a^T E_j=(a^T u_j)w_j^T,\qquad
              a^T D_j=(a^T u_j)\bar w_j^T.
\]
If all the first rows lie in a real line, the second rows lie in a complex line. This contradicts full complex span of the $D_j$.

Combined with §4 these bounds give the first four lower bounds in the table, since at least $16-k$ installations are required. The last lower bound is §2. To attain prices $j=0,1,2,3$, start with the twelve products for the four coordinate directions $E_{ab}=e_a e_b^T$, three products per direction as in §2. Their $E$ span is the real matrix space and the complete first harmonic is available. Add one slot with $E=iE_{ab}$ for each of $4-j$ distinct coordinates. Then $k=j$ and (2) gives the promised upper bound. For price four the eleven-slot construction suffices.

This also exhibits the boundary case at twelve. Before the extra slots, every real right direction gives a two-dimensional real intersection with $L$, hence price two. A complex change of right basis can move that real projective line to the imaginary axis. Thus a single twelve-slot installation serves **every positive diagonal metric** with two additions. No installation of eleven can give even price three for four different diagonal metric rays. For a metric outside that generalized circle the displayed twelve-slot installation requires all four additions.

The distinction is between knowing the family of allowed future questions and knowing which particular question will arrive. For a finite quartet the obstruction already depends on the geometry of the family. For an open set it forces the exact table even if the set is arbitrarily small.
