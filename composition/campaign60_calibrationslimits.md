# A stationary dimension can hide two different alternating prices

[Physical settings and task](campaign60_calibrationssupport.md) · [Growth](sixty/calibrationssupport.py) · [Growth archive](../artifacts/campaign60/calibrationssupport.json) · [Splitting calculations](sixty/calibrationsembeddings.py) · [Classes](../artifacts/campaign60/calibrationsembeddings.json) · [Collisions and lifts](sixty/calibrationstwists.py) · [Exceptional masks](../artifacts/campaign60/calibrationstwists.json) · [Independent checks](../test_composition60_calibrationswires.py)

Specify any nonempty retained mask on each half of the golden address. Use the same masks independently at every physical block. In this chapter **eventual** means beginning with the first degree attaining the final dimension. For these $127^2$ choices this always happens by degree fourteen. A map may be chosen separately for each length and known pair of masks. The [four-setting study](campaign60_calibrationssupport.md) separately requires a common map before disclosure.

**Only one pair** of masks, $(36,32)$, gives an alternating eventual **rational** price. Its normalized dimension reaches eleven at block ten. A length of eleven costs four branches. Twelve costs three. This repeats forever, even though no two of the unnormalized spaces ever agree. The only pair that actually alternates its **spaces** is $(32,96)$. There the rational price is constantly three and the **integral** price at multiplier one alternates between four on odd lengths and three on even lengths. These are different tests of what comes back after two more blocks.

## All dimensions and eventual prices

Write $k$ for the effective count of legs from the physical masks. The table gives all eventual rational and integral prices. A single number in the last column settles every nonzero integer multiplier. A pair there prices odd and even multipliers in that order. The moving exceptions lower down use the parity of the **length** explicitly.

| $k$ | Final dimension | Masks | Rational | Integral |
|---:|---:|---:|---:|---|
| any | 1 | 69 | 1 | 1 |
| 2 | 3 | 916 | 2 | 2 |
| 3 | 4, 5 or 6 | 4, 21 or 62 | 2 | 2 |
| 3 | 7 | 5,845 | 3 | 3 |
| 4 | 11 | 1 | odd length 4, even length 3 | same |
| 4 | 13 | 1 at $(64,33)$ | 3 | 3 |
| 4 | 13 | 1 at $(64,34)$ | 4 | 4 |
| 4 | 13 | 7 others | 4 | 4 |
| 4 | 14 | 3 at $(33,32),(34,32),(35,32)$ | 3 | 3 |
| 4 | 14 | 1 at $(32,96)$ | 3 | determinant test below |
| 4 | 14 | 2 at $(32,48),(64,66)$ | 4 | 4 |
| 4 | 15 | 9,196 | 4 | 6, 4 |

