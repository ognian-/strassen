# How a hexagon reappears in knots, paths and Smith factors

[Assessment](../campaign57_niven.md) · [Equality rule](niven_characters.md) · [Predictions](niven_contract.md) · [Clock and lattice checks](niven_repair.py) and [data](../../artifacts/campaign57_pilot/niven_repair.json) · [Vertex and derivative checks](niven_path.py) and [data](../../artifacts/campaign57_pilot/niven_path.json) · [Signed inclusions](niven_folds.py) and [data](../../artifacts/campaign57_pilot/niven_folds.json)

## Exactly the ordinary knot measurement

For distinct prime marks $p,q$, the symmetric Alexander polynomial of the torus knot $T(p,q)$ is
\[
  \Delta_{p,q}(X)=X^{-(p-1)(q-1)/2}
  \frac{(X^{pq}-1)(X-1)}{(X^p-1)(X^q-1)}
  =X^{-\varphi(pq)/2}\Phi_{pq}(X).
\]
Use the normalization $\Delta(1)=1$ in [Ozsváth, Stipsicz and Szabó, Example 2.4.2](https://web.math.princeton.edu/~petero/GridHomologyBook.pdf#page=31). The same knot polynomial exists for arbitrary coprime winding numbers, where the final single cyclotomic factor generally changes. The observer log for two prime marks is exactly $\log|\Delta_{p,q}|$ on the unit circle. Centering fixes the Laurent unit whose loss mattered in the [earlier braid measurements](../campaign26_knots.md). The sign below is the sign of a real symmetric evaluation. It does not distinguish a knot from its mirror.

### Two distinct failures at order 24

At $X=\zeta_{24}$ the centered polynomial of the $3,5$ knot is $(\sqrt6-\sqrt2)/2$. Its square is $2-\sqrt3$, and
\[
        \Delta_{5,7}=-\Delta_{3,5}^{\,2}
                    \pmod{\Phi_{24}} .
\]
This follows by monic reduction, with powers of $X$ interpreted modulo 24. Consequently the 35 log is twice the 15 log at every primitive point. The signed 15 value separates all four mirror classes. Squaring identifies the points transported by 11, since this flips the sign. The signed 35 value already has just two classes. Even the magnitudes for $T(5,7)$ and the connected sum of two copies of $T(3,5)$ agree on this layer. For the connected sum use the product property in [Grid Homology for Knots and Links, §1.1](https://web.math.princeton.edu/~petero/GridHomologyBook.pdf#page=8), also immediate from block diagonal Seifert forms.

### A different failure at order 30

Write $P=\Delta_{3,7}$, $Q=\Delta_{2,11}$ and $c=X+X^{-1}$. Use $D_j(c)=X^j+X^{-j}$, so $D_0=2,D_1=c,D_{j+1}=cD_j-D_{j-1}$. Direct multiplication gives
\[
\begin{aligned}
 \Phi_{21}(X)-X\Phi_{22}(X)
     &=(X-1)^2\Phi_6(X)\Phi_{30}(X)=(X-1)^2\Phi_6(X^5),\\
 P-Q&=(c-2)(D_5(c)-1),\\
 D_5(c)-1&=(c-1)G(c),\qquad G(c)=c^4+c^3-4c^2-4c+1 .
\end{aligned}
\]
The two signed readings coincide when the point returns to the origin or its **fifth step is a primitive hexagon vertex**. Their equalities are exactly at orders 1, 6, 30. At 30 their common magnitude differs from one by the [strict inequality](niven_characters.md#what-the-proposed-signed-counts-settle). Their common log still separates all four mirror classes. The signed residue counts fail here even though neither side has lost any of those four addresses.

The prediction for absolute readings missed **order 4**. At the quarter turn $P=-Q$. These four orders exhaust the absolute ties. For any order above 22, at its principal point both symmetric values are positive by the sine quotient, since all positive exponents up to 22 give positive sines at $\pi/m$. The equality test through 22 by monic or primitive projection gives exactly $1,4,6$. This calculation concerns polynomial magnitudes. At an order where a polynomial vanishes its log is unavailable.

### Which time reveals it?

Advance a primitive source-30 angle by multiplication of its time by $j$. For an aggregate retain all eight primitive starts, including multiplicities. At time $j$ they land equally often on order $d=30/\gcd(30,j)$. No rotations or attenuations are added.

| Order reached | First time | Individual readings | Product on all eight starts, 21 and 22 |
|---:|---:|---|---|
|30|1|Equal|$1,1$|
|15|2|Disjoint sets|$1,1$|
|10|3|Disjoint sets|$1,1$|
|6|5|Equal|$1,1$|
|5|6|Disjoint sets|$1,1$|
|3|10|Disjoint sets|$7^8,1$|
|2|15|Disjoint sets|$1,11^8$|
|1|30|Equal|$1,1$|

The [exact replay](../../artifacts/campaign57_pilot/niven_repair.json) checks every possible unit permutation at each reached order. Even an unnamed individual value suffices at **time two**. With only sums of logs, the first useful time is **ten**. These are elapsed times on the specified trajectory. Access to a random date or to the response derivative has a different cost.

Doubling alone takes the source into the order-15 orbit. On $c$ the map is the exact quadratic $c\mapsto c^2-2$, obtained by identifying a circle point with its inverse. After the first step this example has a period-four orbit since $2^4=1\bmod15$ and no earlier positive exponent gives either sign. Every subsequent doubling keeps the aggregate tied while separating individual readings. The two operations $D_2,D_5$ commute. The fifth step alone returns to a tied hexagon, then doubling makes the aggregate separate. The lost choice between $c$ and $-c$ before a doubling is an exact inverse-branch test. This gives a concrete quadratic dynamical model alongside the [guarded experiments](../campaign56_slotguard.md). There is no identification of these orbits with integer Collatz trajectories.

### What changes in the integral lattice?

Let $S$ be the cyclic shift on thirty integral sites. Multiplying by $P$ or $Q$ is equivalent over the integers to using the uncentered polynomial since the shift is a unit. On the primitive ring $\mathbb Z[X]/\Phi_{30}$ both maps are units and their centered forms agree. On the whole clock the cokernels are
\[
  \operatorname{coker}P(S)\simeq(\mathbb Z/7)^2,\qquad
  \operatorname{coker}Q(S)\simeq\mathbb Z/11 .
\]
For the first quotient impose $X^{30}=1$ and $\Phi_{21}=0$. Since $X^{21}=1$, this is equivalent to imposing $X^3=1$ and $\Phi_{21}=0$. At the identity the polynomial equals one, so $X-1$ is invertible in the quotient and $\Phi_3=0$. Modulo $\Phi_3$ the value equals seven by the removable formula, since $7\equiv1\bmod3$. For the second quotient the common power is two, leaving $X=-1$ and $\Phi_{22}(-1)=11$. The direct Smith calculations use the full matrices.

There is an actual topological interpretation. For the presentation $\langle u,v\mid u^p=v^q\rangle$ the infinite cyclic cover has first boundary $(X^q-1,X^p-1)$. Its kernel over $\mathbb Z[X^{\pm1}]$ is generated by the syzygy after dividing by $X-1$, by relative primality of the remaining factors. The lifted relation has entries $(X^{pq}-1)/(X^q-1)$ and $-(X^{pq}-1)/(X^p-1)$. Its multiplier on that syzygy is the displayed Alexander polynomial up to a unit. Thus these particular modules are cyclic. Imposing $X^{30}=1$ computes first integral homology of the respective 30-fold cyclic branched covers by the [cyclic-cover formula, §3.8.5](https://math.ucr.edu/~svidussi/heidelberg.pdf#page=35). An arbitrary knot's Alexander polynomial alone does not specify its full module.

## The cost of the missing derivative

On the primitive real ring $\mathbb Z[c]/G$ the two values agree. To first order in the relation $G$, the difference divided by $G$ is $(c-2)(c-1)$. Multiplication by this coefficient has index **five**, since $G(2)=1$ and $G(1)=-5$. Thus adjoining the hexagon branch to this primitive branch also has index five. In fact the cokernel of
\[
 \mathbb Z[c]/((c-1)G)\longrightarrow
       \mathbb Z[c]/(c-1)\oplus\mathbb Z[c]/G
\]
is $\mathbb Z/(G(1))$. Two integral readings on the two branches must agree when reduced to their common residue. Over the rationals they can be chosen independently. The coefficient uses the same $c-1$ times a unit. This is a local compatibility obstruction in the actual chart.

| Chart | Difference divided by defining relation | Ordinary derivative of the difference |
|---|---:|---:|
| Real $c$, relation $G$ | $5$ | $5,5,15,15$ |
| Full $X$, relation $\Phi_{30}$ | $5,5$ | $5,5,5,5,15,15,15,15$ |

The entries are nonunit Smith factors. For the full chart use $X^6(P-Q)$, which changes both maps by a unit at the root. The ordinary derivative includes the derivative of the defining relation. Its index is 5,625 in the real chart and 31,640,625 in the full one. In either chart a single angular derivative separates the two knots at **every** primitive point, since the root of $P-Q$ is simple, the common value is nonzero and the change to angle is nonsingular. Even the absolute first angular derivatives of their logs differ there, verified by reducing the squared centered derivatives. A rational separation and an integral unit reading have different requirements.

The [LVI gain experiment](../campaign56_gainlaw.md) has $c=a/b$ and $D_j(c)=u_j/b^j$. The signed difference becomes
\[
 b^6(P-Q)=(a-2b)(a^5-5a^3b^2+5ab^4-b^5).
\]
For every prime dividing $b$ this numerator reduces to $a^6$, a unit. The raw comparison has valuation $-6v_p(b)$ there. Thus the same polynomial gives an exact vanishing criterion at the finite rotations and an exact denominator at the nonintegral rational marks. A dyadic experiment must declare the scale used to bring it into its lattice. This calculation does not predict a residual across the [blind wave samples](../campaign57_waveinside.md).

## A physical path and the earlier measurement prices

Let $A_h$ denote adjacency on the ordinary path of $h-1$ vertices. Its monic characteristic polynomial is $[h]$ with $[0]=0,[1]=1,[j+1]=c[j]-[j-1]$, by endpoint expansion. Equivalently $[j](2\cos t)=\sin(jt)/\sin t$. This is the second-kind recurrence of [Theory 152](file:///home/ogi-agent/poly_complex/poly_complex/theory152-Chebyshev-identification.md). In these coordinates $D_j=[j+1]-[j-1]$ for $j\ge1$. The first vertex is an integral cyclic generator, since applying $[j](A_h)$ to it gives vertex $j$ for $1\le j<h$.

Use $h=15$ and the **actual vertex matrices** of $P,Q$ as polynomials in $c$. The fourteen path angles are $j\pi/15$, $1\le j<15$. Exactly five give a signed tie, the four primitive thirtieth-root mirror classes and the one hexagon mode. Put $F=D_5-1=(c-1)G$. Then $[15]=F B$ with $B$ monic, and $B(2)=15$ since $F(2)=1$. In the cyclic basis the cokernel of the difference has a quotient $\mathbb Z[c]/F$ and kernel $\mathbb Z[c]/(B,c-2)$ via multiplication by $F$. It is therefore $\mathbb Z^5\oplus\mathbb Z/15$. The kernel of the difference itself is the image of multiplication by $B$, isomorphic to $\mathbb Z[c]/F$. Its two rational pieces have the integral gluing condition above. The vertex calculation gives absolute determinants seven and one for the individual operators. The full clock included the half-turn eigenvalue which this path omits.

### Folding every longer path

**Proposition.** On $A_{rh}$, projecting to the copied spectrum of $A_h$ while commuting with adjacency costs denominator **$r$**. The cokernel of the sum of the two saturated integral eigenspace blocks is $(\mathbb Z/r)^{h-1}$.

Embed an integral vector of length $h-1$ by placing it first in order, then in reverse with sign changed, then in order, and so on through $r$ blocks. Insert a zero at every interior multiple of $h$. Call this map $T$. At the inserted sites the two neighbors cancel. At all other sites reflection preserves adjacency. Thus $A_{rh}T=TA_h$, $T^\top T=rI$, and the first block makes $T$ primitive. Nested copies satisfy $T_{rh,s}T_{h,r}=T_{h,rs}$, directly from the alternating reflections or by uniqueness from the initial block and the adjacency recursion.

All path eigenvalues are simple. A projection with this image commuting with adjacency must be the orthogonal one, $TT^\top/r$. Its first block contains a diagonal entry $1/r$. The map $T^\top$ is onto the shorter integral lattice and maps the copy to $r$ times that lattice. Its kernel is the saturated complement. This proves both assertions. Reading the initial block alone on a promised copy is integral. It does not give a commuting projection on arbitrary inputs. This is a distinction between recovering a promised state and retaining a compatible action.

At $h=3$ copy the vector $(1,1)$. It gives the entire eigenvalue-one line on $A_{3r}$, with entries repeating $1,1,0,-1,-1,0$ up to the final interior vertex. The squared norm is $2r$. The commuting projection onto just this line costs exactly **$2r$**. Keeping the two eigenvalues $1,-1$ together had cost $r$. Equivalently, evaluating $[3r]/(c-1)$ at $1$ gives $[3r]'(1)$ of absolute value $2r$.

### A single return value gives each Smith jump

Define $d(H)$ as the least positive multiplier making all these eigenvalue-one projections integral on paths with at most $H$ vertices. The only paths with this eigenvalue have $3r-1$ vertices. For $H\ge2$,
\[
 d(H)=2\operatorname{lcm}\big(1,\ldots,\lfloor(H+1)/3\rfloor\big).
\]
This is **exactly** the individual Smith factor attached to a Dyck path of height $H$ in the [Campaign XXVI theorem for the centered Temperley–Lieb derivative](../campaign26_knots.md#determinant-and-height-counts). The earlier theorem supplies the statement about the diagram lattice. The new calculation gives a realization of its prices on path projections, with integral folds between sizes.

For $r\ge2$ there is an even sharper measurement of the change in price,
\[
 \boxed{\quad \log d(3r-1)-\log d(3r-2)
       =L_{6,6r}(1)=\log\Phi_r(1).\quad}
\]
To see this directly, the zeros of $[3r]$ correspond to all inverse pairs of roots of unity of orders dividing $6r$, except orders one and two. For $j>2$ put $\Phi_j(X)=X^{\varphi(j)/2}\Psi_j(X+X^{-1})$. The trace polynomials $\Psi_j$ are monic integral by the recurrence. Comparing $[3r]$ with $[3]$ at $c=1$ after removing the shared simple root gives
\[
 r=\left|\frac{[3r]'(1)}{[3]'(1)}\right|
   =\prod_{\substack{j\mid 6r\\j\nmid6}}|\Psi_j(1)|
   =\prod_{\substack{j\mid 6r\\j\nmid6}}|\Phi_j(\zeta_6)|.
\]
All factors are positive integers in absolute value. For each prime power $p^a\mid r$, $a\ge1$, the factor at $j=6p^a$ equals $p$. For $p=2,3$ evaluate $\Phi_6(X^{p^a})$. For other primes take the ratio of $\Phi_6(X^{p^a})$ and $\Phi_6(X^{p^{a-1}})$ at $X=\zeta_6$ by the simple-root limit. These contributions multiply to $r$ and exhaust the product. This proves the claimed jump using the usual product of the $\Phi_j(1)$ for $j\mid r$, $j>1$. It also shows why the first 5 in the half-derivative occurs at height 14. It is the same 5 that obstructed integral gluing at the 30 and 6 comparison.

The [checks](../../artifacts/campaign57_pilot/niven_folds.json) cover 108 signed inclusions, direct Smith forms of both saturated blocks together in 62 small cases, the first 47 jumps after the base and every height multiplicity archived in Campaign XXVI for two through eleven pairs. The price identity leaves open whether compatible maps preserve the diagram action, along with the actual physical cost of the old edge measurements.

## What the first derivative can miss

Take $U(\tau,\theta)=\log|\Phi_n(e^{\tau+i\theta})|$. This uses the observer radius and unit target, away from coincidence. Each root $e^{i\alpha}$ contributes
\[
 \tfrac12\tau+\tfrac12\log(2(\cosh \tau-\cos(\theta-\alpha))).
\]
Thus $\partial_\tau U(0,\theta)=\varphi(n)/2$. The centered log has zero first radial derivative. For a fixed target, reflection preserves all radial derivatives, while a nonzero angular derivative changes sign. The ten LVI target degrees are distinct, so the first radial derivative already names the target on that board. It contains no address information at a fixed target.

| Target at $1/6$ | First radial | First angular divided by $\sqrt3$ | Second radial |
|---:|---:|---:|---:|
|35|12|−18|1,152|
|39|12|−6|210|
|247|108|108|60,480|
|259|108|108|65,664|

All four initial logs vanish. These are derivatives at the exact phase in radians. The [calculation](niven_path.py) reduces the original polynomials and their first two Euler derivatives modulo $\Phi_6$. The last two polynomial values and their full first derivatives agree. Their polynomial difference is divisible by $\Phi_6^2$ and has nonzero remainder modulo $\Phi_6^3$.

More generally, on any source $m>1$ and any $p\equiv q\equiv1\bmod m$, put $D=(p-1)(q-1)$. At a primitive angle $\theta=2\pi a/m$ the log is zero. Its first radial and angular derivatives are $D/2$ and $(D/2)\cot(\theta/2)$. The second radial derivative is
\[
            \frac{(p^2-1)(q^2-1)}{|1-e^{i\theta}|^2}.
\]
Differentiate the four factors of the chord ratio with the appropriate exponent on each input. In the first jet all phase arguments coincide and only the signed total of their speeds remains. The second derivative uses the squared speeds. For a fixed $D$ the numerator equals $D(D+2(p+q-2)+4)$. Thus equal second readings force equality of the unordered pair in this family. The targets $13\cdot19$ and $7\cdot37$ certify the need for second order with a difference of **5,184**. The angular derivative can still identify the address in a row whose unmarked log vanishes identically. This is a direct setting for testing the price of retaining a direction, an order and an integer scale separately.
