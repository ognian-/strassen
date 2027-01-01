# LXIII · When a relation among the losses replaces a new purchase

[Predictions](campaign63_horizons_predictions.md) · [Horizon studies](campaign63_horizons.md) · [Earlier stocks](campaign62_horizons_bank.md)

## Simultaneous protection against five arbitrary erasures

[Signed rows and syndromes](sixtythree/horizons_stocks.py) · [Certificates](../artifacts/campaign63/horizons_stocks.json)

**Yes on all three original Catalan boards**, counting every purchased row as vulnerable. Here are lower bounds on new purchases relative to the stock just **before** the [fourth-loss purchase](campaign62_horizons_bank.md#one-final-vulnerable-purchase-on-each-catalan-board), and sufficient costs using all remaining physical rows once. Neither is asserted optimal.

| States | Already installed | Necessary | Sufficient | Triples checked | Ordered differences |
|---:|---:|---:|---:|---:|---:|
|132|152|2|84|130,094|13,690|
|429|456|3|36|4,902,205|120,542|
|1,430|1,464|2|292|112,995,125|1,069,310|

The old binary words of weight four must each change on **two** purchases. If two suffice each alone works against four losses. At 429 the [earlier replay](../artifacts/campaign62/horizons_stocks.json) finds only one such purchase. For the upper bounds retain the earlier winning four-loss installation as a subset. Its distance at least five on both fields persists when adding rows.

Now return to [the signed chord populations on actual spiral diagonals](campaign55_diagonals.md). Across a full projected population the sum of its readings is zero as an integer identity on each column. Each chord supplies a signed difference. Partition the complete stock into disjoint zero-sum blocks, further splitting where a common stride gives such a partition. The exact column sums are checked on each block. Over two, every word therefore has even weight. Over three, a weight-five word on this installation would have either three nonzero entries in one block and two in another, or five in one block. Up to global sign there must be **four plus signs and one minus sign**. Three of the plus signs share a block and the remaining opposite signs share a block.

Take the original $n$ readings and both entrants and append 38 reproducibly chosen linear mixtures of all the physical rows over three. Eliminate the state coordinates to find 40 relations, pulling every coefficient back to the full installation. The direct zero products are checked. The mixtures serve only as a certificate. No extra measured channel is assumed. Let $c_i$ denote column $i$ of these relations. A weight-five word forces
\[
              c_i+c_j+c_k=c_a-c_b
\]
on disjoint positions with the indicated block memberships. Compare every triple with every compatible pair by hashing the two trit planes of their sums. Test equalities on the complete planes after any hash hit. There is none. Injectivity of a random projection was never required, since every true equality must survive every tested projection. This is a reverse test for the zero-sum cuts. Their binary prediction alone gives no fifth-loss certificate over three, but restricting the allowable signed collisions before elimination makes the latter test practical.

## Omit arbitrary pairs or triples on the nuisance cube

[Equations and saturation](sixtythree/horizons_polar.py) · [Comparisons](../artifacts/campaign63/horizons_polar.json) · [Lifting convention](campaign62_horizons_bank.md#a-third-omission-makes-a-line-visible)

On three translation bits and three nuisance bits let each nonzero translation frequency $r$ be pinned to nuisance frequency zero or omit an arbitrary pair or triple $H_r$ of nuisance frequencies. For the exceptional rows let $U_r$ be the linear span of differences **within** the omission and $I$ their intersection. Triple rows have a unique fourth point $b_r$ in their completed affine plane. Take all tests vacuous with no exceptions.

**Exact unit criterion.** Seek a linear $A$ from nuisance points to translation points satisfying $rA=0$ on pins. For each nonzero $\ell\in I$ require
\[
       \sum_{\rm pairs} [rA\in H_r]
         +\sum_{\rm triples}[rA\in H_r]\,[rA\ne b_r+\ell]=0\pmod2 .
\]
These equations are **affine linear** on the space cut out by the pins. The index is one if they hold for some $A$, two otherwise. Translations of omitted triples need not preserve the answer.

**Why there is no quadratic search.** For $P=\ker\ell$ take a basis $u,w$. For a pair starting at $h$ the term is
$(1+(h+rA)u)(1+(h+rA)w)$.
For a triple let $v_r$ span the annihilator of $U_r$, and $z$ complete $v_r$ to a basis of $P$. Write $c=b_r+rA$. The term is
$(1+c v_r)c z$.
In either case the homogeneous quadratic part, modulo linear functions, is $(rAu)(rAw)$. Changing basis in $P$ has determinant one and squares of binary linear functions are linear. Add back the pinned terms of this quadratic form, each zero on the specified subspace. Summing over the seven nonzero $r$ gives zero since each coordinate, and each pair of coordinates, takes simultaneous value one an even number of times. Thus the apparent nonlinear test reduces to linear equations. One may form the coefficients by evaluating at zero and the members of any basis of the pinned subspace.

**Necessity.** Normalize the first moment $x$ of a unit by translation so that $x(0)=0$. Write its translation Walsh transform as $W_0=1$, $W_r=(-1)^{rx}(1+4u_r)$ elsewhere pointwise as in [LXI](campaign61_horizons_integral.md). Walsh inversion requires precisely $\sum_{r\ne0} u_r=0\pmod2$ pointwise. A pin has constant correction and $rx=0$. Consider a nonzero $\ell\in I$.

* On a pair, the signed sum of $(-1)^h W_r$ vanishes separately on both halves of $\ell$. Hence the uncorrected sign on $P$ has even weight of negatives. A binary function on this plane vanishing at zero and of even total is linear. Therefore $rx|_P$ is linear. The parity of the sum of $u_r$ over $P$ is one precisely when the sign is constant there.
* On a triple, the four sums of $(-1)^{b_r} W_r$ over pairs parallel to $v_r$ are equal by the three vanishing Fourier coefficients on the quotient. Reducing modulo four shows $rx$ has constant difference along $v_r$, again making its restriction to $P$ linear. If $b_r+rx$ changes along the pairs, both pair sums of $u_r$ in $P$ have the same parity. Otherwise their parities differ exactly when the pair signs on $P$ differ. This is the displayed triple term for the linear restriction.

With $I$ a line, interpolate $A$ on $P$ and take it zero on a complementary basis vector. With $I$ a plane all exceptions are triples with one common direction $v$. Choose $A$ from $x$ on $v$ and two other vectors completing it to a basis. For each other basis vector the plane it spans with $v$ gives the required test by construction. The third follows since for fixed $A$ each triple term on $I$ is linear in $\ell$ when defined as zero at zero. Indeed it vanishes everywhere or is one at two of three nonzero points. This verifies simultaneous interpolation without presupposing linearity of $x$ on the whole cube.

**Sufficiency.** Take $x(z)=Az$ and set $W_r=(-1)^{rAz}(1+4u_r)$, with $u_r=0$ for pins. On a pair, the two halves must have prescribed signed sums of $u_r$. They have the same parity, the indicated pair term. Adjusting one entry by an even integer on each half attains the full sums. On a triple, when $c v_r=1$ the signs differ on each pair and constant pair parity suffices, with common signed sum 0 or 4 after lifting. When $c v_r=0$ use pair parities given by the quotient character exponent $c$ plus a common constant, lifting to common signed sum 2 or $-2$. In either case these tables have even total.

As in [the earlier moment calculation](campaign62_horizons_bank.md#a-third-omission-makes-a-line-visible), within each row the possible residue tables form a coset of the even-total tables whose moment $\sum_z z u_r(z)$ annihilates $U_r$. Indeed on the four quotient points equal pair parity means zero total and zero first moments for differences. Thus the sum of the correction spaces consists of the even-total tables whose moment annihilates $I$, by surjectivity of the moment on even tables. The required half-sum tests give exactly this condition on the combined residue. Choose representatives summing to zero modulo two, giving integral inversion. Price at most two follows by the old translation-plane construction. Choose a plane avoiding a lone exceptional row or containing two exceptions. On this plane assign frequency zero at pins and consistent linear images on exceptional rows using intersection of two sets each of size at least five in an eight-point space. Use twice those characters and zero off the plane.

**Reversing the test on marked multiplications.** Pin all but two independent rows. On one omit $(0,2,3)$. On the other omit either the same triple or its translate $(4,6,7)$. Both spans and the full polar of those spans agree. The pins force $A=0$, so matching gives price one and translation gives two. Choose matching exactly on failure of the first physical controller with last edit one, the same selector as [before](campaign62_horizons_bank.md#a-dependent-row-missing-two-characters). The unit identifies that failure among the seven requests. Conversely multiplication signs leave all seven answers possible. The replay transports all six edit tables on 168 frames and compares the criterion with direct integer saturation on singleton omissions, double shifts and fully unpinned mixed profiles. This coupling supplies the edit as an explicit selector.

## A one-step gap across the entire stated cube range

[Original bank rule](campaign62_horizons_bank.md#two-deaths-before-the-stream-hint) · [Checks and diagnostic failures](sixtythree/horizons_bank.py) · [Repaired small boards](sixtythree/horizons_sides.py) · [All death and hint combinations](../artifacts/campaign63/horizons_sides.json)

Keep two independent streams, two permanent deaths just before the stream hint, one possible missing report thereafter and the side hint **one pair later** at $b=a+1$. Write $k=2a$, $t=2(m-a)$. For every even $t\ge4$ and even $t\le k\le 2^t-t-1$ the minimum is
\[
                         m+2a+b+2\quad\text{writes}.
\]
This covers the whole earlier interval for longer gaps and includes the smaller boards at $t=4,6,8,10$. The lower bound, the punctured nonlinear ball test and the failure at $t=2$ remain as in LXII. We make no claim of maximal feasible length beyond that interval.

Use the same ternary cap of check columns $(y,1-|y|)$ for binary $y$, with the empty and singleton supports the check positions. Among the $k$ distinct remaining supports put an even **cycle** at the end in this order, starting at index zero,
\[
      \{0,t-1\},\ \{0,1\},\ \{1,2\},\ldots,\{t-2,t-1\}.
\]
Any $k-t$ further supports of size at least two may precede the cycle for the large boards. On each arrival write the systematic position and update the first check in its support to date. On the final arrival update the three still outstanding checks including $1-|y|$. The cycle finishes every earlier check after its last dependency. Each earlier systematic is present in some current check. Thus this order pays exactly $2k+2$ at destruction and every triple of erasures is recoverable by the cap condition.

For $k\ge12$ necessarily $t\ge6$. Put $a$ systematics on each side including the first six cycle positions on side zero. Split checks $t/2,t/2+1$. Repair up to two destroyed systematics by surviving pivots among the first $t$ checks, as in LXII. Among those six positions each stream has **three pairwise disjoint supports** since its cycle edges alternate. Some support of the unrequested stream therefore avoids the pivots. Its systematic survives or the corresponding pivot column would be zero. Drop that entry from side zero. The remaining $k-1$ coordinates span the requested stream. The pivots involve no dropped coordinate. This uses disjointness *within* a stream despite overlap *between* streams.

For either side $s$ let $d_s$ count deaths and $c_s$ count retained positions. The available number of fresh writes there is $a+1+s-d_s-c_s$. Before dropping one position $c_s\le a+d_{1-s}$, so dropping on side zero makes both numbers nonnegative. They now sum to two. Use these places for the next requested trit and one sum of it and all retained coordinates. This survives loss of any one report. Each trusted-side choice then has $m-b$ positions for the final arrivals.

**All ten smaller parameter pairs.** At $k\le10$ the receipt lists the supports, side layouts and individual repairs. The first unclosed-chain attempt failed to furnish a repair in the restricted trial at $(t,k)=(4,4),(4,8),(4,10)$, retained in the [diagnostic archive](../artifacts/campaign63/horizons_bank.json). Close the cycle and put the first $a$ systematics on side zero, distributing checks alternately with the last extra check on side one. For each death pair and stream keep $k-1$ entries. If $J$ is the list of missing systematics, including the omitted one where needed, keep $|J|-1$ checks. On $J$ their restrictions are independent and span every missing requested unit vector. The two fresh-write capacities are nonnegative in every case. This short certificate does not require the entire old unrequested stream to be recoverable.

## The limiting contact is already ambiguous at its old critical jitter

[Limiting margin](campaign62_horizons_bank.md#sharp-jitter-in-the-limiting-contact) · [Joined clock](campaign58_movement.md#the-joined-octonionic-differential) · [Coefficients and retiming controls](../artifacts/campaign63/horizons_bank.json)

Keep the positive heat of the actual joined differential, before subtracting any off-mark background. For $\ell$ off five, $p=1/(2d)$ and $C=8\sin^2(\ell\pi/5)$, let $F_i(x)=\int_i^\infty e^{-Cx w^{2d}}dw$. With the LX normalization dividing by the single marked branch multiplicity, the coordinate factor $1/16$ and $\eta$, the two actual signals satisfy
\[
  F_{i,\eta}(x)= F_i(x)+\eta^{d-1}J(x)+o(\eta^{d-1}),
  \qquad J(x)=K x^{-1/2},\quad K>0 .
\]

Indeed the marked denominator $1+\eta^{2d}w^{2d}$ in [the exact eigenvalue](campaign60_horizons_integral.md#damaging-the-contact-measurement) changes the scaled integral by $O(\eta^{2d})$, using a polynomial times an integrable exponential as majorant up to the moving upper endpoint. The other marked branch and omitted tail are exponentially small. Outside the marks the two equal eigenvalues per copy are
\[
 L(v)=4\sum_{r=2,3}\sin^2\left(\frac{\pi\ell}5(1-(1-v)^r)\right).
\]
Each zero on the closed unmarked pieces is quadratic, since $v=1$ is excluded by the off-five condition. At zero there is always one such half-neighbourhood. On each incident unmarked side where $L(v)\sim c(v-v_0)^2$, Gaussian scaling contributes $16\sqrt{\pi/c}$ to $K$. Finitely many such terms add. In particular for $\ell=1,2$ only zero contributes and $c=13(2\pi\ell/5)^2$. All expansions hold with a time derivative on compact positive intervals by the same scaling with polynomial weights. The correction thus comes from the common background despite that background being identical at any common time.

For known gain let $H(z)=F_1(1-z)-F_0(4+z)$. At its unique limiting zero $z_*$, the first failure moves to
\[
 z_* -\eta^{d-1}\frac{J(1-z_*)-J(4+z_*)}{H'(z_*)}+o(\eta^{d-1}).
\]
Both numerator and denominator are positive. For unknown gain put $A=4+z,B=5-z,C'=1-z,D=5+z$ and $H=\log(F_1(A)/F_1(B))-\log(F_0(C')/F_0(D))$. The corresponding root has the same formula replacing the numerator by
\[
   J(A)/F_1(A)-J(B)/F_1(B)-J(C')/F_0(C')+J(D)/F_0(D).
\]
Here both numerator and derivative are **negative**. Indeed $J/F_1$ increases on $[4,5]$ by the logarithmic decay rate at least $C$, and $J/F_0$ decreases since $p<1/2$. The expressions determine first failure because the actual signals remain decreasing and log-convex as positive heat mixtures, so the same extreme dates control the comparison. The first two reversed choices of order are permitted by hidden permutation. Thus in both experiments the first failure is strictly **earlier** for all sufficiently small $\eta>0$. At the old threshold enough entries can agree to mask the rest with one false scalar and one erasure. Spatial reflection and the loss of this mark at multiples of five remain unchanged.

For $d=2,\ell=1$ the limiting dates in jitter units are about $.943440$ known and $.407124$ unknown. The respective first correction coefficients are about $-3.99$ and $-3.28\cdot10^6$. These large coefficients in the unknown-gain case concern an asymptotic expansion. Extrapolation to moderate shifts would be unsafe. Subtracting the entire off-mark response *before* applying gain would change the experiment and remove the term just computed.
