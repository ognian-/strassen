# LIX · The sixth cell separates the fields

[Five-cell proof](campaign59_sixcells.md) · [Prediction](fiftynine/participants.md#closing-the-six-remaining-addresses) · [Census](fiftynine/six.py) · [Elimination](fiftynine/sixlift.py) · [Signed transport](fiftynine/_addresses6.py) · [Return to the addresses](fiftynine/seventh.py) · [Independent checks](../test_composition59_seventh.py)

**Any minimal rational solution at dimension sum sixteen with neither side marked needs at least seven invertible cells on every selected five-by-three or four-by-four rectangle.** The assumptions and the orientation of the two rectangles are [unchanged](campaign59_sixcells.md). Over the reals the necessary bound of six in this layout problem is sharp. Every surviving real completion of a six-cell rectangle in the census has the scalar header of [two pentagons](campaign59_pentagon.md), after affine translation, a paired linear address change and changes of labels. We classify headers, without asserting that all the individual local factors agree.

## One more cell in both directions

Use the full affine populations and the first four stages of the [earlier census](campaign57_voidcells.md#counting-and-reduction). The counts here are for exactly six cells. Compare with the corresponding earlier full shell totals before making any new cut.

| Pairs | Placements | Direct signs | Magnitude ties removed | Common pivot signs | Lists | Possible after log equalities | Scalar classes |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5 by 3 | 114,485,145,600 | 105,050,480,640 | 73,341,542,400 | 9,081,139,200 | 3,465 | 2,998 | 1,554 |
| 4 by 4 | 171,728,363,520 | 150,361,559,040 | 88,568,094,720 | 5,075,374,080 | 6,988 | 6,583 | 1,052 |

The [full lists](../artifacts/campaign59/six.json) retain the original addresses. A class uses independent row and column permutations of pairs, within-pair swaps and sign changes on individual addresses. These preserve the scalar and rank tests, but need not extend to an affine change on the full Walsh array. The implementation normalizes signs by a selected row and column, taking the least signed array among all ties. To return to an actual list use the two concrete transformations to that common array, carrying the signs back into the weights. Every direct and complementary equation is checked again after transport.

Use the same direct scalar and complementary rank equations, with all compulsory nonzero factors recorded. A product inversion in one step became expensive on exploratory classes. Instead form the ordinary Gröbner basis, detect a required factor already vanishing, then invert one required factor at a time by adjoining $h f-1$ and eliminating $h$ first. This takes the saturation successively. Every admissible solution survives every step. The nonzero-denominator and weight conditions are retested on each real answer.

| Pairs | Immediate nonzero constant | Unit ideal | Forced forbidden zero | Contradiction after inversion | Remaining |
|---|---:|---:|---:|---:|---:|
| 5 by 3 | 298 | 1,107 | 144 | 0 | 5 |
| 4 by 4 | 254 | 764 | 25 | 1 | 8 |

## An audit of all thirteen

Use zero-based indices in the [basis archive](../artifacts/campaign59/sixlift.json). Every remaining ideal is zero-dimensional. The following eliminants or direct substitutions exclude rational roots.

* In five by three, 4 and 131 require a square of $-1$. Class 884 has $f^2+2f+1/5=0$. Classes 1540 and 1545 give the two signs of $x^2\pm4x-1$.
* In four by four, 17 has $e^4+6e^2+1=0$ and 882 has $e^2+1=0$. Class 300 gives $d^2-10d+5=0$. For 412 and 485 the cubic is $(e+1)(e^2-3e+1)$. At $e=-1$ the remaining equations require $d^2\pm4d-1=0$. Class 413 gives $e^2=5$, and 998 and 1008 give the two signs of $x^2\pm4x-1$.

This proves the rational bound. To test its sharpness over the reals, follow **every** possible real solution to the original addresses using exact arithmetic in the golden field. The [full branch receipts](../artifacts/campaign59/seventh.json) keep the singular tests as well as the successes.

* In five by three, all 44 branches fail the projective-line test on the six remaining addresses of the scalar side.
* In four by four, the two real branches on each of the 256 lists in class 300 fail to supply an extra scalar component on both sides. The same happens on another 24 branches in 412, 413 and 485. These checks include supports of size three. The new scalar component cannot have four entries, since a conic must still occupy at least five addresses.
* The remaining twelve branches require two-entry supports. Use the corrected readings and ordinary differences to fix their ratios, and the direct equation on an old component to fix the scales, as in the [five-cell test](campaign59_sixcells.md#the-same-missing-crossing-eighteen-times). Class 998 has one choice on each side on each of eight branches. All eight succeed. Class 1008 has two choices on each side on four branches. On **each** branch the four direct answers at the new crossing are $1,1/5,-1+2\sqrt5/5,-1-2\sqrt5/5$. The single direct success passes the complementary pivot test too.

## Closing the conic

On each side take the remaining six addresses. The ordinary differences restricted to them have rank two. The corrected readings have rank two as well, annihilate the differences and vanish together at exactly one address. Try this as the origin on each side. In order to pull back from translated coordinates $x'=x+a,\ y'=y+b$, use
\[
  H(x,y)=H(x',y')H(x,b)H(a,y').
\]
Multiply the corresponding weights by the last two signs. Try every order of the five remaining row vertices. The column order is forced by the incidence law $j-2i=0,1$ for negative signs. Test the five edge-diagonal pairs on each side and all the individual weights against the two possible roots.

Each of the twelve branches admits precisely ten labelings, all with the same root on that branch. In the first example, the original pair lists in $16x+x'$ encoding are $(1,111,36,56)$ and $(2,21,59,77)$, the additional pairs $(11,14)$ and $(8,15)$, and the origins 12 and 14. The incidence condition is sufficient to transport the full Walsh table. The five-by-five binary incidence matrix has rank four, since the kernel of the adjacent sums consists of the constants. The row vertices therefore span the four binary coordinates with only their all-ones relation. Taking four of them to the canonical four gives an invertible linear map and the forced column map is its inverse transpose. The previously checked weights match up to independent common scales whose product gives the desired target normalization. The [four-site formula](campaign59_pentagon.md#why-the-cancellation-is-exact) supplies a genuine completion, and its necessity argument excludes using the sixth residual address.

For sharpness take the five pairs in that formula. Remove one row pair and one column pair. They are incident in the ten-cycle precisely when the resulting rectangle has seven invertible cells. Otherwise it has six. All pairs and all conic vertices are occupied. The eight-dimensional span on each side has five one-dimensional summands and the three-dimensional conic summand. There is no singleton functional in the displayed layout. This is sharpness for such headers and their four-site equations. No assertion about global minimality over other fields is needed.

## Controls and limits

The [44 construction](../test_composition59_pentagon.py) uses four and eleven coordinates. Its row groups start at three slots, so the five-pair hypothesis cannot be imposed on it. The [54](campaign54_wires.md) and [50](campaign55_lastmarks.md) exclusions use other component counts and direct rational tests, including the [second check](campaign55_recheck.md). The new field example changes none of those rational statements. The real six-cell census does not examine a one-sided mark, smaller dimension sums or more invertible cells. To move beyond these classes, use the two kinds of connected cycles in the same header as tests of which magnitudes survive without a declared coefficient field.
