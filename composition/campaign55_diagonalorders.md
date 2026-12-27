# Campaign LV · The two missing integer measurements

[Diagonal pilot](campaign55_diagonals.md) · [Prediction](fiftyfive/integral_protocol.md) · [Order changes](campaign55_eightorders.md) · [Replay](fiftyfive/diagonalorders.py) · [Archive](../artifacts/campaign55/diagonalorders.json) · [Tests](../test_composition55_eightorders.py)

**Give both diagonal histograms at eight pairs. The exact price of full recovery is 434 further scalars over the rationals and 436 with an integral inverse.** Either the new slope $X+2Y$ or the legal order changes reach both bounds. At six and seven pairs the two original diagonal families alone suffice with respectively **133 and 430** integral readings. This removes 98 and 57 scalar readings from the earlier certificates.

## Keep the sites fixed

The populations and matching coordinates are those of the [positive parity experiment](campaign55_diagonals.md#the-common-experiment). Put a mass on each mask of $p$ ones among $2p$ chronological steps. Use its actual representative between 1 and $4^p$ for the shortcut integer rule. Keep the lower marginals fixed and apply every observation to the difference from a reference population. In a separate control use the raw binary mask plus one as the starting label.

The entries below are **binary ranks** on the noncrossing matching basis. Ring totals use $\max(|X|,|Y|)$. Both diagonals means $X+Y,X-Y$. The full three-family results hold for either $X+2Y$ or $2X+Y$ as third family.

| Pairs | Sites | Ring totals | Both diagonals | Third family alone, $X+2Y$ | Three families |
| ---: | --- | ---: | ---: | ---: | ---: |
| 6 | Physical | 32 | 132 | 132 | 132 |
| 6 | Raw | 18 | 132 | 132 | 132 |
| 7 | Physical | 64 | 429 | 365 | 429 |
| 7 | Raw | 44 | 429 | 363 | 429 |
| 8 | Physical | 127 | 994 | 754 | 1,430 |
| 8 | Raw | 89 | 997 | 743 | 1,430 |

There are at most $2^{p-1}+1$ ring totals, so their failure here also holds over the rationals. For three line families a common sum vanishes separately in each. The coordinate bound $|X|,|Y|\le2^{p-1}$ gives total rank at most $7\cdot2^p$. At nine pairs this is 3,584 against 4,862 required and the Catalan ratio exceeds two thereafter. Thus the addition of $X+2Y$ extends the sharp integral cutoff from seven to **eight**, leaving a rational nullspace at every larger size.

## Why division by two buys exactly two readings

Order the occupied bins first by family, then increasing intercept within each family. Start indices at zero. At eight pairs the two physical families have 505 and 496 rows. As in the pilot, three independent sums vanish in the plus family, with intercept classes $0,2$ and odd modulo four. In the minus family the two parity sums vanish. These give an upper rank of 996. Take the first rows increasing rank modulo two. The 994 selected rows span modulo two. Among the skipped rows are indices 746 and 747.

For each of those two indices add the selected rows expressing it modulo two, with coefficients zero or one, then halve the result. These are integer vectors. The augmented matrix now has rank **996 modulo two**, proving the upper rational bound is attained. It also proves that the two even Smith entries of the original observation have valuation exactly one. Indeed 994 selected rows and the two half sums give an odd minor. Doubling those last rows gives a minor of valuation two by adding selected rows to the original skipped pair. The binary rank forces at least that much valuation. In the raw experiment replace these numbers by 1,004 initial rows, rank 997, two half sums at indices 749 and 750, and rational rank 999.

Thus the physical deficits relative to 1,430 are 434 and 436. For attaining 434, use the augmented matrix and keep successive independent rows modulo two from the additional menu until full. These retained rows give rational recovery after expressing the two half sums. For integral readback, begin at the original 994-row binary basis and extend it to 1,430 independent rows modulo two. **Put back just row 746**. Two maximal minors on this collection are coprime. For the slope menu the final selected slope row has index 443, and for the [open order](fiftyfive/_eightwords.json) the final selected address has index 438 in the ordered measurement list. The [archive](../artifacts/campaign55/diagonalorders.json) gives the absolute determinants. They use the full binary basis and its exchange of the first row for 746. Use the two adjugates as in the [large minor proof](campaign55_eightorders.md#reproducible-large-minor-proof). The lower bound on integral supplements holds even with arbitrary integer linear measurements. The physical supplement retains its approach and ordering costs separately.

## Can one instrument implement the other?

A particular window is evaluable from the two diagonals with rational coefficients only if its matching row reduces to zero against the augmented basis modulo two. Indeed a full row minor of that basis is odd. Rational coefficients of an integral row in its span therefore have odd denominators. Test all 6,435 masks modulo complement. Exactly **17** survive the necessary test at the physical placement. The independent [test](../test_composition55_eightorders.py) checks every one is already a single diagonal bin up to sign. Thus the condition is also sufficient here, even integrally. Only six of the 1,430 readings on each of the open and frozen routes can individually be implemented this way. In the raw placement the same test gives 27 survivors, including nine on the open and twelve on the frozen route. The ability of the order changes to complete the spatial experiment therefore does not imply that the original spatial menu can simulate those changes.

## How close to a smallest integral panel?

Select the first independent rows modulo two in the pilot order. The first-family-first determinants at six and seven agree with the archived pilot. Append one unused bin, at index 228 or 486 respectively, and exchange it for row zero to form the second minor. Both pairs have gcd one. Thus $C_p+1$ total readings suffice. The same count is achieved for the three-family physical instrument at eight pairs via the slope construction above.

No single exchange starting from **any of these three specified bases** can reach an integral square inverse, even using every other available bin as a candidate. The signed adjugate test modulo $2^{40}$ excludes every unit. The original determinants are nonunits. Consequently the smallest union of maximal minors certifying integral recovery *and containing the original first minor* is exactly $C_p+1$ in each case. Global minimization still leaves the two possibilities $C_p$ and $C_p+1$. A different selection changing at least two rows could settle it. Retain the actual bin indices in such a search. A determinant reduction using a free linear combination of bins changes the price.
