# Work 65 as a test of the higher matrix in gln

[Langlands comparison](langlands.md) · [Clock example](clock.md) · [Pascal](pascal.md) · [Code](legendre.py) · [Archive](../../../artifacts/campaign57_pilot/gln_legendre.json)

There are two ways to ask what survives a circuit of four ordered points. One can retain the integral monodromy of the double cover or reduce a differential equation for a period and keep its higher derivatives. On homogeneous polynomials even their *first missed degrees* differ. Keeping both measurements leads to an exact minimum number of additional divided coefficients. The lower bound is a vertex cover problem for a set of two-term determinants.

[Work 65 §5](file:///home/ogi-agent/poly_complex/poly_complex/work-65.md#L338) supplies the Legendre family and the ordered puncture actions. The [Lean recurrence](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/PCurvature/Statement/Curvature.lean#L8-L13) supplies an independent measurement. The calculation below is a test of the hypotheses of [PCurvatureTheory.Grothendieck](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/PCurvature/Statement.lean#L10-L15). The example **fails** eventual zero curvature. It is not an application of the conclusion or a construction of a Langlands parameter from differential data.

## 1. One period and a whole matrix

For $y^2=x(x-1)(x-t)$ substitute $x=ts$ in the period over the cut from $0$ to $t$. Divide by its limiting constant. The binomial series and the beta integral with weight $1/\sqrt{s(1-s)}$ give
\[
  Y_0(t)=\sum_{j\ge0}\binom{2j}{j}^2(t/16)^j.
\]
The ratio of consecutive terms gives $t(1-t)Y_0''+(1-2t)Y_0'-Y_0/4=0$. In the frame $Y=(Y_0,tY'_0)^T$ write
\[
 q=t(1-t),\qquad A=\begin{pmatrix}0&1-t\\t/4&t\end{pmatrix},\qquad
 qY'=AY.
\]
Use $H_0=I,\ H_{n+1}=qH_n'-nq'H_n+H_n A$. Scaling $(q,A)$ by four makes the coefficients integral and multiplies $H_n$ by $4^n$. We work at odd primes with the displayed normalization. The point zero is singular. A test requiring a regular center must first translate to a good point.

