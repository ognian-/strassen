# Integer geometry on the Ulam spiral

[LV plan](campaign55_plan.md) · [Periodic centres and Julia dynamics](campaign55_spirals.md) · [Interactive six sites](campaign55_six.html) · [Zeta frequencies](campaign55_waves.md) · [Diagonals](campaign55_diagonals.md) · [Radius and dimension](campaign55_radius.md) · [Branch compatibility](campaign55_rays.md) · [Products, unions and edits](campaign55_interactions.md)

**What property of an integer configuration survives forgetting the starting point, disappears under reflection and escapes all pair counts?** This is a question we can answer on the third ring of the spiral. A good objective for this recurring line is to find such properties, name exactly which observations lose them, then learn whether they arise from the arithmetic, the chosen geometry or their interaction. A storage improvement has no role in the test.

This is a scope assessment with proofs and numerical pilots. The register keeps the historical identifier `geometric-compression`. LIV's file results remain reproducible engineering controls. The new objective is **integer geometry and Ulam observations**. The working hypothesis is that existing observations leave structure unseen. A failed transfer, a proof of redundancy or a complete explanation by the addresses counts as progress too.

## A third-ring discovery

Start at 1, move east and turn north. Take six equally spaced perimeter positions. There are four choices of first position on radius three. Here are the two groups with prime marks. Number their slots from 0 to 5.

| Start along ring | Labels in order | Marked slots | Cyclic gaps, up to rotation |
| ---: | --- | --- | --- |
| 2 | 27, **31**, 35, 39, **43**, **47** | 145 | 3, 1, 2 |
| 4 | **29**, 33, **37**, **41**, 45, 49 | 023 | 3, 2, 1 |

The gaps have the same unordered lengths and opposite cyclic orders. This is a concrete property of the marked integers relative to the six slots. [Inspect it](campaign55_six.html) by switching between the two signs at radius three.

Forget the choice of starting slot by recording **all six cyclic shifts** of each triple once. Each row now defines a population of six records. The following comparisons are exact.

| Reading of that population | First | Second |
| --- | ---: | ---: |
| Count at each slot | 3 | 3 |
| Count at each pair of opposite slots | 2 | 2 |
| Count at every other pair | 1 | 1 |
| Total shortcut Collatz affine offset in each of six orders | 361 | 361 |
| Records meeting at least one of slots 0, 1, 3 | 6 | 5 |
| Sum of triple products at slot values 0, 1, 2, 3, 4, 5 | 58 | 62 |

The offset experiment transports the six-bit masks to their actual positive parity representatives in $1,\ldots,64$. For a word with three ones it reads $64T^6(n)-27n$ for $T(n)=(3^{n\bmod2}n+(n\bmod2))/2$. A different experiment below reads parity **at each integer** of the spiral. Cyclic shifts here are permutations of the slots. The Euclidean square has no rotation through 60 degrees.

For the proof put $D_i=x_ix_{i+3}$ and $S_i=x_i+x_{i+3}$ for $i=0,1,2$ and cycle these subscripts modulo three. On any triple put $x_i=1$ at the marks and zero elsewhere. Define
\[
 Z(x)=\sum_{i=0}^2D_i(S_{i-1}-S_{i+1}).
\]
It tests which side of an occupied diameter supplies the third mark. The two rows have signs $-1,+1$. Shifting the origin leaves $Z$ unchanged and reversing the reading direction negates it. As a cubic coefficient vector it is exactly **second population minus first**. Its six positive and six negative monomials are the two rotation orbits. The other eight triples are consecutive or alternating and each of their orbits is preserved by reflection. Thus on the cyclically pooled twenty coordinates there is just **one** direction odd under reflection. Writing $C$ for summation over the six shifts, $J$ for reflection and $H$ for a population,
\[
 (1-J)CH=\langle Z,H\rangle Z.
\]
Every pair count and every cyclic offset annihilates this direction. The union query reads it because missing 013 means being exactly 245. The product measurement reads it because $Z(0,1,2,3,4,5)=4$. This is an example of a distinction within the actual prime data. A persistent preference for either orientation would be a different claim. The signed totals in the three larger bands change sign twice.

## Six sites on the ring

For radius $r=3k$ and centre $c=1,2$, take the labels
\[
 n_i=(6k-1)^2+j+(c-1)+4ki,\qquad
 1\le j\le4k,\quad 0\le i<6.
\]
These groups partition the ring. Keep the 64 masks, then restrict to the 20 triples. The same coefficient slots represent weight-three digit messages, words of three odd and three even shortcuts and the middle monomials on $(\mathbb P^1)^6$. On this [Hodge reference product](campaign54_hodge.md) the five-dimensional equal-area primitive space consists of differences with identical pair marginals. A histogram itself need not be primitive. No correspondence to an unrelated geometric target is assumed.

**What the three bands say.** The [full archive](../artifacts/campaign55_pilot/six.json) includes the 15 marginals, five matching contrasts, six physical offset totals, unions, weight distributions and both centres. The last two columns count nonnegative integer histograms compatible with the measured summaries. They impose no additional prime-realizability conditions.

