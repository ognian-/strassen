# The first nonzero trace is the exact universal multiplier

[Langlands comparison](langlands.md) · [Surviving clocks](calendars.md) · [Code](frobenius.py) · [Reconstruction data](../../../artifacts/campaign57_pilot/gln_frobenius.json) · [Independent Smith checks](../../../test_composition57_gln_frobenius.py)

For three weights, the first two traces can vanish. [Theory 202 §8](file:///home/ogi-agent/poly_complex/poly_complex/theory-202.md#L423) has an explicit instance, with third trace 24 or 432. These numbers also give **the exact minimum integer multiplier for recovering arbitrary signed multiplicities on those three known weights**, even if every positive power is measured. With one erased reading, at $q=2$ the earliest rational decoder costs 672. Waiting through the sixth power lowers that price to 96. This is a finite inverse problem suggested by the trace comparisons in the Langlands material.

## Model

Let $q\ge2$ be an integer. In the geometric example it is a prime power. Keep exactly the allowed eigenvalues $1,q,\ldots,q^{d-1}$, with unknown signed integer multiplicities $a_j$. The signs allow virtual objects such as alternating cohomology. Put
\[
 P(X)=\sum_{j=0}^{d-1}a_jX^j,\qquad T(r)=P(q^r),\qquad r=1,2,\ldots .
\]
An integer recovery with multiplier $c>0$ expresses **every** $c a_j$ as an integer linear combination of retained readings, for every input. Its minimum is the last Smith factor at full rank. Over the rationals a nonzero multiplier can always be divided out. The index controls integral and finite-precision reconstruction. No assertion about unknown eigenvalues, Jordan blocks, sheaf extensions or purity is built in. [The nilpotent experiment](normalization.md) supplies a control where even the full power traces lose the desired data.

## All positive powers and a geometric witness

For $d$ consecutive times starting at $a\ge1$, the complete Smith factors, beginning at $i=0$, are
\[
 D_i(a)=q^{ai+i(i-1)/2}\prod_{b=1}^{i}(q^b-1),\qquad 0\le i<d.
\]
To see this take the row combinations with coefficients of the monic polynomials $p_i(X)=\prod_{h=0}^{i-1}(X-q^h)$. Row $i$ and column $j$ become $q^{aj}p_i(q^j)$. Entries below the diagonal vanish. For $j\ge i$ the quotient by $D_i(a)$ is
\[
 q^{a(j-i)} {j\brack i}_q .
\]
The Gaussian binomial is integral by its recursion $\,{j\brack i}_q={j-1\brack i-1}_q+q^i{j-1\brack i}_q$. The resulting upper triangular matrix has unit diagonal, the row operation was unimodular, and the factors divide successively. Every later row is already in this lattice by the monic recurrence with characteristic polynomial $p_d$. In particular *all positive powers* have the same factors as $1,\ldots,d$.

Set
\[
 \Omega_d(X)=\prod_{i=1}^{d-1}(X-q^i),\qquad
 D(q,d)=D_{d-1}(1)=\Omega_d(q^d).
\]
Its first $d-1$ positive readings vanish. Among polynomials of degree less than $d$ with those zeros it is the unique monic one. Its reading at $r\ge d$ is $D(q,d){r-1\brack d-1}_q$. Thus its unit leading coefficient also proves the full lower bound, even if later readings are free.

For the geometric interpretation, ordered $d$-tuples of independent elements of $\mathbb F_{q^r}$ over $\mathbb F_q$ are counted by $\prod_{i=0}^{d-1}(q^r-q^i)$ for $r\ge d$. Quotient by simultaneous nonzero scalar multiplication. This is precisely the set of projective points outside all ground-field hyperplanes, counted by $\Omega_d(q^r)$, also zero for $r<d$. The first nonzero count at $r=d$ is therefore the exact recovery multiplier. The identification is one of integer observations. A cohomological realization requires separate input. At $d=3$ we obtain

| $q$ | Signed multiplicities in increasing weight | First three traces | Smith factors | Full-rank triples at $r=3$ |
|---:|---|---|---|---:|
| 2 | $8,-6,1$ | $0,0,24$ | $1,2,24$ | 168 |
| 3 | $27,-12,1$ | $0,0,432$ | $1,6,432$ | 11,232 |

## Before logarithmic aggregation

Include the polygons of every order $a\mid L$. The $a$-th regular polygon contributes the trace $a[a\mid r]$ on its $r$-th power, by the finite geometric series. Its first-return layer contributes the sum over primitive roots. The latter is $\sum_{b\mid a}\mu(a/b)b[b\mid r]$ by disjoint union and Möbius inversion. Hence the two bases give the **same integral prices** when all divisors are present. Ordinary named powers provide more observations than [the anonymous incidence table](../../campaign57_calendar.md).

In the regular basis allow an independent degree-$<d$ polynomial $P_a$ on each polygon. The trace is
\[
 T(r)=\sum_{a\mid L,\ a\mid r} a P_a(q^r)=B_g(q^r),\qquad
 g=\gcd(r,L),\qquad B_g=\sum_{a\mid g} a P_a .
\]
For a formal variable $z$, the logarithmic identity is
\[
 \exp\left(\sum_{r\ge1} T(r) z^r/r\right)=
 \prod_{a\mid L}\prod_j(1-q^{aj}z^a)^{-[X^j]P_a}.
\]
It follows by expanding the formal logarithm over $\mathbb Q$. Keeping the whole series is invertible there. A truncated log, a single scalar aggregation and a named sequence are different inputs. The following calculations use named powers before division by $r$.

## Exact erasure and precision frontier

Allow $e\ge0$ erased **dates**, revealed to the decoder. Require success for every pattern with at most $e$ losses. The linear map may depend on the pattern, and $c$ is one integer that works for all. Write $Q=q^L$ and $t=\lfloor H/L\rfloor$ at the last available date $H$. There are two sharp deadlines.

| Goal | Earliest last date | Minimum universal multiplier there |
|---|---:|---|
| Rational identifiability | $L(d+e)$ | $L\,Q^{d(d-1)/2+e(d-1)}\operatorname{lcm}_{\#J=d-1,\ J\subseteq[1,d+e-1]}\prod_{j\in J}(Q^j-1)$ |
| Best integer price even with unlimited delay | $Ld(e+1)$ | $L\,Q^{e(d-1)}D(Q,d)$ |

For one erasure the ratio of these costs is $1+Q+\cdots+Q^{d-1}$. A single surviving schedule can have a smaller cost than the lcm across all allowed losses. The $d=1$ case has empty products equal to one. The two dates then agree.

### Reduction to one weight polynomial

The single period-$L$ channel forces the lower bound. Readings vanish outside multiples of $L$, and there they are $L P_L(Q^i)$. Vanishing at any $d-1$ retained multiples is possible. Conversely for each $g\mid L$ take the $t$ dates
\[
 g,\quad g+L,\quad\ldots,\quad g+(t-1)L .
\]
They read $B_g$. Multiplying all nodes $q^{g+(i-1)L}$ by $q^{L-g}$ gives the single-channel nodes $Q^i$, an integer column scaling in the Vandermonde matrix. Thus a multiplier for the latter also suffices here. Invert $B_g$ by divisor Möbius inversion and scale by $L$ to recover each $P_a$. This argument works at every horizon. It attains the minimal rational sample count $(d+e)\tau(L)$ at the first deadline, since over the rationals each gcd class is an independent polynomial. For the single period use $L=1$.

### Every intermediate price

For $t\ge d+e$ define $x_i=Q^i$. For a $(d-1)$-set $J$ of dates write $f_J(X)=\prod_{j\in J}(X-x_j)$. The exact universal multiplier divided by $L$ is
\[
 C(t)=
 \operatorname{lcm}_{\substack{J\subseteq[t],\ |J|=d-1\\ E\subseteq[t]-J,\ |E|=e}}
 \ \gcd_{i\notin J\cup E}|f_J(x_i)|.
\]
For necessity use the monic $f_J$ itself. For sufficiency fix $E$ and one prime $\ell$. Order the survivors greedily, each time minimizing the valuation of the product of differences from previously chosen nodes. Use those products as monic Newton polynomials of degree zero through $d-1$. The successive minimum valuations cannot decrease. Dividing each evaluation column by its diagonal value gives a lower triangular matrix over $\mathbb Z_{(\ell)}$ with unit diagonal on the chosen square. The change to Newton polynomials was unimodular. Hence the last local exponent is exactly the last minimum valuation, realized by one of the displayed choices of $J$. Taking all primes and all losses proves the formula. Existence of an integer decoder with that multiplier follows equivalently from Smith form.

### Proof of both deadlines

At the first possible horizon $N=d+e$ the surviving square may be any $d$ nodes. For a node $i$ the Lagrange denominator is $\prod_{j\ne i}|Q^j-Q^i|$ over that selection. It is necessary since the numerator polynomial is monic. For primes dividing $Q$ the maximum is attained by keeping the last $d$ nodes and choosing the largest, giving the displayed power of $Q$. For any other prime $\ell$, a difference has valuation at least $a$ precisely when the gap is divisible by $h_a=\operatorname{ord}_{\ell^a}(Q)$. At node $i$ the number of such gaps is at most
\[
 \min\{d-1,\lfloor(i-1)/h_a\rfloor+\lfloor(N-i)/h_a\rfloor\}
 \le\min\{d-1,\lfloor(N-1)/h_a\rfloor\}.
\]
An endpoint with the $d-1$ most divisible gaps for this prime attains every bound simultaneously. This proves the lcm in the table. When $e=1$ it is the product over gaps $1,\ldots,d$ divided by their common gcd $Q-1$.

For the best price erase the first $e$ readings. Even all later readings have last Smith factor $Q^{e(d-1)}D(Q,d)$ by the shifted formula. Conversely by time $d(e+1)$ a whole block of $d$ consecutive dates survives. Use that block for primes away from $Q$. At primes dividing $Q$, the $i$-th surviving date is at most $e+i$, so the earliest $d$ survivors attain the required bound on their denominators. These local divisibilities suffice simultaneously.

Finally suppose $d\ge2$ and erase $d,2d,\ldots,ed$ in the single channel. At every remaining date before $(e+1)d$ the witness $\Omega_d$ reads zero or a multiple of
\[
 D(Q,d)\Phi_d(Q)
\]
where $\Phi_d$ is the cyclotomic polynomial. Indeed the consecutive $d-1$ positive exponents $r-d+1,\ldots,r-1$ in the Gaussian-binomial numerator contain a multiple of $d$ iff $d\nmid r$. Its denominator contains none. Divisibility is in $\mathbb Z[X]$ before evaluation. The extra factor exceeds one and is coprime to $Q$, so the best multiplier cannot suffice. More generally, to omit one residue $a\bmod d$ use $\prod_{j=1}^{d-1}(X-Q^{a+j})$ with $0\le a<d$. All other dates have the same extra factor away from $Q$, by the same consecutive-gap argument on either side of the roots. Thus every residue needs at least $e+1$ scheduled readings for the best price. This proves a sharp **read count** $d(e+1)$ for one channel too. At $d=1$ this follows from count alone.

## Replay

For a single channel, entries below are ordered from the earliest rational deadline through the first best deadline.

| $q$ | Weights | Erasures | Universal multipliers |
|---:|---:|---:|---|
| 2 | 3 | 1 | 672, 672, 96 |
| 3 | 3 | 1 | 50,544, 50,544, 3,888 |
| 2 | 3 | 2 | 40,320, 13,440, 2,688, 2,688, 384 |
| 2 | 4 | 1 | 161,280, 53,760, 53,760, 10,752 |

The [checker](frobenius.py) reconstructs the historical point counts, enumerates independent triples at $q=2,3$, tests 180 Newton matrices and reconstructs signed coefficients in both bases on the [36, 60 and 70 calendars](calendars.md). The [separate tests](../../../test_composition57_gln_frobenius.py) take Smith forms of actual rectangular surviving matrices, including mixed clocks. Run `python3 -B -m composition.lvii_pilot.gln frobenius` with optional `--poly-complex PATH` for comparison with the three historical files. Named erasures are crucial. The argument does not grant knowledge of a hidden corrupted position.
