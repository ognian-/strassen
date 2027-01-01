# The price of a shared signal

[Forecast](campaign63_observations_forecast.md) · [Measured forests and live bills](sixtythree/observations_chord.py) · [Actual readings](../artifacts/campaign63/observations_chord.json) · [Two layouts](sixtythree/observations_layout.py) · [Permutations, supports and report classes](../artifacts/campaign63/observations_layout.json)

## Ten reliable pairs are necessary with one adaptive finish

Use [the same six sensors](campaign62_observations_sensors.md), common received singletons and four-sets, at most one damaged reading of each kind per model. The nine-fixed plus one adaptive upper bound stands. **Eight fixed plus one adaptive never suffice**, even at known scale one. This corrects the prediction about an extra chord.

The seven omitted edges have a vertex of degree at least three. Label it 0, three omitted neighbours 2,3,4, and the spare vertices 1,5. For each $j=2,3,4,5$ use covariance $C$ with independent blocks
$$
 C_{0j,0j}=\begin{pmatrix}5&2\\2&5\end{pmatrix},\qquad
 C_{\rm rest}=\begin{pmatrix}1&2\mathbf1^T\\ 2\mathbf1&3I+4\mathbf1\mathbf1^T\end{pmatrix}
$$
where 1 is the central vertex of the second block. Both blocks are positive definite. Condition on 1 to get three independent variances 3. Thus the precision graph has exactly four edges, with all off-diagonal precision entries nonpositive. This is an actual forest.

Write $D=I+C$ and measure principal determinants. Give the receiver diagonals $6,2,8,8,8,8$. The sole defect is at $j$, truly 6. The block at 1 now has correlation $1/2$ throughout and its principal minors are products of the diagonals times $f_s=(1+s)2^{-s}$ on $s$ sites. Hence the pairs are all the same except $0j$, which drops from 48 to 32. For four-sets through 0 the common multiplier on the **reported** diagonal product is $f_3$, since $(2/3)f_2=f_3$ when $j$ is present. For those missing 0 report the multiplier $(3/4)f_3$. The only defect is the four-set missing both 0 and $j$, truly with multiplier $f_4$. This specifies a single received transcript.

Restrict to the three omitted neighbours. Any further reliable pair tests at most one of them. The others remain indistinguishable. In the reverse direction such explanations against any fixed first wave encode a search for the distinguished neighbour by individual tests, costing degree minus one whenever the construction leaves a spare axis. With nine fixed chords a successful ten-reading design must therefore leave a graph of maximum degree two. Its six edges on six vertices force a cycle or two triangles. This last condition is necessary only. More adaptive rounds still require analysis.

## Which earlier information helps the live gates?

