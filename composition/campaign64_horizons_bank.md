# LXIV · When a third coordinate changes the insurance price

[Forecast](campaign64_horizons_predictions.md) · [Earlier installations](campaign63_horizons_bank.md) · [Plan](campaign64_plan.md)

## A linear system for every mixture of two, three and four omissions

[System and direct integer comparisons](sixtyfour/horizons_polar.py) · [Archive](../artifacts/campaign64/horizons_polar.json) · [Original lattice](campaign61_horizons_integral.md) · [Shifted pairs and triples](campaign63_horizons_bank.md#omit-arbitrary-pairs-or-triples-on-the-nuisance-cube)

Use the two three-bit spaces of the original lift. All pairings below are over the binary field. For each nonzero translation index $r$ the allowed nuisance frequencies $K_r$ are either the single pin $\{0\}$ or the complement of an omission $H_r$ of size two, three or four. Write $U_r$ for the span of differences within an omission and $I$ for the intersection of these spans over all nonpins. Put $D_r=\bigoplus H_r$. A four-set is a plane when $D_r=0$ and a tetrahedron otherwise. The classical affine lift test **extends to every collection of tetrahedral losses**. For plane losses an affine section can fail even when there is a unit. The following enlarged test remains linear and gives the exact index for any mixture.

### Unit test

Seek a table $x(z)$ of translation points for the eight nuisance points, with $x(0)=0$. These are only 21 binary unknowns. Write $f_r(z)=rx(z)$. Use these first-stage requirements.

* For a pin require $f_r=0$. On a tetrahedral loss require $f_r$ linear.
* On a pair require even parity on both halves of $D_r$. On a triple or plane, let $v$ be the nonzero normal of $U_r$. Require $f_r(z+v)+f_r(z)$ constant. On a plane require the constant $kv$ for $k\in K_r$.
* Form $d_r=\sum_z zf_r(z)$. For any $h_r\in H_r$ require $\sum_{r\ \mathrm{nonpin}}h_r d_r=0$.

For each nonzero $\ell\in I$ take $P=\ker\ell$, basis $u,w$. Each $f_r$ is already linear on $P$. Let $t$ be either character extending this restriction, chosen separately on each row. Require the following contributions summed over the rows to vanish.

| Row | Contribution |
|---|---|
|Pin or plane|0|
|Pair|$[t\in H_r]$|
|Triple|$[t\in H_r][t+\ell\ne D_r]$|
|Tetrahedron|$[t\in H_r][\ell=D_r\ \mathrm{or}\ t+\ell\in H_r]$|

The two extensions give the same answer except for the tetrahedron and $\ell=D_r$, when the two extensions are opposite choices of membership. **In that entry use the full, uniquely determined character of $f_r$**. In fact the character on all points, rather than only on $P$, is necessary for that case.

### Derivation

As in the earlier integral lift, after translation a unit has Walsh rows $W_0=1$, $W_r=\chi_{f_r}(1+4u_r)$ with $\chi_f(z)=(-1)^{f(z)}$. Walsh inversion is integral exactly if $\sum_{r\ne0} u_r(z)=0$ modulo two for all $z$. A pin has constant correction. Its first moment is zero. On a pair the signed sums of $\chi_{h_r} W_r$ must vanish separately on the two halves. These equations are possible exactly with the stated even parities. After division by four each half fixes one correction parity, sufficient since lifting any one entry by an even amount attains the exact sum. On a triple the sums of $\chi_{D_r} W_r$ on the four pairs parallel to $v$ must coincide. Reduction modulo four gives the constant derivative condition. For opposite signs within each pair use common sum zero or four, giving constant pair parity of the corrections. For equal signs use common sum two or minus two, giving as pair parity the common sign exponent plus a constant. This gives the old half-plane test even if the signs on the four pairs have odd total. A plane simply prescribes one sign under translation by $v$, and the corrections are constant on the pairs.

For a tetrahedral loss its complement $K$ is also an affine basis. Write $W=\sum_{k\in K}a_k\chi_k$. Multiplying by the first character makes the other three characters independent coordinates. Comparing odd integer values at adjacent vertices shows that twice each nonconstant coefficient is even integral, and hence all coefficients are integers. The sum is one modulo four at zero. Therefore $f$ is the linear character $t$ given by the exclusive-or of the odd coefficients' indices. The odd subset is either $\{t\}$ for $t\in K$ or the unique triple with sum $t$ otherwise, missing $t+D_r$. Any such pattern can be lifted by adjusting the sum modulo four. On a half-plane through zero,
\[
   \sum_{z\in P} u(z)=1+\sum_{k\in K\cap\{t,t+\ell\}} a_k \pmod 2 .
\]
This gives precisely the tetrahedral entry. Adding four to one coefficient changes the constant correction, and adding two to one while subtracting two from another adds their difference character exponent. Thus the available differences are all affine correction tables, exactly the even tables of zero moment.

For pairs, triples and tetrahedra the correction differences are the even tables whose moment $\sum_z z u_r(z)$ annihilates $U_r$, using the whole span for tetrahedra and ignoring pins. For pairs this expresses zero parity on each half. For triples equal pair parity has dimension five and exactly those moment restrictions. For planes the differences are constant on the four pairs, a space of dimension four, with moment **parallel to $v$**. If every nonpin is a plane, the sign tables alone with zero correction already work whenever the derivative constraints hold. Otherwise a single pair, triple or tetrahedral row supplies the entire even zero-moment kernel. This is why the missing fifth dimension on plane rows costs nothing.


Adding these spaces therefore allows every even correction difference whose moment annihilates $I$. Indeed the allowed moment images sum to $I^\perp$. The total parity of the unadjusted sum must first vanish. For every omitted $h_r$, vanishing of the Walsh coefficient gives
\[
  \sum_z u_r(z)=-\tfrac14\sum_z(-1)^{f_r(z)+h_r z}\pmod 2.
\]
Changing $h_r$ to zero in this expression changes the parity by $h_r d_r$, since a nontrivial character is negative four times. After this change the sum over the seven rows including pins contributes zero. At each $z$ adding the zero row gives either zero or eight. Over all eight points the zero row itself contributes eight. This proves the total-parity equation and independence from the chosen omitted characters. After that test the half-plane readings on $I$ give precisely the remaining moment test. If $I=0$ the total-parity equation still matters.

**Why the test stays linear.** Add to each summand the product $f_r(u)f_r(w)$. The seven products sum to zero since every one-coordinate and two-coordinate count among $r$ is even. For pairs, triples and a tetrahedron at $\ell\ne D_r$ each nonzero set of characters in the table is a pair differing by $\ell$. Its indicator on the two restrictions has exactly the product as quadratic part. At $\ell=D_r$ the tetrahedron gives one character per restriction. Switching the remaining character bit complements membership. The residual function on the two restriction bits has odd weight. Indeed the four remaining bits assigned by membership have sum $D_r z=1$ for any $z$ off $P$. Hence this case too has the same product as its sole quadratic term. The product at a plane is linear on the constraint set since one of its two factors or their sum is prescribed. Pins have zero product. This proves the linear-system claim including the exceptional tetrahedral equation.

When $I\ne0$ an affine section still suffices. For a common line, take a basis of its annihilator and one further point, and interpolate $x$ on this basis. For a common plane use its annihilator vector and any two completing it to a basis. In the first case this preserves the required restriction, in the second it preserves the restrictions on two independent half-planes. Every tetrahedral character is preserved everywhere. A plane row keeps its prescribed derivative, since its normal lies in those restrictions. The third half-sum follows by linearity in $\ell$ on an even combined correction. When $I$ is full there are only pins and tetrahedra and $x$ is already linear. With only tetrahedra **any four omitted frequencies outside a plane therefore fit the affine test**.

### Why including plane losses changes two answers

For each $r\ne0$ allow the plane $kr=r_1r_2r_3$. The nonlinear section
\[
             x(z)=(z_2z_3,z_3z_1,z_1z_2)
\]
has $r(x(z+r)+x(z))=r_1r_2r_3$. These signs work without correction. No linear section exists since $rAr$ has even sum and the cubic has odd sum. This is a genuine distinction between interpolation of a unit and a global affine parametrization.

The index may also reach **four**. In the absence of a unit it is two exactly when some Fano line of translation indices $i,j,i+j$ has compatible choices $k_i+k_j=k_{i+j}$ in their allowed sets. The three chosen characters and the zero character, each multiplied by two, give integral inversion on that plane. Four always suffices by using the origin and just one other character, both multiplied by four.

Here is necessity. Suppose no compatible line exists. The pins form a cap since three collinear pins work. On a line with just one pin the two other sets must be disjoint, hence complementary four-sets. On a line without pins all three sets must be parallel affine planes. Indeed the sum of any two must miss the third, hence has size four. Each translate of one by a member of the other must then be that entire sum. The differences stabilize the summands, giving a subgroup of size four. There is a pin-free line unless the pins meet every line. A cap of at most three points misses some line by counting the incident lines, and a cap of four leaves exactly one disjoint line. From one pin-free line its common normal propagates to every nonpin outside it by that point's line to any of its three points. Thus each allowed set has a constant bit $b_r=kv$ with the same $v$. Each line with at most one pin has odd bit sum. On a line with two pins its third point misses zero but a parallel plane missing zero has bit one. Consequently $b_r=1+r a$ for some translation point $a$ by additivity on every line. For any integral lift of total $d$ the two tables at $z$ and $z+v$, the latter shifted in translation by $a$, have opposite nonzero Walsh rows. Their pointwise sum is $2d/8$. Thus four divides $d$. Taking every allowed plane $kv=1$ realizes four.

The archive compares the binary system directly to lattice saturation, including all seventy choices on one row, all three prices, mixed shifts, pins and the nonlinear section. For the [marked multiplication test](campaign63_horizons_bank.md#omit-arbitrary-pairs-or-triples-on-the-nuisance-cube) choose omissions $(0,1,2,4)$ on one row and either the same tetrahedron or its translate by 3 on the other, pinning the rest. The pins force zero, matching gives price one, and translating gives two. Choosing matching just on failure of the first physical controller with last edit one again isolates that failure among seven requests. The six edit tables are carried through all 168 frames. Multiplication signs alone still leave all seven possibilities. This is a specified measurement coupling. Its converse limitation is now witnessed by two distinct failures, the shift missed by spans and the plane section missed by linear lifts.

## A cap larger than the binary cube at the same sharp write price

[Codes and repairs](sixtyfour/horizons_bank.py) · [Examples](../artifacts/campaign64/horizons_bank.json) · [Two deaths](campaign62_horizons_bank.md#two-deaths-before-the-stream-hint) · [One-step cycle](campaign63_horizons_bank.md#a-one-step-gap-across-the-entire-stated-cube-range)

Keep the old one-pair gap $b=a+1$, two independent streams, two permanent deaths just before the stream hint, one possible missing report, and either disclosed side at the later hint. Set $k=2a$, $t=2(m-a)$. For every even $t\ge4$ and even
\[
 t\le k\le 9^{\lfloor t/3\rfloor} 2^{t\bmod3}-t-1
\]
the exact minimum is still $m+2a+b+2$ writes. At $t=4,6,8$ the new even maxima are $12,74,314$ against the previous $10,56,246$. The [earlier nonlinear puncture bound](campaign62_horizons_bank.md#two-deaths-before-the-stream-hint) still requires $1+4m\le3^t$ and excludes $t=2$ with its small Plotkin control. The lower write count follows from the same immediate-loss and last-arrival arguments. There is still a gap to the length bound.

Use ternary check columns $(y,1-\sum_i y_i)$. Partition the first coordinates into consecutive triples and the remaining singletons. Take the Cartesian product of the following nine-point sets on triples and the binary alphabet on singletons.
\[
    000,\ 001,\ 100,\ 010,\ 011,\ 110,\ 121,\ 122,\ 221 .
\]
Under the basis with columns $(0,2,1),(1,0,1),(0,1,1)$ the nine points map to $z=x^2+y^2$. No affine line lies on it, since the quadratic coefficient in a nonzero horizontal direction is nonzero and the graph is single valued. The product is a cap by projection. Since all check columns have sum one every three are independent. Besides the origin and singles for the checks, the product contains every adjacent pair of the old cycle including its wrap. End the $k$ systematics with that ordered cycle and choose any other product points of the requisite number first. At each earlier arrival update one occupied check to date, using the old first-index order on the cycle. At the final arrival update the three still outstanding checks. Each arrived trit has a nonzero coefficient in a current check and all dependencies are final at destruction.

The cap through zero excludes both opposites and any new vector supported on only one coordinate. Thus after destruction the first $t$ checks still have two independent columns for any two systematic deaths, and at least two pivots for one systematic death. For $k\ge12,t\ge6$ use the same side charges, six alternating cycle guards and dropped unrequested systematic as in LXIII. The two retained pivots meet at most two of the three disjoint guard supports of the unrequested stream. The remaining support on side zero survives and has zero coefficients on the retained pivots. Dropping it leaves $k-1$ retained positions spanning the requested stream. The two fresh positions hold the next trit and a sum, then either surviving side can take the remaining arrivals. The smaller old boards still use the closed binary cycles, with the three failed chain attempts unchanged. The only new small case $(t,k)=(4,12)$ is checked directly on both stream requests after all 136 pairs of deaths. For each, the retained checks on the omitted systematics span every omitted requested unit. The residual side counts admit the two fresh positions and leave $m-b$ positions free on **each** side. This control uses the ternary coefficients themselves.

## Which subtraction moves the heat threshold?

[Previous finite heat](campaign63_horizons_bank.md#the-limiting-contact-is-already-ambiguous-at-its-old-critical-jitter) · [Root controls](../artifacts/campaign64/horizons_bank.json)

Use the same joined differential, off-five $\ell$, $d\ge2$, permutation concealed, one false scalar and one erasure. Subtract the entire calibrated off-mark response at the actual sample date, before the common gain. Both thresholds still move **strictly earlier**, against the forecast, but the first shift is now of order $\eta^{2d}$. Subtracting at the logged nominal date instead leaves a strictly earlier shift already at order $\eta^{d-1}$, even with unknown gain. This comparison assumes subtraction in the same gain units as the signal, for example upstream of the gain. It requires the actual date only in the first experiment.

Write $p=1/(2d)$, $C=8\sin^2(\pi\ell/5)$, $F_i(x)=\int_i^\infty e^{-Cxw^{2d}}dw$. The subtracted signal at actual $x$ and nominal $j$ has expansion $F_i(x)+\eta^q L_i(x,j)+o(\eta^q)$ where

* for nominal subtraction $q=d-1$, $L_i(x,j)=K(x^{-1/2}-j^{-1/2})$, with the positive [off-mark constant](campaign63_horizons_bank.md#the-limiting-contact-is-already-ambiguous-at-its-old-critical-jitter),
* for actual subtraction $q=2d$ and
\[
    L_i(x,j)= Cx\int_i^\infty w^{4d}e^{-Cxw^{2d}}dw
      =\frac{p}{Cx}\left((p+1)F_i(x)+i(p+1+Cx)e^{-Cx}\right).
\]
The latter comes from differentiating the marked denominator in the exact eigenvalue at zero. Up to the moving upper endpoint it is bounded away from zero and bounded above. Polynomial weights against an integrable exponential dominate the derivative and a further time derivative. The remaining marked term and omitted tails are exponentially small. Integration by parts twice gives the second expression.

At a limiting root $z_*$ write $A=4+z_*, B=5-z_*, D=5+z_*, E=1-z_*$. If $H$ is the old signed gap, the new first failure is $z_*-\eta^q N/H'(z_*)+o(\eta^q)$. For known gain the gap is $F_1(E)-F_0(A)$, and $N=L_1(E,1)-L_0(A,4)>0$. For actual subtraction use equality and $E<A$ in the explicit formula. For nominal subtraction both terms have the requisite strict signs. Here $H'>0$.

For unknown gain the gap is $\log(F_1(A)/F_1(B))-\log(F_0(E)/F_0(D))$, and
\[
  N=\frac{L_1(A,4)}{F_1(A)}-\frac{L_1(B,5)}{F_1(B)}
       -\frac{L_0(E,1)}{F_0(E)}+\frac{L_0(D,5)}{F_0(D)}.
\]
Here $H'<0$. Each signed contribution is negative under nominal subtraction. Under actual subtraction $L_0/F_0$ decreases and $L_1/F_1$ increases on $[4,5]$. To verify the latter put $\lambda=Cx$ and let $V$ have density proportional to $e^{-v}(1+v/\lambda)^{p-1}$ for $v\ge0$. The ratio is $\lambda+2\mathbb EV+\mathbb EV^2/\lambda$. Both moments increase with $\lambda$ by the increasing likelihood ratio, and the second is at most two by comparison with an exponential. Differentiating gives a lower bound $1-2/\lambda^2>0$. Hence again $N<0$.

The limiting extrema use unique nominal pairs, by strict log convexity for chart one, and strict monotonicity on both charts. The first threshold lies strictly below a half in the unknown case. The finite gap to all other nominal choices, compact convergence and the strict endpoint derivatives keep those optimizing dates in place even for nominal subtraction, which need not preserve global log convexity. Below a fixed neighbourhood the old strict gaps persist. At the shifted root a matching entry at four dates or two entries up to common gain at five can still be permuted into agreement and the two faults hide the remainder. The earlier exact reflection and off-five exclusions remain. Subtracting a nominal constant downstream in **uncalibrated** units would be a different gain model.

## None of the three Catalan boards can be protected with four purchases

[Binary words and requirements](../artifacts/campaign64/horizons_stocks.json) · [Installed rows and incidence search](sixtyfour/horizons_stocks.py) · [Both-field upper certificates](campaign63_horizons_bank.md#simultaneous-protection-against-five-arbitrary-erasures)

The former candidate counts 2, 3 and 2 all fail. **At least five further purchases are required on every original board** relative to the stock just before the fourth-loss purchase. The respective intervals are now 5 to 84, 5 to 36 and 5 to 292. The retained upper installations count all purchased rows as vulnerable over both fields. The earlier ternary checks used 130,094, 4,902,205 and 112,995,125 signed triples respectively. A binary failure suffices to rule out simultaneous protection.

Form binary relations on the old installation followed by every unused address in its original signed population. The state basis on the first $n$ positions gives identity on the remaining parity columns, checked by elimination and direct products. Therefore a word on the installed positions satisfying the old checks extends uniquely to all new positions, with entries given by its remaining syndromes. For the earlier weight-four words any successful installation must choose **two** positions in each extension support. For a weight-five word it must choose at least one. Otherwise a simultaneous loss of at most five positions erases the entire word, including any affected purchases.

Search for literal old weight-five words by matching a disjoint pair and triple with the same old syndrome. Check the entire equality and keep a witness per distinct extension support. The finite sample below is sufficient for impossibility. Hash collisions or stopping before every word has been visited can only drop obligations.

| States | Double requirements | Single requirements | Available rows | Four-purchase prefixes |
|---:|---:|---:|---:|---:|
|132|8|406|84|3,486|
|429|4|401|36|630|
|1,430|3|402|292|42,486|

For $k=2,3,4$ take every increasing choice of the first $k-2$ rows. A bit represents a pair strictly above the last prefix row. For each requirement compute the remaining deficit and intersect the current possibilities with pairs hitting it on one or both members as needed. All lists end empty. The fifth-loss question thus reverses the earlier use of paired choices. On the full ternary bank signed cuts substantially reduce the comparisons needed for sufficiency. Here a small selection of actual binary collisions raises the necessary bill before any further ternary search.