**Whole matrix formula.** Put $m=(p-1)/2,\ P=\sum_{j=0}^m\binom mj^2t^j,\ v=(P,tP')^T$. Over $\mathbb F_p[t]$,
\[
 \boxed{H_p=(t-1)v\,(-tP',P)}.
\]
Its Smith form is $(1-t,0)$ up to units. At every good geometric point it is nonzero and square-zero, even at a zero of $P$.

**Proof.** The coefficients of $P$ agree with the first $m+1$ coefficients of the period modulo $p$. At $j=m$ the numerator $(j+1/2)^2$ of the next ratio vanishes. Thus $P$ solves the scalar equation. Its values at $0,1$ are $1,(-1)^m$ by Vandermonde's identity. At another point a root of order $2\le h\le m$ is impossible by the first nonzero term of the differential equation, since $h(h-1)\ne0$. In particular $P$ and $tP'$ are relatively prime.

Use $V=(v,w)$ with $w=(0,1/((1-t)P))^T$. The determinant $1/(1-t)$ absorbs the trace of $A/q$. The system in $Z=V^{-1}Y$ is
\[
 Z_1'=bZ_2,\qquad Z_2'=0,\qquad b=\frac1{t(1-t)P^2}.
\]
At a root $c$ of $P$ the coefficient of $(t-c)^{-1}$ in $b$ vanishes by $q(c)P''(c)+q'(c)P'(c)=0$. The simple-pole parts at $0,1$ are $1/t$ and $1/(1-t)$, respectively. All other terms are pure double poles, with zero polynomial part. Applying $\partial^{p-1}$ kills the double poles, and Wilson's identity gives
\[
 \partial^{p-1}b=-1/t^p-1/(1-t)^p=-1/q^p.
\]
For this step take formal variables $Y_i$ in a polynomial algebra over $\mathbb F_p(t)$, with the derivation given by the equation. The recurrence reads $H_pY=q^p\partial^p Y$. In characteristic $p$, $\partial^p$ itself is a derivation and kills the base field. Conjugating $-E_{12}$ by $V$ proves the formula without assuming a horizontal basis. The primitive factors give the Smith assertion. In particular a single polynomial solution is a misleading test for zero curvature.

A useful shortcut for other lines is the residue calculation. At a simple zero $a$ of $q$ the recurrence becomes $H_{n+1}(a)=H_n(a)(A(a)-nq'(a)I)$. Hence $H_p(a)=A(a)^p-q'(a)^{p-1}A(a)$. A nonzero square-zero residue forces failure at every good reduction of the residue. Here $H_p(0)=-E_{12}$. The [mixture clock](clock.md) uses the same obstruction.

## 2. Three samples or two samples and brackets

Compare **in the displayed frame**. Put $s(t)=tP'(t)/P(t)$, allowing infinity. These are image and kernel directions for the same nilpotent matrix. After removing a nonzero scalar the three independent entries of $H_p(t)$ trace the conic of $[1:s:s^2]$, up to signs and a coordinate permutation. Three distinct directions span $\mathfrak{sl}_2$, and the dimension makes three necessary for linear span. For Lie generation two distinct directions suffice. In their combined basis the two matrices are nonzero multiples of $E_{12},E_{21}$, whose bracket supplies the diagonal. One direction does not suffice.

On the three harmonic parameters of the ordered four-point problem the result is especially sensitive to the prime.

| $p$ | $s(-1)$ | $s(2)$ | $s(1/2)$ |
|---|---:|---:|---:|
| $1\bmod 4$ | $-1/4$ | $-1/2$ | $0$ |
| $3\bmod 4$ | $\infty$ | $\infty$ | $\infty$ |

Indeed $P(-1)$ is a middle coefficient of $(1-X^2)^m$ up to sign. By reciprocity and by uniqueness up to scalar of the degree-$m$ polynomial solution,
\[
  P(1/t)=t^{-m}P(t),\qquad P(1-t)=(-1)^m P(t).
\]
Thus $s(1/t)=m-s(t)$ and $s(1-t)=(t-1)s(t)/t$ on ordinary points. For $p\equiv3\bmod4$, $p\ge7$, there is an ordinary good rational point since $p-2>m$. Its six transforms give at least two finite slopes. If $s(1-t)=s(t)$ then $s(t)=0$, so $s(1/t)=m\ne0$. Together with infinity this proves existence of the minimal panels over every prime field with $p\ge5$. At $p=3$ there is only one good rational point. These spans can change under a point-dependent change of frame. We use neither a canonical Betti to de Rham identification modulo $p$ nor a claim about the generic Galois Lie algebra from these specializations.

## 3. Infinitesimal and integral continuations miss different polynomials

Choose the oriented lifts of [(65.19)–(65.20)](file:///home/ogi-agent/poly_complex/poly_complex/work-65.md#L366). If $A_0$ and $B_0$ are the unit upper and negative lower shears, the punctures are $B_0 A_0^2 B_0^{-1},B_0^2,-A_0^2$ in product order. Conjugate the first two by $B_0^{-1}$. Their powers modulo an odd prime give every elementary upper and lower shear, hence $\mathrm{SL}_2(\mathbb F_p)$ by elimination. We test symmetric powers of an oriented two-space. The central sign acts nontrivially in odd degree, so one must not first quotient by the sign on slopes. Row and column conventions give equivalent tests after using the determinant pairing.

Write $V_d$ for homogeneous degree $d$ in $X,Y$. For two linearly independent image directions in §2 the infinitesimal equations are, after one basis change, $Y\partial_X F=X\partial_Y F=0$. The solution space in all degrees is $\mathbb F_p[X^p,Y^p]$. This subalgebra is independent of basis. In degree $d$ it has dimension $d/p+1$ if $p\mid d$, otherwise zero. For $p=3$ this comparison takes the entire Lie algebra or two abstract shear directions since there is just one rational sample.

For the finite group the invariant ring has independent generators in degrees $p+1,p(p-1)$ by [Dickson's theorem, as stated by Böckle et al., Theorem 4.3](https://link.springer.com/content/pdf/10.1007/s40993-021-00254-0.pdf#page=38). Its dimension in degree $d$ is
\[
 a_p(d)=\#\{(i,j)\ge0:i(p+1)+jp(p-1)=d\}.
\]
Thus at $d=p$ the Lie and group dimensions are $2,0$, respectively. At $p+1$ they are $0,1$. The group fixes $X^pY-XY^p$ while the Lie algebra moves it. The joint fixed ring is the ring of $p$th powers of group invariants, since Frobenius is injective. This conclusion needs no matching of individual flat sections with Betti vectors.

## 4. Exact price in divided coefficients

A test chooses a nontrivial one-parameter root subgroup and a positive order $k$. It takes the **whole polynomial coefficient** of $u^k$ after that shear, for example $[u^k] F(X+uY,Y)$. We require that no nonconstant homogeneous polynomial through degree $D$ pass all tests with value zero. Tests are fixed before the input, with no bound on $k$ and no mixing of different orders into one test. A derivative divided by $k!$ in the ground field is not defined at large $k$. Coefficient extraction is essential.

* With no finite group readings the minimum number of tests is $2\#\{j\ge0:p^j\le D\}$.
* If invariance under the actual reduced puncture group is already known, the minimum additional number is $\#\{j\ge0:(p+1)p^j\le D\}$.
* If the full group $\mathrm{SL}_2(\mathbb F_Q)$ is available, $Q=p^f$, the same result holds with $p+1$ replaced by $Q+1$. Extending the coefficient field of the two integer matrices alone still gives only the original group.

For the first upper bound use both coordinate shears at orders $1,p,\ldots,p^{r-1}$. At a fixed order distinct input monomials with nonzero response go to distinct monomials. Moreover $\binom{a}{p^j}\bmod p$ is digit $j$ of $a$ by expanding $(1+u)^a$ in base $p$. Passing all those tests leaves precisely $\mathbb F_Q[X^{p^r},Y^{p^r}]$. For the lower bound $(X^{p^j},Y^{p^j})$ spans a plane where the only possible response is at $k=p^j$, of rank one per root direction. Each plane needs two tests.

For the second and third upper bounds use just the upper shear at these orders. The group contains a signed swap. The same coefficient restrictions therefore hold for both variables. Write $F=G^{p^r}$ using perfectness. The group fixes $G$ by injectivity of Frobenius. The first nonconstant invariant has degree $Q+1$ by Dickson, so through degree $D$ the asserted prefix suffices. In every degree divisible by $p^r$ the remaining dimension is exactly $a_Q(d/p^r)$, where $a_Q$ uses degrees $Q+1,Q(Q-1)$. In the other degrees it is zero.

There is a sharp lower bound **even allowing any choice of orders and directions** over $\mathbb F_Q$. Take vertices $p^i\le D$ and join $p^i,p^j$ for $i<j$, $j\equiv i\bmod f$, $p^i+p^j\le D$. Each edge supplies the invariant
\[
 X^{p^i}Y^{p^j}-X^{p^j}Y^{p^i}.
\]
Both Frobenius powers act the same way on the matrix entries. For a root subgroup $I+uN$ the two columns therefore transform with the same nilpotent matrix, multiplied by $u^{p^i}$ and $u^{p^j}$. Its determinant is zero, so the mixed response vanishes. Only the two endpoint orders can detect this invariant. The chosen orders must cover every edge.

Inside a residue class modulo $f$, let $b$ count powers $x$ with $(Q+1)x\le D$. The first $b+1$ powers of the class form a clique if $b>0$, since the two largest sum to at most $D$. Every edge in this class meets the first $b$. Thus its cover number is exactly $b$. The classes are disjoint, proving the bound. For example $p=3$, $D=1000$ costs 14 without group tests, six with the two punctures and five with the full group over $\mathbb F_9$ (the last threshold is $10\cdot81$). At $D=100$ the respective costs are 10, three and three. These are counts of coefficient orders with assigned directions, not counts of scalar entries.

The implementation checks the higher formula at all 31 odd primes through 131. [Independent tests](../../../test_composition57_gln_legendre.py) solve the local Taylor recursion to its first obstruction, substitute the actual three matrices into symmetric powers and enumerate small vertex covers. The general identities follow from the arguments above.
