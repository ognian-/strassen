# One split still costs at least 44 on every other exception

[Forecast](campaign64_observations_forecast.md) · [Physical maps](sixtyfour/observations_halves.py) · [All 336 readings per map](../artifacts/campaign64/observations_halves.json)

Use the [vertical pair experiment](campaign62_observations_tables.md#only-the-exceptional-double-packet-needs-to-split). Each double packet still consists of four vertical pairs, one copy of each residue with common original top bit per pair. Its four lower positions may lie in different blocks. Singletons occupy the remaining vertical pairs freely. A split means occupying more than one standard block. Require the image XOR of each residue to be 64. Consequently the four lower positions of a double packet XOR to zero and form an affine binary plane. The orientation of each residue has odd parity.

**At least two double packets must split** to improve all seven [stress phases](campaign60_observations_spectra.md#seven-phases-that-break-a-whole-family-of-packet-maps). The result with no split is [LXI](campaign61_observations_maps.md#the-singleton-blocks-may-occupy-any-five-positions). In fact with exactly one split, every listed phase with its exceptional packet still intact has Walsh support at least 44. The first two thresholds are 41 and 44 with distinct exceptions, so they already suffice here. The proof uses the actual XOR constraints and allows unlimited work.

## A split meeting four blocks

On the 64 lower positions write $G,D$ for half-sum and half-difference across the vertical bit. Their support counts in Walsh coordinates add. Let $U$ be the two-dimensional direction of a standard block and $V$ that of the split plane. A phase with intact exception has $G$ supported on nine standard blocks and the split plane. Each contributes a signed nonconstant character there, since its two signs of each kind are arranged on a plane. Its Walsh contribution divided by four is a signed character on the dual 16-position coset determined by that slope, zero elsewhere. Group the standard contributions by slope. At least one such bin has odd multiplicity.

If $U\cap V=0$, the split contribution meets each bin in four places. Even counting only values of odd multiplicity forces at least 24 in $G$. On the disjoint 24 positions of $D$, the XOR is zero. Its Walsh coefficients have constant residue modulo four. If zero modulo four, their quotients by four modulo two are a quadratic polynomial on frequencies. Indeed expand
$$
     (-1)^{x\cdot y}=\prod_{i:x_i=1}(1-2y_i)\pmod8 .
$$
The polar matrix is the sum of $xx^T$ on those 24 positions, since the diagonal vanishes. A plane with directions $u,v$ contributes $uv^T+vu^T$ independent of its translate. The whole domain contributes zero. Removing nine standard planes and one split gives rank four by independence of the directions. A binary quadratic with polar rank four is one on at least 24 of 64 points. For example square its sign sum and translate one summation variable by the other. Only the 4-element radical can contribute, bounding the absolute sum by 16. Thus $D$ costs at least 24 even in the divisible case. A nonzero common residue costs 64.

## A split into parallel pairs

Otherwise $U\cap V$ is a line with nonzero vector $l$. Denote the two split block addresses by $A,B$ in the four-bit quotient. Project those addresses further modulo $A+B$, identifying them, and translate their common image to zero. Write $\pi$ for this affine map to three bits.

**The sum channel costs at least 18. At cost below 20 the projected nine intact ordinary addresses XOR to zero.** To see this, the split spectrum now meets two bins in eight places apiece. Within each the intersection is a hyperplane with normal $A+B$. An odd bin missed by the split or three odd bins already force at least 20 positions by parity. In the remaining case one odd bin meets the split and the other split bin is even. This forces 16 positions before counting overlap values or even-bin spill.

On the eight overlap positions in the odd bin, normalize by the split character. The value becomes one plus a sum of signed characters indexed by the projected addresses of that group, all nonzero. Its sum over these eight frequencies is eight. At least one overlap therefore survives. With at most one surviving, the function must be eight times a point mass. Its seven nontrivial Fourier coefficients in the normalized expansion are all signs. Each projected address must be used exactly once, since at most two of our nine positions can occupy each. The two remaining intact positions must form a single even group and lie in distinct projected classes. Their two characters survive at least four times outside any split overlap hyperplane. This excludes cost 17 as well.

If the odd group has nonzero XOR of projected addresses, the overlap values equal two modulo four on four frequencies. This follows by reducing a sum of an even number of signs modulo four. For an even bin with nonzero projected XOR the same test gives four such frequencies on a parallel half outside the split support. Thus at cost below 20 every bin contributes projected XOR zero.

**The difference channel costs at least 24. At cost below 26 four entire singleton blocks form a plane in the address quotient.** Pair points along $l$. Here $D$ occupies twelve pairs, from four full singleton blocks, the two remaining half-blocks at $A,B$, and the full exceptional block. Taking half-sums and half-differences again partitions them into two sets on 32 points, carrying signs. The exceptional block has odd negative parity, so its two pairs occur one in each channel. Both channels are nonempty. An odd-sized sign set has support 32. For even sizes exactly one channel has nonzero address XOR since the total projects onto $A+B$.

Write $t$ for the size with nonzero XOR. Its Walsh coefficients equal two modulo four on half the frequencies, giving cost at least 16. For $t=4$ the four points are affinely independent, giving exactly 20 by the eight relative sign patterns. For $t=8$ at least **18** are necessary. If only the forced half is used, translation by the XOR acts by a fixed sign, so the support is four parallel pairs and has zero XOR. If one extra coefficient occurs, projecting the function onto that extra half gives a nonzero character times a scalar. Yet this projection lives on the eight points and their translate, fewer than 32.

The other channel, with zero XOR, has all coefficients divisible by four or all nonzero. In the divisible case Parseval gives the following.

* Size two is impossible. Size four costs at least eight and size six at least twelve by maximum magnitude four.
* Size eight costs at least four and at cost at most five has four coefficients of magnitude eight. Indeed three eights and two fours fall short. Equality forces the support to be an affine three-flat since all four frequencies are constant up to the prescribed signs there.
* Size ten costs at least eleven. For $a$ magnitudes eight and $b$ magnitudes four, $4a+b=20$. Five eights alone would give an odd sum of signs on inversion, nowhere zero. Four of each would give $8f=2\sum_4\pm\chi+\sum_4\pm\chi$ for an integral function $f$. The second sum is divisible by four, so its four distinct frequencies form a plane and the sign product is positive. Its magnitude is four on one quarter of inputs and zero elsewhere. Thus the first sum before doubling must equal two modulo four precisely on a quarter of inputs. That condition on a product of four characters is constant or balanced, a contradiction.

Together these estimates leave only $t=4$ and a complementary eight-point flat below cost 26. Project this flat from the 32 pair positions to block addresses. There are just seven available blocks. The image must therefore have size four with both positions taken in each. Neither the exceptional block nor the split blocks allow this. So the four whole singleton blocks form a plane as claimed.

Finally those four project to XOR zero. The exceptional address projects to a nonzero value. In the 16-block quotient remove the split addresses, the four whole singleton blocks and the exception. The nine ordinary addresses left therefore have **nonzero** projected XOR, contradicting $G<20$ in support. Thus either $G\ge20,D\ge24$ or $G\ge18,D\ge26$, where the inequalities denote support. Both give 44.

## Return to the paid permutations

The test starts on [the 40 and 42 installation](campaign63_observations_sensors.md). For each of the four exceptional packets it swaps either the first two lower positions with 48,49 or all four with 48,52,56,60, moving the upper partners too. All ten maps including the LXII one-split control pass all 42 residue constraints, the degree test and every absolute sign XOR.

| Map | Directed | Cyclic | Drops out of 336 | First two supports |
|---|---:|---:|---:|---|
| Intact | 2444 | 302 | 118 | 56,54 |
| LXII | 2476 | 304 | 54 | 70,65 |
| Split 0 in two | 2484 | 306 | 42 | 56,54 |
| Split 0 in four | 2524 | 326 | 26 | 58,76 |
| Split 1 in two | 2412 | 310 | 44 | 67,62 |
| Split 1 in four | 2512 | 338 | 30 | 69,77 |
| Split 6 in two | 2436 | 306 | 38 | 68,54 |
| Split 6 in four | 2500 | 322 | 28 | 71,54 |
| Split 9 in two | 2476 | 302 | 32 | 65,65 |
| Split 9 in four | 2500 | 306 | 28 | 68,70 |

The 37 achieved on one row by LXII has its own exceptional packet split, essential to the scope of the bound. A smaller directed fee can accompany a larger cyclic fee. Existence and minimum work with two or more splits remain open. The reverse prediction to [the Hamming board](campaign64_observations_path.md) is that a minimum sparse sign carrier must itself sit on a flat. There, restoring even one old component of a true replacement requires two such quotient directions to reach one another. The rank comparison rules it out.
