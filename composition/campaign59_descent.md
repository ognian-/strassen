# LIX · A rational conversion paid once for all blocks

[The pentagons](campaign59_pentagon.md) · [Predictions](fiftynine/participants.md#descending-the-pentagons-and-measuring-the-loss) · [Code](fiftynine/descent.py) · [Coefficient checks](../artifacts/campaign59/descent.json) · [Physical replay](../test_composition59_pentagon.py)

**For every $m\ge1$, $4m+2$ unassisted CZ copies restrict over the rationals to $X_{7^m,7^m}$.** All four sites act separately. This gives a product growth lower bound $49^{1/4}=\sqrt7$ per copy. It compares with $44^{1/4}$ from repeating the [four-copy rational control](campaign57_scalarcells.md) and $16^{1/3}$ from [three copies](campaign24_extraction.md). This comparison gives no upper bound on the growth rate. At exactly four copies the [rational question](campaign56_fullspan.md) is unchanged.

In fact every fixed rational-output restriction over a quadratic field can be repeated over $\mathbb Q$ at the same asymptotic rate by paying two more copies **in total**. The two are optimal for the auxiliary task of reading a nonzero rational functional of the product of four arbitrary field inputs. The proof does not give a two-copy lower bound for a particular batched restriction with additional structure.

## Retain the two coefficients at each site

Form the entire $m$-block local map over $K=\mathbb Q[\theta]$, $\theta^2=d$ nonsquare. Write it as $A_i+\theta B_i$ at each site, pooling all $m$ local factors before separating the coefficients. To run over $\mathbb Q$ it suffices to supply the four-index array
\[
  W_{i j k l}=\lambda(\theta^{i+j+k+l}),\qquad i,j,k,l\in\{0,1\}
\]
by a restriction on fresh CZ copies. Use the auxiliary coordinate to select $A$ or $B$ at the same site, and divide once by $\lambda(1)\ne0$. Indeed after expansion the answer is $\lambda$ applied to each coefficient of the field-valued restriction. The target has rational entries. This procedure needs no common random choice or communication during the restriction.

One CZ cannot supply $W$. Every individual site has rank two because a nonzero functional on a field gives a nondegenerate product pairing. All four maps from a single CZ would be invertible. But across the first and third sites versus the other two, a CZ has rank four, while $W$ has rank two by the intermediate field product.

For an explicit upper bound use the constant coefficient functional $\lambda$. Write $v(t)=(1,t)^\top,\ v(\infty)=(0,1)^\top$. Each auxiliary matrix at an address has the form $p\,v(t)v(t)^\top$. Put
\[
    r=1\ \text{unless }d=-1,\ \text{then }r=2,\qquad
    z=\frac{2dr}{d-r^2},\quad
    a=\frac{d^2}{2z^2},\quad
    b=\frac{d(d-r^2)}{d+r^2}(1-d/z^2).
\]
Use the two-bit Walsh matrix in address order $0,1,2,3$ with the following lists.

| Side | Parameters | Weights |
|---|---|---|
| First pair | $0,-z,0,z$ | $0,a,b,a$ |
| Second pair | $\infty,0,r,-r$ | $1,-1/d,1/(r^2-d),1/(r^2-d)$ |

In the three symmetric coordinates $(00,01,11)$ the column-side Walsh sums at row addresses 1 and 3 are $(1,\mp z,d)/d$. At 2 the sum is $(d+r^2)(1,0,d)/(d(d-r^2))$. Multiplication by the first pair gives the moment matrix
\[
     \begin{pmatrix}1&0&d\\0&d&0\\ d&0&d^2\end{pmatrix}.
\]
Thus two copies suffice, including for imaginary quadratic fields. Multiplication by a fixed field element on one input changes to any desired nonzero functional.

## Keeping the conversion integral

For a fixed order with generator $t$ minimize the positive value $D=\lambda(1)$ among integral functionals on that order and integral four-site maps supplying $W$ in basis $1,t$. Only the value on rational outputs is priced. Keep the two auxiliary tasks distinct from the scalar five already paid for each [pentagon](campaign59_pentagon.md#the-supports-force-the-coefficient-field).

| Allowed inputs | Two copies | Three or more copies |
|---|---:|---:|
| $\mathbb Z[\varphi]$ | 4 exactly | 2 exactly |
| $\mathbb Z[\sqrt5]$ | at most 2 | 1 exactly |

**Two copies in the golden basis.** For compactness write $(w,x,y)$ for the local matrix $w(x,y)^\top(x,y)$. In the following arrays each pair of input sites forms one such list, in binary address order.

* Row list $(1,0,1),(1,1,-1),(1,1,0),(-1,1,1)$.
* Column list $(2,1,0),(-2,0,1),(-1,1,1),(-1,1,-1)$.

The five moments in increasing total degree are $(4,-4,0,-4,-4)$ by the four-by-four sign product. They obey the golden recurrence. The functional is $4(a-b)$ on $a+b\varphi$. Multiplying one input by $-\varphi$ would give exactly $4a$.

**Three copies.** On the row side use opposite weights $+1,-1$ at the ordered pairs $(0,1),(4,6),(3,7)$ with vectors $(1,0),(0,1),(1,1)$ respectively. The other addresses are zero. On the column side use the nonzero entries below.

| Address | 1 | 2 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| Triple | $(-1,0,1)$ | $(1,0,1)$ | $(2,0,1)$ | $(1,1,-1)$ | $(-1,1,0)$ |

The row differences give twice the three bit tests with sign from the first address of each pair. The resulting moments are $(2,0,2,2,4)$. If only the three single-bit addresses were allowed each test would return at most rank one. After the division by two the required matrices in these three directions have symmetric coordinates $(1,-1,0),(1,0,1),(0,1,1)$, **all** of rank two. The shared columns at 5 and 6 supply exactly the missing freedom. Additional copies may be evaluated at zero on both pairs.

The two physical compositions with the four original pentagon maps have 64 and 128 addresses per side. The [replay](../artifacts/campaign59/descent.json) forms all four integer maps and contracts the entire output. Only 49 coefficients survive, respectively all twenty and all ten. With $m$ blocks the multipliers are $4\cdot 5^m$ and $2\cdot 5^m$ for these implementations.

## Why a multiplier of two fails at two copies

This lower bound allows arbitrary integral matrices on the four sites. Write $P,Q$ for the arrays whose four columns are the two-by-two rank-at-most-one matrices of each pair, flattened as vectors. The requirement is $PHQ^\top=W$, where $H$ is the four-address Walsh matrix and $W$ is flattened by the same pairing.

Over $\mathbb F_2$ the polynomial $x^2-x-1$ is irreducible. Every nonzero functional gives a rank-two pairing on this field. Since the sign matrix is all ones modulo two, both $\lambda(1)$ and $\lambda(\varphi)$ must be even. This is true for any number of copies. Suppose the functional is twice a primitive one at two. The image of $W/2$ and the image of its transpose, modulo two, are both the plane
\[
  S=\left\{\begin{pmatrix}a&b\\b&a+b\end{pmatrix}\right\}.
\]
It contains no nonzero rank-one matrix. The same plane describes the rational images before reduction. In particular $P$ and $Q$ have rank at least three over the rationals. Since $H$ is invertible there, the rank inequality and the rank two of $W$ force both ranks to be exactly three.

Take a primitive integral equation of the column hyperplane on either side. Its reduction modulo two is a nonzero equation annihilating $S$. The three nonzero equations in $S^\perp$ have invertible two-by-two coefficient matrices, as is seen directly. Thus in either reduced hyperplane there are exactly three nonzero rank-one points. For each of the three possible nonzero left factors, the equation selects one distinct nonzero right factor. These three matrices are independent, since the sum of any two has rank two. A second integral equation $K$ annihilating $S$ can be chosen independent modulo two of the hyperplane equation. It takes value one modulo two on all three points.

At least one column sum is zero modulo two, say on $P$. Hence $F=PH/2$ is integral. Each type in $P$ occurs evenly. If there are just two nonzero columns of the same type $A$, then the columns of $F$ modulo two lie in the span of $F_0$ and $A$, too small or containing a rank-one point. Four equal columns or all zero give span at most one. These cannot supply $S$. The only remaining case is two each of $A,B$. Then
\[
         F_y=F_0+\ell(y)(A+B)\pmod2
\]
for a nonzero binary linear form $\ell$, since the XOR of all four addresses is zero. This span must be exactly $S$. In particular $F_0\in S$. The two independent coefficients on the other side, $\sum Q_y$ and $\sum \ell(y)Q_y$, must also span $S$. So the number of nonzero $Q_y$ modulo two is even by the second equation on that side. With at most two nonzero columns their span cannot contain $S$. All four are therefore nonzero.

Now put $u_x=K(P_x)$ for the second equation on the first side. All four entries are odd. Since $K(F_0)$ is even, $\sum u_x$ is a multiple of four. Every nonconstant Walsh row subtracts twice a sum of two odd numbers, so $z=Hu/4$ is integral. We have $Qz=0$ exactly since $K$ annihilates the rational target. Reducing and applying the second equation on the $Q$ side forces $\sum z_y$ even. But $\sum z_y=u_0$ is odd. This contradiction proves the two-copy lower bound, including the case of any multiplier twice an odd number.

## The same field, a different order

Send $a+b\sqrt5$ to $(a-b)+2b\varphi$. In the two-copy construction multiply the first field input by $-\varphi$ and the third by $\varphi^2$ before applying the maps. The third map now has all entries even on these inputs. Divide it by two. This gives moments $(2,2,10,10,50)$.

With three copies put $(1,1,1)$ at row zero and use the same three vectors as in the paired construction, with opposite weights at $(2,3),(4,6),(1,5)$. Use the following column entries in order.

\[
 (-2,0,1),(2,1,0),(6,0,1),(1,1,1),(0,0,0),(-1,1,1),(-1,1,-1),(-2,0,1).
\]
They give $(1,1,5,5,25)$, attaining the unit multiplier. The functional agrees on rational outputs and has value one also on $\sqrt5$. Requiring it to annihilate $\sqrt5$ would already make a unit impossible modulo two. The optimum for the two-copy square-root order with free functional remains between one and two. Small symmetric integral searches found no unit construction. Those searches did not exhaust the possible matrices.

## A general parity criterion when the copy count is free

An arbitrary integral four-site tensor $V$ is exactly obtainable with some finite number of CZ copies by integral maps if and only if its flattening on the two repeated-address pairs has rank at most one modulo two.

Necessity follows from the all-positive sign table modulo two. For sufficiency lift the two mod-two vectors to integral matrices $A,B$, allowing zero. Write $V=A\otimes B+2\sum_{i=1}^r U_i\otimes V_i$ with each $U_i,V_i$ rank at most one, for instance by expanding in matrix units. Split $A,B$ into rank-one pieces as well. Use $r$ interaction bits. Place the pieces of $A,B$ at interaction zero. Put $U_i,-U_i$ at $0,e_i$ on one side and $-V_i,V_i$ at $0,e_i$ on the other. Add independent private address bits to distinguish all slots on each side, zero on the opposite side. They never affect a sign. The all-ones term gives $A\otimes B$, and the negative signs at $e_i,e_i$ add exactly $2U_i\otimes V_i$. Each piece has an integral factorization. This proves sufficiency without optimizing the number of copies.

In particular **any** fixed number field admits constant overhead in this rational repeated-block question. Choose a rational basis beginning with one, clear a denominator for the finite four-factor product table projected to the rational coordinate, then supply twice that integer table and divide at one site. The object retained across a block is the field coordinate at each site. The inverse question, whether just one fixed block already has rational maps without paying for those coordinates, is strictly stronger as a demand on the construction.
