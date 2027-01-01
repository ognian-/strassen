# LXI · Which part of a moving frame survives?

[Horizon report](campaign61_horizons.md) · [Prediction and controls](sixtyone/horizons.md) · [Extension and frame checks](sixtyone/horizons_hodge.py) · [Data](../artifacts/campaign61/horizons_hodge.json)

## The direct exterior test in arbitrarily high dimension

Keep [the integral CM lift contract](campaign59_middle.md#a-criterion-for-arbitrary-lifts). At effective rank four the translation portion is $G=\mathbf F_2^3$, with nuisance space $Q$ of arbitrary dimension. At $r\in G^*\setminus\{0\}$ let $B_r\subset Q^*$ contain its allowed extensions. Retain the constant alone at zero. The normalization $d$ is the least positive constant sum on $G$ of an integer-valued table with this Walsh support. The physical price is $2^p2^{2k-4}d$ in the earlier notation. A unit here means $d=1$.

The [previous direct exterior rule](campaign60_horizons_integral.md#the-exterior-square-test) required every row to lie in an affine plane. **It extends to arbitrary affinely independent extension sets mixed with full affine planes.** For full affine rows of any higher dimension there is an exact variant below. Assume every row is nonempty, since a unit needs each signed sum to be odd. In an independent row write
\[
  B_r=\{b_r,b_r+v_1,\ldots,b_r+v_j\},\qquad
  L_r=\langle v_1,\ldots,v_j\rangle .
\]
Here $j$ and the independent $v_i$ may vary with the row. A full row has $B_r=b_r+L_r$, initially with $\dim L_r\le2$.

1. Seek a common $x:Q\to G$ with $x(0)=0$. Require $r\cdot x(z)+b_r(z)$ to depend only on $Q/L_r^\perp$. On an independent row require this function to be linear, say $\sum_i\beta_i v_i(z)$. No linearity requirement on a full row is needed.
2. Form the sum of the following classes for the independent rows and test membership in the indicated subspace.
\[
 \sum_{r\ \mathrm{independent}}\
 \sum_{i<j}\beta_i\beta_j\ v_i\wedge v_j
      \quad\in\quad \sum_{r\ \mathrm{full}}\bigwedge^2 L_r.
\]
There is a unit if and only if both tests pass for one $x$. When all rows are independent, step one just asks for the linear choice of [the affine test](campaign60_horizons_integral.md#an-exact-second-obstruction-at-rank-four). If it passes and all exterior tests fail, $d=2$ by pulling back from a frequency plane under the rank-three result. Here an independent row of size at most two may harmlessly be treated as full.

**Proof.** For a putative integral unit $f$ form $W_r(z)=\sum_g(-1)^{r\cdot g} f(g,z)$ and the binary first moment $x(z)=\sum_g g f(g,z)$. Translate the table by a fixed element to make $x(0)=0$. Then $W_r\equiv(-1)^{r\cdot x}\bmod4$. Demodulate by $b_r$. The resulting odd integer-valued function depends only on the indicated quotient, proving the common dependence constraint. At an independent row it is an ordinary affine function of the independent binary coordinates $y_i=v_i(z)$ by its Walsh support. Its slopes are even integers, since one can vary a single coordinate by itself. Reduction modulo four gives step one. More precisely all possibilities are
\[
       1-2\sum_i\beta_i y_i+4A_r(y)
\]
with $A_r$ an arbitrary integral affine function.

Translate the $g$ variable by $x(z)$ pointwise. Then $W'_r=1+4u_r$ with $u_r$ integral. On an independent row put $t=\sum_i\beta_i y_i$ as an ordinary count. Since
\[
     \big((-1)^t(1-2t)-1\big)/4\equiv {t\choose2}\pmod2,
\]
the possible residues of $u_r$ are exactly $\sum_{i<j}\beta_i\beta_j y_i y_j+A_r(y)$. On a full row any function of its quotient is possible. Inversion over the eight translations at $g=0$ requires $\sum_r u_r=0\bmod2$ pointwise. The same condition suffices at every $g$.

On a full plane the quadratic polar may be any element of $\bigwedge^2 L_r$. Thus adding all the polar forms proves necessity. Conversely when the exterior sums cancel, choose the full-row quadratics realizing cancellation. The remaining residue is affine and depends only on the combined span of the $L_r$. Its linear part can be distributed among these spaces, and a single free constant handles the residue at zero. Choose integral representatives and undo the translation. Inversion gives an integral unit with exactly the permitted support condition.

**Full quotients of higher dimension.** The degree-two part of an arbitrary Boolean function **after** a linear substitution need not be the substitution of its degree-two part, because powers reduce. Hence if arbitrary high-degree functions of several full quotients can cancel down to degree two, the exterior span alone needs a further test.
For the exact test replace the right side of step two by
\[
  \operatorname{pol}\left(
      \mathcal P_{\le 2}(Q)\cap
       \sum_{r\ \mathrm{full}}\mathcal F(Q/L_r^\perp)
    \right).
\]
Here $\mathcal F$ consists of all binary functions pulled back from the given quotient. The intersection and polar image use binary linear algebra, for example on the monomials in independent coordinates of each quotient. The full rows together must cancel quadratics up to affine terms, so their sum has degree at most two. The same affine redistribution proves sufficiency. This version does not assert that the higher-degree terms are ever essential or give a polynomial procedure in $\dim Q$.

**Independent checks.** The two missed planes on frequency sets $(1,2,3),(1,4,5)$ have noncancelling exterior sum. Adding $(1,6,7)$ cancels it. These are three-bit masks. The remaining rows force the zero linear choice. In four bits use the five-element set $1,2,4,8,15$. Relative to base 15 the four differences are independent, and the zero choice has all coefficients one. The exterior obstruction is the sum of all six coordinate wedges. Repeating the exception on a second row cancels it. The exact indices on the two plane tests and these two tests are respectively $2,1,2,1$.

There are 168 five-element subsets of the fifteen nonzero words of four bits with XOR zero and rank four. Every such set has a unique representation of zero as an affine combination, using all five. They yield 28 exterior forms with six representatives each. The independent computation takes one representative per form, saturates the allowed Walsh characters by replacing a binary-dependent combination with its integral half-sum, and takes the gcd of the orbit sums as in [LX](campaign60_horizons_integral.md). All give two, agreeing with the direct obstruction. This obstruction really uses affine independence. If a single row instead omits only zero in a complete $j$-cube for $j\ge3$, use $W_r=1-2^j[z=0]$ there and 1 elsewhere. This has zero mean at the exceptional row and the correction is divisible by eight, so the unit survives. One cannot read the price from the missing point alone.

As in [the physical construction](campaign59_middle.md#a-criterion-for-arbitrary-lifts), the Walsh restrictions are realizable. At tag $(g,z)$ take signed multiplicity equal to the sum of the forbidden characters with nonzero $G$ component. Add opposite pairs so all tags occur. Orthogonality gives total zero and exactly the required tests. The tag columns have even weight since these half-space sums are multiples of $2^{\dim Q+2}$. The origin and the three $G$ basis tags give the old four odd windings. Realize the complementary even changes on the remaining lifts as before. The earlier integral synthesis by signed divisor products is what turns the orbit-sum price into the geometric one. The new calculation concerns the restrictions and does not minimize the size of their physical realization.

## Two different readings of one moved octonion basis

Use the [actual four-input controller](campaign60_observations_digits.md#two-lists-disclosure-and-memory), with three edits of list 189 numbered 785,809,852 and bit $d$ from 916 on list 190. It asks for interpolation failure at precision four. There are 3,404 admissible settings with obstruction 263, six different physical tables and a five-state common memory after list 189. Encode its three-bit answer as $Tz$, where $T$ runs through the 168 invertible binary frames. Compare histories at the same presented word $z$. The physical answer uses $Tz$ in the old three name positions. On the first table with $d=1$ the new demand is $[Tz=111]$. Thus just one special nonzero word $u=T^{-1}111$ marks failure.

Move [the quadratic translation](campaign60_horizons_integral.md#in-three-nuisance-directions-a-nonlinear-choice-beats-every-affine-one) by the same frame.
\[
 X(z)=(z_2z_3,z_1z_3,z_1z_2),\qquad
 X_T(z)=T^t X(Tz),\qquad E_T=X_T+X.
\]
The polar of $r\cdot X_T$ is $\det(r,v,w)$ since every invertible frame has binary determinant one. Thus $E_T$ is linear. Meanwhile
\[
 r\cdot (X_T(z+r)+X_T(z))=[r=u].
\]
In the full normal-plane family $B_r=\{v:v\cdot r=[r=u]\}$ the price remains a unit. Impose an embargo on extension zero at a requested nonzero row $r$. By [the erasure theorem](campaign60_horizons_integral.md#in-three-nuisance-directions-a-nonlinear-choice-beats-every-affine-one) the price doubles if and only if $r\ne u$, because only then was zero available. So the physical answer of the first controller with $d=1$ predicts *exactly which intervention leaves the price unchanged*. Conversely a response to that intervention at $r=z$ answers the edit query. At $z=0$ the edit answer is already zero. This uses a rule about extension menus, with no deletion of a leg of the original lift. The normalized price separates the two outcomes independently of physical leg count.

**What must be disclosed in time?** As possible receipts take the ordered multiplication signs for all pairs of transported grades, the linear correction $E_T$, the first table's special word $u$, or the entire six-table decision function on presented words. Multiplication signs use the [historical Cayley–Dickson convention](fiftyseven/horizons_geometry.py) with the output expressed in the transported basis. Every pair of frames already agrees on the associator bit. The census gives the following exact prices. Counts after a receipt are uniform over its values.

| Receipt before storage | Values | Remaining corrections | Remaining special words | Remaining decision functions | Stored prefix states |
|---|---:|---:|---:|---:|---:|
| Polar only | 1 | 28 | 7 | 84 | 8 |
| Multiplication signs | 8 | 21 | 7 | 21 | 8 |
| Linear correction | 28 | 1 | 1 | 3 | 8 |
| Special word | 7 | 4 | 1 | 12 | 8 |
| Six-table function | 84 | 1 | 1 | 1 | 5 |
| Signs and correction | 168 | 1 | 1 | 1 | 5 |
| Signs and special word | 56 | 3 | 1 | 3 | 8 |

To count stored prefixes, after observing the listed receipt but before the remaining frame, setting or fourth edit is known, compare each presented $z$ against every other under **all common completions**. Different vectors of completed answers must be distinguished and equal vectors may be merged. This gives eight or five states as displayed. The preceding column prices a different decision, giving one message depending only on the frame so any later presented word may be decoded. Every distinct function in that column has a separating continuation. Both eight and five states still take three fixed bits.

For a concrete failure, identity and the frame with columns $(1,4,7)$ preserve exactly the same ordered multiplication signs. Their special words are 7 and 4. Thus even the full multiplication table cannot protect this fixed external coordinate. The shear $(1,2,5)$ moves the special word to 6, with $E_T(z)=2[z_3=1]$ in bit notation. Exchanging the first two axes leaves $E_T$, $u$ and the six demands unchanged, while changing multiplication signs. The signed multiplication and controller decisions therefore induce incomparable partitions. The 34 spiral ambiguities [price a separate observation](campaign61_horizons_cyclic.md), where both association and bit order can be hidden.

## The full signed Catalan stocks reverse the field comparison

[Construction with two entrants](campaign60_horizons_integral.md#a-physical-four-loss-stock) · [Ordered relation checks](sixtyone/horizons_stocks.py) · [Positions and certificates](../artifacts/campaign61/horizons_stocks.json)

Retain the ordered $n$ original rows, the two installed entrants and the exact binary additions of LX. Protect four erased readings. First let damage hit any of the original $n+2$, with the new stock intact. Then permit it to hit **any** of the installed rows, including the insurance itself. We require recovery of all $n$ coordinates in the indicated field.

| $n$ | Final rows | First working prefix, binary | First working prefix, ternary | Full rows vulnerable, binary | Full rows vulnerable, ternary |
|---:|---:|---:|---:|---|---|
|132|152|152|150|Fails|Passes|
|429|456|456|450|Fails|Passes|
|1,430|1,464|1,464|1,458|Fails|Passes|

The third and fourth columns give the minimum of the installed **prefix**, without a claim about a different order or choice of spare rows. The last two test the final stock only. Each of the three panels bought for binary insurance **also** meets the ternary demand. In the stronger experiment with damage to the spares each succeeds only on the ternary side of this comparison. The following binary four-loss witnesses use zero-based positions in the concatenated installation.

| $n$ | Erase these four positions |
|---:|---|
|132|3, 120, 109, 142|
|429|117, 185, 149, 437|
|1,430|608, 1,455, 1,017, 1,067|

For the proof form the full matrix $B$ of purchased signed rows and eliminate rows in purchase order over each field, retaining relation coefficients. Every dependent arrival supplies a new relation whose last nonzero entry is that date. These relations give a basis $S$ of the left kernel, also at each prefix when restricted to relations already found. We check $SB=0$, full rank $n$ by the final relation count, and the rank at each claimed successful prefix by subtracting the number of relations to date from its length. This matters at three where even the first 132 rows already have a relation. No inverse of the initial square is presumed.

At a full-rank prefix, erasures in $E$ are correctable exactly if the columns $S_E$ are independent. Indeed the lost word differences are precisely the vectors in $\ker S$ supported on $E$. Hence for all losses of size at most four, the map from vectors of weight at most two on the vulnerable positions to syndromes must be injective. Split a dependence on at most four positions into two sides to see necessity. Up to nonzero overall scalar this requires the zero vector, each column, and the sum and difference of each pair at three, only the sum at two. Distinct nonzero inputs modulo rescaling must have distinct nonzero projective syndromes. The projective test is exact over these two fields. For $m$ vulnerable sites it checks $1+m+(p-1)\binom m2$ entries.

Normalize the first nonzero coordinate to one. Truncating to a shorter prefix preserves normalization or yields zero. Sorting the integer keys and testing adjacent ties therefore finds the first successful number of relations. In the first experiment these numbers are 20,27,34 in characteristic two and 18,21,28 in characteristic three. Their arrival dates are precisely $n$ plus that count. At one fewer purchase the immediately preceding relation set already has a collision. In the all-vulnerable binary test there are still 24,12,9 equal adjacent keys at the end. These counts refer to the sorted list, not the number of bad erasure sets.

The signed information discarded by the binary projection is sufficient on the larger purchased board to survive the stronger loss rule despite the failure of the [two repaired squares at three](campaign60_horizons_integral.md#a-physical-four-loss-stock). Conversely the two-term projective test predicts the actual binary erasures above even though no loss of four old rows gives a failure. A next test is to buy a minimum common new set separating those remaining binary ties, and reapply the test **including those purchases among the vulnerable positions**. Neither two fields nor a pair of purchased square minors certifies an integral inverse for every damage pattern.