| Radii | Prime triples | Distinct masks | Signed total $Z$ | Same pairs and offsets | Also same slot cubic |
| --- | ---: | ---: | ---: | ---: | ---: |
| 32–127 | 143 | 20 | +18 | 82 | 2 |
| 128–511 | 1,414 | 20 | −39 | 10,619 | 18 |
| 512–2047 | 13,791 | 20 | +65 | 964,099 | 162 |

Shifting the centre preserves **every** prime mask count. Indeed $(1,j)$ and $(2,j-1)$ carry identical labels for $j>1$. Both unmatched groups are wholly even above two. This explains the exact equality. All these statistics also survive unrolling the perimeter into the same arithmetic progressions. They do not by themselves distinguish the plane from the ordered integer line.

For $3\nmid k$ one opposite pair is zero modulo three, and the labels exceed three. A group with exactly three occupied sites must miss one of the three diameter classes. Equivalently, it must contain both ends of another diameter. All twelve possibilities occur in each band. At $3\mid k$ the congruence instead permits all twenty, and all twenty occur. The [integral calculation](campaign55_interactions.md) gives the common kernel of pairs and offsets as $\mathbb Z A+\mathbb Z Z$, where $A=(x_0-x_1)(x_2-x_3)(x_4-x_5)$. The two unions 024 and 013 read the coefficients with signs $+,-$. Under the twelve-triple promise just $Z$ survives, so one union suffices. Nonnegativity bounds $u,v,u+v$ for a change $uA+vZ$. Requiring the same slot cubic imposes $u=4v$. The table counts those integer points, and the driver checks the bounds against an independent sum and tests their endpoints.

**Digits versus chronological parity.** For $h=v_2(4k)$ all six labels have the same first $h$ shortcut parities. After these steps their differences from the initial slot's iterate are $3^s(4k/2^h)i$, with $s$ the shared odd count. Thus the first separating parity bit, at index $h$ starting from zero, always selects 024 or 135.

