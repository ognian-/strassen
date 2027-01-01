# LXI · Eleven common purchases at the first order-six sign split

[Forecast](sixtyone/displaced.md) · [Actual rational factors](sixtyone/displacedlate.py) · [All receipts](../artifacts/campaign61/displacedlate.json) · [Independent test](../test_composition61_displacedlate.py) · [Former deadline 8–11](campaign60_broken.md#how-long-can-the-sign-wait)

With the seven original products at order six and $t=0.0011$, the ninth purchase can be made before learning the sign. So can the tenth and eleventh. **Exactly eleven** can be common at minimum price, with zero, one or two disclosed losses. The same list works on the interval

$$
                   0.001000001\le t\le0.0012 .
$$

This changes which sensor a buyer could afford. In the [anonymous moving trial](campaign61_displacedmoves.md), the three fixed observations for sign identification in the presence of a hidden failed step can all precede the twelfth purchase. No sign need be known while selecting the first eleven. We charge the observations separately.

## Why the first eleven suffice

Write $P$ for the physical seven rows, $L=E\otimes(2I+E)$ for the old eighth, and $D_i,E_i$ for the four outputs of $ADB,AEB$ in row order, indexed from zero. The [old recipe](campaign60_broken.md#escaping-the-eleven-dimensional-space) moves all four $D$ rows towards the signed swap signal by $\sigma t/5$. The two nominal twelve-spaces then have sum dimension 15. Even finding nine common rank-one rows in their nine-dimensional intersection would use up the entire common space.

The pilot obstruction at this rate comes from the two **diagonal** signals. Leave both off-diagonal rows still and move only the difference of the diagonal rows. At the middle amplitude $t_0=0.0011$, use the trial spaces

$$
 C=\operatorname{span}(P,L,D_1,D_2,D_0+D_3),\qquad
 C^\sigma=C+\langle D_0-D_3+\sigma(t_0/5)(E_0-E_3)\rangle .
$$

The dimensions are 11 and 12 and the sum of the two larger spaces has dimension 13. The exact quadratic-field rank checks are in [the independent test](../test_composition61_displacedlate.py). This recovers two common dimensions by changing the physical alignment of the perturbation. Merely fitting the two signs separately gives no reason for their good common products to be compatible under loss.

For discovery, restrict rank-one products to $C$ by solving the five perpendicular equations $x^\top N_i y=0$, projecting a residual onto the linearized constraints with both factors free, and rescaling each factor to unit length. For the last three products use the four perpendicular equations of $C^+$. Search the common list as two pairs closed under simultaneous coordinate reversal on each factor. Use the same common products in their original order on either sign. Reverse just the final three pairs for the negative sign. This is possible because reversal of the two input address orders carries $D$ to $-D$ and keeps $E$ fixed. The negative-sign tests below also stand on their own.

The rank-one proposal with the first satisfactory bill on projected coordinates failed the physical test. It reversed the two factors as well as their addresses in the common pairs and gave a residual above two. Simultaneous reversal **within** the factors fixed that construction. Keep the four selected common products plus the original seven, even though $L$ helped design the space. The actual rational rows need only satisfy the physical receipt and need not lie exactly in those trial spaces.

## A bounded installation and a matching limit

Each new product uses two explicit integer four-vectors times $11/10^{12}$. Every individual coefficient is less than eleven in magnitude. For $r$ losses take the first $12+r$ purchases. Verify all deletions of exactly $r$ addresses in that prefix, including the original seven. A smaller erasure set can be padded. The direct [integer verification](sixty/broken.py) rounds each coefficient down at $2^{-34}$ and encloses all rounding errors before bounding the row norm. The independent test reconstructs every chamber by direct conjugation.

| Losses | Products | Gain upper bound, whole interval | Squared error upper bound at $t_0$ | Squared error upper bound, whole interval |
|---:|---:|---:|---:|---:|
| 0 | 12 | 10.135 | $787431\cdot10^{-12}$ | $960663\cdot10^{-12}$ |
| 1 | 13 | 51.457 | $787439\cdot10^{-12}$ | $960668\cdot10^{-12}$ |
| 2 | 14 | 57.082 | $787439\cdot10^{-12}$ | $960668\cdot10^{-12}$ |

In all 630 tested cases the residual is below $10^{-3}$. For a fixed sign, target label and loss pattern, interpolate the decoders from $0.001$ and $0.0012$. The request is affine, so the intermediate gains and errors obey the same bounds.

For necessity recall [the omitted-space relations](campaign60_calibrations_localmetric.md#fresh-products-at-the-two-interior-probes). In an omitted space of dimension at least four one can set every $b$ coordinate to zero on a common unit vector by one linear relation among the four. The hidden hexagon then bounds the squared norm by

$$
           2\ell^2+6\epsilon^2/8,\qquad
           \ell=\epsilon/(\sqrt{2}\,t),\quad\epsilon=10^{-3}.
$$

This is strictly below one at the stated left endpoint and decreases. Thus the first twelve products cannot be common. For a known triangle, dimension at least five would let the same vector kill one diagonal $a$ as well. The other diagonal has absolute value at most $4\ell/3$, giving the still smaller bound $16\ell^2/9+6\epsilon^2/8$. The known minimum is at least twelve. With $r$ disclosed losses delete the last $r$ products for either lower test. This proves both optimal prices and the common deadline. It does not assert that the pilot can be charged as a product, that these are optimal gains, or that the unrestricted price persists below the interval.

A return to [the adjacent eleven-product spectral test](campaign61_displacedtilt.md) now has a specific target. Try moving only a signed difference when building the complement, then expose the two residual signs separately. In reverse test whether the moving-diagonal design admits a larger interval at six with the same four common products. Hold the seven fixed and require the longest common prefix after every deletion.
