# The price of realizing a whole field and the actual Betti cost of a phase

[Study](campaign64_quartic.md) · [Prediction](campaign64_quartic_forecast.md) · [Producer](sixtyfour/quartic.py) · [Ledger](../artifacts/campaign64/quartic.json)

Throughout $k$ is a subfield of $\mathbf C$. A stock is a finite list of hyperplanes with equations over $k$, each supplying the whole supported rational Hodge subspace as in [LXIII](campaign63_quartic_field.md). The first question is how many hyperplanes actually give the entire reading allowed by this field. The second keeps the phases of the successful eleven and asks for the index of the actual integral supports.

| Constants | Full rank in the field | Least list attaining it | Least extra cones attaining 1107 from that list |
|---|---:|---:|---:|
| $i\notin k$ | 910 | **28** | 6 |
| $i\in k$, $\zeta_8\notin k$ | 1036 | **56** | 5 |
| $\zeta_8\in k$ | 1107 | **11** | 0 |

The middle price is higher precisely because the task includes more directions. The last column charges additional cones over the larger field, with the original full span required before the new purchase. The [odd-cycle tests](campaign63_quartic_field.md#five-further-purchases-when-i-is-present) apply to the finite lists since their spans agree with those of the corresponding entire fields.

## The one-pair sector forces every minimizer

Use the balanced words with $a$ plus signs, $a$ minus signs and $8-2a$ zeros. When the primitive eighth root is absent every contributing equation uses only [Vandermonde triples](campaign62_quartic_linear.md#why-these-operators-force-pairs-and-triples). In these variables a triple uses one symbol of each kind. An equation involving two triples contributes nothing in sector $a=1$. An equation on one triple contributes just one row in that sector, since all outside entries are zero.

If the field contains $i$, the entire reading has dimensions $56,420,560$ in sectors $1,2,3$ respectively, by resolving every available word. Otherwise the dimensions are $28,350,532$, since one constant per fixed set of zeros escapes. There is no reading in sectors 0 and 4. Thus every minimizer at prices 56 or 28 consists solely of single-triple hyperplanes, and their first-sector rows must be a basis. Merely dividing the total dimensions by 51 would have suggested much smaller prices.

The actual lists are the arrays **GAUSSIAN** and **REAL** in the [producer](sixtyfour/quartic.py). A code $abcuv$ means $x_a+i^u x_b+i^v x_c=0$ at the three distinct labelled sites, with fourth-root exponents read modulo four. The second list uses only even exponents. For each fixed assignment of the other five entries with the required charge, put the six signed coefficients
$$
      \operatorname{sgn}(\sigma)i^{u w_b+v w_c},
       \qquad (w_a,w_b,w_c)=\sigma(-1,0,1).
$$
The shift by one to return to polynomial exponents changes only a common nonzero factor. Reducing at $i=2$ modulo five and eliminating gives exactly the six ranks above. These are lower certificates by nonzero minors in characteristic zero, matching the independent upper bounds. The calculation stores residue digits in four bits. A sum of two digits is at most eight, so detecting a high bit after adding three tests for the required subtraction of five independently at each digit.

The first-sector condition by itself need not ensure later success. For discovery we tested a smaller necessary condition in sector three. On the six nonzero sites outside a prescribed pair of zeros, try arrays of the form $\sum_{j:w_j=+1}b_j$ independently for each such pair. The coefficients have five effective differences per pair since constants are already lost. In a real triple row the two permutations with zero at the same site enter with opposite signs. Their difference in this test depends only on the two other sites. For each of five possible outside zeros, all six assignments of the other four signs therefore give the same condition. This requires a square test of size 140 at price 28. It was used to find the list, then the entire 532-dimensional sector was verified.

## Integral supports of the eleven

Let $H=h^3$ and $\mathcal B$ be the lattice of integral Hodge classes in $H^6(X,\mathbf Z)$. Here we charge integral linear combinations of actual contained planes, together with $H$ for an ambient correction. Write $M$ for the sum so installed. The same answer holds if each instrument instead supplies every integral Hodge vector in its rational support, or if only primitive inputs and primitive contributions are used. The base-ten list **FIXED** is the [earlier one](campaign63_quartic_lists.md#reversing-the-search-at-eleven). The extra phases below are at $14$. The last column uses the earlier separate coordinate model solely for comparison.

| Phases | Initial parity rank modulo $H$ | After adjoining all integral halves | $\mathcal B/M$ | Earlier cyclotomic length |
|---|---:|---:|---|---:|
| 1 or 3 |1106|1107|$\mathbf Z/2$|664|
| 2 |1104|1107|$(\mathbf Z/2)^3$|728|
| 1 and 3 |1106|1107|$\mathbf Z/2$| |
| 1 and 2, or 2 and 3 |1107|1107|0| |
| 0 and 1 |1107|1107|0| |

The old [word calculation](campaign63_quartic_phase.md#the-exact-arithmetic-price-of-a-working-phase) correctly predicts that the half turn has the greater loss. Its maximal inverse multiplier four drops to **two** on the actual Betti lattice. Two quarter turns together do no better there than one. The mixed choice is a full integral basis after integral elimination. If an unknown one of the purchased final phases is lost, the mixed triple $1,2,3$ always retains rational rank, yet can lose a bit. The single congruence rank at a residue field of the cyclotomic word lattice did not even separate the single working phases.

### Charges and the index proof

Use the all-positive Fermat chart with shift $\nu_0=0$ and the remaining shifts in $\{0,1,2\}$. By [Degtyarev–Shimada, Theorems 2.1–2.2](https://arxiv.org/pdf/1405.4683#page=5), as in the [earlier saturation test](campaign61_strata_glue.md#detecting-the-full-index), the translated affine Pham cycles generate $H^\perp$ integrally. All four shifts on one site sum to zero, so three suffice. Since $H$ pairs to one with a plane it is primitive. Unimodularity therefore makes the $3^7$ readings a saturated inclusion of integral cohomology modulo $H$ into the integer array space. Indeed the dual of the surjection onto the free lattice $H^\perp$ is split. The Hodge part is saturated in this quotient by type. A numerator in that part may be divided exactly when every displayed entry can be divided.

For the cone $x_i=\zeta_8 i^k x_j$ complete its pair to a matching of the remaining six coordinates. Here the $i$ in the exponent base is the imaginary unit. Use each of phases $0,1,2$ on the three other pairs. This gives $15\cdot27=405$ planes per purchase. A fourth phase can be eliminated modulo $H$ because the sum of all four planes with the other pairs fixed is the class of a linear section. On a pair $i<j$ put
$$
              r=-1-k-\nu_j+\nu_i\pmod4 .
$$
The charge factor is $1,-1,0$ according as $r$ is $0,-1$ or another residue. Multiply the four factors. An overall column sign can be omitted since either orientation generates the same lattice. This is the Pham plane formula with $x_j=\zeta_8 i^{-1-k}x_i$.

The routine **extend** takes the signed readings modulo four, with low and high bits stored separately. Adding two vectors adds their low bits by exclusive or and adds the carry, the intersection of those low bits, into the high bit. Pivot on the highest nonzero low bit, leaving any dependent column with all low bits zero. The surviving high bits on those columns are exactly the reductions of halves of generators of the parity relations. Indeed the change of column generators was triangular and unimodular, and the low-bit pivots are independent. Compute the second parity rank on the span of their low bits and those halves. This gives the table. The first fixed cone by itself has initial rank 141. Equivalently one can see this by the same calculation on six variables of the remaining matching, with the fixed nonzero pair mask. Permuting and rotating the coordinates gives the same conclusion for each cone. Thus no extra integral half was available within a single cone. At phase zero alone both parity ranks are 1094, matching precisely the characteristic-zero span.

### Why there are no other factors

Over an odd residue field extend scalars to include a fourth root of unity of order four. Retain all four shifts temporarily. Their Fourier basis is invertible. On an oriented pair the expansion of the difference of two delta functions has nonzero coefficients exactly at opposite nonzero frequencies. Each such coefficient has a factor $1-i^a$, a unit at every odd place for $a=1,2,3$. Varying the phase on a free pair independently resolves its three possible frequencies. An assignment of the six remaining frequencies with three-valued entries $1,2,3$ and sum twelve is always pairable into complementary pairs. Thus the response of the fixed edge consists of its three-frequency vector times **every** balanced outside coordinate.

More explicitly, expand in the Fourier mode $i^{-a(\nu_i-\nu_j)}$. Its pair coefficient, apart from the common $1/4$, is $i^{ka}(i^a-1)$. Choose the eighth root $\zeta_8$ in the residue extension. There are units $c_a$ with $c_a c_{4-a}=(i^a-1)\zeta_8^{-a}$ for all three $a$, since the right side is the same at 1 and 3. Adjoin a square root at 2 if needed. Divide each entire frequency column by the product of those site units. On a fixed pair the remaining entries are $(\zeta_8 i^k)^a$. Thus up to row scalars they are exactly the earlier cone triples in order $a=1,2,3$. The three initial phases on $01$ remain distinct, all unmarked pair ratios are $\zeta_8$ and every working final gain is nonidentity. The [small-graph proof](campaign63_quartic_phase.md#how-the-gain-the-sign-and-the-last-edge-interact) uses exactly these hypotheses in every odd characteristic. This proves full odd rank for the successful lists and rank 141 on a single cone. Retaining $\nu_0=0$ makes no difference because the array is invariant under the common shift. Thus each local lattice is saturated, and all the quoted global indices are exact.

### Removing the ambient direction locally

Each cone contains a plane of degree one, so imposing degree zero on its supported lattice is an integral constraint with a direct splitting. Moreover the graph on the installed cones joining **disjoint pairs of sites** is connected. For example $23$ joins all copies of $01$ and both $04,05$, which lead to $12,13$ and the other edges. Two adjacent cones in this graph contain a common plane by completing their two compatible equations. Therefore the difference of any two installed planes lies in the sum of local primitive lattices, by telescoping over common planes. The degree-zero combination $4P-H$ also lies in one such lattice. Together they generate all degree-zero inputs of $M$. Subtracting a multiple of any one plane adjusts an arbitrary class to degree zero, so the quotient in the table is unchanged on passing to primitive lattices. The common planes are essential to this deduction.
