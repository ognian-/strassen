# An irreducible repair of thirteen readings

[Study](campaign64_quartic.md) · [Arbitrary diagonal quadrics](campaign64_quartic_diagonal.md) · [Checks](sixtyfour/quartic_quadric.py) · [Ledger](../artifacts/campaign64/quartic_quadric.json)

Keep the eleven hyperplanes of [LXIII](campaign63_quartic_lists.md#reversing-the-search-at-eleven) with the unrotated phase at $14$. The starting deficiency is thirteen. Test two rank-four quadratic forms. Each gives exactly 133 primitive Hodge directions on its own.

| Equation | Extra directions | Joint rank |
|---|---:|---:|
| $x_0 x_2-x_3 x_6$ | **13** | **1107** |
| $x_0 x_1-x_2 x_3$ | 9 | 1103 |

The first result repairs the loss with one irreducible nonlinear installation. If changing an old angle is allowed, [one rotation](campaign63_quartic_phase.md) already suffices without adding anything. Replacing the first equation by $x_0x_2-2x_3x_6$ keeps its rank, site set and smooth quadric in those four coordinates, but destroys **all** its primitive readings. The column of extra readings refers to the joint span. There is no assumption that a nonzero restriction on one support determines the whole class.

## An exact test for the product difference

In four different coordinates use $Q=x_i x_j-c x_k x_l$ with $c\ne0$. Let $P$ be any supported middle residue vector. As in the [diagonal calculation](campaign64_quartic_diagonal.md#a-quick-obstruction-before-counting-any-nodes), $Q(E)P=0$ and $\bar Q(L)P=0$ for the elementary raising and lowering operators. On a pair the operation $E_i E_j$ preserves the difference of the two exponents. Each fixed difference $r$ gives one chain of length $3-|r|$, with all steps one and the adjoint acting backwards. The chain is irreducible for these two operators since the projector onto its bottom followed by the two shifts generates the matrix units.

Within two difference sectors write the coefficients as a matrix $A$. With $J,K$ the corresponding forward shifts the equations are
$$
          JA=c A K^t,\qquad J^tA=\bar c A K .
$$
A nonzero intertwiner is invertible by irreducibility on both sides. In particular the chains have the same size $d$. It sends the last vector to a multiple of the first and then sends each successive predecessor to a multiple of the next vector. Its nonzero positions are on the antidiagonal. The smallest total degree in either pair is $3-d$. Thus every term uses active degree $2(3-d)+2(d-1)=4$.

Consequently only the neutral sector of the [two-quartic comparison](campaign64_quartic_diagonal.md#why-inactive-variables-may-be-removed) can contribute. In that proof the active quartic varies by $QG$, which works for an arbitrary quadratic $Q$ on those four sites. It bounds support by the primitive span of the curve $Q=0$ on the active Fermat K3, tensored with the nineteen inactive middle directions.

Write the active equation on $Q$ by substituting the Segre parametrization
$$
             (x_i,x_j,x_k,x_l)=(u_0 v_0,c u_1v_1,u_0v_1,u_1v_0).
$$
It becomes
$$
             u_0^4(v_0^4+v_1^4)+u_1^4(v_0^4+c^4v_1^4)=0 .
$$
If $c^4\ne1$, the curve is smooth. For both $u$ entries nonzero the two derivatives in $u$ cannot vanish together. On each coordinate end the remaining binary quartic has simple roots. A smooth divisor of class $(4,4)$ here is connected, since a decomposition into disjoint effective bidegrees would require all components to be parallel fibers of the same ruling. Thus the only curve class is ambient on the quartic and the primitive support vanishes.

If $c^4=1$, the equation factors into four lines in each ruling. The total is $2h$ in the quartic surface, so at most seven independent primitive projections occur. They have exactly this rank. Their eight-by-eight intersection matrix has $-2$ on the diagonal, zero on different lines in one family and one across the two families. Its eigenvalues are $-2$ six times, $2,-6$. Removing the ambient sum leaves seven. The primitive join with the inactive quartic is injective, also directly by the product of the two binary factors in the [matching-plane residue formula](campaign62_quartic.md#why-the-whole-hodge-space-is-available-to-the-tests). On the four active variables the seven-dimensional projected span and on the four inactive variables the entire nineteen-dimensional span use separate polynomial factors. All these matching planes lie on the section. This proves attainment of $7\cdot19=133$.

## Exact comparisons

For $c=i^s$ pair $i$ to $k$ at phase $p$ and $j$ to $l$ at phase $s-1-p$. Also exchange $k,l$. The product of the two eighth-root ratios is $c$. On each of the nineteen balanced outside assignments use the product of the two three-entry cone rows. The [producer](sixtyfour/quartic_quadric.py) computes lower ranks at seventeen. For the failed control it also verifies four independent sparse null vectors in the [Gaussian coordinates](campaign63_quartic_phase.md#descending-the-coefficients-without-descending-the-hyperplanes). Each has six entries. Their greatest nonzero indices are distinct, namely $362,388,1091,1105$ in zero-based lexicographic balanced-word order. These integer-pair computations verify the upper rank over the original field. Both examples concern actual irreducible quadrics in projective space. On the smooth locus of $X$ away from the inactive center, a global factorization of the induced quadratic section into positive degrees would require two linear factors by weak Lefschetz for the Picard group and restriction of sections. That is impossible since there is no degree-two relation on $X$.

## What applies to every quadratic form

For arbitrary complex $Q$ the two necessary tests give a uniform estimate. Use the monomial box $0\le e_j\le2$. The annihilator of the supported residue space contains the rows obtained from $Q$ times all degree-six monomials, and their conjugate reversals, up to applying the common reversal to every column. Choose a lexicographic order, and write $u,v$ for the largest and smallest monomials in $Q$. Every degree-eight word divisible by $u$ is a leading word of the first list, and every word whose reversal is divisible by $v$ is a leading word of the second. The corresponding terms survive multiplication in the box. Taking one row per distinct leading word proves that the number of remaining words is an upper bound on rank, simultaneously for *all* the unspecified coefficients.

The [enumeration](sixtyfour/quartic_quadric.py) needs only two sites for a square and a mixed term together with two additional sites for a disjoint mixed term. Two distinct squares leave 534 words, a square and disjoint mixed term 459, two disjoint mixed terms 403 and two mixed terms sharing one endpoint 333. These give a uniform bound of **534**, including all coincidences and arbitrary coordinate choices. The singular diagonal bound and the product-difference calculation are considerably stronger on their domains. The uniform upper bound alone excludes universality of two arbitrary quadrics together. For an exact, though generally larger, fixed-coefficient test one can take the [generic pencil](campaign61_invariant.md#one-generic-pencil-suffices) for $Q$ and the common fixed space of its meridians. A smooth quadratic section has no primitive support at all by weak Lefschetz.

## Tests of degree reduction

For a single universal section we retain the unrestricted interval **5–11**. Several simple proposals to improve it cannot work. Seven irreducible diagonal factors already fail the [simultaneous phase test](campaign64_quartic_diagonal.md#seven-would-force-a-hadamard-matrix). In particular five such factors, or five product-difference factors, or any mixture of those two irreducible families supply at most $5\cdot183=915$ directions, by the [weight argument for unions](campaign62_quartic.md#price-of-a-common-detector). Any mixture of those two families with at most four additional linear factors at total degree at most ten supplies at most $4\cdot141+3\cdot183=1113$, before charging overlaps. In fact **up through five linear factors** success is excluded. The only possible dimensional survivor is four linear factors and three full-rank diagonal quadrics. A rank below 183 in these two quadratic families is at most 133 by the cases in the [matching proof](campaign64_quartic_diagonal.md#a-sharp-extremum).

Any two rank-183 diagonal readings overlap by at least four. Their two normalized sign cuts partition the sites into cells $00,11,01,10$ of respective sizes $k,k,4-k,4-k$. A matched pair whose actual coefficient ratio between readings is equal at its two sites gives a common linear factor in the squared variables. Choose equal numbers of sites in $00$ and $11$, likewise in $01$ and $10$. In each of these two cell pairs there are just two possible ratios. Match separately inside each ratio group. The resulting products are independent by the same first-endpoint test and belong to both readings. On two cells of size $n$ each, with $j,l$ entries of the first ratio, the count is
$$
 \sum_{a+b=c+d,\ a+c\ \mathrm{even}}
  \binom ja\binom{n-j}b\binom lc\binom{n-l}d
             \mathrm{Cat}_{(a+c)/2}\mathrm{Cat}_{(b+d)/2}.
$$
The minimum for $n=0,1,2,3,4$ over $0\le j,l\le n$ is respectively $1,1,2,9,41$ by this small sum. Multiplying the two counts with $n=k,4-k$ gives at least four including the empty matching. Thus even allowing every linear factor to contribute 141 gives at most $4\cdot141+183+179+179=1105$. An arbitrary product of at most ten linear factors was excluded earlier.

A focused search over product differences completing the old fixed ten did not produce a full-rank minor at seventeen. Trials deleting additional members of the old working eleven before adding a product difference or a diagonal section also failed to improve the degree. Such modular failures alone give no exclusions over the original field. The positive repair above uses the unrotated eleven plus one quadratic and costs thirteen in total degree. It yields a new geometric measurement at fixed incidence, with no change in the best degree bound.
