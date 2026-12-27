# Separating a change in marks from a change in the measurement

[Plan](campaign55_plan.md) · [Frozen windows](fiftyfive/ulam_plan.md) · [Rank at all sizes](campaign55_ulamrank.md) · [Pilot](campaign55_ulam.md#moving-one-site-has-three-separate-effects)

A bounded two-step move can make pair counts determine the whole observed prime table while leaving the limiting wave matrix singular. A macroscopic move by a multiple of six can leave exactly the same **allowed** table entries while repairing the limiting rank. These outcomes occur in the same experiment. The distinction between rational and integral reconstruction adds a third control.

## Change the instrument first

Start with the unshifted prime histogram on the first $2k$ groups of each ring $r=3k$ in radii $2048$–$2303$. Keep the 1,689 records of weight three in their original slots. On this fixed population read all fifteen pair counts and the six shortcut affine offset totals. The [pilot lattice](campaign55_interactions.md) has two unknown integer coordinates. The new panel recomputes them from the nullspace, using unions of 024 and 013 as coordinates. In the pilot notation the changes are $A$ and $-Z$. Both unit changes preserve nonnegativity on the measured table, so either omitted union can matter.

| Reading | On the table | Change with first coordinate | Change with second |
|---|---:|---:|---:|
| Hit 024 | 1,654 | 1 | 0 |
| Hit 013 | 1,584 | 0 | 1 |
| Sum of products at 0,1,2,3,4,5 | 16,463 | −1 | −4 |
| Sum of products at 0,1,2,3,4,6 | 19,028 | −2 | −4 |

Two new rows are a sharp minimum for linear separation of the two-dimensional uncertainty. The product pair costs a division by four on this difference lattice. The union pair gives integral coordinates **on the kernel**. To read every population by integer linear combinations, without first obtaining any representative of its fibre, can cost more.

## Change the marks on disjoint addresses

Start $1\le j\le 2k$ gives label $(6k-1)^2+j+c-1$ and offsets $4ki+\delta 1_{i=5}$. All six intervals are disjoint, including at the most inward move. Compare each $k\bmod3$ separately. For any triple to occur, its three offsets have to miss at least one residue modulo three. If the class sizes are $a,b,d$, exactly $20-abd$ triples are allowed by this condition. The step and all moves are even. Changing the centre from 1 to 2 merely replaces one all-even record at the boundary, as verified by equality of the complete weight-three tables.

| $\delta$ | Entries at $3\nmid k$ | Counts in window 1 by $k\bmod3$ | Counts in window 2 by $k\bmod3$ |
|---|---:|---|---|
| 0 | 12 | 911, 401, 377 | 1170, 533, 492 |
| $-6$ | 12 | 851, 387, 379 | 1142, 518, 525 |
| $-6\lfloor k/3\rfloor$ | 12 | 878, 405, 395 | 1125, 532, 526 |
| $-2$ | 14 | 720, 424, 402 | 897, 590, 562 |
| $-4$ | 14 | 677, 449, 437 | 884, 582, 582 |
| $-2k$ | 14 | 878, 466, 453 | 1125, 602, 578 |

**Every allowed entry occurs** separately in each of these 36 cases. At $3\mid k$ all twenty entries occur, so pooling the three residues loses the short support promise. The census gives no assertion about every individual radius.

### How many extra readings?

Use either products at the binary addresses $1_T$ for a possible triple $T$, or unions of its complementary slots. These are row vectors $e_T$ and $\mathbf1-e_T$ respectively on the restricted table. No extra total-mass row is supplied. Numbers in the table are minima for either family separately. They are also minima if the two families may be mixed.

| Supplied | Entries | Existing nonunit Smith entries | Extra for uniqueness | Extra for integer linear recovery |
|---|---:|---|---:|---:|
| Pairs | 12 | 2, 2 | 1 | 3 |
| Pairs | 14 | 2, 2, 2, 2, 6 | 0 | 5 |
| Pairs | 20 | 2, 2, 2, 2, 6 | 5 | 10 |
| Pairs and offsets | 12 | none | 1 | 1 |
| Pairs and offsets | 14 | none | 0 | 0 |
| Pairs and offsets | 20 | 32, 32, 96 | 2 | 5 |

For example the fourteen-entry pair matrix is injective and still needs five added scalar rows for an integer linear decoder. The lower bounds are dimension deficits over $\mathbb Q$ and modulo two. For attainability the panel selects the first triple increasing rational rank or the number of unit Smith entries at each step. Each reported list reaches the bound. Smith decomposition supplies a left multiplier, verified by multiplying back to $dI$ where $d$ is the largest final invariant factor. This is an existence check for these particular menus. No general optimality of the greedy rule is used. See [the certificate](../artifacts/campaign55/ulamshift.json) for the actual lists, indexed from zero in lexicographic order of triples. The independent test reconstructs each product or union and checks the lower bounds directly over finite fields.

## Change the geometry without any prime marks

Take the first odd starting label $n_0=(6k-1)^2+2$ at the first qualifying radius per band. On the full twenty-entry space with pair counts specified, use the five noncrossing matching coordinates. Order their edges from smaller to larger endpoint. A product of wave differences at the ends of the three edges has a common row phase. Drop it to obtain real entries
\[
 W_{\gamma M}=\prod_{(i,j)\in M}2\sin\left(\frac{\gamma}{2}\log(n_i/n_j)\right).
\]
Use the first five frequencies in each [registered panel](../artifacts/campaign55/ulamfreq.json). Here are spectral condition numbers for the true ordinates at 74 decimal working digits.

| $\delta$ | Fixed at 2049 | Fixed at 3072 | Scaled at 2049 | Scaled at 3072 |
|---|---:|---:|---:|---:|
| 0 | $3.40\cdot10^{28}$ | $1.30\cdot10^{30}$ | $1.23\cdot10^9$ | $2.28\cdot10^9$ |
| $-6$ | $1.60\cdot10^{28}$ | $6.14\cdot10^{29}$ | $5.60\cdot10^8$ | $1.04\cdot10^9$ |
| $-6\lfloor k/3\rfloor$ | $2.52\cdot10^{26}$ | $6.44\cdot10^{27}$ | $9.96\cdot10^6$ | $1.26\cdot10^7$ |
| $-2$ | $2.48\cdot10^{28}$ | $9.48\cdot10^{29}$ | $8.78\cdot10^8$ | $1.63\cdot10^9$ |
| $-4$ | $1.95\cdot10^{28}$ | $7.45\cdot10^{29}$ | $6.84\cdot10^8$ | $1.27\cdot10^9$ |
| $-2k$ | $2.52\cdot10^{26}$ | $6.44\cdot10^{27}$ | $9.98\cdot10^6$ | $1.26\cdot10^7$ |

All four decoy panels share the large gain on the two macroscopic shifts. Even then the condition numbers can be in the millions. The particular scaled frequencies here have much poorer absolute conditioning than the [pilot's more widely spaced phases](campaign55_waves.md). This comparison tests inversion of an arbitrary table. Predicting actual marks is a separate [field experiment](campaign55_ulamfields.md).

### Exact exponents

Let $\epsilon=4k/n_0$, $x_i=\log(n_i/n_0)/\epsilon$. For fixed $\delta$,
\[
 x_i=i+k^{-1}(\delta\,1_{i=5}/4-i^2/18)+O(k^{-2}).
\]
The two macroscopic shifts tend to $x=(0,1,2,3,4,9/2)$. At uniform spacing the columns for $01|25|34$ and $03|12|45$ agree at every frequency. Replace the latter by its difference with the former. This fixed column operation changes condition numbers by bounded factors.

**Scaled regime.** Suppose $\gamma_j\epsilon\to\pi j/12$ for $j=1,\ldots,5$, the nominal limit when the ratio of the reference radius to the test radius tends to one and the relative ordinate error vanishes. For fixed moves the difference column is $O(1/k)$. After multiplying it by $k$ the limiting determinant is nonzero for every tested fixed displacement. Hence the condition number grows as $\Theta(k)$. For the two macroscopic moves the unmodified matrix has a nonsingular limit and the condition number stays bounded. These statements require only the specified frequency limits.

Here is a short exact determinant check. Write $z=e^{i\pi/24}$ and use products of differences of $z^{2ij}$ at uniform sites, or $z^{9j}$ for the final half-moved site. In the difference column differentiate each factor through the site perturbations by replacing one power by $j(9\delta\,1_{i=5}-2i^2)z^{2ij}$ in turn, then summing. The omitted scalar $i_{\mathbb C}\pi/(12\cdot36)$ is nonzero. Since the uniform difference vanishes identically in frequency, drift of the frequencies adds no term to this derivative. Reduce the polynomial determinant at $z=25$ modulo 97, a primitive 48th root. The values for $\delta=0,-2,-4,-6$ and the half-move are $7,16,25,34,7$. A zero complex value would force divisibility by the 48th cyclotomic polynomial, contradicting the nonzero reduction.

**Fixed regime.** For five distinct fixed positive frequencies the corresponding rates are $\Theta(k^9)$ and $\Theta(k^8)$. Expand the real rows by powers $(\gamma\epsilon)^{3+2q}$. Omitting the row sign $(-1)^q$, the coefficients are
\[
 F_{q,M}(x)=\sum_{\sum t_e=q}\prod_{e=(i,j)\in M}
 \frac{(x_i-x_j)^{2t_e+1}}{2^{2t_e}(2t_e+1)!}.
\]
Take $q=0,\ldots,4$. For fixed shifts replace the difference column by its derivative in the direction in the expansion of $x_i$ above. The resulting determinant is $(3\delta-16)/30240$, and the first four rows with the replaced column omitted have determinant 1. For the half-move the ordinary determinant and minor are $-429/33554432$ and $9009/65536$. Direct rational sums give these certificates. For the ordinary five-row determinant the lowest powers contribute $\epsilon^{35}$ times the Vandermonde in $\gamma_j^2$, the product of $\gamma_j^3$, and the moment determinant. Fixed shifts have one further factor $1/k$. All higher moment choices carry at least two more powers of $\epsilon$. The largest four-row minor has order $\epsilon^{24}$ by the same expansion and the exhibited minors. Since the largest singular value has order $\epsilon^3$, division by the smallest singular value gives the claimed rates. In particular no integral fixed shift could cancel that first-order determinant.

[Implementation](fiftyfive/ulamshift.py) · [Tests](../test_composition55_ulamshift.py) · [Evidence](../artifacts/campaign55/ulamshift.json). A useful next test is to choose a scaled phase grid by a worst-case condition bound **before** selecting ordinates, then ask whether poor angular resolution had any role in the mark-prediction failures. The result above already rules out identifying analytic rank with prime support.