The first input list alone cannot supply the fifth difference of the [two installed gates](campaign62_observations_sensors.md#an-exact-price-for-a-new-degree). Precompute **one** bit from the three old edits, then allow its routing to react to the actual first enable $e$. Keep one transmitted bit and let it alone choose the later bill, zero or the maximum additional charge when the later gate is enabled. The exact maxima are

| Signal from early bit $a$ | 862 | 984 |
|---|---:|---:|
| $a$ | 0 | 0 |
| $ea$ | 40 | 48 |
| $e\oplus a$ | 80 | 96 |

Either the incoming list or the nominal **disabled** bill suffices for preparing $a$. The archive checks all 256 rules on the edits, all partitions through the nominal bill, and all 32 live control settings. Alternating parity on the edits achieves the extremes up to reversal. The disabled bill determines that parity on these two installations. The top alternating sum is bounded by four copies of the price range for the gated signal and eight for XOR, since the four disabled-bit contributions cancel in pairs when gating. The physically paid increment alone attained only 10 and 12. Giving away the enable at delivery would change the stated client. If the communication itself must finish before the first enable, the zero row applies.

## Exact price when the answer labels may move

Keep the [fifteen charged positions](campaign62_observations_tables.md#fifteen-charged-addresses-can-use-a-75-bit-rule), their exact support and all thirteen programs. Suppose five of the positions have value two, ten have value one. To preserve only each promised report partition, the necessary and sufficient conditional width is **four bits** across all 3,003 assignments.

Join two support locations whenever they occur together in a ternary report of one program. The only edges are
$$
 (10,115),\ (135,322),\ (233,521),\ (293,535).
$$
Part of a block of equal values cannot be flipped independently. Conversely on a report two ternary fields with all pair XORs preserved agree up to exchanging 1 and 2, even if the report has just one charged position. Zero positions and binary responses remain fixed. So the graph exactly describes equivalence. Without the prescribed five twos the rank is vertices minus components. Under the prescription every one of the sixteen edge patterns still occurs. Their fibre sizes, with multiplicities, are $112$ once, $176$ four times, $196$ six times, $202$ four times and $203$ once.

The original program has the size-112 class. Replaying a precompiled program with **ordered** answers needs the orientations too. Thirteen locations occur in the ternary reports. Among the 112 assignments there are 96 different restrictions to these locations. Exactly seven more conditional bits suffice and are necessary if every raw lookup on these reports must be reproduced. A rule fixed in advance can instead select the first compatible assignment, storing a case-specific reply permutation in its controller. For example $10,108,135,233,293$ needs five row swaps on the original controller. The archive enumerates the swaps for all 96 restrictions and independently replays all legal false answers after applying them. The four-bit width presupposes the support and report list. It does not compress an unknown support or pay for a new controller.

## An intact harmonic layout beats the split on the two target phases

With the [whole-packet rights](campaign61_observations_maps.md#the-singleton-blocks-may-occupy-any-five-positions), define cost to be the larger final support of $(1,21)$ and $(3,39)$, both initially 46. The **exact minimum is 42**. The displayed installation has supports 40 and 42, 118 strict drops among all 336 phases, overall directed and cyclic work 2,444 and 302. These two work counts are attained fees. Minimizing either among all successful maps remains open. The seven simultaneous drops are still impossible with whole packets. The other five stress rows end at 56,54,48,56,53. This recovers two simultaneous improvements without even the [one exceptional split](campaign62_observations_tables.md).

Write $G,D$ for half-sum and half-difference across the vertical bit, whose Walsh supports add. The frame case for the singleton blocks is excluded by LXI. In the plane case put these blocks at $11,12,13,14,15$ by an affine map. Packet 9 is exceptional in both phases. If it occupies $q<8$, [LX](campaign60_observations_spectra.md#seven-phases-that-break-a-whole-family-of-packet-maps) gives $G\ge10,D\ge34$ in support. Otherwise $q$ is 8,9 or 10, permuted by the affine transformations of the low two bits fixing 3. Take 8.

The ten ordinary blocks in $G$ are signed characters on the two internal bits, all nonconstant. With distinct slopes, an odd-sized class costs 16, a class of size two costs eight plus at least two elsewhere, and a $4+6$ split costs at least $4+6$ by the same LX Parseval argument. At one slope, enumerate the 1,024 possible signs on blocks $0,\ldots,7,9,10$. The minimum is eight and flipping exactly three, as the two histories do, makes the larger at least ten. Masks 6 and $6\oplus262$ attain eight and ten.

On the four positions of packet 9 in $D$ the signs coincide and there is an odd number of negatives. Multiplication by a common signed character normalizes them to $-+++$. This normalization is used only for the support lower bound. On the twenty singleton positions the two fields differ at exactly eighteen. For each sign word $u$ on these twenty positions put the exceptional signs and its first four signs on the first and fourth blocks of a sixteen-vector, setting the two middle blocks to zero. Call its transform $P$. Let $T$ transform the remaining sixteen signs. All support is above position 31 before transformation. The support after transformation is
$$
 d(u)=2\sum_i\big([P_i+T_i\ne0]+[P_i-T_i\ne0]\big).
$$
For each of $2^{20}$ masks code $d$ once. Over the 190 choices of the two unchanged positions, the minimum of $\max(d(u)+8,d(v)+10)$ is 42, with masks 4 and 1048568 giving both $d=32$. Exchanging the two fields covers either assignment of the lower $G$ bound. This lower test relaxes physical orientation constraints. To attain it, start from the old vertical pairs, assign each ordinary pair to the specified block by its two signs and put its top mate directly above it. Orient the exceptional block and the singleton slots by the minimizing masks. The [archive](../artifacts/campaign63/observations_layout.json) retains the full 128-position permutation and the independent XOR, degree, Walsh and tariff checks.
