# A gap between one and two announced losses at the identity

[Gallery prices and dates](campaign60_broken.md) · [Earlier seven products](campaign60_calibrations_localmetric.md#fresh-products-and-the-date-of-the-lift) · [Verifier](sixty/broken.py)

Keep the seven physical products at the identity. Both orders give the same four conics of allowed **types** under the exact rank-eleven constraint, with coefficients depending on the order. The common feature is their incidence with the seven. The two-loss obstruction is stable even if new products can be scaled arbitrarily.

Write $P$ for the span of the seven, $D=JG_0$, $B$ for the four coefficient rows of $ADB$, and $S=P+\operatorname{span}(B)$. Here $B$ denotes the row list when used outside a matrix product. The four originally empty positions, in matrix order
\[
 A_{01}B_{00},\quad A_{01}B_{01},\quad -A_{10}B_{10},\quad -A_{10}B_{11},
\]
define a signed projection $R$ with $R B=2I_4$ when rows are treated as columns. Thus $\dim S=11$. Every sign panel averages to these same four requests after reversing the chamber determinant signs. Row tolerance and the gain bound survive the average.

## The four conics

Let $c=\cos(\pi/m)$, $s=\sin(\pi/m)$, $h=1-c$, $\beta=-c+is$, $\gamma=c+is$. For a purchase $z=X\otimes Y$ let
\[
 u_i=X_{i0}+\beta X_{i1},\quad v_j=Y_{0j}+\gamma Y_{1j},
 \quad Q(z)=uv^T,\qquad W(z)=u\bar v^T .
\]
Both maps extend real-linearly. The kernel of $Q$ is the eight-dimensional span of the four ordinary and the four $D$ rows. Indeed each block kills $I,D$ since $\beta\gamma=-1$ and $\gamma-\beta=2c$, and has real rank two. The image of $P$ is
\[
 M(a,b,d)=\begin{pmatrix}
 a & a+(1-\gamma)b\\
 -a+(1+\beta)d & -a
 \end{pmatrix},\qquad a,b,d\in\mathbb R .
\]
Substitute the seven in their original order. Their parameter triples, up to scale, are $(1,-1,1)$ for 1, $(0,0,1)$ for 2 and 4, $(0,1,0)$ for 3 and 5, and $(1,0,0)$ for 6 and 7. These triples span the real parameter space. Consequently $S=Q^{-1}(\operatorname{im} M)$.

A nonzero purchase has $Q(z)\ne0$ and determinant zero. In the exact space this gives
\[
 0=\det M=h\{a(b-d)-2bd\}-is a(b+d).
\]
The four displayed projective points are the entire solution. Over each point, fix $uv^T$ and vary $u,v$ by $\lambda,\lambda^{-1}$ for $\lambda\in\mathbb C^\times$. Clearing the real denominator replaces $\lambda^{-1}$ by $\bar\lambda$. The resulting real purchase is a nondegenerate quadratic curve in the projective parameter $[\Re\lambda:\Im\lambda]$. Indeed the two real coefficient pairs from the two factors each have rank two, giving three independent symmetric products. Its linear span has dimension three. The four spans together have dimension eleven since they contain the seven and the [eleven independent purchases](sixty/broken.py) used below.

## A sharp restriction on where the spares live

If every purchase belongs to $S$, the survivors after any one or two deletions must span $S$, even for the gallery tolerance $10^{-3}$. Otherwise take a unit vector in $S$ orthogonal to them. Its pairings with the four ordinary and four $D$ rows are bounded by the tolerance. The known seven-product multiplication outputs have seven nonzero, pairwise nonproportional coefficient columns in $\{0,1,-1\}^4$. At most two of their pairings with the vector are unknown. A minor of size one or two recovers each with magnitude at most twice the tolerance. For the matrix of the seven and the $D$ rows, the verifier bounds the maximum absolute row sum $U$ of a right inverse with $16\cdot 2\cdot10^{-3}U<1$. Applying it to those pairings and projecting back to $S$ gives a norm strictly below one.

The other three conics together span at most nine dimensions. Thus **each conic must still supply at least two purchases**. For one loss at least twelve are needed. For two losses the minimum within $S$ jumps to sixteen. Here are parameters producing both counts. In order of the four points above use
\[
\begin{array}{c|c|c}
 & X &Y\\\hline
1&(-b,-a,a,2ca-b)&X\\
2&(0,0,a,b)&((2c-1)a-b,0,b-a,0)\\
3&(a,b,0,0)&(0,a-b,0,-a+(2c-1)b)\\
4&(-a,-b,a,b)&(a,a,-b,-b)
\end{array}
\]
in row order. Keep the actual seven unscaled. Multiply each new product by ten. Add $(1,0),(1,2c)$ on the first conic and $(1,0),(0,1),(1,1)$ respectively on the next three. This is the one-loss installation. For two losses add one more on each, of the form $(3,b)$ with $b=(6,1,8,6)$ at five and $(6,6,6,5)$ at six. Keep up to three survivors on each in installation order. If three on each survive, drop the last retained member on the first. Exact readout is checked after every deletion with gain below 28. Ignoring the perturbation adds error at most $8|t|$ at either order, so both counts remain sharp in $S$ for the zero and $1/65536$ probes.

For unrestricted repairs at zero tolerance, thirteen fixed purchases cannot guard two losses at $t=0$. Erasing only two new products would leave eleven containing all the old ones, so they span $S$ exactly. Every new product survives some such test. Hence all thirteen would lie in $S$, contradicting the sixteen bound. The [fourteenth product construction](campaign60_broken.md#escaping-the-eleven-dimensional-space) leaves $S$.

## Even unbounded purchase scales do not remove the gap

Here is a quantitative version for unrestricted purchases with gain 100. **Thirteen are impossible after two losses for any row tolerance $0\le\epsilon\le10^{-12}$.** The proof uses real products of arbitrary magnitude. The stated small constant leaves open the unrestricted test at $10^{-3}$.

The exact case was settled above. Suppose thirteen work for some positive $\epsilon\le10^{-12}$. Choose any four of the six new products by deleting the other two. Write $T$ for their span. Approximate the four $D$ requests as above. With columns for rows let $B+E$ be the resulting coefficient vectors. Then $\|E\|\le2\epsilon$ in operator norm. We use Euclidean or Frobenius norms throughout. The four vectors after subtracting their old readouts belong to $T$ and have $R$-matrix $2I+RE$. Thus $T$ has dimension four. If $v\in T$, $w\in P$, $\|w\|=1$, write $v$ as a combination of those four vectors with coefficients $r$. Then
\[
 \|r\|\le \frac{\|v-w\|}{2-2\epsilon},\qquad
 \|v\|\le(4+2\epsilon+400)\|r\|.
\]
Each old product has norm at most two and $\|r\|_1\le2\|r\|$. It follows that
\[
                         \|v-w\|\ge 1/204. \tag{1}
\]
Only the gain on the seven original products was used.

Write $\Pi$ for the orthogonal projection off $\operatorname{im}M$. On $P+T$ the extra component of $Q$ is given by the same small linear map
\[
 H=\Pi Q(z)=\Lambda z,
 \qquad \Lambda=\Pi Q E(2I+RE)^{-1} R,\qquad \|\Lambda\|\le3\epsilon.
\]
Here $\|Q\|\le2$. The map $L=(Q,W)$ has singular values between $\sqrt2(1-c)$ and $\sqrt2(1+c)$ by applying the two real coordinate changes to each block, then taking the two complex products. In particular $\|L\|<3$, $\|L^{-1}\|<6$, and $\|z\|\le8\|Q(z)\|$ on a product. For the last bound use $\|W(z)\|=\|Q(z)\|$ and $1/(1-c)<8$.

**Why a common perturbation matters.** Each new product has a well-defined type among the four old conics, by the estimates below. On any four survivors the points of one type lie on the *same* slightly perturbed conic parametrization. The perturbation is bounded through the second derivative. This controls even three arbitrarily close purchases, where separate bounds at individual points would be inadequate.

Normalize a product so $\|Q(z)\|=1$. Write $Q(z)=M(a,b,d)+H$. We have $\|H\|\le24\epsilon$ and $|\det M|\le25\epsilon$ by the determinant derivative bound $\|M\|$. Scaling the largest absolute parameter to one costs at most a factor four, since $\|M(a,b,d)\|\le2|a|+|b|+|d|$ and the coefficient norms in the last two terms are strictly below one. Thus
\[
 |a(b+d)|\le800\epsilon,\qquad |a(b-d)-2bd|\le3200\epsilon.
\]
If $|a|\le0.1$ and $b$ is largest, set $b=1$. The second inequality gives $|d|<0.054$, then the first bounds $|a|$ by $850\epsilon$ and substitution gives $|d|<2100\epsilon$. The case of largest $d$ is identical in absolute value. Otherwise scale $a$ to one. Now $|b+d|\le80000\epsilon$, $|b|,|d|\le10$, giving $2|b(1+b)|\le 2\cdot10^6\epsilon$. Thus we are within $3\cdot10^6\epsilon$ in each coordinate of one of the two remaining points. This test uses the product alone. After rescaling, $\|H\|\le960\epsilon$.

**The nearby curves.** Fix the resulting parameter chart and point $Q_0$. Write $Q=Q_0+R_0 u+H$ where $u$ varies the two remaining real parameters. The derivative $J_0$ of the complex determinant in $u$ at zero has real absolute determinant $2hs$ by the displayed determinant formula. Its inverse has norm below 32. Also $\|R_0\|\le3$. For $\|H\|\le10^{-9}$ the equation
\[
 u=-J_0^{-1}\left(d\det_{Q_0}(H)+\det(R_0u+H)\right)
\]
maps the ball $\|u\|\le10^{-5}$ into itself with Lipschitz constant below $0.003$. It covers every preceding point. Implicit differentiation gives $\|D_H Q\|\le202$ and $\|D_H^2 Q\|\le4.2\cdot10^6$. Indeed the perturbed inverse has norm below 33, the determinant derivative norm is $\|Q\|<2.001$, and its second derivative has norm one. The two bounds follow from $1+3\cdot33\cdot2.001<202$ and $3\cdot33\cdot202^2<4.2\cdot10^6$.

Choose an entry $Q_{ij}$ of magnitude above $1/2$ throughout this ball. At the smallest of the four centres one has $\sqrt{2h}>0.517$. Recover the real product as
\[
 Z(H,\theta)=L^{-1}\left(Q(H),e^{i\theta}\frac{Q(H)_{:j}\overline{Q(H)_{i:}}}{\overline{Q(H)_{ij}}}\right).
\]
This is the whole fibre, by multiplying the two complex factors by opposite phases. The second matrix before multiplying by the phase has first and second derivatives in $Q$ bounded by 25 and 105. These follow from the product rule with two numerator factors of norm below $2.001$ and reciprocal denominator below two. Hence through two angular derivatives $Z$ is bounded by 18 and $D_HZ$ by 33,000. Also $\|D_H^2 Z\|<7.2\cdot10^8$.

The contraction $H=\Lambda Z(H,\theta)$ has $\|H\|\le54\epsilon$ and Lipschitz constant below $10^{-7}$. Both angular derivatives of $H$ have norm at most $55\epsilon$ by differentiation, using the same bounds. Consequently
\[
 w(\theta)=Z(H(\theta),\theta)-Z(0,\theta)
 \quad\text{satisfies}\quad
 \max_{j=0,1,2}\|w^{(j)}\|_\infty\le M_*=10^7\epsilon.
\]
For instance the second derivative is bounded by $33000(54+110+55)\epsilon+7.2\cdot10^8(55\epsilon)^2$.

**Controlling coalescing points.** At any three distinct phases the errors $w$ agree with a linear map of $(1,\cos\theta,\sin\theta)$ of norm at most $44 M_*$. To see this omit the largest circular gap. Consecutive angular gaps $a,b$ have sum at most $4\pi/3$. For $0\le t\le a+b$ let $f(t)=2\sin(t/2)/t$ with $f(0)=1$. Then $f\ge0.4$, $|f'|\le1/4$ by integrating cosines. The two chord slopes of $w$ per unit chord have norms at most $2.5 M_*$ and differ by at most $4.1(a+b) M_*$, by integrating $w'$ on each interval and dividing by $f$. The unit chord directions differ in angle $(a+b)/2$ whose sine is at least $0.2(a+b)$. In an orthonormal frame along the first chord and its perpendicular this bounds the perpendicular slope by $(4.1+1.25)M_*/0.2<27M_*$. The linear part has norm below $30 M_*$ and the intercept below $31 M_*$, proving the bound.

The unperturbed conic has this same three-coordinate parametrization with inverse of norm at most six, by applying $L$ and using $\|Q_0\|>1/2$. Therefore on any three points the deformed vectors are the images of their exact conic vectors under a linear perturbation of identity of norm at most $264 M_*$. The same follows for two points by adding a phase. The chosen phases must be distinct because four surviving purchases are independent.

Among six purchases either three have the first type, or two have a common one of the other types. Include them in a surviving four. Three exact points span the first conic plane, containing the first old product. Two exact points on any other conic span a two-space meeting the two-space of its old products, by dimension within that conic plane. For a unit vector of this intersection, its perturbed image in $T$ lies at distance at most $264\cdot10^7\epsilon<1/204$, contradicting (1).

This argument accommodates the dependence of the decoder on the erased pair. The small graph $\Lambda$ need be shared only inside one surviving four. The type test must be independent of that choice, which is why the orthogonal projection preceded the loss-dependent graph construction.
