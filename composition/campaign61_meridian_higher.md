# The first possible section degree is at least 34

[Meridians](campaign61_meridian.md) · [Forecast](sixtyone/meridian.md) · [Proposal](lxi_hodge/scope.md#52-a-common-divisor-and-what-changes-when-one-symmetry-is-hidden) · [Power checks](sixtyone/meridian_higher.py) · [Rows](../artifacts/campaign61/meridian_higher.json) · [Tests](../test_composition61_meridian.py)

Take the complex Fermat fourfold $X=V(F)$, $F=\sum_{i=0}^5 x_i^{33}$. Write $v(t)$ for the positive representatives of $t(19,7,13,10,28,22)$ modulo 33 for the twenty units $t$. All have sum 99. Mark a primitive middle class $\alpha$ with **all twenty** components nonzero and no others. We will apply the test to a rational Betti vector in this orbit, to two intermediate spans, and to the full orbit.

The higher-order claim has an explicit hypothesis. Suppose first-order vanishing has reduced a candidate equation to its *termwise* annihilators in degree 32 or 33. This is automatic on the full orbit. See [the partial symmetries](campaign61_meridian.md) for smaller orbits and [the weighted single-vector analysis](campaign61_orbit.md) for a single rational input. In the proof below every higher equation tests **one sum with all twenty components present**. No separate character measurements are assumed after the initial reduction.

Then in degree 32 any support would have to contain a repeated coordinate factor in its equation. In degree 33, **every local solution is diagonal**. One meridian rejects each proper diagonal section for the marked vector. This gives a lower bound of 34 on the minimum positive section degree under these hypotheses. There is no attainment assertion.

## One pole convention for all the tests

Use $R_j(P)=\operatorname{Res}_X(P\Omega/F^j)$, with the homogeneous projective volume form. Under diagonal pullback a monomial $x^r\Omega$ has character $r+\mathbf1$. The pole-three classes $R_3(x^{v-\mathbf1})$ are of pure type $(2,2)$ here. Their complementary pole-three residues are the nonzero dual lines under cup product. This is the Fermat specialization of [Griffiths' residue basis and reduction, as reviewed by Sertöz](https://arxiv.org/pdf/1803.08068#page=9). One can see purity directly from the pole filtration and the unique nonzero character monomial in the Jacobian box. The duality follows by nondegeneracy and the diagonal symmetry. No equality of the twenty comparison constants is needed for an isolated row.

A class supported on $V_X(f)$ is transported as a Hodge class in the smooth part of $F+sfg$, since the support remains pointwise fixed. Concretely a homological lift to the fixed divisor gives a flat image, and the [strictness argument](campaign61_invariant.md#support-is-the-fixed-part) preserves its type. Thus its pairing with every $R_2(P)$, $|P|=60$, vanishes identically. Differentiating $n$ times in the affine family introduces a common nonzero factor and the numerator $P g^n f^n$ at pole $n+2$. Powers of degree-$(33-k)$ multipliers $g$ span the products by polarization and multiplication of monomials. Consequently one can test $x^h f^n$ for every
$$
 |h|=60+n(33-k),\qquad k=\deg f.
$$

A term $x^r$ here can couple to the component $v$ only if
$$
 r=32\mathbf1-v+33J,\qquad J≥0,\qquad |J|=n-1.
$$
The congruence follows from the volume form's character, nonnegativity from $0≤32-v_i≤31$, and the sum from the homogeneous degree. Each step removing a 33 in slot $i$ writes the numerator as a multiple of $33x_i^{32}$ and differentiates the remaining polynomial. At pole $j$ this multiplies by $(33J_i-v_i)/(33(j-1))$ before decrementing $J_i$. The resulting multiplier of $R_3(x^{32\mathbf1-v})$ is
$$
 C(v,J)=\frac{\prod_i\prod_{l=1}^{J_i}(33l-v_i)}
 {33^{n-1}\prod_{a=3}^{n+1}a}.
$$
Every multiplier is nonzero. At order two this is $(33-v_i)/99$. The row is the sum, over all $v,J$, of the coefficient of $x^{32\mathbf1-v+33J-h}$ in $f^n$ times $C(v,J)$ and the corresponding nonzero pairing. Negative exponents give zero. This also fixes the sign convention when the weight sums are tested together.

## The two first-order lists

The termwise condition on $x^b$ is
$$
 \text{for each }v\text{ there is an }i\text{ such that } b_i+v_i≥33.
$$
Keep every term of the **polynomial** equation, including the Jacobian generators. The free list consists of all $x_5^{22}q_{k-22}$. Write $U_k$ for all other survivors. For $b_5=0,\ldots,10$ the last coordinate never supplies the inequality. For $b_5=11,\ldots,21$ it supplies the same ten. The direct enumeration in the first five variables yields

| Degree | $b_5=0$ | $b_5=1$ | $2≤b_5<22$ |
|---:|---:|---:|---:|
| 31 | 0 | 0 | 0 |
| 32 | 15 | 0 | 0 |
| 33 | 80 | 15 | 0 |

For a shorter degree in either band, all five one-variable extensions in the first five variables must occur in the next list. The checker uses this to descend and applies the actual inequality on each retained vector. The degree-32 list consists of rotations of $(32,0,0,0,0)$, $(29,1,0,0,2)$ and $(28,2,0,0,2)$ with a final zero.

Even for a single weighted vector, the degree-32 first-order classification implies the result at every smaller degree. Given a support polynomial $f$ of degree $k<32$, every $x^u f$ with $|u|=32-k$ is again a support polynomial. Its zero set contains the given one. Equivalently every test multiplier for $x^u f$ gives a test for $f$ after multiplication by $x^u$. Thus all the monomial multiples must be in the termwise degree-32 list including the free ideal. Within any one multiple distinct monomials remain distinct. If a term of $f$ violates the termwise condition at $v$, it has slack $32\mathbf1-v-b≥0$ with total $93-k$, enough to choose $u$ keeping the violation at degree 32. This excludes every such term.

## Isolating a pure power without suppressing the free tail

For a target $b$ and order $n$ try
$$
 h=32\mathbf1-v+33J-nb≥0.
$$
For each choice, loop over **all** twenty $w$ and all $|K|=n-1$. Put $e=32\mathbf1-w+33K-h$. Among products of $n$ currently allowed columns, require exactly one contributor across the entire row, the $n$ copies of $b$ at the designated $v,J$. To check products involving $j>0$ free terms, first take every sum $y$ of $n-j$ currently active explicit columns, allowing repetitions. The rest can occur exactly when
$$
 e≥y,\qquad e_5-y_5≥jz,
$$
where $z$ is the current free lower exponent of $x_5$. Indeed the remaining degree is $jk$, so after reserving $jz$ the leftover variables can always be distributed to $j$ factors of degree $k-z$. This test includes diagonal terms and mixed products. The coefficient equation is a nonzero scalar times the $n$th power of the target coefficient. Delete every isolated target simultaneously, then retest on the smaller list.

| $k$ | Order | Free floor $z$ | Before | Eliminated | Remaining |
|---:|---:|---:|---:|---:|---:|
| 32 | 2 | 22 | 15 | 15 | 0 |
| 33 | 2 | 22 | 95 | 60 | 35 |
| 33 | 2 | 22 | 35 | 10 | 25 |
| 33 | 2 | 22 | 25 | 5 | 20 |
| 33 | 3 | 23 | 20 | 5 | 15 |
| 33 | 2 | 23 | 15 | 5 | 10 |
| 33 | 3 | 23 | 10 | 5 | 5 |

The change from 22 to 23 in this table is proved **below**. The first row excludes degree 32 as a minimum, since removing a copy of $x_5$ from a polynomial divisible by $x_5^{22}$ leaves the same reduced zero set. Support is a property of the image from this fixed set, independent of the multiplicities of its defining section. The same argument applies through 31 by the first-order lists, and below 22 no nonzero polynomial is left. For the degree-33 rows the twenty survivors after the three square passes are the five cyclic rotations in the first five slots of
$$
 D=(33,0,0,0,0),\quad
 A=(31,0,0,0,2),\quad
 B=(32,0,0,0,1),\quad
 C=(32,0,0,1,0),
$$
with last coordinate zero. After increasing the floor the last three passes remove $A,C,B$ in that order. For the displayed orientations use $(t,h)$ respectively
$$
 (2,(0,18,6,12,3,21)),\quad
 (7,(0,16,7,26,1,10)),\quad
 (14,(0,0,15,24,0,21)).
$$
The ordering matters. The square of $C$ competes at its displayed test with $A$ times another rotation of $A$ before the first cube pass.

## The missing tail argument

First take the stage where $D,A,B,C$ and their rotations are the twenty explicit terms and $x_5^{22}q_{11}$ is still wholly free. We show that the coefficient of $x_5^{22}$ vanishes. The argument will also finish the proof once only $D$ and its rotations remain.

Let $R>0$ be the greatest degree in the first five variables among the free tail terms present. Initially consider only $R=11$. Later use $1≤R≤10$. Write the corresponding nonzero coefficient polynomial as $P_R(x_0,\ldots,x_4)$, so the last exponent is $33-R$. Put
$$
 n=\lceil12/R\rceil,\qquad s=nR,\qquad 12≤s≤22.
$$
Pick any nonzero term $x^u$ of $P_R^n$, so $|u|=s$. Choose $v_5=11$ with $u_i≤32-v_i$ for the other five slots. Here are two checks of this choice.

* The five rotations of the capacity multiset $6,9,12,18,27$ occur. For the largest demand above 18 use 27 and every other demand is at most three. With exactly one demand above nine, put it at 18 or 27. If two others exceed six, the total would already exceed 22. One other demanding more than six can avoid the single six. If two demands exceed nine they are at most twelve, and some rotation puts both in the three slots of capacity at least twelve. With none above nine, at most three demands exceed six.
* The least half $\ell^1$ distance between the five-coordinate characters at the same final value 11 exceeds 22. Thus the same test row cannot see another term of total $s$ at a different character of this group. Indeed the difference of two nonnegative vectors of total $s$ has half distance at most $s$.

Use $J=(n-1)e_5$, $h_i=32-v_i-u_i$ for $i<5$, $h_5=s-12$. This is a degree-60 test. For a competing character $w$ and reduction $K$, the requested last exponent is
$$
 33n-s-33(n-1-K_5)-(w_5-11).
$$
Among products of $n$ tail terms it must be at least $33n-s$. Equality is forced, so the row sees precisely the desired term of $P_R^n$.

At the first stage $R=11,n=2$, possible last exponents are $44,33,11,0$. A mixed term of last exponent 33 requires the pure power $x_5^{33}$, and a product of a pure power with any first-order annihilator cannot contribute. The value 11 is impossible. For zero one must check the twenty explicit terms. For each unordered pair $b,c$ and each $w$ with $w_5=22$, form every nonnegative $h=32\mathbf1-w+33e_j-b-c$. None of these five-coordinate prefixes fits under $32-v$ at any $v_5=11$. This finite disjointness check is in the ledger. Thus the requested coefficient is zero, a contradiction. This justifies increasing the floor to 23 before testing cubes.

After the final three passes, only pure diagonal powers can accompany the tail. Any contributor containing such a power can be shortened by removing it and decreasing the matching reduction index by one. Indeed that index must be positive in the corresponding slot by the congruence and $h≥0$. Repeating leaves a product of $l<n$ tail factors at order $l$ with the *same* $h$. If none is left the required pole index is impossible. Otherwise the largest requested last exponent is $33l-s<33l-lR$, too small. Hence there is no competing term. The contradiction excludes every $R>0$.

All remaining polynomials are diagonal. The [block meridians](campaign61_meridian.md) exclude every proper diagonal section, including singular ones, since no nonempty proper subset of the six entries of $v(1)$ sums to zero modulo 33. A scalar multiple of $F$ is zero as a section. This last global step is essential. Every diagonal pencil passes all local Hodge tests, even when the class is moved by the first meridian.

The argument never differentiates with a negative-degree multiplier. Beyond 33 one needs a different family or a direct geometric support construction. No conclusion on the unrestricted rational Hodge conjecture follows.

## Sharp stopping order for unrestricted equations

The calculation also specifies how many Taylor orders are needed, without reducing the support or looking at a loop. The numbers below concern **the entire space of equations**, subject to the same first-order hypothesis, with every permissible multiplier. They count derivative orders, not evaluations of individual rows.

For $1≤k≤32$ the worst first rejecting order is exactly
$$
                 \left\lceil\frac{12}{33-k}\right\rceil .
$$
At $k≤21$ the first-order list is empty. Otherwise, after at most two passes in derivative order (only degree 32 needs a square), only $x_5^{22}q_{k-22}$ can be left. For such an equation take the greatest first-five degree $R$ present, now allowing zero. Put $D=33-k+R$, $n=\lceil12/D\rceil$ and $s=nD$. Again $12≤s≤22$. The leading term of the $n$th power has last exponent $33n-s$ and first-five degree $nR≤s$. Take the same test as above with a term $x^u$ in that coefficient, $|u|=nR$. Its degree is $72-nR+s-12=60+n(33-k)$ and the same separation works without any explicit terms. For $R=0$ every previous order fails. A product at order $l<n$ in $x_5^k$ has last exponent $lk>33l-12$, greater than the largest allowed by the character and the $l-1$ reductions. Lower initial poles have even fewer reductions. This recovers the [single-coordinate bound](campaign61_invariant_jets.md#the-degree-33-return) and proves it optimal over arbitrary polynomials in this problem.

At $k=33$, order twelve is necessary and sufficient for **all** Taylor conditions. The order-twelve locus consists exactly of diagonal sections. The all-orders assertion for these sections follows by the [isotrivial chart](campaign61_meridian.md). A smooth witness for the necessity of the last order is
$$
             f=x_5^{32}x_0+\sum_{j=0}^5 j x_j^{33}.
$$
Every term through order eleven fails to couple. Strip its diagonal factors from the matching reduction slots as above. With $l$ remaining factors at a pole-two test, the last exponent $32l$ still exceeds $33l-12$. A pole-one test has fewer slots. The pole-one and pole-two residues span the moving upper filtration locally since they do so at the origin. At order twelve the unique leading factor is detected by the tail argument with $R=1$. The row does not depend on the added diagonal terms.

To check smoothness, a singularity would have $\nabla f=c\nabla F$. If $x_5=0$, the distinct coefficients allow at most one nonzero coordinate, impossible on $X$. Set $x_5=1$ and $x_0=t$. We get $33ct^{32}=1$ and $32t+165=33c$. A nonzero $x_j$ for $1≤j≤4$ gives $c=j$ and $|t|≥33/32$, impossible. With only the zeroth and last entries one would need $t^{33}=-1$ and $t+5=0$. Thus the delay of twelve is attained even by a reduced smooth divisor. Weak Lefschetz already excludes primitive support in that case. The delay is a real cost for the specified local information, not a lower bound for a geometric decision with access to smoothness.
