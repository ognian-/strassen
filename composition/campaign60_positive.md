# LX · The price of a positive polynomial context

[Forecast](sixty/flags.md#cost-of-a-positive-context) · [Typed complexes and original example](context/irreducibility_handoff.md#1-what-the-context-must-retain) · [Finite checks](sixty/flags.py) · [Witnesses](../artifacts/campaign60/flags.json) · [Ordered flags](campaign60_flags.md)

The historical pair $x^2+y^2,2xy$ has the same mass and first moments. Over $\mathbb N[x,y]$ the first is irreducible. Every nontrivial product of mass two must have a factor of mass one, hence a monomial, and the two terms share no proper monomial. It splits over $\mathbb C$. Over the positive semiring it also fails to be prime. We can now **price how much surrounding geometry is required** to exhibit such a failure.

## Two step sizes on one axis

Write $U_k(t)=1+t+\cdots+t^{k-1}$, and choose integers $k,n\ge2$ with $\gcd(k,n)=1$. Set
$$
 A=U_k(t),\qquad B=U_k(t^n).
$$
A legal intermediate is a nonnegative integer coefficient vector, with arbitrary finite support. A context is a nonzero polynomial $Q$ of this kind. It succeeds if $BQ=AR$ for some nonnegative integral $R$, while no nonnegative integral polynomial $S$ gives $Q=AS$. In particular $B$ alone is insufficient. Its constant coefficient forces any nonnegative quotient to cover degree one. Price the context by $Q(1)$, counting repeated placements separately.

**Theorem.** The minimum is $\min(n,3k)$. If $Q$ is required to remain visible at some nontrivial $k$th root of unity the minimum is $n$. Above the transition $n>3k$, every cheapest context is, up to monomial translation,
$$
 Q=A\big(t^{-a}+t^b-1+t^{-rn}+t^{sn}\big),
 \qquad a,b,r,s>0,\quad a+b\le k,\quad r+s\le k.
$$
Thus there are exactly $\binom{k}{2}^2$ minimum shapes with a fixed orientation. One can tell that these shapes violate positive divisibility using the first jet and the mass. All the ordinary values at the specified roots vanish.

### Visible contexts

Since $BU_n(t)=A U_n(t^k)$, take $Q=U_n(t)$ and $R=U_n(t^k)$. At every nontrivial $k$th root $\zeta$, $U_n(\zeta)\ne0$. Conversely cancellation in the signed ring gives
$$
 U_n(t)R=U_n(t^k)Q .
$$
Choose $l$ with $ln\equiv1\bmod k$. Then $U_l(\zeta^n)U_n(\zeta)=1$. Therefore $R-nU_l(t^n)Q$ vanishes at all those roots. Its totals by residue class modulo $k$ are all equal by the finite Fourier inversion formula. Consequently all differences between the residue totals of $R$ are multiples of $n$. If $Q$ is visible, those of $R$ cannot all be zero. Nonnegativity forces $Q(1)=R(1)\ge n$.

### Invisible contexts

Suppose now that all the root values of $Q$ vanish. Division by the monic $A$ gives $Q=AS$ with $S$ integral, and $R=BS$. A negative coefficient of $S$ is necessary. Write $M=S(1)>0$. If $n\le k$, the price $kM$ already exceeds or equals $n$. Suppose $n>k$.

On each residue class modulo $n$ the sum of coefficients of $S$ is nonnegative, because the corresponding sum for $R$ is $k$ times as large. If it is zero, the entire class in $R$ vanishes and hence so does the class in $S$, by cancellation on that progression. Thus $S$ occupies at most $M$ residue classes.

With only one or two such classes, any particular position in their union can be isolated in a length-$k$ consecutive interval. Indeed the gaps to its two neighbours in the periodic union sum to at least $n>k$. The coefficients of $AS$ are exactly sums over all such intervals, extending by zeros. A negative isolated coefficient would be detected. Thus $M\ge3$.

The displayed shapes attain $3k$ when $n>k$. Each ordinary interval of length $k$ containing zero also meets $-a$ or $b$. Each length-$k$ progression of step $n$ containing zero meets $-rn$ or $sn$. All coefficients of $AS$ and $BS$ are therefore nonnegative. Translate to discard negative powers. Cancellation forces this particular signed $S$ as quotient, so the positive intermediate is still forbidden.


### Rigidity and the first missing observation

Take $n>3k$ and a minimum context. The three occupied residues each have total one. A negative entry cannot be isolated, so the two gaps adjacent to its residue sum to at most $k$. At most one of the three residues has this property, since any two such sums would cover the whole period and $n>2k$. On each of the other residues there is exactly one positive unit and no other entry.

Place one negative at zero. The length-$k$ intervals ending and starting at zero require a positive unit on either side within distance $k-1$. There are only the two outside units in that range. The negative must be $-1$ and the two outside units sit at $-a,b$ with $a+b\le k$. A second negative on the same residue would require another such pair, impossible at spacing $n$. The central class therefore has exactly two units left. Apply the same argument to the windows of step $n$ ending and starting at zero. The two units must lie at $-rn,sn$ with $r+s\le k$. This proves the classification, including distinctness by the unique negative and the fixed orientation.

To test a minimum hidden context without its quotient, read $Q(1)$ and $Q'(\zeta)$ at all nontrivial $k$th roots. The latter give $S(\zeta)=Q'(\zeta)/A'(\zeta)$. Together with $S(1)=3$ these reconstruct the residue totals of $S$ modulo $k$. None of $-a,b,-rn,sn$ lies in the central residue since $n$ is invertible modulo $k$. Its total is $-1$. Thus a first derivative detects the obstruction and locates the offending residue. At order zero even the same mass and every prescribed value can be realized by $Q=3A$. There is no claim that first derivatives suffice for arbitrary larger contexts.

### Back to the old chart

Replace $t$ by $x^2/y^2$ and clear homogeneous degrees. This gives
$$
 A=x^2+y^2,\qquad B=x^{2n}+y^{2n},\qquad n\ge3\text{ odd}.
$$
The minimum context mass is **three at step three, five at step five and six thereafter**. This remains sharp if $Q$ is any nonnegative bivariate polynomial. Separate a solution $BQ=AR$ by the homogeneous degree of $Q$ and parity of its $x$ exponent. Both products preserve the separation after the appropriate degree shift. A block which fails positive division must exist, since positive quotients could otherwise be added. In each block remove the common end monomial, order by $x$ exponent in steps of two, and read the coefficient list as a univariate polynomial. Multiplication by $A,B$ is translated convolution by $1+t,1+t^n$ on these lists. A nonnegative quotient in one variable fits the homogeneous interval because its last occupied position is exactly one lower. It homogenizes to an allowed quotient. Conversely every one-axis construction homogenizes. This proves both inequalities. At step three one can take $Q=x^4+x^2y^2+y^4$.

The connection with [ordered flags](campaign60_flags.md) is testable. In each setting repeated positions can cancel in the visible representation, and a labelled jet exposes a signed residual. In this experiment a legal intermediate requires nonnegative coefficients. For the relative flags it requires an allowed merger. Forgetting the sign of a Fourier value or allowing a signed intermediate changes the conclusions.

The [verification](sixty/flags.py) checks 3,440 shapes at 43 parameter pairs and exhausts small bounded populations including multiplicities. The all-size argument is algebraic. A next test is to give the receiver only a subset of root derivatives and charge the missing angle. Ask which panels exclude every nonnegative substitute of equal mass after translation and whether imposing a physical upper bound on the diameter changes the optimum.
