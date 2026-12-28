# Same static lengths, different polynomial dimensions

[Phase predictions](fiftysix/gain_contract.md) · [LV gain](campaign55_returndigits.md) · [Two-coordinate cuts](campaign56_calibration.md) · [Panel](fiftysix/gainlaw.py) · [All marks, graph bases and carries](../artifacts/campaign56/gainlaw.json) · [Checks](../test_composition56_gainlaw.py)

**On one graph the two exponent lists of length $k$ give only $2k-1$ independent polynomial readings. On an isometric graph from an actual closed wave, they give all $k^2$.** Every static intersection length of the labelled rays still agrees. In the converse direction a single nonlinear carry of four incoming units can be made invisible to any prescribed finite precision by changing the physical phase, while keeping the first two-unit failure at exactly three bits.

## Which phases work?

Choose $\cos\theta=a/(2b)$, $b>0$, $\gcd(a,b)=1$, $|a|<2b$. Use marks $2^j,2^{j+1}$, frequency $\theta/\log2$ and the calibrated base-two log difference of the [actual closed path](campaign55_returndigits.md#fixed-physical-path-and-changing-marks). Set
\[
 H(X)=bX^2-aX+b,\quad u_t=2b^t\cos(t\theta),\quad
 w_t=b u_{t-1}-u_t.
\]
The recurrence $u_{t+1}=a u_t-b^2u_{t-1}$ starts at $2,a$. For the ordinary cyclic shift $S$ of length $t$, multiplication over all $t$th roots of unity gives
\[
 D_t=\det H(S)=2b^t-u_t,\qquad w_t=D_t-bD_{t-1},\quad D_0=0.
\]
Independently, $H$ is primitive, its complex roots have modulus one, and its logarithmic Mahler measure is $\log b$. Under the [Paper II, Theorem 9.20 interpretation](campaign56_cohomology.md#one-polynomial-in-three-places) this is a synthetic length on the reference shift with vanishing realizations. No claim is made that an ordinary finite determinant is a realized version of that cokernel.

Put bit $x_i$ into switch $n-1-i$ and multiply the fractional log by $b^n$. The integer obtained, known modulo $b^n$, is
\[
                     \sum_{i<n} b^i w_{n-i} x_i.
\]
If $b$ is odd the log has no nontrivial dyadic denominator. Multiplication by $2^n$ on a rational lift with odd denominator gives zero modulo $2^n$. Now suppose $d=v_2(b)\ge1$. The last coefficient $w_n$ is odd. Reduce modulo $2^{dn}$ and normalize by dividing by $w_n$. This requires the actual log grid, including its odd part. Absolute circular error below $1/(2b^n)$ suffices before conversion. If all marks are doubled, the corresponding choices are $b^{n+1}$ and $w_{n+1}$.

There is a unique contracting root $\beta$ of $H$ in $2\mathbb Z_2$, by iterating $x\mapsto b(1+x^2)/a$. Write $\alpha=b/\beta$, $\lambda=b\beta$. Then $u_t=\alpha^t+\lambda^t$ and
\[
            w_t=(b-\alpha)\alpha^{t-1}+(b-\lambda)\lambda^{t-1}.
\]
The second term has valuation $d(2t-1)$ and the first is a unit. Thus $b^i w_{n-i}/w_n\equiv\beta^i\pmod{2^{dn}}$, including after the common one-index shift. The compatible chart is
\[
                     F(x)=\sum_i\beta^i x_i.
\]
Its distance valuation is $v_2(F(x)-F(y))=d\,v_2(x-y)$. **Precisely $d=1$ gives a binary isometry** in this instrument. Larger $d$ leaves separated valuation levels. At $d=1$ all normalized gains on $n$ bits give the complete dyadic grid and preserve every labelled static intersection in the [pilot](campaign56_calibration.md#two-coordinates-and-a-composition). The code checks the full chronological real sums in the quadratic field, subtracts the all-minus reference, and compares every word through nine switches at all 19 chosen phases and both mark origins. The determinant check uses the actual shift matrix through length thirteen.

## Every finite carry eventually becomes visible

Here $d=1$. Let $P(z)=\sum c_j z^j$ have nonnegative integer coefficients. This includes any finite addition of products, by replacing each operand with its binary polynomial. Put $N=P(2)$ and let $B_N(z)$ be its ordinary binary polynomial. The outgoing carries $C_j=\lfloor(c_j+C_{j-1})/2\rfloor$, $C_{-1}=0$, include the final propagation through empty columns. Then
\[
  F(N)-P(\beta)=(\beta-2)C(\beta),\qquad C(z)=\sum C_j z^j.
\]
The earliest collision alone can underestimate the length. The following exact stopping criterion also handles several simultaneous incoming products.

If there is any carry, the last nonzero carry is one **provided its next coefficient is zero**, as follows from $c_{j+1}+C_j<2$. In fact that inequality forces both conditions for the last nonzero $C_j$. Hence $C$ is monic. It cannot vanish at $\beta$, since the primitive irreducible quadratic $H$ has leading coefficient $b>1$ and a negative discriminant. For $D=\deg C$ the nonzero integer resultant has magnitude
\[
 |\operatorname{Res}(H,C)|\le b^D C(1)^2.
\]
Its valuation equals $v_2 C(\beta)$, since $C(\beta^{-1})$ has valuation $-D$ and the leading factor $b^D$ cancels this. As $v_2(\beta\mp2)=v_2 H(\pm2)$, the first mismatching bit, indexed from zero, is
\[
 t=v_2 H(2)+v_2\operatorname{Res}(H,C)
 \le v_2 H(2)+\lfloor\log_2(b^D C(1)^2)\rfloor .
\]
Thus equality at all precisions is equivalent to **no carries** for this full finite class. The panel checks each product of two integers below 32 and every four-column vector of incoming counts in $0,\ldots,4$, using the bound to justify the tested precision. A code of $-1$ in the counts means exact agreement.

Let $v=v_2 H(2)$ and $u=v_2 H(-2)$. The orders on $1+1$, $3\cdot3$ and four incoming ones are respectively $v,v+1,v+u$, by $C=1,z(1+z),2+z$. No ordinary binary product can fail earlier than $v+1$ since column zero has at most one unit. The number of bits needed is the order plus one.

| $\cos\theta$ | Two ones | $3\cdot3$ | Four ones |
|---|---:|---:|---:|
|$1/4$|3|4|5|
|$-1/4$|2|3|5|
|$3/4$|2|3|6|
|$-3/4$|4|5|6|

To select the next mark from a desired obstruction let $m=2^t+1$ for $t\ge1$, $b=2m$ and $a=\pm(3m+2)$. For the positive sign $(v,u)=(t+2,2)$, for the negative sign $(v,u)=(2,t+2)$. Thus the negative sign keeps the two-one threshold fixed while delaying the four-one test without bound. At the original frequency simply shifting both exponents by one never changes the normalized answer.

## A graph distinguishes the two kinds of identification

Use common scalar coordinates and both polynomial multiplication and addition. Observe every $X^iY^j$, $0\le i,j<k$, on integer starts $(x,F(x))$. At a finite cap work over $\mathbb Z/2^n$ with those actual labels. The unrestricted rank below is over $\mathbb Q_2$ with all starts available. Static lengths alone do not supply these operations. The motivating comparison is the same-coordinate collapse in [II, Corollary 73.8](campaign56_cohomology.md), on different operators.

On $Y=X$ the attainable powers are exactly $0,\ldots,2k-2$. On $Y=F(X)$ there is **no** polynomial relation. Indeed toggling bit $j$ alone gives difference quotient $(\beta/2)^j$. This unit sequence cannot converge since its ratio differs from one. The chart is nowhere differentiable. If a nonzero polynomial relation held on every nonnegative start, it would hold on all $\mathbb Z_2$ by continuity. Remove factors in $X$ and repeated factors over $\mathbb Q_2(X)$, then avoid the finitely many exceptions from denominators, leading coefficients and the discriminant in $Y$. At any remaining point the derivative in $Y$ is nonzero. Expanding the identity at nearby inputs and using the isometry bounds the remainder after division by the input change by a quantity tending to zero. The difference quotient must converge to $-P_X/P_Y$, a contradiction.

### What survives at finite precision?

At $k=2$ the valuation list is **$0,0,1,v+1$**. Start with $1,X$, then $XY-X$ and $Y-X$. The last two columns vanish at 0 and 1. The third is even and is exactly divisible by two at 2. Modulo two its half equals the second bit of $x$ since $F(x)\equiv x\bmod4$. This bit is also $(F(x)-x)/2^v\bmod2$ by the series. Subtract $2^{v-1}$ times the third column from the last. The result is divisible by $2^{v+1}$. On rows 2 and 4 the determinant of those two columns has magnitude up to sign $2\beta(\beta-1)(\beta-2)$ and valuation $v+2$, proving equality. The last coordinate needs one more bit than the earliest addition failure.

For larger $k$ maintain the row lattice of the monomials at starts $0\le x<2^h$. To advance it suffice the two labelled operators
\[
                  (X,Y)\longmapsto(2X+e,\beta Y+e),\quad e=0,1.
\]
These preserve the degree box and generate the next lattice on appending a bit. Retain generating rows by unit elimination modulo $2^{128}$ using a least-valuation pivot. Each retained row can be indexed by its original start because the eliminations subtract combinations of earlier retained rows. The successive lattices are nested. Equality of profiles implies equality of their finite cardinalities and hence stabilization. For full rank with every valuation below the cap this also recovers the exact integral exponents over $\mathbb Z_2$. On the diagonal, the falling factorial basis gives the nonzero orders $v_2(j!)$ for $0\le j\le2k-2$ by the unit triangular binomial evaluation on consecutive integers.

| $k$ | Largest finite order on diagonal | $1/4$ | $-1/4$ | $11/12$ | $17/20$ |
|---|---:|---:|---:|---:|---:|
|2|1|4|3|4|5|
|3|3|9|8|9|11|
|4|4|14|11|14|17|
|5|7|20|17|20|24|
|6|8|25|21|25|30|

These are losses for labelled polynomial evaluations. The diagonal has a permanent kernel of dimension $(k-1)^2$. The full graph has none, but recovering its coefficients costs extra precision. A next test is to fix $v$ and vary $u$ systematically. The two charts with $v=3$ in the table agree in their largest orders despite having different complex phases. A differing invariant factor in a larger box would show that the initial carry price alone misses more structure.
