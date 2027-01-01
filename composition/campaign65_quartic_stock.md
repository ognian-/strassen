# What survives on the integral Betti lattice

[LXIV stocks and charge formulas](campaign64_quartic_stock.md) · [Prediction](campaign65_quartic_forecast.md) · [Lattice check](sixtyfive/quartic_stock.py) · [All repairs](../artifacts/campaign65/quartic_stock.json)

A shortest one-loss cone installation has thirteen members. The following such installation has exactly **one** deletion with a surviving integral defect. It loses two independent binary directions. Of the 112 possible additional cones, 54 fix the problem even before we know which cone failed.

Use $ab_j$ for $x_a=\zeta_8 i^j x_b$ and list the purchases in order
$$
  01_0,\ 01_1,\ 01_2,\ 02_0,\ 03_0,\ 04_0,\ 05_0,\ 12_0,\ 13_0,\
                    23_0,\ 14_1,\ 15_2,\ 45_2 .
$$
Charge the integral Betti lattice of Hodge vectors modulo the ambient class $H=h^3$. Each cone supplies the actual contained planes completed from its pair and three free pairs, as in [the Pham calculation](campaign64_quartic_stock.md#charges-and-the-index-proof). The individual lattice was already proved saturated, so allowing the entire integral lattice of its support makes no change. We may equivalently include $H$ among the corrections.

## Every one of the thirteen losses

| Loss | Rank modulo two | After taking integral halves | Integral quotient |
|---|---:|---:|---|
| $23_0$ | 1105 | 1107 | $(\mathbf Z/2)^2$ |
| Every other single loss | 1107 | 1107 | zero |

Here is the arithmetic verification. Over odd places the [Fourier comparison](campaign64_quartic_stock.md#why-there-are-no-other-factors) reduces each cone to the three-term rows on every complementary outside assignment. The [Gaussian change of scale](campaign63_quartic_phase.md#descending-the-coefficients-without-descending-the-hyperplanes) makes those rows $(1,i^{j+1},i^{2j+1})$ in the order $+,0,-$ at the first site. On this integral Gaussian matrix we compute an echelon basis of its **row module** by Euclidean elimination. Divide by the pivot rounding real and imaginary parts to nearest integers. When the leading remainder is nonzero it has strictly smaller norm, so exchange it with the pivot and continue on the former pivot. Subtractions and exchanges preserve the module. Each of the thirteen matrices has 1107 pivots, each norm a power of two. This proves full odd rank over every field extension needed by the Fourier comparison. The ledger records the binary logarithm of the product of those norms in its third column. These values belong to the auxiliary Gaussian coordinates.

At two we use the actual $3^7$ Pham charges. The parity rank of the plane columns and the rank after taking halves of the parity dependencies are computed as in the [earlier integral proof](campaign64_quartic_stock.md#charges-and-the-index-proof). A shared tree of omissions reuses a basis only for purchases present on every branch below it. The displayed ranks prove the exact indices. The same answer holds on passing to primitive inputs and outputs, since the graph on remaining cones linking disjoint site pairs is connected after every single loss. For example $04$ and $05$ link to $12,13$, $14$ links to $02,03$, $15$ also links to $02,03$, and $45$ links to all of $01,02,03,12,13$. If $45$ is lost, $23$ links $01,04,05,14,15$ and the remaining cross links connect the rest. If $23$ is lost, $45$ and the listed links suffice. Each disjoint link carries a common plane. This is the degree-adjustment argument of [LXIV](campaign64_quartic_stock.md#removing-the-ambient-direction-locally).

## One early purchase or two late bits

To compare *every* repair, retain the damaged installation without $23_0$. Extend its 1105 independent parity pivots by the two missing directions from $23_0$. On that triangular basis choose two functionals which read the two additional pivots individually and kill the others, using back substitution on the actual Pham coordinates. Evaluation on each candidate plane gives two bits.

| Dimension added in the parity quotient | Number of cones | Example |
|---:|---:|---|
| 0 | 35 | $01_3$ |
| 1 | 23 | $02_2$ |
| 2 | 54 | $02_1$ |

The full table of all 112 choices is in the ledger. Since all other losses and erasure of the extra cone preserve a saturated subinstallation, any one of these 54 choices is sufficient as the only additional installation. There are 53 if repeating the old $23_0$ is forbidden. This proves the exact supplemental price one for the fixed list. Equivalently, if the user may retain an external representative in the quotient and the loss is disclosed, four coset labels are necessary and sufficient on arbitrary target vectors after the exceptional damage. A late label selects a correction in a larger lattice. It does not generate a missing integral vector from the surviving cones.

The pair $02$ shows all three outcomes at fixed incidence, changing only the phase. This gives a reverse test for proposals to compress supported measurements to unsigned underlying pairs. The decision to accept an integral repair cannot be made from that compression, even with full rational recovery guaranteed in advance.
## The actual Betti cost of the 28 and 56 triple stocks

A different effect appears for the two [minimal finite field stocks](campaign64_quartic_stock.md#the-one-pair-sector-forces-every-minimizer). Here an equation supplies **all integral Betti vectors modulo $H$ in its rational support**, allowing integral vectors already there after saturating a local presentation. This is a question about the lattice in the supported subspace. We do not assume that dividing an external plane sum in cohomology gives a divided cycle on the chosen hyperplane.

At two the result for each stock is exactly one missing binary direction. One extra hyperplane of the same kind suffices, even without adjoining any coefficients.

| Stock | Rational target rank | Parity rank | After adjoining integral halves | One same-field addition | After the old five-cycle of cones | After its sixth cone |
|---|---:|---:|---:|---|---:|---:|
| Real list |910|909|910| $x_0-x_1+x_2$ |1099|1107|
| Gaussian list |1036|1035|1036| $x_0+i x_1+x_5$ |1107|1107|

The last two columns start from the **original** list, without the indicated extra triple. The supplement is the [five-cycle](campaign63_quartic_field.md#five-further-purchases-when-i-is-present) $01_0,12_0,23_0,34_0,04_3$ followed by $01_1$. Thus for Betti saturation at two the extra-cone prices to 1107 from the two fixed lists remain six and five, by the earlier rational lower bounds. Each extension to the entire field span at the original price was optimal rationally. The new comparison reveals a common loss invisible in the old characteristic-zero measurement.

### Converting each triple to Pham charges

Here is a construction with a small integral check. Use a triple on ordered sites $i,j,k$, first with all three coefficients one. Pick an outside site $l$ and match the other four outside sites in any of the three ways, choosing phases $0,1,2$ there. For each of the three cyclic orders of $(i,j,k)$ take the product of two pair sums on the first four indicated sites, retaining the two matching factors on the remaining four.

* On $ij$ use the sum of phases $0,-1$.
* On $kl$ use the sum of phases $0,2$.

Use the signed pair charges of [LXIV](campaign64_quartic_stock.md#charges-and-the-index-proof), with the differences oriented in the order written. Reversing the ordered pair requires a change of phase to $-t-1$ and negation of the charge. The product of four signed charges is a plane charge up to its overall sign, which can be chosen for each summand.

In the Fourier coordinates of the odd-prime comparison extended to characteristic zero, the oriented pair vector has entries $\lambda^a$ for $a=1,2,3$ with $\lambda=\zeta_8 i^t$ and the partner at $4-a$. Here the **initial factor $\lambda$ must be retained**. A row-by-row rescaling could change the sum. The two displayed sums are proportional to $(1,0,-1)$ and $(0,1,0)$ respectively. Their cyclic sum over the active triple is precisely the alternating tensor on the three symbols, with the outside site $l$ in the middle symbol. The omitted global Fourier normalization is a product of site units, constant across permutations of the three active symbols. Thus the charge vector belongs to the supported subspace of the Vandermonde triple. For coefficient phases $i^{r_i},i^{r_j},i^{r_k}$ replace each ordered pair phase $t$ by $t+r_{\rm first}-r_{\rm second}$, setting all outside shifts to zero. This supplies the prescribed powers in the alternating tensor. The same calculation works for every placement and phase.

There is an initial factor of two to remove in the integral lattice. In the shifted coordinates the first sum of masks is a difference of two delta masks on the odd differences of the two sites. The second sum is always $1$ or $-1$. Among the three oriented inner pairs, either zero or two have odd difference, because the number of edges crossing a cut in a triangle is even. Each charge is therefore divisible by two. By the saturated Pham embedding its half is integral modulo $H$. Compute its signs by taking the two contributions when they agree and zero when they disagree. This avoids any assumption that reduction of complex Fourier coordinates remains faithful at two.

For a fixed triple there are $5\cdot3\cdot9=135$ such half columns. The [producer](sixtyfive/quartic_triples.py) obtains local parity rank 45 and, after adjoining further integral halves of the local low-bit dependencies, rank **51**. This last number is the full rational dimension. Thus these local columns give the full two-adic lattice of the chosen supported subspace. Specifically, independence in the ambient parity space forces all 51 elementary divisors odd. To compute the next global parity obstruction, the original signed columns are kept modulo eight and the second halves modulo four. For bit planes $(x,y,z)$ and $(a,b,c)$, adding the two arrays contributes carry
$$
                   (y\cap b)\ \mathbin{\triangle}\
                        \big((x\cap a)\cap(y\mathbin{\triangle} b)\big)
$$
to the third bit, with $\triangle$ symmetric difference. This preserves the second bit of each new half. A separate elimination on the global dependencies now gives the two ranks in each row of the table. The first target-reaching extra equation in a small search on phase and permutation neighbors is recorded in the [triple ledger](../artifacts/campaign65/quartic_triples.json).
## The other primes do distinguish the two stocks

For odd primes we can return to the three nonzero Fourier frequencies on each site. The half columns on each active triple supply every balanced outside assignment, since an odd-length balanced outside word always has a middle letter. Use that site as $l$, then match the remaining four and resolve their phases by the three-point Vandermonde. All scalar factors, including $\sqrt2$, two and the Fourier denominators, are units after extending to include $\zeta_8$ away from two. Thus each local lattice is already full at every odd prime. More explicitly the local columns have independent rank 51 in the charge space modulo every odd prime, which precludes an extra odd divisor in their saturation. The outside assignments and all permitted phases of a triple consequently give the **exact** integral calculation at odd places by the usual three-symbol rows. Extension by roots of unity of order eight is étale there. Unit site scalings and the direct Fourier isomorphism on the balanced words permit index calculations as well as ranks. In detail the cone completion of planes spans all balanced words over this extension by varying four free phases independently, and all odd Fourier scalings are units. Hence the Betti lattice modulo $H$ occupies that whole coordinate module. Saturated field subspaces inherit the induced lattice.

Use the [odd-characteristic calculation](sixtyfive/quartic_odd.py) and [minor ledger](../artifacts/campaign65/quartic_odd.json). The three sectors have respectively one, two or three positive letters. Every row on a triple is a permutation sum with entries $\pm1,\pm i$ in the Gaussian case and just $\pm1$ in the real case. Eliminate a pivot whenever its Gaussian norm is a power of two, multiplying the other rows by that pivot before subtracting and canceling common rational powers of two. These steps preserve the full row module over $\mathbf Z[i,1/2]$. Small rows and low column incidence favor sparse pivots. The resulting counts are $(28,350,520)$ and $(56,420,548)$. Each third sector needs twelve more directions.

In that sector replace each remaining row by its ordinary real and imaginary integer coordinates, including its multiple by $i$. Use modular elimination only to select sets of 24 rows and 24 columns. Compute the resulting determinants by exact integer fraction-free elimination, with divisibility checked at each step. A zero in this ledger means the modular selector did not return 24 pivots. These determinants are exhibited minors, with no assumption that the first successful one has least absolute value. Their greatest common divisor has odd part
$$
             1\quad\text{for the Gaussian list},\qquad
             3969=3^4\cdot 7^2\quad\text{for the real list}.
$$
Thus the Gaussian list is saturated at every odd prime. For the real list ordinary integer rows were doubled into two independent identical blocks. Its odd index before doubling therefore divides $63$.
At **both three and seven** the real six-letter sector has rank 531 instead of 532. Moreover after adjoining all integral thirds available at the first step, its rank at three is still 531. See the [packed checks](sixtyfive/quartic_places.py) and [exceptional-prime ledger](../artifacts/campaign65/quartic_places.json). Thus the one lost direction at three has elementary divisor valuation at least two. Together with the minor bound, the two valuations are exactly two at three and one at seven.

Here are details on the lifting test. Work in base 32 per entry. After adding two residues modulo $m$ for $m=3,7,9$, adding $16-m$ to the sum sets its digit's 16 bit precisely at sums of at least $m$. No digit overflows. Subtract $m$ there from the original sum. Modulo nine choose the highest entry which is a unit modulo three by testing the four binary planes of each digit. The nonzero nonunits are precisely three and six. Eliminate by the corresponding unit pivots until a new leading unit is obtained or all entries are multiples of three. Reducing the resulting pivots modulo three gives independent rows, and the remaining dependent rows have been produced by invertible operations. Divide the latter digits by three and add them to the original span modulo three. This gives exactly the reduction of the lattice after adjoining every available third, just as on the two-bit calculation. Each step represents elimination on the full integer module localized at three to the precision needed for this test.

An [independent witness](../test_composition65_quartic.py) makes the odd loss visible without matrix reduction. The function **test_integral_loss** records a single 560-entry vector modulo 63 in lexicographic six-letter word order. Each character names a residue by its position in the stated alphabet. Evaluate on all alternating rows of the 28 triples separately for each outside assignment. Every answer is zero. On the additional real triple $x_0-x_1+x_2$ the values generate all of $\mathbf Z/63$. Thus the index must contain the entire predicted odd factor. One measurement distinguishes every coset of this part of the quotient. To obtain the certificate, fix one word per zero set to remove the constant freedom, solve the two remaining one-dimensional null problems at three and seven, lift the former to nine and combine. The independent verification uses only its final integer entries.

Combining the three primes gives the **exact integral Betti quotient inside the saturated field span**
$$
     \boxed{\quad\mathbf Z/126\quad\text{for the real list},\qquad
                   \mathbf Z/2\quad\text{for the Gaussian list}.\quad}
$$
In each case this applies to the specific previously published shortest rational list. We have not optimized the integral quotient over all lists of that size. The single real addition $x_0-x_1+x_2$ raises **both** exceptional odd ranks to 532, while the same addition already restored parity. The single Gaussian addition restores its entire quotient as well. Thus **one** further purchase is the sharp supplemental price for each at all primes simultaneously. With an external coset representative chosen after the target, the real list would instead require 126 possible labels, the Gaussian list two. Merely knowing the rational dimensions would not predict either number.

Finally the five- and six-cone supplements in the table give integral saturation of **all** 1107. Away from the two exceptional primes the [odd-cycle and toggle arguments](campaign63_quartic_field.md#five-further-purchases-when-i-is-present) apply unchanged to the two full field spans. They need only that two and the eighth roots are units with the prescribed orders. At three and seven on the real list, examine the two $01$ phases. In a dual annihilator, the sector with two positive letters already has values constant at fixed zero sets. This follows from full rank 350 and the 70 independent constant families. For six-letter words with opposite signs at $01$ and a fixed outside zero set, subtract the cone equations between two outside sign assignments. The common middle term in the four-letter sector cancels. The two remaining equations have coefficients $(1,\lambda^2)$ and $(1,-\lambda^2)$ on the two differences. Hence at each of the two orders on $01$ all outside assignments with that zero set have the same value. Adjoining precisely those differences to the original triple rows gives rank 532 at both primes by the last entry in the ledger. Thus every annihilator already satisfies all the full real field constraints. Apply the toggle and odd-cycle proof to finish. This last step checks the originally proposed extra cones without silently buying the extra triple first.
