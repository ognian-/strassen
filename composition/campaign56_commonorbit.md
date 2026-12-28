# One address map for all eight exchange histories

[Protocol](fiftysix/observer_contract.md) · [Earlier separate tests](campaign55_supportgap.md#exact-computation-and-return-to-other-labels) · [Cost thresholds](campaign56_axischarge.md) · [Driver](fiftysix/commonorbit.py) · [Every bijection and cost](../artifacts/campaign56/commonorbit.json) · [Tests](../test_composition56_commonorbit.py)

**Give the phase before choosing the map and every exchange phase admits a common strict saving.** There are 42 phases on the cycled words and 11 contiguous windows. Only five meet a first directed threshold simultaneously. Keep all contiguous windows at once, hiding the phase, and no bijection at any price can succeed.

Take the original 56 signed steps. Each of the eight labels returns and supplies 42 nonzero axis readings, reduced to bits by subtracting one. Opposite labels have complementary readings. At any phase take $M=64$ bits with repetition, or $M=32$ without. Adjoin the opposite half just as in LV. The sign on $N=2M$ points is $(-1)^t h(x)$ for lower index $x$ and top bit $t$. Reducing support must happen **separately on each of the eight signs with the very same address permutation**. No average is used.

## Why mixed parities require new maps

Four representatives in order 1,3,4,5 suffice, with the other four their negatives. Let $v_x$ be the column of four bits at lower position $x$, taken modulo joint complementation. There are eight possible classes. Orient each by choosing its smaller four-bit integer and take their XOR $D$. This is zero exactly when all four negative counts have the same parity. Any map preserving top pairing applies the same lower permutation and sign changes to all four. An odd negative count forces full lower support by congruence modulo four. Thus a mixed phase cannot improve on every history using a pairing-preserving map. The [small-work classification](campaign56_axischarge.md) also excludes all maps up through the second odd threshold for such phases.

| Phases | Witness | Directed flips $F$ | Cyclic increments $S$ |
| --- | --- | ---: | ---: |
| Cycled 9,14,18,19 | Shared top singleton | 920 | 254 |
| Cycled 29 | Shared adjacent top pair | 936 | 262 |
| Cycled 24 | Common lower permutation and flips | 3,052 | 396 |
| Other 36 cycled | Squares | 2,868–3,152 | 360–404 |
| All 11 contiguous | Squares | 1,052–1,152 | 164–188 |

The first two rows reach their directed lower bounds. The table gives measured prices of the actual maps. The larger costs are upper bounds. At phase 24 the lower signs start with supports 44,48,46,50. Orient the hardest label to plus and permute the lower columns together. A reproducible search succeeds on trial 2,185 with 1,45,45,48. The [threshold test](campaign56_axischarge.md) also checks the alternative square permutations at the first even price.

## A square construction for incompatible pairings

Put $B=M/2$. Group the $M$ original classes into $B$ unordered pairs and write the output addresses as $(z,u)$ with $z$ indexing the blocks and $u$ in the two-cube. Each block consumes the two raw columns and their two complements. Index the four components by $j$ starting at zero from the low bit, so the component order is 5,4,3,1. For a mixed phase use the following pairs in the eight-element quotient.

1. Choose one pair differing by $D$.
2. Choose one pair differing by each of the four individual coordinate flips $e_j$. For one particularly demanding label we sometimes take three such pairs instead of one.
3. Pair the remainder within classes. Their XOR must vanish because $\sum e_j=0$ in the quotient and the extra pairs come in twos. Vanishing alone does not ensure even multiplicity in each class. The driver requires even multiplicity on all eight and searches all available pair types until it constructs a certificate.

Write $b_j(z)$ for the chosen orientation of one column of each pair. The new bit in component $j$ is
$$
 b_j(z) + \omega_j(z)\cdot u \pmod 2.
$$
Use mask 1 by default. Change it to $2+D_j$ on the $D$ pair and each $e_j$ pair. In the first pair masks 2 and 3 give exactly the two stated classes up to complement. For each coordinate pair only that coordinate changes mask. Identical pairs use mask 1 throughout. Distinct nonzero masks on the two-cube are independent, so each output block has precisely its required four columns. A bijection back to the original addresses follows by matching literal four-bit columns with multiplicity.

For a given label the transform on $u$ leaves only the default and one exceptional frequency. The default contribution is the transform on $z$ of the orientation signs zeroed at the exceptional blocks. The two exceptional positions contribute exactly $B/2$ nonzero coefficients. For a hard label with four exceptional positions, arrange those on the first affine square of block indices, orienting that label constantly. Then the exceptional support is $B/4$ and the remaining support is also $B/4$. The other orientations and permutations are checked after constructing the map. All 47 mixed cases succeed, the hardest contiguous case reaching 18,21,8,16 from 20,32,13,20. That phase required 154 arrangement trials. A separate direct transform on all eight transported signals verifies strict drops, zero XOR and both graph costs.

## A sharp distinction when phase is hidden

For a putative common permutation write $d_x$ for the XOR of its two images at $x$. None can vanish. If all supports decrease below $M$, each output negative set must have XOR zero by the [balanced congruence](campaign55_supportgap.md#a-congruence-and-a-trap-for-greedy-choices). Subtracting these equations gives
$$
 \bigoplus_{x\colon w(x)\ne w'(x)} d_x=0
$$
for every pair of lower words. Thus a unit vector anywhere in their binary difference span excludes the map. Exact elimination gives full rank 32 on the contiguous exchange family and full rank eight on each contiguous digit schedule. These impossibilities hold at arbitrary costs. For the individual contiguous digit schedules some phases already have support one. The exchange obstruction applies even though every individual phase has just been solved.

On the repeated board the exchange difference rank is 41. It is the entire space of repeated 42-bit even words since all four source labels have weight 21. Hence the XOR of $d_x$ in each of the 42 residue classes must be one common nonzero vector, forcing equality on the 20 singleton positions. No unit vector lies in the span. For each repeated digit schedule the rank is 11, the full repeated-word space. The XOR in every residue class must vanish there. This does not decide existence with a single hidden-phase map on the repeated populations. The open question concerns an extra uniformity requirement beyond this campaign's per-phase test.

Run `python -B -m composition.campaign56 commonorbit`. Records give phase, quotient XOR, method, trial or successful axial count, $F,S$, old and new supports and the raw-to-output permutation.