The last row comes from the full [four-leg pencil and parity theorem](campaign59_gocstep.md#upper-and-lower-prices). The full two- and three-leg cases use the corresponding [smaller field products](campaign60_calibrationssupport.md#lower-prices-from-a-smaller-physical-support). Inactive legs can be set to their constant direction in every lower bound or ignored with an integral coordinate reading in every construction.

## From products to a partition of the observations

Let $t^2=t+1$, $\bar t=1-t$ and $\tau=2t-1$. Split each active leg independently using the two evaluations at $t,\bar t$. An address $s$ for this operation is a binary mask on the four legs, with the low bit at the fourth leg. The bit one means conjugate. Write $\pi_s$ for the resulting product. Conjugating every active leg at once gives the conjugate value. After extending the field to $K=\mathbb Q(t)$ the active algebra is simply a product of $2^k$ copies of $K$. A nonzero rational functional in one leg has nonzero coefficients at **both** evaluations. Its formula is $x\mapsto\mathrm{Tr}(\gamma x)$ with $\gamma\ne0$. Thus a nonzero rational simple tensor is supported at every split coordinate.

Take $D$ to be the row at the first allowed diagonal address. Its values $D_s=\pi_s(D)$ are all nonzero. Let $H_m$ be the physical span in degree $m$. The normalized spaces $D^{-m}H_m$ stabilize at a unital algebra by the [growth argument](campaign60_calibrationssupport.md#beyond-the-four-deletions). Two coordinates $s,s'$ lie in the same class precisely when every row $v$ on the retained addresses satisfies
\[
  \pi_s(v)D_{s'}=\pi_{s'}(v)D_s .
\]
The limiting normalized space consists of **all** functions constant on these classes. For a given class choose one separating normalized row against each other class. Subtract its value on the other class and divide by the nonzero difference. Multiplying the resulting functions produces the indicator of the given class. This proves equality after extending the field, hence the class count is the dimension over $\mathbb Q$.

On a class of size greater than one the original space in degree $m$ therefore has coordinates proportional to $(D_s^m)_s$ on that class. If each such class has constant $D_s$, the spaces are stationary. If some entries differ only by a sign and all within-class ratios are signs, they alternate. Otherwise they never repeat because the field is real. The counts are **15,957**, **one** and **171** respectively. The stationary cases are exactly those attaining $2^k-1$. The growth check groups the physical row sets into 10,105 distinct sets, including the zero row where present. It computes the dimensions by direct multiplication and elimination. The splitting check independently counts the classes. For example $(3,64)$ has just two independent rows and seven eventual classes. Its normalized algebra is generated by a single element with seven distinct coordinate values. Powers zero through six of that element are independent by interpolation. This predicts the entire progression $2,3,4,5,6,7$.

At width one every row is a multiple of $D^m$. A single integral branch can attain any requested integer multiple of $5^m$ on this tensor. In general the greatest common divisor of an integer tensor's entries is attained by a product of integer linear forms. For the first flattening take a row combination with this content by integer Smith reduction, then repeat on the smaller tensor. Here the content divides $5^m$, which is the constant coefficient after ordinary multiplication.


## A second multiplication gives a binary pairing

Suppose a nonempty proper subset $s$ of the active legs shares a class with its complement. Bundle the legs in $s$ by ordinary multiplication into $x$, and the others into $y$. Then $\pi_0=xy$ and $\pi_s=\bar x y$. At the physical addresses the former is rational and the latter lies in $\mathbb Q D_s^m$. A tensor of the following form therefore suffices,
\[
 F(x,y)=\lambda(xy)+\mu(\bar x y),\qquad \lambda(1)=h,\quad\mu(D_s^m)=0.
\]
At width fourteen this is **every** solution. There are exactly two independent constraints on the physical space, from the ordinary evaluation and this new class. The difference of any two solutions annihilates that space. The two free parameters in this formula are independent because they live on disjoint split pairs. With $p=\lambda(t),q=\mu(1),r=\mu(t)$ the pairing matrix on $1,t$ is
\[
 \Gamma=\begin{pmatrix}h+q&p+r\\p+q-r&h+p-q\end{pmatrix}.
\]
It is integral precisely when $p,q,r$ are integral, for integral $h$. Read $q$ at the first corner, then $p$ at the last and $r$ at the upper right. Bundle multiplication itself uses no divisions.

When $\Gamma$ has rank one, the cost is the product of the costs of its two nonzero product functionals for group sizes $1+2$, $1+3$ or $2+2$. The first two lower bounds follow by fixing the lone leg at a nonzero response. For the last, cross the groups in a matrix flattening, giving rank four. Every integral matrix of rank one factors integrally. A binary field product costs two. For a ternary product with reading $L$, use the two coordinate readers $a,b$ and expand
\[
 L(uvw)=a(u)a(v)(L(w)-L(tw))+b(u)b(v)L(w)
 +(a+b)(u)(a+b)(v)L(tw).
\]
Its rational price is at least three since the two-dimensional slice space consists entirely of invertible nonzero matrices and zero. When $\Gamma$ is invertible and one leg stands alone, changing its basis over $\mathbb Q$ gives the full field-product tensor. For $2+2$ with invertible $\Gamma$, both sides of the group flattening have the field pencil as image. Three simple terms would have to span only two dimensions on at least one side. This forces a rank-one matrix in the pencil. Thus $2+2$ always costs at least four.

### Correcting units

Multiplying one input in $x$ by $t^j$ and one in $y$ by $t^{-j}$ preserves $xy$ and multiplies $\bar x y$ by $(-1)^j t^{-2j}$. These changes and their inverses are integral. Thus if $D_s$ is proportional over $\mathbb Q$ to $\tau^e t^\ell$ with $e=0$ or $1$, the length-$m$ line reduces to the one generated by $\tau^{em\bmod 2}t^{\ell m\bmod 2}$. Here $\tau^2=5$ and $\tau t=2+t$.

At $h=1$ the following entries give rank-one $\Gamma$.

| Reduced generator | $p$ | $q$ | $r$ |
|---|---:|---:|---:|
| $1$ | 2 | 0 | 1 |
| $t$ | 0 | 1 | 0 |
| $2+t$ | 3 | 1 | $-2$ |

There is a second option if $s$ is tied to the ordinary evaluation itself. Write $(D_s/5)^m=A+Bt$ with $A,B$ integral. Now it suffices to have $\lambda(1)+\mu(A+Bt)=1$. The pairing matrix with entries $u,v,w,z$ in row order gives five times this reading as
\[
 (3+2A+B)u+(-1+A+3B)v+(-1+A-2B)w+(2-2A-B)z.
\]
Indeed $\mu(1)=(2u+v+w-2z)/5$ and $\mu(t)=(u+3v-2w-z)/5$. The two diagonal coefficients sum to five. Hence the content of this integer matrix divides five. A rank-one integral $\Gamma$ attaining five exists by the same Smith argument. Only $\Gamma$ must be integral here.

For all 87 three-leg masks of width four through six the [class lists](../artifacts/campaign60/calibrationstwists.json) exhibit either a one-leg evaluation with $e=0$ or a one-leg evaluation tied to the ordinary one in this integral fashion. Thus two suffice. Every such mask also has a singleton class away from ordinary multiplication. A successful functional must vanish there, precluding a single rational product of readings. The same tied calculation covers $(64,33)$ with one conjugated leg and $(64,34)$ with two. Here the tied class and its complement exhaust the constraints beyond ordinary multiplication. Every solution is a pairing with the one displayed condition on $A,B$, by dimension. The rational lower bounds are three and four.

### The unique alternating space

The six width-fourteen cases have these extra pairs. In the first row the final dimension is reached at degree thirteen for the first two masks and at degree five for the third.

| Masks | First degree | $s$ | $D_s$ |
|---|---:|---:|---|
| $(33,32),(34,32),(35,32)$ | 13, 13, 5 | 2 | $-5 t\tau$ |
| $(32,96)$ | 3 | 4 | $\tau$ |
| $(32,48),(64,66)$ | 13 | 3 | $5t^{-2}\tau$ |

The first row reduces to $1$ or $2+t$. The cost is always three even integrally. The second row reduces to $1$ for even lengths and to $\tau$ for odd lengths. On the latter line $q=2r$ and
\[
 \det\Gamma=h^2+hp-p^2-5r^2.
\]
Three branches are possible exactly when this vanishes for allowed coefficients. Rationally $h=2,p=r=1$ scales to every multiplier. Integrally one need only try $p$ in the bounded interval where $h^2+hp-p^2\ge0$. At $h=1$ this gives $p=0,1$ and neither works. At $h=3$ take $p=4,r=1$.

Four always suffice integrally. Use $h=p=r=1$ to get the matrix with rows $(3,2),(2,0)$. Multiply one of the three legs of $y$ by $t$, an invertible integral change, to make its first column even. Write $A,B$ for the resulting column functionals on $x$. The ternary weight sequence is $A,B,A+B,A+2B$, and its expansion is
\[
 -B a^3 +(A+B)b^3+(A/2+B)(a+b)^3+(A/2)(a-b)^3 .
\]
Undo the change on that one leg and scale by $h$. This completes the integral criterion, including the alternating unit price.


### Two conjugated legs

In the last row of the table the even degrees are settled by $1$. The odd degrees reduce to $\tau$. The determinant obstruction for one leg no longer prices the tensor. At $h=1,p=8,q=-6,r=-3$ we have
\[
  \Gamma=\begin{pmatrix}-5&5\\5&15\end{pmatrix}.
\]
Order the four arguments as the two in $x$ followed by the two in $y$. Four integral branches suffice.

| Multiplier | First | Second | Third | Fourth |
|---:|---|---|---|---|
| $-1$ | $(1,-1)$ | $(1,0)$ | $(2,5)$ | $(1,2)$ |
| $5$ | $(1,1)$ | $(1,2)$ | $(3,2)$ | $(1,1)$ |
| $-1$ | $(3,2)$ | $(2,5)$ | $(1,0)$ | $(3,1)$ |
| $5$ | $(1,0)$ | $(0,1)$ | $(4,-1)$ | $(1,0)$ |

To check this, form the product of the four readings in each row and sum with the indicated multipliers. For binary index words $i,j,k,l$ the result is $P_{i+j}^\top\Gamma P_{k+l}$ with $P_0=(1,0)^\top,P_1=(0,1)^\top,P_2=(1,1)^\top$. These sixteen identities constitute the entire upper proof.

The search for this list went through several failures. A small signed alphabet missed it. In the first-order test, all 90 binary four-term decompositions of the residue targets admitted lifts modulo four. This also defeated the conjectured quick impossibility test. The [tangent check](sixty/calibrationstwists.py) varies $p,r$ by two and changes one leg at a time by twice either coordinate vector. Products of two changes vanish modulo four. Distinct terms suffice modulo two since the crossed flattening already has rank four there for the surviving targets.

For a better construction let $H$ be the four-by-four matrix grouping legs one and three against two and four. In an invertible four-term decomposition with columns $v_i,w_i$ on the respective sides and scalar charges $d_i$ we have $w_i^\top H^{-1}v_j=\delta_{ij}/d_i$. Try each second leg proportional to the first acted on by multiplication by a fixed golden integer, and similarly for the fourth relative to the third. Keep each image primitive. This turns the equations into an orthogonality check on the first-side products. The displayed list works with the matrices
\[
  \begin{pmatrix}0&1\\1&1\end{pmatrix},
  \qquad
  \begin{pmatrix}3&1\\1&4\end{pmatrix}
\]
up to signs. The second determinant is eleven. For example $(2,5)$ goes to $(11,22)$ and the primitive reading is $(1,2)$. Simply changing coordinates by integral units would miss this particular pairing. The upper proof needs no claim that the search enumerated every possibility.

## The other seven masks of width thirteen

After removing the two masks tied to ordinary multiplication, each has the ordinary pair, two conjugate pairs of size two and ten singletons. These two extra classes involve two selected legs. In the split coordinates of those legs their positions have one of two forms, up to renaming and replacing a representative by its conjugate. They are either the two single conjugations, or one single and the double conjugation. This can be read directly in the [exception list](../artifacts/campaign60/calibrationstwists.json). Combine the other two legs into $z w$. All agreeing tensors therefore take the form
\[
 \operatorname{Tr}\big[(\alpha xy+\beta\bar x y+
        \gamma x\bar y)zw\big]
 \quad\text{or}\quad
 \operatorname{Tr}\big[(\alpha xy+\beta\bar x y+
        \gamma\bar x\bar y)zw\big].
\]
The two extra coefficients are either both zero or both nonzero, because the two readings on their class are proportional with nonzero ratio. The initial coefficient satisfies $\operatorname{Tr}(\alpha)=h\ne0$. Thus the left bilinear map has no common kernel in $x$ or $y$, by independence of identity and conjugation over $K$.

If the flattening against $zw$ has rank one, the tensor is the product of two invertible matrices and costs four by crossing the groups. If its rank is two, the right image is the field pencil. Three terms would have to span three dimensions on the right, so the three left matrices would span exactly two. None can be proportional to another. Otherwise a contraction annihilating the repeated line leaves a single nonzero rank-one matrix in the right image. Three distinct projective points of determinant zero on a line force the determinant to vanish identically on it. Two independent rank-one matrices spanning such a line have either a common row direction or a common column direction, contrary to the absence of a common kernel. Thus all seven cases cost four rationally and for even multipliers by the full four-leg upper formula.

### Five unit ratios

Write $\mathcal O=\mathbb Z[t]$. Its integral trace dual is $\mathcal O/\tau$, since $\operatorname{Tr}((u+vt)/\tau)=v$ and $\operatorname{Tr}((u+vt)t/\tau)=u+v$. In particular the trace pairing with the dual gives all integral functionals.

The masks $(32,33),(48,32),(52,32),(32,80),(64,48)$ have the first form. The extra class relates the two single conjugations with a ratio that is a golden unit, allowing a complement on one of them. The one-block ratios from $D$ are respectively $t^{-1},t^{-1},t^{-1},-t^5,t^3$. Given $\beta$ the cancellation fixes $\gamma$ by a unit times $\beta$ or $\bar\beta$, using the appropriate power of the ratio and the necessary sign. Thus $\epsilon=N(\gamma)/N(\beta)$ is a known sign.

Choose $\alpha=t$ of trace one and set $\beta=-\epsilon t\alpha$. For $x=1$ and $t$ the map
\[
  y\longmapsto(\alpha x+\beta\bar x)y+\gamma x\bar y
\]
is singular. The determinant of $y\mapsto uy+v\bar y$ over $\mathbb Q$ is $Nu-Nv$, by splitting into the two evaluations. Here $N\gamma=-\epsilon N\alpha$, $N(1-\epsilon t)=-\epsilon$ and $N(t+\epsilon)=\epsilon$. Thus each integral ternary slice on $y,z,w$ factors as a reading on $y$ times a matrix on $z,w$. The rank-one flattening between them factors integrally and the matrix costs at most two terms. Reading the two coordinates of $x$ gives four.

### Two nonunit ratios

The second form occurs at $(32,72)$ with $s=8$ and $s'=12$, and at $(65,32)$ with $s=2$ and $s'=3$. Write
\[
  \beta=-R\gamma,\quad R=(D_{s'}/D_s)^m
       =\left(\frac{L t^{-2}}{d}\right)^m,\qquad L=a+t.
\]
Use $(a,d)=(3,1)$ and $(7,5)$ respectively. The one-block ratios are $5-2t$ and $(13-6t)/5$. In both cases $NL=11d$. We still want two singular slices, allowing interpolation between them to have a denominator if the first slice pays for it.

Put $m=2k+u$ with $u=0,1$ and set
\[
 D_*=d^{k+u},\quad
 V=v+t=\begin{cases}1+t&u=0,\\L&u=1,\end{cases}
 \quad s_*=\frac{11^k}{D_*},\quad S=s_* V,\quad e=R/S.
\]
Then $Ne=1$ since $NV=(11d)^u$. Define $J=L$ for $d=1$ and $J=L/\tau$ for $d=5$. The latter equals $-1+3t$. Thus $|NJ|=11$, and
\[
 e=t^{-2m-2(1-u)}(L/\bar L)^k
\]
makes $e\bar J^k$ a signed unit times $J^k$. For an element $U\in\mathcal O$ to be chosen, let
\[
 \gamma=D_*\bar J^k U/\tau,\qquad
 \beta=-e S\gamma,\qquad
 \alpha=e(1+S)\gamma.
\]
All three belong to the integral trace dual. The numerator determining $\alpha$ up to an integral unit and $U$ is
\[
 (D_*+11^k V)J^k .
\]
This is primitive. The first factor has coprime coefficients since $D_*$ and $11$ are coprime. For $k>0$ its reduction modulo eleven is a nonzero scalar. The powers of $J$ have no possible common prime in their coordinates except eleven by their norm. Modulo eleven the polynomial splits with distinct roots $4,8$, and $J$ has one nonzero evaluation because it has norm of absolute value eleven. The same holds for all its powers. Hence the product remains primitive. Multiplication by $U$ can therefore make $\operatorname{Tr}(\alpha)=1$. For a primitive $a_0+b_0t$ the possible $t$ coefficients of its multiples include one since $\gcd(b_0,a_0+b_0)=1$.

The $x$-slice now uses the map
\[
    y\longmapsto e\gamma\big(x+S(x-\bar x)\big)y
                  +\gamma\bar x\bar y .
\]
At $x=1$ it is singular and its coefficients belong to $D_*\mathcal O/\tau$. The next singular slice is at $x=t+q$ with $q=v+s_*NV$. Indeed
\[
  N(t+q+S\tau)-N(t+q)
     = 5s_*(q-v)-5s_*^2 NV=0 .
\]
Write $F_x$ for the resulting ternary tensor. The first slice $F_1$ is divisible by $D_*$, and $D_*q$ is integral. Thus $F_{t+q}=F_t+qF_1$ is also integral. For $x=x_0+x_1t$ the decomposition
\[
  (D_*x_0-D_*q x_1)\,(F_1/D_*)+x_1 F_{t+q}
\]
is integral and each ternary factor again costs at most two. This completes the four-term construction for all lengths, with optimality once the final dimension has been attained.


## The rational price that alternates

On $(36,32)$ the only extra classes are
\[
  \{1,7\},\quad\{8,14\},\quad\{2,4\},\quad\{11,13\}.
\]
Thus the solutions have split weights on the ordinary point, its conjugate, all four single conjugations and their complements. Write $\alpha$ for the ordinary coefficient with $\operatorname{Tr}(\alpha)=h$. Index the four singleton-conjugation coefficients by masks $1,2,4,8$ as $\beta_i$ and put their conjugates on the complements. At the two pairs of classes, using the diagonal $D$ gives
\[
  \beta_1=-((8-t)/5)^m\bar\beta_8,\qquad
  \beta_2=-(t-1)^m\beta_4.
\]
Indeed $D_7/D_1=(8-t)/5$ and $D_4/D_2=t-1$. The physical reading on each of the two independent classes is arbitrary over $K$ after normalization. Annihilating it gives exactly these relations.

If either pair of coefficients vanishes, the preceding width-thirteen argument applies. With both pairs present, flatten legs $i,j$ against $k,l$. The split matrix has the form
\[
 \begin{pmatrix}
 \alpha&\beta_l&\beta_k&0\\
 \beta_j&0&0&\bar\beta_i\\
 \beta_i&0&0&\bar\beta_j\\
 0&\bar\beta_k&\bar\beta_l&\bar\alpha
 \end{pmatrix}.
\]
Its determinant up to sign is $(N\beta_i-N\beta_j)(N\beta_k-N\beta_l)$, with $N$ the field norm. For the partition $1,8$ against $2,4$ the two ratios of norms are $(11/5)^m$ and $(-1)^m$. This settles the odd-length lower bound. On even lengths the first difference remains nonzero. The two middle rows are independent, and the first row is outside their span. Hence three are still necessary.

To reach three on every even length, set $\beta_8=\beta_4=1$. Then $\beta_2,\beta_4,\beta_8$ have equal norm. Multiply the corresponding three input legs by elements $c_i\in K^\times$ so their coefficients become equal. Each coefficient gets multiplied by $P=\prod c_i$ and by $\bar c_i/c_i$ at its own leg. Every norm-one ratio $u$ equals $\bar c/c$, using $c=1+\bar u$ unless $u=-1$, when $c=\tau$ works. This is a rational basis change. Call the three common transformed coefficients $B$ and the remaining one $C$. Both are nonzero. Put $A=P\alpha$.

The two evaluations on the remaining leg now see **symmetric** tensors with respective sequences by conjugated weight
\[
     (A,B,0,\bar C),\qquad (C,0,\bar B,\bar A).
\]
Choose three distinct ratios $\rho_i=\bar\gamma_i/\gamma_i$ and use the cubes of the three rational readings $x\mapsto\operatorname{Tr}(\gamma_i x)$. In split coordinates their weight sequences are proportional to $(1,\rho_i,\rho_i^2,\rho_i^3)$. By Vandermonde independence they span exactly the sequences obeying the recurrence with roots $\rho_i$. Thus the first slice is attainable precisely when
\[
 A=(\rho_1^{-1}+\rho_2^{-1}+\rho_3^{-1})B
    +\bar C/(\rho_1\rho_2\rho_3).
\]
The second slice follows by conjugation and reversal. Uniqueness of the coefficients makes the fourth-leg readings rational, since conjugation interchanges the slices and preserves each of the three rational cubes.

Finally one can ensure $\operatorname{Tr}(A/P)\ne0$. Pick two distinct ratios such that the trace of $(\rho_1^{-1}+\rho_2^{-1})B/P$ is nonzero. The trace of $\rho^{-1}B/P$ varies on the infinite norm-one set, since a fixed value gives a quadratic equation for $\rho$. For these first two ratios, vanishing of the final trace is again at most quadratic in $\rho_3$ after multiplying by $\rho_3$, with nonzero linear coefficient. Choose a third distinct ratio avoiding the roots. Scale the entire decomposition rationally for any prescribed $h$. This proves the claimed three.

### An integral three at every even length

Odd lengths already have an integral four by dropping the coefficients $\beta_1,\beta_8$ and applying the unit-ratio construction to $\beta_2,\beta_4$. For even $m$ scale $\beta_4=\beta_8$ together. We may symmetrize with just **one** changed input. Take $c_4=c_8=1$ and $\bar c_2/c_2=-t^m$, so $P=c_2$. Put $A_0=5^{m/2}$ and $B_0=(3+2t)^m$. Choose three readings $\gamma_i=\zeta_i/\tau$ where
\[
  \zeta_1=1,\qquad \zeta_2=j+t,\qquad \zeta_3=j+t+1,\qquad j\in\mathbb Z .
\]
They have distinct projective directions. Two form an integral basis of the dual and the third is their sum. The recurrence just proved requires
\[
 \alpha=\beta_4\left(\sum_i\rho_i^{-1}
                  +\frac{B_0}{A_0}(\rho_1\rho_2\rho_3)^{-1}\right).
\]
Here $\bar C/P=((8-\bar t)t/5)^m\beta_4$ and $(8-\bar t)t/\tau=3+2t$. Take
\[
 \beta_4=-A_0 U\bar\zeta_1\bar\zeta_2\bar\zeta_3/\tau .
\]
The required value of $\alpha$ becomes $U G(j)/\tau$, where
\[
 G(j)=A_0\sum_i\zeta_i\prod_{r\ne i}\bar\zeta_r
           +B_0\zeta_1\zeta_2\zeta_3.
\]
Every coefficient $\beta_i$ lies in the integral trace dual for $U\in\mathcal O$. In particular $A_0((8-t)/5)^m=((8-t)/\tau)^m$ is integral because $(8-t)/\tau=-2+3t$.

**Choosing a primitive value.** The two coefficients of $G(j)$ in $1,t$ are integer polynomials of degree at most two, relatively prime over $\mathbb Q$. To see this, reduce their homogeneous quadratics modulo five. Multiplication by $B_0$ is invertible there, by its norm $11^m$. It suffices to check the components of $(j+t)(j+t+1)$, namely $j^2+j+1$ and $2j+2$. These have no common root, even after homogenizing and extending the field. Therefore the integer resultant is nonzero. Any common prime divisor of the two values at an integer $j$ divides this fixed resultant.

For each odd prime some integer $j$ avoids simultaneous vanishing. In fact the difference between the linear and constant coefficients of $G$ is $5A_0$. Away from five at least one component polynomial is nonzero, and degree two is too small to vanish everywhere. Five was handled above. At two, $G(0)=A_0(2-2t)+B_0(1+2t)$ is nonzero modulo two. The Chinese remainder theorem now supplies a single $j$ avoiding every common prime divisor. As before choose $U$ to give $\operatorname{Tr}(\alpha)=1$. This argument is an existence proof. No uniform bound on the sizes of these coefficients is needed for the branch count.

The original tensor is integral. After the rational three-cube construction and undoing the change on leg two, it is the sum of three terms. On legs four and eight each term retains one of the three squares of our integral readings. These squares form an integral basis of the symmetric two-by-two matrices. In the first two readings' coordinates they are $a^2,b^2,(a+b)^2$, each with a unit pivot after subtraction. Consequently the three coefficient matrices on the other two legs are themselves integral. Each has rational rank at most one by the construction, hence admits integral factors. This proves an integral three even when the intermediate change on the second leg was nonunit.


### Checks and the effect of hiding the date

The [explicit branches](sixty/calibrationsmoving.py) and [48 lists](../artifacts/campaign60/calibrationsmoving.json) use the first four stabilized degrees and degrees 24 and 25 on each of the eight masks with two or more extra classes. They check the branch sums on all sixteen coefficient entries and the exact annihilations after multiplication by the class ratios. The [independent replay](../test_composition60_calibrationswires.py) splits over a finite field and applies the branches both to powers of every physical address and to every single change against the repeated diagonal. At degree twelve the original coordinate readings $j=-1$ give content three. The first shifted triple $j=0$ gives content one. At degree 24 the search sees contents $3,3,7,63,9,1$ at $j=0,\ldots,5$. These controls motivate the choice of a movable basis in the proof.

On all eight of these masks, two **different** stabilized lengths suffice to restore the full generic four-leg obligation if one common tensor must work for both. Every extra class is a pair with within-class ratio different from either sign. Its lines in the two degrees are therefore independent. The sum of the spaces imposes only the ordinary rationality condition, returning a price of six at multiplier one. In particular two distinct **even** lengths on $(36,32)$ take three branches each, yet require six together. Knowing the parity is insufficient here.

## Return tests

**From visits to coefficients.** The field decomposition converts a sequence of physical visits into a partition and within-class ratios. Withhold the length after the branches are installed. Compare a single common tensor for two successive lengths with one installed separately at each length. Even on $(32,96)$ two successive lengths have distinct extra lines. Their sum recovers the generic width fifteen, so an odd unit multiplier requires six common branches in place of four or three. Two lengths of the same parity keep the corresponding price. The earlier hidden deletion calculation and this hidden date have different causes even though each can recover the same full pencil.

**From coefficients to visits.** Return the same test to a moving signed chart. Preserve each normalized response class, change its common multiplier at every step and then ask whether equal classes still suffice for an integral decision. Require a witness on actual physical addresses before accepting any price inferred from a character. The transient prices before saturation outside the selected [support probes](campaign60_calibrationssupport.md#beyond-the-four-deletions) have not been exhaustively classified.