At bit index two the ordinary digit and shortcut parity agree on which groups alternate. For even $k$ each is constant within a group, with equal numbers of all-zero and all-one groups by complete periods. For odd $k$ both always alternate. But the counts of 024 are **$2k+c-1$ for the digit and $2k+c-2$ for parity**. Indeed the third parity bit on residues $0,\ldots,7$ is `01001011` and the digit is `00001111`. The first-slot interval starts at $1+c\bmod8$ and has length $4k$. Compare the final four after the complete periods. Each odd $k$ transfers one count from 024 to 135. This corrects an initial assumption that alternation forced balance. In the [specified matching order](campaign55_waves.md#can-waves-measure-the-five-unknown-directions) the parity contrasts minus the digit contrasts are $(-2,2,2,-2,2)$ per such ring because the two masks evaluate to opposite unit signs. The signed diameter stays zero. Thus one change of centre can preserve an entire prime census while shifting every one of these five digit readings.

## Moving one site has three separate effects

Use the first $2k$ groups for both comparisons so that the six intervals remain disjoint. Replace $n_5=n_0+20k$ by $n_0+18k$.

1. **Prime marks and pair counts.** At $3\nmid k$ the class sizes modulo three change from $(2,2,2)$ to $(3,2,1)$. The triple misses at least one class. For sizes $a,b,c$ this permits $20-abc$ triples. Permuting sites preserves the rank of the pair table, so checking the integer partitions of six into three nonnegative parts suffices. With an empty class the rank is 15 on 20 columns. With $(4,1,1)$ it is 14 on 16. With $(2,2,2)$ it is 11 on 12. **Only $(3,2,1)$ has full column rank**, 14 on 14. A minor has determinant $-96$ for the physical ordering, so valid populations are determined, with divisions in the displayed inverse. In the outer band this changes 3,120 observed triples in twelve slots to 3,702 in fourteen. All twenty occur on the $3\mid k$ control for both choices in that band. [Census and exact matrices](../artifacts/campaign55_pilot/move.json)
2. **Products and sums.** Hold a table fixed and evaluate its cubic at $x_i=a+ih$. Moving only $x_5$ by $\delta$ changes $A$ to $-h^3-\delta h^2$ and leaves $Z$ exactly $4h^3$. Indeed its partial derivative there is $D_0-D_1+x_2(S_1-S_0)=0$ and the polynomial is affine in $x_5$. Thus the difference of these readings isolates $u$ on the two-dimensional ambiguity. This is the [signed product and sum calculus](../inverted/readme.md#7-addition-negation-and-multiplication) applied to a fixed coefficient table. Applying the move to the marked integers in question 1 can change the table itself.
3. **Oscillatory measurements.** For the full twenty-slot space with known pairs, measure products of three waves $(n_i/b)^{i\gamma}$ with $b=n_0+10k$. For five frequencies scaled to the radius, equally spaced sites lose one direction in the limit. The moved sites retain all five with bounded conditioning. At $k=682$ the measured condition number with scaled zeta ordinates falls from 2068.2 to 7.41. The same happens with nearby decoys. The [exact determinants](campaign55_waves.md#vary-frequency-with-radius-and-move-one-address) explain why. This is a property of the measurement operator for arbitrary populations, including ones with no residue restriction.

These effects have different causes. Preserving residues need not preserve analytic spacing, and a wave that distinguishes populations need not be prominent in the integers. A useful next test is to move by six fixed positions at large radii, preserving classes and changing the spacing by a vanishing fraction. Compare with moves near half a step adjusted to preserve the same classes.

## What was already checked against zeta zeros?

I found no earlier comparison of actual Ulam positions to the imaginary parts of Riemann zeta zeros in the available Strassen and two `poly_complex` trees and their locally available histories. The older tree had no local Git history. This was an audit of project records, with `work/` excluded. The [LIV placements](../artifacts/campaign54/shellmap.json) distinguish the spiral of prime indices from marking the integers at primes, with two origins. [Distance matrices](campaign54_rates.md) concern compatible paths. [Step power and winding](campaign54_flows.md) concern the order of a moving path. Neither evaluates $\exp(i\gamma\log n)$ at the marked labels.

The [new comparison](campaign55_waves.md) measures the cumulative prime-power field and its ring residual separately. On radii 512–2047 the first 32 zero pairs reduce squared error by **77.66% on ring means**, **0.75% within rings** and about **0.000076% on individual log-weighted prime marks** under the specified baselines. Strong radial agreement is expected from the [explicit formula](https://kskedlaya.org/18.785/von-mangoldt.pdf#page=1). The different baselines and cumulative smoothing matter. A special alignment of zeta zeros with diagonal prime occupancy remains unestablished.

## What requires a spatial chart?

* **Hodge, digits, Collatz and planar matchings.** Place each word at its actual least positive parity representative. The [two open half-planes](campaign55_diagonals.md) together with three normalized cyclic offsets give an integral basis of readings on the five unknowns. The mass north of the axis separates the LIV priors. The same test on the raw digit placement misses them, and all ring totals together have rank four. The $X+Y$ histogram suffices through five pairs, the two diagonal families together through seven, with exact cutoffs. The graph of this placement differs from that of the physical groups above. Conversely the primitive lattice tells us when any proposed spatial instrument is missing directions.
* **Real dimension and derivatives.** A complete ring can give the exact fraction of passing shortcut prefixes. Weight the trace by the derivative bounds on the chosen real branches to recover a [pressure zero](campaign55_radius.md#a-weighted-ring-trace-for-the-derivative-preserving-examples). Integer data alone leave these weights free. In the closure of address and dyadic radius histories, followed by guard restriction, the first four dates add exactly four dimensions at guards 70 and 94. Every longer finite horizon adds zero further dimensions. Integer derivatives through any fixed order still allow every pair $4<d_{70}<d_{94}<5$ in the specified mixed metric. This is a genuine addition theorem for that closure. Positive integer starts alone remain countable. Even when dimension stabilizes, two compatible-looking consecutive radius observations can fail to join.
* **Piecewise RDIC and arithmetic cohomology.** At the [four midpoint rays](campaign55_rays.md) of radius five the labels are 86, 96, 106, 116. The $x^2$ readings are 25, 0, 25, 0. Every triple extends as a polynomial of the label modulo 125. The third difference $-100$ precludes a common polynomial. Conversely, the formal label chart has a linear direction absent from the spatial chart. On dilated equispaced rays the integral test has diagonal $j!h^j$, exactly the Pascal change of basis at spacing $h$. This supplies explicit restrictions, overlap failures and a proposed normalization. A comparison in an arithmetic cohomology theory still needs specified coefficient objects, restriction maps and descent. A finite interpolation obstruction alone supplies no such identification.
* **Jones, conditional gates and inclusion–exclusion.** A [change of side](campaign55_interactions.md#2-a-chart-boundary-creates-interactions-of-arbitrary-order) supplies an interaction of arbitrary order using quadratic local labels. In the first example the three-edit coefficient is 42. A single auxiliary product restores quadratic evaluation. The [Jones control](campaign54_jones.md#a-mask-obstruction-on-a-different-triple) already has a nonzero third difference on one smooth chart. Comparing the physical edit with its same-side continuation separates the branch decision from the cost of the local formula. Also compare the size-four obstruction for a common square centre with the four-ray obstruction. One is about feasibility of locations, the other about simultaneous extension of values.

## Evidence and open work

The [pre-outcome protocol](lv_pilot/ulam_protocol.md) at `d55d203` fixes the three bands, low frequencies, projections and six-site comparisons. The additional curvature and single-site measurements, the sixth-site change, scaled waves, orientation example and other bridges were developed during this assessment. They need fresh comparisons before any statistical interpretation. No confidence level, priority claim, zeta hypothesis, global Collatz conclusion or target Hodge result is inferred. The original `/tmp/collatz-fractal.md` was unavailable during review. The dimension study uses the preserved [LIII assessment](campaign53_fractal.md) and LIV proof.

[Replay instructions](lv_pilot/README.md) include the ten initial evidence files and a separate periodic supplement. The [next scope](campaign55_plan.md#integer-geometry-and-ulam-observations) targets arithmetic effects that survive the new controls. No campaign completion is claimed here.
