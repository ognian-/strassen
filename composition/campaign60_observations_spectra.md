# Harmonic prices at equality

[Question](campaign60_observations.md) · [Test](sixty/observations_spectra.py) · [Evidence](../artifacts/campaign60/observations_spectra.json)

## Both tariffs on an actual permutation

**Result.** For B message 7 at phases 0 and 7, with complements allowed, minimum cyclic work among strict drops at directed work 992 is **270**. Three normalized maps survive at phase zero. Their vertical toggle sets, support and cyclic cost are

| Positions | Support | Cyclic |
|---|---:|---:|
| 4,12,21,36,52 | 23 | 274 |
| 12,13,29,45,60 | 16 | 270 |
| 21,36,37,45,52 | 23 | 270 |

Reverse all seven bits by complementing them on source and destination for phase 7. Both charges in the [physical convention](fiftysix/commonorbit.py) sum Hamming distances of **images** of raw neighbours, either cube edges or cyclic successors. A signed permutation of output coordinates is therefore free for both and keeps transformed support. This permits the normalization below. We make no free change in the raw cyclic order.

**Proof.** Continue [the directed lower bound](campaign59_renewals.md#closing-the-last-two-directed-harmonic-prices) with $w=(F-896)/4=24$. Recall that a strict drop below 24 forces zero XOR of the negative addresses and Walsh coefficients divisible by sixteen. For a single exceptional coordinate only the top can change, on an odd number of lower addresses. Its six-cube boundary gives $w$, allowing through seven toggles up to global reversal.

For two or more exceptional coordinates, each contributes at most 19 since each noncoordinate costs at least five. Degree-one mass is at least $13/32$ by influence. One absolute correlation is at least $\sqrt{13/224}>7/32$ and hence at least $1/4$ since two balanced signs have correlation in steps of $1/32$. For each coordinate $i$ there are $2l_i\le48$ changes from a signed input coordinate, equally divided between its two slices. Write $a_i$ for the overlap after projecting away that axis and $L=\sum l_i$. As before, with $b(l)=6l-2\sum_{j<l}\operatorname{popcount}(j)$,

$$
 w_i\ge b(l_i)-l_i+a_i,\qquad
 a_i\ge\max(0,2l_i-L).
$$

The first bound alone gives at most one $l_i\ge5$ so $24+4<32$ ensures distinct aligned axes. The second uses injectivity on every pair with just one change along the given axis. Enumerating these scalar bounds gives $L\le8$, with $(3,4)$ and $(4,4)$ the only cases above six.

For $L\le6$ at most twelve signs change, with twelve impossible by the XOR parity test in LIX. For ten or fewer, the same divisibility and affine-flat argument forces the changes to be vertical pairs above a set $U$ on six bits. In particular we replay all 11,160 flats. The two cases give 242 and 9,845 admissible half-differences with minimum supports 22 and 16, each plus at least eight from the half-sum. Vertical $U$ has XOR 13, the original lower negative XOR. Singles and triples give at best 24.

**The two new cases.** One aligned axis must be the top by the required change in address XOR. On each square of the two axes write the original sign as $t+\alpha x$ modulo two up to constant, with $t$ the top. Test all 24 permutations and both slopes. Write $o$ for local overlap summed over axes and $l$ for half the local displacement in bit units. With $o=0$ the XOR of changed sign locations is either zero or both bits, never the top alone. This excludes $(4,4)$ since the scalar bounds leave no overlap.

At $(3,4)$ we have $\sum o\le1$. Any square in which two signs change in different vertical columns has $l+o\ge2$. A nonzero half-sum requires eight or more singly changed columns by divisibility. This exhausts $L+\sum o\le8$ in four squares with eight changes total, already excluded by the flat test. Thus changes are vertical, above at most seven addresses. For five, each square with just one toggled vertical column costs at least one overlap. Hence two squares must toggle both columns, each with zero overlap, requiring slope one by the same four-point test. Among the 55 strict five-sets below only $\{4,6,13,37,39\}$ contains two parallel pairs along one axis. Their signs are equal within each pair, excluding slope one.

Seven toggles use all fourteen steps, necessarily axial, each changing sign. For the changed set $K$ partitioned by moving axis, sum the cuts of the parts with a minus sign on the part's own axis and a plus elsewhere, obtaining $2w$. An outward move to an unchanged point would collide. Thus the external edges each count once, and internal edges separating two parts have nonnegative combined contribution. This gives $w\ge\partial K/2=\partial U$. The same bound holds for one exceptional coordinate. A seven-set of boundary at most 24 has at least nine internal edges. Splitting any varying coordinate, $1+6$ and $2+5$ allow at most eight, so $3+4$ must attain both internal bounds and all three crossings. This forces a three-cube less one point, and the missing point is 13 by XOR. None of the twenty choices improves support.

**Completeness on five.** Enumerate the first four positions and force the fifth by XOR, retaining only increasing lists. Of 119,133, exactly 55 improve support before any work test. A single-axis lift toggles directly. For several axes the remaining $L\le6$ gives at most twelve bit moves. Ten changed positions must move. Enumerate cycles beginning at the least unused required point, charging each nonloop edge its Hamming distance less one if it enters a required point. Enforce the correct target sign at every destination. Only two excess units are available. An additional disjoint cycle avoiding all required positions must be an adjacent equal-sign transposition. The cuts of the actual moved coordinate sets test $2w\le48$. The three surviving maps are precisely the vertical toggles displayed above. The evidence includes the physical permutations in each phase and the count of tested lifts for every list.


## Seven phases that break a whole family of packet maps

Use all eight exchange histories in all 42 phases. On the lower 64 addresses a sign repeats after 42. The upper 64 carry its opposite. The LIX [derivative test](campaign59_renewals.md#the-exchange-derivative-constraints) permits a physical map with exactly 64 high parities. The issue is **one** map lowering all 336 supports.

Here is a class containing that map. Pair duplicated residues $2j,2j+1$ for $j=0,\ldots,10$, including their copies 42 later and all top partners. A packet fills any one of the first eleven four-place blocks of the lower output board together with its top copy, bijectively across packets. Each output vertical pair in the packet contains both residues with the same original top bit. The XOR of all images of each residue is the top unit 64 as in LIX. The 20 singleton residues fill the remaining 20 vertical pairs in arbitrary order and orientation. **No such map can give simultaneous strict drops**, even before capping either work tariff. The obstruction uses the actual signs. It does not rule out more general assignments with 64 high parities.

Suppose just one packet has unequal lower signs, and occupies block $q<8$. Split transformed signs into half-sum $G$ and half-difference $D$ as in LIX. Their supports in Walsh coordinates add. Ten nonzero blocks of $G$ each have two positive and two negative entries, a signed nonconstant character on the two within-block bits. The exceptional block of $D$ has odd negative count, by the prescribed top XOR of either residue. The other nonzero entries of $D$ are the 20 arbitrary singleton signs.

* The transform of $G$ has support at least ten. Equal within-block slopes across all ten reduce to a 16-position transform with $2^{10}$ sign choices for each $q$, giving minimum ten for all eight. Different slopes contribute disjointly. A group with odd size has full support 16. If all sizes are even, a group of size two costs eight, with at least two more elsewhere by Parseval. The remaining split $4+6$ costs at least $4+6$. For six signs this follows by Parseval if the maximum magnitude is four or less. Magnitude six makes them a signed character on their support, so after shifting frequencies every coefficient is $2\bmod4$ on at least half the board, by the XOR of those six positions.
* The transform of $D$ has support at least 34. Splitting at address 32, the first half gives magnitude two everywhere. Let $b$ be the other half's transform. Each frequency pair contributes one if $|b|=2$, two otherwise. Since $\sum b^2=640$ and $|b|\le20$, at least two exceptions are necessary.
* If $D$ costs at most 36, the 16 signs on positions 48 through 63 must be a signed character. Indeed $b$ consists of pairs $c\pm d$ where $c$ is the transform on 16 positions of the four signs on 44 through 47, with zeros elsewhere, and $d$ the transform of those final 16. A signed character pattern on the four gives magnitude four at four bins of $c$ and zero elsewhere. Each such bin forces an exception. With at most four, $|d|\le6$ there and $|d|=2$ elsewhere, contradicting $\sum d^2=256$. Otherwise $|c|=2$ everywhere and each nonzero $d$ forces at least one exception. A sign with at most four Fourier terms is a character or has four equal-magnitude terms. Indeed its square is constant so no unordered pair of frequencies can have unique nonzero difference. This excludes sizes two and three and forces an affine square at four. Cancellation in all three pairings then equates the magnitudes, giving eight apiece by Parseval. That produces eight exceptions.

Apply the tests to the recorded histories. The first two columns are transfer label and phase.

| Label | Phase | Unique unequal packet | Initial support |
|---:|---:|---:|---:|
|4|20|0|41|
|4|13|6|44|
|1|6|9|45|
|1|21|9|46|
|3|39|9|46|
|1|17|1|47|
|5|15|1|47|

Packets 0 and 6 must both use a high block $q=8,9,10$. If packet 9 uses a low block, strict drops require $D$ to cost at most 36 in its three rows. Thus on a common 16 of 20 singleton positions their signs, up to common orientations, must all be characters. Pairwise distances must be 0, 8 or 16. Full distances are 12, 8 and 18. Reducing the first to eight removes four disagreements, keeping the second at eight removes four agreements. This leaves 14 in the third, impossible. Packet 1 also needs a high block because its two singleton patterns have distance 14 before four removals. Four packets cannot use three blocks.

In reverse, move packet 0 high by exchanging output blocks 0 and 8 and vary singleton orientations. Direct tests give

| Map | Directed | Cyclic | High parities | Strict drops | Label 4 at phases 20 and 13 |
|---|---:|---:|---:|---:|---|
| LIX | 1992 | 252 | 64 | 130 | 41→52 and 44→57 |
| Modified | 2056 | 258 | 64 | 116 | 41→31 and 44→56 |

Both pass every residue and absolute XOR check. Degree-six term counts use the XOR of image addresses on each input coordinate hyperplane, the coefficient vectors of the seven possible monomials. Bijection excludes degree seven. The return test moves a local bottleneck but loses global coverage. A useful next test is to allow the singleton board to straddle both halves of the output while keeping both XOR constraints. This directly attacks the 16-position character argument.
