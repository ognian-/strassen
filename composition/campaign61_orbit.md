# One rational vector already forces the full first-order list

[Question](lxi_hodge/scope.md#51-one-rational-vector) · [Predictions](sixtyone/orbit.md) · [Comparison](campaign61_orbit_arithmetic.md) · [Local rows](sixtyone/orbit.py) · [Evidence](../artifacts/campaign61/orbit.json)

**A single nonzero rational class confined to the exceptional twenty-dimensional summand on the degree-33 Fermat fourfold needs a supporting section of degree at least 34.** Here is the first-order argument through 33, plus a direct undivided check at order two in degree 32. The [higher-order and meridian argument](campaign61_meridian_higher.md) then rules out degree 33. This result gives no attainment assertion. The support equation may have arbitrary complex coefficients and need have no symmetry.

Two other outcomes are independent of this lower bound. The [period calculation](campaign61_orbit_arithmetic.md) gives the precise cubic and sextic extensions over the character field. The [integral readback](campaign61_orbit_lattice.md) compares the Euclidean measurement pairing and the actual cup product, and tests which integer classes can be pulled back through the cubic correspondence. [Triangle probes](campaign61_orbit_triangles.md) return the distinction between termwise and joint tests to the edit controller.

## Why the raw coefficients are the right ones

Work on $X=V(F)\subset\mathbb P^5$ with $F=\sum_{i=0}^5 x_i^{33}$, the hyperplane polarization, $S=\mathbb C[x_0,\dots,x_5]$, $R=S/(x_i^{32})_{0\le i<6}$. The target $\alpha$ in [the marked basis](campaign61_orbit_arithmetic.md#what-is-measured) has Jacobian polynomial
\[
 P=\sum_{t\in U} c_t x^{v(t)-\mathbf1}\in R_{93},\quad
 U=(\mathbb Z/33)^\times,\quad v(t)=t(19,7,13,10,28,22)\bmod33 .
\]
Each summand lies in its own one-dimensional character of type $(2,2)$. This follows from the [Griffiths residue basis and pole filtration](https://arxiv.org/pdf/1803.08068#page=9) and the uniqueness in the Jacobian box of a given nonzero character monomial. The sum of the six positive entries is 99 for every label.

Consider a section represented by a homogeneous equation $f$ of degree $k\le33$ defining a proper nonempty divisor. A supported class continues as type $(2,2)$ over the smooth locus of $F+fg$, $g\in S_{33-k}$. Only the [fixed-support inclusion](campaign61_invariant.md#support-is-the-fixed-part) is needed here. Write $R_j(h)=\operatorname{Res}(h\Omega/F^j)$. Differentiating the pairing with moving $R_2(h)$ gives vanishing of the pairings with $R_3(hfg)$ for all $h\in S_{60}$. Products $hg$ span $S_{93-k}$.

**The raw complementary pairing is constant.** Only complementary pairs can contribute by diagonal symmetry. For a degree-93 exponent $b$ with $0\le b_i\le31$, its complement is $31\mathbf1-b$. Compare $b$ with a neighbor $b'$ obtained by moving a single unit between coordinates within that box. The two monomials share a divisor $h$ of degree 60, since their gcd has degree 92. Write $hg=x^b$ and $\ell=x^{31\mathbf1-b}$. Differentiate the identically zero Hodge pairing of the moving $R_2(h),R_3(\ell)$ in the full degree-33 direction $g$. Flatness of cup product gives
\[
     2\langle R_3(hg),R_3(\ell)\rangle
       = -3\langle R_2(h),R_4(g\ell)\rangle .
\]
The right side is the same at the neighboring choice of monomials because $g\ell=x^{31\mathbf1}/h$. To connect any pair of exponent vectors in this box, move a unit from a coordinate above its target to one below it until all agree. Complementary pairings thus share one constant, nonzero by nondegeneracy and character duality. A degree-93 numerator outside the box cannot have the complementary character since this would require an additional 33 units.

The first-order test is therefore exactly $Pf=0$ in $R$. In fact it tests the coefficients of $Pf$ against all monomials of degree $93-k$ to reach the socle $x^{31\mathbf1}$. These are coordinate tests for every monomial surviving in $R_{93+k}$. No $t$-dependent factor is being suppressed.

## The exhaustive test

For $f=\sum u_b x^b$, use shifted row $z=b+v(t)$. A surviving row has all entries at most 32 and requires
\[
                \sum_{b+v(t)=z} u_b c_t=0.
\]
Every coefficient $c_t$ is nonzero for the marked rational input, by the [Fourier inversion](campaign61_orbit_arithmetic.md#what-is-measured). A complex pure character would give a different minimum degree for a first-order annihilator, namely $\min_i(33-v_i(t))$. This is five for $t=1$, and ranges over $1,2,5,7$ on the orbit. These are local prices only.

The [enumerator](sixtyone/orbit.py) generates every degree-$k$ column by five cuts in $k+5$ positions. Remove the multiples of $x_5^{22}$ to a separate list. Each is invisible since $v_5(t)$ is either 11 or 22. For each of twenty labels test all remaining monomials. Store every surviving shifted row using six base-33 digits, **including** the singletons. Set aside further columns having no row. A singleton forces its column coefficient to vanish. Delete such columns simultaneously, recompute the remaining row sizes and repeat to stability. The collected count below starts with the columns touching a collision. Those touching only singleton rows are also tested and vanish in the first deletion. This reconstructs the [initial check](lxi_hodge/followup.md#52-one-rational-class--a-lower-bound-of-29) from the full monomial domain.

| Degree | Collision rows | Collected | One round | Stable columns | Two-column blocks | Three-column blocks | Extra invisible terms |
|---:|---:|---:|---:|---:|---:|---:|---:|
|28|17,430|9,240|110|0|0|0|0|
|29|27,900|15,585|340|15|0|5|0|
|30|42,685|25,140|920|90|0|30|0|
|31|62,870|39,060|2,220|340|5|110|0|
|32|89,550|58,730|4,890|1,030|35|320|15|
|33|123,780|85,720|9,975|2,680|140|800|95|

Partition the stable columns by $b-7b_0v(1)\bmod33$, using $7\cdot19\equiv1$. Equality of one row forces the same part since $b-b'$ is a multiple of $v(1)$ mod 33. The check independently regenerates all products within each block by tuple arithmetic. For degrees 29–33 exactly $5,30,105,280,630$ blocks are translations of one of the five degree-29 blocks. The inherited triples suffice only through degree 30.

For each block enumerate full-column square minors. A term with labels $t_1,\ldots,t_m$ has cost $\sum p(t_i)$, where $p$ tests the five nonzero squares mod 11. The [arithmetic proof](campaign61_orbit_arithmetic.md#the-valuation-rule) shows that unequal costs imply unequal field norms after removal of common factors. For a longer expansion a unique lightest permutation also suffices. Here are disjoint counts in that priority order. The first two columns after the degree use two-term determinants whose permutations differ in two or three positions, respectively.

| Degree | Parallel pair | Triangle | Unique lightest in a longer sum | Further arithmetic needed |
|---:|---:|---:|---:|---:|
|29|5|0|0|0|
|30|30|0|0|0|
|31|110|5|0|0|
|32|315|35|5|0|
|33|730|140|55|15|

For example the degree-29 triple in the note, multiplied by $x_1 x_2^2$, gives a degree-32 block. Using rows $(23,16,28)$, $(26,19,31)$ and $(29,0,1)$, where zero denotes a missing column, the four determinant terms have costs $2,3,2,0$. The pilot also obtained $1,2,2,3$ on another minor of this same block. Unequal field norms of several terms alone would not have justified either test.

At degree 33 the fifteen remaining blocks are rotations of exactly three. Their [normalized trace, ordinary trace and signed tie](campaign61_orbit_arithmetic.md#the-last-fifteen-degree-33-blocks) each prove a nonzero minor. All asserted eliminations are uniform in the nonzero rational Betti vector. In degree 33 the defining equation $F$ itself is in the invisible part. This is a calculation on polynomial representatives, before removing its span.

**A second enumeration at the limiting degree.** The [pair check](sixtyone/orbit_pairs.py) starts from two distinct characters at once. A collision at degree 33 lies above their coordinatewise maximum $m$, with slack $132-\sum m_i$. Enumerate the slack compositions and discard any entry above 32. For each column occurring, count all of its twenty possible products. If more survive than were collected, a singleton was present. Continue peeling, split by actual connectedness through shared rows, and test the two or six permutations directly by their cost. This [independent calculation](../artifacts/campaign61/orbit_pairs.json) reproduces the population, the sizes 140 and 800 for the two block sizes, and exactly the same fifteen blocks requiring the three special arguments.

## The first arithmetic failure, with and without the marking

Write a row $A17+B10$ for $A c_{17}+B c_{10}$. At degree 29 take the three columns of [the original note](lxi_hodge/followup.md#52-one-rational-class--a-lower-bound-of-29),
\[
 (0,2,8,0,8,11),\qquad (1,18,0,4,6,0),\qquad (4,0,9,16,0,0).
\]
Their eight rows are
\[
\begin{array}{ll}
 A17+B10,& A23+B16+C28,\\
 A26+B19+C31,& A29+C1,\\
 A32+B25+C4,& B2+C14,\\
 B5+C17,& B29+C8.
\end{array}
\]
With $c_t=1$ except $c_1=-1$, $c_{16}=c_{19}=c_{25}=2$, the vector $(1,-1,1)$ works. These are rational **polynomial** coefficients. For a nonzero solution with genuine Betti input one needs $c_2 c_{17}=c_5 c_{14}$. Otherwise the two rows kill $B,C$ and then $A$. Here all four labels are two mod three. The common factors cancel and the ratio of the two products has norm $3^{-20}$ by [the period computation](campaign61_orbit_arithmetic.md#both-triplications-and-the-eleventh-multiplication). Equality is impossible. In particular this verifies the proposed improvement from 29 to 30 before continuing to the higher degrees.

The left shift of the first five coordinates takes $v(t)$ to $v(16t)$. The same shift on column exponents transports the three columns and all the row equations. It keeps $p(t)$ and the last residue fixed but need not leave $\sigma_t(u)$ fixed. The free witness works on each transported triple when moved with it and fails on all four other triples when held fixed. This is a distinction between the law and one marked vector.

Use the cubic row matrix $M$ with monomials $y_i^2 y_{i+1}$ on five cyclic positions and $y_5^3$ last. Its first five columns shift by the same permutation and the sixth stays fixed. The checked product $aM/33=(2,1,1,1,2,2)$ picks $y_0y_4y_5$ after subtracting one. The five rotations give the pairs $04,34,23,12,01$ together with 5. This comparison checks the cyclic covariance on both sides. A collision column and a cubic monomial are different objects. The [graph calculation](campaign61_orbit_lattice.md#index-one-on-the-cubic-independently-of-any-scroll-formula) supplies the map for the class itself.

## From equations to the section bound

In the polynomial ring, the first-order kernel for every nonzero rational target is exactly the **common monomial kernel** through degree 33. Outside $x_5^{22}S_{k-22}$ there is nothing through 31, then the fifteen terms at 32 and 95 at 33. For degrees below the enumeration, multiplication by a power of $x_0$ up to degree 28 preserves the test and the exponent of $x_5$. Every equation consisting only of the repeated part fails to be a minimum supporting section, since dropping one $x_5$ preserves its zero set.

At degree 32 write $f=x_5^{22}q_{10}+\sum_{b\in L}u_bx^b$. The fifteen exponents in $L$ are rotations of
\[
 (32,0,0,0,0,0),\quad (29,1,0,0,2,0),\quad (28,2,0,0,2,0).
\]
Keep even the first polynomial, though it vanishes in $R$. At order two the differentiated pole-two tests and polarization span numerators $x^h f^2$ of pole four, $|h|=62$. Character and degree require an exponent $32\mathbf1-v(t)+33e_j$. [One step of pole reduction](campaign61_meridian_higher.md#one-pole-convention-for-all-the-tests) yields the common pairing factor times $(33-v_j(t))/99$. Thus the full equation is
\[
 \sum_{t,j} c_t(33-v_j(t))
     [x^{32\mathbf1-v(t)+33e_j-h}]f^2=0.
\]
Use the seed labels $t=7,2,2$ respectively and $j=0$. Set $h=32\mathbf1-v(t)+33e_j-2b$. The three choices are $(0,16,7,28,1,10)$, $(2,16,6,12,5,21)$ and $(4,14,6,12,5,21)$. Rotate the label, column and largest coordinate together. For each of these fifteen rows the [check](sixtyone/orbit.py) loops over all 120 character-coordinate choices **in the same sum**. For a nonnegative queried exponent $e$ it checks $e_5<44$ and, for each $a\in L$ with $e-a\ge0$, that $(e-a)_5<22$. These checks exclude $q^2$ and mixed terms without assuming $q=0$. It then tests all ordered pairs from $L$. Only the designated $(b,b,t,j)$ remains, so $u_b=0$. The predicted extra mixed obstruction at this stage did not occur.

At degree 33 the [higher test](campaign61_meridian_higher.md) starts with exactly the 95 terms and $x_5^{22}q_{11}$ proved here. Successive orders leave just diagonal equations. A proper diagonal section can pass every Taylor test. To see the failure globally, group equal coefficients into blocks. A meridian about a nonzero block's coefficient zero rotates that block. Every unit character would have to sum to zero on it, and then also on the complementary block if needed. Since all entries of $a$ are one mod three, a proper such block would have size three. No three **distinct positions** have sum zero mod 33. Thus a nontrivial block meridian moves the class. The scalar multiples of $F$ give no proper section. This completes the stated lower bound of 34, using both the arithmetic and the global test. The analogue with $k>33$ lacks a multiplier family of this form.

## New connections and reverse tests

**Fourier readings and Gamma normalization.** All pole orders here are the same. The degree-29 false positive and genuine Betti input also have identical nonzero character labels. The cost difference appears in the residues. [Gauss multiplication and reflection](campaign61_orbit_arithmetic.md#both-triplications-and-the-eleventh-multiplication) turn their relative normalization into a two-valued arithmetic observation. This makes the Fox-H distinction between order and leading coefficient operational in a support search. In reverse, the [absolute cup scalar](campaign61_orbit_lattice.md#measurement-projection-and-cup-product-give-different-lattices) predicts the complementary normalization of the [independently integrated scroll](campaign61_scroll_period.md). Agreement of the two twenty-coordinate tables plus their signed cross-pairings tests much more than matching the two pole orders.

**Chronology and arithmetic.** Store a sufficient response to a later inquiry about the three binary rows, or instead buy a sufficient set of scalar probes. The [triangle experiment](campaign61_orbit_triangles.md) needs three storage bits in either of two receivers. One needs five binary probes and the other only three. On all six actual edit tables a single well-timed measurement restores the slope erased by taking line sums. Guessing a family of compatible edges before specifying the legal coefficient field can therefore produce an incorrect search result.

**Incidence and integral generation.** The thirty-three Pham readings have the incidence constraints of a complete bipartite graph. Any spanning-tree complement gives an integral receiver. The Euclidean projection has denominator 33, the actual cup projection has exponent $11\cdot33^4$, and the primitive graph pullback from the correct cubic lattice has index one. These are different operations on specified lattices. The reader in [the integral chapter](campaign61_orbit_lattice.md) computes the whole inverse using signed representatives of two families. On the [transported cubic](campaign61_orbit_symmetry.md), 80 shift orbits can repair an index by adding one class although no sequence of the specified replacements can produce a unit cyclic generator. For the two actual families the [opposite-family repair](campaign61_orbit_symmetry.md#sharp-phase-calendars-and-the-price-of-disclosure) produces reciprocal disjoint Steiner systems on eleven phases. Their inclusion-exclusion counts predict one extra purchase precisely when the family is disclosed late and the number of lost extra readings is one modulo six. This returns a geometric prediction to timing, and a timing obstruction to the original marked geometry. None of the exponents here is a wire dimension without a specified tensor conversion and a decoder on its original sites.

**Next tests.** Above 33 require a genuine global support map, beginning with the explicit invariant candidates in the [section construction](campaign61_scroll_support.md). On actual scrolls, distinguish a new irreducible surface from a signed difference with the same marked class by checking the equations, degree and boundary. On the ternary repair stock, allow the adversary also to erase positions of the original family. Compare two calendars which agree on the quotient but differ on a rectangle of the original board. Return this comparison to the [vulnerable Catalan stock](campaign61_horizons_integral.md#the-full-signed-catalan-stocks-reverse-the-field-comparison) using signed purchases before reduction.

## Reproducing the finite work

The [six panels](sixtyone/orbit.py) have deterministic JSON receipts. From the repository root with NumPy and SymPy available, write them to a fresh directory. The third panel uses the [two normalized scrolls](../artifacts/campaign61/scroll_normal.json), the fourth also uses their [chart labels](../artifacts/campaign61/scroll_chart.json), and the last uses the [earlier six tables](../artifacts/campaign60/observations_controller.json). These are explicit checked-in inputs. Later panels read the in-repository earlier receipts, so compare each before continuing.

```bash
out=$(mktemp -d)
for panel in orbit orbit_pairs orbit_lattice orbit_symmetry orbit_repairs orbit_triangles
do
    python -B -m "composition.sixtyone.$panel" --out "$out/$panel.json" || exit 1
    cmp "$out/$panel.json" "artifacts/campaign61/$panel.json" || exit 1
done
python -B -m unittest test_composition61_orbit
```

All six panels matched in two fresh runs. The [nine control tests](../test_composition61_orbit.py) passed twice. The mathematical arguments and the program checks are separate. No formal proof assistant was used.

## Research omissions and constraints

### Policy restrictions

None arose in this investigation.

### Interrupted investigations

The earlier campaign pause ended before executing this extension. No computation in this group was left interrupted.

### Mathematical obstacles

The first-order kernel and the section exclusion through 33 apply to the specified twenty-character rational target. No equality with the minimum degree for a common support, upper attainment of 34 or section-degree bound for arbitrary complex coefficients follows. Higher section degrees require a new support test. One complex character's local price is not the price of a divisor. The integral production theorem concerns the saturated exceptional summand. It gives no claim about the full Fermat lattice, an integral splitting into summands or a preferred irreducible representative over its smallest possible field.

### Technical limitations

The coefficient laws and transfers use explicit calculations over characteristic zero and reductions at the stated primes. The bounded census stops at normalized square four. The hidden-family erasure theorem assumes the initial family remains intact. Its first draft misread the seven-purchase calendar after one loss as requiring eight. The exact prefix checks exposed this and the final inclusion-exclusion proof gives seven. The attempted inference of all 55 failing phase pairs failed because the old lattice moves under rotation. Direct membership on all rotations gives 22 pairs. Neither error enters the final tables.

### Scope deviations

The degree-29 obstruction was supplied for verification. The arithmetic exclusion extends through 33. The [companion calculation](campaign61_meridian_higher.md) supplies the higher tests in that degree. The integral lattice, actual signed generator, involution and supplementary schedules extend the first-order assignment after the period forecast. We used the supplied and reconstructed examples throughout. This was an informed investigation and carries no priority claim. The auxiliary overlap calculation concerns the graph of weighted rows only. A geometric restriction complex or a larger class of allowed surface moves would require additional maps.
